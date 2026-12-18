---
id: DOT-451
title: Declare each topic's chezmoi files in topic_chezmoi and move topic-state into
  a shared partial
status: To Do
created_date: 2026-12-18 03:31
priority: high
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
decision-9 makes every deployed path belong to one topic. Nothing declares that today, and the topic-state logic is inline in `opencode.jsonc.tmpl:45-73`.

Ship:

- `topic_chezmoi:` in the topic.yml schema: files only, each tagged rendered, seeded, patched or human-owned
- `.chezmoitemplates/topic-state`, replacing the inline logic in `opencode.jsonc.tmpl`
- a declaration test: every listed template is guarded, no path is listed twice, no seeded or patched path is in `.chezmoiremove`, every `contribs/<host>.<point>.<ext>` names a real topic
- `docs/TOPICS.md` documents the key

Constraints:

- the opencode render output is byte-identical before and after the partial move
- decision-9
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 topic.yml accepts topic_chezmoi with the four ownership types
- [ ] #2 opencode.jsonc.tmpl uses the shared partial and renders byte-identically
- [ ] #3 The declaration test passes and was seen to fail on each rule
- [ ] #4 docs/TOPICS.md documents topic_chezmoi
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
