# Likelihood model (must be committed before step0 closes)

Two branches. Both consume observed failures per type plus the
step0 clustering statistic. Both feed the joint posterior over
(regime, marginal specialization cost) in pilot1.

## Branch A — label-target

For a type with n observed failures under individual-annotator
labels, the likelihood is Binomial(n_fail | n, f_label). The
regime hypothesis space:

  H_shared_linear:         f_label ~ Beta(α, β) small, cross-type correlated
  H_uncorrelated_sublinear: f_label idiosyncratic per type
  H_cheap:                 f_label << 1e-4

## Branch B — panel-target

For a type whose step0 verdict is `reframe`, the observed n_fail
is under the panel predicate. Likelihood is Binomial(n_fail | n,
f_panel). Same regime space. Reframe types enter pilot1 under
Branch B, not Branch A. The pilot1 code must not conflate them.

## Clustering statistic

Failures cluster by example (architectural root cause) or by
claim type (genuine type similarity). Raw clustering is confounded
by difficulty. Use difficulty-adjusted residuals from
`measurement/clustering/difficulty_adjust.py`. Report both
over-adjusted and under-adjusted estimates.

## Joint posterior

(regime, marginal_specialization_cost) is the output. Specialization
cost is measured on two types of deliberately different difficulty
with a fresh sub-team for the second, per the pilot1 spec. The
output is a *sign* on the marginal-cost curve (front-loaded vs
constant), not a slope magnitude — two points cannot estimate
a slope with a bounded CI.

## VoI

Fed into `docs/decision-rule.md`. VoI is over the joint, not the
regime alone. The pilot2 gate reads the VoI ADR, not a boolean.
