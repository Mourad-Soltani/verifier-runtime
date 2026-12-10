# ADR-0012: rollback with false negatives

## Status
Accepted; extends ADR-0002

## Context
ADR-0002 assumes g=0. False negatives aren't zero.

## Decision
r = p·g + (1−p)(1−f). P(clean) = p(1−g)(1−r^k)/(1−r). P(silent) = (1−p)f·(1−r^k)/(1−r). P(escalate) = r^k. Instrumentation records f and g.

## Consequences
Asymptotic p(1−g)/(1−r) is the clean-success ceiling. For p=0.99, f=g=1e-4, ~0.99949.

## References
- Related: ARCHITECTURE.md and sibling ADRs
