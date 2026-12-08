# Review policy

## Regular PRs
- One reviewer required. Reviewer must have read ARCHITECTURE.md.
- Reviewer checks: gate discipline (paths), evidence (no silent fixes),
  journal trailer, and that invariant tests were not weakened.
- Reviewer does not need to understand the full architecture — they
  need to notice when the PR bypasses the plan.

## ADR PRs
- One reviewer, two if the ADR touches an invariant.
- Reviewer checks: supersession links are correct, consequences are
  honest (including what this makes worse), references resolve.

## Invariant PRs
- Two reviewers. One must be the project lead.
- The reviewer's primary question is "does this weaken the invariant
  or tighten it?" Weakening requires an ADR.

## Review SLA
- Critical-path PRs (gate-adjacent, invariant, ADR that changes
  pilot behavior): within 24h.
- Non-critical: within 72h.
- If no reviewer available: PR stays open; journal trailer says
  "blocker: awaiting review." Do not merge with auto-approval.

## What is NOT a review concern
- Style preferences (ruff and mypy handle that).
- Test coverage percentages (invariant coverage is the metric).
- "Cleaner" implementations of files specified verbatim in the
  thread — do not "improve" them; they were audited.
