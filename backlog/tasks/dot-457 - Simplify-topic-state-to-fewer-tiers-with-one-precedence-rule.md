---
id: DOT-457
title: Simplify topic state to fewer tiers with one precedence rule
status: To Do
created_date: 2026-12-19 00:23
labels:
- refactor
priority: high
orchestration:
  status_key: inprogress
  lease_owner: opencode@L37V3P6GQ3
  lease_expires_at: '2026-12-21T02:37:14.861352Z'
  version: 1
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

Topic state has three tiers today: fleet-wide `topics.state` and per-host `machines.<host>.topics.state` in `machines.yml` (committed), plus the machine-local `topics.json` disabled list. Three copies of the merge logic read them (`dot_zshrc.tmpl:5-23`, `opencode.jsonc.tmpl:45-90`, `playbook.yaml:117-182`). When `topics.json` exists it replaces the committed absent set wholesale, so a committed `absent` silently reverts to enabled on any machine that ever ran `topic-state`.

Ship:

- an ADR choosing the tiers that remain and one per-topic precedence rule
- `machines.yml` and `topics.json` migrated to that shape, with `topic-state` writing it
- `docs/TOPICS.md` § Per-machine topic enablement updated

Constraints:

- a behaviour change: the author decides the shape before any code
- the three existing readers keep working until DOT-458 replaces them
- every disagreement between tiers stays reported, never silent

Agreed with the author 2026-12-18: simplify the state model first (C), then build one reader (A).

Shape chosen by the author 2026-12-18 (Q24, option a): two tiers compared topic by topic. Committed fleet intent stays in `machines.yml` `topics.state`; the machine-local file holds per-topic values (`{"state": {"<topic>": "absent"}}`) instead of a disabled list; a local value for a topic wins over the committed value for that topic; unlisted topics are `latest`. The per-host committed tier (`machines.<host>.topics.state`) is dropped: unused today, and the `machines.yml` key rule forbids this Mac's serial hostname.

Commands chosen by the author 2026-12-20 (option a): `topic-state enable <topic>` writes `latest`, an explicit enable that survives a committed `absent`; `topic-state disable <topic>` writes `absent`; a new `topic-state clear <topic>` removes the local entry so the topic follows the fleet. Rejected: `enable` removing the entry (no way to enable against a committed `absent`), and `enable --follow` (a command named enable that can uninstall). The state file holds intent only; whether a tool is installed is probed on every run, never stored.

Prior-art notes (local scratch on L37V3P6GQ3, not committed; the ADR carries the citations): `.worktrees/topic-map-research/.scratch/research_notes/Topic map schema/state-precedence.md` (Ansible, Hiera, Salt and chezmoi all merge per key; the Q24 shape matches Hiera `hash` and Salt `recurse`).

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [ ] #1 An ADR records the remaining tiers and the precedence rule
- [ ] #2 machines.yml, topics.json and topic-state use the new shape, with a test seen to fail
- [ ] #3 docs/TOPICS.md describes the new model

<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->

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
event_id: run-11ab5ceaa63b47e4a67b34a5f8011b1c
type: claim_task
actor: opencode@L37V3P6GQ3
timestamp: '2026-12-20T22:37:14.861412Z'
result: succeeded
task_id: DOT-457
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '14400'
```
author directed 2026-12-20
<!-- RUN_HISTORY_ENTRY:END -->
<!-- SECTION:RUN_HISTORY:END -->
