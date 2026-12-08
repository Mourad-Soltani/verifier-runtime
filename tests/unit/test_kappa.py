"""Known-answer tests for kappa."""
from measurement.iaa.kappa import ci_robust, pairwise_kappa, panel_kappa


def test_perfect_agreement():
    ratings = [("yes", "yes")] * 50 + [("no", "no")] * 50
    result = pairwise_kappa(ratings)
    assert result.kappa == 1.0
    assert result.n == 100


def test_random_agreement_near_zero():
    # Alternating labels → near chance
    ratings = [("yes", "no") if i % 2 == 0 else ("no", "yes") for i in range(100)]
    result = pairwise_kappa(ratings)
    assert abs(result.kappa) < 0.15


def test_panel_perfect():
    ratings = [("yes", "yes", "yes")] * 30 + [("no", "no", "no")] * 30
    result = panel_kappa(ratings)
    assert result.kappa == 1.0


def test_ci_robust():
    assert ci_robust(0.8, 0.95, 0.5) == "robust"
    assert ci_robust(0.4, 0.6, 0.5) == "boundary"
