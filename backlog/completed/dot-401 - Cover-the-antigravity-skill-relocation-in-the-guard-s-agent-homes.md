---
id: DOT-401
title: Cover the antigravity skill relocation in the guard's agent homes
status: Done
created_date: 2026-11-24 06:43
labels:
- bug
priority: high
updated_date: 2026-12-21 05:32
orchestration:
  status_key: todo
  version: 4
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
dotagents ships one target definition per agent runtime, each declaring where the runtime puts user-level skills. The guard keeps a hardcoded transcription of those relocation targets in `roles/guards/defaults/main.yaml` (`guard_agent_homes`), and `tests/guards/test_guard_wiring.py` compares the two so an upgrade cannot silently under-cover.

Measured 2026-11-23 on this machine: a dotagents target definition for Google Antigravity declares `userSkillsParentDirs: [join(homedir(), ".gemini", "config")]`. `guard_agent_homes` lists only `~/.claude` and `~/.copilot`, and `grep -c gemini` over the guard defaults returns 0. A skill directory colliding between dotagents and Antigravity is therefore waved through instead of failing closed.

Ship:

- `guard_agent_homes` in `roles/guards/defaults/main.yaml` covers `~/.gemini/config`.
- `KNOWN_RELOCATION_TARGETS` in `tests/guards/test_guard_wiring.py` maps the antigravity expression to a marker the guard defaults must contain.

Constraints:

- The two lists move together in one change; the test asserts the marker appears in the guard defaults, so editing only one side leaves the gate red.
- The test skips when no cached dotagents exists (an absent package is not evidence the list is right); the fix must not weaken that skip into a pass.
- Add only the observed target. Unsourced additions to a security-shaped allow-list are not an improvement.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 tests/guards/test_guard_wiring.py::test_guard_covers_every_agent_dotagents_relocates passes where it previously failed
- [x] #2 guard_agent_homes contains a ~/.gemini/config entry
- [x] #3 A mutation removing the Gemini entry from guard defaults makes the test fail
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->
Merged duplicate DOT-439 (2026-12-21): the refreshed cached @sentry/dotagents 3.5.0 package contains antigravity.js with userSkillsParentDirs [join(homedir(), ".gemini", "config")]; 3.3.0 has no antigravity definition. When adding KNOWN_RELOCATION_TARGETS, name the introducing dotagents version (3.5.0) in the comment.
Implemented on branch dot-401-antigravity, PR #242 (https://github.com/bengineerdavis/dotfiles/pull/242). guard_agent_homes now includes {{ HOME }}/.gemini/config (dotagents 3.5.0 antigravity target) and KNOWN_RELOCATION_TARGETS maps [join(homedir(), ".gemini", "config")] -> /.gemini/config. Verified: target test passes, pytest tests/guards 33 passed, mutation removing the entry made the target test fail (trailers on commit 134e213f), full suite 2 failed (known tests/docs baseline) / 1809 passed / 25 skipped, pre-push python matrix passed across all four tox interpreters, skillet validate valid.
Merged via PR #242 as c47e51bd7 (PR #242 merged 2026-12-21; changelog collected in 41b89257c). Worktree .worktrees/dot-401-antigravity and local branch dot-401-antigravity reaped after verifying c06310e2a is an ancestor of origin/main; remote branch ref dot-401-antigravity remains on origin.
<!-- SECTION:IMPLEMENTATION_NOTES:END -->
## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
PR #242 merged: guard_agent_homes covers Google Antigravity's ~/.gemini/config skills directory introduced in @sentry/dotagents 3.5.0, and KNOWN_RELOCATION_TARGETS maps its relocation expression to /.gemini/config. Verified with tests/guards (33 passed) and a mutation removing the entry (target test failed, trailers on 134e213f).
<!-- SECTION:FINAL_SUMMARY:END -->
## Definition of Done
<!-- DOD:BEGIN -->
<!-- DOD:END -->

## Run History
<!-- SECTION:RUN_HISTORY:BEGIN -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-a8cc5ad87a894e7d935ead103bcb6e46
type: claim_task
actor: ses_e3bf7bcb8ffe9yfbRbVgIpbVhB
timestamp: '2026-12-21T02:35:25.839994Z'
result: succeeded
task_id: DOT-401
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '3600'
```
Antigravity relocation guard fix (DOT-401), author-directed next task
<!-- RUN_HISTORY_ENTRY:END -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-340080c231614f60bd5512f26f753609
type: release_task
actor: ses_e3bf7bcb8ffe9yfbRbVgIpbVhB
timestamp: '2026-12-21T03:53:22.946377Z'
result: succeeded
task_id: DOT-401
from_status: inprogress
to_status: todo
```
renew expired lease while PR #242 is open
<!-- RUN_HISTORY_ENTRY:END -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-cf6047d7c27e462db69b100d498b0c30
type: claim_task
actor: ses_e3bf7bcb8ffe9yfbRbVgIpbVhB
timestamp: '2026-12-21T03:53:29.288830Z'
result: succeeded
task_id: DOT-401
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '7200'
```
DOT-401 implemented in PR #242; keeping claim until merge
<!-- RUN_HISTORY_ENTRY:END -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-1aef311a26794ac39be01b72eaa7b5c4
type: release_task
actor: ses_e3bf7bcb8ffe9yfbRbVgIpbVhB
timestamp: '2026-12-21T05:32:46.447737Z'
result: succeeded
task_id: DOT-401
from_status: inprogress
to_status: todo
```
PR #242 merged (c47e51bd7); closing DOT-401
<!-- RUN_HISTORY_ENTRY:END -->
<!-- SECTION:RUN_HISTORY:END -->
