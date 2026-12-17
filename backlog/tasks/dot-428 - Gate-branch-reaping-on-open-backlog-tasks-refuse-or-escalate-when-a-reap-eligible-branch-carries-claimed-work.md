---
id: DOT-428
title: 'Gate branch reaping on open backlog tasks: refuse or escalate when a reap-eligible
  branch carries claimed work'
status: To Do
created_date: 2026-12-17 02:37
labels:
- git
- automation
priority: high
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Measured 2026-12-15: DOT-280 complete implementation (config drop, lifecycle uninstall, stub-mise tests, PR body; full suite green 2026-10-30) was reaped with branch agent/mise-remove-whisperx after the DOT-286 30-day window expired 2026-12-09 with no signal, while the task board still showed in-progress with passing tests. A later session found the loss only by repo-wide grep and redid criterion #1.

Ship:

- A reap-time cross-reference in the existing branch-hygiene tooling or a CI job: for each reap-eligible branch, look up open backlog tasks and orchestration claims naming the branch or its files, and refuse or demand explicit author override on a match.
- A report line per skipped branch naming the task id, so an override is made with information.

Constraints:

- Reaping stays author-executed; the gate changes what tooling reports and refuses, not who decides.
- Build where the repo already runs checks (CI workflow or the DOT-286 hygiene script) rather than a new standalone tool.

Related: DOT-286 (reap reporting), DOT-426 (carve-out reconciliation docs). Author directed 2026-12-16.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Reaping a branch that carries work for an open task fails, or halts for explicit author approval, naming the task id.
- [ ] #2 Branches with no matching open task reap unchanged - the gate adds no friction to the clean path.
- [ ] #3 The check runs at reap time or on a cadence automatically, not from agent memory.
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
