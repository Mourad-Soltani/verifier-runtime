#!/usr/bin/env python3
"""Enforce stub discipline in src/ during step0.

A file under src/verifier_runtime/ must contain the marker
  # STUB
in its first 5 lines, OR the PR must carry label "stub".

Called by CI with --strict unless label is present.
"""
import argparse
import sys

STUB_MARKER = "# STUB"


def is_stub(path):
    try:
        with open(path) as f:
            for i, line in enumerate(f):
                if i >= 5:
                    break
                if STUB_MARKER in line:
                    return True
    except FileNotFoundError:
        return False
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("paths", nargs="*")
    args = ap.parse_args()
    if not args.strict:
        print("stub check: label present, skipping")
        return
    # Stub scope — subdirectories of src/verifier_runtime/ that must be stubs
    # during step0. goldset/ and rollback/ are real implementations (ADR-0013).
    # This tuple is per-gate; when the gate advances, update it via ADR.
    STUB_SCOPE_PREFIXES = (
        "src/verifier_runtime/cascade/",
    )

    failures = [
        p for p in args.paths
        if p.startswith(STUB_SCOPE_PREFIXES) and not is_stub(p)
    ]
    if failures:
        print(
            "stub check FAILED — files must carry '# STUB' or PR label 'stub':",
            file=sys.stderr,
        )
        for p in failures:
            print(f"  {p}", file=sys.stderr)
        sys.exit(1)
    print("stub check passed")


if __name__ == "__main__":
    main()
