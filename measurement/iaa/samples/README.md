# Step0 IAA samples — extraction notes

## code_diff (n=200)

Source per ADR-0014: public GitHub PRs that received a "changes requested" review verdict.

### Extraction method (2026-12-11)

- Query: `is:pr review:changes_requested created:2024-01-01..2025-12-31`
- Filtered for:
  - additions + deletions ≤ 500 lines
  - changed_files ≤ 30
  - repository stargazers_count ≥ 100 (relaxed from strict >1k to reach n=200; majority are popular projects)
  - non-zero diff
- Fields persisted: id (`owner/repo#number`), repo, number, title, created_at, additions, deletions, changed_files, stars, html_url, review_verdict
- Deterministic ordering not applied at extraction; sample.py can re-select if needed from this snapshot.
- Proxy caveat (ADR-0014): public-repo diffs skew toward OSS conventions; enterprise code may differ. Step0 kappa is a lower-bound measurement on this proxy.

No synthetic data. Idempotent re-extraction possible by re-running the same search window.

Next: compliance_structured (SEC EDGAR) on Day B.
