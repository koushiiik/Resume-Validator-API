"""
file_handler.py
───────────────
Handles file-type validation, size enforcement, and secure saving of uploads.
"""

import os
import logging
from werkzeug.utils import secure_filename

logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = {"pdf", "docx"}
MAX_FILE_SIZE_MB = 5


def allowed_file(filename: str) -> bool:
    """Return True if *filename* has a permitted extension (pdf / docx)."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def save_file(file, upload_folder: str) -> str:
    """Sanitise filename, persist to *upload_folder*, and enforce size limit.

    Returns the absolute path to the saved file.
    Raises ``ValueError`` if the file exceeds the size limit.
    """
    os.makedirs(upload_folder, exist_ok=True)

    filename = secure_filename(file.filename)
    file_path = os.path.join(upload_folder, filename)
    file.save(file_path)

    # Belt-and-suspenders size check (Flask MAX_CONTENT_LENGTH is the first line)
    size_mb = os.path.getsize(file_path) / (1024 * 1024)
    if size_mb > MAX_FILE_SIZE_MB:
        os.remove(file_path)
        logger.warning("Rejected %s — %.2f MB exceeds %d MB limit", filename, size_mb, MAX_FILE_SIZE_MB)
        raise ValueError(f"File size exceeds {MAX_FILE_SIZE_MB} MB limit")

    logger.info("Saved upload: %s (%.2f MB)", file_path, size_mb)
    return file_path
