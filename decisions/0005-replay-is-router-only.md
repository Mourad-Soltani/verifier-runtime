# ADR-0005: replay is router only

## Status
Accepted

## Context
With frozen base + per-domain LoRA, replaying B during training of A does nothing for either.

## Decision
Replay is router-only. Confusion-weighted sampling at decision boundaries, not inverse-frequency. Budget 5%, likely over-provisioned.

## Consequences
5% continual line moves to verification. Router retrains weekly at low budget beats quarterly at 3×.

## References
- Related: ARCHITECTURE.md and sibling ADRs
