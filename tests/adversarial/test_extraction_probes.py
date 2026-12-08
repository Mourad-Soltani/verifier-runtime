"""Adaptive probing to test whether product-surface annotations leak verifier internals.

Contract: given a running verification endpoint, run N adaptive perturbations of
a known claim and check whether the customer-visible response reveals coarser-than-
internal granularity. Pass = customer sees only product-surface precision.
Skipped until an endpoint exists.
"""
# Stub during step0; test contract fully specified by ADR-0007.

import pytest


def test_extraction_probes_skipped_during_step0():
    pytest.skip("extraction probes require a live endpoint (post-pilot1)")
