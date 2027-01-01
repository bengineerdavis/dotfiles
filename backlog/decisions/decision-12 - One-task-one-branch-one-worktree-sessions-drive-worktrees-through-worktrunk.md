---
id: decision-12
title: One task, one branch, one worktree — sessions drive worktrees through worktrunk
date: 2027-01-01 05:34
status: proposed
---

## Context

The apps/orca session (2026-12-28/31, worktree .worktrees/topic-orca) ran the
one-task-one-branch-one-worktree shape by hand and hit four incident classes
the harness should absorb:

1. Server restarts reset the session's working directory to the main
   checkout between commands. Commands then ran against the wrong tree: one
   write landed a stray test copy outside tests/topics/, and one pytest run
   reported "no tests ran" against the wrong checkout. Every recovery cost a
   diagnosis cycle; the stray copy briefly looked like a parallel-session
   edit.
2. The worktree's .venv was re-synced (uv sync pulled the test-vm group's
   broken ansible-core 2.21.5, DOT-531/DOT-513) mid-session, shadowing the
   working mise ansible for every bare-name ansible invocation — twice in one
   session.
3. Hook patch-restores and permission-mode drift left residue in the tree
   (executable_run-role.sh flipped to 0755), which read as another session's
   edit until diffed.
4. Prek's commit hooks run per commit; a multi-commit review loop (six
   roborev cycles in this session) re-pays the full gate each time, which is
   the price of the gates, not a worktree defect — recorded so it is not
   mistaken for one.

worktrunk (wtk) is the tool that makes the convention mechanical: it creates,
lists, and removes worktrees with their branches, and its status surface
makes "which tree am I in" cheap to answer — the exact failure modes above.

## Decision

Every execution session binds to exactly one queue task, one feature branch
(\<group\>-\<item\>, echoing the task id), and one worktree created and driven
through worktrunk (wtk). The session's first act on any new shell is an
explicit worktree-path cd (wtk cd), never a bare relative path; the worktree
is removed with wtk after its PR merges. Subtasks fork child worktrees per
docs/WORKTREES.md and merge back into the parent branch. worktrunk itself
needs installing (not present on this host as of 2026-12-31 — mise/cargo
candidate, owner: author).

## Consequences

- Sessions lose the wrong-tree incident class: the cd is explicit and cheap
  to verify (wtk status prints the bound worktree).
- Worktree lifecycle stops depending on hand-run git worktree add/rm; the
  post-merge cleanup is one command instead of a manual prune step.
- A new host dependency (worktrunk) joins the toolset; until it lands, the
  convention is honored by hand with an explicit cd per command (as this
  session's recovery rules in AGENTS.md § Working alongside other sessions
  already require).
- docs/WORKTREES.md and AGENTS.md § Working alongside other sessions carry
  the operator-facing version of this rule.
