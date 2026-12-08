# Architecture — closed design

Twelve rounds of adversarial review. Each correction is an ADR.
If code disagrees with this file, code is wrong; if this file
disagrees with an ADR, ADR is wrong (and this file updates).

## 1. Continual learning without forgetting — ADR-0001, ADR-0005

Frozen base + per-domain LoRA adapters + learned router + registry.
Base never moves. Adaptation is additive. Rollback is trivial.
Replay is router-only (ADR-0005), confusion-weighted, not inverse-
frequency. Retention as a metric is dormant under this architecture
(forgetting impossible by construction) — the live metric is router
end-to-end accuracy on old domains.

## 2. Verifier generalization — ADR-0006, ADR-0007, ADR-0009, ADR-0011

Cascade: cheap-first, learned verifier as last resort.
Decomposer-independent witness (ADR-0006). Difficulty-adjusted
residual clustering. Two certification targets — label and panel
(ADR-0011). Product-surface annotations coarser than internal
verifier granularity (ADR-0007). IAA is the gate that determines
which claim types are certifiable (ADR-0009).

## 3. Error compounding and rollback — ADR-0002, ADR-0003, ADR-0012

See rollback math section (reproduced below). The binding constraint
is verifier specificity `f`, not retry count `k`. Horizon reduction
via verified sub-goal decomposition is the lever (ADR-0003).

## 4. Composition — the runtime

Control loop with four-tier memory (working / episodic / semantic /
procedural), verifier-gated promotion, hybrid routing with three
router-internal signals + one behavioral, escalation policy on
verifier_confidence × action_cost.

## 5. Second-order bottlenecks

Verification frontier moves to open-ended domains (hindsight and
predictive verification, adversarial debate, delayed labels).
Plan-level credit assignment via TD-λ at sub-goal boundaries.
Flywheel guards (entropy floor, held-out gold, diversity metric).
Interruptibility as a tested system property, zero steps after
kill signal in p95.

## 6. Compute allocation

35% base training, 15% RL/post-training, 25% verification
(precision, held-out sets, gold adjudication, hierarchical
decomposition), 18% inference incl. rollback, 4% replay/router,
3% base-migration reserve (protected, not reallocatable in
non-migration quarters).

## 7. The single metric

Cost per verified task = (inference + verifier + rollback +
escalation) / tasks_verified. Falling QoQ while retention holds
and verifier–gold rank correlation stays above 0.9 = compounding.

## Rollback math — the corrected form (ADR-0002, ADR-0012)

Let:
  p = true per-action success rate
  f = verifier false-positive rate (specificity gap)
  g = verifier false-negative rate (sensitivity gap)
  k = max retries per step

Per attempt:
  clean success:  p(1 − g)
  silent failure: (1 − p) f
  retryable:      r = p·g + (1 − p)(1 − f)

After k attempts:
  P(clean success)  = p(1 − g) · (1 − rᵏ) / (1 − r)
  P(silent failure) = (1 − p) f · (1 − rᵏ) / (1 − r)
  P(escalation)     = rᵏ

Asymptotic (k → ∞) clean success = p(1 − g) / (1 − r).

The previous form (r = (1 − p)(1 − f)) assumed g = 0. That is an
upper bound on achievable success and is wrong in the same direction
as the specificity error the whole bet was built to correct.
Every instrumentation path records f AND g. The horizon dependence
stands: at p=0.99, f=1e-4, g=1e-4, asymptotic per-step clean
success ≈ 0.99949. f, not k, is the binding constraint.

## 8. The invariant to instrument first

Gold-set physical isolation (ADR-0008). If it breaks once, every
reliability number downstream is fiction. Adjudicator integrity —
producers of the gold labels — is the harder attack surface. Canary
injection tests are security controls, not QA.
