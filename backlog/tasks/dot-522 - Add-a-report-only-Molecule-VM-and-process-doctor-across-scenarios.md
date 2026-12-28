---
id: DOT-522
title: Add a report-only Molecule VM and process doctor across scenarios
status: To Do
created_date: 2026-12-28 00:46
labels:
- tooling
- topics
priority: medium
references:
- backlog/tasks/dot-309 - Guarantee-a-killed-VM-test-run-leaves-no-VM-behind.md
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: The 2026-12-27 retro found an orphaned topical-mol QEMU VM from Dec 16 (6d13h, 4GB) under an isolated LIMA_HOME /tmp/lima-dd1f... that default limactl list did not show. scripts/run-molecule.sh already warns for the current scenario's Lima root and counts stray /tmp/lima-* roots without reaping, but cannot discover state across all scenarios/checkouts or stale MCP server processes.

Ship:

- Add an explicit report-only doctor mode (extend scripts/run-molecule.sh or add a sibling script) that scans all Molecule state directories under the wrapper's resolved root, ${XDG_STATE_HOME:-$HOME/.local/state}/molecule/*/*/*, plus matching temp Lima roots, reporting scenario, VM/process identity, age and size; include stale roborev mcp serve process counts/RSS (observed 7 growing to 9, ~303 MB) as a separate reported finding.
- Provide targeted, opt-in teardown actions for a named scenario's state with confirmation; never auto-reap and never touch another checkout's running work.
- Add tests using fake state directories/processes proving discovery, report-only default, and targeted cleanup behavior; one discovery case redirects XDG_STATE_HOME at a fake state directory so the non-default location is observable; record mutation evidence in commit trailers.

Constraints:

- Preserve the existing never-auto-reap contract in tests/run_molecule; the doctor only reports unless an explicit target is named.
- Do not delete other sessions' state or live VMs; cross-check PID/owner before suggesting cleanup.
- Report-only diagnostic; do not add a blocking hook or machine-local state to suite baselines.

Related: DOT-303, DOT-309, DOT-323, DOT-325, DOT-506, DOT-520.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A report-only doctor scans all Molecule state dirs under the wrapper's resolved root ${XDG_STATE_HOME:-$HOME/.local/state}/molecule/*/*/* plus matching Lima temp roots, reporting scenario, VM/process, age, size, and stale roborev mcp serve processes
- [ ] #2 Targeted opt-in teardown works for a named scenario without auto-reaping or touching other checkouts' state
- [ ] #3 Tests cover discovery at the resolved root — including a case with XDG_STATE_HOME redirected at a fake state directory — report-only default, and targeted cleanup with mutation evidence in commit trailers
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
