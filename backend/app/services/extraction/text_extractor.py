from fastapi import HTTPException, status
from app.services.extraction.pdf_extractor import PdfExtractor
from app.services.extraction.docx_extractor import DocxExtractor


class TextExtractor:
    @staticmethod
    def extract_from_file(file_content: bytes, mime_type: str) -> str:
        """
        Extracts text from a file based on its MIME type.
        """
        try:
            if mime_type == "application/pdf":
                return PdfExtractor.extract_text(file_content)
            elif mime_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
                return DocxExtractor.extract_text(file_content)
            elif mime_type == "text/plain":
                return file_content.decode("utf-8", errors="replace").strip()
            else:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Unsupported file type for text extraction: {mime_type}",
                )
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Could not extract text from file. It may be corrupted or unreadable. Details: {e}",
            )
