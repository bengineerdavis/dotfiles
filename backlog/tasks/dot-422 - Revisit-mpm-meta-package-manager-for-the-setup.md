---
id: DOT-422
title: Revisit mpm (meta-package-manager) for the setup
status: To Do
created_date: 2026-11-21 22:13
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

docs/ROADMAP-mpm-importer.md designs a package-manager state importer built on mpm. The mpm PATH hack in dot_zshrc.tmpl was removed 2026-11-21 and mpm is not installed anywhere on this machine (command -v, mise installs, uv tool list, pipx all empty). The author decided the setup does not manage mpm now and wants to revisit later.

Ship:

- A decision, recorded in docs/ROADMAP-mpm-importer.md, on whether mpm belongs in the setup at all — and if yes, the install path (mise uv:/pipx: entry) implemented per that doc.

Constraints:

- mpm stays uninstalled until this task is worked; no mise entry, no PATH reference.
- The roadmap doc's Q1 premise "mise manages mpm" is superseded — the decision updates the premise rather than stacking on it.

Decision record: Author ruled 2026-11-21: mpm not managed, not needed right now — revisit deferred to this task.

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [ ] #1 docs/ROADMAP-mpm-importer.md carries the recorded decision with a date, and its Q1 premise no longer claims mise manages mpm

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
