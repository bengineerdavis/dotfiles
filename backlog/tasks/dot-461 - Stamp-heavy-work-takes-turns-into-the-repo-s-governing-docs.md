---
id: DOT-461
title: Stamp heavy-work-takes-turns into the repo's governing docs
status: To Do
created_date: 2026-12-20 22:37
updated_date: 2026-12-20 22:38
orchestration:
  status_key: inprogress
  lease_owner: opencode-session-dot-461
  lease_expires_at: '2026-12-21T22:00:42.168544Z'
  version: 1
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

- [ ] #1 PRD.md carries the purpose-expansion paragraph naming the testing-and-development ground idea
- [ ] #2 AGENTS.md states the principle, named heavy-work-takes-turns, with the mechanism sentence
- [ ] #3 docs/GLOSSARY.md defines the mechanism term and cross-references consumer/provisioner
- [ ] #4 skillet validate . exits 0 and the doc-link/doc-integrity tests pass (docs-only merge gate)
- [ ] #5 None of the three docs uses guard in the principle's name (grep evidence)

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

<!-- SECTION:RUN_HISTORY:END -->
