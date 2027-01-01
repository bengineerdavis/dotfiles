---
id: DOT-516
title: Steering-file one-liners from the 2026-12-27 session retro
status: Done
created_date: 2026-12-27 21:51
updated_date: 2026-12-30 06:54
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Three small session-bought gotchas from 2026-12-27 belong as one-line
steering notes; each is a single source of truth line, too small for its own
task.

Ship:

- AGENTS.md § Working alongside other sessions command block: `git commit -o
  <path>` pathspec-fails on an untracked file — `git add <path>` first
- same block: `git checkout -- <path>` restores the STAGED content — after
  staging work-in-progress, re-add before any restore, or the post-staging
  fixes are silently discarded (hit twice on 2026-12-27, once nearly losing
  review fixes)
- the roborev job-comment quirk: the numeric positional form
  (`roborev job comment 1547 "msg"`) fails with "commit not found"; the
  `--job <id> -m "..."` form works — noted where tool-surface notes live

Constraints:

- governance docs are branched, PR'd, human-reviewed; one line each
- single source of truth: no restating of sections that already cover the
  topic; the notes only add the measured behaviour
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 AGENTS.md § Working alongside other sessions carries the two one-line git notes (commit -o pathspec on untracked files; checkout -- reverting to staged content after a mid-flight add)
- [ ] #2 the roborev job-comment numeric positional form is noted where tool notes live, with the working --job flag form named
- [ ] #3 each note is one line, sourced once, with no duplication of existing sections
<!-- AC:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Landed 2026-12-29: the three one-liners in AGENTS.md via 4473a7dc (agent/dot-516-steering-lines at 7b729fad) — git add first for -o pathspecs, checkout -- restores staged content, roborev job comment --job <id> -m form with the positional-form failure noted. Docs gates on merged main: skillet validate exit 0; tests/docs 2 failed / 28 passed, both the known baseline pair.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->

<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done
<!-- DOD:BEGIN -->
<!-- DOD:END -->
