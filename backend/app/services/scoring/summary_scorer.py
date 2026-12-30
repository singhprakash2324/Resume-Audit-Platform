from app.models.resume import Resume
from app.models.job_description import JobDescription
from app.schemas.audit import BaseCategoryScore, SubCheck


class SummaryScorer:
    def __init__(self, resume: Resume, jd: JobDescription | None):
        self.resume = resume
        self.jd = jd
        self.weight = 0.10

    def score(self) -> BaseCategoryScore:
        sections = self.resume.parsed_sections or {}
        summary_text = sections.get("professional_summary", "")
        word_count = len(summary_text.split())

        checks = [
            SubCheck(
                name="Summary section exists",
                passed=bool(summary_text.strip()),
                detail="A professional summary or objective is included.",
            ),
            SubCheck(
                name="Concise (under 100 words)",
                passed=0 < word_count < 100,
                detail="A strong summary is focused and under 100 words." if word_count else "Add a 2–4 sentence professional summary highlighting core strengths.",
            ),
        ]

        passed_count = sum(1 for check in checks if check.passed)
        score = round((passed_count / len(checks)) * 100) if checks else 0

        return BaseCategoryScore(
            score=score,
            weight=self.weight,
            sub_checks=checks,
            explanation="The summary score evaluates the presence and conciseness of your professional summary.",
        )
