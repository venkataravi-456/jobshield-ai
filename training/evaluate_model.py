"""Evaluate an Adaption AutoScientist fine-tuned model on the exact same held-out test set.

Requires torch + transformers and a real downloaded or Hugging Face checkpoint.
Never falls back to demo mode silently when claiming fine-tuned evaluation.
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
    compute_classification_metrics,
    evaluate_predictions_by_language,
    load_jsonl,
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate fine-tuned model checkpoint.")
    parser.add_argument("--model-path", required=True, help="Local checkpoint directory or Hugging Face repo ID.")
    parser.add_argument("--test-path", type=Path, default=ROOT / "dataset" / "evaluation" / "test_dataset.jsonl")
    parser.add_argument("--output-path", type=Path, default=ROOT / "dataset" / "evaluation" / "evaluation_results.json")
    args = parser.parse_args()

    is_local = Path(args.model_path).exists()
    settings = Settings(
        enable_hf_model=True,
        local_model_path=args.model_path if is_local else "",
        model_id="" if is_local else args.model_path,
    )
    loader = ModelLoader(settings)
    state = loader.get_state()
    if not state.is_trained_model:
        raise SystemExit(
            f"Refusing to record fine-tuned metrics: failed to load '{args.model_path}'. "
            f"Reason: {state.load_error}"
        )

    test_rows = load_jsonl(args.test_path)
    if not test_rows:
        raise SystemExit(f"No test rows found at {args.test_path}")

    classifier = RecruitmentClassifier(loader)
    y_true = []
    preds = []
    for row in test_rows:
        res = classifier.classify(row["input"], language_override=row.get("language"))
        y_true.append(str(row["label"]).upper())
        preds.append(res.classification)

    ft_metrics = compute_classification_metrics(y_true, preds)
    ft_per_lang = evaluate_predictions_by_language(test_rows, preds)

    existing = {}
    if args.output_path.exists():
        try:
            existing = json.loads(args.output_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            existing = {}

    baseline = existing.get("baseline")
    delta = None
    if isinstance(baseline, dict):
        delta = {
            k: round(ft_metrics[k] - baseline[k], 4)
            for k in ("accuracy", "precision_macro", "recall_macro", "f1_macro")
            if isinstance(baseline.get(k), (int, float))
        }

    payload = {
        **existing,
        "status": "evaluated",
        "note": f"Fine-tuned model '{args.model_path}' evaluated on held-out test set.",
        "test_dataset": str(args.test_path.relative_to(ROOT)) if args.test_path.is_relative_to(ROOT) else str(args.test_path),
        "test_example_count": len(test_rows),
        "fine_tuned_model": args.model_path,
        "fine_tuned": ft_metrics,
        "per_language": ft_per_lang,
        "delta": delta,
        "confusion_matrix": ft_metrics["confusion_matrix"],
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    }
    args.output_path.parent.mkdir(parents=True, exist_ok=True)
    args.output_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved fine-tuned evaluation -> {args.output_path}")
    print(
        f"Accuracy={ft_metrics['accuracy']:.4f}  Macro-P={ft_metrics['precision_macro']:.4f}  "
        f"Macro-R={ft_metrics['recall_macro']:.4f}  Macro-F1={ft_metrics['f1_macro']:.4f}"
    )


if __name__ == "__main__":
    main()
