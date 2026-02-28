"""
Resume Validation API
─────────────────────
Production-ready Flask microservice that classifies uploaded documents
as VALID_RESUME or NOT_A_RESUME.  Designed as a pre-validation layer
for ATS systems.  Returns JSON only — no HTML UI.

Usage:
    POST /validate-resume
    Headers:  x-api-key: <API_KEY>
    Body:     form-data  →  file (PDF or DOCX)
"""

import os
import logging
from functools import wraps

from dotenv import load_dotenv
load_dotenv()  # Load variables from .env file

from flask import Flask, request, jsonify

from utils.file_handler import allowed_file, save_file
from utils.resume_parser import extract_text
from utils.text_cleaner import normalize_text
from utils.resume_validator import validate_resume

# ─── Configuration ──────────────────────────────────────────────────────────

UPLOAD_FOLDER      = os.environ.get("UPLOAD_FOLDER", "uploads")
API_KEY            = os.environ.get("API_KEY", "my-secret-api-key")
MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB

# ─── App Setup ──────────────────────────────────────────────────────────────

app = Flask(__name__)
app.config["UPLOAD_FOLDER"]      = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH

# Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  [%(name)s]  %(message)s",
)
logger = logging.getLogger(__name__)


# ─── Auth Decorator ─────────────────────────────────────────────────────────

def require_api_key(f):
    """Reject requests that are missing or have an invalid x-api-key header."""
    @wraps(f)
    def decorated(*args, **kwargs):
        key = request.headers.get("x-api-key")
        if not key:
            logger.warning("Request rejected — missing x-api-key header")
            return jsonify({"error": "Missing x-api-key header"}), 401
        if key != API_KEY:
            logger.warning("Request rejected — invalid API key")
            return jsonify({"error": "Invalid API key"}), 403
        return f(*args, **kwargs)
    return decorated


# ─── Core Endpoint ──────────────────────────────────────────────────────────

@app.route("/validate-resume", methods=["POST"])
@require_api_key
def validate_resume_endpoint():
    """Accept a PDF/DOCX file upload and return a JSON classification."""

    # --- File presence ---
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify({"error": "Empty filename"}), 400

    # --- File type ---
    if not allowed_file(file.filename):
        return jsonify({"error": "Invalid file type. Only PDF and DOCX are accepted."}), 400

    # --- Save ---
    try:
        file_path = save_file(file, UPLOAD_FOLDER)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 413

    # --- Extract → Clean → Validate ---
    try:
        text = extract_text(file_path)

        if not text:
            logger.info("Text extraction failed → NOT_A_RESUME")
            return jsonify({
                "status": "NOT_A_RESUME",
                "confidence_score": 0,
            }), 200

        text = normalize_text(text)
        status, score, details = validate_resume(text)

        logger.info("Result: %s  (score=%d)", status, score)
        return jsonify({
            "status": status,
            "confidence_score": score,
        }), 200

    finally:
        # Always clean up the uploaded file
        try:
            os.remove(file_path)
            logger.info("Cleaned up: %s", file_path)
        except OSError as exc:
            logger.error("Failed to delete %s: %s", file_path, exc)


# ─── Health Check ───────────────────────────────────────────────────────────

@app.route("/health", methods=["GET"])
def health():
    """Lightweight liveness probe — no auth required."""
    return jsonify({"status": "ok"}), 200


# ─── Error Handlers ─────────────────────────────────────────────────────────

@app.errorhandler(413)
def request_entity_too_large(error):
    logger.warning("Upload rejected — exceeds 5 MB limit")
    return jsonify({"error": "File too large. Maximum size is 5 MB."}), 413


@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({"error": "Method not allowed"}), 405


@app.errorhandler(500)
def internal_error(error):
    logger.exception("Unhandled server error")
    return jsonify({"error": "Internal server error"}), 500


# ─── Entry Point ────────────────────────────────────────────────────────────

if __name__ == "__main__":
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    logger.info("Starting Resume Validation API on http://127.0.0.1:5000")
    logger.info("API key authentication is ENABLED")
    app.run(host="0.0.0.0", port=5000, debug=False)
