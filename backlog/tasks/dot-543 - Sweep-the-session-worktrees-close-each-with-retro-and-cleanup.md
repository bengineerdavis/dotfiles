---
id: DOT-543
title: 'Sweep the session worktrees: close each with retro and cleanup'
status: To Do
created_date: 2027-01-01 05:36
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Inventory of repo worktrees as of 2026-12-31, recorded so each closes with a retro and a cleanup step. Owners and statuses verified against backlog task states on this date.

This session's (DOT410-SEMANTIC-CLOSEOUT-RETRO chain):

- .worktrees/dot-410-semantic-closeout-retro / branch dot-486-guard-callers: WORK MERGED — DOT-486 Done, landed to main as 795d049b (pickup recorded in the task), retro DOT-516 Done. Action: remove worktree, git branch -d dot-486-guard-callers after the push carrying the merge lands; origin/dot-486-guard-callers deletion is author-tier (ls-remote first, hand the maintainer the command).
- .worktrees/dot-410-version / branch dot-410-preflight: the update.sh fail-fast pre-flight re-land, never pushed, current with main (+1). THREAD-410's last live step — push, PR, merge, then remove worktree + branch and retire .scratch/THREAD-410-handoff.md.
- .worktrees/dot-510-age-pq: removed 2026-12-29 (superseded by merged PR #252).
- Branch dot-493-scan-parse, worktrees dot-488-main-commit-guard and retro-dot410-closeout: already cleaned (merged or zero-unique, verified at removal).

Other sessions' — listed for the sweep, do not touch without their owner:

- backlog-DOT-532: active loop right now, open range review 1983.
- backlog-DOT-529: claimed (claim 99870d344 push-pending, rides the next main push).
- dot-516-steering-lines: merged as 4473a7dcc, DOT-516 Done — deletable by its owner.
- dot-518-ci-galaxy-free: PR #254 merged — deletable by its owner.
- dot-503-hermetic-herdr: PR #251 closed as superseded, DOT-503 claim released — deletable by its owner.
- topic-orca: DOT-535 To Do (the landing task) — stays until merged.
- backlog-DOT-531, backlog-DOT-317, backlog-DOT-431, backlog-completed-moves, dot-505-roborev-push-gates, dot-519-upgrade-contract: tied to open tasks — stay.
- retro-* batch (retro-pr203, retro-followups, retro-batch3, retro-ci-head-evidence): open PRs #240/#239/#227/#226 — maintainer review pending.
- roborev-fixes, claude-harness-bash (detached HEADs) and the lore-* set: older strays, not this session's — sweep opportunistically after owner check.

Ship:

- the DOT-486 worktree and local branch are gone once the push carrying 795d049b lands, with the remote-deletion command handed to the author
- every remaining worktree is either owned by an active claim, tied to an open task/PR, or removed by a sweep pass that verified its branch is merged (git branch --merged / git cherry) before deletion

Constraints:

- never delete a worktree or branch another session holds; check leases and open reviews first
- remote branch deletions stay author-tier: verify with ls-remote, hand the exact command
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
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
