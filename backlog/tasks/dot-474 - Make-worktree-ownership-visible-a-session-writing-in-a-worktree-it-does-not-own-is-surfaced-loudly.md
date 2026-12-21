---
id: DOT-474
title: 'Make worktree ownership visible: a session writing in a worktree it does not
  own is surfaced loudly'
status: To Do
created_date: 2026-12-21 02:18
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Measured across 2026-12-16 to 2026-12-18 on worktree dot-410-version: a second session left unstaged edits in a worktree named for another task (tools/skill-trust edits and an extension of the owning session test file, later discarded), AGENTS.md churn appeared repeatedly, and prek stash/restore interleaved with the owner commits to produce duplicate-row residue and a lost table row. The one-session-one-worktree-one-writer rule (AGENTS.md) is documented but nothing detects a violation at the moment it happens — the owner found out mid-push-gate, hours later, from test failures that read as their own.

Ship:

- A check that surfaces a write into a worktree by a session that does not own it: the worktree name encodes its owner/task (docs/WORKTREES.md contract), so the check compares the acting session or commit author against the worktree owning task and fails loudly with both names.
- A decision on where the check lives: prek hook, worktrunk behavior (DOT-434 tool), or the topic CLI — measured against the existing worktree-visibility gaps (DOT-307, DOT-386, DOT-362) rather than beside them.

Constraints:

- Surface-and-override, never a silent pass or a silent block (AGENTS.md build-ladder contract for determinant functions).
- The merge-shepherd worktree convention (branch_merge_N) is legitimate use, not a violation; the check must distinguish it.
- Not a build-by-default: record rejected placements with reasons.

Decision pending (owner: author, raised 2026-12-20 in session):

- (a) Fold into worktrunk or the topical CLI when they land — the standing rule: enforcement functions land with the tool, or the author decides otherwise.
- (b) Deliberate exception: a thin prek hook in this repo now, accepting the config-with-embedded-logic trade.
- (c) Park until DOT-434 lands a worktree-managing tool, then decide with it in hand.
- Safe default if untouched: (c) park. The incident record above survives whichever way the decision goes.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A write into a worktree by a non-owning session is reported at or before commit time, naming both the worktree owner and the intruding session
- [ ] #2 Merge-shepherd worktrees and documented automation (branch-sync adapter) do not trip the check
- [ ] #3 The placement decision is recorded with rejected options and reasons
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
