---
id: DOT-534
title: Guard mutation-testing against the stale-index checkout trap
status: To Do
created_date: 2026-12-29 00:05
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Three times this session (2026-12-15 to 12-20), git checkout -- <file> during mutation batches restored a stale index and silently destroyed uncommitted fixes — each caught by render tests before push, but the trap is invisible while it happens and recurs on every session that mutates uncommitted work. The mechanism: mutations edit working-tree files whose fixes are uncommitted; checkout restores from the index, and an index older than the worktree destroys the newer edits without a word.

Ship:

- a deterministic gate for mutation batches: the tree must be clean, or every mutation base committed, before the first mutation runs — refusing with the dirty paths named
- docs/TESTING.md harness-traps gains the operator trap: checkout restores from the index, and an index older than the worktree destroys newer work silently

Constraints:

- must not slow the red-green loop materially — one tree check per batch, not per mutation
- fail loud with the paths; no auto-stash, which was the destruction path in the unrelated pull, not a fix here
- a run-time gate (check script or documented mechanized step), not a git hook blocking every checkout

The three incidents each turned a would-be silent loss into a caught regression — the render tests caught every one — so the discipline works; this task mechanizes it.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 a mutation batch attempted while a mutation-target file has uncommitted changes is refused, naming the path
- [ ] #2 a clean tree runs the batch unchanged
- [ ] #3 docs/TESTING.md harness-traps documents the checkout-restores-from-index trap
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
