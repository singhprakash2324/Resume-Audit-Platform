import re
from app.config import settings
from app.services.ai.prompts.summary_rewrite import get_summary_rewrite_prompt
from app.services.ai.prompts.experience_rewrite import get_experience_rewrite_prompt
from app.services.ai.prompts.skills_rewrite import get_skills_rewrite_prompt


class AIClient:
    """
    Client for generating resume improvement recommendations.
    Uses OpenAI when a valid API key is configured, and falls back to
    deterministic, context-aware coaching suggestions otherwise.
    """

    def __init__(self):
        api_key = settings.OPENAI_API_KEY
        self.has_live_key = bool(
            api_key and not api_key.startswith("sk-...") and len(api_key) > 20
        )
        self.client = None
        if self.has_live_key:
            try:
                from openai import OpenAI
                self.client = OpenAI(api_key=api_key)
            except Exception:
                self.client = None

    def generate(self, prompt: str, max_tokens: int = 300) -> str:
        if self.client is not None:
            try:
                response = self.client.chat.completions.create(
                    model=settings.AI_MODEL_NAME,
                    messages=[
                        {"role": "system", "content": "You are an expert executive resume reviewer and ATS specialist."},
                        {"role": "user", "content": prompt},
                    ],
                    max_tokens=max_tokens,
                    temperature=0.4,
                )
                return response.choices[0].message.content or ""
            except Exception:
                pass

        return self._fallback_suggestion(prompt)

    @staticmethod
    def _fallback_suggestion(prompt: str) -> str:
        lower = prompt.lower()
        if "professional summary" in lower:
            if "original summary:" in lower:
                body = prompt.split("Original Summary:")[-1].split("Rewritten Summary:")[0].strip()
                if not body:
                    return (
                        "Add a 3-line summary at the top: [Role Title] with [X+ years] experience in [Top 2-3 Skills], "
                        "delivering [quantifiable outcome, e.g., '35% faster API latency']. Tailor keywords directly to your target role."
                    )
                word_count = len(body.split())
                tips = []
                if word_count > 80:
                    tips.append(f"Trim from {word_count} words to 45–70 words for quick recruiter scanning.")
                if not re.search(r"\d+", body):
                    tips.append("Anchor the summary with at least one metric (years of experience, scale, or % impact).")
                if re.search(r"\b(i|my|me)\b", body, re.IGNORECASE):
                    tips.append("Remove first-person pronouns ('I', 'my') for a tighter executive tone.")
                if not tips:
                    tips.append("Strong baseline summary! Align the opening role title and top 3 skills to match the target JD.")
                return " ".join(tips)
        if "job experience" in lower:
            body = prompt.split("Original Experience:")[-1].split("Rewritten Experience:")[0].strip()
            if not body:
                return (
                    "Add structured Work Experience entries using the XYZ formula: "
                    "'Accomplished [X] as measured by [Y], by doing [Z].' Start every bullet with a strong action verb."
                )
            tips = []
            if not re.search(r"(\d+%|\$[\d,]+|\b\d+[xX]\b|\b\d+\b)", body):
                tips.append("Quantify impact with numbers (%, latency reduction, revenue, team size, or user scale).")
            if re.search(r"\b(responsible for|worked on|helped with)\b", body, re.IGNORECASE):
                tips.append("Replace passive phrases ('responsible for', 'worked on') with 'Architected', 'Engineered', 'Led', or 'Automated'.")
            if not tips:
                tips.append("Good action-oriented bullets! Highlight system scale, ownership scope, and business outcomes at the front of each bullet.")
            return " ".join(tips)
        if "list of skills" in lower:
            body = prompt.split("Original Skills:")[-1].split("Organized and Enhanced Skills:")[0].strip()
            if not body:
                return (
                    "Add a categorized Skills section grouped into: Languages, Frameworks & Libraries, Cloud & DevOps, and Databases "
                    "so both ATS parsers and hiring managers can scan competencies in under 5 seconds."
                )
            return (
                "Group your skills into clear categories (e.g., Languages, Frameworks, Cloud/Infrastructure, Data) "
                "and place your strongest target-role skills first for higher ATS relevance."
            )
        return "Review section clarity, front-load action verbs, and include measurable outcomes aligned to your target role."
