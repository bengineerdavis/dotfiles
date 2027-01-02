---
id: DOT-509
title: Shared deb822 third-party-repo macro for Debian-family topics
status: Done
dependencies:
  - DOT-529
created_date: 2026-12-27 16:13
orchestration:
  status_key: inprogress
  lease_owner: opencode-ses_d3a51d9a-pop-os
  lease_expires_at: '2027-01-01T23:28:29.580167Z'
  version: 1
updated_date: 2027-01-02 06:39
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

Third-party apt repos were hand-written per topic — docker and mise each
carried their own deb822 block, and the git topic (DOT-508, merged) landed
the reference implementation. The macro below unifies the pattern; with
docker migrated as the proof consumer, the remaining known consumer is
mise — whose install block passes the armoured `.asc` directly as
`signed_by` (no dearmour step; APT 1.4+ reads armoured keyrings, so that
shape is content-and-extension consistent) and whose `remove.yaml` carries
no repository teardown at all today. The author wants one reusable macro
that new and existing topics share, working across Debian, Ubuntu, and
their flavors.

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

Filed at the author's request 2026-12-27; macro-first. (Filing-time note,
kept for the record: the git PPA block was named a candidate consumer
once DOT-508 merged — it has since merged, and git remains a possible
future macro consumer.)

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [x] #1 the macro adds a caller-configured third-party apt repo (deb822 source + topic-owned keyring) idempotently on a Debian-family harness
- [x] #2 the guard is a caller-configured positive distribution allow-list, proven by behavioral tests: an allowed distribution (Ubuntu, Pop!\_OS) accepts a PPA-style repo while Debian and Linux Mint are declined for one — and a caller needing the whole Debian family widens the allow-list explicitly, preserving that separate scope
- [x] #3 teardown removes the source, the keyring, and any legacy one-line source, meeting managers.yaml's repo+keyring rule
- [x] #4 one existing topic (docker or mise) is migrated onto the macro as the proof consumer; the full suite passes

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

Implementation status (2027-01-01, this branch): shipped as
`roles/deb822_repo` (defaults + one tasks file + README), docker migrated
as the proof consumer per the handoff's recorded direction — docker
exercises the dearmour path, the legacy `.list`, and both-halves teardown;
mise's install path migrates in a follow-up slice (its `.asc` shape is
covered by the macro's `deb822_repo_dearmor: false` tests, and its
remove.yaml currently has no repo teardown at all — a live
managers.yaml-doctrine gap the macro makes a two-line fix). One measured
note: the dearmour-recovery fail task's `dearmor` gate is redundant
defense — on the no-dearmor path the dearmour task is skipped, and a
skipped task still DEFINES its register with `failed: false`, so
`is failed` reads False there (probed 2027-01-01: a genuinely undefined
register in `is failed` ERRORS the conditional instead — the two cases
are not the same) — kept anyway as symmetric gating.
The three facts above are all folded in: the macro carries the check-mode
documentation with the pattern, and the used_by count now reads
`3 # git, mise, roles/deb822_repo (docker via the macro)`.

Review round (roborev 2154/2155/2165, answered on this branch): five code
fixes — the key fetch now runs every add-half pass so a static-URL
rotation is detected and re-dearmoured (a failed fetch is tolerated only
while a usable local key exists, fatal otherwise); docker's
package-install task is gated on the same `docker_apt_distributions`
allow-list the macro consumes (Mint no longer reaches an apt request for
packages the declined repo alone supplies); the preflights validate the
repo name (both halves) and the add-half vars before any state change, so
an underspecified caller no longer strands a seeded legacy source; the
`deb822_repo_source` override is removed — the module has no filename
parameter, so the override could only ever be honored by teardown; and
the keyring/asc paths derive from `deb822_repo_keyrings_dir`, so one
override relocates the key artifacts. Six further mutations (MR1–MR6)
proven red-then-green for the new tests; the register-semantics note
above is the probed correction to this round's finding 5.

<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

Shipped as PR #261 (merge b3a1a0e0f96dfb78c245afbbb7aa7312fe21c00c; the
squash-free merge carries the implementation commit c5f325f9c, five
review-response commits 67067863c/087f4765d/a0ce2aaf/4a8bee653/0c5082658,
the coverage commit 02e8dbf37, and the origin/main merge e02be03bb — the
branch's pre-merge tip fd523fae9 is e02be03bb's parent, not the merged
head). The
macro is `roles/deb822_repo`: one tasks file a topic imports with vars
(name, uris, suites, components, key source, state) plus a caller-set
positive distribution allow-list; defaults derive every path from the
keyrings dir and the repo name (no source-path override — the module has
no filename parameter), and the keyring extension follows the content
(.gpg dearmoured / .asc armoured). Docker is the migrated proof consumer
(its package install gated on the shared docker_apt_distributions list);
managers.yaml's used_by now reads `3 # git, mise, roles/deb822_repo (docker via the macro)`. The key fetch runs every add-half pass with the
outage contract (tolerated only with a usable local key) and
source-checksum provenance as the durable rotation signal — the design
six roborev review rounds drove (11 jobs answered; 24 mutations proven
red-then-green across them; the slug contract, preflight validation, and
the interrupted-rotation recovery each arrived as review findings with
module-source or harness probes backing them). Verified: 33 macro/caller
tests; the full fast suite green (2 documented baseline failures only);
CI run 53218242696-bound — the successful Tests run on the actual merged
head e02be03bb is 53221184168, verified via check-pr-head-ci.py. mise's
install path migrates in a
follow-up slice (its remove.yaml has no repo teardown today — the macro
makes it a two-line fix); apps/git remains a possible future consumer.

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
