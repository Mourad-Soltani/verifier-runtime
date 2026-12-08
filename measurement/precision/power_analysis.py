"""Given an assumed f-hat, return required n per type.

Contract:
  power_for_target(f_hat: float, f_target: float, alpha: float = 0.05, power: float = 0.8) -> int
    - If f_hat < f_target: use zero-failure bound (-ln(alpha) / f_target)
    - Else: binomial power analysis
  sprt_expected_stopping_n(f_hat: float, f_target: float) -> float
"""
from __future__ import annotations

import math

from measurement.precision.clopper_pearson import required_n_for


def power_for_target(
    f_hat: float,
    f_target: float,
    alpha: float = 0.05,
    power: float = 0.8,
) -> int:
    """Required n to certify at f_target given assumed f_hat."""
    if f_hat < f_target:
        return required_n_for(f_target, alpha)
    # Simple binomial sample-size approximation for distinguishing f_hat from f_target
    # n ≈ (z_alpha + z_power)^2 * p(1-p) / (f_hat - f_target)^2
    from scipy.stats import norm

    z_a = float(norm.ppf(1.0 - alpha))
    z_p = float(norm.ppf(power))
    p = (f_hat + f_target) / 2.0
    denom = (f_hat - f_target) ** 2
    if denom <= 0:
        return required_n_for(f_target, alpha)
    n = math.ceil(((z_a + z_p) ** 2) * p * (1.0 - p) / denom)
    return max(n, 1)


def sprt_expected_stopping_n(f_hat: float, f_target: float) -> float:
    """Rough expected stopping sample size under SPRT when true rate is f_hat."""
    # Placeholder approximation: when f_hat << f_target, expected n is much smaller
    if f_hat <= 0:
        return float(required_n_for(f_target))
    ratio = f_target / max(f_hat, 1e-12)
    return float(required_n_for(f_target)) / max(ratio, 1.0)
