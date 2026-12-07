
from io import BytesIO
from pypdf import PdfReader


def extract_resume_text(uploaded_file):
    try:
        pdf = PdfReader(BytesIO(uploaded_file.getvalue()))

        text = ""

        for page in pdf.pages:
            page_text = page.extract_text() or ""
            text += page_text + "\n"

        if not text.strip():
            return None

        return text[:12000]

    except Exception as e:
        return f"ERROR: {str(e)}"
