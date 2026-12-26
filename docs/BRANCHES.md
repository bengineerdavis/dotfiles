# Branches and integration

**One branch per work item**, named `<group>-<item>` — `topic-cli-a2`,
`ai-factor-out-b4`. Work items are the queue's tasks; the branch name echoes
the task (`backlog-DOT-42`, `topic-cli-a2`).

Two exceptions, and both must be stated in the task itself:

- **Items that must land together share a branch.** Rare, and usually a sign
  the decomposition was wrong — see `docs/PROCESS.md` § Decomposing work
  into items, which exists
  to stop producing these. B4 was originally cut as two such items and is now
  one.
- **Dependent items stack.** Branch off the parent item's branch, not main, and
  rebase when the parent merges. A3 builds on A2's CLI, so it cannot start from
  main and still compile. The stack lives in branches only: **pull requests go
  into `main` and nowhere else.** A child gets its PR after its parent has
  merged and it has been rebased onto `main`; `docs/WORKTREES.md` § Bucketing
  step 6 has the sequence and the failure that prompted it.

### Everything is branched

**No session commits to main directly. Work lands by merge, never by a direct
write.** One session, one worktree, one branch — including for the governance
docs. Conflicts in shared files are resolved at merge.

**One deliberate carve-out (author ruling 2026-10-23): `backlog/` writes go
straight to main.** Queue mutations — task create/edit, orchestration
claim/release — are coordination overhead, one commit per task, hooks running,
the same class PROCESS.md gives coordination's merge-backs. Per-task files only
collide when two sessions edit the *same* task, and that case is delegated to
the tool's version check, which fails the second claim cleanly. Code, docs,
and policy stay branched. A claim committed on one machine is visible on the
other only after a push and a pull — the old § Claimed gap with a new shape,
documented rather than solved.

**A claim commit is pushed before the work starts.** An unpushed claim on
local main coordinates nothing: the other machine's queue never sees it, and
the race it was meant to prevent runs anyway. Measured 2026-12-16 on DOT-280:
two machines claimed the same task; the local claim sat unpushed while the
other machine verified, review-fixed, and merged the work. A session that
cannot push (agents are denied `git push` at the permission layer) marks the
claim push-pending in the task file instead — the claim line names the
machine and says the push awaits the author — so the next reader knows the
claim exists only locally.

**The changelog collector is a separate, narrower exception (author ruling
2026-10-28).** After a PR merges, its default-branch workflow may push one
`changelog: collect PR #N` commit to `main`. It writes only `CHANGELOG.md` and
removes the fragments introduced by that PR. It never changes work code, creates
a version tag, or publishes a GitHub Release. This permission belongs to the
serialized automation, not to an interactive agent.

**One session, one writer.** A session has one assigned agent with read and
write; every other agent in it — subagents, spawned helpers — is read-only.
That single write right is what the isolation guarantee rests on: one task,
one session, one writer, one worktree, one branch.

The rule covers the author as well as every session. The author may override
it for their own commits, for example a quick fix straight to `main`; that is
a deliberate choice they make, not an exception an agent can claim. An agent
never commits to `main` directly, even when the author has recently done so.

**A fork inherits and must leave.** A forked or spawned session — opencode
`/fork`, a claude code spawn, a second cursor window aimed at the same
worktree — starts inside its parent's worktree, on its parent's branch.
Before its first commit it creates its own worktree and branch — `git worktree add .worktrees/<sid> -b <group>-<item>`, off main, or off the parent
branch only when the stacking rules above say so. One exception, deliberate:
the author told the fork, in its instructions, to continue the parent's task
on the parent's branch. The rule binds through each tool's instruction
loading — opencode and cursor read `AGENTS.md`, claude code reads the
`CLAUDE.md` symlink to it — so it needs no tool-specific enforcement to
apply.

**A new task asks before it claims.** Finishing one task and reaching for the
next is a branch decision, and the session asks the author — interactively —
before claiming: carry on here (allowed only under the two shared-branch
exceptions above), or open a fresh worktree and branch. If the author is
unavailable, default to a fresh worktree and branch, and say so in the claim
line. The ideal is one task, one session, one worktree. Sessions already in
flight when these rules land finish under the structure they started with.

**A subtask is the same rule, one level down.** One subtask, one subsession,
one worktree — the worker is an execution session, and a subagent run inside
it is a read-only helper (one session, one writer, above). The
subtask's task file — scope, done-condition, owner, worktree name —
is its single source of truth; a handoff document is the escalation when the
context exceeds the file, and the task points at it rather than restating it.
Sub-worktrees follow `docs/WORKTREES.md`: `<sid>_sub_<slug>`, branching off
the parent branch, one writer each, merged back by the parent's owner.
Mid-task adjustment — a bugfix, a re-cut — forks the same way, off the task
branch, and merges back into it: the task branch is the integration point
for everything beneath it.

