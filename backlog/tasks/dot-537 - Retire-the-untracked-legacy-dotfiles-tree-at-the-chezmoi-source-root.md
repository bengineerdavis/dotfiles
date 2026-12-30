---
id: DOT-537
title: Retire the untracked legacy dotfiles tree at the chezmoi source root
status: To Do
created_date: 2026-12-30 06:21
labels:
- chezmoi
- hygiene
priority: low
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: the 2026-10-28 payload move (e9fe86b89) left an untracked dotfiles/ tree at the chezmoi source root (~/.local/share/chezmoi/dotfiles). It holds only an empty apps/ollama/files/__pycache__ and roles/restart-stale/filter_plugins/__pycache__ with two stale .pyc files - no source, no config. The author walked into it while checking topic presence, saw one topic (ollama) instead of the fleet, and read the fleet as missing. It is referenced by nothing: not git-tracked, not chezmoi-managed (non-payload), not referenced by any script or doc (grepped).

Ship:

- the legacy tree removed from the working tree (untracked, so no commit changes it)
- the topic-presence confusion recorded so the next reader knows the real trees: payload home/dotfiles (42 topics, source), deployed ~/dotfiles (41 until the ansible-layer apply lands agentsview)

Constraints:

- investigated before removal per AGENTS.md: nothing of value inside (empty dirs plus two compiled caches)
- no deletion of tracked content; if anything real turns up mid-removal, stop and surface
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 test -d ~/.local/share/chezmoi/dotfiles exits nonzero after removal
- [ ] #2 the removal removed nothing tracked: git status --porcelain is clean afterwards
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
