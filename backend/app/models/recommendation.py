from sqlalchemy import String, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base_class import Base
import uuid

class Recommendation(Base):
    __tablename__ = "recommendations"

    audit_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("audits.id"), nullable=False)
    section: Mapped[str] = mapped_column(String)
    issue_identified: Mapped[str] = mapped_column(Text)
    severity: Mapped[str] = mapped_column(String)
    original_content: Mapped[str] = mapped_column(Text)
    explanation: Mapped[str] = mapped_column(Text)
    recommended_content: Mapped[str] = mapped_column(Text)
    expected_benefit: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String, default="pending")
    
    audit: Mapped["Audit"] = relationship(back_populates="recommendations")