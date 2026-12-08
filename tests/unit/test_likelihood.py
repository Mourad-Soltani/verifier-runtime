"""Synthetic likelihood ordering tests."""
from measurement.pilot.likelihood import likelihood_label_target, likelihood_panel_target


def test_cheap_regime_higher_ll_on_few_failures():
    # With very few failures, H_cheap should have higher likelihood than high-f regimes
    ll_cheap = likelihood_label_target(0, 1000, "H_cheap")
    ll_shared = likelihood_label_target(0, 1000, "H_shared_linear")
    assert ll_cheap >= ll_shared


def test_panel_branch_exists():
    ll = likelihood_panel_target(1, 200, "H_shared_linear")
    assert ll >= 0.0
