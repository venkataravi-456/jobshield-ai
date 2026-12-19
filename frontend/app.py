"""JobShield AI — Streamlit SaaS Frontend."""

import os
import sys
import uuid
from pathlib import Path

import streamlit as st

# Ensure project root is importable when running `streamlit run frontend/app.py`
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from frontend.components.analyzers import (
    render_email_analyzer,
    render_job_analyzer,
    render_offer_analyzer,
)
from frontend.components.api_client import BackendClient
from frontend.components.chat_interface import render_chat_interface
from frontend.components.dashboard import (
    render_history_page,
    render_home_dashboard,
    render_model_performance,
)
from frontend.components.report import render_mode_banner
from frontend.components.styles import inject_styles


st.set_page_config(
    page_title="JobShield AI — Recruitment Intelligence",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_styles()

if "session_id" not in st.session_state:
    st.session_state["session_id"] = f"ui-{uuid.uuid4().hex[:12]}"

api_url = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
client = BackendClient(base_url=api_url, session_id=st.session_state["session_id"])

with st.sidebar:
    st.markdown("## 🛡️ JobShield AI")
    st.caption("India's Multilingual Recruitment Intelligence Assistant")
    st.markdown("---")
    page = st.radio(
        "Navigation",
        [
            "Home Dashboard",
            "Job Analyzer",
            "Email Analyzer",
            "Offer Letter Analyzer",
            "AI Chat Assistant",
            "Analysis History",
            "Model Performance",
            "About Project",
        ],
        label_visibility="collapsed",
    )
    st.markdown("---")
    st.caption(f"Backend: `{api_url}`")
    st.caption("Languages: English • தமிழ் • हिन्दी")

health = client.health()
if health is None:
    st.error(
        f"Cannot reach FastAPI backend at `{api_url}`. Start it with:\n\n"
        "`uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload`"
    )
    st.stop()

try:
    info = client.model_info()
    render_mode_banner(
        is_trained_model=bool(info.get("is_trained_model")),
        model_mode=str(info.get("model_mode", "demo_rule_based")),
        model_name=info.get("model_name"),
    )
except Exception:
    render_mode_banner(False, "demo_rule_based", None)

if page == "Home Dashboard":
    render_home_dashboard(client)
elif page == "Job Analyzer":
    render_job_analyzer(client)
elif page == "Email Analyzer":
    render_email_analyzer(client)
elif page == "Offer Letter Analyzer":
    render_offer_analyzer(client)
elif page == "AI Chat Assistant":
    render_chat_interface(client)
elif page == "Analysis History":
    render_history_page(client)
elif page == "Model Performance":
    render_model_performance(client)
elif page == "About Project":
    st.markdown("## About JobShield AI")
    st.markdown(
        """
        **Tagline:** *Don't just find a job. Verify it before you trust it.*

        JobShield AI helps Indian job seekers inspect job postings, recruitment emails, and offer letters
        in **English, Tamil, and Hindi**. It highlights observable risk indicators, handles insufficient information
        transparently, and avoids claiming confirmed fraud without independent evidence.

        ### Built for the Adaption Adaptive Intelligence Challenge
        - **Dataset Creation:** Adaption *Invent a Dataset* (`dataset/raw/seed_dataset.jsonl` bootstraps the workflow).
        - **Dataset Optimization:** Adaption *Adaptive Data* (see `docs/adaption_workflow.md`).
        - **Model Training:** Adaption *AutoScientist* fine-tuned checkpoint loaded via Hugging Face / local path.
        - **Integrity Commitment:** No fabricated evaluation metrics, no fake Adaption API calls, and an explicit Demo Mode banner whenever a trained checkpoint is not loaded.

        ### Classification Labels
        - `GENUINE` — Multiple standard hiring indicators, no high-risk warning signs.
        - `SUSPICIOUS` — Warning indicators present (e.g., free email domain, no interview); verify independently.
        - `HIGH_RISK` — Strong scam-pattern indicators (e.g., upfront fee, OTP, prepaid task deposit).
        - `INSUFFICIENT_INFORMATION` — Not enough verifiable evidence to conclude either way.
        """
    )

st.markdown(
    '<div class="js-footer">JobShield AI • Flags observable risk indicators only — always verify employers independently.</div>',
    unsafe_allow_html=True,
)
