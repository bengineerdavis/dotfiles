---
id: DOT-535
title: Land the apps/orca topic from the topic-orca branch
status: To Do
created_date: 2026-12-29 00:08
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

The apps/orca topic (Debian AppImage install, probe hardening, tests) exists on branch topic-orca and has not merged to main. Land it: PR, review, merge, and record the merge in this task. DOT-528 (macOS cask support) stacks on it and is blocked until this is Done.

Ship:

- the topic-orca branch is pushed, opened as a PR, reviewed, and merged
- home/dotfiles/apps/orca exists on main after the merge

Decision record: parent task created 2026-12-28 per roborev review 1819 — DOT-528's blocking edge must be a real queue dependency, not prose.

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [ ] #1 the topic-orca branch is pushed, opened as a PR, reviewed, and merged; the PR number and merge commit are recorded in this task's Final Summary
- [ ] #2 after the merge, `git ls-tree main home/dotfiles/apps/orca` is non-empty — the topic exists on main and DOT-528's dependency edge resolves

<!-- DOT-528 depends on this task; closing it prematurely re-exposes DOT-528 before its base topic exists. -->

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
