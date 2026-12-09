---
id: DOT-317
title: changelog collector never deletes fragments — mv-then-git-rm ordering is dead
  code
status: Done
created_date: 2026-11-09 00:07
orchestration:
  status_key: todo
  version: 4
updated_date: 2026-12-09 16:47
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`.github/workflows/changelog.yml` collects a PR's changelog fragments into
CHANGELOG.md but never deletes the source fragments. Every collect commit
changes only CHANGELOG.md; the `changelog.d/*.md` files accumulate as orphans.

Root cause is an ordering bug in the "Collect only this PR's fragments" step:
the script first `mv -- "$fragment" "$work/fragments/"` (moving the fragment
out of the repo into a scratch dir), then later loops over the *original*
`fragments-to-collect` list and runs `git rm` only when `[[ -f "$fragment" ]]`
— but the file is already gone, so `git rm` never fires and the deletion is
never committed. The second loop is dead code.

Measured 2026-11-08: collect PR #145 (`b8c3382`) and collect PR #147
(`b8bd406`) both wrote CHANGELOG entries but left their source fragments
tracked on main. Same for PR #135 (`32913ff`): the `lore_help_trap` fragment
content is under PR #135 in CHANGELOG but the file still lingers. Orphans were
manually `git rm`'d for #145/#147 in f2d02d1; the #135 fragments are another
PR's and are not swept here.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The collector deletes each fragment it collects from `changelog.d/`, in the same commit that adds the CHANGELOG entry
- [x] #2 A test feeds a synthetic PR with one fragment and asserts both the changelog entry and the fragment removal
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->
**Implementation (2026-12-09)** — branch `backlog-DOT-317`, PR #206. The collect loop copies each fragment into the scratch dir (`cp`) instead of moving it, so the guarded `git rm` loop below stages every deletion in the same commit. `tests/scripts/test_changelog_workflow.py` now runs the real script against a throwaway repo with a bare `origin` and a stub `gh`: one test asserts the entry and the deletion are in one commit, another asserts a partially collected PR still collects the rest.

Mutation recorded: restoring `mv` in place of `cp` fails both new tests with the fragment still tracked.
<!-- SECTION:IMPLEMENTATION_NOTES:END -->
## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Fixed in PR #206 (merge commit `be0f67f14`), branch `backlog-DOT-317`.

The collect loop copies each fragment into the scratch dir instead of moving
it, so the guarded `git rm` stages the deletion in the same commit as the
CHANGELOG entry. Copy was chosen over `git rm`-before-`mv` so the existing
per-fragment skip for a partially collected PR keeps working unchanged.

Verified live on the first collector run after merge: `2d920bdb8` added 13
lines to CHANGELOG.md and deleted
`changelog.d/20261209_170000_changelog_collect_deletes_fragments.md`.

The two new tests run the real workflow script against a throwaway git repo
with a bare `origin` and a stub `gh`. Mutation: restoring `mv` in place of
`cp` fails both with the fragment still tracked.

The pre-existing orphans are out of scope and queued as DOT-406.
<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done
<!-- DOD:BEGIN -->
<!-- DOD:END -->

## Run History
<!-- SECTION:RUN_HISTORY:BEGIN -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-c9203baa14be47fb9781a47cc3ef98ef
type: claim_task
actor: opencode
timestamp: '2026-12-03T06:29:21.467175Z'
result: succeeded
task_id: DOT-317
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '3600'
```
<!-- RUN_HISTORY_ENTRY:END -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-e961a23dd1bf444ebc95237f85cf7f1e
type: release_task
actor: opencode
timestamp: '2026-12-09T16:21:09.935851Z'
result: succeeded
task_id: DOT-317
from_status: inprogress
to_status: todo
```
lease expired on 2026-12-03; re-claiming from the current worktree
<!-- RUN_HISTORY_ENTRY:END -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-251299602f14495d8d163484325175ff
type: claim_task
actor: opencode
timestamp: '2026-12-09T16:21:10.362059Z'
result: succeeded
task_id: DOT-317
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '3600'
```
fresh worktree .worktrees/backlog-DOT-317; author unavailable after restart, defaulting to fresh worktree and branch
<!-- RUN_HISTORY_ENTRY:END -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-901c26e3fe274e7fa259b19f333ff5d5
type: release_task
actor: opencode
timestamp: '2026-12-09T16:43:09.767309Z'
result: succeeded
task_id: DOT-317
from_status: inprogress
to_status: todo
```
PR #206 is open and awaiting merge; releasing the worktree lease
<!-- RUN_HISTORY_ENTRY:END -->
<!-- SECTION:RUN_HISTORY:END -->
