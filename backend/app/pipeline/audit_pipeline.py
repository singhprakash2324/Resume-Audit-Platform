import os
import uuid
from typing import Optional
from sqlalchemy.orm import Session

from app import models
from app.schemas.audit import FullAuditResponse
from app.services.extraction.section_detector import SectionDetector
from app.services.scoring.engine import ScoringEngine
from app.services.auditors.section_auditor import SectionAuditor
from app.services.auditors.ats_analyzer import ATSAnalyzer
from app.services.auditors.grammar_auditor import GrammarAuditor
from app.services.jd_match.requirement_parser import RequirementParser
from app.services.jd_match.matcher import JdMatcher
from app.services.ai.client import AIClient
from app.services.ai.recommendation_builder import RecommendationBuilder
from app.utils.hashing import hash_text_content


class AuditPipeline:
    """Orchestrates end-to-end resume scoring, rule-based audits, JD matching, and recommendations."""

    @staticmethod
    def run(
        db: Session,
        resume: models.Resume,
        jd: Optional[models.JobDescription] = None,
        file_type: Optional[str] = None,
    ) -> FullAuditResponse:
        # Ensure parsed_sections & missing_sections are populated
        if not resume.parsed_sections:
            parsed_sections, missing_sections = SectionDetector.parse_sections(resume.raw_text)
            resume.parsed_sections = parsed_sections
            resume.missing_sections = missing_sections
            db.add(resume)
            db.commit()
            db.refresh(resume)

        parsed_sections = resume.parsed_sections or {}
        missing_sections = resume.missing_sections or []

        inferred_file_type = file_type or "pdf"
        if resume.file_name:
            ext = os.path.splitext(resume.file_name)[1].lstrip(".").lower()
            if ext:
                inferred_file_type = ext

        # 1. Weighted scoring
        category_scores = ScoringEngine.run_all_scorers(resume, jd)
        overall_score = ScoringEngine.calculate_overall_score(category_scores)
        score_band = ScoringEngine.get_score_band(overall_score)

        # 2. Rule-based auditors
        ats_analysis = ATSAnalyzer().analyze(resume.raw_text, inferred_file_type)
        grammar_audit = GrammarAuditor().audit(resume.raw_text)
        section_auditor = SectionAuditor()
        section_audits = {
            "experience": section_auditor.audit_experience_section(
                parsed_sections.get("work_experience", "")
            ),
            "education": section_auditor.audit_education_section(
                parsed_sections.get("education_certifications", "")
            ),
        }

        # 3. Job description matching (if JD provided)
        job_match = None
        if jd is not None:
            parser = RequirementParser()
            jd_reqs = parser.parse(jd.raw_text)
            resume_skills = RequirementParser.extract_skills(resume.raw_text)
            job_match = JdMatcher().match(resume_skills, jd_reqs)

        # 4. Recommendations
        rec_builder = RecommendationBuilder(AIClient())
        recommendations = {
            "summary": rec_builder.get_summary_recommendation(
                parsed_sections.get("professional_summary", "")
            ),
            "experience": rec_builder.get_experience_recommendation(
                parsed_sections.get("work_experience", "")
            ),
            "skills": rec_builder.get_skills_recommendation(
                parsed_sections.get("skills", "")
            ),
        }

        result_payload = {
            "overall_score": overall_score,
            "score_band": score_band,
            "category_scores": category_scores.model_dump(),
            "parsed_sections": parsed_sections,
            "missing_sections": missing_sections,
            "ats_analysis": ats_analysis,
            "grammar_audit": grammar_audit,
            "section_audits": section_audits,
            "job_match": job_match,
            "recommendations": recommendations,
        }

        # 5. Persist Audit record
        audit_record = models.Audit(
            resume_id=resume.id,
            job_description_id=jd.id if jd else None,
            overall_score=overall_score,
            score_band=score_band,
            full_result=result_payload,
        )
        db.add(audit_record)
        db.flush()

        for cat_name, cat_data in category_scores.model_dump().items():
            db.add(
                models.CategoryScore(
                    audit_id=audit_record.id,
                    category_name=cat_name,
                    score=cat_data["score"],
                    weight=cat_data["weight"],
                    explanation=cat_data["explanation"],
                    sub_checks=cat_data["sub_checks"],
                )
            )

        if job_match is not None:
            db.add(
                models.JobMatch(
                    audit_id=audit_record.id,
                    match_score=job_match["match_score"],
                    matched_keywords=job_match["matched_skills"],
                    missing_keywords=job_match["missing_skills"],
                )
            )

        db.commit()
        db.refresh(audit_record)

        preview = resume.raw_text[:1200] + ("..." if len(resume.raw_text) > 1200 else "")

        return FullAuditResponse(
            audit_id=audit_record.id,
            resume_id=resume.id,
            jd_id=jd.id if jd else None,
            file_name=resume.file_name or "Pasted Resume",
            overall_score=overall_score,
            score_band=score_band,
            category_scores=category_scores,
            parsed_sections=parsed_sections,
            missing_sections=missing_sections,
            ats_analysis=ats_analysis,
            grammar_audit=grammar_audit,
            section_audits=section_audits,
            job_match=job_match,
            recommendations=recommendations,
            raw_text_preview=preview,
        )

    @staticmethod
    def get_or_create_resume_from_text(db: Session, text: str) -> models.Resume:
        content_hash = hash_text_content(text)
        existing = (
            db.query(models.Resume)
            .filter(models.Resume.content_hash == content_hash)
            .first()
        )
        if existing:
            return existing
        parsed_sections, missing_sections = SectionDetector.parse_sections(text)
        resume = models.Resume(
            content_hash=content_hash,
            raw_text=text,
            parsed_sections=parsed_sections,
            missing_sections=missing_sections,
        )
        db.add(resume)
        db.commit()
        db.refresh(resume)
        return resume

    @staticmethod
    def get_or_create_jd_from_text(db: Session, text: str) -> models.JobDescription:
        content_hash = hash_text_content(text)
        existing = (
            db.query(models.JobDescription)
            .filter(models.JobDescription.content_hash == content_hash)
            .first()
        )
        if existing:
            return existing
        parsed = RequirementParser().parse(text)
        jd = models.JobDescription(
            content_hash=content_hash,
            raw_text=text,
            parsed_requirements={
                "required_skills": sorted(parsed["required_skills"]),
                "keywords": sorted(parsed["keywords"]),
            },
        )
        db.add(jd)
        db.commit()
        db.refresh(jd)
        return jd
