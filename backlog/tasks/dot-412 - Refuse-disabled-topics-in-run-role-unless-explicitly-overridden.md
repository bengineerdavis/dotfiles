---
id: DOT-412
title: Refuse disabled topics in run-role unless explicitly overridden
status: To Do
created_date: 2026-12-10 16:16
dependencies:
- DOT-242.2
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
run-role.sh is the escape hatch that runs a topic regardless of the
disable state (DOT-242.2); without a guard, an explicit run silently
re-installs a topic the machine is committed to keep absent, and the next
parent run removes it again.

Ship:

- run-role.sh refuses a disabled topic with a loud message naming the disable state, unless an explicit override flag is passed

Constraints:

- keep the mechanism small and declarative; candidate for absorption by the topic CLI (docs/ROADMAP-topic-cli.md) — prefer recording there over growing run-role if the CLI lands first

Agreed with the author 2026-12-10: warn-and-proceed now (DOT-242.2),
refusal as a tracked follow-up.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 invoking run-role.sh for a disabled topic exits non-zero naming the disable state; with the explicit override flag it warns and completes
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
