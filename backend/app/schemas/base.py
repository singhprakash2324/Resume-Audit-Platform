import pydantic
import uuid
from datetime import datetime

class BaseSchema(pydantic.BaseModel):
    class Config:
        from_attributes = True
        populate_by_name = True
        use_enum_values = True

class BaseSchemaWithId(BaseSchema):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime