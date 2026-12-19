"""Job description analyzer service."""

from backend.models.classifier import ClassificationResult, RecruitmentClassifier


class JobAnalyzerService:
    def __init__(self, classifier: RecruitmentClassifier) -> None:
        self.classifier = classifier

    def analyze(self, text: str, language: str | None = None) -> tuple[ClassificationResult, dict]:
        result = self.classifier.classify(
            text,
            task_instruction="Analyze this job description for potential recruitment risk indicators.",
            language_override=language,
        )
        metadata = {
            "analysis_type": "job_description",
            "char_count": len(text.strip()),
            "word_count": len(text.split()),
        }
        return result, metadata
