"""
resume_validator.py
───────────────────
Deterministic, rule-based resume validation engine.

Scoring (max 100):
    Email found          → 30 pts   (mandatory — early exit if missing)
    Phone found          → 10 pts
    Section headings ≥ 2 → 20 pts   (mandatory — early exit if < 2)
    Career pattern       → 20 pts   (mandatory — early exit if none)
    Action verbs         → 10 pts
    Length valid          → 10 pts

Threshold: score ≥ 60 → VALID_RESUME, else → NOT_A_RESUME
"""

import re
import logging

logger = logging.getLogger(__name__)

# ── Patterns & keyword lists ────────────────────────────────────────────────

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")
PHONE_RE = re.compile(r"(\+?\d{1,3}[- ]?)?\d{10}")
YEAR_RE  = re.compile(r"\b(19|20)\d{2}\b")

SECTION_KEYWORDS = [
    "education", "experience", "work experience",
    "skills", "projects", "certifications",
    "internship", "summary", "profile",
]

DEGREE_KEYWORDS = [
    "b.tech", "b.e", "bsc", "m.tech", "mba",
    "bachelor", "master",
]

JOB_TITLES = [
    "developer", "engineer", "intern",
    "analyst", "manager", "consultant",
]

ACTION_VERBS = [
    "developed", "built", "implemented",
    "designed", "led", "optimized", "created",
]


# ── Public API ──────────────────────────────────────────────────────────────

def validate_resume(text: str) -> tuple[str, int, dict]:
    """Run the 6-rule validation pipeline on *text* (already normalised).

    Returns
    -------
    status : str
        ``"VALID_RESUME"`` or ``"NOT_A_RESUME"``
    score : int
        Confidence score 0–100
    details : dict
        Per-check breakdown
    """
    score = 0
    details: dict = {}

    words = text.split()
    word_count = len(words)
    char_count = len(text)

    # ── 1. Length check (10 pts) ────────────────────────────────────────────
    if word_count > 200 and char_count > 1000:
        score += 10
        details["length_valid"] = True
    else:
        details["length_valid"] = False

    # ── 2. Email — MANDATORY (30 pts) ──────────────────────────────────────
    emails = EMAIL_RE.findall(text)
    if emails:
        score += 30
        details["email_found"] = True
    else:
        details["email_found"] = False
        logger.info("No email found → NOT_A_RESUME")
        return "NOT_A_RESUME", score, details

    # ── 3. Phone (10 pts) ──────────────────────────────────────────────────
    phones = PHONE_RE.findall(text)
    if phones:
        score += 10
        details["phone_found"] = True
    else:
        details["phone_found"] = False

    # ── 4. Section headings — MANDATORY (20 pts) ──────────────────────────
    found_sections = sum(1 for sec in SECTION_KEYWORDS if sec in text)
    details["sections_found"] = found_sections

    if found_sections >= 2:
        score += 20
    else:
        logger.info("Only %d sections found → NOT_A_RESUME", found_sections)
        return "NOT_A_RESUME", score, details

    # ── 5. Career / education pattern — MANDATORY (20 pts) ────────────────
    year_found   = bool(YEAR_RE.search(text))
    degree_found = any(deg in text for deg in DEGREE_KEYWORDS)
    job_found    = any(job in text for job in JOB_TITLES)

    if year_found or degree_found or job_found:
        score += 20
        details["career_pattern_detected"] = True
    else:
        details["career_pattern_detected"] = False
        logger.info("No career/education pattern → NOT_A_RESUME")
        return "NOT_A_RESUME", score, details

    # ── 6. Action verbs (10 pts) ──────────────────────────────────────────
    verb_found = any(verb in text for verb in ACTION_VERBS)
    if verb_found:
        score += 10
        details["action_verbs_found"] = True
    else:
        details["action_verbs_found"] = False

    # ── Final classification ──────────────────────────────────────────────
    status = "VALID_RESUME" if score >= 60 else "NOT_A_RESUME"
    logger.info("Validation complete: %s (score=%d)", status, score)
    return status, score, details
    
