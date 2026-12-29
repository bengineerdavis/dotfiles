---
id: DOT-527
title: Make the main-commit-guard tests independent of init.defaultBranch
status: To Do
created_date: 2026-12-28 04:03
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: The main-commit guard's tests landed on main (tests/check_main_commit/),
and their conftest already initializes every git fixture with
`--initial-branch main` — added by efebb3e4e, whose commit also records the
master-default false-green mutation (roborev review 1361, job 1433,
2026-12-25). What remains open is deliberate regression coverage: nothing
forces a host whose init.defaultBranch is master through the merge scenario,
where the branch-switching block does nothing and
test_merge_detected_in_nonascii_gitdir_under_ascii_locale exits on
current_branch_ref() != MAIN_REF before is_merge() runs — so removing the
flag would pass CI on a master-default host while the non-ASCII gitdir
decoding goes unexercised.

Ship:

- a fixture-level `init.defaultBranch=master` case proving the guard test
  exercises is_merge() and the non-ASCII gitdir handling under that host
  default

Constraints:

- The changed test must be seen to fail against a deliberately broken copy;
  Mutation: and Failing-test: trailers on the test commit (spec.md §
  Verification)
- Finding source: roborev review 1361 (job 1433) on dot-488-main-commit-guard;
  the reviewed content is on main, so the fix is follow-forward, not a
  reopening of the merged PR
- Premise corrected per roborev review 1711: the `--initial-branch main`
  fixture flag is already present (efebb3e4e); this task covers only the
  master-default regression case

Routed by the maintainer 2026-12-28: the landed review's finding queues here
rather than reopening the merged branch.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 a fixture-level init.defaultBranch=master case runs the merge-detected scenario through is_merge() and the non-ASCII gitdir handling instead of exiting on the branch-ref mismatch (the `--initial-branch main` fixture flag itself is already landed by efebb3e4e and is not this task's work)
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
