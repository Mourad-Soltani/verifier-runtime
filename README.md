# verifier-runtime

Verification-capped reliability for agentic systems.

**The thesis.** Reliability is bounded by verifier specificity, not retry count.
The bound is horizon-dependent and per-claim-type. This repo exists to
measure that bound, and only then to build inside it.

**Current gate:** step0 (see gates.yaml)
**What that means:** we are measuring inter-annotator agreement per claim
type. We are NOT building the verifier. PRs to routing, continual learning,
or the orchestrator will fail CI by design — that is the discipline.

## Daily workflow

1. Pull main. Pick from the open gate's allowed work.
2. Push a commit to a feature branch — even a WIP.
3. **Commit body must end with exactly one `Journal:` trailer:**

   ```
   Journal: gate=<gate> state="<short factual state>" blocker=<none|...>
   ```
4. Open PR. CI enforces gate + invariants + stub discipline + journal trailer.
5. After merge, the digest bot parses commit trailers and posts a daily summary
   to the design-partner channel. **No journal file in the repo** — that would
   conflict on every same-day merge.

A day with no push routes to the project lead (silence is the signal, not
a missing journal entry). See `team/journal-format.md` for format and examples.

## What "production" means here

A control loop running real tasks for ≥1 certified claim type, with:
- per-action and per-sub-goal verification + rollback
- escalation policy live and tuned to labeled samples
- the instrumentation schema emitted on every run
- kill signal verified (p95 steps-after-interrupt = 0)
- gold-set isolation verified (invariant test)
- unit economics measured: cost per verified task, decomposed

That is the `production` gate. It opens after pilot1 returns a defensible
cell and pilot2 confirms. Not before.

## Honest caveat

The month-one deliverable is the IAA memo, not the verifier.
If step0 returns no-go across the board, we have falsified the reliability
claim in two weeks for ~$120k. That is a success of the process, not a
failure of the thesis.

## Funding

Design partner funds step0 + pilot1 in exchange for VaaS access and
first access to certified types. The IAA memo is saleable to that
partner regardless of downstream outcome. Equity is raised after step0.
