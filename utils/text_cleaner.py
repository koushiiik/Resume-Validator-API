"""
text_cleaner.py
───────────────
Normalises extracted text for consistent downstream validation.
"""

import re


def normalize_text(text: str) -> str:
    """Lowercase, collapse whitespace, and strip leading/trailing space."""
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    return text.strip()
