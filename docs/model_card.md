# Model Card — JobShield AI

## Model Status
- **Current repository state:** No fine-tuned model weights are committed yet. The application runs in **explicit Demo Mode** (`demo_rule_based`) powered by `backend/services/risk_engine.py`.
- **Planned trained model:** An open-weight instruction model fine-tuned with **Adaption AutoScientist** on the Adaption-optimized multilingual dataset (`dataset/processed/adapted_dataset.jsonl`) and published to Hugging Face as `JobShield-AI-Indian-Recruitment-Assistant`.

## Intended Use
- Analyze job descriptions, recruitment emails, and offer letters for observable risk indicators.
- Support Indian job seekers in **English, Tamil, and Hindi** (fully aligned with the Adaption dataset and held-out evaluation set).
- Educate users on Indian hiring terms (CTC vs. in-hand salary, notice period, verification steps).

## Planned Roadmap
- Expand Adaption dataset generation and evaluation to additional scheduled Indian languages (e.g., Telugu, Kannada, Malayalam, Bengali, Marathi, Gujarati, Punjabi, Odia, Urdu) in future versions.

## Out-of-Scope / Limitations
- **Not a legal or forensic verification tool.** Cannot confirm whether a company or recruiter is genuinely fraudulent or legitimate.
- Does not query external live registries (MCA/LinkedIn/email MX records).
- Confidence scores are returned as `null` until properly calibrated on a validation set.

## Ethical Considerations & Safety
- Uses cautious, evidence-based phrasing ("risk indicators detected", "verify independently").
- Includes explicit `INSUFFICIENT_INFORMATION` class to avoid over-flagging normal messages.
- Includes prompt-injection detection to resist instruction-override attempts.
