---
id: DOT-434
title: Track branch-sync stale-head verification from the template (APT-59)
status: To Do
created_date: 2026-12-17 04:24
updated_date: 2026-12-17 05:25
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: the branch-sync workflow merged main into PR #203's branch with `github.token` on 2026-12-12, producing head `256ddc6da` whose synchronize run sat in approval-required state with no job executed (run `48994547750`, created 15:57:36Z, concluded failure at merge 01:56:31Z); the PR's green check belonged to the superseded commit `12441547b`. The duplicate DOT-406 the sync carried into the branch merged with it, and `tests/backlog` went red on main (`Duplicate task id DOT-406`) until `759388ffa` renumbered it to DOT-418.

The fix is owned by `bengineerdavis/agentic-project-template` in APT-59. This record carries the dotfiles evidence and the pointer.

Ship:

- A dotfiles record of the 2026-12-12 stale-head defect, with its commit evidence and APT-59 as owner.
- Adoption in dotfiles of the template fix when APT-59 merges: `.github/workflows/branch-sync.yml` and `scripts/sync-pr-branches.py` match the stamped version.

Constraints:

- Both branch-sync files are managed by agentic-project-template; a local stopgap was patched in PR #217 under author direction 2026-12-17, and APT-59 replaces it.
- PR #203 merged on 2026-12-12; leave it and DOT-418 untouched.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The record names APT-59 as owner and carries the commit evidence (256ddc6da, 12441547b, 759388ffa).
- [ ] #2 Once APT-59 merges, the two branch-sync files in dotfiles match the template's stamped version.
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->
Local stopgap, author direction 2026-12-17: PR #217 (branch `dot-434-sync-verify`, commit `3990bdee`). `scripts/sync-pr-branches.py` waits for the updated head after `update-branch` and dispatches `tests.yml` via `workflow_dispatch` with `inputs.base`; `tests.yml` accepts `workflow_dispatch`; `branch-sync.yml` gains `actions: write`. Both workflow files stay template-managed; APT-59 supersedes this patch when it ships.
Live check after merge `c74f876af` (2026-12-17): the first patched sync run dispatched Tests for 9 behind PRs; #216's dispatched run completed success on its updated head `41b7dc8e`. Observation for APT-59: the workflow_dispatch check run executes but does not populate the PR `statusCheckRollup` (gh pr checks still reports none on #216, #209, #208, #207), so the head is verified but the PR check list stays empty.
<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done
<!-- DOD:BEGIN -->
<!-- DOD:END -->
