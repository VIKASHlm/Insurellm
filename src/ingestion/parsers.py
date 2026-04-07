from typing import Dict
import fitz  # PyMuPDF


def parse_pdf_text_only(file_path: str) -> str:
    """
    Extract full text from a PDF (text only).
    """
    doc = fitz.open(file_path)
    full_text = []

    for page in doc:
        text = page.get_text("text")
        if text.strip():
            full_text.append(text)

    return "\n".join(full_text)
