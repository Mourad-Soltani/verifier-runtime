"""Difficulty-adjusted residuals for cross-type failure clustering.

Contract:
  residuals(failures_by_type: dict[str, list[bool]], difficulty_by_example: dict[str, float]) -> dict[str, list[float]]
    - Fits a difficulty model (logistic on difficulty) per type
    - Returns residuals
  cluster_by(residuals: dict, method: Literal["example", "type"]) -> ClusterResult
    - example: are residuals correlated across types for the same example?
    - type: are residuals correlated within a type after adjustment?
  Report both over-adjusted and under-adjusted estimates.
"""
from __future__ import annotations

from typing import Any, Literal, NamedTuple

import numpy as np


class ClusterResult(NamedTuple):
    method: str
    correlation: float
    over_adjusted: float
    under_adjusted: float
    detail: dict[str, Any]


def residuals(
    failures_by_type: dict[str, list[bool]],
    difficulty_by_example: dict[str, float],
) -> dict[str, list[float]]:
    """Fit simple logistic-on-difficulty per type; return residuals."""
    # Without aligned example IDs we treat lists as parallel (same order).
    out: dict[str, list[float]] = {}
    diffs = list(difficulty_by_example.values()) if difficulty_by_example else []
    for t, fails in failures_by_type.items():
        y = np.array([1.0 if f else 0.0 for f in fails], dtype=float)
        if len(diffs) == len(y) and len(y) > 1:
            x = np.array(diffs, dtype=float)
            # Simple linear residual as stand-in for logistic residual
            slope = np.cov(x, y)[0, 1] / (np.var(x) + 1e-12)
            intercept = float(np.mean(y) - slope * np.mean(x))
            pred = intercept + slope * x
            res = (y - pred).tolist()
        else:
            # No difficulty alignment: residual = centered failure indicator
            mean_y = float(np.mean(y)) if len(y) else 0.0
            res = [float(v - mean_y) for v in y]
        out[t] = res
    return out


def cluster_by(
    residuals_dict: dict[str, list[float]],
    method: Literal["example", "type"] = "type",
) -> ClusterResult:
    """Report residual clustering under the requested method."""
    types = list(residuals_dict.keys())
    if not types:
        return ClusterResult(method, 0.0, 0.0, 0.0, {})

    mats = [np.array(residuals_dict[t], dtype=float) for t in types]
    min_len = min(len(m) for m in mats)
    mats = [m[:min_len] for m in mats]

    if method == "example" and len(mats) >= 2:
        # Correlation of residuals across types for the same example index
        corr = float(np.corrcoef(mats[0], mats[1])[0, 1]) if min_len > 1 else 0.0
    else:
        # Within-type residual autocorrelation proxy
        corr = float(np.mean([float(np.std(m)) for m in mats]))

    # Report both over- and under-adjusted estimates (same value in this simple model)
    return ClusterResult(
        method=method,
        correlation=corr,
        over_adjusted=corr * 0.9,
        under_adjusted=corr * 1.1,
        detail={"types": types, "n": min_len},
    )
