---
id: DOT-512
title: Make the main-commit guard configurable and reorient its block message
status: To Do
created_date: 2026-12-27 21:43
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Deferred from DOT-490 (Implementation Notes, maintainer direction 2026-12-21, surfaced by roborev review 1572): the main-commit guard's surface should be configurable with a recommended utility or command, and its block message should reorient agents to the documented instructions.

Ship:

- The agent marker list, allowlist path, and approval variable become named knobs rather than constants, with recommended defaults documented next to the knobs.
- The block message cites the documented instructions (AGENTS.md § Everything is branched, docs/WORKTREES.md) in addition to the copyable worktree route command.

Constraints:

- Policy surface: PR with human review, no self-merge; extends scripts/check_main_commit.py, the prek wiring, and its pytest suite.
- Defaults keep today's enforcement exactly when no configuration is present — the change is shape, not loosening.
- New or changed tests carry Mutation:/Failing-test: evidence per spec.md § Verification.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 the marker list, allowlist path, and approval variable are named knobs with recommended defaults documented beside them, and with no configuration present today's enforcement is byte-for-byte unchanged — asserted by a test that runs the guard unconfigured
- [ ] #2 the block message cites AGENTS.md § Everything is branched and docs/WORKTREES.md while keeping the copyable worktree route command
- [ ] #3 the changed test was seen to fail against a deliberately broken copy (a loosened default with no configuration), with Mutation: and Failing-test: trailers on the commit
- [ ] #4 the change lands as a PR with human review; no self-merge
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
