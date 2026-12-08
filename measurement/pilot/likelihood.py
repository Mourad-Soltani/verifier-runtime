"""Likelihood model for step0 verdicts. Must exist before step0 closes (I8)."""
from __future__ import annotations

from scipy.stats import binom


def likelihood_label_target(failures: int, n: int, regime: str) -> float:
    """Binomial likelihood under H_shared_linear | H_uncorrelated_sublinear | H_cheap."""
    # Regime prior means (illustrative; real values come from pilot1)
    regime_f = {
        "H_shared_linear": 1e-3,
        "H_uncorrelated_sublinear": 5e-3,
        "H_cheap": 1e-5,
    }
    if regime not in regime_f:
        raise ValueError(f"unknown regime: {regime}")
    f = regime_f[regime]
    return float(binom.pmf(failures, n, f))


def likelihood_panel_target(failures: int, n: int, regime: str) -> float:
    """Same, under the panel predicate. Used for reframe types."""
    regime_f = {
        "H_shared_linear": 1e-3,
        "H_uncorrelated_sublinear": 5e-3,
        "H_cheap": 1e-5,
    }
    if regime not in regime_f:
        raise ValueError(f"unknown regime: {regime}")
    f = regime_f[regime]
    return float(binom.pmf(failures, n, f))
