"""One-sided Clopper-Pearson upper bound at α=0.05.

Contract:
  upper_bound(failures: int, n: int, alpha: float = 0.05) -> float
    - One-sided. α=0.05 gives 95% confidence that true rate ≤ returned value.
    - Docstring states one-sidedness explicitly (per I6).
    - Zero-failure case: upper bound ≈ -ln(alpha) / n.
  required_n_for(f_target: float, alpha: float = 0.05) -> int
    - Smallest n such that zero-failure upper bound < f_target.
"""
from __future__ import annotations

import math

from scipy.stats import beta


def upper_bound(failures: int, n: int, alpha: float = 0.05) -> float:
    """One-sided Clopper-Pearson upper bound.

    Returns the upper limit of a one-sided (1 − α) confidence interval
    for a binomial proportion. With α=0.05 this is a 95% one-sided upper
    bound: we are 95% confident that the true rate is ≤ the returned value.

    Zero-failure case uses the exact beta quantile, which is approximately
    −ln(α) / n.
    """
    if n <= 0:
        raise ValueError("n must be positive")
    if failures < 0 or failures > n:
        raise ValueError("failures must be in [0, n]")
    # One-sided upper bound: Beta(failures+1, n-failures) quantile at 1-alpha
    # For zero failures: Beta(1, n) → 1 - alpha**(1/n)
    if failures == 0:
        return 1.0 - alpha ** (1.0 / n)
    # General case: F-distribution / beta relationship
    # Upper = beta.ppf(1-alpha, failures+1, n-failures)
    return float(beta.ppf(1.0 - alpha, failures + 1, n - failures))


def required_n_for(f_target: float, alpha: float = 0.05) -> int:
    """Smallest n such that zero-failure upper bound < f_target."""
    if f_target <= 0:
        raise ValueError("f_target must be positive")
    # Solve 1 - alpha**(1/n) < f_target  →  n > ln(alpha) / ln(1-f_target)
    n = math.ceil(math.log(alpha) / math.log(1.0 - f_target))
    # Verify and bump if needed due to floating point
    while upper_bound(0, n, alpha) >= f_target:
        n += 1
    return n
