---
id: DOT-140
title: Bring the portable half of `~/.claude/` under chezmoi
status: To Do
created_date: 2026-10-27 02:57
labels:
- planned
updated_date: 2026-11-12 03:25
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
**Bring the portable half of `~/.claude/` under chezmoi.** Deferred from the
  claude-code topic (`c988fef`), which owns the binaries and deliberately left
  config alone. Nothing there is versioned today, so user-global settings do not
  survive a machine. The work is the split, not the plumbing: `settings.json`,
  `CLAUDE.md`, `agents/` and `commands/` are portable, while `history.jsonl`,
  `projects/`, `session-env/`, `daemon/`, `backups/`, `file-history/` and
  `~/.claude.json` are machine-local and must never be committed — the last of
  those holds credentials. chezmoi owns the files once split, per the layering
  rule in `AGENTS.md`; the topic does not template them. Two hazards worth
  knowing before starting: the VS Code extension, the JetBrains plugin and the
  desktop app all write `~/.claude/`, so the directory is not Claude Code's
  alone; and `apps/opencode` already owns `~/.agents/skills` via dotagents,
  which Claude auto-loads, so nothing here may write skills. Done when the
  portable files deploy from the chezmoi source on a fresh machine, `chezmoi
  status` is clean afterwards, and no machine-local state or credential has
  entered git.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->
2026-11-12 (opencode-claude-credential-helper): Delivered the credential-profile slice in `23e5d52` (`agent/claude_credential_helper`, merged at `f430e586`). Direct `claude` selects `~/.claude-direct`; `claude-lore` preserves the gateway profile. The direct settings also clear inherited provider variables for direct subprocesses, such as Skillet's harness. No secrets entered git. 25 focused tests passed, plus ruff, pyrefly, shellcheck and doc links. Native direct OAuth reports `authMethod=claude.ai`; a real request returned `OK`; the deployed wrapper selects the direct profile. The remaining broader portable-settings migration is still open in this task. GUI processes with no shell environment are not verified by these tests.
<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Direct OAuth and explicit Lore gateway credentials are separate profiles. The profile selection is deployed and verified; the full portable `~/.claude/` migration remains To Do. Related `structure-authoring` evals use direct OAuth successfully but scored 1/3 overall with zero measured lift; those results stay with the library's behavioral work, not this credential fix.
<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done
<!-- DOD:BEGIN -->
<!-- DOD:END -->

## Run History
<!-- SECTION:RUN_HISTORY:BEGIN -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-78d2c2eb8c6741fe805d2b93e125586e
type: claim_task
actor: opencode-claude-credential-helper
timestamp: '2026-11-10T22:56:52.015994Z'
result: succeeded
task_id: DOT-140
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '3600'
```
Portable Claude credential profiles: direct OAuth default with explicit Lore profile and fail-closed API helper
<!-- RUN_HISTORY_ENTRY:END -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-4d932456190c4b11b7e76e328a162390
type: release_task
actor: opencode-claude-credential-helper
timestamp: '2026-11-12T02:48:50.434669Z'
result: succeeded
task_id: DOT-140
from_status: inprogress
to_status: todo
```
Direct OAuth and real request verified; remaining broader profile/settings migration needs a fresh task and worktree
<!-- RUN_HISTORY_ENTRY:END -->
<!-- SECTION:RUN_HISTORY:END -->
