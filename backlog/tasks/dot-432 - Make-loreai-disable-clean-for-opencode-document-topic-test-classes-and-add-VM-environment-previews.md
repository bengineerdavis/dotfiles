---
id: DOT-432
title: Make loreai disable clean for opencode, document topic test classes, and add
  VM environment previews
status: In Progress
created_date: 2026-12-17 02:58
orchestration:
  status_key: inprogress
  version: 3
  lease_owner: opencode@L37V3P6GQ3
  lease_expires_at: '2026-12-19T04:42:40.457348Z'
updated_date: 2026-12-17 05:48
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
LoreAI is committed `topics.state.loreai: absent` (DOT-242.2) and the opencode
template skips its contribution when absent, but a full disable is unproven.
`remove.yaml` calls `opencode plugin remove` and `lore setup undo` with
`failed_when: false` and asserts nothing. Isolated probe 2026-12-16 on opencode
v2.2.5: `opencode plugin remove` removes only the config entry and leaves
`~/.cache/opencode/npm/@loreai/opencode@latest/` plus the npm cache; `plugin
add` writes a legacy `opencode.json` using a `plugins` key. The opencode
setup-parity test skips when the `lore` binary is absent (it is on this
machine), the other agent extensions (claude-code, codex, pi, hermes) have no
install/undo tests, and the existing loreai Lima scenario installs loreai
alone, never opencode or a disable/removal impact preview.

Ship:

- Policy in `docs/TOPICS.md` (binding form in `spec.md` where needed): the use
  and edge-case classes every topic addresses — removal reverses every owned
  artifact; no reproducible artifacts left behind; consumers/agents a topic
  configured keep working; topics converge separately and combined; teardown
  failures surface; each agent/plugin extension gets an install/undo test; VM
  integration/e2e scenarios per supported OS preview the topic alone and
  combined with the agents it integrates with.
- LoreAI removal: verify opencode plugin removal without swallowing real
  failures; delete the plugin package cache artifact; clean the legacy empty
  registration file; fix stale `files/opencode/lore-plugin.jsonc` docs.
- Unit tests: run `remove.yaml` against fixtures (undo each agent, opencode
  plugin removal + cache cleanup, idempotent, failure surfaced); render the
  opencode config with loreai absent and assert it stays valid and free of
  lore routes/plugin.
- Opencode-side artifact test: isolated-XDG probe of add/remove/list and the
  plugin cache, recorded as the artifact contract.
- Lima VM scenarios: loreai alone (existing scenario updated) and loreai +
  opencode combined on disposable Debian guests; preview enabled behaviour,
  then disable/remove and prove opencode still works with no lore artifacts
  left and memory data preserved; cleanup leaves no VM.
- Follow-up backlog tasks: update the topic format/template for the edge-case
  classes and roll them to every topic; fleet VM environments per member OS
  (link DOT-255, DOT-318, DOT-271).

Constraints:

- Preserved Lore data (`~/.local/share/lore`, `~/.lore`) is not an artifact;
  keep it and print the purge list.
- VM guests are disposable Lima guests through the shared adapter; no host
  credentials, LLM inference, host chezmoi apply, or host service changes.
- Opencode config stays chezmoi-owned; never rely on the lower-precedence
  `opencode.json` winning.
- `.worktrees/backlog-DOT-431` WIP stays untouched while DOT-431 is parked.
- Touches deployed-tree files and policy: PR + human review, no self-merge.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `docs/TOPICS.md` and `spec.md` record the topic use/edge-case test classes, including removal leaving consumers working and VM integration/e2e per supported OS
- [ ] #2 LoreAI removal cleans the opencode registration and plugin cache, surfaces real failures, and is idempotent; a unit test executes `remove.yaml` and was seen to fail before the fix
- [ ] #3 Opencode config render with loreai absent stays valid and free of lore routes/plugin, and the opencode-side artifact contract is covered by a test
- [ ] #4 Lima VM scenarios preview loreai alone and combined with opencode: enabled works, disable/remove leaves opencode working with no reproducible artifacts, preserved data stays, and the VM is destroyed
- [ ] #5 Follow-up backlog tasks exist for the topic-format/all-topic rollout and fleet VM environments
- [ ] #6 Full suite, `ruff`, `skillet validate .`, and the VM runs pass; anything unverified is stated
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->
**Implementation (2026-12-17)** — branch backlog-DOT-432, PR #218. MVP landed: remove.yaml cleans opencode registration/package cache/empty legacy opencode.json, restarts a stale opencode service and verifies it dropped the plugin, fails on real plugin-removal errors, prints preserved Lore paths loudly with rm -rf, and skips lore stop/undo once the binary is gone. Host tests run the real remove.yaml with Python fixture CLIs; both Lima scenarios (loreai alone and loreai+opencode with pinned opencode v2.5.1) passed full molecule test lifecycles. decision-8 + spec/TOPICS/GLOSSARY aligned; follow-ups DOT-435/436/437 queued. Full suite running; PR awaits review.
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
event_id: run-cd8b5853ac9440f79f5496d47cb5cd3e
type: claim_task
actor: opencode
timestamp: '2026-12-17T02:59:03.832445Z'
result: succeeded
task_id: DOT-432
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '3600'
```
fresh worktree .worktrees/backlog-DOT-432; author approved loreai/opencode removal policy + VM environment tests 2026-12-16
<!-- RUN_HISTORY_ENTRY:END -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-0a3429bc5007464e8ce88d9db84385ea
type: release_task
actor: opencode@L37V3P6GQ3
timestamp: '2026-12-19T00:42:39.758163Z'
result: succeeded
task_id: DOT-432
from_status: inprogress
to_status: todo
```
stale lease (expired 2026-12-17T03:59Z); author-directed takeover
<!-- RUN_HISTORY_ENTRY:END -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-86bf60df9096460fa22c3aa1101378b3
type: claim_task
actor: opencode@L37V3P6GQ3
timestamp: '2026-12-19T00:42:40.457413Z'
result: succeeded
task_id: DOT-432
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '14400'
```
author directed ownership 2026-12-18: land the decision-9 plugin change on PR #218
<!-- RUN_HISTORY_ENTRY:END -->
<!-- SECTION:RUN_HISTORY:END -->
