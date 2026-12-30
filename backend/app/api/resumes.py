from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from sqlalchemy.orm import Session
from app import schemas, models
from app.dependencies import get_db
from app.utils.file_validation import validate_file
from app.utils.hashing import hash_text_content, hash_file_content
from app.services.extraction.text_extractor import TextExtractor
from app.services.extraction.section_detector import SectionDetector
from app.storage.local import storage_client

router = APIRouter()

@router.post("/upload", response_model=schemas.resume.ResumeUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Uploads a resume file (PDF or DOCX), extracts text, parses sections,
    and saves the resume record to the database.
    """
    file_content, mime_type = await validate_file(file)
    
    content_hash = hash_file_content(file_content)
    
    # Check if a resume with the same content already exists
    existing_resume = db.query(models.Resume).filter(models.Resume.content_hash == content_hash).first()
    if existing_resume:
        return schemas.resume.ResumeUploadResponse(
            resume_id=existing_resume.id,
            parsed_sections=existing_resume.parsed_sections or {},
            missing_sections=existing_resume.missing_sections or []
        )

    # Extract text and parse sections
    raw_text = TextExtractor.extract_from_file(file_content, mime_type)
    if not raw_text.strip():
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Resume has no extractable content")
        
    parsed_sections, missing_sections = SectionDetector.parse_sections(raw_text)
    
    # Save file to storage
    file_path = await storage_client.save_file(file_content, file.filename or "resume.pdf")

    # Create new resume record
    new_resume = models.Resume(
        file_name=file.filename,
        file_path=file_path,
        content_hash=content_hash,
        raw_text=raw_text,
        parsed_sections=parsed_sections,
        missing_sections=missing_sections
        # owner_id would be set here if authentication was implemented
    )
    db.add(new_resume)
    db.commit()
    db.refresh(new_resume)
    
    return schemas.resume.ResumeUploadResponse(
        resume_id=new_resume.id,
        parsed_sections=new_resume.parsed_sections,
        missing_sections=new_resume.missing_sections
    )

@router.post("/text", response_model=schemas.resume.ResumeUploadResponse, status_code=status.HTTP_201_CREATED)
def create_resume_from_text(
    request: schemas.resume.ResumeTextRequest,
    db: Session = Depends(get_db)
):
    """
    Creates a resume from raw text input.
    """
    raw_text = request.text
    if not raw_text.strip():
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Resume text cannot be empty")

    content_hash = hash_text_content(raw_text)
    
    existing_resume = db.query(models.Resume).filter(models.Resume.content_hash == content_hash).first()
    if existing_resume:
        return schemas.resume.ResumeUploadResponse(
            resume_id=existing_resume.id,
            parsed_sections=existing_resume.parsed_sections or {},
            missing_sections=existing_resume.missing_sections or []
        )
        
    parsed_sections, missing_sections = SectionDetector.parse_sections(raw_text)
    
    new_resume = models.Resume(
        content_hash=content_hash,
        raw_text=raw_text,
        parsed_sections=parsed_sections,
        missing_sections=missing_sections
    )
    db.add(new_resume)
    db.commit()
    db.refresh(new_resume)
    
    return schemas.resume.ResumeUploadResponse(
        resume_id=new_resume.id,
        parsed_sections=new_resume.parsed_sections,
        missing_sections=new_resume.missing_sections
    )