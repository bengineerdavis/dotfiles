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
this work; updated 2027-01-01 after the worktree rebase):

- Branch `topic-orca`, worktree `.worktrees/topic-orca`, 9 commits on top of
  origin/main, tree clean, serial suite green (335 passed / 4 skipped) after
  clean rebases through DOT-529's conftest arrival — `tests/topics/conftest.py`
  is a deliberate union: main's deb822 harness fixtures plus this branch's
  ansible-playbook discovery helper (the add/add conflict resolves by union,
  both fixture families stay).

- The 9 commits: creation (incl. review-1782 fixes), the four review-fix
  commits (1790, 1793/1796, 1799, 1801), the trailing-newline pin, the
  interpreter pin (/usr/bin/python3 — the mise python3.15 shim has no default,
  which broke fact-gathering under `mise exec`), metadata-fetch retries
  (a transient GitHub timeout failed an idempotent provision), and the
  roborev-1931 fixes: split-directory check-mode stat, teardown targeting the
  recorded data home via an XDG_STATE_HOME stamp, an effective icon-leak
  assertion, a fresh-account --check regression suite, and the shared
  desktop-database fragment. Per-commit roborev reviews (1782–1803) are
  answered and closed; the branch review (1806, verdict F) findings are
  dispositioned by those commits — most notably the unquoted `Exec` line
  (space-containing install paths), fixed by quoting per the Desktop Entry
  Specification.

- Remaining for this task, all author-tier (agents are push-denied):
  1. `git push -u origin topic-orca` (rebase first if main moved again —
     zero file overlap with queue work has held across every rebase)
  2. `gh pr create --repo bengineerdavis/dotfiles --base main --head topic-orca`
     with the body at ~/.cache/tmp/opencode/orca-pr-body.md
  3. merge after the PR's roborev reviews resolve
  4. record the PR number + merge SHA in this task's Final Summary, then
     close; AC #2's `git ls-tree main home/dotfiles/apps/orca` is the proof

- Followups queued: DOT-528 (macOS cask), DOT-542 (debian-lima molecule
  scenario), DOT-543 (worktree sweep). Worktree cleanup after merge per
  decision-12 (`wt remove topic-orca` — worktrunk is mise-managed, v0.85.1).
<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done

<!-- DOD:BEGIN -->

<!-- DOD:END -->
