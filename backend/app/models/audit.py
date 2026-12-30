from sqlalchemy import String, Text, Integer, Float, JSON, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base_class import Base
import uuid
from typing import List

class Audit(Base):
    __tablename__ = "audits"

    resume_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("resumes.id"), nullable=False)
    job_description_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("job_descriptions.id"), nullable=True)
    
    overall_score: Mapped[int] = mapped_column(Integer)
    score_band: Mapped[str] = mapped_column(String)
    
    full_result: Mapped[dict] = mapped_column(JSON, nullable=False)

    resume: Mapped["Resume"] = relationship(back_populates="audits")
    job_description: Mapped["JobDescription"] = relationship(back_populates="audits")
    
    category_scores: Mapped[List["CategoryScore"]] = relationship(back_populates="audit", cascade="all, delete-orphan")
    section_scores: Mapped[List["SectionScore"]] = relationship(back_populates="audit", cascade="all, delete-orphan")
    job_match: Mapped["JobMatch"] = relationship(back_populates="audit", uselist=False, cascade="all, delete-orphan")
    recommendations: Mapped[List["Recommendation"]] = relationship(back_populates="audit", cascade="all, delete-orphan")

class CategoryScore(Base):
    __tablename__ = "category_scores"
    
    audit_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("audits.id"), nullable=False)
    category_name: Mapped[str] = mapped_column(String, nullable=False)
    score: Mapped[int] = mapped_column(Integer)
    weight: Mapped[float] = mapped_column(Float)
    explanation: Mapped[str] = mapped_column(Text)
    sub_checks: Mapped[list] = mapped_column(JSON)

    audit: Mapped["Audit"] = relationship(back_populates="category_scores")

class SectionScore(Base):
    __tablename__ = "section_scores"

    audit_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("audits.id"), nullable=False)
    section_name: Mapped[str] = mapped_column(String, nullable=False)
    score: Mapped[int] = mapped_column(Integer)
    issues: Mapped[list] = mapped_column(JSON)

    audit: Mapped["Audit"] = relationship(back_populates="section_scores")

class JobMatch(Base):
    __tablename__ = "job_matches"

    audit_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("audits.id"), nullable=False, unique=True)
    match_score: Mapped[int] = mapped_column(Integer)
    matched_keywords: Mapped[list] = mapped_column(JSON)
    missing_keywords: Mapped[list] = mapped_column(JSON)
    
    audit: Mapped["Audit"] = relationship(back_populates="job_match")