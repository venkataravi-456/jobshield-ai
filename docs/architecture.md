# Architecture — JobShield AI

JobShield AI uses a modular single-model architecture designed so the **FastAPI backend** can serve either:
1. **Fine-tuned Hugging Face model** trained via Adaption AutoScientist (`model_mode: "fine_tuned_hf"`), or
2. **Explicit Demo Mode** (`model_mode: "demo_rule_based"`) powered by the transparent indicator engine when no checkpoint is loaded.

```mermaid
flowchart TD
    User["User (English / Tamil / Hindi)"] --> UI["Streamlit Frontend (8 Pages)"]
    UI --> API["FastAPI Backend"]
    API --> Clean["Input Cleaner & Prompt-Injection Detector"]
    Clean --> Lang["Language Detector (en / ta / hi)"]
    Lang --> Router{"Module / Intent"}
    Router --> Job["JobAnalyzerService"]
    Router --> Email["EmailAnalyzerService"]
    Router --> Offer["OfferAnalyzerService"]
    Router --> Chat["ChatService (+ Career Knowledge)"]
    Job --> Cls["RecruitmentClassifier"]
    Email --> Cls
    Offer --> Cls
    Chat --> Cls
    Cls --> Loader{"ModelLoader"}
    Loader -->|"ENABLE_HF_MODEL=true & weights valid"| HF["Fine-Tuned HF Model"]
    Loader -->|"Otherwise (Explicit Demo Mode)"| Rules["Risk Indicator Engine"]
    HF --> Exp["Explanation & Guardrail Layer"]
    Rules --> Exp
    Exp --> Store["SQLite History (redacted, per session)"]
    Exp --> UI
```

## Key Design Decisions

- **Single model, specialized services:** Job, email, and offer analyzers enrich input/output (e.g., email domain extraction, offer letter field parsing) while delegating classification to one `RecruitmentClassifier`.
- **Non-accusatory labeling:** The four labels (`GENUINE`, `SUSPICIOUS`, `HIGH_RISK`, `INSUFFICIENT_INFORMATION`) describe observable indicators, never confirmed fraud claims.
- **Prompt-injection defense:** `detect_prompt_injection()` flags override instructions inside user text, ignores them, and prevents high-risk fee indicators from being downgraded to `GENUINE` during injection attacks.
- **Redacted local history:** `HistoryStore` redacts long digit sequences (10–16 digits) and PAN-shaped tokens before persisting previews.
