---
id: DOT-445
title: Push claim commits promptly or mark claims push-pending
status: Done
created_date: 2026-12-18 02:53
updated_date: 2026-12-18 02:55
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
A claim committed to local main but not pushed coordinates nothing cross-machine: the other machine's queue view never sees it. On 2026-12-16 two machines raced DOT-280 — the local claim f776b728 sat unpushed while the other machine claimed, verified, review-fixed, and landed the work as PR #221, all while the local lease was live. AGENTS.md documents the § Claimed gap (a claim on an unmerged branch cannot be read), but the same gap applies to unpushed claim commits on main.

Ship:

- AGENTS.md rule in the backlog/ carve-out section: a claim commit is pushed before work starts, or the task file/claim line marks it push-pending with the reason
- The rule names the failure mode: an unpushed claim is invisible to other machines and a race can spend a machine's full work on a task another machine already landed

Constraints:

- Docs-only change (AGENTS.md, possibly docs/PROCESS.md); git push permissions are unchanged (author-tier for agents)
- A session that cannot push (permission-blocked) falls under the push-pending marking, not the push requirement

Decision record: Session retro 2026-12-17 (whisperx/DOT-280 session): § Claimed gap confirmed live in both the branch and unpushed-commit shapes.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 AGENTS.md carries the push-or-mark rule for claim commits in the carve-out section (grep finds it)
- [ ] #2 The rule covers the permission-blocked fallback (mark push-pending) explicitly
- [ ] #3 skillet validate . exits 0 and the doc-link/doc-integrity tests stay green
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
