---
id: DOT-424
title: 'topical: guard upgrade.yaml against an uninstalled tool'
status: Done
created_date: 2026-12-15 15:52
dependencies:
- DOT-415
orchestration:
  status_key: todo
  version: 2
updated_date: 2026-12-23 22:07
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
- [x] #1 a playbook run with topical not installed completes the upgrade tier without a failure
- [x] #2 the guard follows the probe-gate pattern of the sibling tasks
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->
Salvaged from the uncommitted work of active session "chezmoi sync for mcp and loreai" (ses_e810fe670ffeuSppN8tjc9c1Zf) in stale worktree .worktrees/dot-242-2-state (branch topical-vm-scenario). Implemented on branch dot-424-topical-upgrade, PR #250 (https://github.com/bengineerdavis/dotfiles/pull/250): upgrade.yaml presence probe + uv no-op on stdout/stderr; topical debian-lima Molecule scenario (verify-before-side_effect order, shim path and shim-removal fixes); hermetic fake-uv tests in tests/topics/test_topical_upgrade.py. Verified: 3 tests pass; mutation reverting upgrade.yaml fails 2 of 3 (trailers ed2c194c); playbook --tags upgrade succeeds with topical absent (old task fails); ansible-lint 0 failures/0 warnings; pre-push ruff/pyrefly/docs/roborev gates passed; local python-matrix skipped while other tox matrices active, PR CI runs full suite; VM scenario not re-run end-to-end on this branch.
Merged via PR #250 (merge commit ed130e529, 2026-12-23). Carry-along per author direction: the debian-lima Molecule scenario and hermetic fake-uv tests from session "chezmoi sync for mcp and loreai" (see notes above).
<!-- SECTION:IMPLEMENTATION_NOTES:END -->
## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
PR #250 merged: topical upgrade probes `uv tool list` and skips when absent (matching install/remove), and treats uv's "Nothing to upgrade" on stdout or stderr as unchanged. Added a hermetic fake-uv test pinning absent, no-op and upgrade outcomes, plus the debian-lima Molecule scenario. Verified by playbook run on this host (old task failed, gated task ok=2 skipped=1) and mutation proof.
<!-- SECTION:FINAL_SUMMARY:END -->
## Definition of Done
<!-- DOD:BEGIN -->
<!-- DOD:END -->

## Run History
<!-- SECTION:RUN_HISTORY:BEGIN -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-577a0752c0cd474cb7944df6cd90ec18
type: claim_task
actor: ses_e3bf7bcb8ffe9yfbRbVgIpbVhB
timestamp: '2026-12-23T16:32:07.242706Z'
result: succeeded
task_id: DOT-424
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '7200'
```
Salvage topical upgrade guard and VM scenario from chezmoi sync for mcp and loreai session
<!-- RUN_HISTORY_ENTRY:END -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-e5f3329b4bd643158cd355e63c492e9d
type: release_task
actor: ses_e3bf7bcb8ffe9yfbRbVgIpbVhB
timestamp: '2026-12-23T22:07:26.050780Z'
result: succeeded
task_id: DOT-424
from_status: inprogress
to_status: todo
```
PR #250 merged (ed130e529); closing DOT-424
<!-- RUN_HISTORY_ENTRY:END -->
<!-- SECTION:RUN_HISTORY:END -->
