# IAA samples — extraction notes

## code_diff (Day A)

**Source file:** `measurement/iaa/sources/github_prs_with_review_verdict.jsonl`  
**ADR:** ADR-0014 (`sample_source: github_prs_with_review_verdict`)

### Filters applied (exact ADR-0014)
- Public GitHub pull requests
- At least one review with state `CHANGES_REQUESTED`
- Repository ≥ 1 000 stars (verified via repo API)
- Diff size (additions + deletions) between 1 and 500 lines inclusive
- Created in 2024 (search window; 2025 yield under the same filters was sparse in this pass)

### How the source was built
1. GitHub Search API: `is:pr is:closed review:changes_requested created:2024-01-01..2024-12-31` (paginated).
2. Per-candidate: fetch repo `stargazers_count` and PR `additions`/`deletions`.
3. Keep only rows that satisfy the star and size filters above.
4. Persist full metadata (id, html_url, repo, stars, changed_lines, title, timestamps).

### Sampling
- Deterministic: `sha256(f"{type}:{id}")` sort, take first `n`.
- Requested `n=200`. Available ADR-compliant examples in this source build: **51**.
- All 51 were taken. No synthetic or curated padding.

### Known proxy caveats (from ADR-0014)
- Public-repo distribution; enterprise internal review may differ in conventions and risk profile.
- Search API coverage is incomplete; total_count for stricter queries is far larger than returned pages.
- Source will be expanded in follow-up commits until ≥200 ADR-compliant rows exist; re-running the sampler is idempotent on the same source file.

### Files
| File | Role |
|------|------|
| `sources/github_prs_with_review_verdict.jsonl` | Full filtered distribution snapshot |
| `samples/code_diff.jsonl` | Sampled examples with metadata |
| `samples/code_diff.ids.jsonl` | Id-only lines matching `sample.py` contract shape |

### Next
- Grow source to ≥200 under the same filters (additional date windows / sort orders / open+closed).
- Then Day B (`compliance_structured` / SEC EDGAR) or annotation pass on `code_diff`.
