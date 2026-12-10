#!/usr/bin/env python3
"""Enforce per-type status gating.

Rule:
  A PR touching src/verifier_runtime/cascade/checkers/<type>_*.py or
  evals/suites/<type>/** is allowed only if that type's status is in
  {go, reframe, deferred, pilot1, pilot1_pass, certified}.

  Additionally: a type whose status is NOT "candidate" and NOT
  "awaiting_source" must have all evidence fields populated and its
  step0 memo present on disk.

  ADR-0014: awaiting_source requires sample_source null; any other
  non-candidate status requires sample_source set.
"""
import argparse
import os
import re
import sys

import yaml

ALLOWED_FOR_WORK = {
    "go", "reframe", "deferred", "pilot1", "pilot1_pass", "certified",
}
REQUIRED_ON_VERDICT = [
    "kappa_pairwise", "kappa_panel",
    "ceiling_label_target", "ceiling_panel_target",
    "adjudication_resolution_rate", "memo_path",
]

TYPE_PATTERNS = [
    re.compile(r"src/verifier_runtime/cascade/checkers/([a-z0-9_]+)_"),
    re.compile(r"evals/suites/([a-z0-9_]+)/"),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stdin", action="store_true")
    args = ap.parse_args()

    with open("types.yaml") as f:
        types = yaml.safe_load(f)["types"]

    # ADR-0014: sample_source consistency with status
    for name, t in types.items():
        status = t.get("status", "candidate")
        if status == "awaiting_source":
            if t.get("sample_source") is not None:
                print(
                    f"FAIL types.yaml: {name} status=awaiting_source but "
                    f"sample_source is set (ADR-0014)",
                    file=sys.stderr,
                )
                sys.exit(1)
        elif status != "candidate" and t.get("sample_source") is None:
            print(
                f"FAIL types.yaml: {name} status={status} requires "
                f"sample_source (ADR-0014)",
                file=sys.stderr,
            )
            sys.exit(1)

    for name, t in types.items():
        status = t.get("status", "candidate")
        if status in ("candidate", "awaiting_source"):
            continue
        for field in REQUIRED_ON_VERDICT:
            if t.get(field) is None:
                print(
                    f"FAIL types.yaml: {name}.{field} required when status={status}",
                    file=sys.stderr,
                )
                sys.exit(1)
        memo = t.get("memo_path")
        if not memo or not os.path.exists(memo):
            print(
                f"FAIL types.yaml: memo missing for {name} (status={status})",
                file=sys.stderr,
            )
            sys.exit(1)

    paths = [ln.strip() for ln in sys.stdin if ln.strip()] if args.stdin else sys.argv[1:]
    failures = []
    for p in paths:
        for pat in TYPE_PATTERNS:
            m = pat.search(p)
            if m:
                tname = m.group(1)
                t = types.get(tname)
                if t is None:
                    failures.append((p, f"unknown type {tname}"))
                elif t["status"] not in ALLOWED_FOR_WORK:
                    failures.append(
                        (p, f"type {tname} status={t['status']} (not cleared for work)")
                    )
                break

    if failures:
        print("type gate check FAILED:", file=sys.stderr)
        for p, reason in failures:
            print(f"  {p}: {reason}", file=sys.stderr)
        sys.exit(1)
    print("type gate check passed")


if __name__ == "__main__":
    main()
