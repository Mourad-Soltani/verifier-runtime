"""Annotation harness for step0 IAA.

Contract:
  run_annotation_batch(type, samples, annotators) -> None
    - Dispatches n examples × N annotators per type
    - Writes results to measurement/iaa/annotations/<type>/<annotator>.jsonl
    - Annotators are blind to each other and to model output
    - Third adjudicator runs on disagreements only (layout prepared; labels null)

  Real labels are human-driven. This harness prepares the on-disk layout
  and empty result files that the kappa/memo pipeline expects. Re-running
  preserves existing non-null labels; never overwrites human work.

CLI:
  python -m measurement.iaa.annotate --type code_diff
  python -m measurement.iaa.annotate --type compliance_structured
  python -m measurement.iaa.annotate --all-candidates
  python -m measurement.iaa.annotate --all-candidates --status
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
SAMPLES_DIR = ROOT / "measurement" / "iaa" / "samples"
ANNOTATIONS_DIR = ROOT / "measurement" / "iaa" / "annotations"
ANNOTATORS_PATH = ROOT / "measurement" / "iaa" / "annotators.yaml"
TYPES_PATH = ROOT / "types.yaml"


def load_sample_ids(type_name: str) -> list[str]:
    path = SAMPLES_DIR / f"{type_name}.jsonl"
    if not path.exists():
        raise FileNotFoundError(f"sample file missing: {path}")
    ids: list[str] = []
    with path.open() as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            eid = obj.get("id")
            if eid is None:
                raise ValueError(f"sample line missing id: {line!r}")
            ids.append(str(eid))
    if not ids:
        raise ValueError(f"sample file empty: {path}")
    return ids


def load_annotator_ids(type_name: str) -> list[str]:
    if not ANNOTATORS_PATH.exists():
        raise FileNotFoundError(f"annotators.yaml missing: {ANNOTATORS_PATH}")
    with ANNOTATORS_PATH.open() as f:
        cfg = yaml.safe_load(f)
    entry = (cfg.get("types") or {}).get(type_name)
    if not entry:
        raise KeyError(f"no annotator roster for type {type_name!r} in annotators.yaml")
    annotators = entry.get("annotators") or []
    ids = [a["id"] for a in annotators if a.get("id")]
    if len(ids) < 2:
        raise ValueError(f"type {type_name} needs ≥2 annotators, got {ids}")
    return ids


def candidate_types() -> list[str]:
    with TYPES_PATH.open() as f:
        types = yaml.safe_load(f)["types"]
    return [name for name, t in types.items() if t.get("status") == "candidate"]


def run_annotation_batch(
    type: str,
    samples: list[str],
    annotators: list[str],
) -> Path:
    """Write annotation files for the given type/samples/annotators.

    Existing non-null labels are preserved. Missing rows are added with
    label=null. Primary annotators get every sample; adjudicator file is
    created empty (filled only on disagreement after primaries label).
    """
    base = ANNOTATIONS_DIR / type
    base.mkdir(parents=True, exist_ok=True)

    primary = [a for a in annotators if not str(a).endswith("_adj")]
    adjudicator = [a for a in annotators if str(a).endswith("_adj")]

    for ann in primary:
        path = base / f"{ann}.jsonl"
        existing: dict[str, dict] = {}
        if path.exists():
            with path.open() as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    obj = json.loads(line)
                    existing[str(obj["id"])] = obj

        with path.open("w") as f:
            for eid in samples:
                if eid in existing and existing[eid].get("label") is not None:
                    f.write(json.dumps(existing[eid], sort_keys=True) + "\n")
                else:
                    f.write(
                        json.dumps(
                            {"id": eid, "annotator": ann, "label": None},
                            sort_keys=True,
                        )
                        + "\n"
                    )

    for ann in adjudicator:
        path = base / f"{ann}.jsonl"
        if not path.exists():
            path.write_text("")

    return base


def annotation_status(type_name: str) -> dict:
    """Report how many primary labels are filled vs null."""
    samples = load_sample_ids(type_name)
    annotators = load_annotator_ids(type_name)
    primary = [a for a in annotators if not str(a).endswith("_adj")]
    base = ANNOTATIONS_DIR / type_name
    per_ann: dict[str, dict] = {}
    for ann in primary:
        path = base / f"{ann}.jsonl"
        filled = 0
        total = 0
        if path.exists():
            with path.open() as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    obj = json.loads(line)
                    total += 1
                    if obj.get("label") is not None:
                        filled += 1
        per_ann[ann] = {"filled": filled, "total": total or len(samples)}
    complete = all(v["filled"] == v["total"] and v["total"] > 0 for v in per_ann.values())
    return {
        "type": type_name,
        "n_samples": len(samples),
        "primary": per_ann,
        "complete": complete,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Prepare step0 annotation batches")
    ap.add_argument("--type", help="claim type (e.g. code_diff)")
    ap.add_argument(
        "--all-candidates",
        action="store_true",
        help="prepare batches for every types.yaml status=candidate",
    )
    ap.add_argument(
        "--status",
        action="store_true",
        help="print fill status instead of writing layout",
    )
    args = ap.parse_args()

    if args.all_candidates:
        types = candidate_types()
    elif args.type:
        types = [args.type]
    else:
        ap.error("provide --type or --all-candidates")

    for t in types:
        if args.status:
            print(json.dumps(annotation_status(t), indent=2))
            continue
        samples = load_sample_ids(t)
        annotators = load_annotator_ids(t)
        out = run_annotation_batch(t, samples, annotators)
        print(f"{t}: prepared {len(samples)} × {len(annotators)} under {out}")


if __name__ == "__main__":
    main()