**Execution sessions are budgeted per contributor, per machine.** Concurrent
execution sessions — the tasks' writers — are capped, because they consume
that contributor's hardware and money. Coordination's own commits (task
lines, merge-backs) are overhead, not writers: the budget counts execution
sessions only. The cap is a slider: 0
is serial work, N is full parallel, and the number in between is how linear
or parallel the task list runs on that machine. The value lives in
`.agent-budget.toml` — project-scoped, gitignored, generated from
`.agent-budget.sample.toml`, never committed — and each contributor sets it
for each machine they work from, so nobody inherits a bill they did not
choose. Sessions read it at start and **fail closed**: no budget file means
ask the contributor to set one, then write it from their answer, before
claiming or spawning a writer. Cross-machine coordination still runs
through the claims board; the budget caps only what one machine runs at
once. Read-only research and review fan out freely — the budget is for
writers.

The queue went straight to main for a while, then everything was branched to
stop the collisions one shared file bought. The 2026-10-23 ruling settles the
current shape: **`backlog/` writes go to main** (the carve-out above), and the
constraint that survives either way is:

- **Merge often.** A branch that sits for a week hides its tasks and its
  claims from every other session for a week. Short-lived branches keep the
  bill small.
- **Governance docs** (`spec.md`, `PRD.md`, `AGENTS.md`) — still their own
  commit, still the surface where unrelated branches collide. Branch them like
  everything else and merge them promptly.

The live gap this opens: § Claimed is read in real time to avoid collisions, and
a claim on an unmerged branch cannot be read by anyone. Until that is resolved,
treat an empty § Claimed as "no claims I can see", not "no claims exist".

### Applying is main-only

**An agent runs `chezmoi apply` only from `main`, after showing `chezmoi status` and `chezmoi diff`, and only when the author approves the prompt.** The
permission is `ask`; the prompt is the approval step, not a formality. Read-only
`chezmoi status` and `chezmoi diff` are expected and encouraged — an agent that
never checks drift is how twenty days of uncaptured work accumulated in
`aliases.zsh`.

**Use `czd`, not `chezmoi diff`, to read drift.** `chezmoi diff` honours
`[diff] command` from `~/.config/chezmoi/chezmoi.toml`, which on this fleet is
meld: a GUI that writes nothing to stdout and exits 0. A piped or agent-driven
`chezmoi diff` therefore reads as "no differences" on a machine that differs —
measured 2026-11-02, where a drifted `opencode.jsonc` produced empty output and
exit 0. `czd` calls `chezmoi diff --use-builtin-diff`, which bypasses the
graphical command and writes a unified diff to stdout. The meld config stays as
the author's interactive preference; `--use-builtin-diff` is the per-call
override, so nothing is changed for the human running it by hand.

`czd` also exits **1 when drift exists and 2 on error**, because `chezmoi diff`
exits 0 either way. A drift check that cannot fail is indistinguishable from one
that passed, so a caller can branch on `$?` rather than parse output.

