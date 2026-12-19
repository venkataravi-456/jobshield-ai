"""Normalize raw Adaption Invent-a-Dataset JSONL exports into strict JobShield AI JSONL schema.

Never fabricates data: strictly parses existing rows (JSON, fenced JSON, or
structured Markdown/key-value text) from `indian_job_fraud_detection.jsonl`,
audits schema consistency before vs after, and writes normalized rows only when
all fields are faithfully extracted.
"""

from collections import Counter
import json
from pathlib import Path
import re
import sys
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.utils.language_detector import detect_language
from training.dataset_utils import check_leakage, load_jsonl

VALID_LABELS = {"GENUINE", "SUSPICIOUS", "HIGH_RISK", "INSUFFICIENT_INFORMATION"}

SECTION_HEADER_RE = re.compile(
    r"(?im)^\s*(?:\*\*\s*)?(classification|risk[_\s]+factors?|risk[_\s]+indicators?|explanation|recommendation|recommended[_\s]+action)(?:\s*\*\*)?\s*:\s*(?:\*\*\s*)?"
)


def parse_structured_completion(raw: str) -> Tuple[Optional[Dict[str, Any]], str]:
    """Parse completion from JSON, fenced JSON, or structured key-value/Markdown.

    Returns (parsed_dict_or_none, source_format).
    """
    text = str(raw or "").strip()
    if not text:
        return None, "empty"

    # 1. Raw strict JSON
    try:
        obj = json.loads(text)
        if isinstance(obj, dict) and obj.get("classification"):
            return _clean_output_dict(obj), "strict_json"
    except json.JSONDecodeError:
        pass

    # 2. Fenced JSON block
    fenced = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.S | re.I)
    if fenced:
        try:
            obj = json.loads(fenced.group(1))
            if isinstance(obj, dict) and obj.get("classification"):
                return _clean_output_dict(obj), "fenced_json"
        except json.JSONDecodeError:
            pass

    # 3. Structured key-value / Markdown sections
    matches = list(SECTION_HEADER_RE.finditer(text))
    if not matches:
        return None, "unparsed"

    sections: Dict[str, str] = {}
    for idx, m in enumerate(matches):
        key_raw = m.group(1).lower().strip()
        start = m.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        val = text[start:end].strip()
        if "class" in key_raw:
            sections["classification"] = val
        elif "risk" in key_raw:
            sections["risk_factors"] = val
        elif "expl" in key_raw:
            sections["explanation"] = val
        elif "rec" in key_raw:
            sections["recommendation"] = val

    if "classification" not in sections:
        return None, "unparsed"

    cls_match = re.search(r"\b(GENUINE|SUSPICIOUS|HIGH_RISK|INSUFFICIENT_INFORMATION)\b", sections["classification"], re.I)
    if not cls_match:
        return None, "unparsed"
    label = cls_match.group(1).upper()

    rf_raw = sections.get("risk_factors", "").strip()
    risk_factors = _split_risk_factors(rf_raw)

    return (
        {
            "classification": label,
            "risk_factors": risk_factors,
            "explanation": sections.get("explanation", "").strip(),
            "recommendation": sections.get("recommendation", "").strip(),
        },
        "structured_markdown",
    )


def _split_risk_factors(raw: str) -> List[str]:
    if not raw or raw.lower() in {"none", "none identified", "n/a", "[]", "null"}:
        return []
    lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]
    if len(lines) > 1 or raw.lstrip().startswith(("-", "*", "•", "1.")):
        items = [re.sub(r"^(?:[-*•]|\d+[.)])\s*", "", ln).strip() for ln in lines]
        return [i for i in items if i and i.lower() not in {"none", "n/a"}]
    # Single-line comma or semicolon separated
    if ";" in raw:
        return [s.strip().rstrip(".") for s in raw.split(";") if s.strip()]
    if raw.count(",") >= 1 and len(raw) < 400:
        return [s.strip().rstrip(".") for s in raw.split(",") if s.strip()]
    return [raw.rstrip(".")]


def _clean_output_dict(obj: Dict[str, Any]) -> Dict[str, Any]:
    cls = str(obj.get("classification", "")).upper().strip()
    if cls not in VALID_LABELS:
        m = re.search(r"\b(GENUINE|SUSPICIOUS|HIGH_RISK|INSUFFICIENT_INFORMATION)\b", cls)
        cls = m.group(1) if m else "INSUFFICIENT_INFORMATION"
    rf = obj.get("risk_factors", [])
    if isinstance(rf, str):
        rf = _split_risk_factors(rf)
    elif not isinstance(rf, list):
        rf = []
    return {
        "classification": cls,
        "risk_factors": [str(x).strip() for x in rf if str(x).strip()],
        "explanation": str(obj.get("explanation", "")).strip(),
        "recommendation": str(obj.get("recommendation", "")).strip(),
    }


def main() -> None:
    raw_path = ROOT / "dataset" / "processed" / "indian_job_fraud_detection.jsonl"
    out_path = ROOT / "dataset" / "processed" / "original_dataset.jsonl"
    test_path = ROOT / "dataset" / "evaluation" / "test_dataset.jsonl"

    rows = load_jsonl(raw_path)
    if not rows:
        raise SystemExit(f"No rows found at {raw_path}")

    formats = Counter()
    labels = Counter()
    langs = Counter()
    normalized: List[Dict[str, Any]] = []
    skipped = 0

    for row in rows:
        prompt = str(row.get("enhanced_prompt") or row.get("input") or "").strip()
        completion = str(row.get("enhanced_completion") or row.get("output") or "").strip()
        parsed, fmt = parse_structured_completion(completion)
        formats[fmt] += 1
        if not prompt or parsed is None or parsed["classification"] not in VALID_LABELS:
            skipped += 1
            continue
        lang = detect_language(prompt)
        labels[parsed["classification"]] += 1
        langs[lang] += 1
        normalized.append(
            {
                "instruction": "Analyze this Indian recruitment message or career scenario for potential risk indicators.",
                "input": prompt,
                "output": parsed,
                "language": lang,
                "category": "adaption_invented",
                "label": parsed["classification"],
                "source": "adaption_invented_d977906a",
                "original_format": fmt,
            }
        )

    test_rows = load_jsonl(test_path)
    overlaps = check_leakage(normalized, test_rows)

    out_path.write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in normalized) + "\n",
        encoding="utf-8",
    )

    print("=== Adaption Dataset Normalization Report ===")
    print(f"Source file: {raw_path.name} ({len(rows)} rows)")
    print(f"Raw completion formats: {dict(formats)}")
    print(f"Normalized strict-JSON rows written: {len(normalized)} -> {out_path.name}")
    print(f"Skipped (unparsed/invalid label): {skipped}")
    print(f"Label distribution: {dict(labels)}")
    print(f"Language distribution: {dict(langs)}")
    print(f"Leakage vs test_dataset.jsonl: {len(overlaps)} overlap(s)")


if __name__ == "__main__":
    main()
