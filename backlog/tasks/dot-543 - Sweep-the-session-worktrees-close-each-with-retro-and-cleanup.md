---
id: DOT-543
title: 'Sweep the session worktrees: close each with retro and cleanup'
status: To Do
created_date: 2027-01-01 05:36
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

Why: the queue must close every session worktree with a recorded retro and a
cleanup step, and the inventory must survive the gap between snapshot and
execution — worktrees appear and vanish while the sweep runs (the
closeout-retro-20261231 worktree appeared after this snapshot was committed).

Inventory — every entry names owner, retro state, and cleanup action. The
sweep re-reads `git worktree list --porcelain` before acting; unowned items
are author-triage and are never swept silently.

This session's chain (DOT410-SEMANTIC-CLOSEOUT-RETRO pickup, bdavis@pop-os):

- dot-410-semantic-closeout-retro (branch dot-486-guard-callers): worktree
  and local branch already removed by the landing session — verified gone
  2026-12-31. Retro: DOT-486 Done (landed as merge 795d049b, recorded in the
  task); DOT-516 Done. Remaining residue: origin/dot-486-guard-callers
  (verified at 4ad103a8d) — author-tier deletion, handed to the maintainer.
- dot-410-version (branch dot-410-preflight): worktree removed by another
  session; the branch survives, never pushed, current with main. Owner: the
  THREAD-410 session, active — its handoff and PR body sit in .scratch/.
  Retro: pending the pre-flight landing. Cleanup: remove the branch after
  that PR merges; retire THREAD-410-handoff.md then.
- dot-510-age-pq: removed by this session 2026-12-29; retro: DOT-510 Done
  (merged PR #252). No residue.
- dot-488-main-commit-guard, retro-dot410-closeout, d68f3227_sub_dot493:
  removed earlier this session; retro landed or merge/zero-unique verified
  at removal.

Other sessions — owner named where known; unowned stays untouched:

- backlog-DOT-532 — owner: the 2026-12-31 writer session (active). Retro:
  its task in flight. An open failing range review (1983) blocks its push —
  owner's loop.
- backlog-DOT-529 (claim 99870d344, push-pending), backlog-DOT-531,
  backlog-DOT-317, backlog-DOT-431, backlog-completed-moves — owner: the
  writer lineage; tied to open tasks; stay.
- topic-orca — owner: the orca landing session; DOT-535 To Do. Its
  checkpoint now enumerates four open branch reviews (see the task's notes);
  stays until merged.
- dot-516-steering-lines — merged as 4473a7dcc; retro: DOT-516 Done.
  Deletable by its owner after a merged-branch check.
- dot-518-ci-galaxy-free — merged as PR #254; retro: DOT-518 Done.
  Deletable by its owner.
- dot-503-hermetic-herdr — PR #251 closed as superseded, DOT-503 claim
  released; retro: superseded, no merge. Deletable by its owner.
- dot-519-upgrade-contract, dot-505-roborev-push-gates — tied to open tasks
  (DOT-519, DOT-505); owner: writer lineage; stay.
- retro-pr203, retro-followups(+v2), retro-batch3, retro-ci-head-evidence,
  retro-fixes — owner: the retro-batch sessions; PRs #240/#239/#227/#226
  open, author review pending; stay until merged.
- claude-harness-bash, roborev-fixes (detached HEADs) — unowned /
  author-triage: no current claim visible; leave until the author names an
  owner.
- closeout-retro-20261231 (branch agent/closeout-retro-20261231) — created
  after this snapshot; owner: the DOT-536 retro session, active, carrying
  unmerged DOT-536/AGENTS commits; stays until its work merges; excluded
  from any sweep while active.
- lore-\* and older strays (lore-help-docs, lore-provider-header,
  loreai-vm-header, loreai-key-capture, loreai-plugin-verify, lore-restore,
  gita-registration, gita-worktree, session-agent, orch\_*, oc-agentsview,
  pr-131, ci-*) — unowned / author-triage in this snapshot: they predate
  this session; leave until the author or an owner triages.

Ship:

- the DOT-486 residue is closed: origin/dot-486-guard-callers deleted by
  the author after ls-remote verification
- each removal in the sweep verified merged first (git branch --merged or
  cherry-empty), run against a fresh worktree list
- owned-but-live worktrees left to their owners; unowned ones surfaced for
  author triage, never swept silently

Constraints:

- never delete a worktree or branch another session holds; check leases and
  open reviews first
- remote branch deletions stay author-tier: verify with ls-remote, hand the
  exact command

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [ ] #1 every inventory entry names its owner (or author-triage), its retro state — a task id, Done reference, or explicit not-applicable reason — and its cleanup action
- [ ] #2 the sweep was re-run against a fresh `git worktree list --porcelain` and every removal was verified merged first (git branch --merged, or git cherry empty)
- [ ] #3 the DOT-486 residue path is closed: origin/dot-486-guard-callers deleted by the author after ls-remote verification, no local residue left
- [ ] #4 items owned by active sessions were not touched by this task; their disposition happened with their owners, and unowned items were surfaced for author triage rather than swept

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
