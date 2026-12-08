"""Draw 200 examples per type from real deployment distribution.

Contract:
  sample_types(types: list[str], n: int = 200, source: Path) -> dict[str, list[str]]
    - For each type, draws n unique example IDs from `source`
    - Persists to measurement/iaa/samples/<type>.jsonl
    - No synthetic data, no curated "clean" examples
    - Idempotent: re-running with same source and n returns same set
  Args:
    source: path to deployment distribution snapshot (JSONL of examples)
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path


def sample_types(
    types: list[str],
    n: int = 200,
    source: Path | None = None,
) -> dict[str, list[str]]:
    """Draw n unique example IDs per type from source JSONL. Idempotent."""
    if source is None:
        raise ValueError("source path to deployment distribution is required")
    source = Path(source)
    if not source.exists():
        raise FileNotFoundError(f"source not found: {source}")

    # Read all example IDs from source (expect one JSON object per line with 'id')
    all_ids: list[str] = []
    with source.open() as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            eid = obj.get("id") or obj.get("example_id")
            if eid is not None:
                all_ids.append(str(eid))

    if not all_ids:
        raise ValueError("source contains no example IDs")

    out: dict[str, list[str]] = {}
    samples_dir = Path("measurement/iaa/samples")
    samples_dir.mkdir(parents=True, exist_ok=True)

    for t in types:
        # Deterministic selection: hash(type + id) sort, take first n unique
        scored = sorted(
            all_ids,
            key=lambda eid: hashlib.sha256(f"{t}:{eid}".encode()).hexdigest(),
        )
        chosen = scored[:n]
        out[t] = chosen
        path = samples_dir / f"{t}.jsonl"
        with path.open("w") as f:
            for eid in chosen:
                f.write(json.dumps({"id": eid, "type": t}) + "\n")
    return out


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--type", required=True)
    ap.add_argument("--n", type=int, default=5)
    ap.add_argument("--source", required=True)
    args = ap.parse_args()
    result = sample_types([args.type], n=args.n, source=Path(args.source))
    for eid in result[args.type]:
        print(eid)
