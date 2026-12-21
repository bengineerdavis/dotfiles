---
id: DOT-447
title: Settle how loreai's opencode plugin is registered without editing the chezmoi-deployed
  opencode.jsonc
status: Done
created_date: 2026-12-18 03:24
labels:
- research
priority: high
orchestration:
  status_key: todo
  version: 2
updated_date: 2026-12-18 17:59
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
A 2026-12-17 probe on a disposable Lima Debian guest (opencode v2.5.1) showed `opencode plugin add` and `plugin remove` both edit the chezmoi-deployed `opencode.jsonc` in place: `add` writes a `plugins` key, `remove` empties it, and `remove` ignores the singular `plugin` key the template renders. Under decision-9 that edit makes the scoped apply skip the file and exit 3, on install and on remove. decision-9 stays proposed until this settles.

Ship:

- a probe of whether opencode v2 loads a plugin listed under `plugins` in the rendered file without running `plugin add`
- a probe of whether `plugin add` changes the file when the entry is already listed
- a probe of whether v2's loader reads the singular `plugin` key at all
- a recommendation for the registration path, recorded in decision-9, which then moves to accepted or records the change

Constraints:

- run every probe on a disposable guest with no other opencode service; the host's own service held the managed port on 2026-12-17 and made the first probe inconclusive
- keep probe scripts and output in the worktree's `.scratch/` (PR #234)
- research only: changes to the template, `contribs/` or topic tasks go through their own tasks

Agreed with the author 2026-12-17: settle the registration path with a probe before deciding (Q19, option a).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 opencode v2 loading a plugin listed under `plugins` without `plugin add` is measured and recorded
- [x] #2 `plugin add` behaviour against an already-listed entry is measured and recorded
- [x] #3 Whether v2's loader reads the singular `plugin` key is measured and recorded
- [x] #4 decision-9 records the chosen registration path and its status is updated
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->

<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Probed on disposable Lima Debian guests, opencode v2.5.1, 2026-12-17/18. (1) A plugin under `plugins` loads without `plugin add` only when its package is already downloaded; listing alone downloads nothing. (2) `plugin add` with the entry already under `plugins` prints 'already configured', exits 0, file checksum unchanged. (3) v2's loader reads singular `plugin` too, but `plugin remove` ignores it. Chosen path (author, 2026-12-18): render `plugins`, run `plugin add` only to download, never `plugin remove` against the rendered file. Recorded in decision-9 (f2dec3b9 on agent/topic-ownership-adr-v2), now accepted. `/api/plugin --standalone` is not load-state evidence. Raw output kept in the worktree's .scratch/.
<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done
<!-- DOD:BEGIN -->
<!-- DOD:END -->

## Run History
<!-- SECTION:RUN_HISTORY:BEGIN -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-30465c1d6c02479b9683a4c7340f057a
type: claim_task
actor: opencode@L37V3P6GQ3
timestamp: '2026-12-18T03:58:21.512447Z'
result: succeeded
task_id: DOT-447
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '14400'
```
decision-9 blocker; PR held until this settles (option b)
<!-- RUN_HISTORY_ENTRY:END -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-ad18b501cf4a429bac5bfcf02520eb27
type: release_task
actor: opencode@L37V3P6GQ3
timestamp: '2026-12-18T17:59:17.725626Z'
result: succeeded
task_id: DOT-447
from_status: inprogress
to_status: todo
```
done; decision-9 accepted
<!-- RUN_HISTORY_ENTRY:END -->
<!-- SECTION:RUN_HISTORY:END -->
