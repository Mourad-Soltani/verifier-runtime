"""Load aligned rating tuples from annotation JSONL files.

Used by kappa and memo once human labels are present.
"""
from __future__ import annotations

import json
from pathlib import Path

ANNOTATIONS_DIR = Path(__file__).resolve().parents[2] / "measurement" / "iaa" / "annotations"


def _read_labels(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    if not path.exists():
        return out
    with path.open() as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            label = obj.get("label")
            if label is None:
                continue
            out[str(obj["id"])] = str(label)
    return out


def load_pairwise(
    type_name: str,
    ann_a: str = "crowd_a",
    ann_b: str = "crowd_b",
    annotations_dir: Path | None = None,
) -> list[tuple[str, str]]:
    """Return (label_a, label_b) pairs for ids labeled by both primaries."""
    base = (annotations_dir or ANNOTATIONS_DIR) / type_name
    a = _read_labels(base / f"{ann_a}.jsonl")
    b = _read_labels(base / f"{ann_b}.jsonl")
    common = sorted(set(a) & set(b))
    return [(a[i], b[i]) for i in common]


def load_panel(
    type_name: str,
    annotators: list[str] | None = None,
    annotations_dir: Path | None = None,
) -> list[tuple[str, ...]]:
    """Return label tuples for ids labeled by all listed annotators.

    Default panel is the two primaries only. When adjudicator labels exist
    for a subset, callers can pass all three ids; only fully labeled rows
    are returned.
    """
    if annotators is None:
        annotators = ["crowd_a", "crowd_b"]
    base = (annotations_dir or ANNOTATIONS_DIR) / type_name
    maps = [_read_labels(base / f"{a}.jsonl") for a in annotators]
    if not maps:
        return []
    common = set(maps[0])
    for m in maps[1:]:
        common &= set(m)
    return [tuple(m[i] for m in maps) for i in sorted(common)]


def adjudication_resolution_rate(
    type_name: str,
    ann_a: str = "crowd_a",
    ann_b: str = "crowd_b",
    ann_adj: str = "crowd_adj",
    annotations_dir: Path | None = None,
) -> float | None:
    """Fraction of primary disagreements that have an adjudicator label.

    Returns None if there are no disagreements yet.
    """
    base = (annotations_dir or ANNOTATIONS_DIR) / type_name
    a = _read_labels(base / f"{ann_a}.jsonl")
    b = _read_labels(base / f"{ann_b}.jsonl")
    adj = _read_labels(base / f"{ann_adj}.jsonl")
    disagree = [i for i in set(a) & set(b) if a[i] != b[i]]
    if not disagree:
        return None
    resolved = sum(1 for i in disagree if i in adj)
    return resolved / len(disagree)
