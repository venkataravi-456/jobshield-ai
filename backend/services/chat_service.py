"""Multilingual conversational assistant combining career guidance & risk analysis."""

from typing import List, Optional

from backend.models.classifier import ClassificationResult, RecruitmentClassifier
from backend.services.career_knowledge import lookup_career_answer
from backend.services.explanation import DEMO_MODE_NOTE_BY_LANG, DISCLAIMER_BY_LANG
from backend.utils.language_detector import detect_language
from backend.utils.text_cleaner import clean_text, detect_prompt_injection


class ChatService:
    def __init__(self, classifier: RecruitmentClassifier) -> None:
        self.classifier = classifier

    def respond(
        self,
        message: str,
        history: Optional[List[dict]] = None,
        language_override: Optional[str] = None,
    ) -> dict:
        cleaned = clean_text(message)
        lang = detect_language(cleaned, override=language_override)
        injection = detect_prompt_injection(cleaned)

        # Check career knowledge questions when there is no injection attempt
        # and the user isn't asking about paying a fee / urgent offer.
        career_answer = None
        if not injection:
            career_answer = lookup_career_answer(cleaned, lang)

        state = self.classifier.loader.get_state()
        if career_answer and not self._looks_like_active_scam_check(cleaned):
            notice = DEMO_MODE_NOTE_BY_LANG[lang] if not state.is_trained_model else None
            return {
                "reply": career_answer,
                "intent": "career_guidance",
                "classification": "INSUFFICIENT_INFORMATION",
                "language": lang,
                "risk_factors": [],
                "recommendation": None,
                "disclaimer": DISCLAIMER_BY_LANG[lang],
                "model_mode": state.mode,
                "is_trained_model": state.is_trained_model,
                "model_name": state.model_name,
                "confidence": None,
                "prompt_injection_detected": False,
                "mode_notice": notice,
                "turns_received": len(history or []),
            }

        result: ClassificationResult = self.classifier.classify(
            cleaned,
            task_instruction="Answer the user's recruitment verification question clearly in their language.",
            language_override=lang,
        )
        reply = self._format_chat_reply(result)
        return {
            "reply": reply,
            "intent": "risk_analysis",
            "classification": result.classification,
            "language": result.language,
            "risk_factors": result.risk_factors,
            "recommendation": result.recommendation,
            "disclaimer": result.disclaimer,
            "model_mode": result.model_mode,
            "is_trained_model": result.is_trained_model,
            "model_name": result.model_name,
            "confidence": result.confidence,
            "prompt_injection_detected": result.prompt_injection_detected,
            "mode_notice": result.mode_notice,
            "turns_received": len(history or []),
        }

    @staticmethod
    def _looks_like_active_scam_check(text: str) -> bool:
        lowered = text.lower()
        return any(
            kw in lowered
            for kw in (
                "registration fee",
                "pay rs",
                "pay ₹",
                "deposit ₹",
                "deposit rs",
                "otp",
                "upi",
                "gmail",
                "whatsapp",
                "telegram",
                "without interview",
                "கட்டணம்",
                "रजिस्ट्रेशन फीस",
            )
        )

    @staticmethod
    def _format_chat_reply(result: ClassificationResult) -> str:
        header_map = {
            "en": {
                "classification": "Classification",
                "factors": "Detected Risk Indicators",
                "explanation": "Assessment",
                "action": "Recommended Next Steps",
            },
            "ta": {
                "classification": "வகைப்பாடு",
                "factors": "கண்டறியப்பட்ட ஆபத்து அறிகுறிகள்",
                "explanation": "விளக்கம்",
                "action": "பரிந்துரைக்கப்பட்ட நடவடிக்கைகள்",
            },
            "hi": {
                "classification": "वर्गीकरण",
                "factors": "पाए गए जोखिम संकेत",
                "explanation": "विश्लेषण",
                "action": "सुझाए गए अगले कदम",
            },
        }
        h = header_map[result.language]
        lines = [
            f"**{h['classification']}:** `{result.classification}`",
            "",
            f"**{h['explanation']}:** {result.explanation}",
        ]
        if result.risk_factors:
            lines.append("")
            lines.append(f"**{h['factors']}:**")
            for rf in result.risk_factors:
                lines.append(f"- {rf}")
        lines.append("")
        lines.append(f"**{h['action']}:** {result.recommendation}")
        return "\n".join(lines)
