"""Sequential probability ratio test for certification.

Contract:
  class SPRT:
      def __init__(self, p0: float, p1: float, alpha: float, beta: float)
      def step(self, observed_failure: bool) -> Literal["continue", "certify", "reject"]
    - Wald SPRT for Binomial(p) with H0: p = p1 (fail) vs H1: p = p0 (certify)
    - Used when true f << target; stops earlier than fixed-n
"""
from __future__ import annotations

import math
from typing import Literal


class SPRT:
    def __init__(self, p0: float, p1: float, alpha: float, beta: float) -> None:
        if not (0 < p0 < p1 < 1):
            raise ValueError("require 0 < p0 < p1 < 1")
        self.p0 = p0  # certify hypothesis (low failure rate)
        self.p1 = p1  # reject hypothesis (high failure rate)
        self.alpha = alpha
        self.beta = beta
        self.A = (1.0 - beta) / alpha
        self.B = beta / (1.0 - alpha)
        self.log_A = math.log(self.A)
        self.log_B = math.log(self.B)
        self.llr = 0.0

    def step(self, observed_failure: bool) -> Literal["continue", "certify", "reject"]:
        # LLR contribution under Bernoulli
        if observed_failure:
            self.llr += math.log(self.p1 / self.p0)
        else:
            self.llr += math.log((1.0 - self.p1) / (1.0 - self.p0))
        if self.llr >= self.log_A:
            return "reject"
        if self.llr <= self.log_B:
            return "certify"
        return "continue"
