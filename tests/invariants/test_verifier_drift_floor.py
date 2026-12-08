"""Verifier drift vs held-out variants. Skipped during step0."""
import pytest

DRIFT_FLOOR = 0.7


def test_verifier_drift_floor(gate_current):
    if gate_current == "step0":
        pytest.skip("verifier does not exist until pilot1")
    from measurement.precision import spearman_primary_vs_heldout

    rho = spearman_primary_vs_heldout()
    assert rho >= DRIFT_FLOOR, \
        f"verifier drift: ρ={rho:.3f} < {DRIFT_FLOOR} (reward hacking suspected)"
