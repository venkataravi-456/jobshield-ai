"""Lightweight script-based language detector for English, Tamil, and Hindi."""

import re
from typing import Literal

LanguageCode = Literal["en", "ta", "hi"]

TAMIL_RE = re.compile(r"[\u0B80-\u0BFF]")
DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")

LANGUAGE_NAMES = {
    "en": "English",
    "ta": "Tamil",
    "hi": "Hindi",
}


def detect_language(text: str, override: str | None = None) -> LanguageCode:
    """Detect English ('en'), Tamil ('ta'), or Hindi ('hi').

    Honors an explicit override ('en', 'ta', 'hi') when provided.
    Uses Unicode script ratios so code-mixed Indian messages (e.g., Tamil + English
    terms like 'registration fee') still resolve to the user's primary language.
    """
    if override and override.lower() in ("en", "ta", "hi"):
        return override.lower()  # type: ignore[return-value]

    if not text or not text.strip():
        return "en"

    tamil_count = len(TAMIL_RE.findall(text))
    hindi_count = len(DEVANAGARI_RE.findall(text))

    # Even a small number of Tamil/Devanagari characters in a code-mixed query
    # strongly indicates the user prefers a response in that script.
    if tamil_count >= 3 and tamil_count >= hindi_count:
        return "ta"
    if hindi_count >= 3 and hindi_count > tamil_count:
        return "hi"
    return "en"
