from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import uuid


class AuditRequest(BaseModel):
    text: str
    section_type: Optional[str] = None
    file_type: Optional[str] = None  # e.g., 'pdf', 'docx'


class SubCheck(BaseModel):
    name: str
    passed: bool
    detail: str


class BaseCategoryScore(BaseModel):
    score: int
    weight: float
    sub_checks: List[SubCheck] = Field(default_factory=list)
    explanation: str = ""


class CategoryScores(BaseModel):
    ats_compatibility: BaseCategoryScore
    work_experience: BaseCategoryScore
    skills_relevance: BaseCategoryScore
    professional_summary: BaseCategoryScore
    keywords_optimization: BaseCategoryScore
    formatting_readability: BaseCategoryScore
    education_certifications: BaseCategoryScore
    projects_achievements: BaseCategoryScore


class FullAuditRequest(BaseModel):
    resume_id: Optional[uuid.UUID] = None
    jd_id: Optional[uuid.UUID] = None
    resume_text: Optional[str] = None
    jd_text: Optional[str] = None
    file_type: Optional[str] = "pdf"


class FullAuditResponse(BaseModel):
    audit_id: uuid.UUID
    resume_id: uuid.UUID
    jd_id: Optional[uuid.UUID] = None
    file_name: Optional[str] = None
    overall_score: int
    score_band: str
    category_scores: CategoryScores
    parsed_sections: Dict[str, Any]
    missing_sections: List[str]
    ats_analysis: Dict[str, Any]
    grammar_audit: Dict[str, Any]
    section_audits: Dict[str, Any]
    job_match: Optional[Dict[str, Any]] = None
    recommendations: Dict[str, str]
    raw_text_preview: str


class AuditHistoryItem(BaseModel):
    audit_id: uuid.UUID
    resume_id: uuid.UUID
    file_name: Optional[str] = None
    overall_score: int
    score_band: str
    has_job_description: bool
    created_at: str
