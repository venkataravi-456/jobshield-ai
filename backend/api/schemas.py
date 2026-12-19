"""Strict Pydantic request/response schemas for JobShield AI."""

from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field, field_validator

ClassificationLabel = Literal["GENUINE", "SUSPICIOUS", "HIGH_RISK", "INSUFFICIENT_INFORMATION"]
LanguageChoice = Optional[Literal["en", "ta", "hi"]]


class JobAnalysisRequest(BaseModel):
    text: str = Field(..., min_length=5, max_length=15000, description="Job description text to analyze.")
    language: LanguageChoice = Field(default=None, description="Optional override: en, ta, or hi.")

    @field_validator("text")
    @classmethod
    def not_blank(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Input text must not be empty.")
        return v


class EmailAnalysisRequest(BaseModel):
    text: str = Field(..., min_length=5, max_length=15000, description="Complete recruitment email body.")
    sender_email: Optional[str] = Field(default=None, max_length=254)
    subject: Optional[str] = Field(default=None, max_length=300)
    language: LanguageChoice = Field(default=None)

    @field_validator("text")
    @classmethod
    def not_blank(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Email text must not be empty.")
        return v


class OfferAnalysisRequest(BaseModel):
    text: str = Field(..., min_length=5, max_length=15000, description="Offer letter text to inspect.")
    language: LanguageChoice = Field(default=None)

    @field_validator("text")
    @classmethod
    def not_blank(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Offer letter text must not be empty.")
        return v


class ChatTurn(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(..., min_length=1, max_length=4000)


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=10000)
    history: List[ChatTurn] = Field(default_factory=list, max_length=30)
    language: LanguageChoice = Field(default=None)

    @field_validator("message")
    @classmethod
    def not_blank(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Message must not be empty.")
        return v


class IndicatorDetail(BaseModel):
    code: str
    severity: Literal["high", "medium", "low"]
    label: str
    evidence: str


class AnalysisResponse(BaseModel):
    classification: ClassificationLabel
    language: Literal["en", "ta", "hi"]
    risk_factors: List[str]
    positive_signals: List[str]
    explanation: str
    recommendation: str
    disclaimer: str
    model_mode: str
    is_trained_model: bool
    model_name: Optional[str] = None
    confidence: Optional[float] = None
    prompt_injection_detected: bool = False
    mode_notice: Optional[str] = None
    indicator_details: List[IndicatorDetail] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ChatResponse(BaseModel):
    reply: str
    intent: Literal["risk_analysis", "career_guidance"]
    classification: ClassificationLabel
    language: Literal["en", "ta", "hi"]
    risk_factors: List[str]
    recommendation: Optional[str] = None
    disclaimer: str
    model_mode: str
    is_trained_model: bool
    model_name: Optional[str] = None
    confidence: Optional[float] = None
    prompt_injection_detected: bool = False
    mode_notice: Optional[str] = None
    turns_received: int = 0


class ModelInfoResponse(BaseModel):
    app_name: str
    model_mode: str
    is_trained_model: bool
    model_name: Optional[str] = None
    device: Optional[str] = None
    supported_languages: List[str]
    labels: List[str]
    load_error: Optional[str] = None
    evaluation_status: str
    disclaimer: str


class MetricsResponse(BaseModel):
    runtime_stats: Dict[str, Any]
    evaluation: Dict[str, Any]
    model_mode: str
    is_trained_model: bool
