# Decision rule

## Pilot 2 authorization — structural, not a boolean

Pilot 2 opens iff ADR-00XX `voi` is committed and reviewed. The ADR must:

1. Reference the committed pilot 1 posterior at
   `docs/pilot/pilot1-posterior.md` (joint over regime × specialization cost).
2. State the reversible path (if one exists) and its expected value.
3. Compute VoI as: (E[action under posterior-after-pilot2] −
   E[action under posterior-now]) minus pilot 2 cost.
4. Show VoI > cost, OR state explicitly that the reversible cell is
   preferred regardless of what pilot 2 would return.
5. State capital-structure constraint: if runway < pilot 2 duration,
   the correct action is commit-to-reversible, not run pilot 2.

CI checks: file exists, references the posterior, reviewed by ADR.
It does not check the arithmetic — that is human review. The gate
prevents *opening* pilot 2 without a VoI document; it does not
prevent a bad VoI document.
