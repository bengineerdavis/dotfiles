---
id: DOT-426
title: Document the reset-soft reconciliation for carve-out commits made while a PR
  is open
status: To Do
created_date: 2026-12-15 15:58
labels:
- process
- docs
priority: low
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Measured twice on 2026-12-15: a backlog/ carve-out commit made locally while a PR was open diverged local main from the PR eventual squash commit, and again from the changelog collector follow-up commit. The shared index held another session staged files, so git rebase was unavailable; both cases were reconciled with git reset --soft origin/main plus a git commit -o replay of the queue mutation.

Ship:

- Guidance in the doc that owns branch and queue workflow (AGENTS.md queue carve-out section, or docs/PROCESS.md) naming the trigger, the symptom, the reconciliation recipe, and why rebase is blocked with foreign staged files.

Constraints:

- Plain-language style per AGENTS.md Writing section; explain and link rather than restate spec wording.
- Docs-only change: the merge gate is skillet validate . plus the doc-link/doc-integrity tests.

Author ruling 2026-12-15: record the recipe after the second occurrence.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The doc names the trigger (backlog/ carve-out commit during an open PR), the symptom (fetch-first push rejection or diverged local main), and the git reset --soft origin/main + git commit -o recipe, and states why rebase is unavailable while the index holds another session staged files.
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
