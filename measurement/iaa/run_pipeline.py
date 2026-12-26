#!/usr/bin/env python3
"""Run the step0 annotation → kappa → memo pipeline for unblocked types.

Only code_diff and compliance_structured (ADR-0014). Expert types
(legal_clause, medical_review, research_synthesis) are awaiting_source
and are never touched.

When labels are still null the memos stay deferred. When real labels
land, this script computes pairwise kappa (+ CI), estimates precision
ceilings from observed disagreement, applies the step0 decision rules,
and rewrites the memos.
"""
from __future__ import annotations

import json
from pathlib import Path

from measurement.iaa.kappa import ci_robust, pairwise_kappa
from measurement.iaa.memo import render_memo

UNBLOCKED = ("code_diff", "compliance_structured")
ANNOTATIONS = Path("measurement/iaa/annotations")
MEMOS = Path("docs/pilot/step0-memos")


def _load_labels(path: Path) -> dict[str, str | None]:
    out: dict[str, str | None] = {}
    if not path.exists():
        return out
    for line in path.read_text().splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        out[rec["id"]] = rec.get("label")
    return out


def _ceiling_from_disagreement(po: float) -> float | None:
    """Crude precision ceiling proxy: observed disagreement rate.

    Step0 at n=200 cannot certify 1e-4; this identifies the regime.
    Real ceiling math is refined after labels exist.
    """
    if po is None:
        return None
    return max(0.0, 1.0 - po)


def _verdict(ceiling_label: float | None, ceiling_panel: float | None) -> str:
    if ceiling_label is None and ceiling_panel is None:
        return "deferred"
    # Go if any ceiling < 1e-4
    if (ceiling_label is not None and ceiling_label < 1e-4) or (
        ceiling_panel is not None and ceiling_panel < 1e-4
    ):
        return "go"
    # No-go if both > 1e-3
    both_high = True
    if ceiling_label is not None and ceiling_label <= 1e-3:
        both_high = False
    if ceiling_panel is not None and ceiling_panel <= 1e-3:
        both_high = False
    if both_high:
        return "no-go"
    # Reframe: label fails, panel passes
    if (
        ceiling_label is not None
        and ceiling_label > 1e-3
        and ceiling_panel is not None
        and ceiling_panel <= 1e-3
    ):
        return "reframe"
    return "deferred"


def process_type(claim_type: str) -> dict:
    base = ANNOTATIONS / claim_type
    a = _load_labels(base / "annotator_a.jsonl")
    b = _load_labels(base / "annotator_b.jsonl")
    ids = sorted(set(a) | set(b))
    n = len(ids)
    labels_ready = n > 0 and all(a.get(i) is not None and b.get(i) is not None for i in ids)

    results: dict = {
        "n": n,
        "annotators": "annotator_a, annotator_b",
        "kappa_pairwise": (None, None, None, n),
        "kappa_panel": (None, None, None, n),
        "ceiling_label_target": None,
        "ceiling_panel_target": None,
        "adjudication_resolution_rate": None,
        "verdict": "deferred",
        "ci_robust": "boundary",
        "commercial_implication": "label-target SLA (pending human labels)",
        "rationale": (
            "Annotation harness prepared; labels are null until human "
            "annotators fill measurement/iaa/annotations/. Kappa and "
            "ceilings will be computed after labels land. This memo is "
            "produced by the pipeline runner."
        ),
    }

    if not labels_ready:
        return results

    ratings = [(a[i], b[i]) for i in ids]
    kr = pairwise_kappa(ratings)
    results["kappa_pairwise"] = (kr.kappa, kr.ci_low, kr.ci_high, kr.n)
    # Agreement rate for ceiling proxy
    po = sum(1 for x, y in ratings if x == y) / n if n else 0.0
    results["ceiling_label_target"] = _ceiling_from_disagreement(po)
    # Panel not available with only two annotators yet
    results["ceiling_panel_target"] = None
    results["ci_robust"] = ci_robust(kr.ci_low, kr.ci_high, 0.5)  # placeholder threshold
    results["verdict"] = _verdict(
        results["ceiling_label_target"], results["ceiling_panel_target"]
    )
    results["commercial_implication"] = "label-target SLA"
    results["rationale"] = (
        f"Pairwise κ={kr.kappa:.3f} (95% CI {kr.ci_low:.3f}–{kr.ci_high:.3f}) "
        f"on n={n}. Ceiling proxy from disagreement rate: "
        f"{results['ceiling_label_target']:.4f}. Verdict per step0 rules."
    )
    return results


def main() -> None:
    MEMOS.mkdir(parents=True, exist_ok=True)
    summary_rows = []
    for t in UNBLOCKED:
        results = process_type(t)
        out = MEMOS / f"{t}.md"
        render_memo(t, results, out)
        summary_rows.append(
            f"| {t} | {results['verdict']} | {results['ceiling_label_target']} | {results['n']} |"
        )
        print(f"{t}: verdict={results['verdict']} n={results['n']}")

    summary = MEMOS / "summary.md"
    summary.write_text(
        "# Step0 memo summary\n\n"
        "| type | verdict | ceiling_label_target | n |\n"
        "|---|---|---|---|\n"
        + "\n".join(summary_rows)
        + "\n\n"
        "Expert types (legal_clause, medical_review, research_synthesis) "
        "remain awaiting_source and are excluded.\n"
    )
    print(f"wrote {summary}")


if __name__ == "__main__":
    main()
