"""Automated API tests for JobShield AI FastAPI endpoints."""

from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


def test_health_endpoint():
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert "model_mode" in body
    assert body["is_trained_model"] is False


def test_model_info_endpoint():
    r = client.get("/model/info")
    assert r.status_code == 200
    body = r.json()
    assert body["model_mode"] == "demo_rule_based"
    assert body["is_trained_model"] is False
    assert set(body["supported_languages"]) == {"en", "ta", "hi"}
    assert set(body["labels"]) == {"GENUINE", "SUSPICIOUS", "HIGH_RISK", "INSUFFICIENT_INFORMATION"}


def test_analyze_job_high_risk():
    r = client.post(
        "/analyze/job",
        json={"text": "Work from home typing! Pay Rs. 2,500 registration fee to start today."},
        headers={"X-Session-Id": "test-api-session"},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["classification"] == "HIGH_RISK"
    assert body["language"] == "en"
    assert body["is_trained_model"] is False
    assert body["confidence"] is None
    assert len(body["risk_factors"]) >= 1
    assert body["mode_notice"]


def test_analyze_job_genuine():
    r = client.post(
        "/analyze/job",
        json={
            "text": (
                "Role: Backend Developer. Location: Hyderabad. Skills: Python, FastAPI, PostgreSQL. "
                "Process: coding test, 2 technical interviews, HR round. Apply via official careers portal. "
                "No fee is charged at any stage."
            )
        },
        headers={"X-Session-Id": "test-api-session"},
    )
    assert r.status_code == 200
    assert r.json()["classification"] == "GENUINE"


def test_analyze_email_gmail_impersonation():
    r = client.post(
        "/analyze/email",
        json={
            "sender_email": "hr.tcs.careers2026@gmail.com",
            "subject": "Direct Interview Invitation",
            "text": "A recruiter contacted me using a Gmail account claiming to represent TCS.",
        },
        headers={"X-Session-Id": "test-api-session"},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["classification"] == "SUSPICIOUS"
    assert "gmail.com" in body["metadata"]["free_email_domains"]


def test_analyze_offer_extracts_fields_and_flags_deposit():
    r = client.post(
        "/analyze/offer",
        json={
            "text": (
                "Designation: Associate Engineer\n"
                "CTC: ₹15 LPA\n"
                "Joining Date: 15 July 2026\n"
                "Location: Bengaluru\n"
                "Please deposit ₹10,000 before joining."
            )
        },
        headers={"X-Session-Id": "test-api-session"},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["classification"] == "HIGH_RISK"
    fields = body["metadata"]["extracted_fields"]
    assert fields["designation"] == "Associate Engineer"
    assert fields["joining_date"] == "15 July 2026"
    assert fields["location"] == "Bengaluru"
    assert fields["salary"] is not None


def test_invalid_blank_input_rejected():
    r = client.post("/analyze/job", json={"text": "   "})
    assert r.status_code == 422


def test_invalid_short_input_rejected():
    r = client.post("/analyze/email", json={"text": "hi"})
    assert r.status_code == 422


def test_metrics_and_history_lifecycle():
    sess = {"X-Session-Id": "test-history-clean"}
    client.delete("/history", headers=sess)
    r0 = client.get("/metrics", headers=sess)
    assert r0.status_code == 200
    assert r0.json()["runtime_stats"]["total"] == 0

    client.post(
        "/analyze/job",
        json={"text": "Please pay Rs. 3,000 registration fee for job confirmation."},
        headers=sess,
    )
    r1 = client.get("/metrics", headers=sess)
    assert r1.json()["runtime_stats"]["total"] == 1
    assert r1.json()["runtime_stats"]["by_label"]["HIGH_RISK"] == 1

    h = client.get("/history", headers=sess).json()
    assert len(h["items"]) == 1

    cleared = client.delete("/history", headers=sess).json()
    assert cleared["deleted"] == 1


def test_upload_rejects_unsupported_extension():
    r = client.post(
        "/upload/extract",
        files={"file": ("malware.exe", b"MZ...", "application/octet-stream")},
    )
    assert r.status_code == 400


def test_upload_accepts_txt():
    r = client.post(
        "/upload/extract",
        files={"file": ("offer.txt", b"Role: Python Developer. No fee charged.", "text/plain")},
    )
    assert r.status_code == 200
    assert r.json()["char_count"] > 10
