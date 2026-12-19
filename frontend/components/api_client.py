"""HTTP client talking to the JobShield AI FastAPI backend."""

import os
from typing import Any, Dict, List, Optional

import requests

DEFAULT_API_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")


class BackendClient:
    def __init__(self, base_url: str = DEFAULT_API_URL, session_id: str = "local-ui", timeout: int = 30) -> None:
        self.base_url = base_url.rstrip("/")
        self.session_id = session_id
        self.timeout = timeout

    @property
    def _headers(self) -> Dict[str, str]:
        return {"X-Session-Id": self.session_id}

    def health(self) -> Optional[Dict[str, Any]]:
        try:
            r = requests.get(f"{self.base_url}/health", timeout=4)
            r.raise_for_status()
            return r.json()
        except Exception:
            return None

    def model_info(self) -> Dict[str, Any]:
        r = requests.get(f"{self.base_url}/model/info", headers=self._headers, timeout=self.timeout)
        r.raise_for_status()
        return r.json()

    def metrics(self) -> Dict[str, Any]:
        r = requests.get(f"{self.base_url}/metrics", headers=self._headers, timeout=self.timeout)
        r.raise_for_status()
        return r.json()

    def analyze_job(self, text: str, language: Optional[str] = None) -> Dict[str, Any]:
        r = requests.post(
            f"{self.base_url}/analyze/job",
            json={"text": text, "language": language},
            headers=self._headers,
            timeout=self.timeout,
        )
        r.raise_for_status()
        return r.json()

    def analyze_email(
        self,
        text: str,
        sender_email: Optional[str] = None,
        subject: Optional[str] = None,
        language: Optional[str] = None,
    ) -> Dict[str, Any]:
        r = requests.post(
            f"{self.base_url}/analyze/email",
            json={
                "text": text,
                "sender_email": sender_email or None,
                "subject": subject or None,
                "language": language,
            },
            headers=self._headers,
            timeout=self.timeout,
        )
        r.raise_for_status()
        return r.json()

    def analyze_offer(self, text: str, language: Optional[str] = None) -> Dict[str, Any]:
        r = requests.post(
            f"{self.base_url}/analyze/offer",
            json={"text": text, "language": language},
            headers=self._headers,
            timeout=self.timeout,
        )
        r.raise_for_status()
        return r.json()

    def chat(self, message: str, history: List[Dict[str, str]], language: Optional[str] = None) -> Dict[str, Any]:
        r = requests.post(
            f"{self.base_url}/chat",
            json={"message": message, "history": history, "language": language},
            headers=self._headers,
            timeout=self.timeout,
        )
        r.raise_for_status()
        return r.json()

    def history(self, limit: int = 50) -> List[Dict[str, Any]]:
        r = requests.get(
            f"{self.base_url}/history",
            params={"limit": limit},
            headers=self._headers,
            timeout=self.timeout,
        )
        r.raise_for_status()
        return r.json().get("items", [])

    def clear_history(self) -> int:
        r = requests.delete(f"{self.base_url}/history", headers=self._headers, timeout=self.timeout)
        r.raise_for_status()
        return int(r.json().get("deleted", 0))

    def extract_file_text(self, filename: str, content: bytes, mime_type: str = "application/octet-stream") -> Dict[str, Any]:
        r = requests.post(
            f"{self.base_url}/upload/extract",
            files={"file": (filename, content, mime_type)},
            headers=self._headers,
            timeout=self.timeout,
        )
        r.raise_for_status()
        return r.json()
