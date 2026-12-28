---
id: DOT-459
title: Reconcile DOT-276 and DOT-410 stale claims against what actually landed
status: To Do
created_date: 2026-12-20 22:31
labels:
- reconciliation
- backlog
priority: medium
references:
- backlog/tasks/dot-276 - Deploy-the-mise-global-config-as-a-chezmoi-managed-copy.md
- backlog/completed/dot-410 - Make-one-dotagents-version-own-the-state-the-topic-installs-and-the-guard-audits.md
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The orchestration queue reports DOT-276 and DOT-410 as stale_claim with status inprogress (measured 2026-12-17). DOT-276's own notes record PR #108 merged and the scoped apply verified on 2026-10-29, so its status contradicts its record; DOT-410's state is unverified.

Ship:

- A per-task verdict for DOT-276 and DOT-410: done, still in flight, or abandoned, each with the evidence (merged PR, deployed state, branch) cited.
- The matching queue change for each verdict: close with a final summary, release the expired lease, or leave it with a note naming the owner.

Constraints:

- Verify against git, PRs and deployed state, not the task prose alone.
- Do not close a task another session may still own without a recorded reason; release leases through `orchestration release`, never by hand-editing frontmatter.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 DOT-276 and DOT-410 each have a verdict with cited evidence
- [ ] #2 Each task's queue state matches its verdict, and orchestration queue no longer reports either as stale_claim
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
