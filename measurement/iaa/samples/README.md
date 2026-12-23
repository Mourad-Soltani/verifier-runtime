# Step0 samples — extraction notes

## code_diff (n=200)

**Source (ADR-0014):** Public GitHub PRs with a "changes requested"
review verdict, drawn from popular repos (>1k stars), 2024–2025.
Filtered for diffs under 500 lines (additions + deletions).

**Proxy caveat:** Real human judgment on real code. Public-repo diffs
skew toward OSS conventions; enterprise code may differ.

### Extraction procedure (2026-12-23)

1. **Repo set.** Fixed list of high-star OSS repos:
   `microsoft/vscode`, `kubernetes/kubernetes`, `rust-lang/rust`,
   `nodejs/node`, `python/cpython`, `django/django`, `rails/rails`,
   `vuejs/core`, `hashicorp/terraform`, `prometheus/prometheus`,
   `grafana/grafana`, `ansible/ansible`, `elastic/elasticsearch`.
   (`facebook/react` returned 422 from search; `golang/go` returned 0
   for the query window.)

2. **Search.** For each repo:
   `is:pr review:changes_requested created:2024-01-01..2025-12-31`
   via GitHub Issues Search API (`per_page=30`, first page only).
   Collected 335 candidate PR IDs.

3. **Diff-size filter.** For each candidate, `GET /repos/{owner}/{repo}/pulls/{number}`
   and keep only those with `0 < additions + deletions ≤ 500`.
   Result: 280 PRs (55 discarded for size, 0 API errors).

4. **Source snapshot.** Full filtered set written to
   `measurement/iaa/sources/code_diff_source_filtered.jsonl`
   (fields: `id`, `html_url`, `number`, `repo`, `title`, `created_at`,
   `state`, `additions`, `deletions`, `changed_files`).
   Unfiltered search harvest also retained as
   `measurement/iaa/sources/code_diff_source.jsonl`.

5. **Deterministic sample.** `sample_types(["code_diff"], n=200,
   source=code_diff_source_filtered.jsonl)` — SHA-256 ordered selection
   as implemented in `measurement/iaa/sample.py`. Output:
   `measurement/iaa/samples/code_diff.jsonl` (200 lines,
   `{"id": "<owner/repo>#<n>", "type": "code_diff"}`).

### Idempotency

Re-running with the same filtered source and n yields the same 200 IDs.
The source snapshot is committed so future re-runs do not depend on
live GitHub search results (which change over time).

### What is *not* in the sample file

Full PR diffs and review bodies are not stored here. Annotation
workers fetch content by ID at annotation time. This keeps the
committed artifact small and avoids redistributing third-party code
beyond what is needed for identity and audit.

### Next

Day B: same pipeline for `compliance_structured` (SEC EDGAR +
comment letters). Annotation / kappa / memo only after both samples
exist.
