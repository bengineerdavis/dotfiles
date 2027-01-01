---
id: DOT-546
title: 'Gate: a branch''s range review must not block main via its base commit'
status: To Do
created_date: 2027-01-01 18:31
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The dependency-review pre-push gate (scripts/check_roborev_open.py) matches job refs by SHA-prefix against the pushed set. A branch's range review has a ref like 'base..tip'; the base endpoint IS a pushed main commit, so the job blocks every main push even though the commits it reviews live only on the branch — observed live on 2026-12-31/2027-01-01 with backlog-DOT-532's range reviews (base 34f7d66dd) and topic-orca's (base dedbbb4b5), each holding pushes until their loops closed them.

Fix: for a range ref (contains '..'), resolve the reviewed commit set via git rev-list base..tip and block only when that set intersects the pushed set. Non-range refs keep the existing token matching. If a range cannot be resolved, fall back to the current prefix matching (fail-closed for data problems; the roborev-flush fail-open rule covers daemon unavailability only).

Ship:

- range-aware matching in the gate with the resolution fallback
- tests in tests/hooks/test_check_roborev_open.py covering: all-unpushed range → green; range containing a pushed commit → still red; base-pushed-tip-unpushed → green

Constraints:

- guard code: PR with human review, no self-merge
- red-first: the new cases must fail against current code, recorded as Failing-test evidence; Mutation: fix reverted → suite red
- roborev-flush rule (fail-open on daemon-down) unchanged
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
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
