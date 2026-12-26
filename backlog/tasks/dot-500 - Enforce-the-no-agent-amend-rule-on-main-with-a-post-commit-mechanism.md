---
id: DOT-500
title: Enforce the no-agent-amend rule on main with a post-commit mechanism
status: To Do
created_date: 2026-12-25 05:37
dependencies:
- DOT-490
updated_date: 2026-12-25 16:52
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The main-commit guard (DOT-490) blocks no-diff amends through its empty-delta rule, but a pre-commit hook cannot distinguish `git commit --amend` from a normal commit: probed 2026-12-24, no GIT_REFLOG_ACTION or amend marker reaches the pre-commit hook's environment. An allowlisted-delta amend therefore replaces the main tip with a new SHA without review; the rewritten tip's content stays bounded to allowlisted paths layered over the previous tip, but the history rewrite itself is unreviewed.

Ship:

- A chosen and recorded detection/enforcement mechanism: post-commit reflog detection with automatic revert-and-report, or another surface if one is found, with the probe evidence for and against each candidate.
- Enforcement wired to the main-commit guard's agent-marker and MAIN_COMMIT_APPROVED exemptions, with surface-and-override behavior: a triggering amend is undone and loudly reported, never silently passed or silently absorbed.
- Behavioral tests: an agent amend on main is detected and undone; a human or approved amend passes through untouched.

Constraints:

- An automatic revert of a main commit is destructive-adjacent: the mechanism must never eat legitimate work — verify-before-undo with the pre-amend SHA recorded, and a visible report naming what was undone and why (AC #4 is this invariant's test).
- Reuse existing surfaces (the guard script, Worktrunk/prek hooks); no second scheduler or daemon.
- If no safe detection surface exists, record the decision to enforce by policy instruction instead, with the residual risk named.
- Implementation stacks on `dot-488-main-commit-guard` (the guard's script, markers, approval exemption, and tests exist only there) until DOT-490 merges, then rebases onto main. Dependency declared 2026-12-25 (roborev 1411) so the queue does not dispatch this task against a main that lacks the guard.

Found by roborev review 1372 during DOT-490's push gates on 2026-12-24; the pre-commit env probe is the task's starting evidence.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A detection surface is chosen and recorded, with probe evidence for and against each candidate (pre-commit env markers probed 2026-12-24: none reach the hook)
- [ ] #2 Agent amends on main are enforced — blocked, undone with a visible report, or approved-only — reusing the guard's marker and approval exemptions, with surface-and-override behavior (never silently passed or blocked) and tests proving the enforcement fires
- [ ] #3 The chosen mechanism's concrete pytest suite is green — recorded in this task when the mechanism is chosen (e.g. `uv run --frozen pytest tests/check_main_commit -q` if the guard is extended) — and the enforcement's tests have been seen to fail against a deliberately broken copy
- [ ] #4 The data-safety invariant is proven behaviorally: an unapproved agent amend performed with unrelated pre-existing index, working-tree, and untracked changes present is undone restoring the pre-amend commit **without losing any of those changes**, with the required report emitted — mutation-tested (roborev 1411: a hard reset could otherwise pass every other test while deleting that work)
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
