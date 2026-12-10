# ADR-0004: hybrid routing three signals

## Status
Accepted

## Context
Pure hard routing fails by confident misrouting. Pure soft fails by averaging toward mush. Neither has enough signal alone.

## Decision
Hybrid — top-1 default, top-2 soft override when margin below threshold, base fallback when OOD > 2σ. Instrument top-1 confidence, top-2 margin, OOD score, and behavioral interference on domain-A probes.

## Consequences
Failure mode is boundary oscillation and output in neither adapter's competence region, where verifier calibration degrades. Calibration set must cover soft-override regime.

## References
- Related: ARCHITECTURE.md and sibling ADRs
