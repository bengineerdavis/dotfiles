---
id: DOT-511
title: 'Add a calibre topic: macOS cask, Linux official installer, VM smoke test'
status: To Do
created_date: 2026-12-27 16:51
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The fleet has no calibre topic: neither apps/calibre nor any queue entry or
machines.yml state exists today (checked 2026-12-27). calibre is wanted as a
fleet topic with a per-OS install story: the Homebrew cask on macOS, and the
official Linux installer script on Linux, whose isolated install supports
installing, pinning and reverting specific versions. The author wants the
Linux path version-aware — the GitHub releases feed drives idempotency and
update-skipping — with a linuxbrew fallback if the script path fails badly,
so existing calibre libraries stay usable while debugging.

Ship:

- apps/calibre topic (topic.yml, five lifecycle task files, playbook, vars):
  Homebrew cask install on Darwin (https://formulae.brew.sh/cask/calibre);
  the official Linux installer contract on Debian-family Linux
  (https://calibre-ebook.com/download — install, uninstall, revert and pin
  versions), guarded per OS
- a version-aware currency path for the Linux form: installed version checked
  against the kovidgoyal/calibre GitHub releases (source of truth, including
  the releases page, for idempotency and update-skip decisions) — the script
  install is not reached by any system upgrade pass, so the topic owns its
  upgrade (TOPICS.md § Presence vs currency)
- teardown that reverses everything the topic created — including fallback
  artifacts when the linuxbrew path was used (managers.yaml homebrew os:
  [Darwin, Debian] is the existing pattern) — and preserves calibre
  libraries as user data, printed loudly with the purge command
- host tests under tests/calibre/ covering both install paths, the
  version-skip guard, the fallback trigger, and teardown; plus a disposable
  VM smoke test under apps/calibre/molecule/<os>/ using the shared apps/lima
  adapter, asserting all prerequisites present, calibre launching, and
  consumer survival after removal, for every supported OS the host can run
  (TOPICS.md § Use and edge-case test classes, class 9)

Constraints:

- Sources of record for the implementer, each with its role:
  https://github.com/kovidgoyal/calibre (source + releases page — versions,
  idempotency/skip especially on Linux) · https://manual.calibre-ebook.com
  (official manual — CLI/library behaviour for tests) ·
  https://calibre-ebook.com/download (official downloads — the Linux
  install/uninstall/revert/pin script contract) ·
  https://formulae.brew.sh/cask/calibre (macOS cask) · linuxbrew as the
  Linux fallback when the script path fails seriously
- Layering: package and system state in Ansible; calibre's own config and
  libraries are user state — ownership decided in the pre-build grilling,
  never silently
- Before slicing any build task: run the grilling-with-docs interview
  (stateful — GLOSSARY.md and ADRs) and the interaction-questioning judgment
  on what still needs asking; slice the build tasks then, referencing this
  parent. Machine enablement lands in machines.yml, not in the topic
- Guards that can decline are proven to relent in both directions (spec.md §
  Verification); a changed test carries Mutation:/Failing-test: trailers

Directed by the author 2026-12-27: Homebrew cask on macOS, official Linux
installer primary with linuxbrew fallback, VM-harness smoke test required,
and build-task slicing only after the grilling pass.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 apps/calibre installs calibre via the Homebrew cask on Darwin and via the official Linux installer script on supported Debian-family machines, each guard proven in both directions by tests/calibre
- [ ] #2 the Linux path derives currency from the kovidgoyal/calibre GitHub releases feed: it skips when the installed version matches and updates or pins when the author asks — skip and move directions both tested
- [ ] #3 teardown reverses the owned install (including the linuxbrew fallback artifacts when that path was used) and prints the preserved calibre library paths loudly; a test asserts the library survives
- [ ] #4 a disposable VM smoke test under apps/calibre/molecule/<os>/ via the shared apps/lima adapter asserts prerequisites present, calibre launches, and the consumer still works after removal — for every supported OS the host can run
- [ ] #5 before any build task is sliced, the grilling-with-docs interview (GLOSSARY.md/ADR trail) and the interaction-questioning judgment ran, and the resulting build tasks exist in the queue referencing their parent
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
