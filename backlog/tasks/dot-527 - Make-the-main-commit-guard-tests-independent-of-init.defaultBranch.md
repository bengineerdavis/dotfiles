---
id: DOT-527
title: Make the main-commit-guard tests independent of init.defaultBranch
status: To Do
created_date: 2026-12-28 04:03
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: The main-commit guard's tests landed on main
(tests/check_main_commit/), but the conftest initializes its separate-git-dir
fixture without `--initial-branch main`. On a host whose init.defaultBranch is
master, HEAD starts on master, the scenario's branch-switching block does
nothing, and test_merge_detected_in_nonascii_gitdir_under_ascii_locale exits
on current_branch_ref() != MAIN_REF before is_merge() runs — the test passes
without exercising the non-ASCII gitdir handling it exists to cover, so a
regression in that decoding stays green (roborev review 1361, job 1433,
2026-12-25).

Ship:

- tests/check_main_commit/conftest.py initializes its git fixtures with
  `--initial-branch main` (matching the non-separate-git-dir init path), so
  the scenario's branch switching is real under any host default
- a fixture-level `init.defaultBranch=master` case proves the guard test
  exercises is_merge() and the non-ASCII gitdir handling under that default

Constraints:

- The changed test must be seen to fail against a deliberately broken copy;
  Mutation: and Failing-test: trailers on the test commit (spec.md §
  Verification)
- Finding source: roborev review 1361 (job 1433) on dot-488-main-commit-guard;
  the reviewed content is on main, so the fix is follow-forward, not a
  reopening of the merged PR

Routed by the maintainer 2026-12-28: the landed review's finding queues here
rather than reopening the merged branch.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 tests/check_main_commit/conftest.py initializes every git fixture with `--initial-branch main`, and a master-default case runs the merge-detected scenario through is_merge() and the non-ASCII gitdir handling instead of exiting on the branch-ref mismatch
- [ ] #2 the changed test was seen to fail against a deliberately broken copy; Mutation: and Failing-test: trailers are on the test commit (git interpret-trailers)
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
