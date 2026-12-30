from .base import BaseSchema
import uuid
from typing import List, Dict, Any

class ResumeUploadResponse(BaseSchema):
    resume_id: uuid.UUID
    parsed_sections: Dict[str, Any]
    missing_sections: List[str]

class ResumeTextRequest(BaseSchema):
    text: str