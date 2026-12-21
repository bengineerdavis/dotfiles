---
id: DOT-450
title: Warn loudly when loreai finds no supported agents
status: To Do
created_date: 2026-12-18 03:31
priority: medium
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
loreai's gateway runs with any set of agents, including none (decision-9). Today finding zero agents prints only a debug line, so a machine with no configured agent looks healthy.

Ship:

- a visible warning naming the supported agents and how to add one, when none is detected
- the run continues

Constraints:

- a warning, never a failure
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Zero detected agents prints a warning naming the supported agents
- [ ] #2 A test with no agents shows the warning and a successful run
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
