---
id: DOT-509
title: Shared deb822 third-party-repo macro for Debian-family topics
status: To Do
dependencies:
- DOT-529
created_date: 2026-12-27 16:13
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Third-party apt repos are hand-written per topic today — docker and mise each
carry their own deb822 block (keyring fetch, dearmor, 0644 mode, source add,
and teardown of source + keyring + legacy files), and the git PPA block
(DOT-508) will be a third copy. The author wants one reusable macro that new
and existing topics share, working across Debian, Ubuntu, and their flavors.

Ship:

- a shared include-style task macro (one tasks file a topic imports with
  vars: name, uris, suites, components, key source, state) that adds or tears
  down a third-party apt repo on Debian-family targets
- a caller-configurable positive distribution allow-list covering both
  scopes — the whole Debian family, and the Ubuntu-family-only form the PPA
  guard needs (caller-set lists such as {Ubuntu, Pop!_OS}, the
  docker_ubuntu_family values), declining Debian for PPA-style repos and
  non-Ubuntu derivatives like Linux Mint whose release codename no PPA
  suite serves; suite codename resolves from
  ansible_facts['distribution_release']
- teardown that completes both halves (source + keyring) and removes any
  legacy one-line source, per managers.yaml's apt_repository doctrine
- one existing topic (docker or mise) migrated onto the macro as the proof
  consumer, with tests proving add and teardown in both directions

Constraints:

- Works for Debian, Ubuntu and flavors (Pop!_OS 22.04 jammy verified by
  docker's vars comment). No machine-specific literals.
- Scaffold-side adoption (topical's template_dir) is out of scope here: it
  lives in another repository and needs maintainer direction (AGENTS.md §
  Cross-repo changes). Recorded, not done.
- A mechanism that can decline is proven to relent in both directions (spec.md
  § Verification).
- Evidence: the changed test seen failing against a deliberately broken copy,
  with Mutation: and Failing-test: trailers.

Filed at the author's request 2026-12-27; macro-first — the git PPA block
(DOT-508) is a candidate consumer after it merges.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 the macro adds a caller-configured third-party apt repo (deb822 source + topic-owned keyring) idempotently on a Debian-family harness
- [ ] #2 the guard is a caller-configured positive distribution allow-list, proven by behavioral tests: an allowed distribution (Ubuntu, Pop!_OS) accepts a PPA-style repo while Debian and Linux Mint are declined for one — and a caller needing the whole Debian family widens the allow-list explicitly, preserving that separate scope
- [ ] #3 teardown removes the source, the keyring, and any legacy one-line source, meeting managers.yaml's repo+keyring rule
- [ ] #4 one existing topic (docker or mise) is migrated onto the macro as the proof consumer; the full suite passes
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
