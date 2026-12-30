from fastapi import APIRouter, Depends
from ..schemas.recommendation import RecommendationRequest, RecommendationResponse
from ..services.ai.recommendation_builder import RecommendationBuilder
from ..services.ai.client import AIClient

router = APIRouter()

def get_recommendation_builder() -> RecommendationBuilder:
    ai_client = AIClient()
    return RecommendationBuilder(ai_client)

@router.post("/recommendations/summary", response_model=RecommendationResponse, tags=["Recommendations"])
def recommend_summary(
    request: RecommendationRequest,
    builder: RecommendationBuilder = Depends(get_recommendation_builder)
):
    """
    Generates AI-powered recommendations for the resume summary.
    """
    recommendation = builder.get_summary_recommendation(request.text)
    return {"recommendation": recommendation}

@router.post("/recommendations/experience", response_model=RecommendationResponse, tags=["Recommendations"])
def recommend_experience(
    request: RecommendationRequest,
    builder: RecommendationBuilder = Depends(get_recommendation_builder)
):
    """
    Generates AI-powered recommendations for the experience section.
    """
    recommendation = builder.get_experience_recommendation(request.text)
    return {"recommendation": recommendation}

@router.post("/recommendations/skills", response_model=RecommendationResponse, tags=["Recommendations"])
def recommend_skills(
    request: RecommendationRequest,
    builder: RecommendationBuilder = Depends(get_recommendation_builder)
):
    """
    Generates AI-powered recommendations for the skills section.
    """
    recommendation = builder.get_skills_recommendation(request.text)
    return {"recommendation": recommendation}