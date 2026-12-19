"""Evaluate the baseline (demo rule-based engine OR an optional base HF model) on the held-out test set.

Writes real measured results only — never fabricates metrics.
"""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.config import Settings
from backend.models.classifier import RecruitmentClassifier
from backend.models.model_loader import ModelLoader
from training.dataset_utils import (
    check_leakage,
    compute_classification_metrics,
    evaluate_predictions_by_language,
    load_jsonl,
)


def run_baseline(test_path: Path, output_path: Path, base_model_path: str | None = None) -> dict:
    test_rows = load_jsonl(test_path)
    if not test_rows:
        raise SystemExit(f"No test rows found at {test_path}")

    seed_rows = load_jsonl(ROOT / "dataset" / "raw" / "seed_dataset.jsonl")
    overlaps = check_leakage(seed_rows, test_rows)
    if overlaps:
        print(f"WARNING: Leakage detected between seed and test datasets: {overlaps}")

    if base_model_path:
        settings = Settings(enable_hf_model=True, local_model_path=base_model_path if Path(base_model_path).exists() else "", model_id="" if Path(base_model_path).exists() else base_model_path)
    else:
        settings = Settings(enable_hf_model=False)

    classifier = RecruitmentClassifier(ModelLoader(settings))
    preds = []
    y_true = []
    for row in test_rows:
        res = classifier.classify(row["input"], language_override=row.get("language"))
        preds.append(res.classification)
        y_true.append(str(row["label"]).upper())

    metrics = compute_classification_metrics(y_true, preds)
    per_lang = evaluate_predictions_by_language(test_rows, preds)
    mode = classifier.loader.get_state().mode

    existing = {}
    if output_path.exists():
        try:
            existing = json.loads(output_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            existing = {}

    payload = {
        "status": "baseline_only" if not existing.get("fine_tuned") else "evaluated",
        "note": (
            f"Baseline evaluated in mode '{mode}' on {len(test_rows)} held-out synthetic examples. "
            "Run training/evaluate_model.py with your Adaption AutoScientist fine-tuned model to compare."
        ),
        "test_dataset": str(test_path.relative_to(ROOT)) if test_path.is_relative_to(ROOT) else str(test_path),
        "test_example_count": len(test_rows),
        "leakage_overlaps": overlaps,
        "baseline_mode": mode,
        "baseline": metrics,
        "baseline_per_language": per_lang,
        "fine_tuned": existing.get("fine_tuned"),
        "fine_tuned_per_language": existing.get("fine_tuned_per_language"),
        "delta": existing.get("delta"),
        "confusion_matrix": metrics["confusion_matrix"],
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved baseline evaluation ({mode}) -> {output_path}")
    print(
        f"Accuracy={metrics['accuracy']:.4f}  Macro-P={metrics['precision_macro']:.4f}  "
        f"Macro-R={metrics['recall_macro']:.4f}  Macro-F1={metrics['f1_macro']:.4f}"
    )
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate baseline on held-out test set.")
    parser.add_argument("--test-path", type=Path, default=ROOT / "dataset" / "evaluation" / "test_dataset.jsonl")
    parser.add_argument("--output-path", type=Path, default=ROOT / "dataset" / "evaluation" / "evaluation_results.json")
    parser.add_argument("--base-model", type=str, default=None, help="Optional HF model ID or local path for base LLM baseline.")
    args = parser.parse_args()
    run_baseline(args.test_path, args.output_path, args.base_model)


if __name__ == "__main__":
    main()
