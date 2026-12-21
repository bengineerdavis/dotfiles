---
id: DOT-453
title: Run a guarded, scoped chezmoi apply from run-role.sh and update.sh
status: To Do
created_date: 2026-12-18 03:31
dependencies:
- DOT-432
- DOT-451
- DOT-452
- DOT-447
priority: high
updated_date: 2026-12-21 02:49
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
decision-9: a topic state change converges its chezmoi files at once, through one apply step shared by `run-role.sh` and `update.sh`.

Ship:

- the scoped apply on the topic's `topic_chezmoi:` paths plus every host its `contribs/` feed, with `--parent-dirs`
- guards: main only (exit 2), apply lease for agents (exit 2), `czd` diff printed first, locally edited files skipped with the finish command (exit 3)
- step order: remove runs state, playbook, apply; install runs state, apply, playbook; a refused apply never rolls back state
- the playbook writes the topics it removed to a state file, and `update.sh` applies their paths
- AGENTS.md § Applying is main-only and `docs/TOPICS.md` name this apply path

Constraints:

- the playbook never calls chezmoi
- waits on DOT-432 (render `plugins` so `plugin add` leaves the rendered file byte-identical) and DOT-447 (settled path): a `plugin add` that edits the rendered file would make every run exit 3
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 run-role.sh and update.sh share one scoped apply step
- [ ] #2 Each guard is tested, refusing with the stated exit code, and was seen to fail
- [ ] #3 The step order per action matches decision-9 and is tested
- [ ] #4 AGENTS.md and docs/TOPICS.md name the new apply path
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->

<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done
<!-- DOD:BEGIN -->
<!-- DOD:END -->
