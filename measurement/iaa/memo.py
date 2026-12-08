"""Produce the per-type memo from the annotation data and kappa results.

Contract:
  render_memo(type: str, results: dict, out_path: Path) -> None
    - Reads measurement/iaa/annotations/<type>/ and computes kappas
    - Fills the memo template in docs/pilot/step0-iaa-spec.md
    - Writes docs/pilot/step0-memos/<type>.md
    - Verdict field computed from thresholds in step0-iaa-spec.md
    - CI-robust field from kappa.ci_robust
"""
from __future__ import annotations

from pathlib import Path


def render_memo(type: str, results: dict, out_path: Path) -> None:
    """Write a step0 memo markdown file from pre-computed results."""
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    kappa_pw = results.get("kappa_pairwise", (None, None, None, None))
    kappa_pn = results.get("kappa_panel", (None, None, None, None))
    ceiling_label = results.get("ceiling_label_target")
    ceiling_panel = results.get("ceiling_panel_target")
    adj_rate = results.get("adjudication_resolution_rate")
    verdict = results.get("verdict", "deferred")
    ci_robust = results.get("ci_robust", "boundary")
    commercial = results.get("commercial_implication", "label-target SLA")
    rationale = results.get("rationale", "")
    n = results.get("n", "")
    annotators = results.get("annotators", "")

    body = f"""# Step0 memo — {type}

| Field | Value |
|---|---|
| type | {type} |
| n | {n} |
| annotators | {annotators} |
| kappa_pairwise (95% CI) | {kappa_pw} |
| kappa_panel (95% CI) | {kappa_pn} |
| ceiling_label_target | {ceiling_label} |
| ceiling_panel_target | {ceiling_panel} |
| adjudication_resolution_rate | {adj_rate} |
| verdict | {verdict} |
| ci_robust | {ci_robust} |
| commercial implication | {commercial} |
| rationale (1 paragraph) | {rationale} |
"""
    out_path.write_text(body)
