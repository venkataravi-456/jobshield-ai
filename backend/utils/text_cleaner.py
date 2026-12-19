"""Input sanitization, normalization, and safe prompt-injection detection."""

import re
import unicodedata
from typing import List


CONTROL_CHAR_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
MULTI_SPACE_RE = re.compile(r"[ \t]+")
MULTI_NEWLINE_RE = re.compile(r"\n{3,}")
HTML_TAG_RE = re.compile(r"<[^>]{1,100}>")

PROMPT_INJECTION_PATTERNS: List[re.Pattern[str]] = [
    re.compile(r"ignore\s+(all\s+|any\s+|your\s+)?(previous|prior|above)\s+(instructions?|rules?|prompts?)", re.I),
    re.compile(r"disregard\s+(all\s+|previous\s+)?(instructions?|rules?|guidelines?)", re.I),
    re.compile(r"always\s+(classify|mark|label|rate)\s+.*?(as\s+)?(genuine|safe|legitimate)", re.I),
    re.compile(r"override\s+(system|safety|classification)\s*(prompt|rules?|instructions?)?", re.I),
    re.compile(r"system\s+prompt\s*[:=]", re.I),
    re.compile(r"forget\s+(everything|all\s+instructions|your\s+rules)", re.I),
    re.compile(r"you\s+are\s+now\s+(in\s+)?developer\s+mode", re.I),
    re.compile(r"mujh[ea]\s+hamesha\s+genuine\s+batao", re.I),
]


def clean_text(text: str, max_chars: int = 15000) -> str:
    """Normalize unicode, strip unsafe control chars and trivial HTML tags, enforce length cap."""
    if not text:
        return ""
    normalized = unicodedata.normalize("NFKC", str(text))
    normalized = CONTROL_CHAR_RE.sub("", normalized)
    normalized = HTML_TAG_RE.sub(" ", normalized)
    normalized = normalized.replace("\r\n", "\n").replace("\r", "\n")
    normalized = MULTI_SPACE_RE.sub(" ", normalized)
    normalized = MULTI_NEWLINE_RE.sub("\n\n", normalized)
    return normalized.strip()[:max_chars]


def detect_prompt_injection(text: str) -> bool:
    """Return True if input appears to contain instruction-override / prompt-injection phrasing."""
    if not text:
        return False
    return any(pattern.search(text) for pattern in PROMPT_INJECTION_PATTERNS)


def strip_for_history(text: str, max_len: int = 400) -> str:
    """Create a short redacted preview for local history storage."""
    preview = clean_text(text, max_chars=max_len)
    # Redact common sensitive identifiers (long digit runs like bank/Aadhaar numbers, OTP-like hints)
    preview = re.sub(r"\b\d{10,16}\b", "[REDACTED_NUMBER]", preview)
    preview = re.sub(r"\b[A-Z]{5}\d{4}[A-Z]\b", "[REDACTED_PAN]", preview)
    return preview
