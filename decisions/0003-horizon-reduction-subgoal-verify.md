# ADR-0003: horizon reduction subgoal verify

## Status
Accepted

## Context
1000-step tasks need f<1e-4 per step. Not achievable. 100-step sub-goals need f<1e-3.

## Decision
Sub-goal checkpoints as first-class objects. Rollback at sub-goal boundaries. Effective horizon = sub-goal horizon.

## Consequences
Requires verified decomposition. Sub-goal quality load-bearing for horizon reduction, credit assignment, plan-level learning. Second bottleneck after verifier precision.

## References
- Related: ARCHITECTURE.md and sibling ADRs
