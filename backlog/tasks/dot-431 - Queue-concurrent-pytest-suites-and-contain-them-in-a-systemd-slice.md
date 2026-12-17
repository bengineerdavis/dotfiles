---
id: DOT-431
title: Queue concurrent pytest suites and contain them in a systemd slice
status: To Do
created_date: 2026-12-17 02:51
orchestration:
  status_key: todo
  version: 2
updated_date: 2026-12-17 02:58
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Two pytest suites running at once on this machine starve the CPU: Hypothesis
reports deadline failures that are CPU starvation rather than bugs, and both
runs slow down on the shared uv cache. Measured 2026-12-09: three sessions'
suites overlapped; one full suite was killed at 1m45s and re-run (382s).

Ship:

- `pytest-busy` and `pytest-systemd-slice` in the `test` dependency group,
  with `busy = "always"` in `[tool.pytest]` so every session takes a
  machine-wide slot and Linux sessions with a systemd user instance run in
  `pytest.slice`.
- The nested pytest invocation in `tests/suite/test_optional_dep_skips.py`
  sets `PYTEST_BUSY=off`, so it does not wait for the slot its own parent
  holds.
- A guard test pinning the suite-isolation config and the two plugins.
- A note in the docs and the suite command comment: runs serialize
  automatically; a nested pytest opts out via `PYTEST_BUSY=off`; the
  systemd slice disables via `--no-systemd-slice` or `PYTEST_SYSTEMD_SLICE=0`.

Constraints:

- Do not share or symlink `.venv` between worktrees: the environment is
  mutable per-branch state. The uv cache is already shared.
- Add the plugins with `uv add --group test`, per `docs/PYTHON.md`.
- No machine-specific systemd slice limits baked into the repo; the slice is
  implicit and inherits whatever the machine's unit file sets. The plugin is
  inert on macOS, CI, xdist workers, and hosts without a user systemd
  instance.

Agreed with the maintainer 2026-12-16: adopt both `pytest-busy` and
`pytest-systemd-slice`, after the review-best-practices survey recorded in
the retro.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Every pytest session takes a machine-wide slot (`busy = "always"`) and Linux sessions with systemd run in `pytest.slice`
- [ ] #2 The nested pytest invocation in `tests/suite/test_optional_dep_skips.py` passes under the lock by setting `PYTEST_BUSY=off`
- [ ] #3 A guard test pins the isolation config and plugin declarations, and is seen to fail when `busy = "always"` is removed
- [ ] #4 Docs and the AGENTS suite comment describe serialization and the opt-outs
- [ ] #5 The full suite, `ruff`, and `skillet validate .` pass; `uv.lock` is updated with the plugins
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->
Paused 2026-12-17 for the loreai/opencode topic-removal + VM policy work. WIP uncommitted in .worktrees/backlog-DOT-431: pyproject (pytest-busy/psystemd-slice), uv.lock, busy='always', nested-test opt-out, guard test, docs, changelog fragment, AGENTS comment. Focused tests pass (5 passed); remaining: mutation proofs, full suite, commit, PR.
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
event_id: run-6291e60e689c4abba9585714f29e016e
type: claim_task
actor: opencode
timestamp: '2026-12-17T02:51:22.151803Z'
result: succeeded
task_id: DOT-431
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '3600'
```
fresh worktree .worktrees/backlog-DOT-431; author approved the pytest-busy + pytest-systemd-slice decision 2026-12-16
<!-- RUN_HISTORY_ENTRY:END -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-8cdab71fb0bc4e3e923b24102111bf80
type: release_task
actor: opencode
timestamp: '2026-12-17T02:58:29.335950Z'
result: succeeded
task_id: DOT-431
from_status: inprogress
to_status: todo
```
paused for loreai/opencode topic-disable + VM environment work; WIP uncommitted in .worktrees/backlog-DOT-431
<!-- RUN_HISTORY_ENTRY:END -->
<!-- SECTION:RUN_HISTORY:END -->
