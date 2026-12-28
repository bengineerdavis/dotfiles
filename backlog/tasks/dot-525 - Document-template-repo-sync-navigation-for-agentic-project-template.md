---
id: DOT-525
title: Document template-repo sync navigation for agentic-project-template
status: To Do
created_date: 2026-12-28 00:50
labels:
- docs
priority: low
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: On 2026-12-27 the local agentic-project-template shared checkout was diverged 26 ahead / 71 behind origin/main, with duplicate APT-69/APT-32 cache warnings and foreign uncommitted changes; newer tasks live on origin/main and APT-73 exists only on open PR #30. Work safely used a fresh worktree from origin/main, but the hazard is only in a session handoff, not a standing pointer.

Ship:

- Add a concise cross-repo navigation pointer in dotfiles AGENTS.md § Cross-repo changes (or the owning docs pointer if DOT-463 settles elsewhere): before queue/task work in agentic-project-template, fetch origin/main and worktree from it; treat the shared checkout's divergence and uncommitted files as foreign state, never clean them.
- Note APT-76 / PR #32 and APT-73/PR #30 as the referenced template tasks and that APT-73 is only on the PR branch; no template shared-checkout edits.
- Keep the pointer one line referencing existing worktree/cross-repo sections; no incident history restatement.

Constraints:

- Dotfiles governance/doc change: branch and PR, human review; do not edit the template repo in this task except explicitly approved follow-up.
- Respect DOT-523 AGENTS pruning and DOT-463 placement policy; avoid adding sprawl.
- Leave template shared checkout mise.toml modification and untracked apt-40 task untouched.

Related: DOT-506, DOT-523, template PR #32 (APT-76), template PR #30 (APT-73).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A concise cross-repo pointer states that agentic-project-template work starts from a fresh worktree of origin/main and never cleans the shared checkout's foreign divergence
- [ ] #2 The pointer names APT-76/PR #32 and APT-73/PR #30 availability and references existing sections without incident restatement
- [ ] #3 Docs convention tests pass; template shared checkout and foreign files remain untouched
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
