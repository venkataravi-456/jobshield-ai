"""Home Dashboard, Analysis History, and Model Performance views."""

from typing import Any, Dict

import altair as alt
import pandas as pd
import streamlit as st

from frontend.components.api_client import BackendClient


def render_home_dashboard(client: BackendClient) -> None:
    st.markdown(
        """
        <div class="js-hero">
            <h1>🛡️ JobShield AI</h1>
            <p>India's Multilingual Recruitment Intelligence Assistant — <em>Don't just find a job. Verify it before you trust it.</em></p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    try:
        data = client.metrics()
    except Exception as exc:
        st.error(f"Could not load dashboard metrics from backend: {exc}")
        return

    runtime = data.get("runtime_stats", {})
    by_label = runtime.get("by_label", {})
    total = int(runtime.get("total", 0))
    genuine = int(by_label.get("GENUINE", 0))
    suspicious = int(by_label.get("SUSPICIOUS", 0))
    high_risk = int(by_label.get("HIGH_RISK", 0))
    insufficient = int(by_label.get("INSUFFICIENT_INFORMATION", 0))

    c1, c2, c3, c4, c5 = st.columns(5)
    cards = [
        (c1, "Total Analyses", total, "This session (real DB count)"),
        (c2, "Genuine", genuine, "Standard hiring indicators"),
        (c3, "Suspicious", suspicious, "Needs verification"),
        (c4, "High Risk", high_risk, "Strong scam indicators"),
        (c5, "Insufficient Info", insufficient, "Unverified / missing facts"),
    ]
    for col, label, val, sub in cards:
        with col:
            st.markdown(
                f"""
                <div class="js-card">
                    <div class="js-metric-label">{label}</div>
                    <div class="js-metric-value">{val}</div>
                    <div class="js-metric-sub">{sub}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    col_left, col_right = st.columns(2)
    with col_left:
        st.markdown("### Classification Distribution")
        if total == 0:
            st.info(
                "No analyses recorded yet in this session. Try the **Job Analyzer**, **Email Analyzer**, "
                "**Offer Letter Analyzer**, or **AI Chat Assistant** to see live analytics here. "
                "(No fake/placeholder metrics are shown.)"
            )
        else:
            df = pd.DataFrame(
                [
                    {"Classification": "GENUINE", "Count": genuine},
                    {"Classification": "SUSPICIOUS", "Count": suspicious},
                    {"Classification": "HIGH_RISK", "Count": high_risk},
                    {"Classification": "INSUFFICIENT_INFORMATION", "Count": insufficient},
                ]
            )
            chart = (
                alt.Chart(df)
                .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6)
                .encode(
                    x=alt.X("Classification:N", sort=None, title=""),
                    y=alt.Y("Count:Q", title="Analyses"),
                    color=alt.Color(
                        "Classification:N",
                        scale=alt.Scale(
                            domain=["GENUINE", "SUSPICIOUS", "HIGH_RISK", "INSUFFICIENT_INFORMATION"],
                            range=["#16A34A", "#D97706", "#DC2626", "#4F46E5"],
                        ),
                        legend=None,
                    ),
                    tooltip=["Classification", "Count"],
                )
                .properties(height=280)
            )
            st.altair_chart(chart, use_container_width=True)

    with col_right:
        st.markdown("### Analyses by Language")
        by_lang = runtime.get("by_language", {})
        if not by_lang:
            st.info("Language usage will appear here once you analyze English, Tamil, or Hindi messages.")
        else:
            lang_map = {"en": "English", "ta": "Tamil", "hi": "Hindi"}
            ldf = pd.DataFrame(
                [{"Language": lang_map.get(k, k), "Count": v} for k, v in by_lang.items()]
            )
            lchart = (
                alt.Chart(ldf)
                .mark_arc(innerRadius=55)
                .encode(
                    theta=alt.Theta("Count:Q"),
                    color=alt.Color("Language:N", scale=alt.Scale(range=["#1E40AF", "#0EA5E9", "#6366F1"])),
                    tooltip=["Language", "Count"],
                )
                .properties(height=280)
            )
            st.altair_chart(lchart, use_container_width=True)

    st.markdown("### Quick Start")
    st.markdown(
        "- **Job / Email / Offer Analyzers:** Paste text or upload a `.txt`, `.md`, or `.pdf` file (max 2 MB).\n"
        "- **AI Chat Assistant:** Ask career questions or verify messages in **English, Tamil (தமிழ்), or Hindi (हिन्दी)**.\n"
        "- **Model Performance:** Inspect real before-vs-after Adaption evaluation metrics once generated."
    )


def render_history_page(client: BackendClient) -> None:
    st.markdown("## 🕒 Analysis History")
    st.caption("History is stored locally for your current session only (long digit runs and PAN patterns are redacted).")

    col_a, col_b = st.columns([4, 1])
    with col_b:
        if st.button("Clear History", type="secondary", use_container_width=True):
            deleted = client.clear_history()
            st.success(f"Cleared {deleted} record(s).")
            st.rerun()

    items = client.history(limit=100)
    if not items:
        st.info("No analysis history yet for this session.")
        return

    df = pd.DataFrame(
        [
            {
                "Time (UTC)": i["created_at"][:19].replace("T", " "),
                "Module": i["endpoint"],
                "Language": i["language"],
                "Classification": i["classification"],
                "Mode": i["model_mode"],
                "Preview": i["input_preview"][:120],
            }
            for i in items
        ]
    )
    st.dataframe(df, use_container_width=True, hide_index=True)


def render_model_performance(client: BackendClient) -> None:
    st.markdown("## 📊 Model Performance & Evaluation")
    data = client.metrics()
    eval_data: Dict[str, Any] = data.get("evaluation", {})
    status = eval_data.get("status", "not_evaluated")

    if status != "evaluated":
        st.warning(
            "No trained model evaluation results exist yet (`status: not_evaluated`). "
            "JobShield AI never displays fabricated accuracy numbers."
        )
        st.markdown("### How to Generate Real Evaluation Metrics")
        st.code(
            "python training/baseline_evaluation.py\n"
            "# After training your model in Adaption AutoScientist and downloading weights:\n"
            "python training/evaluate_model.py --model-path <path-or-hf-id>\n"
            "python training/training_report.py",
            language="bash",
        )
        st.json(eval_data)
        return

    baseline = eval_data.get("baseline") or {}
    fine_tuned = eval_data.get("fine_tuned") or {}
    rows = []
    for metric_key, label in [
        ("accuracy", "Accuracy"),
        ("precision_macro", "Macro Precision"),
        ("recall_macro", "Macro Recall"),
        ("f1_macro", "Macro F1"),
    ]:
        b_val = baseline.get(metric_key)
        f_val = fine_tuned.get(metric_key)
        rows.append(
            {
                "Metric": label,
                "Baseline": f"{b_val:.4f}" if isinstance(b_val, (int, float)) else "—",
                "Fine-Tuned": f"{f_val:.4f}" if isinstance(f_val, (int, float)) else "—",
                "Delta": f"{(f_val - b_val):+.4f}"
                if isinstance(b_val, (int, float)) and isinstance(f_val, (int, float))
                else "—",
            }
        )
    st.table(pd.DataFrame(rows))

    per_lang = eval_data.get("per_language")
    if per_lang:
        st.markdown("### Per-Language Results")
        st.json(per_lang)
    if eval_data.get("confusion_matrix"):
        st.markdown("### Confusion Matrix")
        st.json(eval_data["confusion_matrix"])
