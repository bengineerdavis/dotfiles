---
id: DOT-406
title: Sweep the changelog fragments the old collector left tracked on main
status: To Do
created_date: 2026-12-09 16:22
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The old changelog collector never deleted the fragments it collected, so
fragments whose entries are already in CHANGELOG.md are still tracked under
`changelog.d/`. Measured 2026-12-02 on `b5a940cbf`: 13 such orphans. DOT-317
fixes the collector for future collections; the existing files are separate
cleanup.

Ship:

- One commit that `git rm`s the 13 tracked fragments whose entry is already in
  CHANGELOG.md, with the measured list in the commit body.

Constraints:

- Do not remove a fragment whose entry is not yet in CHANGELOG.md. Two files
  currently qualify as uncollected: `20261109_093000_retro_stale_branch_drift.md`
  and `20261119_130000_retro_dot348_adhd_skills.md`.
- Do not edit CHANGELOG.md prose; the entries are already correct.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each removed fragment's entry is present in CHANGELOG.md, and the commit body lists the removed files
- [ ] #2 The uncollected fragments `20261109_093000_retro_stale_branch_drift.md` and `20261119_130000_retro_dot348_adhd_skills.md` remain tracked
- [ ] #3 The measurement used in DOT-317 reports zero tracked fragments whose entry is already in CHANGELOG.md after the sweep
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
