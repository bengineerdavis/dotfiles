---
id: DOT-531
title: venv ansible-core (test-vm group) breaks under Python 3.15 and shadows the working mise ansible
status: In Progress
created_date: 2026-12-28 20:58
assignee:
  - bdavis
updated_date: 2026-12-30 07:01
orchestration:
  status_key: inprogress
  version: 3
  lease_owner: ses_d2d9f824affeZVSRTDOgBhqU7b@pop-os
  lease_expires_at: '2027-01-01T19:24:25.667976Z'
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

ansible-core==2.21.5 (the opt-in `test-vm` dependency group) does not run
under Python 3.15: `ansible-playbook --version` dies with
`AttributeError: module 'dataclasses' has no attribute '_is_type'`. When the
group is synced into a project `.venv` (created 2026-12-28, measured in the
topic-orca worktree), `uv run` puts `.venv/bin` first on PATH, so every test
that shells out to bare `ansible-playbook` (tests/topics suites and the
dotagents [ansible-playbook] cases — 41 failures measured) resolves the
broken venv copy instead of the working mise `pipx-ansible` install. The
group itself is wanted for molecule work; the pin predates the venv's
Python.

Why: measured 2026-12-28 during the apps/orca work; the suite dropped from
41 failed to green once ansible-core was removed from that `.venv`
(`uv sync --frozen --group dev`).

Ship:

- a resolution that keeps molecule/test-vm usable AND keeps bare
  `ansible-playbook` resolution working for the ansible-subprocess suites —
  options: bump the ansible-core pin to a 3.15-compatible release, or move
  the test-vm group to its own tox/uv environment; the suites'
  `_find_ansible()` probing (the apps/orca pattern) is at most a temporary
  or supplementary workaround alongside one of those fixes, never the
  standalone resolution, because a broken venv ansible-core must not merely
  be skirted

Constraints:

- per docs/PYTHON.md and AGENTS.md § Dependencies: name the fix in the
  error, and keep the mise `pipx-ansible` install the single venv the
  controller collections share
- a machine-local `.venv` is not committed; the fix must survive a fresh
  `uv sync` on any 3.15 machine

Decision record: author ruling referenced in AGENTS.md § Cross-session
hazards — a tool that turns out broken is surfaced and queued rather than
routed around silently.

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [ ] #1 after the fix, `uv run --frozen --with pytest-xdist pytest tests tools -q -n auto --dist worksteal` is green (baseline-list failures only) even right after `uv sync --frozen --group test-vm`
- [ ] #2 `.venv/bin/ansible-playbook --version` exits 0 on the venv's Python, or .venv/bin no longer contains an ansible-playbook at all
- [ ] #3 `uv run --frozen pytest tests/topics/test_dotagents_sources.py -k ansible-playbook` passes

<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->

Author directed 2026-12-29: pin the project venv Python to 3.14 (the latest patched 3.14.x uv resolves) so ansible-core 2.21.5 runs in the venv; 3.15 returns when ansible-core supports it. Recorded as the task's resolution decision; branch backlog-DOT-531.
Resolution committed on branch backlog-DOT-531 (54c9f555): .python-version = 3.14.8 (the latest patched 3.14 uv resolves; the mise install) plus the conftest ANSIBLE_PYTHON_INTERPRETER pin. The pin's sync exposed a second failure: ansible's module interpreter discovery prefers the newest python3 on PATH - the mise python3.15 shim (installed 2026-12-26, unpinned) whose version the global config does not set - 93 failures across the ansible-subprocess suites. The conftest pin makes the localhost module runs hermetic. Suite green except the two documented tests/docs baseline failures (2 failed, 1982 passed, 25 skipped). Machine-level question queued separately as DOT-538: the unpinned 3.15.3 install breaks real ansible runs (update.sh) on this machine.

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
event_id: run-d92bea6518dd47a5af6a8e5b7e5e9a79
type: transition_task
actor: ses_d2d9f824affeZVSRTDOgBhqU7b@pop-os
timestamp: '2027-01-01T18:24:21.030317Z'
result: succeeded
task_id: DOT-531
from_status: inprogress
to_status: triage
```

Previous session's lease lapsed; new session re-entering the task to finish the PR push

<!-- RUN_HISTORY_ENTRY:END -->

<!-- RUN_HISTORY_ENTRY:BEGIN -->

```yaml
event_id: run-5a421ea0ba2d4478a5ee509b71161bd8
type: transition_task
actor: ses_d2d9f824affeZVSRTDOgBhqU7b@pop-os
timestamp: '2027-01-01T18:24:23.143554Z'
result: succeeded
task_id: DOT-531
from_status: triage
to_status: todo
```

Work is already resolved on branch backlog-DOT-531; re-queued only so the new session can take a lease and finish the PR push

<!-- RUN_HISTORY_ENTRY:END -->

<!-- RUN_HISTORY_ENTRY:BEGIN -->

```yaml
event_id: run-f898e8015d5c41ffa2b98afd41bbc808
type: claim_task
actor: ses_d2d9f824affeZVSRTDOgBhqU7b@pop-os
timestamp: '2027-01-01T18:24:25.668031Z'
result: succeeded
task_id: DOT-531
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '3600'
```

Claiming to finish the pending PR push: commit 54c9f5557 on backlog-DOT-531, PR body at .worktrees/backlog-DOT-531/pr-body.md, blocked on failing review 1930

Claimed 2027-01-01 by session ses_d2d9f824affeZVSRTDOgBhqU7b on pop-os; this
session owns worktree .worktrees/backlog-DOT-531 (branch backlog-DOT-531,
commit 54c9f5557, pr-body.md untracked). Claim and branch are PUSH-PENDING:
agents are denied git push at the permission layer, so the claim commit and
the branch push await the author. The pre-push roborev gate also holds until
failing review 1930 is answered — its finding is that
tests/test_ansible_module_interpreter.py:45-53 stays green after the pin is
removed on a healthy machine.

<!-- RUN_HISTORY_ENTRY:END -->

<!-- SECTION:RUN_HISTORY:END -->
