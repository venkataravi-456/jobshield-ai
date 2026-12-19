"""Application configuration loaded from environment variables."""

from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Runtime settings for JobShield AI."""

    app_name: str = "JobShield AI"
    app_env: str = "development"
    log_level: str = "INFO"

    backend_host: str = "127.0.0.1"
    backend_port: int = 8000
    cors_origins: str = "http://localhost:8501,http://127.0.0.1:8501"
    api_base_url: str = "http://127.0.0.1:8000"

    # Model settings (disabled by default until a fine-tuned model is configured)
    enable_hf_model: bool = False
    model_id: str = ""
    local_model_path: str = ""
    hf_token: str = ""
    model_max_new_tokens: int = 512
    model_device: str = "auto"

    # Safety limits
    max_input_chars: int = 15000
    max_upload_mb: int = 2

    # Local SQLite persistence for analysis history (no fake seed rows)
    history_db_path: str = "data/analysis_history.db"
    store_history: bool = True

    # Real evaluation JSON artifact
    evaluation_results_path: str = "dataset/evaluation/evaluation_results.json"

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def resolved_history_db_path(self) -> Path:
        p = Path(self.history_db_path)
        return p if p.is_absolute() else BASE_DIR / p

    @property
    def resolved_evaluation_path(self) -> Path:
        p = Path(self.evaluation_results_path)
        return p if p.is_absolute() else BASE_DIR / p

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    return Settings()
