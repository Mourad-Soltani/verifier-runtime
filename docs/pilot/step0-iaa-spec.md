# Step0 — Inter-annotator agreement pre-check

## Purpose
Disqualify claim types where human disagreement floors achievable
verifier precision above target, before adjudication spend on pilot1.
Cheapest gate in the plan.

## Sample
200 examples per type, drawn from the type's `sample_source` as named
in ADR-0014. No synthetic, no curated "clean" examples — kappa must
reflect the source distribution the verifier will face.

The source is a *proxy* for real deployment distribution, not the real
distribution itself. Step0 verdicts apply to the named proxy. Pilot1's
likelihood model re-measures on real deployment distribution before
certification.


## Annotators
2 independent, blind to model output and to each other. Domain-
credentialed for expert types (JD, MD, senior practitioner).
Third adjudicator for disagreements — measures resolvable vs.
irreducible disagreement.

## Outputs (per type)
- Pairwise kappa with 95% CI (label-target floor)
- Panel-agreement kappa with 95% CI (predicate-target floor)
- Adjudication resolution rate (% of disagreements third annotator resolves confidently)
- Implied precision ceiling under each target, compared to 1e-4 and 1e-3
- CI-robustness flag: robust if entire 95% CI on one side of threshold, boundary otherwise
- Verdict: go / reframe / deferred / no-go
- One-paragraph rationale

## Decision
Types with `status: awaiting_source` do not enter step0. They enter
when a source is named via ADR amendment.

- Go: ceiling < 1e-4 under at least one target framing
- Reframe: label-target fails, panel-target passes → reformulate certification target, proceed
- Deferred: CI straddles 1e-3 or 1e-4 — not cleared, enters pilot1 tightening
- No-go: both ceilings > 1e-3 → remove from pilot1, do not spend adjudication on it

## Statistic
One-sided Clopper-Pearson at α=0.05. Zero-failure case uses
upper bound ≈ −ln(α)/n ≈ 3/n, so ~30,000 samples per type for
1e-4, ~3,000 for 1e-3. Step0 at n=200 will not certify 1e-4; it
identifies the regime (f >> 1e-4 vs. f << 1e-3 vs. f in between).

## Timeline
Week 1: sampling and annotation. Week 2: analysis and memo.
Gate decision end of week 2.

## Budget
$80–150k total, dominated by 2–3 expert types. Cheap types: 1–2,
not 3–4 (they trivially pass; their information content on the
decision is near zero once the pipeline is confirmed working).

## Deliverable
One memo per type at `docs/pilot/step0-memos/<type>.md`. Plus
`docs/pilot/step0-memos/summary.md` — a single table ranking types
by achievable precision. That table is the input to pilot1's type
selection.

## Memo template

| Field | Value |
|---|---|
| type | |
| n | |
| annotators | crowd / expert-<cred> |
| kappa_pairwise (95% CI) | |
| kappa_panel (95% CI) | |
| ceiling_label_target | |
| ceiling_panel_target | |
| adjudication_resolution_rate | |
| verdict | go / reframe / deferred / no-go |
| ci_robust | yes / boundary |
| commercial implication | label-target SLA / panel-predicate SLA |
| rationale (1 paragraph) | |
