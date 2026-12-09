# ADR-0013: Step0 allowed_paths includes goldset and rollback

## Status
Accepted

## Context
The step0 gate requires `src/verifier_runtime/goldset/` and
`src/verifier_runtime/rollback/` to be real implementations, not stubs,
because the goldset isolation tests and the SIGTERM kill-signal invariant
test depend on them on day 1. The original `gates.yaml[step0].allowed_paths`
omitted both directories, so any subsequent PR touching either would fail
`check_gate_paths.py`.

## Decision
Add `src/verifier_runtime/goldset/` and `src/verifier_runtime/rollback/` to
`gates.yaml[step0].allowed_paths`. They remain forbidden until the invariant
tests that depend on them exist; this ADR makes no change to which
subdirectories of `src/` are forbidden.

## Consequences
The gate file is now consistent with the bootstrap commit. `check_gate_paths.py`
will pass on PRs touching these two directories during step0.

The bootstrap was pushed directly to main without a PR; the gate check never
ran against it. From this commit forward, all changes go through PRs so that
the gate check is enforced.

## References
- Referenced by: gates.yaml, tests/invariants/test_goldset_isolation.py,
  tests/invariants/test_kill_signal.py
- Related: ADR-0008 (goldset physical isolation), ADR-0002 (rollback math)
