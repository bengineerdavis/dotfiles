---
id: DOT-473
title: 'Make task-id collisions self-healing: renumber command, auto-resolve, and
  hooks that evaluate the index tree'
status: To Do
created_date: 2026-12-19 18:06
labels:
- backlog
- tooling
priority: high
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Measured 2026-12-18/19: two machines allocated the same task ids in one window - DOT-443 and DOT-444 each created on both sides, then 457/458/459 collided the same way while the first collision was being resolved. The merge put duplicates into committed history, and the queue-integrity pre-commit hook then became unpassable: prek evaluates hooks against HEAD (the pre-hook index tree is saved - visible in the prek patch header - but hooks run against HEAD), so every commit by any session failed until a single documented --no-verify commit (8b0a1fdd) broke the deadlock with the collision fix. The resolution batch moved the local side of each collision to a free band (470-472).

Ship:

- An upstream backlog-md-py change: `task renumber <file> NEW_ID` implemented, and duplicate-id detection auto-renumbering the local unpushed side with a run-history record - the edge case then auto-resolves instead of deadlocking.
- An upstream prek issue: hooks should evaluate the saved index tree, not HEAD.
- The interim documentation: the deadlock signature (hook fails while doctor is clean; patch header names the index tree) and the escape (worktree or --no-verify with the substance proven green first).

Constraints:

- backlog-py and prek are external dependencies: fixes land upstream per the build ladder; this task files and tracks, it does not patch locally.
- Related: DOT-429 (lease supersession, same upstream), DOT-445 (push claim commits promptly - the allocation race these collisions came from), DOT-430 (the MCP daemon failure that pushes sessions onto local CLI allocation).

Author directed 2026-12-19: both the escape and the auto-resolve, after the deadlock was presented with evidence.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Upstream backlog-md-py gains `task renumber <file> NEW_ID` (doctor already recommends it) and duplicate-id detection auto-renumbers the local unpushed side, recording the renumber in run history.
- [ ] #2 An upstream prek issue documents, with the measured case, that the pre-commit stash dance evaluates hooks against HEAD instead of the index tree it already saves, so a HEAD-state violation deadlocks every commit.
- [ ] #3 The deadlock signature and escape are documented where queue tooling is documented, and stay there until upstream lands.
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
