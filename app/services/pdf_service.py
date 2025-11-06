import pdfplumber

def extract_pdf_text(path: str) -> str:
    """Extract text from PDF using pdfplumber."""
    text = ""
    try:
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                text += (page.extract_text() or "") + "\n\n"
    except Exception as e:
        print("pdfplumber failed:", e)
    return text.strip()
