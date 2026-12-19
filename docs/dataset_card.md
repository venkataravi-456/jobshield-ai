# Dataset Card — JobShield AI Multilingual Recruitment Dataset

## Overview
- **Purpose:** Train and evaluate an Indian recruitment risk-indicator assistant supporting English (`en`), Tamil (`ta`), and Hindi (`hi`).
- **Labels:** `GENUINE`, `SUSPICIOUS`, `HIGH_RISK`, `INSUFFICIENT_INFORMATION`.
- **Format:** JSONL with `instruction`, `input`, `output` (`classification`, `risk_factors`, `explanation`, `recommendation`), `language`, `category`, `label`, `source`.

## Files Currently in Repository
| File | Status | Description |
|---|---|---|
| `dataset/raw/seed_dataset.jsonl` | Populated (30 examples) | Hand-crafted **synthetic** seed examples across `en`, `ta`, `hi` |
| `dataset/processed/original_dataset.jsonl` | Populated (30 examples) | Export of seed dataset prior to Adaption expansion |
| `dataset/processed/adapted_dataset.jsonl` | Empty (pending Adaption) | Reserved for real Adaption Adaptive Data export |
| `dataset/evaluation/test_dataset.jsonl` | Populated (24 examples) | Strictly held-out **synthetic** test set (0 overlap with seed) |

> **Source & Disclosure:** Every example currently in this repository is **synthetic**, written specifically for bootstrapping, testing, and competition workflow preparation. None of them represent real reported scam incidents or verified real-world employer records.

## Known Limitations
- Current seed/test counts are small starter sets meant to bootstrap Adaption *Invent a Dataset* (target: 1,000–2,000 examples).
- Code-mixed romanized Tamil/Hindi (Tanglish/Hinglish) is not yet heavily represented.
- Label `GENUINE` reflects text-level standard process indicators only, not independent legal/corporate verification.

## License
Document the final license before publishing to Kaggle (recommended: CC BY 4.0 for synthetic instruction datasets, after verifying Adaption terms).
