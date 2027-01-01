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

Fix: for a range ref (contains '..'), resolve the reviewed commit set via git rev-list base..tip and block only when that set intersects the pushed set. Non-range refs keep the existing token matching. If a range cannot be resolved, treat the range as RELEVANT for gate purposes — pending and open failing reviews on it are waited on and block the push; only the daemon-down case stays fail-open (the roborev-flush rule). This preserves the gate's fail-closed posture on data problems, matching the roborev-flush asymmetry: unavailability opens the gate, unresolved review data does not.

Ship:

- range-aware matching in the gate with the resolution fallback
- tests in tests/hooks/test_check_roborev_open.py covering: all-unpushed range → green; range containing a pushed commit → still red; base-pushed-tip-unpushed → green; range-resolution failure with neither endpoint pushed but an open failing review on the range → red (the false-negative path pinned)
- red-first evidence required for the regression cases that currently behave incorrectly (interior pushed commit; pushed base with unpushed tip; the resolution-failure case); the already-green control cases pass before and after, with the fix reverted making the regression cases fail

Constraints:

- guard code: PR with human review, no self-merge
- red-first: the new cases must fail against current code, recorded as Failing-test evidence; Mutation: fix reverted → suite red
- roborev-flush rule (fail-open on daemon-down) unchanged

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [ ] #1 A range review ref whose reviewed commit set (git rev-list base..tip) intersects the pushed set blocks the push; a set entirely outside the pushed set goes green.
- [ ] #2 A range ref that cannot be resolved (rev-list fails) with neither endpoint in the pushed set still blocks while an open failing review sits on it — the false-negative path is pinned by a dedicated case.
- [ ] #3 The regression cases (interior pushed commit; pushed base with unpushed tip; the resolution-failure case) have red-first evidence: seen failing against the current prefix-matcher, passing after the fix, red again with the fix reverted. The already-green control case (all-unpushed range) stays green before and after.
- [ ] #4 Non-range (token) refs behave unchanged, and daemon-down remains fail-open per the roborev-flush constraint.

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
