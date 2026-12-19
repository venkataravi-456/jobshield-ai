"""FastAPI router implementing all JobShield AI endpoints."""

import io
import json
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, File, Header, HTTPException, Query, UploadFile, status

from backend.api.schemas import (
    AnalysisResponse,
    ChatRequest,
    ChatResponse,
    EmailAnalysisRequest,
    IndicatorDetail,
    JobAnalysisRequest,
    MetricsResponse,
    ModelInfoResponse,
    OfferAnalysisRequest,
)
from backend.config import get_settings
from backend.models.classifier import ClassificationResult, RecruitmentClassifier
from backend.models.model_loader import ModelLoader
from backend.services.chat_service import ChatService
from backend.services.email_analyzer import EmailAnalyzerService
from backend.services.history_store import HistoryStore
from backend.services.job_analyzer import JobAnalyzerService
from backend.services.offer_analyzer import OfferAnalyzerService

router = APIRouter()

_settings = get_settings()
_loader = ModelLoader(_settings)
_classifier = RecruitmentClassifier(_loader)
_job_service = JobAnalyzerService(_classifier)
_email_service = EmailAnalyzerService(_classifier)
_offer_service = OfferAnalyzerService(_classifier)
_chat_service = ChatService(_classifier)
_history_store = HistoryStore(_settings.resolved_history_db_path, enabled=_settings.store_history)

ALLOWED_EXTENSIONS = {".txt", ".md", ".pdf"}


def _load_evaluation_artifact() -> dict:
    path = _settings.resolved_evaluation_path
    if not path.exists():
        return {"status": "not_evaluated", "note": "Evaluation results file not found."}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        return {"status": "error", "note": f"Could not read evaluation JSON: {exc}"}


def _to_analysis_response(result: ClassificationResult, metadata: dict) -> AnalysisResponse:
    return AnalysisResponse(
        classification=result.classification,
        language=result.language,
        risk_factors=result.risk_factors,
        positive_signals=result.positive_signals,
        explanation=result.explanation,
        recommendation=result.recommendation,
        disclaimer=result.disclaimer,
        model_mode=result.model_mode,
        is_trained_model=result.is_trained_model,
        model_name=result.model_name,
        confidence=result.confidence,
        prompt_injection_detected=result.prompt_injection_detected,
        mode_notice=result.mode_notice,
        indicator_details=[IndicatorDetail(**d) for d in result.indicator_details],
        metadata=metadata,
    )


def _session_key(x_session_id: Optional[str]) -> str:
    if not x_session_id:
        return "default"
    # Keep session IDs safe and short
    return "".join(ch for ch in x_session_id if ch.isalnum() or ch in ("-", "_"))[:64] or "default"


@router.get("/health", tags=["System"])
def health_check() -> dict:
    state = _loader.get_state()
    return {
        "status": "ok",
        "app": _settings.app_name,
        "model_mode": state.mode,
        "is_trained_model": state.is_trained_model,
    }


@router.get("/model/info", response_model=ModelInfoResponse, tags=["System"])
def model_info() -> ModelInfoResponse:
    state = _loader.get_state()
    eval_data = _load_evaluation_artifact()
    return ModelInfoResponse(
        app_name=_settings.app_name,
        model_mode=state.mode,
        is_trained_model=state.is_trained_model,
        model_name=state.model_name,
        device=state.device,
        supported_languages=["en", "ta", "hi"],
        labels=["GENUINE", "SUSPICIOUS", "HIGH_RISK", "INSUFFICIENT_INFORMATION"],
        load_error=state.load_error,
        evaluation_status=str(eval_data.get("status", "not_evaluated")),
        disclaimer=(
            "JobShield AI identifies observable recruitment risk indicators only. "
            "It does not independently verify employers or make confirmed fraud claims."
        ),
    )


@router.get("/metrics", response_model=MetricsResponse, tags=["Metrics"])
def get_metrics(x_session_id: Optional[str] = Header(default=None)) -> MetricsResponse:
    state = _loader.get_state()
    sess = _session_key(x_session_id) if x_session_id else None
    runtime_stats = _history_store.get_stats(session_id=sess)
    return MetricsResponse(
        runtime_stats=runtime_stats,
        evaluation=_load_evaluation_artifact(),
        model_mode=state.mode,
        is_trained_model=state.is_trained_model,
    )


