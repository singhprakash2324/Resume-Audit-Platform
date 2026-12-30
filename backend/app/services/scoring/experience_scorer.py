import re
from app.models.resume import Resume
from app.models.job_description import JobDescription
from app.schemas.audit import BaseCategoryScore, SubCheck
from app.services.auditors.section_auditor import ACTION_VERBS


class ExperienceScorer:
    def __init__(self, resume: Resume, jd: JobDescription | None):
        self.resume = resume
        self.jd = jd
        self.weight = 0.20

    def score(self) -> BaseCategoryScore:
        sections = self.resume.parsed_sections or {}
        experience_text = sections.get("work_experience", "")
        exp_lower = experience_text.lower()

        has_action_verbs = any(
            re.search(r"\b" + re.escape(verb) + r"\b", exp_lower) for verb in ACTION_VERBS
        )
        has_metrics = bool(re.search(r"(\d+%|\$[\d,]+|\b\d+[xX]\b|\b\d+\+?)", experience_text))

        checks = [
            SubCheck(
                name="Experience section exists",
                passed=bool(experience_text.strip()),
                detail="The resume contains a dedicated work experience section.",
            ),
            SubCheck(
                name="Uses strong action verbs",
                passed=has_action_verbs,
                detail="Experience descriptions begin with impactful action verbs.",
            ),
            SubCheck(
                name="Includes quantifiable metrics",
                passed=has_metrics,
                detail="Quantifiable results (%, $, counts, multipliers) demonstrate measurable impact.",
            ),
        ]

        passed_count = sum(1 for check in checks if check.passed)
        score = round((passed_count / len(checks)) * 100) if checks else 0

        return BaseCategoryScore(
            score=score,
            weight=self.weight,
            sub_checks=checks,
            explanation="Experience score reflects the presence, action-orientation, and measurable impact of your work history.",
        )
