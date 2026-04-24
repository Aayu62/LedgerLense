import pdfplumber
import fitz  # PyMuPDF fallback
from pathlib import Path


def extract_text(file_path: str) -> str:
    """Extract raw text from PDF using pdfplumber, fallback to PyMuPDF."""
    text = _extract_pdfplumber(file_path)
    if not text or len(text.strip()) < 50:
        text = _extract_pymupdf(file_path)
    return text.strip()


def _extract_pdfplumber(file_path: str) -> str:
    try:
        with pdfplumber.open(file_path) as pdf:
            return "\n".join(
                page.extract_text() or "" for page in pdf.pages
            )
    except Exception:
        return ""


def _extract_pymupdf(file_path: str) -> str:
    try:
        doc = fitz.open(file_path)
        text = "\n".join(page.get_text() for page in doc)
        doc.close()
        return text
    except Exception:
        return ""
