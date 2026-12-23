# IAA samples — extraction notes

## code_diff (Day A)

**Status:** drawn 2026-12-23  
**n:** 200  
**Sample file:** `code_diff.jsonl`  
**Source snapshot:** `../sources/github_prs_with_review_verdict.jsonl` (257 PRs)

### ADR-0014 source

Public GitHub PRs with a **changes requested** review verdict, drawn from
popular repos (>1k stars), 2024–2025. Diffs under 500 lines is the
annotation-time filter (applied when full patches are attached for
human labeling; the ID sample itself is verdict-gated only).

### Extraction method

1. Query GitHub Search API (`is:pr is:closed review:changes_requested
   created:2024-01-01..2025-12-31`) per high-star public repository.
2. Repos used (all ≫1k stars at extraction):
   `microsoft/vscode`, `rust-lang/rust`, `kubernetes/kubernetes`,
   `nodejs/node`, `django/django`, `rails/rails`, `vercel/next.js`,
   `hashicorp/terraform`. (`facebook/react` returned 422 from the
   search endpoint and was skipped; `golang/go` had zero hits under
   the same query.)
3. Deduplicate by `owner/repo#number`. Persist full hit list as the
   source JSONL under `measurement/iaa/sources/`.
4. Run `measurement/iaa/sample.py --type code_diff --n 200 --source
   measurement/iaa/sources/github_prs_with_review_verdict.jsonl`.
   Selection is deterministic: SHA-256(`code_diff:{id}`) sort, first
   200 unique IDs.

### Proxy caveat (from types.yaml / ADR-0014)

Real human judgment on real code. Proxy delta: public-repo diffs skew
toward OSS conventions; enterprise code may differ. Step0 kappa is
measured on this proxy; pilot1 must re-measure on the real deployment
distribution before certification.

### What is not in this sample yet

- Full unified diffs / file patches (fetched at annotation time; size
  filter ≤500 lines applied then).
- Accept / approve-only PRs (explicitly excluded by `review:changes_requested`).
- Synthetic or hand-curated examples (forbidden by step0 spec).

### Reproducibility

Same source file + same `n` + same `sample.py` → same ID set. Do not
regenerate the source without an ADR note; if the source is replaced,
re-run sample.py and record the new source SHA in this README.
