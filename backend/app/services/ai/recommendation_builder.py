from .client import AIClient
from .prompts.summary_rewrite import get_summary_rewrite_prompt
from .prompts.experience_rewrite import get_experience_rewrite_prompt
from .prompts.skills_rewrite import get_skills_rewrite_prompt

class RecommendationBuilder:
    """
    Builds AI-powered recommendations for resume improvement.
    """
    def __init__(self, ai_client: AIClient):
        self.ai_client = ai_client

    def get_summary_recommendation(self, summary_text: str) -> str:
        prompt = get_summary_rewrite_prompt(summary_text)
        return self.ai_client.generate(prompt)

    def get_experience_recommendation(self, experience_text: str) -> str:
        prompt = get_experience_rewrite_prompt(experience_text)
        return self.ai_client.generate(prompt)

    def get_skills_recommendation(self, skills_text: str) -> str:
        prompt = get_skills_rewrite_prompt(skills_text)
        return self.ai_client.generate(prompt)