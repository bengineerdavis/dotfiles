---
id: DOT-410
title: Make one dotagents version own the state the topic installs and the guard audits
status: Done
created_date: 2026-12-10 04:40
orchestration:
  status_key: todo
  version: 4
updated_date: 2026-12-21 05:20
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The mise pin owns the installed dotagents (npm:@sentry/dotagents = 3.4.0, pinned 2026-10-28 in apps/mise/files/config.toml), but three task surfaces invoke @latest: the approved-sources guard (roles/guards/tasks/dotagents-approved-sources.yaml:80) and two mise tasks (config.toml:259, :263). Measured 2026-12-09: an apps/dotagents run drove 3.4.0 while the guard audited the installed skills through @latest, with 3.5.0 published — the same installed state is produced and judged by different versions.

Ship:

- One version owns dotagents state: every task surface that runs dotagents — guard and mise tasks alike — resolves it from the same source of truth as the pin, not from @latest or a second literal.
- A check fails when any task surface dotagents version drifts from the pin.

Constraints:

- apps/mise/files/config.toml is a cross-session hot file; claim before editing (AGENTS.md).
- Decide deliberately whether the pin or @latest is the owner; do not silently flip either (ambiguity marked; owner: author).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Every task surface that runs dotagents — the guard and the mise tasks — resolves the version from the same source of truth as the pin
- [ ] #2 A test or guard fails when a task surface dotagents version drifts from the pin
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->
Implemented on branch dot-410-version, PR #225. Four surfaces found (the task named three; update.sh line 42 is the fourth) — guard_dotagents_list_cmd, mise tasks dau/dau-sync, update.sh skill-trust pre-flight — now all run the pinned binary by name through the mise shims they already carry; the pin is the only version source. New drift test tests/topics/test_dotagents_version_owner.py (4 tests). Mutations seen to fail: @latest restored in update.sh (3 tests), pin=latest (1 test). Deliberately left out: the pre-existing guard-wiring relocation failure — filed as DOT-401 (originally filed as DOT-439, closed as duplicate 2026-12-21). DOT-414 generalizes after this lands (pip-constraints shape: pin controls which version, not whether).

Claim push-pending on pop-os: ses_d7b527f79ffekyj15L8lIXWcvo's claim is committed locally at 230b6bc4c. The claim push awaits the author because the python-matrix pre-push gate reports the machine-local antigravity failure owned by DOT-401.
<!-- SECTION:IMPLEMENTATION_NOTES:END -->
## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Merged: PR #225 (merge commit 61524d40c), merged by this session after the shepherd released its lease (orchestration version 4, no owner). The branch went through a shepherd rewrite on 2026-12-21 that dropped the fail-fast pre-flight (rebase casualty) and the two baseline commits (correctly superseded by DOT-314/PR #202). Re-land of the pre-flight is branch dot-410-preflight, commit 183609c6, push pending DOT-401 (machine-local antigravity relocation guard blocks the python-matrix hook). Full thread: keyword THREAD-410, handoff in .scratch/THREAD-410-handoff.md.
<!-- SECTION:FINAL_SUMMARY:END -->
## Definition of Done
<!-- DOD:BEGIN -->
<!-- DOD:END -->

## Run History
<!-- SECTION:RUN_HISTORY:BEGIN -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-3058bde188014123bfe588aac6dec5d3
type: claim_task
actor: dot-410-version-owner
timestamp: '2026-12-17T15:42:38.184286Z'
result: succeeded
task_id: DOT-410
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '3600'
```
<!-- RUN_HISTORY_ENTRY:END -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-2a2eef2cbe264dc2900b7bab8e8dc213
type: release_task
actor: ses_d7b527f79ffekyj15L8lIXWcvo
timestamp: '2026-12-21T02:33:56.178103Z'
result: succeeded
task_id: DOT-410
from_status: inprogress
to_status: todo
```
Replace the expired lease after preserving its implementation in the original and integration worktrees; the author assigned this session as owner.
<!-- RUN_HISTORY_ENTRY:END -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-05c4e62ab1f445b29229ea5422f9ae1c
type: claim_task
actor: ses_d7b527f79ffekyj15L8lIXWcvo
timestamp: '2026-12-21T02:33:56.987064Z'
result: succeeded
task_id: DOT-410
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '3600'
```
Author confirmed this session takes ownership to integrate PR #225, resolve its gate, merge, and run the retrospective.
<!-- RUN_HISTORY_ENTRY:END -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-efb5bbfa48ed43a1b9a2b903cf543a4a
type: release_task
actor: ses_d7b527f79ffekyj15L8lIXWcvo
timestamp: '2026-12-21T04:30:16.596988Z'
result: succeeded
task_id: DOT-410
from_status: inprogress
to_status: todo
```
Close this session without merging PR #225. The author-directed shepherd will merge the PR as-is; the pre-flight has its own follow-up branch and DOT-486 records the remaining version-guard gaps.
<!-- RUN_HISTORY_ENTRY:END -->
<!-- SECTION:RUN_HISTORY:END -->
