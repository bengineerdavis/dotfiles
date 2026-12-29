---
id: DOT-529
title: deb822 check-mode on library-less hosts, and docker parity
status: To Do
created_date: 2026-12-28 10:57
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

Surfaced by roborev review 1708's check-mode finding on the git-core PPA
work (measured: the pinned ansible-core's deb822_repository fails
immediately in check mode when the Python `debian` library is absent —
install_python_debian is consulted only on the non-check-mode path — and
its fail message names the resolution). The git topic dispositioned it as
the module's fail-loud contract; apps/docker carries the identical
invocation with NEITHER the flag nor any library handling, so the fleet
has two different deb822 behaviors.

Ship:

- docker install parity: apps/docker's install-path deb822 invocations get
  the same dependency handling the git topic landed (install_python_debian:
  true or an equivalent pre-install), with docker's tests updated;
  remove.yaml's repository teardown keeps plain ansible.builtin.file with
  no library installation, matching the git reference's dependency-free
  removal — tests cover both install and removal
- the check-mode question settled one way: role-level would-be-operation
  reporting in check mode, or the limitation documented in the topic
  README(s) — no silent divergence
- the shared deb822 macro (DOT-509) inherits the settled pattern; no
  topic keeps a private divergent implementation

Constraints:

- machine-mutation tier: nothing outside the topic trees
- the git topic's landed behavior is the reference implementation;
  deviations need a measured reason

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [ ] #1 a measured answer exists for check-mode behavior on a host without the python-debian library: the deb822 module's own fail-loud contract is documented beside the task, and either the role reports the would-be operation in check mode or the limitation is named in the topic README
- [ ] #2 apps/docker's install-path deb822 invocations carry install_python_debian: true (or the equivalent library pre-install), matching the git topic's fix; remove.yaml keeps the git reference's offline teardown — plain ansible.builtin.file, no library pre-install — so removal stays dependency-free on library-less hosts; the docker topic's tests updated for both directions
- [ ] #3 the shared deb822 macro task (DOT-509) inherits the settled pattern; no topic carries a private divergent implementation
- [ ] #4 the changed tests are seen to fail against a deliberately broken copy, with Mutation:/Failing-test: trailers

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
