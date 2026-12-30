import pdfplumber
import io

class PdfExtractor:
    @staticmethod
    def extract_text(file_content: bytes) -> str:
        """
        Extracts text from a PDF file's content.
        """
        text = ""
        with io.BytesIO(file_content) as pdf_file:
            try:
                with pdfplumber.open(pdf_file) as pdf:
                    for page in pdf.pages:
                        page_text = page.extract_text(x_tolerance=2, y_tolerance=2)
                        if page_text:
                            text += page_text + "\n"
                return text.strip()
            except Exception as e:
                # Fallback for corrupted or complex PDFs
                # A more robust solution might try OCR here
                raise ValueError(f"Failed to parse PDF content: {e}")