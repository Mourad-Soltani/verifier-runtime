# ADR-0008: goldset physical isolation

## Status
Accepted

## Context
Gold set is the root of trust. If it enters training, all reliability numbers are suspect.

## Decision
Physical separation — separate DB, separate credentials, no write path from training. Tested at storage level.

## Consequences
Invariant break once = all metrics fiction. Adjudicator integrity is the harder attack surface; canaries are security controls.

## References
- Related: ARCHITECTURE.md and sibling ADRs
