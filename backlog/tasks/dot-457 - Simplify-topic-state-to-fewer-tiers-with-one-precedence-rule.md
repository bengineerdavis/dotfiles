---
id: DOT-457
title: Simplify topic state to fewer tiers with one precedence rule
status: To Do
created_date: 2026-12-19 00:23
labels:
- refactor
priority: high
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Topic state has three tiers today: fleet-wide `topics.state` and per-host `machines.<host>.topics.state` in `machines.yml` (committed), plus the machine-local `topics.json` disabled list. Three copies of the merge logic read them (`dot_zshrc.tmpl:5-23`, `opencode.jsonc.tmpl:45-90`, `playbook.yaml:117-182`). When `topics.json` exists it replaces the committed absent set wholesale, so a committed `absent` silently reverts to enabled on any machine that ever ran `topic-state`.

Ship:

- an ADR choosing the tiers that remain and one per-topic precedence rule
- `machines.yml` and `topics.json` migrated to that shape, with `topic-state` writing it
- `docs/TOPICS.md` § Per-machine topic enablement updated

Constraints:

- a behaviour change: the author decides the shape before any code
- the three existing readers keep working until DOT-458 replaces them
- every disagreement between tiers stays reported, never silent

Agreed with the author 2026-12-18: simplify the state model first (C), then build one reader (A).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 An ADR records the remaining tiers and the precedence rule
- [ ] #2 machines.yml, topics.json and topic-state use the new shape, with a test seen to fail
- [ ] #3 docs/TOPICS.md describes the new model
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