The reason for the ordering is structural: there is one deployed tree and it
cannot be branched. `~/dotfiles` is a single set of files no matter how many
branches hold versions of them, so two agents applying from two branches
overwrite each other. Applying happens from main only, by the author or by a
session holding the apply claim in an orchestration lease. When a session holds
the claim, other sessions stay off it. (The shared checkout is the same state
at rest: `docs/WORKTREES.md` § Main-checkout is where the "verify branch before
reconcile/apply/status" rule lives, stated once.)

A target that changed since chezmoi last wrote it is a judgement call, not a
prompt to answer hastily: inspect `chezmoi diff <target>` and either fold the
local edit into the source or discard it deliberately.

**`R` in `chezmoi status` means Run, not Remove.** The reference table reads
"Run" / "Script will be run" for `R`; it is the second column's "what apply
will do" marker. A `run_before_` script shows `R` on every status by design —
normal, not a defect. Probe the letter's meaning against the reference before
calling a status line a bug (measured 2026-11-08: an `R` was misread as a
rename "ghost" and the correction needed a follow-up PR).

### Merge gates

Gate selection is computed from the diff (`git diff --name-only`), never
memorized by task class — a class table looked up by hand is a rule an agent
can misremember; a diff check can only be fed the wrong paths, and that
failure is itself catchable.

- **Diff touches only docs** (markdown, comments, non-executable metadata):
  `skillet validate .` exits 0 and the doc-link/doc-integrity tests are
  green. Nothing else required — seconds, not the full suite.
- **Any other self-mergeable diff**: all of the following hold —
  - the full suite is green
  - `skillet validate .` exits 0 with no errors
  - the new or changed test has been seen to fail, with the mutation
    recorded in the commit message
  - nothing under [`SESSIONS.md`](SESSIONS.md) § Cross-session hazards was touched without a claim
- **Diff touches any policy path, egress path, or deployed-tree file**:
  always PR, always human review — no self-merge gate applies, regardless
  of streak or rung.

This keeps two things separate that a single gate list conflated: the trust
ladder (above) answers *who may self-merge this class of change at all*; the
gate list here answers *what must pass*, and that answer is a function of
what changed, not who changed it or which class it was filed under.

A full-suite pass only proves this change didn't break anything — it says
nothing about whether the trunk was already broken. That is a separate,
periodic job (nightly or on a cadence), not a per-merge one; the follow-on
lives in the backlog queue.

Anything else: push the branch, open a PR, and report. Stakes and size decide,
not preference. A new feature goes to PR; so does any change that takes more
than a paragraph to explain.

**A permission-blocked push resolves by handoff, not workaround.** Force-pushes
(`--force-with-lease`, `--force`, `-f`) are denied at the shell layer for agents
by policy — root-adjacent history rewrites are author-tier, the same class as
`chezmoi apply`. Do not retype variants at the deny until one slips through:
a bare `git push` after a rebase fails non-fast-forward and teaches nothing.
Hand the author the exact command instead, and bind the drift check into the
command itself:

- `git ls-remote origin <branch>` first — the handoff was written against a
  remote tip that can move before it runs.
- hand off the **explicit-expectation form**, never bare `--force-with-lease`:
  `git push --force-with-lease=<branch>:<sha-from-ls-remote> origin <branch>`.
  Bare `--force-with-lease` validates against the local remote-tracking ref,
  which a background fetch can move between the check and the push — the lease
  then accepts the moved tip and the expected `<old>...<new>` output confirms
  the overwrite instead of catching it (review job 588). The explicit form
  makes the observed SHA the lease, so any push after the check rejects.
- if the push rejects, the remote moved: re-verify with `ls-remote`, never
  re-run with the old SHA or drop the expectation.
- after it lands, verify from the assistant side with `git ls-remote`, never by
  re-pushing.

The same shape covers `git push origin --delete <branch>` and any other
author-tier remote write: verify what the remote holds, hand the one command
binding what you verified, read back what it printed. Measured 2026-11-08:
three push attempts (compound denied, lease denied, bare non-fast-forward)
preceded the handoff that worked on the first try.

### Pull request descriptions

**A pushed branch is not a pull request.** `git push` prints a
`.../pull/new/<branch>` URL; that is an offer to create one, not one that
exists. Reporting it as a PR link claims something that has not happened — open
the PR with `gh pr create`, then report its number.

**Never open one with an empty body.** Use `--body-file`, because a description
worth reading does not survive being typed on a command line.

A PR description is written for a **different reader than a commit message**,
which is why `commit-hygiene` explicitly excludes them from its scope. A commit
body serves someone reverting one change and asking what it was. A PR
description serves someone deciding whether to merge several changes at once,
who has not been in your session and cannot see what you ruled out.

Carry these, and do not simply list the commits — the reviewer can read those:

- **What changes, and the reasoning they would otherwise reconstruct.** If a
  design decision took an hour to reach, it takes them an hour too unless you
  write it down.
- **What was verified**, including which mutations were tried and caught. "Tests
  pass" is not verification; the suite passing before the change is also tests
  passing.
- **Why it needed review rather than self-merging** — name the § Merge gates
  clause it failed. That is the reviewer's first question.
- **What was deliberately left out**, and why. Scope someone else has to guess
  at is scope they will relitigate.
- **Prerequisites split into their own commits**, and what made them
  prerequisites rather than cleanup.

A session arriving from PR feedback — a review comment, a review request —
does not start from main. Its entry path is `docs/WORKTREES.md`
§ Arriving from a PR: fetch, worktree the PR branch, claim, push.

### Review starts with the tests

Read the tests first. They should read cleanly enough to serve as the spec, and
they are where an agent's work is most likely to be wrong in a way the code
hides — an agent will happily write code and then write tests that ratify
whatever it just wrote. That is what `AGENTS.md` § Prove the test fails exists to catch.

**Verify-then-claim for tool facts.** A reviewer (human or agent) who states
what a tool does — "read-only", "fails closed", "not supported on this host" —
cites the probe that produced the claim: the `--help` read, the versioned
source, the measured run. Bare adjectives are not findings; they are guesses
with confidence. A reviewer citing a probe that a fix then contradicts
(`sudoers --check` read as "read-only" from `--help`, while the binary probes
sudo) has verified the wrong thing, and the fix that cites *its* probe wins.
Settle contradicting reviews by reading the cited source, not by counting
reviews.

### Quiz before merge

When a PR is opened, or when a change is too large to explain in a paragraph,
the agent quizzes the author on what the change contributes before it merges.
The point is not to test the agent's work; it is to check that the author
actually understands what was built. A change that passes review while nobody
internalised the design is a change nobody can maintain.

A quiz carries **no recommended answer**. Marking one option "(Recommended)"
hands over the agent's own reading and turns the check into a rubber stamp —
the one thing it exists to prevent. Options stay neutral; the agent's reasoning
belongs in the report it already wrote.
