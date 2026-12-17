---
id: DOT-430
title: 'Fix or fall back: backlog-py MCP tools fail with Daemon forwarding failed
  while the CLI works'
status: To Do
created_date: 2026-12-17 02:37
labels:
- backlog
- tooling
priority: medium
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Measured 2026-12-15 and 2026-12-16: backlog-py MCP tool calls (task_view, orchestration_claims, orchestration_stale_leases) fail with Daemon forwarding failed while the backlog-py CLI succeeds in the same repo. One session burned a parallel probe batch on the dead path before switching to the CLI.

Ship:

- A diagnosis of the daemon forwarding failure (socket, process, or config) with the probe that names the cause.
- Either a wiring fix in the owning topic or MCP config, or a documented CLI-first rule in docs/agents/issue-tracker.md, whichever the diagnosis supports.

Constraints:

- Probe the tool surface before asserting what the daemon does (AGENTS.md section Working alongside other sessions).
- If the daemon must run persistently, the fix belongs in the topic that owns the install, not in a session ad-hoc start.

Author directed 2026-12-16.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The failure is reproduced and the cause named with a cited probe (process list, socket path, or config).
- [ ] #2 Either the fix lands in the owning topic or MCP config, or the CLI-first fallback is documented where MCP users will read it.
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
