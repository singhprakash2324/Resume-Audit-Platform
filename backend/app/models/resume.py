from sqlalchemy import String, Text, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base_class import Base
import uuid
from typing import List

class Resume(Base):
    __tablename__ = "resumes"

    owner_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=True)
    file_name: Mapped[str] = mapped_column(String, nullable=True)
    file_path: Mapped[str] = mapped_column(String, nullable=True)
    content_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    raw_text: Mapped[str] = mapped_column(Text, nullable=False)
    parsed_sections: Mapped[dict] = mapped_column(JSON, nullable=True)
    missing_sections: Mapped[list] = mapped_column(JSON, nullable=True)

    owner: Mapped["User"] = relationship(back_populates="resumes")
    audits: Mapped[List["Audit"]] = relationship(back_populates="resume")