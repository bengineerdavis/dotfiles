---
id: DOT-552
title: Make the pre-push branch review incremental (delta since the last pass)
status: To Do
created_date: 2027-01-02 06:49
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

Measured across the DOT-509 session (2027-01-01/02): six sequential push attempts each triggered a whole-branch roborev review (4-9 min each) plus a fix-and-mutate cycle — roughly an hour of gating, and every round re-reviewed commits an earlier round had already passed. The loop found real defects each round (the rotation gate, the marker interruptibility, the slug contract), so the reviews work; the cost driver is the whole-branch scope on every attempt.

Ship:

- the pre-push branch review covers only commits newer than the branch's last completed review pass, so a re-push after fixes reviews the delta
- the first push of a branch still gets the whole-branch review (the base case is unchanged)
- per-commit verdict accuracy is preserved: a delta review must not mark an earlier-reviewed commit's verdict stale without cause

Constraints:

- the fix lives where the gate already lives (the roborev hook wiring), not a new standalone tool
- matrix slowness itself is DOT-540's scope; this task owns review SCOPE, not runtime

Directed by the author 2027-01-02 from the DOT-509 retro.

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [ ] #1 A re-push after fix commits triggers a review of only the commits newer than the branch's last completed review pass; the first push of a branch reviews the whole range.
- [ ] #2 An earlier-reviewed commit's verdict is not silently reused when its content changed since that review.
- [ ] #3 Verification: the hook's review range is inspectable in its output or config and distinguishes first-push from delta-push.
- [ ] #4 A commit whose content is unchanged since its last completed passing review keeps that verdict — the delta review covers only changed content, and no implementation may stale an unchanged commit's earlier verdict without cause (roborev 2217: a delta-only implementation could otherwise mark A's earlier verdict stale when only B changed).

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
