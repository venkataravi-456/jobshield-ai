"""FastAPI entry point for JobShield AI."""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.routes import router
from backend.config import get_settings

settings = get_settings()
logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO))

app = FastAPI(
    title="JobShield AI API",
    description=(
        "India's Multilingual Recruitment Intelligence Assistant (English, Tamil, Hindi). "
        "Identifies observable recruitment risk indicators and runs in explicit demo mode "
        "until a fine-tuned Adaption/Hugging Face model is configured."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "X-Session-Id"],
)

app.include_router(router)


@app.get("/", tags=["System"])
def root() -> dict:
    return {
        "service": settings.app_name,
        "tagline": "Don't just find a job. Verify it before you trust it.",
        "docs": "/docs",
        "health": "/health",
    }
