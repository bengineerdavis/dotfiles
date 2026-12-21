---
id: DOT-461
title: Stamp heavy-work-takes-turns into the repo's governing docs
status: To Do
created_date: 2026-12-20 22:37
updated_date: 2026-12-21 21:10
orchestration:
  status_key: complete
  lease_owner: opencode-session-dot-461
  lease_expires_at: '2026-12-21T22:00:42.168544Z'
  version: 3
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

The pytest-busy README states the idea: "This is the classic Unix answer to 'don't run two heavy jobs at once' (flock, GNU sem, task-spooler), built into pytest so that nobody has to remember to use it — including coding agents." The author wants this generalized from a pytest plugin into a guiding principle for this repository's work: how project tasks are designed, how the test suite is designed, and how topic execution is designed. Two pytest suites at once starve the machine (Hypothesis reports deadline failures that are CPU starvation); two topic runs at once have no lock at all today. AGENTS.md line 736 carries the memory-dependent rule ('Run one suite at a time') that the principle replaces.

Ship:

- PRD.md carries a purpose-expansion paragraph: the repository is a testing-and-development ground for agentic-work principles, and heavy-work-takes-turns is the first named instance.
- AGENTS.md states the principle, named heavy-work-takes-turns, with its mechanism: when a recurring constraint has a classic solution, the solution rides in the artifact's default behavior — not in checklists or memory — so nobody, including coding agents, has to remember to apply it; and when a thing builds other things, the builder carries the constraint so everything it stamps inherits it.
- docs/GLOSSARY.md defines the mechanism term and cross-references consumer/provisioner as the existing instance of the constraint.
- The AGENTS.md 'Run one suite at a time' line is updated to point at the principle, pending DOT-431's pytest-busy adoption which mechanizes it.

Constraints:

- The name avoids 'guard' — the author rejected it 2026-12-17 as overloaded (used with hooks) and at best a subset of what the principle implies.
- Docs-only: each mechanism that needs building claims its own task (DOT-431 covers pytest; topic-run serialization is queued only when a real collision happens).
- Placement within AGENTS.md vs docs/ follows whatever DOT-463 settles; until then this task writes to the conventional spots (AGENTS.md rules section, PRD.md, docs/GLOSSARY.md).
- The principle is stamped for every agentic spec-driven project (author directive 2026-12-17); the fleet routing is DOT-462's job, not this task's.

Decision record: Agreed with the author 2026-12-17: principle named heavy-work-takes-turns, mechanism named the-classic-answer-rides-in-the-artifact, docs-only deliverable, fleet routing and placement policy split into DOT-462 and DOT-463.

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [x] #1 PRD.md carries the purpose-expansion paragraph naming the testing-and-development ground idea
- [x] #2 AGENTS.md states the principle, named heavy-work-takes-turns, with the mechanism sentence
- [x] #3 docs/GLOSSARY.md defines the mechanism term and cross-references consumer/provisioner
- [x] #4 skillet validate . exits 0 and the doc-link/doc-integrity tests pass (docs-only merge gate)
- [x] #5 None of the three docs uses guard in the principle's name (grep evidence)

<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->

<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Stamped 2026-12-21 on agent/dot-461 (commits eb7f9dca, b0b619bb, a9897eba): docs/GLOSSARY.md defines heavy-work-takes-turns and cross-references consumer/provisioner; PRD.md gains What-it-is-also-for naming the testing-and-development ground; AGENTS.md fast-loop comment names the principle and points at DOT-431. Docs-only gate: skillet validate exit 0; tests/docs+policy 67 passed, 2 failed = documented baseline pair (test_lore_md_rules_survive, red on pristine trunk). AC5 grep: no 'guard' in any added line.
<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done

<!-- DOD:BEGIN -->

<!-- DOD:END -->

## Run History

<!-- SECTION:RUN_HISTORY:BEGIN -->

<!-- Claim push-pending: claimed by opencode-session-dot-461 on the shared checkout at 2026-12-21T21:00Z; the push to origin awaits the author (agents are push-denied). Shared checkout is main, ahead 5 / behind 120 while another session reconciles its own backlog commits. -->

<!-- RUN_HISTORY_ENTRY:BEGIN -->

```yaml
event_id: run-3a5e7c64077b44739e5f623bb13566c2
type: claim_task
actor: opencode-session-dot-461
timestamp: '2026-12-21T21:00:42.168597Z'
result: succeeded
task_id: DOT-461
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '3600'
```

<!-- RUN_HISTORY_ENTRY:END -->

<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-dd22234de1f84cfc9718314e45ca846a
type: transition_task
actor: opencode-session-dot-461
timestamp: '2026-12-21T21:10:04.912891Z'
result: succeeded
task_id: DOT-461
from_status: inprogress
to_status: review
```
docs stamped on agent/dot-461: glossary eb7f9dca, PRD b0b619bb, AGENTS+changelog a9897eba; PR next
<!-- RUN_HISTORY_ENTRY:END -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-903d6c2b509b456b801df267a31da285
type: transition_task
actor: opencode-session-dot-461
timestamp: '2026-12-21T21:10:38.087530Z'
result: succeeded
task_id: DOT-461
from_status: review
to_status: complete
```
docs stamped on agent/dot-461: glossary eb7f9dca, PRD b0b619bb, AGENTS+changelog a9897eba; branch push + PR pending author
<!-- RUN_HISTORY_ENTRY:END -->
<!-- SECTION:RUN_HISTORY:END -->
