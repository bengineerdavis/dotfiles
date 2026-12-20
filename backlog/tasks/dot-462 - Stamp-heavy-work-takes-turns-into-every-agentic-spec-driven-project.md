---
id: DOT-462
title: Stamp heavy-work-takes-turns into every agentic spec-driven project
status: To Do
created_date: 2026-12-20 22:37
references:
- backlog/tasks/dot-461 - Stamp-heavy-work-takes-turns-into-the-repo-s-governing-docs.md
updated_date: 2026-12-20 22:38
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The author directive 2026-12-17: heavy-work-takes-turns is a guiding principle to stamp down for every agentic project that uses spec-driven development, not only this repository. DOT-461 lands it here; this task routes it outward. Named targets: agentic-project-template and copier-cat, the two template projects the fleet is stamped from. Decision-5 (CCC-23, 2026-11-14) sets the routing principle: copier-cat owns refactoring shared lessons from subprojects to parent templates.

Ship:

- A task in agentic-project-template's own queue carrying the principle, in that repository's task format, with a decision-5 reference.
- A task in copier-cat's own queue carrying the principle, routed per decision-5.
- Each stamped project states the principle in its own docs worded for its context, not copied verbatim from this repo.

Constraints:

- Follow each target repository's own contribution conventions (upstream-conformant submissions; APT-49).
- One PR per logical change in the target repos.
- This repo's docs stay the source of truth; the stamps cite back to it.

Decision record: Agreed with the author 2026-12-17: fleet stamping split out of the principle task; targets named agentic-project-template and copier-cat.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A task exists in agentic-project-template's queue carrying the principle with a decision-5 template-sweep reference
- [ ] #2 A task exists in copier-cat's queue carrying the principle, routed per decision-5
- [ ] #3 Both stamped projects state the principle in their own docs, worded for their context, not copied verbatim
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
