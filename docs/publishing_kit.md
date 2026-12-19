# JobShield AI — Publishing Kit (GitHub, Kaggle, Hugging Face & Form)

Copy-paste ready text for your three public links and the competition form.
> Replace bracketed placeholders (`[REPLACE ...]`) **only with real measured numbers and real URLs** after Adaption finishes. Never invent metrics.

---

## 1. GitHub Repository (`jobshield-ai`)

**Suggested Repo Description:**
> India's Multilingual Recruitment Intelligence Assistant (English, Tamil, Hindi) — built with FastAPI, Streamlit, and Adaption (Invent a Dataset → Adaptive Data → AutoScientist). Flags observable job scam risk indicators without unsupported accusations.

**Suggested Topics/Tags:**
`adaption` `nlp` `multilingual` `fastapi` `streamlit` `india` `job-scam-detection` `tamil` `hindi` `huggingface`

**Push Commands (run after creating an empty public repo named `jobshield-ai` on GitHub):**
```powershell
git add .
git commit -m "Initial commit: JobShield AI full-stack app, datasets, tests, docs"
git remote add origin https://github.com/<YOUR_GITHUB_USERNAME>/jobshield-ai.git
git push -u origin main
```

---

## 2. Kaggle Dataset Page

**Title:** `JobShield AI – Indian Multilingual Recruitment Fraud Dataset`

**Subtitle:** `Synthetic multilingual (English, Tamil, Hindi) instruction dataset for Indian job scam risk-indicator analysis, optimized via Adaption.`

**Tags:** `nlp`, `text-classification`, `multilingual`, `india`, `synthetic-data`, `instruction-tuning`

**License:** `CC BY 4.0` (verify Adaption export terms before selecting final license)

**Files to Upload:**
- `dataset/processed/original_dataset.jsonl`
- `dataset/processed/adapted_dataset.jsonl`
- `dataset/evaluation/test_dataset.jsonl`
- `docs/dataset_card.md`

**Description (copy-paste):**
```markdown
## Overview
JobShield AI is a multilingual instruction dataset designed to train and evaluate an Indian recruitment risk-indicator assistant in **English (`en`), Tamil (`ta`), and Hindi (`hi`)**.

## Labels
- `GENUINE`: Standard hiring indicators present, no high-risk warning signs.
- `SUSPICIOUS`: Unusual or warning indicators present; independent verification needed.
- `HIGH_RISK`: Strong scam-pattern indicators (e.g., upfront fee, OTP, prepaid task deposit).
- `INSUFFICIENT_INFORMATION`: Not enough verifiable details to conclude either way.

## Included Files
- `original_dataset.jsonl` — Initial dataset generated via Adaption Invent a Dataset (`[REPLACE ROW COUNT]` rows).
- `adapted_dataset.jsonl` — Improved dataset exported from Adaption Adaptive Data (`[REPLACE ROW COUNT]` rows).
- `test_dataset.jsonl` — Strictly held-out synthetic evaluation set (`[REPLACE ROW COUNT]` rows, 0 overlap with training).

## Schema (JSONL)
Each line contains `instruction`, `input`, `output` (`classification`, `risk_factors`, `explanation`, `recommendation`), `language`, `category`, and `label`.

## Source & Ethical Disclosure
All rows are **synthetic** scenarios crafted for research, education, and the Adaption Adaptive Intelligence Challenge. They do not represent verified real-world scam reports or real employer records. The assistant identifies observable risk indicators only and never claims confirmed fraud without independent verification.
```

---

## 3. Hugging Face Model Card (`JobShield-AI-Indian-Recruitment-Assistant`)

