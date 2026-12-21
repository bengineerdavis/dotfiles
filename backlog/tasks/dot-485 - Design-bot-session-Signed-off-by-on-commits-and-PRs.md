---
id: DOT-485
title: Design bot-session Signed-off-by on commits and PRs
status: To Do
created_date: 2026-12-21 02:45
labels:
- process
priority: low
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The author likes having specific bot sessions perform a Signed-off-by on commits
or PRs. Deferred from the 2026-12-20 retro; this task covers the design before
any implementation. Related to the commit-trailer convention in DOT-483 and the
roborev gate in DOT-482.

Ship:

- A design note: which bot sessions sign off, what the sign-off asserts, how
  identity/evidence is recorded (trailer? PR comment? review?), where it runs,
  and how it composes with roborev reviews and the test-evidence trailers.

Constraints:

- Design first; no implementation until the author rules.
- Follow the AGENTS ladder: AI work (skills/policy) routes to ai-prompt-library
  if this is general, repo-local glue only if specific.
- Do not duplicate roborev review verdicts; sign-off is a separate assertion.

Related: DOT-481, DOT-482, DOT-483.
Decision record 2026-12-20: deferred to a future task at the author's request.

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A design note answers which bot sessions sign off, what the assertion is, how it is recorded, and how it relates to roborev and test-evidence trailers.
- [ ] #2 The note records the author decision or open questions needed before implementation.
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
