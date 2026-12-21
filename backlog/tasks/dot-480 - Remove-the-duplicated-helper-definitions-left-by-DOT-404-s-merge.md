---
id: DOT-480
title: Remove the duplicated helper definitions left by DOT-404's merge
status: To Do
created_date: 2026-12-21 02:28
labels:
- bug
references:
- https://github.com/bengineerdavis/dotfiles/pull/208
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: PR #208 merged (`f0eefff3a`) and `scripts/check_commit_proportionality.py` on main defines `_staged_numstat` twice (lines 89 and 134) and `_lines_in_index` twice (lines 126 and 171). Both copies are identical, but the duplicate definitions are dead code that ruff does not flag and a later edit to the first copy would be silently overridden by the second. Measured 2026-12-21 on `origin/main`.

Ship:

- Leave one definition of each helper in `scripts/check_commit_proportionality.py`.

Constraints:

- No behaviour change; `tests/commit_proportionality` must stay green.
- Reference DOT-404 (the merged task) for provenance.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 scripts/check_commit_proportionality.py has one definition each of _staged_numstat and _lines_in_index
- [ ] #2 tests/commit_proportionality passes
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
