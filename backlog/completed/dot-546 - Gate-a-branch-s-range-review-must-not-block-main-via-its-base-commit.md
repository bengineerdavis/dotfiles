---
id: DOT-546
title: 'Gate: a branch''s range review must not block main via its base commit'
status: Done
created_date: 2027-01-01 18:31
updated_date: 2027-01-01 22:21
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

The dependency-review pre-push gate (scripts/check_roborev_open.py) matches job refs by SHA-prefix against the pushed set. A branch's range review has a ref like 'base..tip'; the base endpoint IS a pushed main commit, so the job blocks every main push even though the commits it reviews live only on the branch — observed live on 2026-12-31/2027-01-01 with backlog-DOT-532's range reviews (base 34f7d66dd) and topic-orca's (base dedbbb4b5), each holding pushes until their loops closed them.

Fix: for a range ref (contains '..'), resolve the reviewed commit set via git rev-list base..tip and block only when that set intersects the pushed set. Non-range refs keep the existing token matching. If a range cannot be resolved, fall back to the current prefix matching (fail-closed for data problems; the roborev-flush fail-open rule covers daemon unavailability only). Ruling note: the fail-closed-on-unresolvable alternative stays flagged in the Final Summary for the author — the merged PR #260 shipped the prefix fallback.

Ship:

- range-aware matching in the gate with the resolution fallback
- tests in tests/hooks/test_check_roborev_open.py covering: all-unpushed range → green; range containing a pushed commit → still red; base-pushed-tip-unpushed → green (test_range_review_base_pushed_tip_unpushed_does_not_block); and the separate unresolvable-range case — unknown base with a gc-pruned tip → green (test_pruned_tip_range_with_unknown_base_stays_green). These are distinct shipped behaviors and distinct tests
- red-first evidence required for the regression case that behaved incorrectly (the range review blocking main via its pushed base endpoint); the already-green control cases pass before and after, with the fix reverted making the regression case fail

Constraints:

- guard code: PR with human review, no self-merge
- red-first: the new cases must fail against current code, recorded as Failing-test evidence; Mutation: fix reverted → suite red
- roborev-flush rule (fail-open on daemon-down) unchanged

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [x] #1 A range review ref whose covered commit set (git rev-list base..tip) intersects the pushed set blocks the push; a set entirely outside the pushed set goes green.
- [x] #2 An unresolvable range (rev-list fails, e.g. a pruned tip) falls back to prefix matching — fail-closed for data problems — with the unknown-base pruned-tip green pin asserted by test_pruned_tip_range_with_unknown_base_stays_green, and the distinct base-pushed/tip-unpushed green case pinned by test_range_review_base_pushed_tip_unpushed_does_not_block. The fail-closed-on-unresolvable alternative stays flagged for the author in the Final Summary.
- [x] #3 Red-first evidence for the regression case that behaved incorrectly (the range review blocking main via its pushed base endpoint), with the fix reverted making it fail again; the green control cases stay green before and after.
- [x] #4 Non-range (token) refs behave unchanged, and daemon-down remains fail-open per the roborev-flush constraint.

<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->

<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

Landed 2027-01-01 via PR #260 (merge f6cda4570, branch tip be1cd418e rebased onto main). Range-aware matching with prefix-fallback for unresolvable ranges; roborev PR-head reviews 2176/2180 verdict P; red-first evidence plus three caught mutations (boundary match, dropped empty-tree case, unresolvable-range→block); full suite 2 failed / 2019 passed — the known tests/docs baseline pair only; CI verified against the exact head via scripts/check-pr-head-ci.py. One ruling flagged for the author: unresolvable ranges (pruned tips) fall back to prefix matching per this task's committed spec — review 2161/2166 wanted fail-closed blocking there; the green pin test_pruned_tip_range_with_unknown_base_stays_green is the one-line flip if coverage is preferred over availability. Implemented by the closeout-orchestrator session's subagent in worktree ses_d2d796adbffeQWZOvCS4nme0mi_sub_gate-range (reaped post-merge).

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done

<!-- DOD:BEGIN -->

<!-- DOD:END -->
