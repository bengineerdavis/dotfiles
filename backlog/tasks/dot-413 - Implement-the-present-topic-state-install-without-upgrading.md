---
id: DOT-413
title: 'Implement the present topic state: install without upgrading'
status: To Do
priority: high
created_date: 2026-12-12 05:16
dependencies:
- DOT-242.2
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The state vocabulary reserves present (install if missing, never upgrade). Today it is rejected loudly. Implement it: the topic upgrade lifecycle is skipped while install stays convergent.

Ship:

- state present is accepted by the playbook and resolution, and skips only the upgrade lifecycle
- each present adoption starts with an audit of that topic: task groups are split so install converges to present and upgrades live only in upgrade.yaml
- versions owned by a shared manager (mise pins) are out of scope for the topic state, documented in TOPICS.md

Constraints:

- an accepted-but-inert state value is a silent no-op and must not ship
- works with the shared-manager versioning task, not around it

Agreed with the author 2026-12-11: present is higher priority than unmanaged; unmanaged has no current need.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 a topic with state present runs install but skips upgrade tags
- [ ] #2 TOPICS.md documents the audit-before-present rule
- [ ] #3 mutation: forcing the upgrade skip false turns the test red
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
