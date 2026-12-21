---
id: DOT-435
title: Extend the topic template and topical format with decision-8 test classes
status: To Do
created_date: 2026-12-17 05:04
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
decision-8 made the use/edge-case test classes and VM integration a
requirement for every topic (spec.md § Behavior: Topics — removal leaves
consumers working; docs/TOPICS.md § Use and edge-case test classes). The
current topic template and `topical new` scaffold only lifecycle stubs, so new
topics arrive without the required test classes or a VM scenario (DOT-432's
PR #218 landed the policy and the loreai + opencode baseline; DOT-432 still
tracks the remaining decision-9 gaps).

Ship:

- Update the canonical topic template and `topical new` (the generator lives
  with topical; this repo carries the topic-format docs) to scaffold:
  install/idempotence tests, teardown/artifact/consumer-survival tests,
  enabled/absent state-transition tests, per-agent undo tests where relevant,
  and a `molecule/<os>` VM scenario skeleton wired to the shared
  `apps/lima` adapter.
- Add template validation/tests proving a generated or rendered topic carries
  the skeletons and links to `docs/TOPICS.md` / `spec.md`; document how a
  topic records classes that do not apply.
- Record the generated-topic expectations in the topic-format docs.

Constraints:

- Format/template only; rolling the classes onto existing topics is DOT-436.
- Follow decision-8, decision-9, spec.md, and docs/TOPICS.md; do not add
  topic-specific logic to the template.
- Verify the generator's options/docs before changing them (tool surface).

Related: decision-8, decision-9, DOT-432, DOT-415, DOT-78, DOT-291, DOT-451.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The topic template/topical scaffold includes the decision-8 test-class skeletons and a Lima VM scenario skeleton
- [ ] #2 Tests prove generated topics contain the required files/links and record non-applicable classes
- [ ] #3 Topic-format docs describe the scaffold and link decision-8/spec
- [ ] #4 Tool changes are verified against `topical --help` / source, with a mutation recorded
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
