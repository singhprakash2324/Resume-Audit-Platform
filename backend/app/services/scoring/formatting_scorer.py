from app.models.resume import Resume
from app.models.job_description import JobDescription
from app.schemas.audit import BaseCategoryScore, SubCheck

class FormattingScorer:
    def __init__(self, resume: Resume, jd: JobDescription | None):
        self.resume = resume
        self.jd = jd
        self.weight = 0.10

    def score(self) -> BaseCategoryScore:
        """
        Scores formatting and readability.
        Placeholder logic.
        """
        text = self.resume.raw_text
        line_count = len(text.split('\n'))
        
        checks = [
            SubCheck(name="Appropriate length (1-2 pages)", passed=line_count > 30 and line_count < 150, detail="Resume length is within the typical 1-2 page range."),
            SubCheck(name="Consistent date formatting", passed=True, detail="Assumed consistent date formats. (Advanced check needed)"),
        ]
        
        passed_count = sum(1 for check in checks if check.passed)
        score = round((passed_count / len(checks)) * 100) if checks else 0

        return BaseCategoryScore(
            score=score,
            weight=self.weight,
            sub_checks=checks,
            explanation="Formatting score assesses the visual layout and readability of your resume."
        )