**Copy-paste into Hugging Face `README.md`:**
```markdown
---
language:
  - en
  - ta
  - hi
license: mit
tags:
  - adaption
  - autoscientist
  - recruitment
  - fraud-detection
  - india
  - multilingual
  - instruction-finetuning
---

# JobShield-AI-Indian-Recruitment-Assistant

**Don't just find a job. Verify it before you trust it.**

Fine-tuned open-weight model trained via **Adaption AutoScientist** on the Adaption-optimized multilingual Indian recruitment dataset (`JobShield AI`).

## Base Model & Training
- **Base model:** `google/gemma-3-4b-pt` (4B, LoRA `r=16`, `alpha=32`, `lr=1e-5`, cosine, `n_epochs=1`)
- **Training platform:** Adaption AutoScientist (1× NVIDIA H100 80GB, SFT, `train_on_inputs=false`)
- **Training data:** 1,000 invented rows (`indian_job_fraud_detection`) + 9,500 domain expansion + 9,500 diversity expansion (20,000 datapoints)
- **Dataset:** https://www.kaggle.com/datasets/venkata1045301/jobshield-ai-indian-recruitment-fraud-dataset
- **Source code:** https://github.com/venkataravi-456/jobshield-ai

## Supported Languages & Labels
- **Languages:** English (`en`), Tamil (`ta`), Hindi (`hi`)
- **Labels:** `GENUINE`, `SUSPICIOUS`, `HIGH_RISK`, `INSUFFICIENT_INFORMATION`

## Evaluation (Held-Out Test Set)
Evaluated on the same unseen held-out test set (`test_dataset.jsonl`, `[REPLACE COUNT]` examples).

| Metric | Baseline | Fine-Tuned (Adaption) | Delta |
|---|---:|---:|---:|
| Accuracy | `[ACTUAL]` | `[ACTUAL]` | `[ACTUAL]` |
| Macro Precision | `[ACTUAL]` | `[ACTUAL]` | `[ACTUAL]` |
| Macro Recall | `[ACTUAL]` | `[ACTUAL]` | `[ACTUAL]` |
| Macro F1 | `[ACTUAL]` | `[ACTUAL]` | `[ACTUAL]` |

## Limitations & Responsible Use
- Identifies observable **risk indicators** from user-provided text only.
- Cannot independently verify legal company registration or recruiter employment.
- Should not be used as the sole basis for legal accusations of fraud.
```

---

## 4. Competition Submission Form (Short Summary Draft)

**Project Name:** JobShield AI – India's Multilingual Recruitment Intelligence Assistant

**Tagline:** Don't just find a job. Verify it before you trust it.

**Summary (copy-paste & fill real numbers):**
> Indian job seekers frequently face fake job offers, upfront registration/BGV fee requests, prepaid task scams, and brand impersonation. JobShield AI is an open-source, multilingual (English, Tamil, Hindi) FastAPI + Streamlit assistant powered by an Adaption-optimized dataset and AutoScientist fine-tuned model. Unlike generic chatbots, it classifies recruitment messages into `GENUINE`, `SUSPICIOUS`, `HIGH_RISK`, and `INSUFFICIENT_INFORMATION`, handles adversarial prompt injection, refuses to fabricate company verification results, and explains safe next steps in the user's language.
>
> **Dataset Improvement (Adaption):** Generated `1,000` rows with Invent a Dataset and expanded via Adaptive Data to `20,000` rows (`20×`, avg prompt `72.5 → 194.3` words, avg completion `122.1 → 523.4` words, `11,719` rows with reasoning traces, `0` test leakage).
> **Model Improvement (Adaption AutoScientist):** Fine-tuned `google/gemma-3-4b-pt` LoRA (`adaption_gemma_3_4b_pt_indian_job_fraud_detecti_eb3ee7d5`) on 1× H100 80GB. **AutoScientist Win Rate jumped from `26` (base) to `75` (adapted) — `Gain: 74.5%` on the Adaption dashboard.**
>
> **Links:**
> - GitHub: https://github.com/venkataravi-456/jobshield-ai
> - Kaggle Dataset: https://www.kaggle.com/datasets/venkata1045301/jobshield-ai-indian-recruitment-fraud-dataset
> - Hugging Face Model: https://huggingface.co/Venkat456/JobShield-AI-Indian-Recruitment-Assistant
