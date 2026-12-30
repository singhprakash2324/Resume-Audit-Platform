import io
import os
import tempfile
import unittest
import docx
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.db.base import Base
from app.dependencies import get_db
from app.storage.local import storage_client


class TestApiIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp_dir = tempfile.TemporaryDirectory()
        cls._orig_storage_path = storage_client.storage_path
        storage_client.storage_path = cls._tmp_dir.name
        db_path = os.path.join(cls._tmp_dir.name, "test_resume_audit.db")
        cls.engine = create_engine(
            f"sqlite:///{db_path}", connect_args={"check_same_thread": False}
        )
        cls.TestingSessionLocal = sessionmaker(
            autocommit=False, autoflush=False, bind=cls.engine
        )
        Base.metadata.create_all(bind=cls.engine)

        def override_get_db():
            db = cls.TestingSessionLocal()
            try:
                yield db
            finally:
                db.close()

        app.dependency_overrides[get_db] = override_get_db
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        app.dependency_overrides.clear()
        storage_client.storage_path = cls._orig_storage_path
        cls.engine.dispose()
        cls._tmp_dir.cleanup()

    def _build_docx_bytes(self, lines):
        document = docx.Document()
        for line in lines:
            document.add_paragraph(line)
        buf = io.BytesIO()
        document.save(buf)
        buf.seek(0)
        return buf.getvalue()

    def test_upload_docx_and_full_audit_with_jd(self):
        docx_bytes = self._build_docx_bytes([
            "Alex Mercer",
            "alex.mercer@example.com | (555) 234-5678",
            "Summary",
            "Backend software engineer with 5 years of experience building scalable APIs.",
            "Experience",
            "- Architected FastAPI microservices that reduced p95 latency by 42%.",
            "- Led migration to Docker and PostgreSQL for 120k daily users.",
            "Skills",
            "Python, FastAPI, PostgreSQL, Docker, React, Git",
            "Education",
            "B.S. in Computer Science, State University, 2020",
        ])

        res_upload = self.client.post(
            "/api/v1/resumes/upload",
            files={
                "file": (
                    "alex_resume.docx",
                    docx_bytes,
                    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )
            },
        )
        self.assertEqual(res_upload.status_code, 201, res_upload.text)
        resume_data = res_upload.json()
        resume_id = resume_data["resume_id"]
        self.assertIn("work_experience", resume_data["parsed_sections"])

        jd_upload = self.client.post(
            "/api/v1/job-descriptions/",
            files={
                "file": (
                    "backend_jd.txt",
                    b"Seeking a Senior Python Engineer skilled in Python, FastAPI, Docker, Kubernetes, and AWS.",
                    "text/plain",
                )
            },
        )
        self.assertEqual(jd_upload.status_code, 201, jd_upload.text)
        jd_data = jd_upload.json()
        self.assertIn("python", jd_data["mandatory"])
        self.assertIn("kubernetes", jd_data["mandatory"])

        audit_res = self.client.post(
            "/api/v1/audit/full",
            json={"resume_id": resume_id, "jd_id": jd_data["jd_id"], "file_type": "docx"},
        )
        self.assertEqual(audit_res.status_code, 200, audit_res.text)
        audit_data = audit_res.json()
        self.assertGreater(audit_data["overall_score"], 50)
        self.assertIsNotNone(audit_data["job_match"])
        self.assertIn("python", audit_data["job_match"]["matched_skills"])
        self.assertIn("kubernetes", audit_data["job_match"]["missing_skills"])
        self.assertIn("summary", audit_data["recommendations"])

        history_res = self.client.get("/api/v1/audits/history")
        self.assertEqual(history_res.status_code, 200)
        self.assertGreaterEqual(len(history_res.json()), 1)

    def test_invalid_file_type_rejected(self):
        res = self.client.post(
            "/api/v1/resumes/upload",
            files={"file": ("malware.exe", b"MZ\x90\x00\x03\x00", "application/octet-stream")},
        )
        self.assertEqual(res.status_code, 400)

    def test_health_endpoint(self):
        res = self.client.get("/health")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["status"], "ok")

    def test_deployment_config_helpers(self):
        from app.config import Settings, normalize_database_url
        from app.utils.file_validation import _detect_mime_type

        self.assertEqual(
            normalize_database_url("postgres://user:pass@host:5432/db"),
            "postgresql+psycopg2://user:pass@host:5432/db",
        )
        self.assertEqual(
            normalize_database_url("postgresql://user:pass@host:5432/db"),
            "postgresql+psycopg2://user:pass@host:5432/db",
        )
        cfg = Settings(BACKEND_CORS_ORIGINS="https://app.vercel.app/, http://localhost:5173")
        self.assertEqual(
            cfg.BACKEND_CORS_ORIGINS,
            ["https://app.vercel.app", "http://localhost:5173"],
        )
        self.assertEqual(
            _detect_mime_type(b"%PDF-1.7\n...", "resume.pdf"),
            "application/pdf",
        )


if __name__ == "__main__":
    unittest.main()
