---
id: DOT-482
title: Gate pushes on open failing roborev reviews (pre-push hook)
status: Done
created_date: 2026-12-21 02:45
labels:
- tooling
priority: medium
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Roborev reviews every commit via its post-commit hook, but nothing surfaced a
failed review before merge: PR #204 and #211 merged with open `verdict: fail`
reviews whose findings were only found when asked. Retro item 1.

Ship:

- `scripts/check_roborev_open.py`: pre-push check over the pushed commits,
  waiting on queued/running reviews, failing on open failing verdicts, failing
  open when roborev is absent or the daemon is down.
- `prek.toml`: `roborev-open-reviews` pre-push hook.
- `AGENTS.md`: "Answer the roborev reviews" paragraph (job show/comment/close).
- `tests/hooks/test_check_roborev_open.py`.

Constraints:

- Scope to commits being pushed (git pre-push stdin ref lines, fallback
  upstream..HEAD / origin/main..HEAD), so existing open reviews on old main
  commits do not block unrelated pushes.
- Query `--limit 0 --all-branches`; use the destination remote (argv[1],
  branch remote, else origin) and fall back to full reachable history when the
  destination is a URL/unknown remote.
- Presence gate only; a daemon that is down must not block a push
  (`roborev-flush` rule).

Related: DOT-340, DOT-339, DOT-481. PR #241 (open).
Decision record 2026-12-18: approved retro item 1.

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 scripts/check_roborev_open.py exists and is wired as a prek pre-push hook.
- [x] #2 Tests cover fail/pass scoping, pending wait, ref-line range handling, destination remote, fallback, refusal, and fail-open cases (18 tests).
- [x] #3 AGENTS.md carries the roborev job show/comment/close loop.
- [x] #4 PR #241 is merged with CI green and its roborev reviews closed.
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->

<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Merged as PR #241 (`776855338`) on 2026-12-23, CI green. Script `scripts/check_roborev_open.py` + prek hook `roborev-open-reviews` at pre-push; AGENTS "Answer the roborev reviews" paragraph added. 18 tests passed; five roborev review iterations (1158–1172) on the gate itself were addressed; final pass review 1188 closed.

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done
<!-- DOD:BEGIN -->
<!-- DOD:END -->
