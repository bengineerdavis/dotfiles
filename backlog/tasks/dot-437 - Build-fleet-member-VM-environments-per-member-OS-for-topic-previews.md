---
id: DOT-437
title: Build fleet-member VM environments per member OS for topic previews
status: To Do
created_date: 2026-12-17 05:05
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
decision-8 makes disposable VM integration/e2e a requirement for every
topic, previewing each supported member OS. The shared Lima adapter exists
(DOT-263, apps/lima), and preview/matrix/gate tasks are queued (DOT-318,
DOT-255, DOT-271, DOT-385), but there is no efficient way to create a VM
environment matching each fleet member and its OS, so topic scenarios reuse
one hardcoded Debian guest.

Ship:

- Derive the fleet VM environment matrix from the machine inventory
  (machines.yml plus machine-local overlays where needed): each member's OS
  and topic-relevant base state.
- Add a reusable, rootless environment-creation path built on the shared
  Lima adapter for each member/OS the host can virtualise; handle the macOS
  gap honestly (Mac host / GitHub macOS runner, not a Linux-host guest) and
  document it.
- Wire topic preview scenarios and the VM gate tasks to reuse these
  environments; enforce cleanup/no dangling VMs and resource bounds.

Constraints:

- No credentials or personal data baked into guests; no host chezmoi apply
  or service changes.
- Resolve machine-specific paths/values on the target, never hardcode.
- Verify Lima/Molecule capabilities against installed docs/--help before
  relying on them; keep the existing shared adapter as the baseline.

Related: decision-8, decision-3, DOT-255, DOT-318, DOT-271, DOT-385, DOT-433.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A fleet-member/OS VM environment matrix exists from the inventory, with the macOS limitation stated
- [ ] #2 A reusable environment creation path produces a disposable rootless guest per member/OS using the shared Lima adapter
- [ ] #3 Topic previews (starting with loreai alone and with opencode) can run in the matching environment, and cleanup leaves no VM behind
- [ ] #4 Docs/tests cover the matrix, creation path, and cleanup; unsupported guests fail loudly rather than silently skipping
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
