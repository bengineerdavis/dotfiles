---
id: DOT-449
title: Probe the opencode binary only when loreai decides whether opencode is installed
status: To Do
created_date: 2026-12-18 03:31
labels:
- bug
priority: high
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`apps/loreai/tasks/agents.yaml:49-50` treats `~/.config/opencode/opencode.jsonc` as proof opencode exists. After opencode is removed the file can remain, so loreai runs opencode steps with no binary.

Ship:

- the probe uses `command -v opencode` only
- a test where the config file exists and the binary does not, and loreai skips its opencode steps

Constraints:

- decision-9: the extender re-checks by probing the host's binary, never its config
- PR #218 is merged (including decision-9 commit 5ff316a3c); check DOT-432's remaining work before starting
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 agents.yaml probes the opencode binary only
- [ ] #2 A test with the config present and the binary absent shows the opencode steps skipped, and was seen to fail against the old probe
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
