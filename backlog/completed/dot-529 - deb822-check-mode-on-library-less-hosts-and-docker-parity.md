---
id: DOT-529
title: deb822 check-mode on library-less hosts, and docker parity
status: Done
created_date: 2026-12-28 10:57
orchestration:
  status_key: inprogress
  version: 3
  lease_owner: opencode-ses_d3a51d9a-pop-os
  lease_expires_at: '2027-01-01T08:27:42.915171Z'
updated_date: 2027-01-01 19:27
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
  remove.yaml's state: absent repository teardown is REPLACED with plain
  ansible.builtin.file targeting docker.sources and NO library
  installation, matching the git reference's dependency-free removal —
  tests cover both install and removal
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
- [ ] #2 apps/docker's state: present deb822 invocations carry install_python_debian: true (or the equivalent library pre-install), matching the git topic's fix; the state: absent removal path deletes the source with plain ansible.builtin.file and NO library pre-install — offline and dependency-free, like the git topic's teardown — so a broken or unreachable repository never blocks its own removal; the docker topic's tests cover both directions
- [ ] #3 apps/mise's install-path deb822 invocation (tasks/install.yaml) gets the same dependency handling as docker's — the fleet's known consumers are docker, mise, and git (settled); the shared deb822 macro task (DOT-509) inherits the settled pattern and owns migrating any consumer discovered later, so no topic carries a private divergent implementation
- [ ] #4 the changed tests are seen to fail against a deliberately broken copy, with Mutation:/Failing-test: trailers; mise's install path carries the same regression coverage as docker's — a library-less-host or module-double test exercising mise's repository creation with working dependency handling, the non-Debian skip preserved, and a mutation removing that handling seen to fail mise's test

<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->

Claimed 2026-12-30 06:42Z by opencode session ses_d3a51d9a (actor
opencode-ses_d3a51d9a-pop-os) on pop-os: owns the implementation in worktree
`.worktrees/backlog-DOT-529` on branch `backlog-DOT-529` (adopted clean — the
record PR's worktree, no unique commits). Lease TTL is 1h and agents cannot
push main, so this claim commit is PUSH-PENDING: it exists only on pop-os
local main until the author pushes. Router/handoff:
`/home/bdavis/.cache/tmp/opencode/HANDOFF-deb822-chain-2026-12-30.md`.
DOT-509 (the shared macro) stays blocked until this task is Done — the
chain handoff's "DOT-509 eligible" line was stale on this point.

<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

Shipped as PR #259 (merge c0d122317632a7e49bb2f312bd0a0d2683ac53;
implementation commits 6fe241ef3 docker and 1f10336cb mise plus the
review-response commit 1600aba58; the review history lives in the closed
roborev jobs 1977/1978/1986/2031/2054/2098 and the PR body). Both topics
now match the git reference: `install_python_debian: true` on the
state-present deb822 task, docker's teardown replaced with plain
`ansible.builtin.file` removal of `docker.sources` (offline,
dependency-free), the check-mode fail-loud contract documented beside
each task and in both topic READMEs, and mise's missing per-topic
CHANGELOG created. The two-axis review's adjustments folded in
(1600aba58): the darwin-skip direction mutation-proven by guard removal
(both `[darwin-skips]` cases red by execution), probe date and version
restored to the ported comments, the in-topic teardown record, doc tests
pinned to stable tokens, and the shared harness
(`tests/topics/conftest.py`). The review's queue items landed on
DOT-509's record (the `.asc` signed_by mismatch, git's check-mode docs
gap, the managers.yaml count). Verified: tests/topics + tests/backlog +
tests/run_role 333 passed pre-refactor; the two suites 10 passed
post-refactor with M1/M9/M10 re-proven red; CI run 53186114616 green on
the merged head. DOT-509 (the shared macro) is the inheriting task.

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done

<!-- DOD:BEGIN -->

<!-- DOD:END -->

## Run History

<!-- SECTION:RUN_HISTORY:BEGIN -->

<!-- RUN_HISTORY_ENTRY:BEGIN -->

```yaml
event_id: run-d7e04b53b6784eb9bd6402c3aeb91f17
type: claim_task
actor: opencode-ses_d3a51d9a-pop-os
timestamp: '2026-12-30T06:42:42.680953Z'
result: succeeded
task_id: DOT-529
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '3600'
```

Own the deb822 chain handoff: DOT-529 implementation (docker/mise deb822 parity) in worktree .worktrees/backlog-DOT-529 on branch backlog-DOT-529; DOT-509 stays blocked until this closes

<!-- RUN_HISTORY_ENTRY:END -->

<!-- RUN_HISTORY_ENTRY:BEGIN -->

```yaml
event_id: run-f6d2387076b64c48b63d238f8e9f0d2f
type: release_task
actor: opencode-ses_d3a51d9a-pop-os
timestamp: '2027-01-01T06:27:42.221978Z'
result: succeeded
task_id: DOT-529
from_status: inprogress
to_status: todo
```

lease lapsed 2026-12-30 during the worktree-reap incident; re-claiming to finish the branch push and PR

<!-- RUN_HISTORY_ENTRY:END -->

<!-- RUN_HISTORY_ENTRY:BEGIN -->

```yaml
event_id: run-42a53b5c135044118615b392da039fb4
type: claim_task
actor: opencode-ses_d3a51d9a-pop-os
timestamp: '2027-01-01T06:27:42.915227Z'
result: succeeded
task_id: DOT-529
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '7200'
```

re-claim: implementation complete on branch backlog-DOT-529; finishing push + PR — claim push-pending on bdavis@pop-os: this v3 (two-hour) lease is committed locally and awaits the author's push, distinct from the original 2026-12-30 one-hour v1 claim it re-claims; other machines cannot see it until then and must treat DOT-529 as taken by this note

<!-- RUN_HISTORY_ENTRY:END -->

<!-- SECTION:RUN_HISTORY:END -->
