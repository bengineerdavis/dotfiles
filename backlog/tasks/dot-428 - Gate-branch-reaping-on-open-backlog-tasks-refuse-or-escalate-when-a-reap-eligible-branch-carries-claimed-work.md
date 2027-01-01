---
id: DOT-428
title: 'Gate branch reaping on open backlog tasks: refuse or escalate when a reap-eligible branch carries claimed work'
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
- [ ] #2 A branch with no matching open task reaps unchanged ONLY when none of the blockers below exist — an open PR on the branch, a dirty worktree, or a lapsed-but-recent lease all stop the reap even without a task match.
- [ ] #3 The check runs at reap time or on a cadence automatically, not from agent memory.
- [ ] #4 A lapsed/stale lease is treated as evidence of recent ownership, matched against a grace window, not read as free.
- [ ] #5 An open PR whose head is the branch blocks reaping.
- [ ] #6 A dirty worktree (uncommitted or untracked files) blocks reaping regardless of task state.
- [ ] #7 The pre-removal stash discipline holds: untracked files are diffed across worktrees before any force-removal.

<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->

Second incident, 2026-12-31/2027-01-01 (the DOT-529 session): the worktree
cleanup pass (session `opencode-glm`) force-removed
`.worktrees/backlog-DOT-529` while owned — 9 files / 581 lines of
uncommitted implementation inside. The lease had **lapsed** (TTL expiry),
so a claim-only lookup would have passed the reap; only the reaper's
pre-removal stash saved the work (recovered byte-identical from
`stash@{7}`). Sharpened requirements for the gate:

- a lapsed/stale lease is evidence of recent ownership, not freedom —
  match it within a grace window instead of reading it as "free"
- an open PR whose head is the branch blocks reaping
- a dirty worktree (uncommitted or untracked files) blocks reaping
  regardless of task state
- the pre-removal stash discipline stays mandatory: diff untracked files
  across worktrees BEFORE any force-removal (the DOT-510 rule held here)

<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done

<!-- DOD:BEGIN -->

<!-- DOD:END -->
