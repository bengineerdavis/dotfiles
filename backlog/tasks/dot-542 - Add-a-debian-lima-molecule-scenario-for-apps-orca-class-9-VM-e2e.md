---
id: DOT-542
title: Add a debian-lima molecule scenario for apps/orca (class 9 VM e2e)
status: To Do
created_date: 2027-01-01 05:34
dependencies:
  - DOT-535
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

The class-9 instruction (docs/TOPICS.md § Use and edge-case test classes, "VM
integration/e2e") requires every topic to carry a disposable VM scenario under
`apps/<topic>/molecule/<os>/` driven through the shared `apps/lima` adapter;
spec.md § Topics tested before merge makes it a SHALL. apps/orca shipped
(branch topic-orca, landing via DOT-535) with host-level suites only — guard,
icon extraction, check-mode — and no molecule scenario; the topic README names
the gap. The harness is proven in-tree: apps/lima/molecule/debian and
apps/loreai/molecule/{debian,debian-lima,debian-lima-opencode} (DOT-265,
DOT-308).

Ship:

- `apps/orca/molecule/debian-lima/` — scenario following the apps/lima adapter
  and the loreai debian-lima shape: boot a disposable Debian guest, converge
  on the apps/orca role, verify the AppImage lands sha512-verified, the
  desktop entry passes `desktop-file-validate`, the icon matches a fresh
  `--appimage-extract` of the installed AppImage, and the entry registers the
  orca:// handler
- teardown-reversal phase inside the same guest: remove, then assert artifact
  absence through the consumer's view (no launcher entry, no icon, AppImage
  absent, freedesktop dirs left intact), and the guest leaves no VM behind
- the topic README's test section updated to name the class-9 coverage instead
  of the gap

Constraints:

- follow the apps/lima adapter and the loreai molecule scenarios as the
  reference shapes; the guest is disposable and leaves no VM behind
- the scenario runs the real install path (a real ~350 MB download in the
  guest) — budget guest runtime and disk accordingly, and mark the scenario
  slow/skippable per the molecule conventions the loreai scenarios use
- macOS on Linux cannot be virtualised — name it an uncovered gap (DOT-528
  owns the Darwin side); do not imply coverage

Decision record: author-directed 2026-12-31 after confirming the class-9
instruction and the in-tree lima harness; queued as a followup to the orca
session rather than built mid-session.

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [ ] #1 `ls home/dotfiles/apps/orca/molecule/debian-lima/` shows a complete molecule scenario (molecule.yml, converge, verify, cleanup) shaped after the apps/lima adapter
- [ ] #2 `molecule test -s debian-lima` (run from apps/orca) converges on a disposable Debian guest, verifies the AppImage + desktop entry + icon, and removes the guest — measured green once
- [ ] #3 the teardown phase inside the scenario leaves no orca artifacts and the guest leaves no VM behind (`limactl ls` shows no leftover instance)
- [ ] #4 `home/dotfiles/apps/orca/README.md` test section names the class-9 coverage instead of describing the gap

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
