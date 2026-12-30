import re
from app.models.resume import Resume
from app.models.job_description import JobDescription
from app.schemas.audit import BaseCategoryScore, SubCheck


class SkillsScorer:
    def __init__(self, resume: Resume, jd: JobDescription | None):
        self.resume = resume
        self.jd = jd
        self.weight = 0.15

    def score(self) -> BaseCategoryScore:
        sections = self.resume.parsed_sections or {}
        skills_text = sections.get("skills", "")
        tokens = [t.strip() for t in re.split(r"[,\n•\|;/]+", skills_text) if t.strip()]

        checks = [
            SubCheck(
                name="Skills section exists",
                passed=bool(skills_text.strip()),
                detail="A dedicated skills section is present.",
            ),
            SubCheck(
                name="Contains multiple skills",
                passed=len(tokens) >= 4,
                detail=f"Detected {len(tokens)} skill entries in the skills section.",
            ),
        ]

        passed_count = sum(1 for check in checks if check.passed)
        score = round((passed_count / len(checks)) * 100) if checks else 0

        return BaseCategoryScore(
            score=score,
            weight=self.weight,
            sub_checks=checks,
            explanation="Skills score is based on the presence, organization, and breadth of listed skills.",
        )
