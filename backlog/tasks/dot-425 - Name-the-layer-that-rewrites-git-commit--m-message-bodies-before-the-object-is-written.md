---
id: DOT-425
title: Name the layer that rewrites git commit -m message bodies before the object
  is written
status: To Do
created_date: 2026-12-15 15:58
labels:
- git
- agents
priority: medium
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Measured 2026-12-15: a queue-mutation commit body came out reworded and longer than the text passed to git commit -m; the landed text is visible in PR #214 squash body (b539a35c). No rewriter found in prek.toml hooks, scripts/check_commit_proportionality.py, or the reflog (no amend recorded); .git/hooks holds only prek-generated shims.

Ship:

- A root-cause finding naming the layer that rewrites message text, with the cited probe that proves it, or a completed elimination list that leaves the agent harness as the only remaining suspect.

Constraints:

- Verify against the tool surface before asserting what a hook does (AGENTS.md section Working alongside other sessions).
- No history rewrite: the reworded message is already merged; this task diagnoses only, it does not edit merged history, and any guard is a separate decision.

Author approved recording 2026-12-15 after the anomaly was surfaced in session.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The rewriting layer is named with a cited probe (config, help text, or a measured run), or every candidate layer other than the agent harness is eliminated with the cited probe that eliminated it, leaving the harness as the sole remaining suspect.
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
