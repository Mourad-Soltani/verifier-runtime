#!/usr/bin/env python3
"""End-to-end step0 IAA pipeline for unblocked types.

For code_diff and compliance_structured:
  1. Load pairwise annotations (annotator_a / annotator_b).
  2. Require every label non-null; otherwise exit blocked.
  3. Compute pairwise Cohen's κ with 95% CI.
  4. Derive disagreement rate and Clopper-Pearson upper as precision ceiling
     (label-target). Panel left null until third annotator present.
  5. Apply decision rules from docs/pilot/step0-iaa-spec.md.
  6. Render memo via memo.render_memo.
  7. Optionally update types.yaml evidence fields (not done here; human review).

Usage:
  python measurement/iaa/run_pipeline.py
  python measurement/iaa/run_pipeline.py --type code_diff
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kappa import ci_robust, pairwise_kappa
from memo import render_memo

ROOT = Path(__file__).resolve().parents[2]
ANNOT_ROOT = ROOT / "measurement" / "iaa" / "annotations"
MEMO_ROOT = ROOT / "docs" / "pilot" / "step0-memos"
UNBLOCKED = ("code_diff", "compliance_structured")


def load_ann(path: Path) -> dict[str, str | None]:
    out: dict[str, str | None] = {}
    with path.open() as f:
        for line in f:
            if not line.strip():
                continue
            obj = json.loads(line)
            out[obj["id"]] = obj.get("label")
    return out


def disagreement_ceiling(a: list[str], b: list[str]) -> tuple[float, float]:
    """Return (observed disagreement rate, Clopper-Pearson-style upper).

    Upper uses the normal approximation for simplicity at n=200;
    zero-disagreement case falls back to ~3/n.
    """
    n = len(a)
    if n == 0:
        return 1.0, 1.0
    disagree = sum(1 for x, y in zip(a, b) if x != y)
    rate = disagree / n
    # Simple upper: rate + 1.96 * se, or 3/n if zero
    if disagree == 0:
        upper = 3.0 / n
    else:
        se = (rate * (1 - rate) / n) ** 0.5
        upper = min(1.0, rate + 1.96 * se)
    return rate, upper


def decide(ceiling_label: float, ceiling_panel: float | None) -> tuple[str, str]:
    """Return (verdict, commercial_implication) per step0-iaa-spec.md."""
    label_ok_1e4 = ceiling_label < 1e-4
    label_ok_1e3 = ceiling_label < 1e-3
    panel_ok_1e4 = ceiling_panel is not None and ceiling_panel < 1e-4
    panel_ok_1e3 = ceiling_panel is not None and ceiling_panel < 1e-3

    if label_ok_1e4 or panel_ok_1e4:
        return "go", "label-target SLA" if label_ok_1e4 else "panel-predicate SLA"
    if (not label_ok_1e3) and panel_ok_1e3:
        return "reframe", "panel-predicate SLA"
    if ceiling_label > 1e-3 and (ceiling_panel is None or ceiling_panel > 1e-3):
        return "no-go", "none — remove from pilot1"
    return "deferred", "pending tighter CI or panel"


def run_one(type_name: str) -> int:
    a_path = ANNOT_ROOT / type_name / "annotator_a.jsonl"
    b_path = ANNOT_ROOT / type_name / "annotator_b.jsonl"
    if not a_path.exists() or not b_path.exists():
        print(f"{type_name}: annotation files missing", file=sys.stderr)
        return 1

    a = load_ann(a_path)
    b = load_ann(b_path)
    ids = sorted(set(a) & set(b))
    if len(ids) < 200:
        print(f"{type_name}: expected ≥200 paired IDs, got {len(ids)}", file=sys.stderr)

    labels_a = [a[i] for i in ids]
    labels_b = [b[i] for i in ids]
    if any(x is None for x in labels_a + labels_b):
        nulls = sum(1 for x in labels_a + labels_b if x is None)
        print(
            f"{type_name}: blocked — {nulls} null labels; human annotation required",
            file=sys.stderr,
        )
        # Still write a pending memo so the deliverable path exists
        render_memo(
            type_name,
            {
                "n": len(ids),
                "annotators": "crowd (pending)",
                "kappa_pairwise": ("null", "null", "null", len(ids)),
                "kappa_panel": ("null", None, None, None),
                "ceiling_label_target": None,
                "ceiling_panel_target": None,
                "adjudication_resolution_rate": None,
                "verdict": "deferred",
                "ci_robust": "boundary",
                "commercial_implication": "pending human labels",
                "rationale": (
                    "Annotation harness is in place. Labels are null pending "
                    "human crowd annotation. Kappa and ceilings cannot be "
                    "computed until both annotators complete the 200-example "
                    "set. Next step is external annotation; this pipeline "
                    "will re-run automatically once labels are non-null."
                ),
            },
            MEMO_ROOT / f"{type_name}.md",
        )
        print(f"{type_name}: pending memo written")
        return 2  # blocked

    # After the null check above, labels are str
    ratings = list(zip(labels_a, labels_b))
    kr = pairwise_kappa(ratings)  # type: ignore[arg-type]
    rate, upper = disagreement_ceiling(labels_a, labels_b)  # type: ignore[arg-type]
    # Use upper as the conservative ceiling for the decision
    ceiling_label = upper
    verdict, commercial = decide(ceiling_label, None)
    robust = ci_robust(kr.ci_low, kr.ci_high, 0.8)  # example threshold; not the precision one

    results = {
        "n": len(ids),
        "annotators": "crowd",
        "kappa_pairwise": (round(kr.kappa, 4), round(kr.ci_low, 4), round(kr.ci_high, 4), kr.n),
        "kappa_panel": (None, None, None, None),
        "ceiling_label_target": round(ceiling_label, 6),
        "ceiling_panel_target": None,
        "adjudication_resolution_rate": None,
        "verdict": verdict,
        "ci_robust": robust,
        "commercial_implication": commercial,
        "rationale": (
            f"Pairwise κ={kr.kappa:.3f} (95% CI {kr.ci_low:.3f}–{kr.ci_high:.3f}) "
            f"on n={len(ids)}. Observed disagreement rate {rate:.4f}; "
            f"conservative ceiling (upper) {ceiling_label:.6f}. "
            f"Verdict {verdict} under label-target framing. "
            "Panel and adjudication await third annotator."
        ),
    }
    render_memo(type_name, results, MEMO_ROOT / f"{type_name}.md")
    print(f"{type_name}: memo written — verdict={verdict} ceiling={ceiling_label:.6f}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--type", choices=UNBLOCKED, action="append")
    args = ap.parse_args()
    types = args.type or list(UNBLOCKED)

    codes = [run_one(t) for t in types]
    if any(c == 2 for c in codes):
        print("pipeline: blocked on human labels for one or more types", file=sys.stderr)
        return 2
    return 0 if all(c == 0 for c in codes) else 1


if __name__ == "__main__":
    sys.exit(main())
