"""
ANPR Text Processor — Milestone 8
===================================
Cleans raw OCR output and validates plate format.

Indian plate formats supported:
  - Standard:   XX00XX0000   (e.g. MH12AB1234)  state + district + series + number
  - New BH series: XX00BH0000XX               (Bharat series, 2021+)
  - Old format: XX0000       (2-letter + 4 digits, pre-2005)

A generic alphanumeric fallback accepts any 3–10 char string for non-Indian plates.
"""

import re
from typing import Optional, Tuple

# ── Indian plate patterns ────────────────────────────────────────────────────

# Standard: MH12AB1234 — 2 alpha, 2 digit, 2 alpha, 4 digit
_INDIAN_STANDARD_RE = re.compile(
    r"^[A-Z]{2}\d{2}[A-Z]{1,3}\d{1,4}$"
)

# BH series: 22BH1234AB — 2 digit year, BH, 4 digit, 2 alpha
_INDIAN_BH_RE = re.compile(
    r"^\d{2}BH\d{4}[A-Z]{2}$"
)

# Old / short format: AP1234 — 2 alpha + 4 digit
_INDIAN_SHORT_RE = re.compile(
    r"^[A-Z]{2}\d{4}$"
)

# Generic (international / unrecognised): 3–10 alphanumeric
_GENERIC_RE = re.compile(
    r"^[A-Z0-9]{3,10}$"
)

# Characters that are often mis-OCR'd on plates
_OCR_SUBSTITUTIONS = {
    "O": "0",   # Letter O → digit 0 (for digit positions)
    "I": "1",   # Letter I → digit 1
    "S": "5",   # Letter S → digit 5
    "B": "8",   # Letter B → digit 8
}


def clean_plate(raw_text: str) -> str:
    """
    Normalize raw OCR output to a canonical plate string.

    Steps:
        1. Strip surrounding whitespace.
        2. Uppercase.
        3. Remove all characters except A-Z, 0-9.

    Args:
        raw_text: Direct OCR output string.

    Returns:
        Cleaned alphanumeric string, e.g. "MH12AB1234".
    """
    text = raw_text.strip().upper()
    text = re.sub(r"[^A-Z0-9]", "", text)
    return text


def validate_indian_plate(text: str) -> bool:
    """
    Returns True if *text* matches any recognised Indian plate format.
    """
    if not text:
        return False
    return bool(
        _INDIAN_STANDARD_RE.match(text)
        or _INDIAN_BH_RE.match(text)
        or _INDIAN_SHORT_RE.match(text)
    )


def validate_generic_plate(text: str) -> bool:
    """
    Returns True if *text* is a plausible plate (3–10 alphanumeric chars
    and contains at least one digit to filter out car brands).
    Used as a fallback when the Indian regex does not match.
    """
    if not text:
        return False
    if not any(char.isdigit() for char in text):
        return False
    return bool(_GENERIC_RE.match(text))


def is_valid_plate(text: str) -> bool:
    """Combined validator: Indian format first, then generic fallback."""
    return validate_indian_plate(text) or validate_generic_plate(text)


def score_confidence(
    ocr_confidence: float,
    plate_text: str,
    min_length: int = 4
) -> float:
    """
    Produce a single quality score [0.0, 1.0] from OCR model confidence
    and text heuristics.
    """
    score = float(ocr_confidence)

    if validate_indian_plate(plate_text):
        score += 0.40  # Massive boost for correct format
    elif validate_generic_plate(plate_text):
        score += 0.05
    else:
        score -= 0.50  # Huge penalty for completely invalid format (e.g. timestamps)

    if len(plate_text) < min_length:
        score -= 0.30

    return max(0.0, min(1.0, score))


def apply_ocr_substitutions(text: str) -> str:
    """
    Apply common OCR character substitutions only in *digit positions*.

    For Indian plates (pattern XX00XX0000) positions 2–3 and 6–9 are digits.
    This corrects letters that look like digits when the plate font is worn.

    Note: This is only applied if the text is between 6 and 10 characters
    (Indian plate length range). For other lengths the raw text is returned.

    Args:
        text: Cleaned uppercase plate text.

    Returns:
        Text with common OCR substitutions applied in digit positions.
    """
    if not (6 <= len(text) <= 10):
        return text

    chars = list(text)
    # For standard Indian plates positions 2,3 (district code) and 6..9 (number)
    digit_positions = list(range(2, 4)) + list(range(6, len(chars)))
    for pos in digit_positions:
        if pos < len(chars) and chars[pos] in _OCR_SUBSTITUTIONS:
            chars[pos] = _OCR_SUBSTITUTIONS[chars[pos]]
    return "".join(chars)


def process_raw_text(raw_text: str, ocr_confidence: float) -> Tuple[str, float, bool]:
    """
    Full text post-processing pipeline.

    Args:
        raw_text:        OCR output string.
        ocr_confidence:  Model confidence from OCR.

    Returns:
        Tuple of (plate_number, final_confidence, is_valid).
    """
    cleaned = clean_plate(raw_text)
    corrected = apply_ocr_substitutions(cleaned)
    valid = is_valid_plate(corrected)
    confidence = score_confidence(ocr_confidence, corrected)
    return corrected, confidence, valid
