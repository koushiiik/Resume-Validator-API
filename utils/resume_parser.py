"""
resume_parser.py
────────────────
Extracts plain text from PDF and DOCX resume files.
"""

import logging

import pdfplumber
import docx

logger = logging.getLogger(__name__)


def extract_text(file_path: str) -> str | None:
    """Extract and return the raw text from a PDF or DOCX file.

    Returns ``None`` when extraction fails or yields no content.
    """
    ext = file_path.rsplit(".", 1)[1].lower()
    text = ""

    try:
        if ext == "pdf":
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            logger.info("Extracted text from PDF (%d pages)", len(pdf.pages) if pdf else 0)

        elif ext == "docx":
            document = docx.Document(file_path)
            for para in document.paragraphs:
                text += para.text + "\n"
            logger.info("Extracted text from DOCX (%d paragraphs)", len(document.paragraphs))

        else:
            logger.error("Unsupported file extension: .%s", ext)
            return None

    except pdfplumber.pdfminer.pdfparser.PDFSyntaxError:
        logger.error("Corrupt or invalid PDF: %s", file_path)
        return None
    except Exception:
        logger.exception("Unexpected error extracting text from %s", file_path)
        return None

    stripped = text.strip()
    if not stripped:
        logger.warning("Text extraction returned empty content for %s", file_path)
        return None

    return stripped
