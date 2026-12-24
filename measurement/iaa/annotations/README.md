# Annotation batches (step0 IAA)

Layout produced by `python -m measurement.iaa.annotate --all-candidates`.

```
annotations/
  <type>/
    crowd_a.jsonl      # primary — one row per sample id
    crowd_b.jsonl      # primary — independent, blind
    crowd_adj.jsonl    # adjudicator — disagreements only
```

Each primary row:

```json
{"annotator": "crowd_a", "id": "<sample_id>", "label": null}
```

Human annotators replace `label: null` with the type-specific label
vocabulary (to be fixed in the annotation guide before dispatch).
Non-null labels are never overwritten by the harness.

## Status

| type | primary fill | next |
|------|--------------|------|
| code_diff | 0 / 200 | human labeling |
| compliance_structured | 0 / 200 | human labeling |

Expert types (`legal_clause`, `medical_review`, `research_synthesis`)
are `awaiting_source` (ADR-0014) — no batches here.

## Pipeline

```bash
python -m measurement.iaa.annotate --all-candidates
python -m measurement.iaa.annotate --all-candidates --status
python -m measurement.iaa.run_pipeline   # kappa + memo when labels complete
```

Until labels exist, `run_pipeline` reports `incomplete_labels` and does
not write memos. That is the intentional external blocker.
