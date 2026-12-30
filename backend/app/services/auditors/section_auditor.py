import re
from typing import Dict, Any

ACTION_VERBS = {
    "managed", "led", "developed", "created", "implemented", "increased",
    "reduced", "achieved", "designed", "built", "architected", "launched",
    "optimized", "automated", "engineered", "improved", "delivered", "mentored",
    "spearheaded", "collaborated", "analyzed", "streamlined", "scaled", "deployed",
    "established", "resolved", "accelerated", "transformed", "owned", "drove",
}


class SectionAuditor:
    """
    Audits specific sections of a resume based on predefined rules.
    """

    def audit_experience_section(self, text: str) -> Dict[str, Any]:
        """
        Audits the experience section for action verbs and quantifiable results.
        """
        findings = []
        if not text or not text.strip():
            findings.append({
                "type": "warning",
                "message": "No work experience content detected. Add roles, responsibilities, and measurable impact.",
            })
            return {
                "section": "Experience",
                "findings": findings,
                "summary": f"{len(findings)} suggestions for improvement found.",
            }

        lines = [line.strip() for line in text.split("\n") if line.strip()]
        cleaned_first_words = []
        for line in lines:
            stripped = re.sub(r"^[\*\-•–—\d\.\)\s]+", "", line).strip()
            if stripped:
                cleaned_first_words.append(stripped.lower().split()[0].rstrip(",.:;"))

        if not any(word in ACTION_VERBS for word in cleaned_first_words):
            findings.append({
                "type": "suggestion",
                "message": "Consider starting bullet points with strong action verbs to describe accomplishments.",
            })

        if not re.search(r"(\d+%|\$[\d,]+|\b\d+[xX]\b|\b\d+\b)", text):
            findings.append({
                "type": "suggestion",
                "message": "Include quantifiable results (e.g., 'Increased sales by 20%', 'Managed a team of 5') to demonstrate impact.",
            })

        return {
            "section": "Experience",
            "findings": findings,
            "summary": f"{len(findings)} suggestions for improvement found.",
        }

    def audit_education_section(self, text: str) -> Dict[str, Any]:
        """
        Audits the education section for key information.
        """
        findings = []
        if not text or not text.strip():
            findings.append({
                "type": "warning",
                "message": "No education details detected. Include your degree, institution, and graduation year.",
            })
            return {
                "section": "Education",
                "findings": findings,
                "summary": f"{len(findings)} suggestions for improvement found.",
            }

        text_lower = text.lower()
        if not any(term in text_lower for term in ("university", "college", "institute", "academy", "school")):
            findings.append({
                "type": "suggestion",
                "message": "Ensure your university or institution name is clearly listed.",
            })
        if not re.search(r"\b(b\.a|b\.s|b\.tech|b\.e|m\.s|m\.tech|m\.b\.a|ph\.d|bachelor|master|associate|diploma)\b", text_lower):
            findings.append({
                "type": "suggestion",
                "message": "Clearly state the degree or qualification obtained.",
            })
        if not re.search(r"\b(20\d{2}|19\d{2})\b", text_lower):
            findings.append({
                "type": "suggestion",
                "message": "Include your graduation year or expected graduation date.",
            })

        return {
            "section": "Education",
            "findings": findings,
            "summary": f"{len(findings)} suggestions for improvement found.",
        }
