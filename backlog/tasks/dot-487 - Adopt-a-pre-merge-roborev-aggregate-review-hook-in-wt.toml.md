---
id: DOT-487
title: Adopt a pre-merge roborev aggregate review hook in wt.toml
status: To Do
created_date: 2026-12-21 05:32
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The DOT-410 semantic-review/closeout retro (2026-12-21) recommends the integration point as the review trigger: a Worktrunk pre-merge hook running an aggregate roborev review of the branch before it lands on main. PR #229 gates commit (cheap staged-diff review) and push (whole-branch review); neither sees the merge step.

Ship:

- A `pre-merge` hook in `.config/wt.toml` running `roborev review --branch --wait --quiet` with a host-without-roborev skip, published by PR.
- The hook's known limitations recorded in the PR body and this task.

Constraints:

- Complements PR #229 (prek commit/push gates); it does not modify prek.toml or .roborev.toml.
- Reuses existing tools only: no scheduler, daemon, or cleanup engine.
- PR with human review — the hook gates merges, a policy surface.
- The full close-lifecycle design settles in agentic-project-template APT-65; this is the maintainer-authorized interim adoption.

Agreed with the maintainer 2026-12-21: adopt the pre-merge aggregate review now as the patched solution while APT-64/65 settle the contract.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 wt hook show lists the pre-merge hook, and a failing aggregate review blocks wt merge
- [ ] #2 On a host without roborev the hook exits 0 and the merge proceeds
- [ ] #3 The hook's known limitations (an empty review range passes without a review — measured 2026-12-21; local wt merge coverage only) are recorded in the PR body and this task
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
