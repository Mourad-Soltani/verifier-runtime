# STUB — cascade surface for future verifier checkers
"""Cascade package (step0: stubs only)."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class VerifierCheck:
    passed: bool
    confidence: float = 0.0
    detail: str = ""


@dataclass
class VerifierResult:
    passed: bool
    confidence: float = 0.0
