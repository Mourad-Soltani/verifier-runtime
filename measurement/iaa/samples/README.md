# IAA samples — extraction notes

## code_diff (Day A)

**Source file:** `measurement/iaa/sources/github_prs_with_review_verdict.jsonl`  
**ADR:** ADR-0014 (`sample_source: github_prs_with_review_verdict`)

### Filters applied (exact ADR-0014)
- Public GitHub pull requests
- At least one review with state `CHANGES_REQUESTED`
- Repository ≥ 1 000 stars (verified via repo metadata on the PR)
- Diff size (additions + deletions) between 1 and 500 lines inclusive
- Created primarily in 2023–2025 (proxy window; ADR cites 2024–2025)

### How the source was built
1. Global Search API windows (`is:pr` / `is:closed`, `review:changes_requested`, `stars:>1000`, quarterly 2024–2025).
2. Repo-seeded Search API over popular high-star repositories (≥1k stars) with `review:changes_requested` and `created:2023-01-01..2025-12-31`.
3. Per-candidate: fetch PR `additions`/`deletions` and repo star count; keep only rows that satisfy size + stars filters.
4. Persist full metadata (id, html_url, repo, stars, changed_lines, title, timestamps, review_verdict).

### Sampling
- Deterministic: `sha256(f"{type}:{id}")` sort, take first `n`.
- Requested `n=200`. Available ADR-compliant examples in this source build: **220**.
- Sampled **200**. No synthetic or curated padding.

### Known proxy caveats (from ADR-0014)
- Public-repo distribution; enterprise internal review may differ in conventions and risk profile.
- Search API coverage is incomplete; repo seeding biases toward popular OSS projects.
- Re-running the sampler is idempotent on the same source file.

### Files
| File | Role |
|------|------|
| `sources/github_prs_with_review_verdict.jsonl` | Full filtered distribution snapshot (n=220) |
| `samples/code_diff.jsonl` | Sampled examples with metadata (n=200) |
| `samples/code_diff.ids.jsonl` | Id-only lines matching `sample.py` contract shape |

### Next
- Day B (`compliance_structured` / SEC EDGAR) or annotation/kappa/memo pipeline on `code_diff`.
