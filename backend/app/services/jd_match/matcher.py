from typing import Dict, List, Set, Any

class JdMatcher:
    """
    Matches a resume against job description requirements.
    """
    def match(self, resume_skills: Set[str], jd_requirements: Dict[str, Set[str]]) -> Dict[str, Any]:
        """
        Compares resume skills with JD requirements and calculates a match score.
        """
        required_skills = jd_requirements.get("required_skills", set())
        
        if not required_skills:
            return {
                "match_score": 0,
                "matched_skills": [],
                "missing_skills": list(required_skills),
                "summary": "No required skills found in the job description to match against."
            }

        matched_skills = resume_skills.intersection(required_skills)
        missing_skills = required_skills.difference(resume_skills)
        
        match_score = (len(matched_skills) / len(required_skills)) * 100 if required_skills else 0
        
        summary = f"The resume matches {len(matched_skills)} out of {len(required_skills)} required skills."

        return {
            "match_score": round(match_score),
            "matched_skills": sorted(list(matched_skills)),
            "missing_skills": sorted(list(missing_skills)),
            "summary": summary
        }