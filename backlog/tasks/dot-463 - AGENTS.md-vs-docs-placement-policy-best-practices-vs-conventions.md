---
id: DOT-463
title: 'AGENTS.md vs docs placement policy: best practices vs conventions'
status: To Do
created_date: 2026-12-20 22:37
updated_date: 2026-12-20 22:38
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The author flagged 2026-12-17, while landing the heavy-work-takes-turns principle: AGENTS.md accumulates rules with no written policy for what belongs directly in it versus in a docs/<reference> file. Working vocabulary: best practices vs conventions. DOT-461 had to guess placement (AGENTS.md rules section vs docs/) because no policy exists.

Ship:

- A written placement policy: the boundary between what goes directly in AGENTS.md and what goes in a docs/<reference> file, stated as a decision an agent can apply without asking.
- The policy applied to at least one real case — the heavy-work-takes-turns placement — with the outcome recorded.
- The policy itself lands in whichever document the policy decides is right for it (its own dogfood test).
- The policy also answers `AGENTS.md`'s identity one level up: router (for skills, scripts, conventions — pointers) vs direct instructor (session-level instructions). Author flag 2026-12-24: it is not clear agents actually apply the boundary across project functions, so the policy names at least one observable way to validate or measure the boundary's use over time — under ROADMAP.md's surface-and-override contract (determinant functions surface findings to the author; never silently enforce).

Constraints:

- Do not rewrite AGENTS.md wholesale in this task; the policy governs future placements and names the drift cases it would re-home.
- Respect the existing structure: AGENTS.md links to docs/ rather than restating it (AGENTS.md preamble).

Decision record: none yet — the boundary itself is this task's open question.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A written policy states the boundary: what belongs directly in AGENTS.md vs docs/<reference>
- [ ] #2 The policy is applied to at least one real case (the heavy-work-takes-turns placement) and the outcome recorded
- [ ] #3 The rule lands in the doc the policy itself selects for it
- [ ] #4 The policy states the router-vs-direct-instructor boundary and names at least one observable way to validate, over time, whether agents honor it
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
