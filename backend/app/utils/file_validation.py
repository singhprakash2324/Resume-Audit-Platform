from fastapi import UploadFile, HTTPException, status
from app.config import settings

try:
    import magic
except Exception:
    magic = None

PDF_MIME = "application/pdf"
DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

ALLOWED_MIME_TYPES = {
    PDF_MIME,
    DOCX_MIME,
}

DOCX_FALLBACK_MIME_TYPES = {
    "application/zip",
    "application/x-zip-compressed",
    "application/octet-stream",
}


def _detect_mime_type(file_content: bytes, filename: str) -> str:
    """Detects MIME type via libmagic when available, with magic-byte fallback."""
    if magic is not None:
        try:
            detected = magic.from_buffer(file_content, mime=True)
            if detected in DOCX_FALLBACK_MIME_TYPES and filename.endswith(".docx"):
                return DOCX_MIME
            if filename.endswith(".txt") and detected.startswith("text/"):
                return "text/plain"
            return detected
        except Exception:
            pass

    if file_content.startswith(b"%PDF-"):
        return PDF_MIME
    if file_content.startswith(b"PK\x03\x04") and filename.endswith(".docx"):
        return DOCX_MIME
    if filename.endswith(".txt"):
        try:
            file_content.decode("utf-8")
            return "text/plain"
        except UnicodeDecodeError:
            pass
    return "application/octet-stream"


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

    filename = (file.filename or "").lower()
    mime_type = _detect_mime_type(file_content, filename)

    allowed = set(ALLOWED_MIME_TYPES)
    if allow_txt:
        allowed.add("text/plain")

    if mime_type not in allowed:
        expected = "PDF, DOCX, or TXT" if allow_txt else "PDF and DOCX"
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file type '{mime_type}'. Allowed types are {expected}.",
        )

    return file_content, mime_type
