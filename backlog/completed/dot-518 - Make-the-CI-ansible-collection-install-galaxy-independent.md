---
id: DOT-518
title: Make the CI ansible-collection install galaxy-independent
status: Done
created_date: 2026-12-27 23:44
labels:
- bug
- infrastructure
orchestration:
  status_key: todo
  version: 2
updated_date: 2026-12-28 03:19
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
why: galaxy.ansible.com returned HTTP 503 all day 2026-12-27 and CI's
"Install the pinned Ansible collections" step calls `ansible-galaxy`
against galaxy directly — so every PR's Tests run and main's push run
fails at that step regardless of the change under test (observed twice on
PR #252: runs 52184560922, 52189046179). The pins are already exact
versions; only the transport needs to leave the galaxy API. DOT-503/507
made the payload's lifecycle TESTS hermetic; this makes the CI PREP step
hermetic the same way.

Ship:
- requirements.yml entries carry git transport (name: the
  ansible-collections GitHub URL, type: git, version: the existing pin)
  so the same `ansible-galaxy collection install -r requirements.yml`
  command resolves from GitHub tags.
- CI's step command stays byte-identical (tests/scripts/test_ci_workflow.py
  asserts it literally).
- Tags verified by git ls-remote; a local install to a temp path succeeds
  with no galaxy contact.
- changelog.d fragment in Fixed.

Constraints:
- Pinned versions unchanged — a bump is a deliberate re-grade (the file's
  O1 policy comment).
- The CI step command unchanged.
- One source of truth — no second pin list.
- The herdr lifecycle test and run-molecule.sh consume the same command
  and must keep working unmodified.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 every collection in requirements.yml installs via its pinned GitHub tag (type: git, version = the existing pin), tags verified by git ls-remote
- [x] #2 a local `ansible-galaxy collection install -r requirements.yml -p <tmp>` succeeds with no galaxy.ansible.com contact
- [x] #3 the CI step command in tests.yml is byte-identical and tests/scripts/test_ci_workflow.py passes unmodified
- [x] #4 changelog.d fragment in the Fixed category
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->

<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Implemented 2026-12-27 on branch `dot-518-ci-galaxy-free`, commit `9f2e850d`:
requirements.yml entries carry git transport (verified tags), the dependency
closure is pinned (library_inventory_filtering_v1@1.1.5 from its actual
repo), and a clean-environment install (fresh collections path +
ANSIBLE_HOME — CI's condition) succeeds with zero galaxy.ansible.com
contact. Consumers green unmodified (65 passed, 1 skip). Mutation
trailers cite the two observed outage failures.

Review 1616 F1 folded in: the herdr syntax-check test's galaxy reachability
preflight and skip are removed — the Git-backed install needs no live
service, so the gate runs unconditionally; live-proven passing during the
2026-12-27 outage (galaxy 503, 1 passed in 12.3s). The ansible probe falls
through to an isolated `uvx --from ansible-core` when the PATH ansible is
present but broken (DOT-513's recorded venv defect), so the test no longer
dies on a shadowing binary; the venv defect's own fix stays with DOT-513.

Landed: PR #254 merged 2026-12-27 17:46 PST as 198bb2674, after the
first genuinely green CI of the day (run 52203069074, workflow_dispatch
on the PR head, base 999a3bece — galaxy-free by this change). The local
branch dot-518-ci-galaxy-free is merged; its worktree is deletable.

Reconciled with DOT-507 (roborev 1613 F2): this change makes
requirements.yml resolve from GitHub tags, so DOT-507's separately-marked
online coverage verifies the pinned GitHub refs and the dependency closure
against the live remotes — the galaxy API is no longer in the resolve path.
Recorded in both records; DOT-507's architecture is unchanged.
<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done
<!-- DOD:BEGIN -->
<!-- DOD:END -->

## Run History
<!-- SECTION:RUN_HISTORY:BEGIN -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-972f82f70e61454fa4871f3cfe571494
type: claim_task
actor: ses_d68f32276ffe4Xb4zrAA7P5Bss
timestamp: '2026-12-28T00:03:17.281670Z'
result: succeeded
task_id: DOT-518
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '3600'
```
Maintainer-approved gate fix (CI-first ordering, 2026-12-27): implementation committed on branch dot-518-ci-galaxy-free (9f2e850d), push in flight. Orchestrator resolves questions; maintainer merges after green CI. Claim push-pending on bdavis@pop-os: the claim is committed locally at 2176ca9 and awaits an author push once the CI fix unblocks main — the claim line rides the next main push.
<!-- RUN_HISTORY_ENTRY:END -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-472f6e330cc14dcfb54a46b79fd0604a
type: release_task
actor: ses_d68f32276ffe4Xb4zrAA7P5Bss
timestamp: '2026-12-28T01:47:30.324716Z'
result: succeeded
task_id: DOT-518
from_status: inprogress
to_status: todo
```
Merged via PR #254 on green CI (run 52203069074) 2026-12-27; record closed out. Orchestrator ses_d68f32276ffe4Xb4zrAA7P5Bss.
<!-- RUN_HISTORY_ENTRY:END -->
<!-- SECTION:RUN_HISTORY:END -->
