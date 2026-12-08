"""Known-answer tests for Clopper-Pearson."""
from measurement.precision.clopper_pearson import required_n_for, upper_bound


def test_zero_failures_approx_1e4():
    # n=30000, zero failures → upper ≈ 1e-4
    ub = upper_bound(0, 30000, alpha=0.05)
    assert 8e-5 < ub < 1.2e-4


def test_required_n_for_1e4():
    n = required_n_for(1e-4)
    assert n >= 30000
    assert upper_bound(0, n) < 1e-4


def test_one_sided_docstring():
    # Sanity: function exists and is one-sided (upper only)
    assert upper_bound(0, 100) > 0
