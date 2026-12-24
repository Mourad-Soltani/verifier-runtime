"""End-to-end step0 IAA pipeline for candidate types only.

Steps per type:
  1. Ensure annotation layout exists (annotate harness).
  2. Report label fill status.
  3. If primaries complete: compute pairwise + panel kappa, adjudication
     resolution rate, CI-robust flags, implied ceilings, verdict.
  4. Write docs/pilot/step0-memos/<type>.md via memo.render_memo.

Refuses to invent labels. Until humans fill annotations, exits 0 after
printing the incomplete status (blocker for project lead).

CLI:
  python -m measurement.iaa.run_pipeline
  python -m measurement.iaa.run_pipeline --type code_diff
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from measurement.iaa.annotate import (
    annotation_status,
    candidate_types,
    load_annotator_ids,
    load_sample_ids,
    run_annotation_batch,
)
from measurement.iaa.kappa import ci_robust, pairwise_kappa, panel_kappa
from measurement.iaa.load_ratings import (
    adjudication_resolution_rate,
    load_pairwise,
    load_panel,
)
from measurement.iaa.memo import render_memo

ROOT = Path(__file__).resolve().parents[2]
MEMO_DIR = ROOT / "docs" / "pilot" / "step0-memos"

# Step0 decision thresholds (docs/pilot/step0-iaa-spec.md)
THRESHOLDS = (1e-4, 1e-3)


def _ceiling_from_kappa(kappa: float) -> float | None:
    """Map agreement to a crude precision ceiling placeholder.

    Step0 at n=200 does not certify 1e-4; it identifies regime.
    Ceiling here is 1 - kappa as a simple disagreement-floor proxy
    (label-target). Real calibration is pilot1's job.
    """
    if kappa is None:
        return None
    return max(0.0, 1.0 - float(kappa))


def _verdict(ceiling_label: float | None, ceiling_panel: float | None,
             ci_flags: list[str]) -> str:
    """Apply step0-iaa-spec decision rule."""
    if ceiling_label is None and ceiling_panel is None:
        return "deferred"
    # Go: ceiling < 1e-4 under at least one target
    if (ceiling_label is not None and ceiling_label < 1e-4) or (
        ceiling_panel is not None and ceiling_panel < 1e-4
    ):
        return "go"
    # No-go: both ceilings > 1e-3
    if (
        ceiling_label is not None
        and ceiling_panel is not None
        and ceiling_label > 1e-3
        and ceiling_panel > 1e-3
    ):
        return "no-go"
    # Reframe: label fails, panel passes (panel ceiling < 1e-3, label > 1e-3)
    if (
        ceiling_label is not None
        and ceiling_panel is not None
        and ceiling_label > 1e-3
        and ceiling_panel <= 1e-3
    ):
        return "reframe"
    # CI straddles or intermediate → deferred
    if any(f == "boundary" for f in ci_flags):
        return "deferred"
    return "deferred"


def process_type(type_name: str) -> dict:
    samples = load_sample_ids(type_name)
    annotators = load_annotator_ids(type_name)
    run_annotation_batch(type_name, samples, annotators)
    status = annotation_status(type_name)
    if not status["complete"]:
        return {
            "type": type_name,
            "status": "incomplete_labels",
            "annotation_status": status,
            "blocker": "human annotation required for primary annotators",
        }

    pairwise = load_pairwise(type_name)
    panel = load_panel(type_name)
    pw = pairwise_kappa(pairwise)
    pn = panel_kappa(panel) if panel else None
    adj = adjudication_resolution_rate(type_name)

    ceiling_label = _ceiling_from_kappa(pw.kappa)
    ceiling_panel = _ceiling_from_kappa(pn.kappa) if pn else None

    flags = [
        ci_robust(pw.ci_low, pw.ci_high, 0.8),  # agreement threshold probe
    ]
    if pn:
        flags.append(ci_robust(pn.ci_low, pn.ci_high, 0.8))

    verdict = _verdict(ceiling_label, ceiling_panel, flags)
    results = {
        "n": len(samples),
        "annotators": "crowd",
        "kappa_pairwise": (pw.kappa, pw.ci_low, pw.ci_high, pw.n),
        "kappa_panel": (pn.kappa, pn.ci_low, pn.ci_high, pn.n) if pn else None,
        "ceiling_label_target": ceiling_label,
        "ceiling_panel_target": ceiling_panel,
        "adjudication_resolution_rate": adj,
        "verdict": verdict,
        "ci_robust": "boundary" if "boundary" in flags else "robust",
        "commercial_implication": (
            "panel-predicate SLA" if verdict == "reframe" else "label-target SLA"
        ),
        "rationale": (
            f"Pairwise κ={pw.kappa:.3f} (95% CI {pw.ci_low:.3f}–{pw.ci_high:.3f}, n={pw.n}). "
            + (
                f"Panel κ={pn.kappa:.3f} (95% CI {pn.ci_low:.3f}–{pn.ci_high:.3f}). "
                if pn
                else ""
            )
            + f"Verdict={verdict} under step0-iaa-spec thresholds."
        ),
    }
    out = MEMO_DIR / f"{type_name}.md"
    render_memo(type_name, results, out)
    return {
        "type": type_name,
        "status": "memo_written",
        "verdict": verdict,
        "memo_path": str(out.relative_to(ROOT)),
        "results": {
            "kappa_pairwise": results["kappa_pairwise"],
            "kappa_panel": results["kappa_panel"],
            "verdict": verdict,
        },
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--type", help="single candidate type")
    args = ap.parse_args()
    types = [args.type] if args.type else candidate_types()
    # Refuse expert / awaiting_source types (ADR-0014)
    allowed = set(candidate_types())
    for t in types:
        if t not in allowed:
            print(f"REFUSE: {t} is not status=candidate (ADR-0014)", file=sys.stderr)
            sys.exit(2)

    reports = []
    for t in types:
        report = process_type(t)
        reports.append(report)
        print(json.dumps(report, indent=2, default=str))

    incomplete = [r for r in reports if r.get("status") == "incomplete_labels"]
    if incomplete:
        print(
            "\nblocker: human labels required for "
            + ", ".join(r["type"] for r in incomplete),
            file=sys.stderr,
        )
        # Exit 0: pipeline itself succeeded; labels are the external blocker.
        sys.exit(0)


if __name__ == "__main__":
    main()
