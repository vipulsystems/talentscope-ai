import os
import re
import pdfplumber
import docx
import logging

logger = logging.getLogger(__name__)


def extract_resume_text(file_path: str) -> str:
    ext = os.path.splitext(file_path)[1].lower()

    if ext not in {".pdf", ".docx", ".txt"}:
        return ""

    try:
        if ext == ".pdf":
            text = _extract_pdf(file_path)
        elif ext == ".docx":
            text = _extract_docx(file_path)
        else:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()

    except Exception as e:
        logger.error(f"Error extracting resume {file_path}: {e}")
        return ""

    if not text:
        logger.warning(f"No text extracted from {file_path}")
        return ""

    return _clean_text(text)


def _extract_pdf(file_path: str) -> str:
    text = []
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            ptext = page.extract_text()
            if ptext:
                text.append(ptext)
    return "\n".join(text)


def _extract_docx(file_path: str) -> str:
    text = []
    doc = docx.Document(file_path)
    for p in doc.paragraphs:
        if p.text:
            text.append(p.text)
    return "\n".join(text)


def _clean_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    return text.strip()