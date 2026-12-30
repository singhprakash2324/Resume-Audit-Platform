from pydantic import BaseModel

class RecommendationRequest(BaseModel):
    text: str

class RecommendationResponse(BaseModel):
    recommendation: str