@router.post("/analyze/job", response_model=AnalysisResponse, tags=["Analysis"])
def analyze_job(
    payload: JobAnalysisRequest,
    x_session_id: Optional[str] = Header(default=None),
) -> AnalysisResponse:
    if len(payload.text) > _settings.max_input_chars:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Input exceeds maximum length of {_settings.max_input_chars} characters.",
        )
    result, metadata = _job_service.analyze(payload.text, language=payload.language)
    _history_store.record(
        session_id=_session_key(x_session_id),
        endpoint="job",
        language=result.language,
        classification=result.classification,
        model_mode=result.model_mode,
        is_trained_model=result.is_trained_model,
        risk_factors=result.risk_factors,
        raw_input=payload.text,
    )
    return _to_analysis_response(result, metadata)


@router.post("/analyze/email", response_model=AnalysisResponse, tags=["Analysis"])
def analyze_email(
    payload: EmailAnalysisRequest,
    x_session_id: Optional[str] = Header(default=None),
) -> AnalysisResponse:
    if len(payload.text) > _settings.max_input_chars:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Input exceeds maximum length of {_settings.max_input_chars} characters.",
        )
    result, metadata = _email_service.analyze(
        payload.text,
        sender_email=payload.sender_email,
        subject=payload.subject,
        language=payload.language,
    )
    _history_store.record(
        session_id=_session_key(x_session_id),
        endpoint="email",
        language=result.language,
        classification=result.classification,
        model_mode=result.model_mode,
        is_trained_model=result.is_trained_model,
        risk_factors=result.risk_factors,
        raw_input=payload.text,
    )
    return _to_analysis_response(result, metadata)


@router.post("/analyze/offer", response_model=AnalysisResponse, tags=["Analysis"])
def analyze_offer(
    payload: OfferAnalysisRequest,
    x_session_id: Optional[str] = Header(default=None),
) -> AnalysisResponse:
    if len(payload.text) > _settings.max_input_chars:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Input exceeds maximum length of {_settings.max_input_chars} characters.",
        )
    result, metadata = _offer_service.analyze(payload.text, language=payload.language)
    _history_store.record(
        session_id=_session_key(x_session_id),
        endpoint="offer",
        language=result.language,
        classification=result.classification,
        model_mode=result.model_mode,
        is_trained_model=result.is_trained_model,
        risk_factors=result.risk_factors,
        raw_input=payload.text,
    )
    return _to_analysis_response(result, metadata)


@router.post("/chat", response_model=ChatResponse, tags=["Chat"])
def chat(
    payload: ChatRequest,
    x_session_id: Optional[str] = Header(default=None),
) -> ChatResponse:
    if len(payload.message) > _settings.max_input_chars:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Message exceeds maximum length of {_settings.max_input_chars} characters.",
        )
    history_dicts = [t.model_dump() for t in payload.history]
    data = _chat_service.respond(payload.message, history=history_dicts, language_override=payload.language)
    _history_store.record(
        session_id=_session_key(x_session_id),
        endpoint="chat",
        language=data["language"],
        classification=data["classification"],
        model_mode=data["model_mode"],
        is_trained_model=data["is_trained_model"],
        risk_factors=data["risk_factors"],
        raw_input=payload.message,
    )
    return ChatResponse(**data)


@router.get("/history", tags=["History"])
def get_history(
    limit: int = Query(default=50, ge=1, le=200),
    x_session_id: Optional[str] = Header(default=None),
) -> dict:
    sess = _session_key(x_session_id)
    return {"session_id": sess, "items": _history_store.get_history(sess, limit=limit)}


@router.delete("/history", tags=["History"])
def clear_history(x_session_id: Optional[str] = Header(default=None)) -> dict:
    sess = _session_key(x_session_id)
    deleted = _history_store.clear_session(sess)
    return {"session_id": sess, "deleted": deleted}


@router.post("/upload/extract", tags=["Utilities"])
async def extract_uploaded_text(file: UploadFile = File(...)) -> dict:
    """Safely extract text from small .txt, .md, or .pdf files without saving to disk."""
    filename = Path(file.filename or "").name
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type '{ext}'. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}.",
        )

    raw = await file.read(_settings.max_upload_bytes + 1)
    if len(raw) > _settings.max_upload_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum size of {_settings.max_upload_mb} MB.",
        )

    if ext in {".txt", ".md"}:
        text = raw.decode("utf-8", errors="replace")
    else:
        try:
            from pypdf import PdfReader  # type: ignore

            reader = PdfReader(io.BytesIO(raw))
            pages = [page.extract_text() or "" for page in reader.pages[:15]]
            text = "\n\n".join(pages).strip()
        except Exception as exc:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Could not extract text from PDF: {exc}",
            ) from exc

    return {
        "filename": filename,
        "char_count": len(text),
        "text": text[: _settings.max_input_chars],
        "truncated": len(text) > _settings.max_input_chars,
    }
