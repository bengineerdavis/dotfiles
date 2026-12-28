---
id: DOT-432
title: Make loreai disable clean for opencode, document topic test classes, and add
  VM environment previews
status: To Do
created_date: 2026-12-17 02:58
orchestration:
  status_key: inprogress
  version: 5
  lease_owner: opencode@pop-os
  lease_expires_at: '2026-12-28T01:36:04.470504Z'
updated_date: 2026-12-21 02:49
references:
- https://github.com/bengineerdavis/dotfiles/pull/218
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: PR #218 merged the decision-8 policy docs, disposal cleanup, host tests
and both loreai Lima scenarios, and commit `5ff316a3c` stopped teardown from
running `opencode plugin remove` (decision-9). Three gaps remain against
decision-8/decision-9:

- `remove.yaml` still swallows `lore setup undo` failures with
  `failed_when: false` (line 86) and only prints "skipped", although
  decision-8/spec requires teardown failures to surface. Its closing debug
  message still claims removal deleted the opencode plugin registration.
- Decision-9's chosen registration path is not implemented: the opencode
  template and `apps/loreai/contribs/opencode.config.json` still use the
  singular `plugin` key (empty), so the enabled render does not list
  `@loreai/opencode` under `plugins`; `opencode plugin add` still edits the
  deployed `opencode.jsonc` in place, which decision-9 and DOT-447 settled
  against.
- Both Lima scenarios passed before `5ff316a3c` and need re-running against
  the final behavior (render drops routes/plugins, no `plugin remove`,
  package cache removed, stale service restarted, preserved memory kept,
  guest destroyed).

Ship:

- `remove.yaml` surfaces real `lore setup undo` failures instead of
  `failed_when: false`, stays idempotent when the binary or agents are
  absent, and its debug output accurately states what removal did and what
  chezmoi's render drops; fixture test for a failing undo and mutation.
- Implement decision-9's registration path: render `plugins` through the
  opencode template/contrib (enabled lists `@loreai/opencode`, absent omits
  routes/plugin), keep config chezmoi-owned, and have `plugin add` run only
  to download (byte-identical rendered file after add). Render tests for
  both states and a regression test proving the file is unchanged;
  mutation.
- Update and re-run `debian-lima` and `debian-lima-opencode` for the final
  contract; record the results and that no VM remains.
- Update loreai README/comments/changelog and policy references touched by
  the above so they match decision-8/decision-9.

Constraints:

- decision-9: each topic owns its chezmoi paths; loreai never runs
  `opencode plugin remove` against a rendered file and never edits
  `.chezmoiignore` or templates at run time.
- Preserved Lore data (`~/.local/share/lore`, `~/.lore`) stays and is
  printed with the purge command.
- Disposable Lima guests only; no host credentials, LLM inference, host
  chezmoi apply, or host service changes.
- Other decision-9 items are separate: DOT-448 (env.zsh upgrade), DOT-449
  (binary probe), DOT-450 (no-agent warning), DOT-451..454
  (ownership/scoped apply/remove order), DOT-457/458 (state/map). Do not
  duplicate them; add references/dependencies if a change touches them.
- Already landed in PR #218: decision-8 spec/TOPICS/GLOSSARY, removal cache
  and legacy cleanup, stale-service check, host tests and both VM scenario
  skeletons; follow-ups DOT-435/436/437 exist.
- Touches deployed-tree files: PR + human review.

Decision record: agreed with the author 2026-12-16 (decision-8) and
2026-12-18 (decision-9, settled by DOT-447): render `plugins`, run `plugin
add` only to download, never `plugin remove` against the rendered file.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `remove.yaml` surfaces a failing `lore setup undo` (no `failed_when: false`), stays idempotent when binary/agents are absent, and prints accurate removal/preservation output; a fixture test fails against the swallowed-failure version
- [ ] #2 The opencode template/contrib render `plugins` with `@loreai/opencode` when enabled and omit it when absent; `opencode plugin add` leaves the rendered `opencode.jsonc` byte-identical; render/byte-identity tests were seen to fail against the current singular/empty registration
- [ ] #3 Updated `debian-lima` and `debian-lima-opencode` scenarios pass the full molecule lifecycle against the final contract and leave no VM behind; results recorded
- [ ] #4 README/comments/changelog and policy references match decision-8/decision-9 behavior, with no stale "registration removed" wording
- [ ] #5 Full suite, `ruff`, `ansible-lint` on changed Ansible files, and `skillet validate .` pass; unverified gaps stated
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->
**Implementation (2026-12-17)** — branch backlog-DOT-432, PR #218. MVP landed: remove.yaml cleans opencode registration/package cache/empty legacy opencode.json, restarts a stale opencode service and verifies it dropped the plugin, fails on real plugin-removal errors, prints preserved Lore paths loudly with rm -rf, and skips lore stop/undo once the binary is gone. Host tests run the real remove.yaml with Python fixture CLIs; both Lima scenarios (loreai alone and loreai+opencode with pinned opencode v2.5.1) passed full molecule test lifecycles. decision-8 + spec/TOPICS/GLOSSARY aligned; follow-ups DOT-435/436/437 queued. Full suite running; PR awaits review.
**State (2026-12-20)** — PR #218 merged (`24146ec20`); decision-9 change `5ff316a3c` stopped `opencode plugin remove` on teardown. The earlier MVP note is stale on two points: remove.yaml no longer cleans the registration via CLI, and it still swallows `lore setup undo` failures. Task returned to To Do for the remaining gaps above; stale lease released; references and the DOT-453 dependency updated.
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
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-290c17069ca84d9f9b2ea3eca8f99085
type: release_task
actor: opencode@pop-os
timestamp: '2026-12-21T02:49:05.818027Z'
result: succeeded
task_id: DOT-432
from_status: inprogress
to_status: todo
```
stale lease; ticket updated and returned to queue for a fresh session
<!-- RUN_HISTORY_ENTRY:END -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-20b7ab4bcf94457ab34de6626325e43e
type: claim_task
actor: opencode@pop-os
timestamp: '2026-12-28T00:36:04.470563Z'
result: succeeded
task_id: DOT-432
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '3600'
```
continue DOT-432 decision-9 gaps in fresh worktree
<!-- RUN_HISTORY_ENTRY:END -->
<!-- SECTION:RUN_HISTORY:END -->
