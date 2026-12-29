---
id: DOT-484
title: Document how a PR's CI verdict arrives (branch-sync dispatch, action_required,
  concurrency)
status: Done
created_date: 2026-12-21 02:45
labels:
- process
priority: medium
orchestration:
  status_key: inprogress
  lease_owner: coordinator
  lease_expires_at: '2026-12-21T05:16:28.571552Z'
  version: 1
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
A PR's CI status is confusing to read: pull_request runs sit `action_required`
with 0s after branch-sync's bot pushes, branch-sync dispatches a
`workflow_dispatch` Tests run on the new head, and concurrency cancels
superseded dispatched runs as main moves. `gh pr checks` can look pending while
the real dispatched run is what executes. Retro item 3.

Ship:

- A short docs/AGENTS note explaining the mechanism and the reading recipe
  (`gh run list --branch <branch> --workflow Tests`, newest `workflow_dispatch`
  run; `gh run watch`; `action_required` means held for approval, not running).

Constraints:

- Documentation only; do not change branch-sync workflows (DOT-434 / PR #217
  own the stopgap; APT-59 owns the template fix).
- Link DOT-434 and DOT-481.

Related: DOT-434, DOT-481, DOT-482, PR #241.
Decision record 2026-12-18: approved retro item 3.

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 AGENTS.md § Commands (or the linked doc) explains action_required, the branch-sync workflow_dispatch run, and concurrency cancellation with the reading commands.
- [x] #2 The note points at DOT-434 for the branch-sync stopgap and does not modify workflow code.
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->
Implemented by a fresh execution session (subagent ses_d692f1587ffeWrMYawC8fMezht) in worktree `.worktrees/dot-484-ci-docs`, branch `dot-484-ci-docs`; PR #244.

Commit b7580c7a4 adds `### Reading a PR's CI verdict` to AGENTS.md § Commands. Verified: scripts/check-docs-links.py 0 errors; pytest tests/docs 28 passed, 2 known baseline failures; skillet validate valid.

<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Merged as PR #244 (`4ed2c0bd0`) on 2026-12-23, CI green. AGENTS.md § Commands now carries "Reading a PR's CI verdict": action_required meaning, branch-sync workflow_dispatch Tests run, concurrency cancellation, and `gh run list`/`gh run watch` commands. Docs link check passed; no workflow changes.

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done
<!-- DOD:BEGIN -->
<!-- DOD:END -->

## Run History
<!-- SECTION:RUN_HISTORY:BEGIN -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-875b921a30984781b21728e54e45acaf
type: claim_task
actor: coordinator
timestamp: '2026-12-21T04:16:28.571605Z'
result: succeeded
task_id: DOT-484
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '3600'
```
retro item 3: document PR CI verdict mechanics
<!-- RUN_HISTORY_ENTRY:END -->
<!-- SECTION:RUN_HISTORY:END -->
