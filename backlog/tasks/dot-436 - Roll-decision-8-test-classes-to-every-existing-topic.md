---
id: DOT-436
title: Roll decision-8 test classes to every existing topic
status: To Do
created_date: 2026-12-17 05:04
dependencies:
- DOT-435
updated_date: 2026-12-21 02:49
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
decision-8 requires every topic to reverse its owned state, leave consumers
working, surface teardown failures, and cover the use/edge-case classes in
docs/TOPICS.md including a VM scenario. DOT-432's PR #218 landed the policy
and loreai + opencode baseline (remaining gaps stay in DOT-432); the other
topics predate the contract and have uneven teardown/removal tests and no VM
scenarios.

Ship:

- Audit every topic under home/dotfiles/apps against the decision-8 classes
  and record the result per topic (covered, missing, not-applicable).
- Add the missing unit tests and VM scenario per supported/testable OS,
  starting with topics that configure other tools/agents (opencode, dotagents,
  claude-code, mise, apt, etc.); split per-topic work items from the audit.
- Make a topic's implementation notes state any class that does not apply
  rather than leaving it silent.

Constraints:

- Uses the topic-format changes from DOT-435; do not redefine the contract
  here.
- Keep the shared Lima adapter and cleanup guarantees; no long-lived VMs or
  host state changes.
- Record mutations for new/changed tests; VM runs report unverified OS gaps
  honestly.

Related: decision-8, decision-9, DOT-432, DOT-435, DOT-415, DOT-451, DOT-454.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A per-topic audit lists every topic's coverage of the decision-8 test classes and VM scenarios
- [ ] #2 Each applicable topic has the missing install/removal/consumer/state tests and a VM scenario, or a recorded not-applicable reason
- [ ] #3 Per-topic follow-up work items exist for remaining gaps; new/changed tests carry mutation evidence and VM results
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
