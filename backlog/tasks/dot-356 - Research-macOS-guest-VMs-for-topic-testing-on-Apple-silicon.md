---
id: DOT-356
title: Research macOS guest VMs for topic testing on Apple silicon
status: To Do
created_date: 2026-11-12 22:55
dependencies:
- DOT-323
labels:
- research
priority: high
updated_date: 2026-12-18 03:27
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

DOT-346's macOS paths cannot be proven in Lima's Linux guests, and earlier decisions set macOS VMs aside. Lima 2.2.1, installed here, now ships macOS guest templates (`macos`, `macos-15`, `macos-26`, `macos-27`; minimum Lima 2.1.0), checked 2026-12-17 on an arm64 host running macOS 27.2.1. The goal is a macOS guest that Ansible on this Mac can provision for topic tests, with the other options measured too so a fallback is on record.

Ship:

- Lima measured first: boot `template://macos`, run one trivial topic against it with Ansible, and record boot time, disk cost, rootless use, and whether molecule can drive it
- each other option measured the same way (tart, UTM, Vagrant providers, anything else found), or the reason it could not be measured recorded
- a comparison note in `docs/research/` citing primary sources per option, with every measurement dated and its conditions stated
- a recommendation for DOT-346's test strategy, naming the primary option and the fallback

Constraints:

- the Apple EULA allows at most two macOS guests per Mac host; record this per option, and never run more than two guests at once
- probe each tool's installed --help before claiming a capability
- a tool installed only to measure it is uninstalled afterwards and the install and removal recorded; a tool kept for use goes through a topic task
- delete every guest and downloaded image after its measurement unless the note says why it is kept
- keep probe scripts and raw output in the worktree's `.scratch/`

Agreed with the author 2026-12-17: Lima's macOS guests are measured first, and the other options are measured as documented fallbacks.

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->


- [ ] #1 Lima's macOS guest is measured on this machine, with one topic run by Ansible and the result recorded
- [ ] #2 Every other option is measured on this machine, or the reason it could not be is recorded
- [ ] #3 The comparison note in docs/research/ cites primary sources per option
- [ ] #4 DOT-346 notes carry the recommended test strategy, with a primary option and a fallback
- [ ] #5 No guest, image or measurement-only install is left behind; limactl list and the tools' own listings confirm it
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
