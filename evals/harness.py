"""Nightly eval harness. No-op during step0 (verifier does not exist)."""
import sys

import yaml


def main():
    with open("gates.yaml") as f:
        current = yaml.safe_load(f)["current"]
    if current == "step0":
        print("harness: step0 — no suites to run")
        return 0
    raise NotImplementedError(f"harness not implemented for gate={current}")


if __name__ == "__main__":
    sys.exit(main())
