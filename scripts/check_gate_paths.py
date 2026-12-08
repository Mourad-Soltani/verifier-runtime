#!/usr/bin/env python3
"""Enforce gate path restrictions.

Rule:
  A path is allowed iff it matches (meta_allowed ∪ gate.allowed_paths)
  AND does NOT match gate.forbidden_paths.

  Matching: exact file OR directory prefix (trailing slash).
  Glob '*' in allowed_paths means "any path not in forbidden".

Exit 0: all changed paths pass.
Exit 1: any path fails; print the failing paths + rule violated.
"""
import argparse
import sys

import yaml


def matches(path, patterns):
    for p in patterns:
        if p == "*":
            return True
        if p.endswith("/") and path.startswith(p):
            return True
        if path == p:
            return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gate", required=True)
    ap.add_argument("--stdin", action="store_true",
                    help="read newline-delimited paths from stdin")
    args = ap.parse_args()

    with open("gates.yaml") as f:
        cfg = yaml.safe_load(f)
    gate = cfg["gates"][args.gate]
    meta = cfg.get("meta_allowed", [])
    allowed = gate.get("allowed_paths", [])
    forbidden = gate.get("forbidden_paths", [])

    if args.stdin:
        paths = [ln.strip() for ln in sys.stdin if ln.strip()]
    else:
        paths = sys.argv[2:]

    failures = []
    for p in paths:
        if matches(p, forbidden):
            failures.append((p, "in forbidden_paths"))
        elif not matches(p, meta + allowed):
            failures.append((p, "not in meta_allowed ∪ allowed_paths"))

    if failures:
        print(f"gate={args.gate} path check FAILED:", file=sys.stderr)
        for p, reason in failures:
            print(f"  {p}: {reason}", file=sys.stderr)
        sys.exit(1)
    print(f"gate={args.gate} path check passed ({len(paths)} paths)")


if __name__ == "__main__":
    main()
