---
id: DOT-528
title: Add macOS support to the orca topic (Homebrew cask)
status: To Do
created_date: 2026-12-28 06:43
dependencies:
  - DOT-535
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

apps/orca (created 2026-12-28) ships Debian-only: it installs the Orca desktop
app from the AppImage release artifact and wires it into the Linux desktop.
The Linux topic itself is in flight — it exists on the `topic-orca` branch and
has not merged to main — so this task is claimable only after that branch
lands and `home/dotfiles/apps/orca` exists on main.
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

- [ ] #1 on a checkout where `home/dotfiles/apps/orca` exists (the topic-orca branch has merged), `grep topic_os home/dotfiles/apps/orca/topic.yml` lists both `Darwin` and `Debian`
- [ ] #2 a stubbed brew executable drives the Darwin path end-to-end: install records the cask and remove.yaml uninstalls it leaving no Orca remnants, while the Debian AppImage install and removal still pass on a Debian-family host — behavior proven, not syntax-checked
- [ ] #3 the standalone playbook defines `homebrew_prefix` and `user_appdir` itself, and `ansible-playbook home/dotfiles/apps/orca/playbook.yaml --syntax-check` exits 0
- [ ] #4 the Darwin install and removal paths appear in `apps/orca/tasks/`, the Linux AppImage tasks are unchanged apart from any `when:` guards the split needs, the topic README and `home/dotfiles/apps/orca/CHANGELOG.md` record the cask choice and the tap name, and a root `changelog.d` fragment carries the repository-level entry — the two changelog destinations stay distinct
- [ ] #5 the changed tests were seen to fail against a deliberately broken copy, with Mutation:/Failing-test: trailers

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
