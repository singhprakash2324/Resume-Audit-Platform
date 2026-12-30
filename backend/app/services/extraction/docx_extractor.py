import docx
import io

class DocxExtractor:
    @staticmethod
    def extract_text(file_content: bytes) -> str:
        """
        Extracts text from a DOCX file's content.
        """
        text = ""
        try:
            with io.BytesIO(file_content) as docx_file:
                document = docx.Document(docx_file)
                for para in document.paragraphs:
                    text += para.text + "\n"
            return text.strip()
        except Exception as e:
            raise ValueError(f"Failed to parse DOCX content: {e}")