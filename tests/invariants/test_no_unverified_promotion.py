"""Memory promotion gate. Skipped during step0 (memory tier does not exist yet)."""
import pytest


def test_no_unverified_promotion(gate_current):
    if gate_current == "step0":
        pytest.skip("memory promotion not implemented until pilot1")
    from verifier_runtime.memory import MemoryTier, promote

    from verifier_runtime.cascade import VerifierResult

    result = VerifierResult(passed=False, confidence=0.9)
    with pytest.raises(PermissionError):
        promote(trace={"id": "x"}, verdict=result, tier=MemoryTier.EPISODIC)
