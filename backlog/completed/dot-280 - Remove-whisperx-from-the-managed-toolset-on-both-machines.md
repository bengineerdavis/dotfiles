---
id: DOT-280
title: Remove whisperx from the managed toolset on both machines
status: Done
created_date: 2026-10-30 06:38
labels:
- mise
- teardown
priority: high
orchestration:
  status_key: todo
  version: 6
updated_date: 2026-12-17 15:52
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Author ruling 2026-10-29: drop whisperx for now on the Mac and Linux machine instead of repairing its Python 3.14 incompatibility. During the upgrade, mise uninstalled the previous working 3.8.5 before failing to resolve torch 2.8 for cp314; there is no compatible installation to preserve. Remove the managed pipx:whisperx entry and add idempotent lifecycle handling so any versions installed by this topic are removed on each machine during its next approved upgrade. Do not touch ffmpeg or other shared tools. Do not uninstall anything live or run chezmoi apply; prove the command with an isolated mise installation root and a stub tool manifest. This is a distinct removal outcome from DOT-277 (upgrade-result reporting) and will use its own worktree and PR.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The managed config no longer requests pipx:whisperx
- [x] #2 An idempotent upgrade-path lifecycle command removes only topic-managed whisperx installs and leaves other tools and ffmpeg untouched
- [x] #3 A missing whisperx installation relents without failing the upgrade; tests exercise removal and the absent case, with mutation evidence
- [x] #4 Both-machine behavior follows the shared mise topic, and the task records that no live uninstall was performed
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->
2026-10-30: removal tests initially failed against the old config/remove task, then 3 passed. Real Ansible runs the lifecycle with a temporary stub mise inventory: two whisperx versions are removed, ffmpeg and pipx:ruff survive, and an already-absent install relents with changed=0. Mutation making the uninstall condition false failed test_upgrade_removes_only_topic_managed_whisperx; restored implementation passed again. No real mise uninstall, playbook, or chezmoi apply was run. Full suite is running against this branch.
2026-10-30: committed agent/mise-remove-whisperx as 58442eb (four files: managed config, retirement lifecycle, real-Ansible temporary-stub tests, changelog). ruff, format, Pyrefly, documentation links, queue integrity and commit proportionality hooks passed. No live uninstall or chezmoi apply was run; the removal takes effect on each machine only after review, merge and the approved upgrade.
2026-10-30: final full suite against the committed branch: 1216 passed, 6 skipped, 8 deselected in 289.08s; skillet validate passed. Final focused run: 3 passed. PR handoff at .worktrees/mise-remove-whisperx/.review-artifacts/pr-body.md. No live uninstall or apply performed.
2026-12-15: criterion #1 landed via PR #214 (squash b539a35c). The prior implementation (agent/mise-remove-whisperx, 58442eb) was reaped with its branch after the DOT-286 30-day window, so the PR redid only the config-entry drop — the three config-parsing suites pass, nothing else touched. No live uninstall was performed; deployed configs keep the line until the next approved chezmoi apply. #2/#3 remain.
2026-12-16: the Linux session (opencode-dot-280-lifecycle) has claimed this task and is landing agent/mise-remove-whisperx (criteria #2 and #3): comment corrections pushed to the branch, PR opened, merge and bookkeeping handled from this machine. The Mac session that authored the branch can close gracefully - no further pushes to the branch and no duplicate PR needed; coordination continues through this task record and the PR.
2026-12-17: #2 and #3 landed via PR #221 (squash 2c0cc9e1) - the upgrade-path retirement tasks, stub-backed real-Ansible tests, and a static --list-tasks pin for the tag selection; roborev branch review 1075 findings fixed on the branch, design 1083 and lookahead 1084 passed. #4: both machines run the shared mise topic, and no live uninstall was performed - each machine leftover copy (3.8.6 here) goes on its next approved upgrade. Branch authored by the Mac session; verified, review-fixed, and landed by the Linux session (opencode-dot-280-lifecycle).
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
event_id: run-6a470c71062f46969ea5ff800fb855a8
type: claim_task
actor: opencode-mise-remove-whisperx
timestamp: '2026-10-30T15:00:26.433374Z'
result: succeeded
task_id: DOT-280
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '3600'
```
Remove whisperx from the shared mise topic for both machines in a fresh worktree
<!-- RUN_HISTORY_ENTRY:END -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-875a05f837ca49508e05cadf2c8ef680
type: release_task
actor: opencode-whisperx-entry-drop
timestamp: '2026-12-15T15:38:32.551489Z'
result: succeeded
task_id: DOT-280
from_status: inprogress
to_status: todo
```
Stale lease from 2026-10-30 (session and branch agent/mise-remove-whisperx both reaped); reclaiming for the criterion-#1 config-entry drop
<!-- RUN_HISTORY_ENTRY:END -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-15bc2bbd7a924cbb848c025b2b94150d
type: claim_task
actor: opencode-whisperx-entry-drop
timestamp: '2026-12-15T15:38:34.022620Z'
result: succeeded
task_id: DOT-280
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '3600'
```
<!-- RUN_HISTORY_ENTRY:END -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-70b9a228701f457b892539ef991342b3
type: release_task
actor: opencode-whisperx-entry-drop
timestamp: '2026-12-15T15:50:21.538874Z'
result: succeeded
task_id: DOT-280
from_status: inprogress
to_status: todo
```
Criterion #1 landed via PR #214 (squash b539a35c); releasing the lease — #2/#3 lifecycle uninstall remains queued
<!-- RUN_HISTORY_ENTRY:END -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-e78542494a2149ba9a4137f0c4cf8c99
type: claim_task
actor: opencode-dot-280-lifecycle
timestamp: '2026-12-17T05:38:14.604536Z'
result: succeeded
task_id: DOT-280
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '3600'
```
<!-- RUN_HISTORY_ENTRY:END -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-ba5e86dac73749c186c508de3ddf1cbf
type: release_task
actor: opencode-dot-280-lifecycle
timestamp: '2026-12-17T15:52:18.551405Z'
result: succeeded
task_id: DOT-280
from_status: inprogress
to_status: todo
```
Criteria #2-#4 delivered via PR #221 (squash 2c0cc9e1); task complete
<!-- RUN_HISTORY_ENTRY:END -->
<!-- SECTION:RUN_HISTORY:END -->
