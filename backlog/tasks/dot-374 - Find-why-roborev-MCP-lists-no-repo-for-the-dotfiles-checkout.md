---
id: DOT-374
title: Find why roborev MCP lists no repo for the dotfiles checkout
status: To Do
created_date: 2026-11-17 20:46
labels:
- bug
updated_date: 2026-12-27 00:53
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`roborev_list_repos` (MCP) returned no repositories for prefix /Users/ben.davis/.local/share/chezmoi on 2026-11-17, while the CLI `roborev repo list` shows `dotfiles` at that path. The review skills require MCP polling, so agents fall back to the CLI and sleep loops.

Ship:

- the root cause, reproduced with one MCP call and one CLI call
- a fix in local config, or an upstream issue draft for the author to approve

Constraints:

- upstream issues need author approval before filing
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The reproduction and root cause are recorded in the notes
- [ ] #2 roborev_list_repos returns the dotfiles repo, or an approved upstream issue is linked
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->
2026-12-26 reproduction on this Linux host, roborev v0.79.0: roborev_list_repos() with no prefix returns all 9 repositories including dotfiles (864 jobs); prefix='/home/bdavis/.local/share/chezmoi' returns []; trailing slash and '/.' also return []; prefix='/home/bdavis/.local/share' returns [dotfiles]; prefix='/home/bdavis/code' returns 7; prefix='/home/bdavis' returns 9; prefix='dotfiles' returns []. CLI roborev repo list/show dotfiles both succeed and show the same root_path. The MCP prefix filter behaves as a strict-descendant match instead of the documented 'root path starts with this prefix'; workaround: call roborev_list_repos() unbounded and match root_path, or pass a parent prefix. This narrows the root cause; upstream issue still needs an author-approved draft.
<!-- SECTION:IMPLEMENTATION_NOTES:END -->
## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done
<!-- DOD:BEGIN -->
<!-- DOD:END -->
