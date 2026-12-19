"""Job, Email, and Offer Letter Analyzer UI views."""

from typing import Optional

import streamlit as st

from frontend.components.api_client import BackendClient
from frontend.components.report import render_analysis_report

LANG_OPTIONS = {"Auto-detect": None, "English": "en", "Tamil (தமிழ்)": "ta", "Hindi (हिन्दी)": "hi"}


def _upload_helper(client: BackendClient, key: str) -> Optional[str]:
    uploaded = st.file_uploader(
        "Optional: upload a `.txt`, `.md`, or `.pdf` file (max 2 MB)",
        type=["txt", "md", "pdf"],
        key=key,
    )
    if uploaded is None:
        return None
    try:
        resp = client.extract_file_text(uploaded.name, uploaded.getvalue(), uploaded.type or "application/octet-stream")
        st.success(f"Extracted {resp['char_count']} characters from `{resp['filename']}`.")
        if resp.get("truncated"):
            st.warning("Text was truncated to fit the maximum input length.")
        return resp["text"]
    except Exception as exc:
        st.error(f"File extraction failed: {exc}")
        return None


def render_job_analyzer(client: BackendClient) -> None:
    st.markdown("## 💼 Job Description Analyzer")
    st.write("Paste a job posting or upload a file to check for suspicious phrases and recruitment risk indicators.")

    extracted = _upload_helper(client, "job_upload")
    text = st.text_area(
        "Job Description",
        value=extracted or "",
        height=200,
        placeholder="Paste the job posting text here (English, Tamil, or Hindi)...",
        key="job_text",
    )
    lang_label = st.selectbox("Response Language", list(LANG_OPTIONS.keys()), key="job_lang")

    col1, col2 = st.columns([1, 4])
    with col1:
        analyze = st.button("Analyze Job", type="primary", use_container_width=True)
    with col2:
        if st.button("Load Sample (Payment Scam)"):
            st.session_state["job_sample_result"] = client.analyze_job(
                "Work from home data entry job! Earn Rs. 45,000/month in 2 hours daily. Pay Rs. 2,000 registration fee to start today.",
                language=LANG_OPTIONS[lang_label],
            )

    if analyze:
        if len(text.strip()) < 5:
            st.warning("Please enter at least 5 characters.")
            return
        st.session_state["job_sample_result"] = client.analyze_job(text, language=LANG_OPTIONS[lang_label])

    if "job_sample_result" in st.session_state:
        render_analysis_report(st.session_state["job_sample_result"])


def render_email_analyzer(client: BackendClient) -> None:
    st.markdown("## 📧 Recruitment Email Analyzer")
    st.write("Inspect complete recruitment emails for free-domain impersonation, urgent fee demands, and unusual claims.")

    c1, c2 = st.columns(2)
    with c1:
        sender = st.text_input("Sender Email (optional)", placeholder="e.g., hr.tcs.careers@gmail.com")
    with c2:
        subject = st.text_input("Email Subject (optional)", placeholder="e.g., Congratulations! You are selected")

    extracted = _upload_helper(client, "email_upload")
    text = st.text_area(
        "Email Body",
        value=extracted or "",
        height=200,
        placeholder="Paste the recruitment email body here...",
        key="email_text",
    )
    lang_label = st.selectbox("Response Language", list(LANG_OPTIONS.keys()), key="email_lang")

    if st.button("Analyze Email", type="primary"):
        if len(text.strip()) < 5:
            st.warning("Please enter the email content (at least 5 characters).")
            return
        result = client.analyze_email(
            text,
            sender_email=sender.strip() or None,
            subject=subject.strip() or None,
            language=LANG_OPTIONS[lang_label],
        )
        render_analysis_report(result)


def render_offer_analyzer(client: BackendClient) -> None:
    st.markdown("## 📄 Offer Letter Analyzer")
    st.write("Paste offer letter text or upload a PDF/TXT to extract salary/designation/joining date and flag unusual payment clauses.")

    extracted = _upload_helper(client, "offer_upload")
    text = st.text_area(
        "Offer Letter Text",
        value=extracted or "",
        height=220,
        placeholder="Paste the offer letter excerpt here...",
        key="offer_text",
    )
    lang_label = st.selectbox("Response Language", list(LANG_OPTIONS.keys()), key="offer_lang")

    if st.button("Analyze Offer Letter", type="primary"):
        if len(text.strip()) < 5:
            st.warning("Please enter offer letter text (at least 5 characters).")
            return
        result = client.analyze_offer(text, language=LANG_OPTIONS[lang_label])
        render_analysis_report(result)
