"""Kappa computation with CIs.

Contract:
  pairwise_kappa(ratings: list[tuple[str, str]]) -> KappaResult
    - Cohen's κ, 95% CI via bootstrap (1000 resamples)
    - Returns (kappa, ci_low, ci_high, n)

  panel_kappa(ratings: list[tuple[str, ...]]) -> KappaResult
    - Fleiss' κ for 3-annotator panel
    - CI via bootstrap

  ci_robust(ci_low: float, ci_high: float, threshold: float) -> Literal["robust", "boundary"]
    - robust iff entire CI strictly on one side of threshold

NamedTuple KappaResult(kappa, ci_low, ci_high, n)
"""
from __future__ import annotations

from collections import Counter
from typing import Literal, NamedTuple

import numpy as np


class KappaResult(NamedTuple):
    kappa: float
    ci_low: float
    ci_high: float
    n: int


def _cohen_kappa(a: list[str], b: list[str]) -> float:
    n = len(a)
    if n == 0:
        return 0.0
    agree = sum(1 for x, y in zip(a, b) if x == y)
    po = agree / n
    labels = set(a) | set(b)
    pe = 0.0
    for lab in labels:
        pe += (sum(1 for x in a if x == lab) / n) * (sum(1 for x in b if x == lab) / n)
    if pe == 1.0:
        return 1.0 if po == 1.0 else 0.0
    return (po - pe) / (1.0 - pe)


def pairwise_kappa(ratings: list[tuple[str, str]], n_boot: int = 1000) -> KappaResult:
    """Cohen's κ with bootstrap 95% CI."""
    n = len(ratings)
    if n == 0:
        return KappaResult(0.0, 0.0, 0.0, 0)
    a = [r[0] for r in ratings]
    b = [r[1] for r in ratings]
    kappa = _cohen_kappa(a, b)
    rng = np.random.default_rng(42)
    boots: list[float] = []
    for _ in range(n_boot):
        idx = rng.integers(0, n, size=n)
        a_b = [a[i] for i in idx]
        b_b = [b[i] for i in idx]
        boots.append(_cohen_kappa(a_b, b_b))
    lo, hi = float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))
    return KappaResult(kappa, lo, hi, n)


def _fleiss_kappa(ratings: list[tuple[str, ...]]) -> float:
    """Fleiss' κ for N subjects × k raters."""
    if not ratings:
        return 0.0
    n = len(ratings)
    k = len(ratings[0])
    # Collect category counts per subject
    cats: set[str] = set()
    for row in ratings:
        cats.update(row)
    cat_list = sorted(cats)
    # n_ij matrix
    matrix = []
    for row in ratings:
        c = Counter(row)
        matrix.append([c.get(cat, 0) for cat in cat_list])
    mat = np.array(matrix, dtype=float)
    # P_i
    p_i = (np.sum(mat * (mat - 1), axis=1)) / (k * (k - 1))
    p_bar = float(np.mean(p_i))
    # p_j
    p_j = np.sum(mat, axis=0) / (n * k)
    p_e = float(np.sum(p_j ** 2))
    if p_e == 1.0:
        return 1.0 if p_bar == 1.0 else 0.0
    return (p_bar - p_e) / (1.0 - p_e)


def panel_kappa(ratings: list[tuple[str, ...]], n_boot: int = 1000) -> KappaResult:
    """Fleiss' κ with bootstrap 95% CI."""
    n = len(ratings)
    if n == 0:
        return KappaResult(0.0, 0.0, 0.0, 0)
    kappa = _fleiss_kappa(ratings)
    rng = np.random.default_rng(42)
    boots: list[float] = []
    for _ in range(n_boot):
        idx = rng.integers(0, n, size=n)
        sample = [ratings[i] for i in idx]
        boots.append(_fleiss_kappa(sample))
    lo, hi = float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))
    return KappaResult(kappa, lo, hi, n)


def ci_robust(
    ci_low: float, ci_high: float, threshold: float
) -> Literal["robust", "boundary"]:
    """robust iff entire CI strictly on one side of threshold."""
    if ci_high < threshold or ci_low > threshold:
        return "robust"
    return "boundary"
