import unittest
import uuid
from app.models.resume import Resume
from app.services.scoring.engine import ScoringEngine
from app.schemas.audit import CategoryScores

class TestScoringEngine(unittest.TestCase):

    def test_calculate_overall_score(self):
        """
        Tests the weighted average calculation of the overall score.
        """
        # Create a dummy CategoryScores object with all scores at 80
        mock_scores = {
            name: {"score": 80, "weight": config["weight"], "sub_checks": [], "explanation": ""}
            for name, config in ScoringEngine.SCORERS.items()
        }
        category_scores = CategoryScores(**mock_scores)
        
        overall_score = ScoringEngine.calculate_overall_score(category_scores)
        
        # With all scores at 80, the weighted average must also be 80
        self.assertEqual(overall_score, 80)

    def test_get_score_band(self):
        """
        Tests the score band logic.
        """
        self.assertEqual(ScoringEngine.get_score_band(95), "Excellent")
        self.assertEqual(ScoringEngine.get_score_band(85), "Very Good")
        self.assertEqual(ScoringEngine.get_score_band(75), "Good")
        self.assertEqual(ScoringEngine.get_score_band(65), "Needs Improvement")
        self.assertEqual(ScoringEngine.get_score_band(55), "Needs Significant Improvement")

    def test_run_all_scorers(self):
        """
        Tests that all scorers run and return the correct schema.
        """
        mock_resume = Resume(
            id=uuid.uuid4(),
            content_hash="testhash",
            raw_text="Experience: Led a team. Skills: Python.",
            parsed_sections={
                "work_experience": "Led a team.",
                "skills": "Python"
            }
        )
        
        category_scores = ScoringEngine.run_all_scorers(mock_resume, None)
        
        self.assertIsInstance(category_scores, CategoryScores)
        self.assertEqual(len(ScoringEngine.SCORERS), len(category_scores.model_dump()))
        self.assertTrue(category_scores.work_experience.score > 0)
        self.assertTrue(category_scores.skills_relevance.score > 0)
        # Keyword score should be 0 without a JD
        self.assertTrue(category_scores.keywords_optimization.score == 0)

if __name__ == '__main__':
    unittest.main()