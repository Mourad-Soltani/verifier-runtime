# Goldset infrastructure (ADR-0008)

Physical isolation invariant:
- Separate RDS (or equivalent) instance
- Separate IAM role / credentials
- No shared VPC peering with the training runtime

How to verify:
1. Training credentials cannot open a connection to the goldset store
   (enforced by `tests/invariants/test_goldset_isolation.py`).
2. Goldset credentials have no write path to the training store.
