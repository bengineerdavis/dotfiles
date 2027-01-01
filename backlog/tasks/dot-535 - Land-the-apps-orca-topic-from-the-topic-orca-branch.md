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
- Per-commit roborev review status, re-measured 2026-12-31: the per-commit
  range reviews 1793 and 1796 are still OPEN and failing; job 1931 (against
  tip 284b0f50a) reports the check-mode fix incomplete — install.yaml stats
  `orca_appdir` while `get_url` writes `orca_install_path`, so with an
  existing appdir and an overridden install path under a missing parent,
  `--check` still runs `get_url` and fails; the icon cleanup remains
  ineffective and recorded-data-home teardown coverage is missing; the
  branch review (job 1806, verdict F) additionally reports an unquoted `Exec`
  line — the concrete launcher failure is a space-containing install path,
  where the desktop entry parses only the first path segment as the
  executable; its queue-prose findings are owned by their tasks. Resolution
  order for this task, and NO step advances while any enumerated review
  lacks a recorded disposition: (1) 1931's code fix — stat
  `orca_install_path | dirname` and
  use that result for both the guard and the debug output, preserving normal
  installs and existing-parent checks, plus a split-directory regression
  case; (2) 1806's desktop-entry fix —
  quote/escape the Exec line for space-containing paths with a regression
  case, plus the icon-cleanup and data-home teardown findings — fix or record
  named blocking follow-ups; (3) close 1793, 1796, 1806, and 1931
  each with comments naming their fixing commits or invalidating the
  findings; (4) only then sync main, rebase the
  branch, push, open the PR (body at
  ~/.cache/tmp/opencode/orca-pr-body.md), review, merge. Agents are
  push-denied; the push is author-tier. scripts/check_roborev_open.py
  rejects the push while these jobs are open, and fails open when the
  daemon is down — the review gate is not a substitute for reading them.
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
