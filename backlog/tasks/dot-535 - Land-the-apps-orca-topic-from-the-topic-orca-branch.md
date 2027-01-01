---
id: DOT-535
title: Land the apps/orca topic from the topic-orca branch
status: To Do
created_date: 2026-12-29 00:08
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

The apps/orca topic (Debian AppImage install, probe hardening, tests) exists on branch topic-orca and has not merged to main. Land it: PR, review, merge, and record the merge in this task. DOT-528 (macOS cask support) stacks on it and is blocked until this is Done.

Ship:

- the topic-orca branch is pushed, opened as a PR, reviewed, and merged
- home/dotfiles/apps/orca exists on main after the merge

Decision record: parent task created 2026-12-28 per roborev review 1819 — DOT-528's blocking edge must be a real queue dependency, not prose.

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [ ] #1 the topic-orca branch is pushed, opened as a PR, reviewed, and merged; the PR number and merge commit are recorded in this task's Final Summary
- [ ] #2 after the merge, `git ls-tree main home/dotfiles/apps/orca` is non-empty — the topic exists on main and DOT-528's dependency edge resolves

<!-- DOT-528 depends on this task; closing it prematurely re-exposes DOT-528 before its base topic exists. -->

<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->

Session state (apps/orca session, 2026-12-31 — the compaction checkpoint for
this work):

- Branch `topic-orca`, worktree `.worktrees/topic-orca`, 9 commits ahead of
  its base, clean tree: 76d4be82c (topic creation incl. roborev-1782 fixes)
  → 91abb5676/3e91375f1/1df00884b/851ef1f2f/3b3200959 (roborev 1790/1793/1796/1799/1801
  review fixes) → 2d8526c9 (interpreter pin: /usr/bin/python3 — mise python3.15
  shim has no default, broke fact-gathering under `mise exec`) → ddef16a4
  (metadata-fetch retries: transient GitHub timeout failed an idempotent
  provision) → 284b0f50a (teardown targets the recorded data home via a
  XDG_STATE_HOME stamp; icon block/always cleanup; fresh-account --check
  regression suite; conftest.py for the ansible discovery helper).
- Real-machine verification done on pop-os from the branch (author-directed
  branch-first test): install sha512-verified, guard probe, icon
  byte-identical to fresh extraction, desktop-file-validate PASS, idempotent
  re-run changed=0, teardown reversal (artifacts gone, ~/.config/orca user
  data preserved and reported), reinstall on a newer upstream release.
- Every per-commit roborev review (1782–1803) is answered and closed; the
  branch review (job 1806, verdict F) findings on queue prose are owned by
  their tasks; the one topic-code finding (check-mode fresh dir) is fixed by
  284b0f50a with a mutation-proven regression suite.
- Remaining for this task: sync main (origin/main moved; local main was 33
  commits ahead on 2026-12-31 — pull --rebase first), rebase/merge the branch
  onto updated main, push, open the PR (body at
  ~/.cache/tmp/opencode/orca-pr-body.md), review, merge. Agents are
  push-denied; the push is author-tier.
- After merge: worktree cleanup per decision-12 (wtk once installed; by hand
  until then: `git worktree remove .worktrees/topic-orca` after the merge).
  Followups already queued: DOT-528 (macOS cask), DOT-542 (debian-lima
  molecule scenario).

<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done

<!-- DOD:BEGIN -->

<!-- DOD:END -->
