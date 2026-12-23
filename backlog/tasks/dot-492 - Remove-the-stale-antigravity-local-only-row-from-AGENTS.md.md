---
id: DOT-492
title: Remove the stale antigravity local-only row from AGENTS.md
status: To Do
created_date: 2026-12-23 15:32
labels:
- process
priority: medium
references:
- https://github.com/bengineerdavis/dotfiles/pull/242
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: DOT-401/PR #242 fixed the antigravity guard failure and merged, but AGENTS.md § Known failures still lists the `tests/guards` antigravity drift test as an outstanding local-only failure to fix via DOT-401. On current main the test passes with the cached @sentry/dotagents 3.5.0 package (1 passed), so the row now describes a failure that no longer exists.

Ship:

- Remove the stale local-only failure table from AGENTS.md § Known failures and keep the general warning that machine-local failures must not be added to the baseline.

Constraints:

- Docs-only; do not change `EXPECTED_FAILURES`, the trunk-failure table, or the docs table-drift test.
- Deliver via a docs branch and PR; governance docs do not commit directly to main.
- Name the cause and proof in the PR: cached dotagents 3.5.0, test passes on main, DOT-401 merged.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 AGENTS.md § Known failures no longer names the tests/guards antigravity row or DOT-401, and retains the general warning against baselining machine-local failures
- [ ] #2 tests/docs/test_suite_baseline_matches_agents_table.py passes and scripts/check_suite_baseline.py EXPECTED_FAILURES is unchanged
- [ ] #3 skillet validate . and the docs link check pass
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
