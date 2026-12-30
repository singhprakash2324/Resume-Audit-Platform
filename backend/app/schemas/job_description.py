from .base import BaseSchema
import uuid
from typing import List

class JobDescriptionTextRequest(BaseSchema):
    text: str

class JobDescriptionResponse(BaseSchema):
    jd_id: uuid.UUID
    mandatory: List[str]
    preferred: List[str]