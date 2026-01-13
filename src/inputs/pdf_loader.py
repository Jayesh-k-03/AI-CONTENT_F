import io
from pypdf import PdfReader

def extract_text_from_pdf(file_input) -> str:
    """
    Extracts text from a PDF file (path or file-like object).
    """
    try:
        reader = PdfReader(file_input)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
    except Exception as e:
        print(f"Error extracting PDF text: {e}")
        raise e
