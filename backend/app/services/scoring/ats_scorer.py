from app.models.resume import Resume
from app.models.job_description import JobDescription
from app.schemas.audit import BaseCategoryScore, SubCheck


class AtsScorer:
    def __init__(self, resume: Resume, jd: JobDescription | None):
        self.resume = resume
        self.jd = jd
        self.weight = 0.20

    def score(self) -> BaseCategoryScore:
        sections = self.resume.parsed_sections or {}
        raw_text = self.resume.raw_text or ""
        has_sections = bool(sections) and "full_resume_text" not in sections
        has_contact = "contact_information" in sections or ("@" in raw_text)
        adequate_length = len(raw_text.split()) >= 80

        sub_checks = [
            SubCheck(
                name="Has parsable sections",
                passed=has_sections,
                detail="Standard section headers (Experience, Skills, Education) are clearly structured." if has_sections else "Add clear standard headings so ATS parsers segment your resume accurately.",
            ),
            SubCheck(
                name="Contact details detectable",
                passed=has_contact,
                detail="Email or contact block detected in the main document body." if has_contact else "Include an email address and phone number in plain text at the top.",
            ),
            SubCheck(
                name="Substantial parseable content",
                passed=adequate_length,
                detail="Resume contains sufficient extractable text for ATS indexing." if adequate_length else "Extracted text is sparse; avoid image-based text or heavy multi-column graphics.",
            ),
        ]

        passed_count = sum(1 for check in sub_checks if check.passed)
        score = round((passed_count / len(sub_checks)) * 100) if sub_checks else 0

        return BaseCategoryScore(
            score=score,
            weight=self.weight,
            sub_checks=sub_checks,
            explanation="ATS score reflects how cleanly Applicant Tracking Systems can parse sections, contact details, and plain text.",
        )
