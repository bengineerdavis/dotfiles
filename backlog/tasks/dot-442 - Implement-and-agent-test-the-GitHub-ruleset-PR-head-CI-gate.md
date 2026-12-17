---
id: DOT-442
title: Implement and agent-test the GitHub ruleset PR-head CI gate
status: To Do
created_date: 2026-12-17 16:01
dependencies:
- DOT-441
labels:
- ci
- testing
- agents
- group:branch-sync-ci-gate
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: option B from Batch 2 item 2 puts the PR-head CI gate where it can actually block merges — a GitHub ruleset on main requiring a status carried by the current PR head. It is backlogged because the implications for agent merges, the backlog direct-push carve-out and the changelog collector need testing before it is trusted.

Ship:

- Extend tests.yml (or the mechanism the ADR selects) so every eligible PR head carries the required result — e.g. post commit status branch-sync/tests on pull_request runs at github.event.pull_request.head.sha as well as on workflow_dispatch runs at github.sha.
- Create the GitHub ruleset in Evaluate mode first, record what it would block, then activate it deliberately per the ADR's bypass plan.
- Test the implications with agents: an agent's gh pr merge when the required status is missing or pending, a direct backlog commit push to main, a pushed branch to main, and the changelog collector's post-merge push; record results in this task.
- Update docs/BRANCH-SYNC.md and AGENTS.md § Merge gates with the active rule and how to see/require it.

Constraints:

- Starts from DOT-441's ADR; follow its chosen scope and bypass plan.
- Workflow/permission changes are policy surface: branch + PR, human review, no self-merge.

Decision record: (filled by DOT-441.)
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Every eligible PR head carries the required status/check by the route the ADR chose.
- [ ] #2 The ruleset is tested in Evaluate mode and its observed blocks are recorded before activation.
- [ ] #3 Agent implications are measured and recorded: gh pr merge blocked on a missing/pending status, direct backlog push to main, and changelog collector push.
- [ ] #4 docs/BRANCH-SYNC.md and AGENTS.md § Merge gates document the active rule.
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
