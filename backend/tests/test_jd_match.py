import unittest
from app.services.jd_match.requirement_parser import RequirementParser
from app.services.jd_match.matcher import JdMatcher

class TestJdMatching(unittest.TestCase):

    def setUp(self):
        self.parser = RequirementParser()
        self.matcher = JdMatcher()

    def test_requirement_parser(self):
        jd_text = "We are looking for a Python developer with experience in FastAPI and SQL. Knowledge of Docker is a plus."
        requirements = self.parser.parse(jd_text)
        self.assertIn("python", requirements["required_skills"])
        self.assertIn("fastapi", requirements["required_skills"])
        self.assertIn("sql", requirements["required_skills"])
        self.assertIn("docker", requirements["required_skills"])

    def test_matcher(self):
        resume_skills = {"python", "fastapi", "git"}
        jd_requirements = {
            "required_skills": {"python", "fastapi", "sql", "docker"},
            "keywords": {"agile"}
        }
        
        result = self.matcher.match(resume_skills, jd_requirements)
        
        self.assertEqual(result["match_score"], 50)
        self.assertEqual(len(result["matched_skills"]), 2)
        self.assertEqual(len(result["missing_skills"]), 2)
        self.assertIn("python", result["matched_skills"])
        self.assertIn("sql", result["missing_skills"])

if __name__ == '__main__':
    unittest.main()