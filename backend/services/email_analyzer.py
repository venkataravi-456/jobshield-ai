"""Recruitment email analyzer service."""

import re
from typing import Optional

from backend.models.classifier import ClassificationResult, RecruitmentClassifier

EMAIL_RE = re.compile(r"\b([A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,}))\b")
FREE_DOMAINS = {"gmail.com", "yahoo.com", "yahoo.in", "hotmail.com", "outlook.com", "rediffmail.com", "protonmail.com"}
URL_RE = re.compile(r"https?://[^\s<>\"')]+", re.I)


class EmailAnalyzerService:
    def __init__(self, classifier: RecruitmentClassifier) -> None:
        self.classifier = classifier

    def analyze(
        self,
        text: str,
        sender_email: Optional[str] = None,
        subject: Optional[str] = None,
        language: Optional[str] = None,
    ) -> tuple[ClassificationResult, dict]:
        parts = []
        if subject:
            parts.append(f"Subject: {subject}")
        if sender_email:
            parts.append(f"From: {sender_email}")
        parts.append(text)
        combined = "\n".join(parts)

        emails_found = EMAIL_RE.findall(combined)
        detected_emails = list(dict.fromkeys([e[0] for e in emails_found]))
        detected_domains = list(dict.fromkeys([e[1].lower() for e in emails_found]))
        free_domains = [d for d in detected_domains if d in FREE_DOMAINS]
        links_found = list(dict.fromkeys(URL_RE.findall(combined)))

        result = self.classifier.classify(
            combined,
            task_instruction="Analyze this recruitment email for potential risk indicators, sender anomalies, and payment requests.",
            language_override=language,
        )
        metadata = {
            "analysis_type": "recruitment_email",
            "detected_emails": detected_emails,
            "free_email_domains": free_domains,
            "links_count": len(links_found),
        }
        return result, metadata
