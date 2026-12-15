---
id: DOT-424
title: 'topical: guard upgrade.yaml against an uninstalled tool'
status: To Do
created_date: 2026-12-15 15:52
dependencies:
- DOT-415
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
topical upgrade.yaml runs uv tool upgrade topical unconditionally and fails the host when the tool is not installed — exposed live by the DOT-242.2 convergence evidence run (2026-12-15, uv tool list shows topical absent). The install and remove tasks are probe-gated; upgrade is not.

Ship:

- upgrade.yaml probes uv tool list and skips the upgrade when topical is absent, matching the install and remove probe-gate pattern

Constraints:

- the probe runs check_mode: false and changed_when: false, as the sibling tasks do
- a presence guard for upgrade generally belongs to the DOT-415 audit; this task fixes the one topic that failed a real run
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 a playbook run with topical not installed completes the upgrade tier without a failure
- [ ] #2 the guard follows the probe-gate pattern of the sibling tasks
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
