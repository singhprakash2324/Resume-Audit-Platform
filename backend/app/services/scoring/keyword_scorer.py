from app.models.resume import Resume
from app.models.job_description import JobDescription
from app.schemas.audit import BaseCategoryScore, SubCheck
from app.services.jd_match.requirement_parser import RequirementParser


class KeywordScorer:
    def __init__(self, resume: Resume, jd: JobDescription | None):
        self.resume = resume
        self.jd = jd
        self.weight = 0.10

    def score(self) -> BaseCategoryScore:
        if not self.jd:
            return BaseCategoryScore(
                score=0,
                weight=self.weight,
                sub_checks=[
                    SubCheck(
                        name="Job Description provided",
                        passed=False,
                        detail="Add a target job description to unlock keyword alignment scoring.",
                    )
                ],
                explanation="Keyword optimization score requires a job description for comparison.",
            )

        parser = RequirementParser()
        jd_reqs = parser.parse(self.jd.raw_text or "")
        target_terms = jd_reqs["required_skills"] | jd_reqs["keywords"]
        resume_terms = RequirementParser.extract_skills(self.resume.raw_text or "")
        resume_lower = (self.resume.raw_text or "").lower()
        found_terms = {t for t in target_terms if t in resume_terms or t in resume_lower}

        if not target_terms:
            return BaseCategoryScore(
                score=50,
                weight=self.weight,
                sub_checks=[
                    SubCheck(
                        name="Job Description keywords extracted",
                        passed=True,
                        detail="Job description analyzed; add explicit technical terms for sharper matching.",
                    )
                ],
                explanation="Keyword score evaluates overlap with target job description terminology.",
            )

        score = round((len(found_terms) / len(target_terms)) * 100)

        return BaseCategoryScore(
            score=score,
            weight=self.weight,
            sub_checks=[
                SubCheck(
                    name="Matches target JD keywords",
                    passed=score >= 50,
                    detail=f"Matched {len(found_terms)} of {len(target_terms)} extracted JD skills & keywords.",
                )
            ],
            explanation="Keyword score measures how well your resume aligns with the required skills and terminology in the job description.",
        )
