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
- dot-516-steering-lines — owner: the DOT-516 steering session (bdavis@pop-os,
  opencode; merged the branch locally as 4473a7dcc, then recorded the task
  done). Retro: DOT-516 Done, landed. Cleanup: worktree deletable by that
  owner after a merged-branch check (git branch --merged main).
- dot-518-ci-galaxy-free — owner: the DOT-518 CI-galaxy session (its claim
  and implementation notes are on the DOT-518 task; merged as PR #254).
  Retro: DOT-518 Done. Cleanup: deletable by that owner after the merged
  check.
- dot-503-hermetic-herdr — owner: the DOT-503 session (claim released
  2026-12-28; superseded by the DOT-507 reconciliation). Retro: superseded —
  PR #251 closed byte-identical to main, no merge; the settled scope moved
  to DOT-507. Cleanup: deletable by that owner or the author.
- dot-519-upgrade-contract — owner: the session that claimed DOT-519 (claim
  6181c014). Retro: pending — DOT-519 To Do. Stays.
- dot-505-roborev-push-gates — owner: the session claiming DOT-505 (claim
  fa075c4bd). Retro: pending — DOT-505 To Do. Stays.
- backlog-DOT-531 — owner: the DOT-531 session (venv ansible-core shadowing;
  its task is In Progress with the 3.14 pin resolution). Retro: pending.
  Stays.
- backlog-DOT-532 — owner: the DOT-532 writer session, active 2026-12-31.
  Retro: pending — implementation on its branch. Stays; its range reviews
  are its loop's.
- backlog-DOT-317, backlog-DOT-431, backlog-completed-moves — owner: the
  queue-machinery sessions that created them (DOT-317 changelog collector,
  DOT-431 pytest-busy, the completed-storage moves). Retro: their tasks'
  records. Stays until their owners sweep them.
- topic-orca — owner: the orca landing session (DOT-535's notes name its
  state). Retro: pending — DOT-535 To Do. Stays until merged.
- retro-pr203 — owner: the PR-203 retro session; retro: the batch's capture
  lives in open PR #240. Stays until merged.
- retro-followups and retro-followups-v2 — owner: the retro-followups
  session; retro: open PR #239 (v2 is its revision branch). Stays.
- retro-batch3 — owner: the batch-3 retro session; retro: open PR #227.
  Stays.
- retro-ci-head-evidence — owner: the CI-head-evidence retro session; retro:
  open PR #226. Stays.
- retro-fixes — owner: the retro-ci-guard lineage (detached HEAD in this
  snapshot); retro: folded into the retro-batch PRs; disposition is
  author-triage. Do not touch until named.
- claude-harness-bash — unowned / author-triage: detached HEAD, no visible
  task. Retro: N/A until the author names what it holds.
- roborev-fixes — unowned / author-triage: detached HEAD, no visible task.
  Retro: N/A until triaged.
- closeout-retro-20261231 (branch agent/closeout-retro-20261231) — created
  after this snapshot; owner: the DOT-536 retro session, active, carrying
  unmerged DOT-536/AGENTS commits. Retro: this is the DOT-536 capture in
  flight. Stays until its work merges; excluded from any sweep while active.
- lore-help-docs, lore-provider-header, loreai-vm-header, loreai-key-capture,
  loreai-plugin-verify, lore-restore — owner: the Lore plugin thread sessions
  (DOT-242.x-DOT-308 lineage; several landed as PRs, the unmerged remainder
  unverifiable from this snapshot). Retro: their tasks' records. Do not
  touch until the author or an owner names the current claim.
- gita-registration, gita-worktree, session-agent, orch_mig, orch_rec_guards,
  orch_sub_migimpl, orch_sub_oc2guard, orch_sub_vrun, oc-agentsview — owner:
  the orchestration-migration and gita thread sessions (DOT-306/386-388
  lineage). Retro: their tasks' records; current claims unverifiable from
  this snapshot — author-triage for the remainder. Do not touch until named.
- pr-131, ci-combined, ci-suite-a, changelog-106, changelog-collect-retry,
  topics-upgrade-tags, apt-keyring-asc-fix, vm-cleanup-impl,
  dot-339-fact-vars, dot314-junit, dot434-robo-fixes, dot434-sync-verify,
  docs-path-fix, czd-drift, contextual-command, ansible-lint-gate,
  dot-305-note, retro2-flat, taskclose, mise-rust-ownership, dot-281-pr,
  backlog-carve, retro-dot335, retro-doc-rules, retro-tooling-notes,
  retro-readfork, retro-findings — unowned / author-triage in this snapshot:
  they predate this session, no current claim visible; retro state lives in
  their (mostly completed) tasks. Do not touch until the author names
  owners.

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
