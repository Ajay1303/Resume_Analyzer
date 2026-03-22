"""
Parses PDF and DOCX resume files into raw cleaned text.
Supports:
  - PDF  : via PyMuPDF (fitz) with pdfplumber fallback
  - DOCX : via python-docx
"""
import re
import logging
from pathlib import Path
import fitz  # PyMuPDF
import pdfplumber
from docx import Document

logger = logging.getLogger(__name__)


def parse_resume(file_path: str) -> str:
    """
    Extract and clean text from a PDF or DOCX resume file.

    Args:
        file_path: Absolute path to the uploaded file

    Returns:
        Cleaned plain text string

    Raises:
        ValueError: If file type is unsupported or text extraction fails
    """
    path = Path(file_path)
    ext = path.suffix.lower()

    if ext == ".pdf":
        text = _parse_pdf(str(path))
    elif ext == ".docx":
        text = _parse_docx(str(path))
    else:
        raise ValueError(f"Unsupported file type: {ext}. Only PDF and DOCX are allowed.")

    cleaned = _clean_text(text)

    if not cleaned.strip():
        raise ValueError("Resume appears to be empty or could not be parsed.")

    return cleaned


def _parse_pdf(path: str) -> str:
    """Extract text from PDF using PyMuPDF, fall back to pdfplumber."""
    text = ""
    try:
        doc = fitz.open(path)
        for page in doc:
            text += page.get_text()
        doc.close()
        if text.strip():
            return text
    except Exception as e:
        logger.warning(f"PyMuPDF failed: {e}, trying pdfplumber...")

    # Fallback to pdfplumber
    try:
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + "\n"
    except Exception as e:
        raise ValueError(f"Failed to parse PDF: {e}")

    return text


def _parse_docx(path: str) -> str:
    """Extract text from DOCX using python-docx."""
    try:
        doc = Document(path)
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        return "\n".join(paragraphs)
    except Exception as e:
        raise ValueError(f"Failed to parse DOCX: {e}")


def _clean_text(text: str) -> str:
    """Remove extra whitespace and normalize formatting."""
    text = re.sub(r'\r\n', '\n', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r'[ \t]{2,}', ' ', text)
    text = re.sub(r'[^\x00-\x7F]+', ' ', text)  # Remove non-ASCII
    return text.strip()
