---
id: DOT-531
title: venv ansible-core (test-vm group) breaks under Python 3.15 and shadows the working mise ansible
status: In Progress
created_date: 2026-12-28 20:58
assignee:
  - bdavis
updated_date: 2026-12-30 07:01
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
