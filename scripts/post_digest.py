#!/usr/bin/env python3
"""Post daily digest to webhook. Reads parse_journal.py output."""
import argparse
import json
import urllib.request


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="infile", default=None,
                    help="JSONL from parse_journal.py (required unless --silent-alert)")
    ap.add_argument("--webhook", required=True)
    ap.add_argument("--silent-alert", action="store_true",
                    help="post a no-trailers alert instead of a digest")
    args = ap.parse_args()

    if args.silent_alert and args.infile is None:
        payload = {
            "text": "⚠️ No journal trailers in last 24h (silent day)."
        }
    else:
        if not args.infile:
            ap.error("--in is required unless --silent-alert is set")
        with open(args.infile) as fh:
            entries = [json.loads(line) for line in fh if line.strip()]
        with_journal = [e for e in entries if e.get("journal")]
        without = [e for e in entries if not e.get("journal")]

        if args.silent_alert or not with_journal:
            payload = {
                "text": (
                    f"⚠️ No journal trailers in last 24h "
                    f"({len(entries)} commits, {len(without)} missing trailers)."
                )
            }
        else:
            lines = [f"*Digest — {len(with_journal)} journal entries*"]
            for e in with_journal:
                j = e["journal"]
                lines.append(
                    f"- [{j['gate']}] {e['author']}: {j['state']}"
                    + (f" (blocker: {j['blocker']})"
                       if j.get("blocker") != "none" else "")
                )
            if without:
                lines.append(f"\n⚠️ {len(without)} commits without trailers")
            payload = {"text": "\n".join(lines)}

    req = urllib.request.Request(
        args.webhook,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    urllib.request.urlopen(req, timeout=10)


if __name__ == "__main__":
    main()
