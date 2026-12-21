---
id: DOT-484
title: Document how a PR's CI verdict arrives (branch-sync dispatch, action_required,
  concurrency)
status: To Do
created_date: 2026-12-21 02:45
labels:
- process
priority: medium
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
A PR's CI status is confusing to read: pull_request runs sit `action_required`
with 0s after branch-sync's bot pushes, branch-sync dispatches a
`workflow_dispatch` Tests run on the new head, and concurrency cancels
superseded dispatched runs as main moves. `gh pr checks` can look pending while
the real dispatched run is what executes. Retro item 3.

Ship:

- A short docs/AGENTS note explaining the mechanism and the reading recipe
  (`gh run list --branch <branch> --workflow Tests`, newest `workflow_dispatch`
  run; `gh run watch`; `action_required` means held for approval, not running).

Constraints:

- Documentation only; do not change branch-sync workflows (DOT-434 / PR #217
  own the stopgap; APT-59 owns the template fix).
- Link DOT-434 and DOT-481.

Related: DOT-434, DOT-481, DOT-482, PR #241.
Decision record 2026-12-18: approved retro item 3.

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 AGENTS.md § Commands (or the linked doc) explains action_required, the branch-sync workflow_dispatch run, and concurrency cancellation with the reading commands.
- [ ] #2 The note points at DOT-434 for the branch-sync stopgap and does not modify workflow code.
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
