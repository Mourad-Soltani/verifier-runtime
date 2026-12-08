"""Annotation harness.

Contract:
  run_annotation_batch(type: str, samples: list[str], annotators: list[str]) -> None
    - Dispatches 200 examples × N annotators per type
    - Writes results to measurement/iaa/annotations/<type>/<annotator>.jsonl
    - Annotators are blind to each other and to model output
    - Third adjudicator runs on disagreements only
  Reads annotator identities from measurement/iaa/annotators.yaml
"""
from __future__ import annotations

import json
from pathlib import Path


def run_annotation_batch(
    type: str,
    samples: list[str],
    annotators: list[str],
) -> None:
    """Write placeholder annotation files for the given type/samples/annotators.

    Real annotation is human-driven; this harness prepares the on-disk layout
    and empty result files that the kappa/memo pipeline expects.
    """
    base = Path("measurement/iaa/annotations") / type
    base.mkdir(parents=True, exist_ok=True)
    for ann in annotators:
        path = base / f"{ann}.jsonl"
        with path.open("w") as f:
            for eid in samples:
                # Placeholder: label left null until humans annotate
                f.write(json.dumps({"id": eid, "annotator": ann, "label": None}) + "\n")
