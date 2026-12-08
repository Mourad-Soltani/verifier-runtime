## What changed

## Why (one line)

## Verification (all must be checked)
- [ ] `check_gate_paths.py` passes
- [ ] `check_type_gate.py` passes
- [ ] `check_no_stub_in_src.py --strict` passes (or PR has `stub` label)
- [ ] `pytest tests/invariants/` passes
- [ ] `ruff check .` and `mypy src/` pass
- [ ] Commit body contains `Journal: gate=... state="..." blocker=...`

## Did this PR change any of the following (check if so)
- [ ] An invariant test (requires 2 reviewers)
- [ ] An ADR (requires ADR process)
- [ ] `gates.yaml` or `types.yaml` (requires ADR)
- [ ] `ARCHITECTURE.md` (requires ADR)

## Anything a reviewer should specifically scrutinize
