---
id: DOT-459
title: 'Retro: address PR #203 findings — branch-sync queue check, opencode commands,
  AGENTS.md pointers'
status: To Do
created_date: 2026-12-19 17:35
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Session retro for the contextual /resume command work (PR #203) produced three dotfiles changes the author approved: the pre-push branch-sync check only detects textual conflicts and missed a duplicate-task-id merge; the OpenCode commands directory and its built-in slash-name collisions are undocumented; and AGENTS.md has grown past 1,000 lines by keeping reference detail that belongs in docs/. A companion change adds the git commit -o rename caveat to the commit-hygiene skill in ai-prompt-library.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The pre-push branch-sync check refuses a branch whose simulated merge tree contains duplicate backlog task ids, with a test proven to fail against a broken copy.
- [ ] #2 The opencode topic README documents ~/.config/opencode/commands/ (chezmoi-owned), the built-in slash-name collision trap and its one-line check.
- [ ] #3 AGENTS.md keeps binding rules and navigation pointers while reference detail moves to docs/; the docs link and conventions tests pass.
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
