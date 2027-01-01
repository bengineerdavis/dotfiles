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

worktrunk (wt) is the tool that makes the convention mechanical: it creates,
lists, and removes worktrees with their branches, and `wt list statusline`
makes "which tree am I in" cheap to answer — the exact failure modes above.

## Decision

Every execution session binds to exactly one queue task, one feature branch
(\<group>-\<item>, echoing the task id), and one worktree created and driven
through worktrunk. The session's first act on any new shell is an explicit
change into its worktree — through the shell-integration function when it is
loaded (`wt switch --create <branch>` creates and enters; `wt switch <branch>` re-enters in later shells), or an explicit mechanism that does not
change into its worktree — through the shell-integration function where it
is loaded (macOS: the zsh init is deployed there), or an explicit mechanism
that does not rely on the parent shell otherwise. Measured against the
installed v0.85.1 help: `--execute` without a positional target opens an
interactive picker, `--execute` takes a program plus arguments after `--`
(not a quoted shell line), and `--path` sets the location for a NEW
worktree rather than selecting an existing one. The non-integrated form is
therefore a positional target with execution, wrapping every command that
needs the worktree cwd:

```
wt switch <branch> -x sh -- -c '<command>'
wt switch <worktree-path> -x sh -- -c '<command>'   # path also accepted
```

A shell that cannot cd (noninteractive harnesses, the agent shell tool) never
assumes a parent-shell directory change happened; every command that
needs the worktree runs wrapped as above. `wt list statusline`
identifies the bound worktree; the worktree is removed
with `wt remove` after its PR merges. Subtasks fork child worktrees per
docs/WORKTREES.md and merge back into the parent branch.

The integration's deployment state is probed, not assumed — and on this
host it is platform-scoped: the only worktrunk init in the chezmoi source
sits inside dot_zshrc.tmpl's `{{- if .isMac }}` branch (a
chezmoi-execute-template render confirms Linux emits none), so applying
gives interactive macOS shells the `wt` function while Linux interactive
shells keep resolving `wt` to the mise binary and use the wrapped form
above. Moving the init to a common rendered path is a deployed-tree change
(owner: author, next zshrc touch); until then this decision's guarantee is
the wrapped form everywhere except integrated macOS shells.

worktrunk is installed and mise-managed on this host (v0.85.1 via
`~/.config/mise/config.toml`, recorded in completed DOT-109); new hosts get
it through the same declaration, not a hand install.

## Consequences

- Sessions lose the wrong-tree incident class: the entry is explicit and
  cheap to verify (`wt list statusline` prints the bound worktree) in both
  shell classes — integrated macOS interactive shells via the function,
  everything else via the wrapped positional form.
- Worktree lifecycle stops depending on hand-run git worktree add/rm; the
  post-merge cleanup is one command (`wt remove`) instead of a manual prune
  step.
- The worktrunk dependency is already satisfied and mise-managed (declared in
  ~/.config/mise/config.toml, v0.85.1 measured 2026-12-31); a host without
  it falls back to the hand convention only until the mise declaration runs
  there. The fallback is documented, not the standing answer.
- Known gap, owner: author — the zsh init sits in the macOS-only template
  branch; moving it to a common path is a deployed-tree change for the next
  zshrc touch, after which Linux interactive shells join the integrated
  form.
- docs/WORKTREES.md and AGENTS.md § Working alongside other sessions carry
  the operator-facing version of this rule.
