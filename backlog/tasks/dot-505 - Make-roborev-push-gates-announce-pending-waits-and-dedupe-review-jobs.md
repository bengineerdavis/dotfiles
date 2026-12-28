---
id: DOT-505
title: Make roborev push gates announce pending waits and dedupe review jobs
status: To Do
created_date: 2026-12-27 00:50
labels:
- tooling
priority: medium
references:
- https://github.com/bengineerdavis/dotfiles/pull/241
orchestration:
  status_key: inprogress
  lease_owner: ses_e3bf7bcb8ffe9yfbRbVgIpbVhB
  lease_expires_at: '2026-12-28T02:52:43.839978Z'
  version: 1
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: During the DOT-424 branch push attempts, `scripts/check_roborev_open.py` blocked inside `roborev job wait --job 1318` with captured output and no progress or timeout; `git push` sat silent for 110s and 300s until the wait was diagnosed via pstree. Repeated push attempts also enqueued duplicate whole-branch review jobs (1315, 1317, 1318, 1319) reporting the same finding, requiring four separate comment/close cycles.

Ship:

- `scripts/check_roborev_open.py` prints the pending job IDs and wait status before blocking, stops swallowing wait diagnostics, and bounds or clearly reports a wait timeout while preserving the daemon-down fail-open rule.
- `scripts/roborev-branch-gate.py` reuses or refuses to enqueue a duplicate whole-branch review for the same base/head range, so repeated pushes do not create duplicate review jobs.
- Tests cover pending-wait visibility, the timeout/fail-open path, and duplicate-range handling, with mutation evidence in commit trailers.

Constraints:

- Preserve gate semantics: fail only on open failing reviews for pushed commits; fail open when roborev is absent or the daemon is down; keep existing tests under `tests/hooks/` green.
- Do not change roborev's review behavior or make the gate depend on MCP.

Related: DOT-304 (roborev-review --wait friction), DOT-482 (pre-push open-review gate), PR #241.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 check_roborev_open.py announces pending job IDs before waiting and a test proves the output is non-empty
- [ ] #2 Waiting on queued/running jobs is bounded or reports a clear timeout without hanging a push indefinitely, while daemon-down fail-open behavior remains covered
- [ ] #3 Repeated pushes for the same base/head range do not enqueue duplicate whole-branch review jobs
- [ ] #4 Tests and mutation proof pass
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

## Run History
<!-- SECTION:RUN_HISTORY:BEGIN -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-0e5d9709fa7b4684b5516dd03f94dfc8
type: claim_task
actor: ses_e3bf7bcb8ffe9yfbRbVgIpbVhB
timestamp: '2026-12-28T00:52:43.840047Z'
result: succeeded
task_id: DOT-505
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '7200'
```
fix retro item 1: announce/bound waits and dedupe branch review jobs
<!-- RUN_HISTORY_ENTRY:END -->
<!-- SECTION:RUN_HISTORY:END -->
