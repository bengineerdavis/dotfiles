---
id: DOT-519
title: Add mechanical upgrade-task presence and changed_when contract
status: To Do
created_date: 2026-12-28 00:42
labels:
- topics
- tests
priority: medium
references:
- backlog/completed/dot-424 - topical-guard-upgrade.yaml-against-an-uninstalled-tool.md
orchestration:
  status_key: inprogress
  lease_owner: ses_e3bf7bcb8ffe9yfbRbVgIpbVhB
  lease_expires_at: '2026-12-28T02:53:07.437043Z'
  version: 1
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: The 2026-12-27 retro found the Ansible router runs upgrade before install, so upgrade command tasks can execute before their tool exists: named candidates were uv, clamav, visual-studio-code, gita, deb-get, and mise (DOT-320 covers ordering). Several changed_when expressions also checked stdout only although CLIs report status on stderr; topical fixed that pattern.

Ship:

- Add a static pytest contract over executable command/shell tasks in home/dotfiles/apps/*/tasks/upgrade.yaml: mutating upgrade commands must be gated by a presence probe and when condition, and changed_when must inspect combined stdout+stderr (or use rc/false) rather than stdout alone.
- Add presence probes and when guards to uv, clamav, visual-studio-code, gita, deb-get, mise, and apps/chrome's build task — an npm presence probe plus a guard preserving chrome's existing OS/build-flag/checkout conditions; update their changed_when expressions to include stderr.
- Prove the contract fails against deliberately broken upgrade files and passes on the fixed files, recording Mutation:/Failing-test: trailers in the commit.

Constraints:

- Keep DOT-320's router ordering ownership separate; these probes make upgrade safe regardless of phase order.
- Preserve failed_when tolerance for gita and clamav; no real provisioning, no host state changes.
- Keep ansible-lint green and follow existing topical/herdr probe patterns; no new docs/AGENTS rule when a mechanical test suffices.

Related: DOT-424 (topical reference), DOT-320, DOT-513 (neighbouring venv/ansible state), DOT-522 (Molecule doctor follow-up).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A pytest contract scans every upgrade.yaml and rejects an unguarded mutating command and a stdout-only changed_when expression
- [ ] #2 uv, clamav, visual-studio-code, gita, deb-get, mise, and apps/chrome's build task have presence probes and guards — chrome's npm probe preserving its existing OS/build-flag/checkout conditions; changed_when checks combined stdout+stderr where applicable
- [ ] #3 ansible-lint and targeted tests pass, and the contract was seen to fail against broken copies with mutation evidence in the commit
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
event_id: run-3008f7de5d7a4eb3bbf4199de5040097
type: claim_task
actor: ses_e3bf7bcb8ffe9yfbRbVgIpbVhB
timestamp: '2026-12-28T00:53:07.437128Z'
result: succeeded
task_id: DOT-519
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '7200'
```
fix retro item 3: upgrade presence and changed_when contract — claimed on bdavis@pop-os; committed locally and push-pending awaiting the author, published by the 2026-12-28 queue-sync push (author-approved)
<!-- RUN_HISTORY_ENTRY:END -->
<!-- SECTION:RUN_HISTORY:END -->
