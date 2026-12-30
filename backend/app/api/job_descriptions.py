from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from sqlalchemy.orm import Session
from app import schemas, models
from app.dependencies import get_db
from app.utils.file_validation import validate_file
from app.utils.hashing import hash_text_content, hash_file_content
from app.services.extraction.text_extractor import TextExtractor
from app.services.jd_match.requirement_parser import RequirementParser

router = APIRouter()


@router.post("/", response_model=schemas.job_description.JobDescriptionResponse, status_code=status.HTTP_201_CREATED)
async def upload_job_description_file(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """
    Uploads a job description file (PDF, DOCX, or TXT), extracts text, parses requirements, and saves it.
    """
    file_content, mime_type = await validate_file(file, allow_txt=True)
    content_hash = hash_file_content(file_content)

    parser = RequirementParser()

    existing_jd = db.query(models.JobDescription).filter(models.JobDescription.content_hash == content_hash).first()
    if existing_jd:
        parsed = existing_jd.parsed_requirements or {
            "required_skills": sorted(parser.parse(existing_jd.raw_text)["required_skills"]),
            "keywords": sorted(parser.parse(existing_jd.raw_text)["keywords"]),
        }
        return schemas.job_description.JobDescriptionResponse(
            jd_id=existing_jd.id,
            mandatory=parsed.get("required_skills", []),
            preferred=parsed.get("keywords", []),
        )

    raw_text = TextExtractor.extract_from_file(file_content, mime_type)
    if not raw_text.strip():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Job Description has no extractable content",
        )

    parsed_sets = parser.parse(raw_text)
    parsed_requirements = {
        "required_skills": sorted(parsed_sets["required_skills"]),
        "keywords": sorted(parsed_sets["keywords"]),
    }

    new_jd = models.JobDescription(
        file_name=file.filename,
        content_hash=content_hash,
        raw_text=raw_text,
        parsed_requirements=parsed_requirements,
    )
    db.add(new_jd)
    db.commit()
    db.refresh(new_jd)

    return schemas.job_description.JobDescriptionResponse(
        jd_id=new_jd.id,
        mandatory=parsed_requirements["required_skills"],
        preferred=parsed_requirements["keywords"],
    )


@router.post("/text", response_model=schemas.job_description.JobDescriptionResponse, status_code=status.HTTP_201_CREATED)
def create_job_description_from_text(
    request: schemas.job_description.JobDescriptionTextRequest,
    db: Session = Depends(get_db),
):
    """
    Creates a job description from raw text input.
    """
    raw_text = request.text
    if not raw_text.strip():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Job Description text cannot be empty",
        )

    content_hash = hash_text_content(raw_text)
    parser = RequirementParser()

    existing_jd = db.query(models.JobDescription).filter(models.JobDescription.content_hash == content_hash).first()
    if existing_jd:
        parsed = existing_jd.parsed_requirements or {
            "required_skills": sorted(parser.parse(existing_jd.raw_text)["required_skills"]),
            "keywords": sorted(parser.parse(existing_jd.raw_text)["keywords"]),
        }
        return schemas.job_description.JobDescriptionResponse(
            jd_id=existing_jd.id,
            mandatory=parsed.get("required_skills", []),
            preferred=parsed.get("keywords", []),
        )

    parsed_sets = parser.parse(raw_text)
    parsed_requirements = {
        "required_skills": sorted(parsed_sets["required_skills"]),
        "keywords": sorted(parsed_sets["keywords"]),
    }

    new_jd = models.JobDescription(
        content_hash=content_hash,
        raw_text=raw_text,
        parsed_requirements=parsed_requirements,
    )
    db.add(new_jd)
    db.commit()
    db.refresh(new_jd)

    return schemas.job_description.JobDescriptionResponse(
        jd_id=new_jd.id,
        mandatory=parsed_requirements["required_skills"],
        preferred=parsed_requirements["keywords"],
    )
