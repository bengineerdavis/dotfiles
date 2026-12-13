---
id: DOT-411
title: Add per-machine topic enablement so a removed topic stays removed
status: Done
created_date: 2026-12-10 04:41
labels:
- topics
- ansible
- chezmoi
priority: high
orchestration:
  status_key: inprogress
  lease_owner: opencode
  lease_expires_at: '2026-12-10T05:42:03.331156Z'
  version: 1
updated_date: 2026-12-13 16:23
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The loreai teardown removes what the role installed, but the topic stays in apps/ and the parent playbook reinstalls it on the next provision; the chezmoi payload also re-injects the topic's runtime config. A per-machine enablement state is needed so run-role.sh <topic> remove is durable and install reverses it, for every topic.

Ship:

- topic-state (Python stdlib) records disabled topics in ~/.local/state/dotfiles/topics.json; absent file means all topics enabled.
- run-role.sh calls topic-state disable before remove andtopic-state enable before install/provision; upgrade leaves state alone; the parent playbook's --tags remove does not write state.
- The parent playbook loads the state and passes it to topic-resolution; disabled topics are excluded from topics_in_run (except under --tags remove), and provides_map_run excludes them.
- dot_config/opencode/opencode.jsonc.tmpl gates the loreai fragment on the state, replacing the .disabled rename.
- claude-lore fails clearly when the lore binary is absent.
- docs/TOPICS.md documents the state file, the verbs, and the dependency consequence.
- loreai is disabled on this machine as the first consumer.

Constraints:

- State is machine-local under XDG state, never committed.
- The topic source stays in the payload so enable can reinstall it; only installed artifacts and injected runtime config are removed.
- Malformed state fails loud; an unknown topic name in the state reports, not silently ignores.
- run-role.sh <topic> remove remains idempotent.
- Both macOS and Debian are targets.

Agreed with the maintainer 2026-12-09: a removed topic stays removed on that machine, and the topic source remains for later reinstall.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 topic-state disable/enable/list/check are idempotent and covered by pytest.
- [x] #2 run-role.sh remove marks the topic disabled before running the role; install and provision mark it enabled; upgrade leaves state unchanged.
- [x] #3 topic-resolution excludes disabled topics from topics_in_run and provides_map_run, except under --tags remove, with tests under tests/topic_resolution.
- [x] #4 The opencode template renders zero 127.0.0.1:3207 routes when loreai is disabled and the expected routes when enabled, with a test proving both.
- [x] #5 claude-lore returns a clear failure naming the disabled topic when the lore binary is absent.
- [x] #6 docs/TOPICS.md documents the state file, verbs, and dependency consequence; skillet validate passes and the suite's failure list matches the origin/main baseline plus the DOT-367-blocked node.
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->
PR #210 (branch dot-411-topic-state) implements the mechanism: topic-state, playbook pre-task + report, topic-resolution filtering, durable run-role verbs, opencode template gate, claude-lore guard, docs, changelog. Full suite: 9 failed / 1807 passed / 25 skipped; a pristine origin/main baseline has the same 8 failures, and the 9th is the new claude-lore absent-path node blocked by DOT-367 (zsh missing from the fixture PATH; proved by a real-shell probe). Machine state not yet written: after merge, from main, run 'bash home/dotfiles/executable_topic-state disable loreai', then discard the shared checkout's holding rename of lore-plugin.jsonc. Or apply, then 'run-role.sh loreai remove' (repeats the idempotent teardown and records the state).
Closed 2026-12-13: PR #210 merged 2026-12-12. The machine now carries machines.yml topics.state.loreai=absent and the local state file disabled; opencode renders 0 routes. The all-topics extension landed separately via DOT-242.2/PR #212 (declarative state, combined resolver, contributions, zsh gating).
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
event_id: run-a75389400206420a99d1747f8c64811f
type: claim_task
actor: opencode
timestamp: '2026-12-10T04:42:03.331208Z'
result: succeeded
task_id: DOT-411
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '3600'
```
implement per-machine topic enablement
<!-- RUN_HISTORY_ENTRY:END -->
<!-- SECTION:RUN_HISTORY:END -->
