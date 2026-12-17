---
id: DOT-429
title: Let task claims supersede leases whose lease_expires_at is in the past
status: To Do
created_date: 2026-12-17 02:37
labels:
- backlog
- process
priority: medium
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Measured 2026-12-15: DOT-280 lease expired 2026-10-30 but orchestration claim rejected the fresh claim (from_status inprogress to inprogress not allowed) until a manual release; 14 stale leases sat on the board. AGENTS.md states leases expire on their own - true for reporting (stale-leases), false for claiming.

Ship:

- An upstream backlog-md-py change (issue or PR, per docs/BACKLOG-UPSTREAM-CONFIG.md) so claim supersedes a lease whose lease_expires_at is past, recording the supersession in run history.
- Repo-side fallback documented in docs/agents/issue-tracker.md: the release-then-claim recipe for stale leases, until upstream lands.

Constraints:

- backlog-py is an external dependency (mise pipx:backlog-md-py, DOT-251): the fix lands upstream, not as a local patch - build ladder says outsource; author directed 2026-12-16.
- Record which backlog-md-py release carries the change once known.

Author directed 2026-12-16 after the release-then-claim friction was measured.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 An upstream backlog-md-py issue or PR exists for claim-supersedes-expired-lease, with the measured DOT-280 case as the reproducing example.
- [ ] #2 docs/agents/issue-tracker.md documents the release-then-claim recipe with the stale-leases command and names the upstream issue.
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
