"""Tests for annotation rating loaders."""
import json
from pathlib import Path

from measurement.iaa.load_ratings import (
    adjudication_resolution_rate,
    load_pairwise,
    load_panel,
)


def _write(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")


def test_load_pairwise_skips_null(tmp_path: Path):
    base = tmp_path / "t"
    _write(
        base / "crowd_a.jsonl",
        [
            {"id": "1", "annotator": "crowd_a", "label": "yes"},
            {"id": "2", "annotator": "crowd_a", "label": None},
            {"id": "3", "annotator": "crowd_a", "label": "no"},
        ],
    )
    _write(
        base / "crowd_b.jsonl",
        [
            {"id": "1", "annotator": "crowd_b", "label": "yes"},
            {"id": "2", "annotator": "crowd_b", "label": "no"},
            {"id": "3", "annotator": "crowd_b", "label": "yes"},
        ],
    )
    pairs = load_pairwise("t", annotations_dir=tmp_path)
    assert pairs == [("yes", "yes"), ("no", "yes")]


def test_adjudication_rate(tmp_path: Path):
    base = tmp_path / "t"
    _write(
        base / "crowd_a.jsonl",
        [
            {"id": "1", "label": "yes"},
            {"id": "2", "label": "yes"},
            {"id": "3", "label": "no"},
        ],
    )
    _write(
        base / "crowd_b.jsonl",
        [
            {"id": "1", "label": "yes"},
            {"id": "2", "label": "no"},
            {"id": "3", "label": "yes"},
        ],
    )
    _write(base / "crowd_adj.jsonl", [{"id": "2", "label": "yes"}])
    rate = adjudication_resolution_rate("t", annotations_dir=tmp_path)
    # disagreements: id2, id3 → 1 of 2 resolved
    assert rate == 0.5


def test_load_panel(tmp_path: Path):
    base = tmp_path / "t"
    _write(base / "crowd_a.jsonl", [{"id": "1", "label": "a"}, {"id": "2", "label": "b"}])
    _write(base / "crowd_b.jsonl", [{"id": "1", "label": "a"}, {"id": "2", "label": "c"}])
    panel = load_panel("t", annotations_dir=tmp_path)
    assert panel == [("a", "a"), ("b", "c")]
