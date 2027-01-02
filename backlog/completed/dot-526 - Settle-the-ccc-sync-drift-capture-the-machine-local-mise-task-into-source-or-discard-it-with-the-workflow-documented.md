---
id: DOT-526
title: 'Settle the ccc-sync drift: capture the machine-local mise task into source
  or discard it with the workflow documented'
status: Done
created_date: 2026-12-28 01:05
labels:
- mise
- chezmoi
priority: medium
orchestration:
  status_key: todo
  version: 2
updated_date: 2027-01-01 20:02
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Measured 2026-12-18: ~/.config/mise/config.toml (the live, chezmoi-managed copy) carries a machine-local [tasks.ccc-sync] block the source lacks - a mise task running `uv tool install --editable --force /home/bdavis/code/projects/personal/templates/copier-cat`. The block holds a machine-specific absolute path, the exact shape AGENTS.md Machine-specific values forbids baking in, and any chezmoi apply of that target deletes it silently (the capture-before-apply trap recorded in 1285effad).

Ship:

- The decision, recorded: capture into source (the path resolved by the owning layer - a .tmpl with the home-dir templated) or discard with the workflow documented in the copier-cat project.
- The corresponding source change.
- A clean-drift proof: czd on the live config exits 0 after the author applies.

Constraints:

- Machine-specific values are resolved, never written out (AGENTS.md Machine-specific values).
- One concern per layer: the mise task belongs in the mise config; the copier-cat project owns its own workflow docs.
- No apply without the author approval (the standing rule).

Surfaced 2026-12-18 during the whisperx lifecycle apply verification; author directed queueing 2026-12-19.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The decision (capture or discard) is recorded with its reasoning and a date, in an ADR or the task record.
- [x] #2 The source state matches the decision: a templated entry exists in the mise config source, or the block is gone from the live config and the workflow is documented where the copier-cat template lives.
- [x] #3 After the author applies, czd ~/.config/mise/config.toml exits 0 - apply no longer destroys anything.
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->
DECISION (2027-01-01, author ruling): DISCARD. The ccc refresh is a
project-specific workflow, not a global mise install — the global config
stays generic and the workflow lives where the working copy lives.

Shipped:
- copier-cat e692a5b: `mise run install-cli` task in its own mise.toml
  (editable uv tool install, `dir = "{{config_root}}"` so no machine-specific
  path exists anywhere) + README "Install the CLI" section stating there is
  deliberately no global mise task. Verified: task installs both entry
  points (ccc, copier-cat) from the repo root and from a subdirectory.
- No chezmoi source change needed: the source config already lacks the
  block, which IS the discard decision's source state.

COMPLETED (supersedes the earlier pending note — roborev 2112/2113): the
author-approved apply ran 2027-01-01, deleting the live-only block (the
intended outcome, not loss) and landing DOT-410's shim-form dotagents
tasks; czd on the target exits 0. AC #2's discard branch (block gone from
the live config AND workflow documented) was fully satisfied only after
that apply — the checklist above records the final state.
<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Settled 2027-01-01. Decision: DISCARD (author ruling) — the ccc refresh is
a project-specific workflow, not a global mise install. copier-cat e692a5b
owns it (mise run install-cli, path resolved at runtime via
{{config_root}}, README documents the deliberate absence of a global
task). AC #3 proven after the author's approved apply:
`chezmoi apply --force ~/.config/mise/config.toml` exit 0 (the --force
covers the MM confirmation prompt — every byte of drift was inventoried
first, discard-by-ruling), czd on the target exits 0. The apply also
landed DOT-410's shim-form dotagents tasks the live copy had been missing.
Live config verified: zero ccc-sync occurrences, dotagents --user form at
lines 263/267. Record commits 04041a68a + this close-out ride the
push-pending wave.
<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done
<!-- DOD:BEGIN -->
<!-- DOD:END -->

## Run History
<!-- SECTION:RUN_HISTORY:BEGIN -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-9bac9cdf340d478eaacb1319a06c0cbb
type: claim_task
actor: ses_d68f32276ffe4Xb4zrAA7P5Bss
timestamp: '2027-01-01T17:47:29.481891Z'
result: succeeded
task_id: DOT-526
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '3600'
```
Drift settle: capture the machine-local mise ccc-sync task into source (templated) or discard with the workflow documented. Claimed by the closeout session as the next lane; its worktree is prepared so the targeted apply's held surface (the drift itself) resolves here. 2027-01-01.

Claim committed locally on main as c51568ff3 and PUSH-PENDING: this lease
exists only on bdavis@pop-os until the other session's next push wave
publishes it — re-verify the claim from the queue before acting from any
other machine. (roborev 2044)
<!-- RUN_HISTORY_ENTRY:END -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-475dc9d975b2489da5d684322b1c01e4
type: release_task
actor: ses_d68f32276ffe4Xb4zrAA7P5Bss
timestamp: '2027-01-01T20:03:38.917647Z'
result: succeeded
task_id: DOT-526
from_status: inprogress
to_status: todo
```
<!-- RUN_HISTORY_ENTRY:END -->
<!-- SECTION:RUN_HISTORY:END -->
