---
id: DOT-404
title: Measure a rename by the size of the file it moves, not by zero lines
status: Done
created_date: 2026-11-25 04:50
orchestration:
  status_key: inprogress
  lease_owner: opencode
  lease_expires_at: '2026-12-09T18:41:30.339354Z'
  version: 1
updated_date: 2026-12-21 02:28
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`scripts/check_commit_proportionality.py` computes a change's size with
`git diff --cached --numstat` and sums added plus removed lines. A pure
rename reports `0 0` for both, so a rename of a large file measures as a
zero-line change and gets the 30-word mechanical-edit budget.

Measured 2026-11-24: a 13-file topic of 607 lines, moved wholesale with
`git mv`, budgeted 30 words and rejected a 97-word message that was well
under the real 210-word budget. The documented `Proportionality:` escape
carried both commits; the escape should not be the normal path for a move.

The existing suite has a `scope: rename a variable` case at
`tests/commit_proportionality/test_proportionality.py:91`, but it passes
`changed_lines=2` by hand — it tests the budget maths, never `staged_lines()`
against a real rename. The unit is covered; the seam that broke is not.

Ship:

- `staged_lines()` counts a rename's moved file by its size, so a move is
  budgeted like the change it is.
- A test that stages a real `git mv` in a throwaway repository and asserts
  the measured size, rather than passing a number in.
- A regression case for the mixed shape: one rename plus one edited file.

Constraints:

- Do not change the budget curve; only what a rename contributes to the line
  count.
- Do not weaken the escape hatch.
- Prove the test fails by reverting `staged_lines()` to the `--numstat` sum.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `staged_lines()` counts a renamed file by its size rather than contributing zero
- [x] #2 A test stages a real `git mv` in a throwaway repository and asserts the measured line count, rather than passing a number in
- [x] #3 A mixed case is covered: one rename plus one edited file budgets as the sum of both
- [x] #4 The budget curve and the `Proportionality:` escape are unchanged
- [x] #5 The test was seen to fail against the current `--numstat` implementation, with the mutation recorded in a `Mutation:` trailer
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->
2026-12-21 follow-up: the merge of PR #208 left duplicate identical definitions of _staged_numstat and _lines_in_index in scripts/check_commit_proportionality.py on main. Queued as DOT-480; this task's acceptance criteria are met but the duplicate cleanup remains there.
<!-- SECTION:IMPLEMENTATION_NOTES:END -->
## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done
<!-- DOD:BEGIN -->
<!-- DOD:END -->

## Run History
<!-- SECTION:RUN_HISTORY:BEGIN -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-834f4710a9a740bcac1e4ad7c03753c3
type: claim_task
actor: opencode
timestamp: '2026-12-09T16:41:30.339412Z'
result: succeeded
task_id: DOT-404
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '7200'
```
measure renames by file size
<!-- RUN_HISTORY_ENTRY:END -->
<!-- SECTION:RUN_HISTORY:END -->
