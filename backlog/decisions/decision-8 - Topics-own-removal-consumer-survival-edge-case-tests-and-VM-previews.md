---
id: decision-8
title: Topics own removal, consumer survival, edge-case tests, and VM previews
date: 2026-12-17 04:31
status: accepted
---

## Context

LoreAI is committed `topics.state.loreai: absent` (DOT-242.2), but
"disable" was not yet complete: `remove.yaml` swallowed `opencode plugin
remove` and `lore setup undo` failures, left the `@loreai/opencode` package
cache and legacy `opencode.json` behind, and could leave a running opencode
service reporting the removed plugin. Measured opencode v2.2.5 (2026-12-16):
`plugin remove` edits only config and preserves other keys; the package cache
stays. `docs/TOPICS.md` carried the CRUD invariant as a contributor rule, but
`spec.md` did not bind removal behaviour, consumer survival, per-agent
extension teardown, or VM testing.

Decision-3 (VM-verify config) required VM checks for destabilizing global
config. This decision generalises that to every topic's test contract and
aligns `docs/TOPICS.md` (explanation and classes) with `spec.md` (binding
behaviour), keeping one normative source per AGENTS.md § Writing.


## Decision

The author ruled 2026-12-16/17:

1. **One normative rule, one explanation.** `spec.md` gains `Behavior: Topics
   — removal leaves consumers working` as the binding requirement.
   `docs/TOPICS.md` § CRUD ownership invariant explains it, links to the
   spec, and lists the use and edge-case test classes every current and new
   topic addresses; it does not restate the SHALLs.
2. **Removal is complete and tested.** A topic reverses every reproducible
   artifact it creates — registrations, packages and caches, services, config
   keys, contributions into other tools — alone or alongside other topics,
   and every coding agent or tool it configured keeps working afterwards.
   Tests check absence through the consumer's own view, not only a removed
   file's path. Teardown failures surface; they are not swallowed behind
   `failed_when: false`. Preserved data is explicit, printed loudly with the
   purge command, and excluded from "artifacts".
3. **Edge-case classes every topic addresses:** fresh install and idempotent
   re-run; upgrade/currency where applicable; teardown reversal and
   idempotence; consumer survival; artifact-absence check via consumer view;
   per-agent/plugin extension install and undo (loreai inventory:
   claude-code, codex, pi, hermes, opencode); state transitions enabled ↔
   absent separately and combined with other topics; failure surfacing; VM
   integration/e2e. Classes that do not apply are stated, not skipped
   silently.
4. **Two test tiers.** Host unit tests stub external CLIs with executable
   fixtures (PATH stubs, stdlib Python where logic exists) for fast,
   hermetic orchestration tests. Real-binary tests — isolated XDG directories
   or a disposable VM guest — prove the actual tool contract (opencode
   add/remove/list, cache and config artifacts) for behaviour that stubs
   cannot establish. A stale running opencode service is in scope: teardown
   detects it, restarts the managed service, re-checks `/api/plugin`, and
   fails loudly if a stale plugin remains rather than silently claiming
   removal.
5. **VM environments are a topic requirement.** Every topic has disposable
   VM integration/e2e coverage on each supported OS the host can run, using
   the shared `apps/lima` Molecule adapter. A topic previews alone first and
   then combined with the agents/tools it integrates with. Fleet-member OS
   environments come from the fleet inventory; macOS cannot be VM-tested on
   the Linux host and is named as an uncovered gap rather than implied.
6. **Rollout is separate.** This change implements the policy and proves it
   for loreai + opencode first. Follow-up backlog tasks update the topic
   format/template and roll the classes to every existing topic; fleet VM
   environment work links DOT-255, DOT-318, DOT-271 and DOT-433.


## Consequences
