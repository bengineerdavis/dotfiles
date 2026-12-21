---
id: DOT-486
title: Make the dotagents version-owner guard cover every caller and npm spelling
status: To Do
created_date: 2026-12-21 04:29
updated_date: 2026-12-21 04:29
orchestration:
  status_key: inprogress
  # Claim push-pending on pop-os (2026-12-21T05:40Z, ses_d68f32276ffe4Xb4zrAA7P5Bss):
  # agents cannot push, so this claim is local until the author pushes main.
  lease_owner: ses_d68f32276ffe4Xb4zrAA7P5Bss
  lease_expires_at: '2026-12-21T06:34:39.191763Z'
  version: 1
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The DOT-410 drift test scans three hardcoded files and rejects only `@latest` or an explicitly different version. Session review found that standalone `skill-trust resolve` still fetches through `@latest`, while `npx -y @sentry/dotagents` has no version suffix for the regex to catch but still selects the registry's default dist-tag.

Ship:

- Route standalone `skill-trust resolve` through the pinned `dotagents` executable and cover every executable dotagents inventory or sync surface, including `tools/skill-trust/skill_trust/cli.py`, without treating comments or changelogs as invocations.
- Reject unversioned npm package specs; accept only the bare pinned executable or an explicit package version equal to the mise pin.
- Add mutation coverage proving that a newly discovered caller and an unversioned-npx spelling each fail the guard.

Constraints:

- Preserve the documented bootstrap path that invokes npx with the exact pin, and preserve PR #187's false-positive fix for prose that merely mentions dotagents.
- Coordinate with the active PR #225 and skill-trust owners; land this as follow-up work rather than rewriting their branches.
- Prove each mutation fails before running `uv run --frozen pytest tests/topics/test_dotagents_version_owner.py -q` as the focused verification.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Standalone skill-trust resolve uses the pinned executable, and every executable inventory or sync surface is covered without comment or changelog false positives
- [ ] #2 An unversioned npm package spec fails, while the bare pinned executable and an explicit spec equal to the mise pin remain valid
- [ ] #3 Removing a caller from the hardcoded surface list and inserting unversioned npx are both seen to fail the guard
- [ ] #4 uv run --frozen pytest tests/topics/test_dotagents_version_owner.py -q passes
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

## Run History
<!-- SECTION:RUN_HISTORY:BEGIN -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-e570c8991c8b43809ccd62badd70a3c7
type: claim_task
actor: ses_d68f32276ffe4Xb4zrAA7P5Bss
timestamp: '2026-12-21T05:34:39.191821Z'
result: succeeded
task_id: DOT-486
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '3600'
```
DOT-486 implementation from the dot-410 retro handoff; worktree dot-410-semantic-closeout-retro, branch renamed dot-486-guard-callers; maintainer chose this slice
<!-- RUN_HISTORY_ENTRY:END -->
<!-- SECTION:RUN_HISTORY:END -->
