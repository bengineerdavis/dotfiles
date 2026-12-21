---
id: DOT-439
title: Add the refreshed dotagents cache's new skills-relocation target to the guard's
  known list
status: Done
created_date: 2026-12-17 15:46
updated_date: 2026-12-21 02:28
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
tests/guards/test_guard_wiring.py::test_guard_covers_every_agent_dotagents_relocates fails on this machine against pristine main (measured 2026-12-17): the freshly refreshed cached @sentry/dotagents package declares a userSkillsParentDirs target outside KNOWN_RELOCATION_TARGETS in roles/guards/defaults/main.yaml, so the guard would wave a skills-directory collision through. The test skips on CI (no cached package there), so the red is machine-local but is a live guard-coverage signal. Measured alongside DOT-410 on branch dot-410-version; deliberately left out of that PR — version ownership and relocation coverage are different claims.

Ship:

- The new relocation target read from the cached package is added to KNOWN_RELOCATION_TARGETS with a comment naming the dotagents version that introduced it, or the target is verified as a real relocation the guard must refuse and the guard is extended instead.

Constraints:

- Read the actual value from the machine-local cache before editing; do not guess the target from the test failure alone.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The guard-wiring test passes on this machine against a refreshed dotagents cache
- [ ] #2 The known-targets entry names the dotagents version that introduced it
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->
Closed 2026-12-21 as a duplicate of DOT-401: both are the same antigravity relocation gap (dotagents antigravity target `userSkillsParentDirs: [join(homedir(), ".gemini", "config")]`, observed in the cached @sentry/dotagents 3.5.0 package; 3.3.0 has no antigravity definition). Merged into DOT-401; its requirement to name the introducing dotagents version in KNOWN_RELOCATION_TARGETS is noted there.
<!-- SECTION:IMPLEMENTATION_NOTES:END -->
## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done
<!-- DOD:BEGIN -->
<!-- DOD:END -->
