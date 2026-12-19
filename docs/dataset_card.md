# Dataset Card — JobShield AI Multilingual Recruitment Dataset

## Overview
- **Kaggle Dataset:** https://www.kaggle.com/datasets/venkata1045301/jobshield-ai-indian-recruitment-fraud-dataset
- **Purpose:** Train and evaluate an Indian recruitment risk-indicator assistant supporting English (`en`), Tamil (`ta`), and Hindi (`hi`).
- **Labels:** `GENUINE`, `SUSPICIOUS`, `HIGH_RISK`, `INSUFFICIENT_INFORMATION`.
- **Format:** JSONL with `instruction`, `input`, `output` (`classification`, `risk_factors`, `explanation`, `recommendation`), `language`, `category`, `label`, `source`.

## Adaption Dataset Improvement (Real Before vs. After)

| Metric | Original (`Invented`) | Augmented (`Adaptive Data`) | Change |
|---|---:|---:|---:|
| Dataset ID | `d977906a-7be7-441a-ac54-2304d5f8ec7c` | `f51297c7-19cf-410c-872c-9f70e2fc4a1a` | — |
| Total rows | `1,000` | `20,000` | **`20× (+19,000)`** |
| Avg prompt length (Adaption `Measure`) | `75 words` | `194 words` | **`+158.7%`** |
| Avg completion length (Adaption `Measure`) | `131 words` | `523 words` | **`+299.2%`** |
| Domains | Career-workplace (60%), HR (24%), Technology (16%) | Career-workplace (60%), HR (24%), Technology (16%) | Preserved |
| Subdomains | Talent Acquisition, Cybersecurity, Job Search | Talent Acquisition, Cybersecurity, Job Search | Preserved |
| Languages | English, Tamil, Hindi | English, Tamil, Hindi | Preserved |

## Adaption Invented Dataset (Real Run)
- **Name:** `indian_job_fraud_detection`
- **Dataset ID:** `d977906a-7be7-441a-ac54-2304d5f8ec7c`
- **Raw export (`indian_job_fraud_detection.jsonl`):** `1,000 rows`, `0 duplicates`, `0` leakage vs `test_dataset.jsonl`
- **Average length:** `75 words` prompt / `131 words` completion (Adaption dashboard)
- **Domains:** Career-workplace (60%), HR (24%), Technology (16%)
- **Subdomains:** Talent Acquisition, Cybersecurity, Job Search
- **Languages (raw script-detected):** English (`861`), Hindi (`76`), Tamil (`63`)
- **Raw completion format audit:** `96` strict JSON, `2` fenced JSON, `867` structured Markdown/key-value, `35` unparsed
- **Normalized export (`original_dataset.jsonl`):** `965` strict-JSON rows parsed via `training/normalize_adaption_dataset.py`
  - **Label distribution (real measured):** `HIGH_RISK: 853`, `GENUINE: 53`, `SUSPICIOUS: 47`, `INSUFFICIENT_INFORMATION: 12`
  - **Language distribution (real measured):** `en: 826`, `hi: 76`, `ta: 63`
- **Key data-quality finding:** Raw generated examples skewed heavily toward `HIGH_RISK` (88.4%) and mixed JSON/Markdown formatting — motivating Adaptive Data expansion (`+9,500` domain + `+9,500` diversity rows inside AutoScientist) and dual JSON/Markdown output parsing in `backend/models/classifier.py`.

## Files Currently in Repository
| File | Status | Description |
|---|---|---|
| `dataset/raw/seed_dataset.jsonl` | Populated (30 examples) | Hand-crafted **synthetic** seed examples across `en`, `ta`, `hi` |
| `dataset/processed/indian_job_fraud_detection.jsonl` | Populated (1,000 examples) | Raw Adaption *Invent a Dataset* export (unmodified) |
| `dataset/processed/original_dataset.jsonl` | Populated (965 examples) | Normalized strict-JSON version of the Adaption export |
| `dataset/processed/adapted_dataset.jsonl` | Empty (pending export) | Reserved for post-augmentation/Adaptive Data export |
| `dataset/evaluation/test_dataset.jsonl` | Populated (24 examples) | Strictly held-out **synthetic** test set (0 overlap with seed & Adaption) |

> **Source & Disclosure:** Every example currently in this repository is **synthetic**, written specifically for bootstrapping, testing, and competition workflow preparation. None of them represent real reported scam incidents or verified real-world employer records.

## Known Limitations
- Current seed/test counts are small starter sets meant to bootstrap Adaption *Invent a Dataset* (target: 1,000–2,000 examples).
- Code-mixed romanized Tamil/Hindi (Tanglish/Hinglish) is not yet heavily represented.
- Label `GENUINE` reflects text-level standard process indicators only, not independent legal/corporate verification.

## License
Document the final license before publishing to Kaggle (recommended: CC BY 4.0 for synthetic instruction datasets, after verifying Adaption terms).
