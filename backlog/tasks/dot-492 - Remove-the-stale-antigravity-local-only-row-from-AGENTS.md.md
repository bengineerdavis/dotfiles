---
id: DOT-492
title: Remove the stale antigravity local-only row from AGENTS.md
status: Done
created_date: 2026-12-23 15:32
labels:
- process
priority: medium
references:
- https://github.com/bengineerdavis/dotfiles/pull/242
orchestration:
  status_key: todo
  version: 2
updated_date: 2026-12-23 16:54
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
- [x] #1 AGENTS.md § Known failures no longer names the tests/guards antigravity row or DOT-401, and retains the general warning against baselining machine-local failures
- [x] #2 tests/docs/test_suite_baseline_matches_agents_table.py passes and scripts/check_suite_baseline.py EXPECTED_FAILURES is unchanged
- [x] #3 skillet validate . and the docs link check pass
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->
Implemented on branch dot-492-agents-known-failures, PR #249 (https://github.com/bengineerdavis/dotfiles/pull/249). Docs-only: removed the stale tests/guards antigravity local-only table from AGENTS.md § Known failures, kept the general warning against baselining machine-local failures. Verified: drift test passes with cached dotagents 3.5.0, tests/docs/test_suite_baseline_matches_agents_table.py passes (EXPECTED_FAILURES unchanged), tests/docs 28 passed with 2 known baseline failures, skillet validate valid, docs-links 0 errors; python-matrix pre-push skipped for the docs-only gate while another session's tox matrix was active.
Merged via PR #249 (merge commit 1b33d5073, 2026-12-23). AGENTS.md § Known failures now keeps the general machine-local warning without the stale antigravity table; docs tests and baseline unchanged/passing as verified before merge.
<!-- SECTION:IMPLEMENTATION_NOTES:END -->
## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Removed the stale local-only antigravity failure table from AGENTS.md § Known failures; the drift test passes with cached @sentry/dotagents 3.5.0 and the general warning against baselining machine-local failures remains. Merged as PR #249 (1b33d5073).
<!-- SECTION:FINAL_SUMMARY:END -->
## Definition of Done
<!-- DOD:BEGIN -->
<!-- DOD:END -->

## Run History
<!-- SECTION:RUN_HISTORY:BEGIN -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-70df1c3672bf4b20a8bc7c61202811b7
type: claim_task
actor: ses_e3bf7bcb8ffe9yfbRbVgIpbVhB
timestamp: '2026-12-23T15:43:47.402845Z'
result: succeeded
task_id: DOT-492
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '7200'
```
Docs cleanup approved: remove stale DOT-401 local-only row from AGENTS.md
<!-- RUN_HISTORY_ENTRY:END -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-28f6e5e4f1fa42419dde51bc77ac235a
type: release_task
actor: ses_e3bf7bcb8ffe9yfbRbVgIpbVhB
timestamp: '2026-12-23T16:54:47.637324Z'
result: succeeded
task_id: DOT-492
from_status: inprogress
to_status: todo
```
PR #249 merged (1b33d5073); closing DOT-492
<!-- RUN_HISTORY_ENTRY:END -->
<!-- SECTION:RUN_HISTORY:END -->
