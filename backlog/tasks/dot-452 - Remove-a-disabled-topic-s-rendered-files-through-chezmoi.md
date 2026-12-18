---
id: DOT-452
title: Remove a disabled topic's rendered files through chezmoi
status: To Do
created_date: 2026-12-18 03:31
dependencies:
- DOT-451
priority: high
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
decision-9: chezmoi removes a disabled topic's rendered files; Ansible never deletes a file chezmoi deployed.

Ship:

- every rendered template listed in `topic_chezmoi:` renders empty when its topic is disabled
- a `.chezmoiremove` template removes listed non-template rendered files of disabled topics
- seeded and patched files stay, and the run prints their paths and the command to finish
- a test covering disable, re-enable, and a seeded file left in place

Constraints:

- a path in `.chezmoiignore` is never removed (ignore beats remove); do not rely on it
- topics never edit templates or `.chezmoiignore` at run time
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Disabling a topic removes its rendered files on the next apply
- [ ] #2 Seeded and patched files stay and the run prints a notice
- [ ] #3 A test covers disable, re-enable and the seeded case, and was seen to fail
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
