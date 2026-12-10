# ADR-0014: Step0 sample source per claim type

## Status
Accepted

## Context
The step0 spec requires 200 examples per claim type drawn from the
"real deployment distribution," explicitly forbidding synthetic and
curated examples because kappa on curated data does not reflect the
verifier's actual failure distribution. No deployment exists yet, so a
literal reading of "real deployment distribution" cannot be satisfied.

Without a named source, `measurement/iaa/sample.py` cannot run, and
step0 cannot begin. Without a documented proxy caveat, pilot1's
likelihood model would silently treat kappa measured on a proxy as
kappa measured on the real distribution — a measurement-validity error
of the same class the pilot exists to catch.

## Decision
Each claim type in `types.yaml` gets a named source and a proxy
declaration. The two cheap types proceed now; the three expert types
are deferred to `awaiting_source` until a design partner provides a
corpus or the lead makes a sourcing decision.

| Type | Source | Proxy caveat |
|---|---|---|
| `code_diff` | Public GitHub PRs with a "changes requested" review verdict, drawn from popular repos (>1k stars), 2024–2025. Filtered for diffs under 500 lines. | Real human judgment on real code. Proxy delta: public-repo diffs skew toward OSS conventions; enterprise code may differ. |
| `compliance_structured` | SEC EDGAR filings paired with SEC comment letters, 2023–2025. | Real regulatory judgment. Proxy delta: SEC comment letters are a formal adversarial process; internal compliance review is less formal. |
| `legal_clause` | *awaiting_source* | CUAD is candidate but is annotation-heavy and may not reflect commercial contract review distribution. |
| `medical_review` | *awaiting_source* | MIMIC-IV requires credentialed access; MedQA/MedNLI are QA, not review. Neither is a clean proxy. |
| `research_synthesis` | *awaiting_source* | Arxiv + Semantic Scholar citations are candidate; retraction-notice subset is small. |

Step0 verdicts apply to the named proxy corpus, not to real deployment
distribution. Pilot1's likelihood model must re-measure on real
deployment distribution before any type is certified. The certification
pipeline treats the proxy kappa as a lower bound on the difficulty of
the measurement, not as the measurement itself.

## Consequences
Step0 can begin on `code_diff` and `compliance_structured` immediately.
The three expert types remain blocked, which reduces the "no-go across
the board" credibility set from five types to two — an accepted risk,
because two cheap types at 200 examples each still distinguishes
f ≤ 1e-3 from f ≥ 1e-2, which is the regime question step0 answers.

`check_type_gate.py` is extended: any type with `sample_source: null`
must have `status: awaiting_source`, and no work on a checker or eval
suite for that type is permitted. This prevents building a verifier for
a type whose measurement source does not exist.

`sample.py` reads `sample_source` from `types.yaml` and refuses to run
if it is null.

## References
- Amends: gates.yaml (step0 requires nothing new; pilot1 likelihood
  must reference this ADR before opening)
- Related: ADR-0009 (IAA as gate), ADR-0011 (panel-predicate target)
- Supersedes: nothing
