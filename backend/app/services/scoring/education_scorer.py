from app.models.resume import Resume
from app.models.job_description import JobDescription
from app.schemas.audit import BaseCategoryScore, SubCheck


class EducationScorer:
    def __init__(self, resume: Resume, jd: JobDescription | None):
        self.resume = resume
        self.jd = jd
        self.weight = 0.05

    def score(self) -> BaseCategoryScore:
        sections = self.resume.parsed_sections or {}
        education_text = sections.get("education_certifications", "")
        edu_lower = education_text.lower()

        checks = [
            SubCheck(
                name="Education section exists",
                passed=bool(education_text.strip()),
                detail="An education or certifications section is present.",
            ),
            SubCheck(
                name="Includes institution name",
                passed=any(w in edu_lower for w in ("university", "college", "institute", "academy", "school")),
                detail="The name of the educational institution is mentioned.",
            ),
        ]

        passed_count = sum(1 for check in checks if check.passed)
        score = round((passed_count / len(checks)) * 100) if checks else 0

        return BaseCategoryScore(
            score=score,
            weight=self.weight,
            sub_checks=checks,
            explanation="Education score is based on the presence and completeness of the education section.",
        )
