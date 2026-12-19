"""Generate a factual Markdown summary of dataset audits and model evaluations."""

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from training.dataset_utils import audit_dataset, check_leakage, load_jsonl


def build_report() -> str:
    seed = load_jsonl(ROOT / "dataset" / "raw" / "seed_dataset.jsonl")
    orig = load_jsonl(ROOT / "dataset" / "processed" / "original_dataset.jsonl")
    adapted = load_jsonl(ROOT / "dataset" / "processed" / "adapted_dataset.jsonl")
    test = load_jsonl(ROOT / "dataset" / "evaluation" / "test_dataset.jsonl")

    lines = ["# JobShield AI — Dataset & Evaluation Report", ""]
    lines.append("## Dataset Audit")
    lines.append("| Dataset | Rows | Unique Inputs | Duplicates | Languages |")
    lines.append("|---|---:|---:|---:|---|")
    for name, rows in [
        ("seed_dataset.jsonl", seed),
        ("original_dataset.jsonl", orig),
        ("adapted_dataset.jsonl", adapted),
        ("test_dataset.jsonl", test),
    ]:
        a = audit_dataset(rows, name)
        langs = ", ".join(f"{k}:{v}" for k, v in sorted(a["language_distribution"].items())) or "—"
        lines.append(f"| `{name}` | {a['total_rows']} | {a['unique_inputs']} | {a['duplicate_inputs']} | {langs} |")

    overlaps = check_leakage(seed + orig + adapted, test)
    lines.append("")
    lines.append(f"**Train/Test Leakage Check:** {len(overlaps)} overlapping input(s).")
    if not adapted:
        lines.append(
            "\n> `dataset/processed/adapted_dataset.jsonl` is currently empty. "
            "Export your optimized dataset from Adaption Adaptive Data before comparing original vs adapted quality."
        )

    eval_path = ROOT / "dataset" / "evaluation" / "evaluation_results.json"
    lines.append("\n## Model Evaluation")
    if eval_path.exists():
        data = json.loads(eval_path.read_text(encoding="utf-8"))
        lines.append(f"**Status:** `{data.get('status', 'not_evaluated')}`")
        b = data.get("baseline")
        ft = data.get("fine_tuned")
        if isinstance(b, dict) or isinstance(ft, dict):
            lines.append("\n| Metric | Baseline | Fine-Tuned | Delta |")
            lines.append("|---|---:|---:|---:|")
            for k, label in [
                ("accuracy", "Accuracy"),
                ("precision_macro", "Macro Precision"),
                ("recall_macro", "Macro Recall"),
                ("f1_macro", "Macro F1"),
            ]:
                bv = b.get(k) if isinstance(b, dict) else None
                fv = ft.get(k) if isinstance(ft, dict) else None
                bs = f"{bv:.4f}" if isinstance(bv, (int, float)) else "Not run"
                fs = f"{fv:.4f}" if isinstance(fv, (int, float)) else "Not run"
                ds = f"{(fv - bv):+.4f}" if isinstance(bv, (int, float)) and isinstance(fv, (int, float)) else "—"
                lines.append(f"| {label} | {bs} | {fs} | {ds} |")
        else:
            lines.append("\nNo evaluation run recorded yet. Run `python training/baseline_evaluation.py`.")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    print(build_report())
