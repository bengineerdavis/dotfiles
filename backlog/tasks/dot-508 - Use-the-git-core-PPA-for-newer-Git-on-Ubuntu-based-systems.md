---
id: DOT-508
title: Use the git-core PPA for newer Git on Ubuntu-based systems
status: Done
created_date: 2026-12-27 16:13
orchestration:
  status_key: done
  lease_expires_at: '2026-12-27T17:16:31.480265Z'
  version: 1
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The git topic installs the distro Git package on the Debian family, so
Ubuntu-based machines (this Pop!_OS 22.04 jammy box included) carry the distro
version. The git-core PPA publishes the most current stable Git for Ubuntu
releases, and the author wants it on Ubuntu-based systems now; Debian itself
keeps the distro package.

Ship:

- apps/git/tasks/prerequisites.yaml adds ppa:git-core/ppa on supported
  Ubuntu-family machines via ansible.builtin.deb822_repository, with a
  topic-owned keyring at /etc/apt/keyrings/git-core-ppa.gpg (0644) fetched
  from keyserver.ubuntu.com for the PPA's verified signing key fingerprint
  F911AB184317630C59970973E363C90F8F1B6217. The guard is a positive
  distribution allow-list — ansible_facts['distribution'] in
  {Ubuntu, Pop!_OS} (the docker_ubuntu_family values, apps/docker/vars) —
  declining Debian proper AND every other Debian-family derivative such as
  Linux Mint, whose distribution_release is a Mint codename no PPA suite
  serves; both directions are tested
- a retry-until-adopted one-shot move: when the PPA source is present, the
  installed git is a non-PPA build (the PPA convention carries the `ppa`
  tag), and it is not at the PPA candidate (derived from `apt-cache policy`,
  no stored state), adoption runs with apt only_upgrade=true — an
  upgrade-only action that cannot resurrect a removed git. Once git is on a
  PPA build, a newer PPA release does not re-fire the move: that currency
  belongs to apps/apt. A failed first attempt is retried by the next run
- paired teardown in apps/git/tasks/remove.yaml: drop the deb822 source and
  the keyring; the opt-in, dependency-index-checked package removal is
  unchanged
- tests/topics/test_git_topic.py extended: structure assertions for the new
  tasks, the declining-on-Debian direction, and the relaxed two-task count
- a changelog.d fragment describing the behaviour for CHANGELOG.md readers

Constraints:

- Mechanism: ansible.builtin.deb822_repository with a topic-owned keyring.
  Teardown must remove the repo file AND the keyring (managers.yaml,
  apt_repository entry). Official sources for the decision, to be quoted beside
  the task in the repo: apt-key(8) deprecation and the Signed-By +
  /etc/apt/keyrings recommendation
  (https://manpages.debian.org/bookworm/apt/apt-key.8.en.html, APT 2.6.1);
  PPA identity, purpose and signing key from the Launchpad API
  (https://api.launchpad.net/1.0/~git-core/+archive/ubuntu/ppa, measured
  2026-12-27)
- Suite codename resolves from ansible_facts['distribution_release'] (jammy on
  this Pop!_OS box; docker's vars comment records that fact). No
  machine-specific literals
- Changed test must be seen to fail against a deliberately broken copy;
  Mutation: and Failing-test: trailers on the test commit (spec.md §
  Verification)

Agreed with the author 2026-12-27: deb822_repository with a topic-owned
keyring and a one-shot adoption move; the add-apt-repository route is
rejected as deprecated.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 apps/git adds ppa:git-core/ppa via deb822_repository with a topic-owned /etc/apt/keyrings/git-core-ppa.gpg, guarded by a positive distribution allow-list (ansible_facts['distribution'] in {Ubuntu, Pop!_OS}); the guard declines on Debian proper and on other Debian-family derivatives such as Linux Mint — both directions proven by tests/topics/test_git_topic.py
- [ ] #2 the adoption move runs only while the PPA source is present, the installed git is a non-PPA build, and it is not at the PPA candidate — a PPA-tagged git behind a newer candidate skips adoption (apps/apt owns that currency), a non-PPA installation adopts, a failed adoption retries, and a removed git is never reinstalled — asserted by the canned-gate cases in tests/topics/test_git_topic.py
- [ ] #3 remove.yaml drops the deb822 source and the keyring while the opt-in dependency-indexed package removal is unchanged — existing remove tests pass with the new teardown present
- [ ] #4 the changed test was seen to fail against a deliberately broken copy; Mutation: and Failing-test: trailers are on the test commit (git interpret-trailers)
- [ ] #5 a changelog.d fragment describes the behaviour for a CHANGELOG.md reader, not as a restated commit log
<!-- AC:END -->

## Final Summary

Shipped as PR #256 (merge 8cac332fc; one squashed commit 339d3015b — the
author directed squashing for a clean merge; the 20-cycle review history
lives in the closed roborev jobs 1523-1762 and the PR body). The git topic
now manages the git-core PPA on the Ubuntu family: a fingerprinted deb822
source + topic-owned keyring; the legacy add-apt-repository era migrated
around apt's measured Signed-By conflict with set-aside/restore semantics
and interrupted-run residue recovery; a derived one-shot adoption
(locale-pinned probe, non-PPA-build gate); retention-aware teardown (a
retained PPA-built git keeps its live source and referenced keyring) with
paired artifact sweeps. Verified: tests/topics/test_git_topic.py 43 passed
(executable migration/key/teardown cases over hermetic fixtures, every
guard mutation-proven), the whole tests/topics suite 256 passed, CI run
52277639252 green on the PR head.

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->
Routed to the original implementer per the maintainer's ruling, 2026-12-28.

Two open failing reviews hold the branch's findings and stay open for the
implementer to answer — fix, comment, close — before any PR:

- roborev 1569 (High): the apt cache refresh runs while the legacy .list and
  the new deb822 entry disagree on Signed-By for the same URI/suite; APT
  rejects the conflict, so provisioning fails on a pre-managed Ubuntu/Pop!_OS
  host before the legacy source is retired
- roborev 1679 (Medium): deb822_repository on the pinned ansible-core needs
  python3-debian, which neither this topic nor apps/apt installs on a minimal
  supported host

Branch tip 26e4ec885 (2026-12-27 19:43 PST) carries the review 1679 fixes —
"deb822 python-debian dependency and noble-era legacy glob" — and c9a17836f
pins the stable locale for the apt-cache policy probe (review 1576). Review
1569's High finding is NOT yet addressed by any named commit: at 26e4ec885,
prerequisites.yaml still refreshes the apt cache before retiring the legacy
source, the exact unsafe ordering 1569 reports. The implementer verifies the
landed 1679/locale work against its findings, implements the 1569 transition
fix, then answers and closes all three reviews. The lease (bdavis@pop-os,
claimed 2026-12-27 16:16Z, expired 2026-12-27 17:16Z) is stale; re-claim
before resuming work.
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
event_id: run-2784e27e90ac4bc990a6a7025c089025
type: claim_task
actor: bdavis@pop-os (opencode)
timestamp: '2026-12-27T16:16:31.480326Z'
result: succeeded
task_id: DOT-508
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '3600'
```
Session implementing DOT-508: git-core PPA on Ubuntu-based systems
<!-- RUN_HISTORY_ENTRY:END -->
<!-- SECTION:RUN_HISTORY:END -->
