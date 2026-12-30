import magic
from fastapi import UploadFile, HTTPException, status
from app.config import settings

ALLOWED_MIME_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}

DOCX_FALLBACK_MIME_TYPES = {
    "application/zip",
    "application/x-zip-compressed",
    "application/octet-stream",
}


async def validate_file(file: UploadFile, allow_txt: bool = False):
    """
    Validates the uploaded file based on size and MIME type.
    Returns the file content as bytes and the normalized MIME type.
    """
    max_size = settings.MAX_FILE_SIZE_MB * 1024 * 1024
    if file.size is not None and file.size > max_size:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Maximum size is {settings.MAX_FILE_SIZE_MB}MB.",
        )

    file_content = await file.read()
    await file.seek(0)

    if not file_content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )

    if len(file_content) > max_size:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Maximum size is {settings.MAX_FILE_SIZE_MB}MB.",
        )

    mime_type = magic.from_buffer(file_content, mime=True)
    filename = (file.filename or "").lower()

    if mime_type in DOCX_FALLBACK_MIME_TYPES and filename.endswith(".docx"):
        mime_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

    allowed = set(ALLOWED_MIME_TYPES)
    if allow_txt:
        allowed.add("text/plain")
        if filename.endswith(".txt") and mime_type.startswith("text/"):
            mime_type = "text/plain"

    if mime_type not in allowed:
        expected = "PDF, DOCX, or TXT" if allow_txt else "PDF and DOCX"
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file type '{mime_type}'. Allowed types are {expected}.",
        )

    return file_content, mime_type
