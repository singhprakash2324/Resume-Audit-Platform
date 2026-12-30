from typing import Dict
from app.models.resume import Resume
from app.models.job_description import JobDescription
from app.schemas.audit import CategoryScores, BaseCategoryScore
from .ats_scorer import AtsScorer
from .experience_scorer import ExperienceScorer
from .skills_scorer import SkillsScorer
from .summary_scorer import SummaryScorer
from .keyword_scorer import KeywordScorer
from .formatting_scorer import FormattingScorer
from .education_scorer import EducationScorer
from .projects_scorer import ProjectsScorer

class ScoringEngine:
    SCORERS = {
        "ats_compatibility": {"scorer": AtsScorer, "weight": 0.20},
        "work_experience": {"scorer": ExperienceScorer, "weight": 0.20},
        "skills_relevance": {"scorer": SkillsScorer, "weight": 0.15},
        "professional_summary": {"scorer": SummaryScorer, "weight": 0.10},
        "keywords_optimization": {"scorer": KeywordScorer, "weight": 0.10},
        "formatting_readability": {"scorer": FormattingScorer, "weight": 0.10},
        "education_certifications": {"scorer": EducationScorer, "weight": 0.05},
        "projects_achievements": {"scorer": ProjectsScorer, "weight": 0.10},
    }

    @classmethod
    def calculate_overall_score(cls, category_scores: CategoryScores) -> int:
        """Calculates the weighted overall score."""
        total_score = 0
        for category_name, details in cls.SCORERS.items():
            category_score_obj = getattr(category_scores, category_name)
            total_score += category_score_obj.score * details["weight"]
        return round(total_score)

    @classmethod
    def get_score_band(cls, score: int) -> str:
        """Determines the score band based on the overall score."""
        if score >= 90:
            return "Excellent"
        elif score >= 80:
            return "Very Good"
        elif score >= 70:
            return "Good"
        elif score >= 60:
            return "Needs Improvement"
        else:
            return "Needs Significant Improvement"

    @classmethod
    def run_all_scorers(
        cls, resume: Resume, jd: JobDescription | None
    ) -> CategoryScores:
        """
        Runs all registered scorers and returns a dictionary of their results.
        """
        results: Dict[str, BaseCategoryScore] = {}
        for name, config in cls.SCORERS.items():
            scorer_instance = config["scorer"](resume, jd)
            results[name] = scorer_instance.score()
        
        return CategoryScores(**results)