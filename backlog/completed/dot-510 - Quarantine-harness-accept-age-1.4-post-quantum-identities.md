---
id: DOT-510
title: 'Quarantine harness: accept age 1.4 post-quantum identities'
status: Done
created_date: 2026-12-27 16:47
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

why: age v1.4.0 generates post-quantum identities (`AGE-SECRET-KEY-PQ-1...`) while the quarantine harness regex (`tests/quarantine/quarantine_harness.py` SECRET_RE) predates that format and matches only the classic `AGE-SECRET-KEY-1...` form. On machines running age 1.4 all 15 tests in tests/quarantine/test_quarantine.py error at the `initialised` fixture, and the pre-push python-matrix gate is red there.

Ship:

- The widened SECRET_RE matching both classic and post-quantum identities, with a comment citing the measured PQ format.
- Red-before (measured 15 fixture errors) / green-after evidence, recorded as Mutation:/Failing-test: trailers on the fix commit.
- A changelog.d fragment in the Fixed category.

Constraints:

- The regex must still match classic identities — probe both directions before and after editing.
- No edits to scripts/check_suite_baseline.py EXPECTED_FAILURES or the AGENTS.md known-failures table: a machine-version failure must never be baselined.
- spec.md § Verification: a changed test path is seen to fail first against the unfixed harness.
- Repo commit rules: `git commit -o <paths>`, never a bare `git commit`.

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [x] #1 SECRET_RE accepts both the classic AGE-SECRET-KEY-1... and the post-quantum AGE-SECRET-KEY-PQ-1... forms, and the quarantine suite passes on a machine running age v1.4.0
- [x] #2 The changed harness was seen failing before the fix (measured 2026-12-27: 15 fixture errors), with Mutation:/Failing-test: trailers on the fix commit verifiable via git interpret-trailers
- [x] #3 A changelog.d fragment exists, written for a CHANGELOG.md reader

<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->

<!-- SECTION:IMPLEMENTATION_NOTES:END -->

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->

<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

Shipped as PR #252 (merged as a365a7217 from the subsession's single-commit
branch backlog-DOT-510). The quarantine harness accepts both classic and age
1.4 post-quantum identity stanzas, with the age boundary pinned by test.

Implemented 2026-12-27 by the writer subagent (orchestrator ses_d68f32276ffe4Xb4zrAA7P5Bss) on branch `dot-510-age-pq`, commit `2ada464d`. The measured PQ format matched the task's description exactly (`AGE-SECRET-KEY-PQ-1...`, default for age-keygen and quarantine init; classic via `-pq=false`). SECRET_RE widened with an optional `(?:PQ-)?` group; both directions probed. Red: the 15 fixture errors re-produced by reverting the regex; green: tests/quarantine 15 passed on age v1.4.0. Trailers verified via interpret-trailers; changelog.d fragment added (Fixed). Two safe defaults chosen and recorded: `git add` of the untracked fragment before `git commit -o` (the literal command cannot stage a new file), and 15 individual Failing-test: trailer lines (exact node IDs, per house style). age v1.4.0 confirmed the latest mise version — no upgrade pending. Landed as PR #252 (2026-12-28); main's matrix unblocked on merge.

Reconciled 2026-12-27 ~15:45 PST: a second, content-identical implementation
(commit 1b7fba200, the parallel session's — same regex, its own trailers and
changelog fragment) was pushed and opened as PR #252 while this record's
original path awaited its push window. PR #252 is the landing path; commit
2ada464d and branch dot-510-age-pq are superseded (retained locally until the
merge, then deletable). main's unpushed history was rebased in between; the
commit SHAs git log shows for this record are the post-rebase ones.

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done

<!-- DOD:BEGIN -->

<!-- DOD:END -->

## Run History

<!-- SECTION:RUN_HISTORY:BEGIN -->

<!-- RUN_HISTORY_ENTRY:BEGIN -->

```yaml
event_id: run-e6c54ba479ae427f8479e4e490deeb51
type: claim_task
actor: bdavis@pop-os (opencode subsession)
timestamp: '2026-12-27T16:50:08.640695Z'
result: succeeded
task_id: DOT-510
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '3600'
```

subsession fixing the quarantine harness

<!-- RUN_HISTORY_ENTRY:END -->

<!-- RUN_HISTORY_ENTRY:BEGIN -->

```yaml
event_id: run-54682334eec145acbb8ab350cc5ee996
type: release_task
actor: bdavis@pop-os (opencode subsession)
timestamp: '2026-12-27T21:23:16.451193Z'
result: succeeded
task_id: DOT-510
from_status: inprogress
to_status: todo
```

Lease lapsed 17:50; maintainer directed the handoff to a new subsession 2026-12-27

<!-- RUN_HISTORY_ENTRY:END -->

<!-- RUN_HISTORY_ENTRY:BEGIN -->

```yaml
event_id: run-bf9ed01803024330a0283e7d7bd0e33e
type: claim_task
actor: ses_d68f32276ffe4Xb4zrAA7P5Bss
timestamp: '2026-12-27T21:23:17.060446Z'
result: succeeded
task_id: DOT-510
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '3600'
```

Maintainer directed the subsession handoff: writer subagent in worktree .worktrees/dot-510-age-pq on branch dot-510-age-pq; orchestrator resolves questions, maintainer relayed via interaction-questioning. age is already 1.4.0 (mise latest, no newer available) — the fix targets the installed 1.4.0 output. Push-pending on pop-os.

<!-- RUN_HISTORY_ENTRY:END -->

<!-- RUN_HISTORY_ENTRY:BEGIN -->

```yaml
event_id: run-4fb5eee6dabd42eba91f8842b20487ba
type: release_task
actor: ses_d68f32276ffe4Xb4zrAA7P5Bss
timestamp: '2026-12-27T23:29:24.781289Z'
result: succeeded
task_id: DOT-510
from_status: inprogress
to_status: todo
```

Implementation phase complete: the fix lands via PR #252 (the other writer's content-identical commit); record reconciliation by the orchestrator is a queue write, not task work. 2026-12-27.

<!-- RUN_HISTORY_ENTRY:END -->

<!-- SECTION:RUN_HISTORY:END -->
