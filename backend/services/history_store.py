"""Local SQLite analysis history store (zero fake data; scoped by session_id)."""

from contextlib import contextmanager
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
from typing import Any, Dict, List

from backend.utils.text_cleaner import strip_for_history


class HistoryStore:
    def __init__(self, db_path: Path, enabled: bool = True) -> None:
        self.db_path = db_path
        self.enabled = enabled
        if self.enabled:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            self._init_db()

    @contextmanager
    def _connect(self):
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS analyses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    endpoint TEXT NOT NULL,
                    language TEXT NOT NULL,
                    classification TEXT NOT NULL,
                    model_mode TEXT NOT NULL,
                    is_trained_model INTEGER NOT NULL,
                    risk_factors_json TEXT NOT NULL,
                    input_preview TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_analyses_session ON analyses (session_id, created_at DESC)"
            )

    def record(
        self,
        *,
        session_id: str,
        endpoint: str,
        language: str,
        classification: str,
        model_mode: str,
        is_trained_model: bool,
        risk_factors: List[str],
        raw_input: str,
    ) -> None:
        if not self.enabled:
            return
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO analyses (
                    session_id, endpoint, language, classification,
                    model_mode, is_trained_model, risk_factors_json,
                    input_preview, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    session_id or "default",
                    endpoint,
                    language,
                    classification,
                    model_mode,
                    1 if is_trained_model else 0,
                    json.dumps(risk_factors, ensure_ascii=False),
                    strip_for_history(raw_input),
                    datetime.now(timezone.utc).isoformat(),
                ),
            )

    def get_history(self, session_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        if not self.enabled:
            return []
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, endpoint, language, classification, model_mode,
                       is_trained_model, risk_factors_json, input_preview, created_at
                FROM analyses
                WHERE session_id = ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (session_id or "default", min(max(limit, 1), 200)),
            ).fetchall()
        return [
            {
                "id": r["id"],
                "endpoint": r["endpoint"],
                "language": r["language"],
                "classification": r["classification"],
                "model_mode": r["model_mode"],
                "is_trained_model": bool(r["is_trained_model"]),
                "risk_factors": json.loads(r["risk_factors_json"]),
                "input_preview": r["input_preview"],
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    def get_stats(self, session_id: str | None = None) -> Dict[str, Any]:
        if not self.enabled:
            return {"total": 0, "by_label": {}, "by_endpoint": {}, "by_language": {}}
        where = "WHERE session_id = ?" if session_id else ""
        params: tuple[Any, ...] = (session_id,) if session_id else ()
        with self._connect() as conn:
            total = conn.execute(f"SELECT COUNT(*) FROM analyses {where}", params).fetchone()[0]
            label_rows = conn.execute(
                f"SELECT classification, COUNT(*) as c FROM analyses {where} GROUP BY classification",
                params,
            ).fetchall()
            ep_rows = conn.execute(
                f"SELECT endpoint, COUNT(*) as c FROM analyses {where} GROUP BY endpoint",
                params,
            ).fetchall()
            lang_rows = conn.execute(
                f"SELECT language, COUNT(*) as c FROM analyses {where} GROUP BY language",
                params,
            ).fetchall()
        return {
            "total": total,
            "by_label": {r["classification"]: r["c"] for r in label_rows},
            "by_endpoint": {r["endpoint"]: r["c"] for r in ep_rows},
            "by_language": {r["language"]: r["c"] for r in lang_rows},
        }

    def clear_session(self, session_id: str) -> int:
        if not self.enabled:
            return 0
        with self._connect() as conn:
            cur = conn.execute("DELETE FROM analyses WHERE session_id = ?", (session_id or "default",))
            return cur.rowcount
