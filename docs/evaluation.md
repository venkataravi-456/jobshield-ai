# Evaluation Guide & Methodology

JobShield AI evaluates both the **baseline** and the **Adaption fine-tuned model** on the exact same held-out test set (`dataset/evaluation/test_dataset.jsonl`), which must remain strictly disjoint from all training/seed/adapted datasets.

## Metrics Tracked
- **Accuracy** — overall exact match rate across all 4 labels.
- **Macro Precision / Recall / F1** — balanced performance across `GENUINE`, `SUSPICIOUS`, `HIGH_RISK`, and `INSUFFICIENT_INFORMATION`.
- **Per-class Precision / Recall / F1** and **Support**.
- **Per-language breakdown** (`en`, `ta`, `hi`).
- **Confusion matrix** (4×4).

## Results Table (Actual Results Only)

### Adaption AutoScientist Dashboard Evaluation (COMPLETED)
- **Trained model:** `adaption_gemma_3_4b_pt_indian_job_fraud_detecti_eb3ee7d5`
- **Dataset:** `indian_job_fraud_detection (augmented)` (`20,000` rows)

| Metric | Base (`google/gemma-3-4b-pt`) | Adapted (`AutoScientist` LoRA) | Dashboard Gain |
|---|---:|---:|---:|
| **AutoScientist Win Rate (on dataset)** | **26** | **75** | **`Gain: 74.5%`** |

*(Exact values shown on the Adaption AutoScientist dashboard.)*

### Local Held-Out Classification Evaluation (`test_dataset.jsonl`)
> Run `python training/baseline_evaluation.py --base-model google/gemma-3-4b-pt` and `python training/evaluate_model.py --model-path <exported-model>` once weights are exported from Adaption. Never invent numbers.

| Metric | Baseline | Fine-Tuned (Adaption) | Delta |
|---|---:|---:|---:|
| Accuracy | Pending weight export | Pending weight export | — |
| Macro Precision | Pending weight export | Pending weight export | — |
| Macro Recall | Pending weight export | Pending weight export | — |
| Macro F1 | Pending weight export | Pending weight export | — |

## Reproducible Commands
```powershell
python training/baseline_evaluation.py
python training/evaluate_model.py --model-path <local-path-or-hf-repo-id>
python training/training_report.py
```
