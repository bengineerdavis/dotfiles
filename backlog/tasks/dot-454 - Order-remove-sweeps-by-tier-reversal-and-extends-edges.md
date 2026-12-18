---
id: DOT-454
title: Order remove sweeps by tier reversal and extends edges
status: To Do
created_date: 2026-12-18 03:31
dependencies:
- DOT-451
priority: high
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
decision-9: extensions install last and remove first. Today `--tags remove` runs tiers in install order (`playbook.yaml:262-302`), so homebrew goes before the apps that need it, and loreai precedes opencode only alphabetically.

Ship:

- `topic-resolution` reads extends edges from `contribs/<host>.<point>.<ext>` names; an edge sets order only and never fails a run
- remove runs tiers app, runtime-manager, pkg-manager; within a tier extenders before hosts and consumers before providers
- install keeps its order, with hosts before extenders
- tests for both orders, including an extender whose name sorts after its host

Constraints:

- changes stay in `roles/topic-resolution` and `playbook.yaml`; no new files per topic
- a topic with no edges keeps its alphabetical slot in its tier
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Extends edges are read from contribs/ names and never fail a run
- [ ] #2 Remove sweeps run tiers in reverse with edges ordering within a tier
- [ ] #3 Tests cover both orders and an extender sorting after its host, and were seen to fail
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
