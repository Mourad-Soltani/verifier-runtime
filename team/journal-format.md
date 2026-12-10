# Daily journal — commit-trailer convention

There is no `daily-journal.md`. That file would conflict on every same-day
merge. Instead, every merge to main includes a `Journal:` trailer in the
commit body. The digest bot parses `git log`.

## Trailer format (one per commit)

  ```
Journal: gate=<gate> state="<short factual state>" blocker=<none|...>
```

## Example commit

  fix: kappa CI math for panel target

  Body explaining the change.

  Journal: gate=step0 state="kappa pairwise+panel with CI; sample drawn" blocker=none

## Rules

- Every commit merged to main MUST include exactly one Journal: trailer.
  PR template asks for it; CI fails if absent (enforced by a check added
  when scripts/parse_journal.py lands).
- "state" is a short factual claim about what changed, not a milestone.
  Wrong:  state="IAA spec committed"
  Right:  state="spec says one-sided CP at α=0.05; kappa script math matches"
- "blocker" is `none` or a short description. Silence (no push in a day)
  routes to the project lead, not to a journal entry.
