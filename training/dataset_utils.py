"""Pure-Python helpers for JSONL loading, quality audits, leakage checks, and metrics."""

from collections import Counter
import json
from pathlib import Path
from typing import Any, Dict, Iterable, List, Tuple

LABELS = ["GENUINE", "SUSPICIOUS", "HIGH_RISK", "INSUFFICIENT_INFORMATION"]


def load_jsonl(path: Path) -> List[Dict[str, Any]]:
    if not path.exists():
        return []
    rows: List[Dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as fh:
        for line_no, line in enumerate(fh, start=1):
            stripped = line.strip()
            if not stripped:
                continue
            try:
                rows.append(json.loads(stripped))
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON on line {line_no} of {path}: {exc}") from exc
    return rows


def normalize_for_dedup(text: str) -> str:
    return " ".join(str(text).lower().split())


def audit_dataset(rows: List[Dict[str, Any]], name: str = "dataset") -> Dict[str, Any]:
    inputs = [normalize_for_dedup(r.get("input", "")) for r in rows]
    unique_inputs = set(i for i in inputs if i)
    duplicate_count = len([i for i in inputs if i]) - len(unique_inputs)

    label_counts = Counter(str(r.get("label", "MISSING")).upper() for r in rows)
    lang_counts = Counter(str(r.get("language", "MISSING")).lower() for r in rows)
    category_counts = Counter(str(r.get("category", "MISSING")).lower() for r in rows)

    return {
        "name": name,
        "total_rows": len(rows),
        "unique_inputs": len(unique_inputs),
        "duplicate_inputs": duplicate_count,
        "label_distribution": dict(label_counts),
        "language_distribution": dict(lang_counts),
        "category_distribution": dict(category_counts),
    }


def check_leakage(train_rows: Iterable[Dict[str, Any]], test_rows: Iterable[Dict[str, Any]]) -> List[str]:
    train_set = {normalize_for_dedup(r.get("input", "")) for r in train_rows if r.get("input")}
    overlaps: List[str] = []
    for r in test_rows:
        norm = normalize_for_dedup(r.get("input", ""))
        if norm and norm in train_set:
            overlaps.append(str(r.get("id") or r.get("input", "")[:60]))
    return overlaps


def compute_classification_metrics(
    y_true: List[str],
    y_pred: List[str],
    labels: List[str] = LABELS,
) -> Dict[str, Any]:
    """Compute exact Accuracy, per-class Precision/Recall/F1, Macro averages, and confusion matrix.

    Uses scikit-learn if installed; otherwise computes exact identical formulas in pure Python.
    """
    if len(y_true) != len(y_pred) or not y_true:
        raise ValueError("y_true and y_pred must be non-empty lists of equal length.")

    n = len(y_true)
    correct = sum(1 for t, p in zip(y_true, y_pred) if t == p)
    accuracy = correct / n

    # Confusion matrix: rows = true, cols = predicted
    matrix = {tl: {pl: 0 for pl in labels} for tl in labels}
    for t, p in zip(y_true, y_pred):
        if t in matrix and p in matrix[t]:
            matrix[t][p] += 1

    per_class: Dict[str, Dict[str, float]] = {}
    precisions: List[float] = []
    recalls: List[float] = []
    f1s: List[float] = []

    present_labels = [lbl for lbl in labels if any(t == lbl for t in y_true)]
    for lbl in labels:
        tp = sum(1 for t, p in zip(y_true, y_pred) if t == lbl and p == lbl)
        fp = sum(1 for t, p in zip(y_true, y_pred) if t != lbl and p == lbl)
        fn = sum(1 for t, p in zip(y_true, y_pred) if t == lbl and p != lbl)
        support = tp + fn
        prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
        per_class[lbl] = {
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "f1": round(f1, 4),
            "support": support,
        }
        if lbl in present_labels:
            precisions.append(prec)
            recalls.append(rec)
            f1s.append(f1)

    denom = len(present_labels) or 1
    return {
        "n_samples": n,
        "correct": correct,
        "accuracy": round(accuracy, 4),
        "precision_macro": round(sum(precisions) / denom, 4),
        "recall_macro": round(sum(recalls) / denom, 4),
        "f1_macro": round(sum(f1s) / denom, 4),
        "per_class": per_class,
        "confusion_matrix": matrix,
    }


def evaluate_predictions_by_language(
    rows: List[Dict[str, Any]],
    preds: List[str],
) -> Dict[str, Dict[str, Any]]:
    grouped: Dict[str, Tuple[List[str], List[str]]] = {}
    for row, pred in zip(rows, preds):
        lang = str(row.get("language", "en")).lower()
        grouped.setdefault(lang, ([], []))
        grouped[lang][0].append(str(row["label"]).upper())
        grouped[lang][1].append(pred)
    return {
        lang: compute_classification_metrics(yt, yp)
        for lang, (yt, yp) in sorted(grouped.items())
    }
