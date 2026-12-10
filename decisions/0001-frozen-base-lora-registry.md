# ADR-0001: frozen base lora registry

## Status
Accepted

## Context
Forgetting is the primary continual-learning failure mode; base fine-tuning couples all domains.

## Decision
Freeze base. Per-domain LoRA. Learned router. Registry. Base never moves.

## Consequences
Forgetting impossible by construction; rollback trivial. Caps at "many narrow experts" — router is the open empirical question.

## References
- Related: ARCHITECTURE.md and sibling ADRs
