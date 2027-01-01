---
id: DOT-549
title: Upgrade wcmatch to >=13.0.0 in the test-vm group (2 Dependabot alerts, uv.lock)
status: To Do
created_date: 2027-01-01 18:37
references:
  - backlog/tasks/dot-545 - Triage-Dependabot-alerts-and-break-them-up-by-topic.md
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

Dependabot alerts #46 (GHSA-53pm-wgxf-c6qf / CVE-2026-132276, vulnerable \<=11.1) and #48 (GHSA-5fhc-4v76-7q52 / CVE-2026-141598, vulnerable \<=12.0.4), both medium, both flagging wcmatch 11.1 pinned in uv.lock.

Entry path: Python tooling — wcmatch is a transitive dependency of molecule 26.9.0 in the test-vm group; the repo never imports wcmatch directly. Reachability: reachable only inside molecule runs (glob handling of locally authored config), dev-only, no untrusted input.

Fix: bump wcmatch past both ranges — #46's fix is 11.2, #48's fix is 13.0.0, so the combined floor is 13.0.0; 13.0.2 is current on PyPI and molecule accepts it (constraint wcmatch>=8.1.2, verified against PyPI metadata for 26.9.0). Add a uv override pin or re-lock with uv lock --upgrade-package wcmatch; never a hand edit of uv.lock. See DOT-545 for the full triage.

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [ ] #1 uv lock lands with wcmatch>=13.0.0 and molecule 26.9.0 still resolves (its constraint is wcmatch>=8.1.2, no upper bound); the VM-group imports still succeed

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
