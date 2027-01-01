---
id: DOT-536
title: 'Retro: capture findings from the 2026-12-28 review-sweep and closeout session'
status: Done
created_date: 2026-12-30 06:13
updated_date: 2027-01-01 05:39
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

Why: The 2026-12-28 session closed the galaxy-outage day (DOT-518 via
PR #254, DOT-503/PR #251 superseded, DOT-508 routed and self-resolved via
PR #256) and swept the outstanding roborev reviews; five findings from that
sweep belong in steering.

Ship:

- AGENTS.md § Answer the roborev reviews: handoff notes attribute commits to
  specific findings, never to shared "areas" — a note saying commits "name
  both fixes" let a High review look in-flight when the tip still refreshed
  the apt cache before retiring the legacy source (roborev 1826, confirmed
  against the cited tip)
- same section: `roborev job wait --job <id>` is the designed listener for
  pending reviews; no polling loop needed (measured waiting out 1825/1826)
- same section: the daemon watcher can miss a commit entirely — enqueue with
  `roborev review <sha>` (recorded the job id) instead of waiting for a
  review that was never queued (measured on cec7ffbc/8ad29a89)
- AGENTS.md § Applying is main-only: before any post-sync apply, read the
  second column of `chezmoi status` as what apply will DO — an `MM` target
  means the deployed file drifted AND apply would overwrite it; inventory
  fold-or-discard per target first (measured 2026-12-28 during the
  DOT-510/518 queue-sync pushes: mise config.toml + .gitconfig)
- backlog queue prose or AGENTS.md: re-cutting a fix another session's
  stream already landed wastes a lane — PR #251 closed byte-identical to
  main after a parallel session shipped the same content; coordinate before
  re-cutting (DOT-503's supersession record)

Constraints:

- governance-doc lines are branched, PR'd, human-reviewed; queue-prose lines
  go straight to main per the carve-out
- single source of truth: no restating of sections that already cover the
  topic; the notes only add measured behaviour
- each note carries its measurement date or review id so the claim is
  greppable

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [x] #1 the route-note attribution one-liner is in AGENTS.md § Answer the roborev reviews with the roborev-1826 citation
- [x] #2 the roborev job-wait listener one-liner is in AGENTS.md § Answer the roborev reviews with the 1825/1826 measurement
- [x] #3 the manual roborev review enqueue one-liner is in AGENTS.md § Answer the roborev reviews with the cec7ffbc/8ad29a89 measurement
- [x] #4 the MM-column clobber rule one-liner is in AGENTS.md § Applying is main-only with the mise/gitconfig example cited with its measurement date (2026-12-28)
- [x] #5 the coordinate-before-recutting note is recorded in queue prose or AGENTS.md with the PR #251 supersession citation
- [x] #6 each landed line names exactly one source of truth location and adds no restatement of an existing section

<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->
Landed 2026-12-31 on agent/closeout-retro-20261231, commit 2554efbf (plus
the roborev-form qualification from review 1900 in dd786932): five one-liners
plus the cwd-relative chezmoi target lesson (measured 2026-12-31 — bare
`dotfiles` from the shared checkout failed "not managed"; absolute
`~/dotfiles` is the form). Each line carries its review id or measurement
date. Merge to main pending the maintainer's go.
<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done

<!-- DOD:BEGIN -->

<!-- DOD:END -->
