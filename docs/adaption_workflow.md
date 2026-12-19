# Adaption Workflow Guide

This repository **does not** fake Adaption API calls or fabricate optimization/training outputs. Follow these exact steps on the official Adaption platform to produce your competition-grade dataset and fine-tuned model.

## Step 1 — Create Initial Dataset (Invent a Dataset)

1. Open [Adaption Platform](https://adaptionlabs.ai/app) → **Invent a Dataset**.
2. Optionally upload `dataset/raw/seed_dataset.jsonl` as seed inspiration.
3. Target **1,000–2,000 examples** covering:
   - Genuine job postings (~250)
   - Fake job advertisements (~250)
   - Recruitment email analysis (~200)
   - Fake offer letters (~150)
   - Registration / payment scams (~150)
   - Interview scams (~100)
   - Tamil recruitment scenarios (~100)
   - Hindi recruitment scenarios (~100)
4. Use the prompt specifying labels `GENUINE`, `SUSPICIOUS`, `HIGH_RISK`, `INSUFFICIENT_INFORMATION`, languages `en`/`ta`/`hi`, negative examples, difficult borderline examples, and strict non-accusatory explanations.
5. Export the unoptimized original dataset to `dataset/processed/original_dataset.jsonl`.

## Step 2 — Optimize Dataset (Adaptive Data)

1. Import `original_dataset.jsonl` into **Adaption Adaptive Data**.
2. Configure quality criteria:
   - Consistent JSON schema (`classification`, `risk_factors`, `explanation`, `recommendation`).
   - Balanced class coverage including `INSUFFICIENT_INFORMATION` and legitimate postings.
   - No fabricated company verification claims.
   - Natural English, Tamil, and Hindi phrasing.
   - Deduplication and diversity expansion.
3. Export the improved dataset to `dataset/processed/adapted_dataset.jsonl`.
4. Run our local audit and leakage check:
   ```powershell
   python training/training_report.py
   ```
   Verify **0 overlaps** against `dataset/evaluation/test_dataset.jsonl`.

## Step 3 — Train Model (AutoScientist)

1. Open **Adaption → AutoScientist**.
2. Select `adapted_dataset.jsonl` (keep `dataset/evaluation/test_dataset.jsonl` strictly held out).
3. Choose an open-weight instruction base model supported by Adaption.
4. Configure instruction fine-tuning with balanced classification, uncertainty handling, and multilingual understanding as objectives.
5. Monitor training and export the best checkpoint (or publish directly to Hugging Face Hub).

## Step 4 — Evaluate Before vs. After

```powershell
# 1. Baseline evaluation (demo rule-based or optional base HF model)
python training/baseline_evaluation.py
# or with base HF model:
python training/baseline_evaluation.py --base-model <base-hf-model-id>

# 2. Fine-tuned model evaluation (exact same held-out test set)
python training/evaluate_model.py --model-path <local-checkpoint-or-hf-id>

# 3. Print Markdown comparison report
python training/training_report.py
```

## Step 5 — Connect Model to JobShield AI

Set in `.env`:
```env
ENABLE_HF_MODEL=true
LOCAL_MODEL_PATH=<path-to-downloaded-model>
# or MODEL_ID=<your-hf-repo-id>
```
Restart FastAPI and verify `GET /model/info` reports `"model_mode": "fine_tuned_hf"`.
