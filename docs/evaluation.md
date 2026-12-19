# Evaluation Guide & Methodology

JobShield AI evaluates both the **baseline** and the **Adaption fine-tuned model** on the exact same held-out test set (`dataset/evaluation/test_dataset.jsonl`), which must remain strictly disjoint from all training/seed/adapted datasets.

## Metrics Tracked
- **Accuracy** — overall exact match rate across all 4 labels.
- **Macro Precision / Recall / F1** — balanced performance across `GENUINE`, `SUSPICIOUS`, `HIGH_RISK`, and `INSUFFICIENT_INFORMATION`.
- **Per-class Precision / Recall / F1** and **Support**.
- **Per-language breakdown** (`en`, `ta`, `hi`).
- **Confusion matrix** (4×4).

## Results Table (Actual Results Only)

> Do **not** fill this table manually with estimated or invented numbers. Run `python training/baseline_evaluation.py` and `python training/evaluate_model.py --model-path <model>` and paste the output of `python training/training_report.py`.

| Metric | Baseline | Fine-Tuned (Adaption) | Delta |
|---|---:|---:|---:|
| Accuracy | Pending | Pending | — |
| Macro Precision | Pending | Pending | — |
| Macro Recall | Pending | Pending | — |
| Macro F1 | Pending | Pending | — |

## Reproducible Commands
```powershell
python training/baseline_evaluation.py
python training/evaluate_model.py --model-path <local-path-or-hf-repo-id>
python training/training_report.py
```
