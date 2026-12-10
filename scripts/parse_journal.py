#!/usr/bin/env python3
"""Parse Journal: trailers from git log for the daily digest.

Contract (team/journal-format.md):
  Journal: gate=<gate> state="<...>" blocker=<none|...>

Reads `git log --since="24 hours ago" --format='%ai|%an|%B'` on stdin.
Emits newline-delimited JSON, one object per commit with a journal line.
Commits without a journal line are emitted with journal=null so the
digest can flag silent days.
"""
import json
import re
import sys

JOURNAL_RE = re.compile(
    r"^Journal:\s*gate=(?P<gate>[\w\-]+)\s+state=\"(?P<state>[^\"]*)\"\s+blocker=(?P<blocker>\S.*)$",
    re.MULTILINE,
)


def main():
    for line in sys.stdin:
        parts = line.rstrip("\n").split("|", 2)
        if len(parts) < 3:
            continue
        date, author, body = parts
        match = JOURNAL_RE.search(body)
        entry = {"date": date, "author": author}
        if match:
            entry["journal"] = match.groupdict()
        else:
            entry["journal"] = None
        print(json.dumps(entry))


if __name__ == "__main__":
    main()
