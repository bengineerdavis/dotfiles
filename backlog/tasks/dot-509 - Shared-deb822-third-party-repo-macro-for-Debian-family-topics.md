---
id: DOT-509
title: Shared deb822 third-party-repo macro for Debian-family topics
status: To Do
dependencies:
- DOT-529
created_date: 2026-12-27 16:13
orchestration:
  status_key: inprogress
  lease_owner: opencode-ses_d3a51d9a-pop-os
  lease_expires_at: '2027-01-01T23:28:29.580167Z'
  version: 1
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

Third-party apt repos are hand-written per topic today — docker and mise each
carry their own deb822 block (keyring fetch, dearmor, 0644 mode, source add);
docker tears its source down with plain file (DOT-529), mise has no repo
teardown yet (DOT-529 deferred it here), and the git PPA block (DOT-508) is
the reference implementation. The author wants one reusable macro that new
and existing topics share, working across Debian, Ubuntu, and their flavors.

Ship:

- a shared include-style task macro (one tasks file a topic imports with
  vars: name, uris, suites, components, key source, state) that adds or tears
  down a third-party apt repo on Debian-family targets
- a caller-configurable positive distribution allow-list covering both
  scopes — the whole Debian family, and the Ubuntu-family-only form the PPA
  guard needs (caller-set lists such as {Ubuntu, Pop!\_OS}, the
  docker_ubuntu_family values), declining Debian for PPA-style repos and
  non-Ubuntu derivatives like Linux Mint whose release codename no PPA
  suite serves; suite codename resolves from
  ansible_facts['distribution_release']
- teardown that completes both halves (source + keyring) and removes any
  legacy one-line source, per managers.yaml's apt_repository doctrine
- one existing topic (docker or mise) migrated onto the macro as the proof
  consumer, with tests proving add and teardown in both directions

Constraints:

- Works for Debian, Ubuntu and flavors (Pop!\_OS 22.04 jammy verified by
  docker's vars comment). No machine-specific literals.
- Scaffold-side adoption (topical's template_dir) is out of scope here: it
  lives in another repository and needs maintainer direction (AGENTS.md §
  Cross-repo changes). Recorded, not done.
- A mechanism that can decline is proven to relent in both directions (spec.md
  § Verification).
- Evidence: the changed test seen failing against a deliberately broken copy,
  with Mutation: and Failing-test: trailers.

Filed at the author's request 2026-12-27; macro-first — the git PPA block
(DOT-508) is the merged reference implementation (8cac332fc, DOT-508 done) and the first candidate macro consumer.

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [ ] #1 the macro adds a caller-configured third-party apt repo (deb822 source + topic-owned keyring) idempotently on a Debian-family harness
- [ ] #2 the guard is a caller-configured positive distribution allow-list, proven by behavioral tests: an allowed distribution (Ubuntu, Pop!\_OS) accepts a PPA-style repo while Debian and Linux Mint are declined for one — and a caller needing the whole Debian family widens the allow-list explicitly, preserving that separate scope
- [ ] #3 teardown removes the source, the keyring, and any legacy one-line source, meeting managers.yaml's repo+keyring rule
- [ ] #4 one existing topic (docker or mise) is migrated onto the macro as the proof consumer; the full suite passes

<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->

From the DOT-529 implementation and its PR #259 review (recorded 2027-01-01):

- mise's install block passes the armoured `.asc` directly as `signed_by`
  (no dearmour step). A suspected latent mismatch from the docker
  NO_PUBKEY lesson does not hold: APT 1.4 and later — including Ubuntu
  jammy's APT 2.4 — support ASCII-armored keys in `.asc` files; the
  incompatible case is a content/extension mismatch (binary keyring
  content stored under `.asc`). Mise's armored `/etc/apt/keyrings/mise.asc`
  is content-and-extension consistent, so the macro migration preserves
  the file as-is rather than adding a GPG/dearmouring step.
- apps/git (the reference) documents the dependency handling beside the
  task but carries no check-mode documentation anywhere; after DOT-529
  the documented-beside-task + README pattern exists only in docker and
  mise. The macro migration should carry the documentation with the
  pattern, or git becomes the divergent consumer.
- `home/dotfiles/managers.yaml`'s apt_repository used_by count still
  reads "2 # mise, docker" — git's PR #256 consumer is missing from the
  count (pre-existing staleness; fix alongside the migration).

<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done

<!-- DOD:BEGIN -->

<!-- DOD:END -->

## Run History
<!-- SECTION:RUN_HISTORY:BEGIN -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-409176b491ac4f609c60d7f1152d8725
type: claim_task
actor: opencode-ses_d3a51d9a-pop-os
timestamp: '2027-01-01T19:28:29.580232Z'
result: succeeded
task_id: DOT-509
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '14400'
```
inherits the settled DOT-529 pattern; PR #259 merged c0d122317
<!-- RUN_HISTORY_ENTRY:END -->
<!-- SECTION:RUN_HISTORY:END -->
