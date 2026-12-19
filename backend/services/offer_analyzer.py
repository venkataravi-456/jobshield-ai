"""Offer letter analyzer service with structured field extraction."""

import re
from typing import Optional

from backend.models.classifier import ClassificationResult, RecruitmentClassifier

SALARY_RE = re.compile(
    r"(?:(?:ctc|salary|package|compensation|pay)\s*[:\-]?\s*)?((?:rs\.?|inr|₹)\s*[\d,]+(?:\.\d+)?(?:\s*(?:lpa|lakhs?|per\s*annum|per\s*month|/month|/year|p\.a\.|p\.m\.))?|\d+(?:\.\d+)?\s*lpa)",
    re.I,
)
DESIGNATION_RE = re.compile(
    r"(?:designation|position|role|job\s*title)\s*[:\-]\s*([^\n.;,]{2,60})",
    re.I,
)
JOINING_RE = re.compile(
    r"(?:joining\s*date|date\s*of\s*joining|start\s*date|doj)\s*[:\-]\s*([^\n.;]{3,40})",
    re.I,
)
LOCATION_RE = re.compile(
    r"(?:location|work\s*location|posting)\s*[:\-]\s*([^\n.;]{2,50})",
    re.I,
)
NOTICE_RE = re.compile(
    r"(?:notice\s*period)\s*[:\-]\s*([^\n.;]{2,35})",
    re.I,
)
PROBATION_RE = re.compile(
    r"(?:probation(?:\s*period)?)\s*[:\-]\s*([^\n.;]{2,35})",
    re.I,
)


def extract_offer_fields(text: str) -> dict[str, Optional[str]]:
    def _first(pattern: re.Pattern[str]) -> Optional[str]:
        m = pattern.search(text)
        return m.group(1).strip() if m else None

    return {
        "designation": _first(DESIGNATION_RE),
        "salary": _first(SALARY_RE),
        "joining_date": _first(JOINING_RE),
        "location": _first(LOCATION_RE),
        "notice_period": _first(NOTICE_RE),
        "probation": _first(PROBATION_RE),
    }


class OfferAnalyzerService:
    def __init__(self, classifier: RecruitmentClassifier) -> None:
        self.classifier = classifier

    def analyze(self, text: str, language: Optional[str] = None) -> tuple[ClassificationResult, dict]:
        result = self.classifier.classify(
            text,
            task_instruction="Analyze this offer letter for suspicious clauses, upfront payment terms, and missing verification details.",
            language_override=language,
        )
        extracted = extract_offer_fields(text)
        metadata = {
            "analysis_type": "offer_letter",
            "extracted_fields": extracted,
            "has_salary": bool(extracted["salary"]),
            "has_designation": bool(extracted["designation"]),
            "has_joining_date": bool(extracted["joining_date"]),
        }
        return result, metadata
