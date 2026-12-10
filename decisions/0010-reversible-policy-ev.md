# ADR-0010: reversible policy ev

## Status
Accepted

## Context
VoI > cost is correct but incomplete — VoI actionable only if runway permits acting. Diffuse-posterior-is-sufficient is wrong.

## Decision
Reversible-policy-EV is the rule. Commit to reversible cell; run pilot2 only if it would change the reversible path. Capital structure constrains the rule.

## Consequences
Pilot2 authorization structural (voi_adr_committed), not boolean. Design partner funds step0 + pilot1; equity raised after step0.

## References
- Related: ARCHITECTURE.md and sibling ADRs
