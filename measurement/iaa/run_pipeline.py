#!/usr/bin/env python3
"""Run the step0 annotation → kappa → memo pipeline for unblocked types.

Only processes code_diff and compliance_structured (ADR-0014).
Expert types with status=awaiting_source are ignored.

Usage:
  python measurement/iaa/run_pipeline.py

Reads annotations (labels may still be null), computes kappa where
possible, writes/updates memos and docs/pilot/step0-memos/summary.md.
"""
from __future__ import annotations

import json
from pathlib import Path

from measurement.iaa.kappa import ci_robust, pairwise_kappa
from measurement.iaa.memo import render_memo

UNBLOCKED = ("code_diff", "compliance_structured")
ANNOTATIONS = Path("measurement/iaa/annotations")
MEMOS = Path("docs/pilot/step0-memos")


def load_annotations(type_: str, annotator: str) -> dict[str, str | None]:
    path = ANNOTATIONS / type_ / f"{annotator}.jsonl"
    if not path.exists():
        return {}
    out: dict[str, str | None] = {}
    with path.open() as f:
        for line in f:
            rec = json.loads(line)
            out[rec["id"]] = rec.get("label")
    return out


def build_pairwise(type_: str) -> list[tuple[str, str]]:
    a = load_annotations(type_, "annotator_a")
    b = load_annotations(type_, "annotator_b")
    pairs = []
    for eid in sorted(set(a) & set(b)):
        la, lb = a[eid], b[eid]
        if la is not None and lb is not None:
            pairs.append((str(la), str(lb)))
    return pairs


def main() -> None:
    MEMOS.mkdir(parents=True, exist_ok=True)
    summary_rows = []

    for type_ in UNBLOCKED:
        pairs = build_pairwise(type_)
        n_labeled = len(pairs)
        if n_labeled > 0:
            kr = pairwise_kappa(pairs)
            kappa_pw = (kr.kappa, kr.ci_low, kr.ci_high, kr.n)
            robust = ci_robust(kr.ci_low, kr.ci_high, 0.6)  # placeholder threshold
            verdict = "deferred"  # real verdict needs ceiling calc + human review
            rationale = (
                f"Computed pairwise κ={kr.kappa:.3f} "
                f"(95% CI {kr.ci_low:.3f}–{kr.ci_high:.3f}) on {n_labeled} "
                "labeled pairs. Panel κ and ceilings still pending third "
                "annotator / adjudication. Verdict remains deferred until "
                "full analysis."
            )
        else:
            kappa_pw = (None, None, None, 0)
            robust = "boundary"
            verdict = "deferred"
            rationale = (
                "No human labels yet. Annotation files contain null labels. "
                "Pipeline is ready; kappa and ceilings will be filled after "
                "annotators complete measurement/iaa/annotations/."
            )

        results = {
            "kappa_pairwise": kappa_pw,
            "kappa_panel": (None, None, None, 0),
            "ceiling_label_target": None,
            "ceiling_panel_target": None,
            "adjudication_resolution_rate": None,
            "verdict": verdict,
            "ci_robust": robust,
            "commercial_implication": "label-target SLA (pending full labels)",
            "rationale": rationale,
            "n": 200,
            "annotators": "annotator_a, annotator_b",
        }
        out = MEMOS / f"{type_}.md"
        render_memo(type_, results, out)
        summary_rows.append(
            f"| {type_} | {n_labeled}/200 labeled | {kappa_pw[0]} | deferred |"
        )
        print(f"{type_}: {n_labeled} labeled pairs → memo written")

    summary = """# Step0 memos — summary

| Type | Labeled | κ pairwise | Verdict |
|---|---|---|---|
""" + "\n".join(summary_rows) + """

Human annotation still required for both unblocked types.
Expert types (legal_clause, medical_review, research_synthesis) remain
awaiting_source and are excluded from this pipeline.
"""
    (MEMOS / "summary.md").write_text(summary)
    print("summary.md written")


if __name__ == "__main__":
    main()
