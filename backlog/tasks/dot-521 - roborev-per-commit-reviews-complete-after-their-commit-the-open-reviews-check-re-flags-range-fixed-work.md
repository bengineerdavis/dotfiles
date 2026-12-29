---
id: DOT-521
title: roborev per-commit reviews complete after their commit; the open-reviews check re-flags range-fixed work
status: To Do
created_date: 2026-12-28 00:45
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

Observed four times on 2026-12-27 (DOT-510's push gate): a commit's quick
review passes at commit time, but the full per-commit review completes
afterwards — and its findings are fixed by a later commit in the same push
range. The pre-push open-reviews check (scripts/check_roborev_open.py) then
fails the push on the stale open review anyway: it cannot see that the same
range already carries the fix. Each cycle cost a manual comment-close on a
review whose content was already fixed.

Ship:

- the staleness resolved one of two ways, chosen at implementation: the
  check (or the review workflow) proves the finding no longer applies to
  the final push head — evidence being an identified fresh review of that
  head plus a recorded disposition, never mere path overlap with a later
  same-file commit — and then auto-resolves the stale review; or the
  check's current answer is documented and the comment-close step becomes
  the named, required procedure. A later same-file edit that leaves the
  finding intact must keep blocking the push; only findings proven fixed
  on the push head resolve, with their fixing commit recorded
- the chosen behaviour is recorded beside scripts/check_roborev_open.py

Constraints:

- a review close must always record WHAT changed (the existing
  comment-close contract stands); automation may draft the comment, not
  invent the disposition
- no review is closed without a disposition — fail loud, not silent
- evidence: the four observed cycles, each with a close comment naming the
  fixing commit

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [ ] #1 the loop mechanism is recorded: a commit-time review completing after the commit means a later range commit can fix its findings, yet the pre-push open-reviews check still fails the push on the stale open review — observed four times on 2026-12-27 (jobs 1583/1590/1598/1599)
- [ ] #2 the check (scripts/check_roborev_open.py) or the review workflow resolves the staleness only on real evidence: automatic resolution requires an identified fresh review of the final push head showing the finding no longer applies, plus a recorded disposition and the fixing commit; a later same-file edit that leaves the finding intact is explicitly verified to keep blocking the push; or the check's answer is documented and the manual close-and-comment step is named as required
- [ ] #3 the chosen fix is seen against the observed loop once, with the before/after recorded in the task's Final Summary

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
