# Thesis — one page

Reliability of agentic systems is bounded by verifier specificity, not
by model capability. The bound is horizon-dependent and per-claim-type.
The architecture's job is to keep the effective horizon inside the
verifier's precision envelope, via verified sub-goal decomposition,
not via retry count.

Consequence: verification is not a cost center — it is the asset.
The defensible moat, if there is one, is certification infrastructure
whose cost exceeds the verifier's training cost, and whose certification
is bounded by claim-type count, not sample size.

The step0 pilot is the falsification condition for this thesis. If
no claim type clears the IAA floor, the thesis is dead and we've
learned it for ~$120k. If types clear, the moat question becomes
empirical and tractable.

See `ARCHITECTURE.md` for the design and `docs/valuation.md` for the
funding logic.
