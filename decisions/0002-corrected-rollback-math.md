# ADR-0002: corrected rollback math

## Status
Accepted; supersedes the original rollback claim

## Context
The original formula assumed perfect verifier specificity. False.

## Decision
P(clean success) = p(1−r^k)/(1−r) where r=(1−p)(1−f). Asymptote p/(1−r). No k recovers from high f.

## Consequences
f, not k, is binding. Compute moves from inference-with-rollback to verification. Instrumentation records f.

## References
- Related: ARCHITECTURE.md and sibling ADRs
