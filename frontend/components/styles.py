"""Custom navy & blue SaaS styling for JobShield AI (light-theme safe)."""

import streamlit as st


def inject_styles() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        }

        /* Force crisp light canvas regardless of browser dark mode */
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"],
        [data-testid="stBottom"],
        [data-testid="stBottomBlockContainer"] {
            background: #F4F7FB !important;
            color: #0F172A !important;
        }

        header[data-testid="stHeader"] {
            background: #F4F7FB !important;
        }
        header[data-testid="stHeader"] * {
            color: #0F172A !important;
        }

        /* Main content text readability */
        [data-testid="stMain"] h1,
        [data-testid="stMain"] h2,
        [data-testid="stMain"] h3,
        [data-testid="stMain"] h4,
        [data-testid="stMain"] p,
        [data-testid="stMain"] li,
        [data-testid="stMain"] label,
        [data-testid="stMain"] .stMarkdown,
        [data-testid="stMain"] [data-testid="stCaptionContainer"],
        [data-testid="stMain"] [data-testid="stWidgetLabel"] p {
            color: #0F172A !important;
        }

        /* Inline code pills */
        [data-testid="stMain"] code {
            background: #E2E8F0 !important;
            color: #0F172A !important;
            padding: 0.12rem 0.4rem !important;
            border-radius: 6px !important;
            font-size: 0.86em !important;
        }

        /* Inputs, textareas, selectboxes, uploader, expander */
        [data-testid="stMain"] textarea,
        [data-testid="stMain"] input[type="text"] {
            background: #FFFFFF !important;
            color: #0F172A !important;
            border: 1px solid #CBD5E1 !important;
            border-radius: 10px !important;
        }
        [data-testid="stMain"] textarea::placeholder,
        [data-testid="stMain"] input::placeholder {
            color: #64748B !important;
        }

        [data-testid="stMain"] [data-baseweb="select"] > div {
            background: #FFFFFF !important;
            color: #0F172A !important;
            border: 1px solid #CBD5E1 !important;
            border-radius: 10px !important;
        }
        [data-testid="stMain"] [data-baseweb="select"] * {
            color: #0F172A !important;
        }

        [data-testid="stFileUploaderDropzone"] {
            background: #FFFFFF !important;
            border: 1.5px dashed #94A3B8 !important;
            border-radius: 12px !important;
        }
        [data-testid="stFileUploaderDropzone"] * {
            color: #334155 !important;
        }
        [data-testid="stFileUploaderDropzone"] button {
            background: #17418B !important;
            color: #FFFFFF !important;
            border: none !important;
        }

        /* Expander */
        [data-testid="stExpander"] {
            background: #FFFFFF !important;
            border: 1px solid #CBD5E1 !important;
            border-radius: 12px !important;
        }
        [data-testid="stExpander"] summary,
        [data-testid="stExpander"] summary * {
            color: #0F172A !important;
            font-weight: 600 !important;
        }

        /* Chat input */
        [data-testid="stChatInput"] > div {
            background: #FFFFFF !important;
            border: 1px solid #CBD5E1 !important;
            border-radius: 12px !important;
        }
        [data-testid="stChatInput"] textarea {
            background: #FFFFFF !important;
            color: #0F172A !important;
        }
        [data-testid="stChatInput"] textarea::placeholder {
            color: #64748B !important;
        }

        /* Sidebar styling */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0B1B3B 0%, #102A5C 100%) !important;
            color: #F1F5F9 !important;
        }
        section[data-testid="stSidebar"] * {
            color: #E2E8F0 !important;
        }
        section[data-testid="stSidebar"] code {
            background: rgba(255, 255, 255, 0.14) !important;
            color: #FFFFFF !important;
            padding: 0.12rem 0.4rem !important;
            border-radius: 6px !important;
        }
        section[data-testid="stSidebar"] hr {
            border-color: rgba(255,255,255,0.14);
        }

        /* Hero banner */
        .js-hero {
            background: linear-gradient(135deg, #0B1B3B 0%, #17418B 65%, #1E5BC6 100%);
            color: #FFFFFF !important;
            padding: 1.6rem 2rem;
            border-radius: 16px;
            box-shadow: 0 10px 28px rgba(11, 27, 59, 0.16);
            margin-bottom: 1.25rem;
        }
        .js-hero h1 {
            color: #FFFFFF !important;
            margin: 0 0 0.35rem 0;
            font-size: 1.85rem;
            font-weight: 700;
            letter-spacing: -0.02em;
        }
        .js-hero p,
        .js-hero em {
            color: #DBEAFE !important;
            margin: 0;
            font-size: 0.98rem;
        }

        /* Metric cards */
        .js-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 14px;
            padding: 1.1rem 1.25rem;
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
            margin-bottom: 0.75rem;
        }
        .js-metric-label {
            color: #64748B !important;
            font-size: 0.8rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            margin-bottom: 0.25rem;
        }
        .js-metric-value {
            color: #0F172A !important;
            font-size: 1.85rem;
            font-weight: 700;
            line-height: 1.1;
        }
        .js-metric-sub {
            color: #64748B !important;
            font-size: 0.78rem;
            margin-top: 0.25rem;
        }

        /* Status & Demo banner */
        .js-demo-banner {
            background: #EFF6FF;
            border: 1px solid #BFDBFE;
            border-left: 5px solid #2563EB;
            border-radius: 10px;
            padding: 0.75rem 1rem;
            color: #1E3A8A !important;
            font-size: 0.88rem;
            margin-bottom: 1rem;
        }
        .js-demo-banner strong {
            color: #1E3A8A !important;
        }
        .js-demo-banner code {
            background: #DBEAFE !important;
            color: #1E3A8A !important;
        }
        .js-trained-banner {
            background: #ECFDF5;
            border: 1px solid #A7F3D0;
            border-left: 5px solid #059669;
            border-radius: 10px;
            padding: 0.75rem 1rem;
            color: #065F46 !important;
            font-size: 0.88rem;
            margin-bottom: 1rem;
        }

        /* Classification badges */
        .js-badge {
            display: inline-block;
            padding: 0.35rem 0.85rem;
            border-radius: 999px;
            font-size: 0.85rem;
            font-weight: 700;
            letter-spacing: 0.03em;
        }
        .js-badge-GENUINE { background: #DCFCE7; color: #166534 !important; border: 1px solid #86EFAC; }
        .js-badge-SUSPICIOUS { background: #FEF3C7; color: #92400E !important; border: 1px solid #FCD34D; }
        .js-badge-HIGH_RISK { background: #FEE2E2; color: #991B1B !important; border: 1px solid #FCA5A5; }
        .js-badge-INSUFFICIENT_INFORMATION { background: #E0E7FF; color: #3730A3 !important; border: 1px solid #A5B4FC; }

        /* Buttons */
        [data-testid="stMain"] div.stButton > button {
            background: #FFFFFF !important;
            color: #0F172A !important;
            border: 1px solid #CBD5E1 !important;
            border-radius: 10px !important;
            font-weight: 500 !important;
        }
        [data-testid="stMain"] div.stButton > button:hover {
            border-color: #2563EB !important;
            color: #1E40AF !important;
            background: #EFF6FF !important;
        }
        [data-testid="stMain"] div.stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #17418B 0%, #2563EB 100%) !important;
            color: #FFFFFF !important;
            border: none !important;
            font-weight: 600 !important;
        }
        [data-testid="stMain"] div.stButton > button[kind="primary"] * {
            color: #FFFFFF !important;
        }

        /* Report box */
        .js-report {
            background: #FFFFFF;
            border: 1px solid #CBD5E1;
            border-radius: 14px;
            padding: 1.35rem 1.5rem;
            box-shadow: 0 6px 20px rgba(15, 23, 42, 0.05);
            margin-top: 0.75rem;
        }
        .js-footer {
            color: #64748B !important;
            font-size: 0.78rem;
            text-align: center;
            margin-top: 2rem;
            padding-top: 1rem;
            border-top: 1px solid #E2E8F0;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
