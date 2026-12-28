---
id: DOT-528
title: Add macOS support to the orca topic (Homebrew cask)
status: To Do
created_date: 2026-12-28 06:43
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
apps/orca (created 2026-12-28) ships Debian-only: it installs the Orca desktop
app from the AppImage release artifact and wires it into the Linux desktop.
Upstream publishes macOS builds two ways — a DMG download and a Homebrew cask
(`brew install --cask stablyai/orca/orca`); the cask is the manager this repo
uses for macOS GUI apps, and `apps/homebrew`'s cask pass already upgrades
casks, so a cask topic needs no upgrade logic of its own.

Why: the author asked for Orca on the fleet; Linux landed first and the macOS
half was deliberately split out as this followup ticket.

Ship:

- `topic_os` on `apps/orca` gains `Darwin`, with an install path that uses
  `community.general.homebrew_cask` (tap `stablyai/orca`) and leaves the
  Linux AppImage path untouched
- `remove.yaml` gains the matching cask uninstall for Darwin
- the topic's README and CHANGELOG record the cask choice and the tap name

Constraints:

- follow docs/TOPICS.md: homebrew-cask topics must define `homebrew_prefix`
  and `user_appdir` in their standalone playbook (managers.yaml playbook_vars)
- casks are macOS-only — keep `topic_requires` free of anything Debian cannot
  resolve; the existing Linux install path must keep passing its tests

Decision record: author-directed 2026-12-28 — macOS support as a followup
ticket rather than in the first topic change.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `backlog-py task show DOT-528` shows status To Do with no blocked dependency
- [ ] #2 `grep topic_os home/dotfiles/apps/orca/topic.yml` lists both `Darwin` and `Debian` after the change lands
- [ ] #3 `ansible-playbook home/dotfiles/apps/orca/playbook.yaml --syntax-check` exits 0
- [ ] #4 the Darwin install path appears in `apps/orca/tasks/` and the Linux AppImage tasks are unchanged apart from any `when:` guards the split needs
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
