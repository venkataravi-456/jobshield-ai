"""Reusable analysis report card component."""

import html
from typing import Any, Dict

import streamlit as st


LANG_LABELS = {"en": "English", "ta": "Tamil (தமிழ்)", "hi": "Hindi (हिन्दी)"}


def render_mode_banner(is_trained_model: bool, model_mode: str, model_name: str | None = None) -> None:
    if is_trained_model:
        st.markdown(
            f'<div class="js-trained-banner"><strong>Fine-Tuned Model Active:</strong> '
            f'<code>{html.escape(model_name or model_mode)}</code></div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<div class="js-demo-banner"><strong>Demo Mode Active:</strong> '
            'No fine-tuned Hugging Face / Adaption model is loaded yet. '
            'Results below come from the transparent rule-based indicator engine — '
            '<strong>not</strong> a trained ML model prediction. Configure <code>ENABLE_HF_MODEL=true</code> '
            'and <code>LOCAL_MODEL_PATH</code>/<code>MODEL_ID</code> once AutoScientist training completes.</div>',
            unsafe_allow_html=True,
        )


def render_analysis_report(result: Dict[str, Any]) -> None:
    label = result.get("classification", "INSUFFICIENT_INFORMATION")
    lang = result.get("language", "en")
    risk_factors = result.get("risk_factors", [])
    positive = result.get("positive_signals", [])
    details = result.get("indicator_details", [])
    explanation = result.get("explanation", "")
    recommendation = result.get("recommendation", "")
    disclaimer = result.get("disclaimer", "")
    confidence = result.get("confidence")
    injection = result.get("prompt_injection_detected", False)
    metadata = result.get("metadata", {})

    st.markdown('<div class="js-report">', unsafe_allow_html=True)
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        st.markdown(
            f'<span class="js-badge js-badge-{html.escape(label)}">{html.escape(label.replace("_", " "))}</span>',
            unsafe_allow_html=True,
        )
    with col2:
        st.caption(f"Language: **{LANG_LABELS.get(lang, lang)}**")
    with col3:
        if confidence is not None:
            st.caption(f"Calibrated Confidence: **{confidence:.1%}**")
        else:
            st.caption("Confidence: **N/A (uncalibrated)**")

    if injection:
        st.warning("Prompt-override instructions were detected in the input and ignored.")

    st.markdown("#### Explanation")
    st.write(explanation)

    c_left, c_right = st.columns(2)
    with c_left:
        st.markdown("#### Detected Risk Indicators")
        if risk_factors:
            for rf in risk_factors:
                st.markdown(f"- {rf}")
        else:
            st.caption("No specific risk indicators triggered from this text.")

    with c_right:
        st.markdown("#### Standard Process Indicators")
        if positive:
            for ps in positive:
                st.markdown(f"- {ps}")
        else:
            st.caption("No standard hiring process indicators detected.")

    if details:
        with st.expander("Evidence excerpts from input"):
            for d in details:
                sev = d.get("severity", "medium").upper()
                st.markdown(f"**[{sev}] {d.get('label', '')}**  \n`{d.get('evidence', '')}`")

    # Offer letter / Email metadata extras
    extracted = metadata.get("extracted_fields")
    if extracted:
        st.markdown("#### Extracted Offer Letter Fields")
        ef_cols = st.columns(3)
        keys = [
            ("designation", "Designation"),
            ("salary", "Salary / CTC"),
            ("joining_date", "Joining Date"),
            ("location", "Location"),
            ("notice_period", "Notice Period"),
            ("probation", "Probation"),
        ]
        for idx, (k, title) in enumerate(keys):
            with ef_cols[idx % 3]:
                val = extracted.get(k) or "Not found"
                st.markdown(f"**{title}:** {val}")

    if metadata.get("analysis_type") == "recruitment_email":
        emails = metadata.get("detected_emails", [])
        free_domains = metadata.get("free_email_domains", [])
        if emails:
            st.markdown(f"**Detected Email Addresses:** {', '.join(f'`{e}`' for e in emails)}")
        if free_domains:
            st.warning(f"Free email provider(s) detected: {', '.join(free_domains)}")

    st.markdown("#### Recommended Next Steps")
    st.info(recommendation)
    st.caption(disclaimer)
    st.markdown("</div>", unsafe_allow_html=True)
