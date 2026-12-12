---
id: DOT-410
title: Make one dotagents version own the state the topic installs and the guard audits
status: To Do
created_date: 2026-12-10 04:40
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The mise pin owns the installed dotagents (npm:@sentry/dotagents = 3.4.0, pinned 2026-10-28 in apps/mise/files/config.toml), but three task surfaces invoke @latest: the approved-sources guard (roles/guards/tasks/dotagents-approved-sources.yaml:80) and two mise tasks (config.toml:259, :263). Measured 2026-12-09: an apps/dotagents run drove 3.4.0 while the guard audited the installed skills through @latest, with 3.5.0 published — the same installed state is produced and judged by different versions.

Ship:

- One version owns dotagents state: every task surface that runs dotagents — guard and mise tasks alike — resolves it from the same source of truth as the pin, not from @latest or a second literal.
- A check fails when any task surface dotagents version drifts from the pin.

Constraints:

- apps/mise/files/config.toml is a cross-session hot file; claim before editing (AGENTS.md).
- Decide deliberately whether the pin or @latest is the owner; do not silently flip either (ambiguity marked; owner: author).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Every task surface that runs dotagents — the guard and the mise tasks — resolves the version from the same source of truth as the pin
- [ ] #2 A test or guard fails when a task surface dotagents version drifts from the pin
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
