from app.models.resume import Resume
from app.models.job_description import JobDescription
from app.schemas.audit import BaseCategoryScore, SubCheck


class ProjectsScorer:
    def __init__(self, resume: Resume, jd: JobDescription | None):
        self.resume = resume
        self.jd = jd
        self.weight = 0.10

    def score(self) -> BaseCategoryScore:
        sections = self.resume.parsed_sections or {}
        projects_text = sections.get("projects", "")

        checks = [
            SubCheck(
                name="Projects section exists",
                passed=bool(projects_text.strip()),
                detail="A projects section is included to showcase practical skills.",
            ),
        ]

        score = 100 if checks[0].passed else 0

        return BaseCategoryScore(
            score=score,
            weight=self.weight,
            sub_checks=checks,
            explanation="Projects score is based on the inclusion of a dedicated projects section.",
        )
