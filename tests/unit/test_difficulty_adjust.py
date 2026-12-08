"""Synthetic clustering recovery."""
from measurement.clustering.difficulty_adjust import cluster_by, residuals


def test_residuals_and_cluster():
    failures = {
        "code_diff": [True, False, True, False, True],
        "compliance_structured": [True, False, True, False, False],
    }
    difficulty = {f"e{i}": float(i) for i in range(5)}
    res = residuals(failures, difficulty)
    assert "code_diff" in res
    result = cluster_by(res, method="example")
    assert result.method == "example"
    assert isinstance(result.correlation, float)
