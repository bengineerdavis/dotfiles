---
id: DOT-437
title: Build fleet-member VM environments per member OS for topic previews
status: To Do
created_date: 2026-12-17 05:05
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: decision-8 makes disposable VM integration/e2e a requirement for every
topic, previewing each supported member OS; decision-9 adds that extenders
install last and remove first, and that each topic owns its rendered paths.
The shared Lima adapter exists (DOT-263, apps/lima), and preview/matrix/gate
tasks are queued (DOT-318, DOT-255, DOT-271, DOT-385), but there is no
efficient way to create a VM environment matching each fleet member and its
OS, so topic scenarios reuse one hardcoded Debian guest.

Findings from the 2026-12-17/18 loreai VM runs (DOT-432, PR #218):

- `debian-lima` and `debian-lima-opencode` both passed complete
  `molecule test` lifecycles on this Linux host (actions=10, successful=9,
  failed=0) and destroyed their guests. The combined scenario installs a
  pinned opencode v2.5.1 release into a Debian cloud guest and previews the
  enabled, absent and removal states.
- Running the two scenarios concurrently collided: `apps/lima` downloads the
  Lima archive to a fixed host path
  `/tmp/lima-<version>-<os>-<arch>.tar.gz`, so one run failed unpacking a
  contended archive. Sequential reruns passed. The reusable path must make
  the shared host download atomic or lock-protected (or reuse a verified
  cached archive) rather than relying on callers to serialise manually.
- Guest state under `~/.local/state/molecule/...` is per scenario, but the
  shared host archive is not; platform names must stay distinct (`lore-mol`
  vs `lore-oc-mol`) and cleanup must leave no VM or host artefact behind.
- macOS guest previews cannot run on this Linux host; macOS remains a named
  uncovered gap (Mac host or GitHub macOS runner), not implied coverage.
- The combined scenario currently uses `apps/lima`'s Debian cloud guest and
  the pinned release; a fleet-member matrix needs the member OS from the
  inventory and topic-relevant base state, not one fixed guest.

Ship:

- Derive the fleet VM environment matrix from the machine inventory
  (machines.yml plus machine-local overlays where needed): each member's OS
  and topic-relevant base state.
- Add a reusable, rootless environment-creation path built on the shared
  Lima adapter for each member/OS the host can virtualise; handle the macOS
  gap honestly (Mac host / GitHub macOS runner, not a Linux-host guest) and
  document it. Make shared host downloads concurrency-safe.
- Wire topic preview scenarios and the VM gate tasks to reuse these
  environments; enforce cleanup/no dangling VMs and resource bounds.

Constraints:

- No credentials or personal data baked into guests; no host chezmoi apply
  or service changes.
- Resolve machine-specific paths/values on the target, never hardcode.
- Verify Lima/Molecule capabilities against installed docs/--help before
  relying on them; keep the existing shared adapter as the baseline.
- Do not fix the archive collision by serialising scenarios; the shared
  cache/download must be safe when two topic previews run at once.

Related: decision-8, decision-9, decision-3, DOT-432, DOT-255, DOT-318,
DOT-271, DOT-385, DOT-433.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A fleet-member/OS VM environment matrix exists from the inventory, with the macOS limitation stated
- [ ] #2 A reusable environment creation path produces a disposable rootless guest per member/OS using the shared Lima adapter, and shared host downloads are concurrency-safe (no fixed-path collision)
- [ ] #3 Topic previews (starting with loreai alone and with opencode) can run in the matching environment, including concurrently without archive contention, and cleanup leaves no VM behind
- [ ] #4 Docs/tests cover the matrix, creation path, concurrency and cleanup; unsupported guests fail loudly rather than silently skipping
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
