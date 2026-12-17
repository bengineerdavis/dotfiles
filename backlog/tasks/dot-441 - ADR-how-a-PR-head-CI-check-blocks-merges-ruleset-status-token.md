---
id: DOT-441
title: 'ADR: how a PR head CI check blocks merges (ruleset, status, token)'
status: To Do
created_date: 2026-12-17 16:01
dependencies:
- DOT-440
labels:
- design
- decision
- ci
- group:branch-sync-ci-gate
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: the ruleset gate changes repository merge policy and the backlog direct-push flow; the decision and its rejected options must be recorded before any settings or workflow change (DOT-440 researches the GitHub semantics first). DOT-442 implements and agent-tests the chosen route.

Ship:

- One ADR in backlog/decisions/ via backlog-py decision create recording the chosen PR-head CI gate: option B (ruleset requiring branch-sync/tests after posting that status on pull_request runs too) or the alternative the research supports (e.g. non-GITHUB_TOKEN credential so the synchronize run auto-executes and tests is required), with the rejected options and reasons.
- The ADR names the required context, how it is posted on every PR head, the bypass plan for direct-to-main backlog commits and the changelog collector, and the Evaluate-first activation sequence.
- Update DOT-442's scope to the chosen route and record the decision in this task.

Constraints:

- Depends on DOT-440; do not implement the ruleset or workflow change here.
- Record the rejected options so the decision can be revisited.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 An ADR exists in backlog/decisions/ created by backlog-py decision create.
- [ ] #2 The ADR names the chosen gate, the required context, coverage change, bypass plan, Evaluate-first activation, and rejected options.
- [ ] #3 DOT-442 is updated from the ADR.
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
