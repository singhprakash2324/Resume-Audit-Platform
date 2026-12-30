from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import uuid

from app import models
from app.dependencies import get_db
from app.pipeline.audit_pipeline import AuditPipeline
from ..services.auditors.section_auditor import SectionAuditor
from ..services.auditors.ats_analyzer import ATSAnalyzer
from ..services.auditors.grammar_auditor import GrammarAuditor
from ..schemas.audit import (
    AuditRequest,
    FullAuditRequest,
    FullAuditResponse,
    AuditHistoryItem,
    CategoryScores,
)

router = APIRouter()


@router.post("/audit/full", response_model=FullAuditResponse, tags=["Audits"])
def run_full_audit(
    request: FullAuditRequest,
    db: Session = Depends(get_db),
):
    """
    Runs a complete resume audit (scoring engine, ATS, grammar, section checks,
    optional JD match, and tailored recommendations) and persists the result.
    """
    resume = None
    if request.resume_id:
        resume = db.query(models.Resume).filter(models.Resume.id == request.resume_id).first()
        if not resume:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Resume not found.",
            )
    elif request.resume_text and request.resume_text.strip():
        resume = AuditPipeline.get_or_create_resume_from_text(db, request.resume_text.strip())
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Either resume_id or non-empty resume_text must be provided.",
        )

    jd = None
    if request.jd_id:
        jd = db.query(models.JobDescription).filter(models.JobDescription.id == request.jd_id).first()
        if not jd:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job description not found.",
            )
    elif request.jd_text and request.jd_text.strip():
        jd = AuditPipeline.get_or_create_jd_from_text(db, request.jd_text.strip())

    return AuditPipeline.run(db, resume=resume, jd=jd, file_type=request.file_type)


@router.get("/audits/history", response_model=List[AuditHistoryItem], tags=["Audits"])
def list_audit_history(
    limit: int = 10,
    db: Session = Depends(get_db),
):
    """
    Returns recent persisted audits ordered by newest first.
    """
    audits = (
        db.query(models.Audit)
        .order_by(models.Audit.created_at.desc())
        .limit(min(max(limit, 1), 50))
        .all()
    )
    items: List[AuditHistoryItem] = []
    for audit in audits:
        items.append(
            AuditHistoryItem(
                audit_id=audit.id,
                resume_id=audit.resume_id,
                file_name=(audit.resume.file_name if audit.resume else None) or "Pasted Resume",
                overall_score=audit.overall_score,
                score_band=audit.score_band,
                has_job_description=audit.job_description_id is not None,
                created_at=audit.created_at.isoformat() if audit.created_at else "",
            )
        )
    return items


@router.get("/audits/{audit_id}", response_model=FullAuditResponse, tags=["Audits"])
def get_audit_by_id(
    audit_id: uuid.UUID,
    db: Session = Depends(get_db),
):
    """
    Retrieves a previously persisted full audit report by ID.
    """
    audit = db.query(models.Audit).filter(models.Audit.id == audit_id).first()
    if not audit:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Audit not found.")

    payload = audit.full_result or {}
    raw_text = audit.resume.raw_text if audit.resume else ""
    preview = raw_text[:1200] + ("..." if len(raw_text) > 1200 else "")

    return FullAuditResponse(
        audit_id=audit.id,
        resume_id=audit.resume_id,
        jd_id=audit.job_description_id,
        file_name=(audit.resume.file_name if audit.resume else None) or "Pasted Resume",
        overall_score=audit.overall_score,
        score_band=audit.score_band,
        category_scores=CategoryScores(**payload["category_scores"]),
        parsed_sections=payload.get("parsed_sections", {}),
        missing_sections=payload.get("missing_sections", []),
        ats_analysis=payload.get("ats_analysis", {}),
        grammar_audit=payload.get("grammar_audit", {}),
        section_audits=payload.get("section_audits", {}),
        job_match=payload.get("job_match"),
        recommendations=payload.get("recommendations", {}),
        raw_text_preview=preview,
    )


@router.post("/audit/section", tags=["Audits"])
def audit_section(
    request: AuditRequest,
    auditor: SectionAuditor = Depends(SectionAuditor),
):
    """
    Runs a rule-based audit on a specific section of the resume.
    """
    if request.section_type == "experience":
        return auditor.audit_experience_section(request.text)
    elif request.section_type == "education":
        return auditor.audit_education_section(request.text)
    else:
        raise HTTPException(status_code=400, detail="Section type not supported for audit.")


@router.post("/audit/ats", tags=["Audits"])
def audit_ats(
    request: AuditRequest,
    analyzer: ATSAnalyzer = Depends(ATSAnalyzer),
):
    """
    Analyzes the resume for ATS compatibility.
    """
    return analyzer.analyze(request.text, request.file_type or "pdf")


@router.post("/audit/grammar", tags=["Audits"])
def audit_grammar(
    request: AuditRequest,
    auditor: GrammarAuditor = Depends(GrammarAuditor),
):
    """
    Audits the resume text for grammar and spelling errors.
    """
    return auditor.audit(request.text)
