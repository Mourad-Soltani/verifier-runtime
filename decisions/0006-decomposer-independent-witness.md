# ADR-0006: decomposer independent witness

## Status
Accepted

## Context
Train-for-verifiability is right, but on the primary verifier it's a second gradient toward the same hack.

## Decision
Structural reward (formal-checkable) or held-out-variant reward. Witness must be decomposer-independent AND have a different failure mode — measure agreement on failures, not passes.

## Consequences
If primary and witness agree on gold-set failures, correlated through shared bias. Verifier training distribution shifts; gold set fixed.

## References
- Related: ARCHITECTURE.md and sibling ADRs
