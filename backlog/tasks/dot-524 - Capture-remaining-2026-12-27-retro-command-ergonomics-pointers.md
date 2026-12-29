---
id: DOT-524
title: Capture remaining 2026-12-27 retro command-ergonomics pointers
status: To Do
created_date: 2026-12-28 00:48
labels:
- docs
priority: low
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: The 2026-12-27 retro logged tool/command friction not already covered by DOT-514/515/516/429: worktree shell writes to ~/.cache/tmp/opencode were rejected twice with permission.rejected external_directory while worktree .scratch worked; a zsh special path= variable overwrote PATH; double-quoted backticks in backlog-py task create --ac executed roborev doctor and injected stdout into DOT-506 AC #1; git commit -o fails on untracked files; claim lease expiry lacked a renew path. DOT-516 covers some steering one-liners; this task captures the remaining navigation/skill pointers without growing AGENTS.md.

Ship:

- Add a concise navigation note to docs/WORKTREES.md that worktree shell scratch/handoff files belong in the worktree-local .scratch/ because external temp dirs may be permission-denied from a worktree.
- Record the remaining out-of-repo skill/tool follow-ups as notes/references where their owners live (backlog-task skill: use single-quoted heredoc/single quotes for --ac; commit-hygiene skill: git add untracked before git commit -o; backlog-py lease renew or same-owner reclaim; shell snippets avoid zsh-special path= and prefer bash where configured).
- Keep tests/docs convention checks green; do not restate AGENTS.md sections or add a new static lint for shell history.

Constraints:

- Dotfiles docs change branches and PRs; do not edit deployed home or user-global skills without their owning repo's flow; cross-repo changes need author direction.
- DOT-429 owns expired-lease supersession upstream; DOT-514/515/516 own push-gate/prompt/steering items; do not duplicate them.
- Low-priority pointers only; no new mechanism/build.

Related: DOT-429, DOT-514, DOT-515, DOT-516, DOT-523.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 docs/WORKTREES.md carries a concise pointer that worktree scratch files use local .scratch/ because external temp dirs may be permission-denied
- [ ] #2 Remaining skill/tool follow-ups (backlog-task quoting, commit-hygiene untracked add, lease renew, bash/path= shell note) are recorded with their owning locations without duplicating DOT-429/514/515/516
- [ ] #3 docs convention tests pass and no AGENTS.md restatement is added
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
