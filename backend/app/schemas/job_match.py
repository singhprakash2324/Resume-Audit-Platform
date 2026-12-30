from pydantic import BaseModel
from typing import List, Set

class JobMatchRequest(BaseModel):
    resume_text: str
    job_description_text: str

class JobMatchResponse(BaseModel):
    match_score: int
    matched_skills: List[str]
    missing_skills: List[str]
    summary: str