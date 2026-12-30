import re
from typing import Dict, Set

KNOWN_SKILLS: Set[str] = {
    "python", "java", "c++", "c#", "go", "rust", "typescript", "javascript",
    "react", "next.js", "angular", "vue", "node.js", "express",
    "fastapi", "django", "flask", "spring", "graphql", "rest",
    "sql", "postgresql", "mysql", "nosql", "mongodb", "redis",
    "docker", "kubernetes", "aws", "azure", "gcp", "terraform", "linux", "git", "ci/cd",
    "pytorch", "tensorflow", "scikit-learn", "pandas", "numpy", "llm", "nlp",
    "html", "css", "tailwind", "chakra ui", "figma",
}

SOFT_KEYWORDS: Set[str] = {
    "agile", "scrum", "communication", "teamwork", "problem-solving",
    "leadership", "mentoring", "architecture", "scalability", "microservices",
    "testing", "security", "performance", "observability", "collaboration",
}


class RequirementParser:
    """
    Parses a job description to extract key requirements.
    """

    @staticmethod
    def extract_skills(text: str) -> Set[str]:
        text_lower = text.lower()
        found: Set[str] = set()
        for skill in KNOWN_SKILLS:
            # Handle skills with special symbols like c++, c#, .js, ci/cd cleanly
            pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"
            if re.search(pattern, text_lower):
                found.add(skill)
        return found

    def parse(self, jd_text: str) -> Dict[str, Set[str]]:
        """
        Extracts skills and keywords from the job description text.
        """
        jd_text_lower = jd_text.lower()
        found_skills = self.extract_skills(jd_text_lower)

        other_keywords: Set[str] = set()
        for kw in SOFT_KEYWORDS:
            if re.search(r"(?<!\w)" + re.escape(kw) + r"(?!\w)", jd_text_lower):
                other_keywords.add(kw)

        return {
            "required_skills": found_skills,
            "keywords": other_keywords,
        }
