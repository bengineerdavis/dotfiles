---
id: DOT-440
title: Deep-research the GitHub ruleset PR-head CI gate (Perplexity Pro)
status: To Do
created_date: 2026-12-17 16:01
labels:
- research
- ci
- github
- group:branch-sync-ci-gate
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: Batch 2 item 2 needs a decision on whether to require a GitHub status on main so a synced PR head without a passing Tests result cannot merge (option B: a ruleset requiring branch-sync/tests, after extending status posting). The local facts — no branch protection or ruleset exists, no repo secrets exist — leave the GitHub semantics and the consequences for agents unsettled.

Ship:

- One Perplexity Pro deep-research run (precedent: llm -m openrouter/perplexity/sonar-deep-research; raw answer saved to docs/research/ as raw-pending, per the repo-manager precedent) answering, with citations:
  - whether Require status checks to pass on a protected branch ruleset blocks direct pushes as well as PR merges;
  - bypass actors on a personal repo (roles, GitHub Apps, Always allow vs For pull requests only) and the tradeoff that a bypass that keeps direct pushes open may also bypass the merge gate;
  - what the Evaluate enforcement mode actually does and whether it can trial a ruleset;
  - required-status coverage: commit status vs check run, how a GITHUB_TOKEN-posted commit status (statuses: write) interacts with required status checks and source-app selection;
  - consequences for the backlog direct-push carve-out and the changelog collector;
  - what a gh pr merge from an agent token sees when a required status is missing or pending.
- A ranked recommendation with rejected options recorded.

Constraints:

- The raw deep-research answer is source-unverified; verify load-bearing claims against GitHub docs before an ADR records them.
- Do not change repository settings or workflows in this task.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Answers whether ruleset required status checks block direct pushes or only PR merges, with a GitHub docs citation.
- [ ] #2 Explains bypass actors in a personal repo and Evaluate mode.
- [ ] #3 Compares commit status vs check run required contexts and how GITHUB_TOKEN-posted statuses count.
- [ ] #4 Records consequences for backlog direct pushes and the changelog collector.
- [ ] #5 Records a ranked recommendation with rejected options.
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
