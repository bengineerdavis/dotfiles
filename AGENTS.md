# AGENTS.md

Instructions for coding agents working in this repository. Human-facing detail lives
in `docs/` — this file links there rather than restating it, so the two cannot drift.

`spec.md`, beside this file, is the third layer: the properties that must remain
TRUE regardless of who is working. This file is practice, `docs/` is explanation,
`spec.md` is constraint. Read it before changing a guard, a teardown path, a
policy layer, or anything that reports a measured number.

## Start here

**Read `spec.md` and the backlog queue before starting work.** They pair:
`spec.md` says what must remain true; the queue — per-task files under
`backlog/`, browsed with `backlog-py board` or
`backlog-py task list --plain` — says what is in flight and what each task's
done-condition is. Read `PRD.md` too when the work is about scope — whether
something belongs here at all.

**When nothing is claimable, the work is not finished** — read `ROADMAP.md`.
`backlog-py orchestration eligible` lists tasks whose dependencies are met
and whose leases are free; an empty eligible queue means "nothing scheduled",
never "nothing to do". The roadmap says what to do next: take an item,
interview the author about it, then update `PRD.md` with the requirements
that settles and create backlog tasks for the work items it produces. Any
agent or model working here is expected to have read both — a change that
satisfies the task and violates the spec is not done.

**Prime directive: do not work if something is unclear. Ask.** A guess and a
decision look identical once they are written down, and the guess costs the whole
build while the question costs one exchange. If part of the request is clear and
part is not, do the clear part and ask about the rest at the point it matters.
See `spec.md` § Work — unclear requirements stop the work.

**How work runs is defined in `docs/PROCESS.md`** — the work loop, the task
queue and its workers, observations-as-deliverables, and how tasks are cut.
Read it before your first task. `AGENTS.md` keeps only the rules that bind;
`docs/PROCESS.md` carries the process they serve.

## What this repo is

A chezmoi-managed dotfiles repo with an Ansible layer for system state.

**Read `docs/TOPICS.md` first** — topic structure, the `topic.yml`
schema, tiers, lifecycle tags, dependency resolution, commit granularity and the
CRUD-ownership invariant. It is the source of truth and the 39 topic files cite it.
`docs/ARCHITECTURE.md` has the big picture,
`CONTRIBUTING.md` at the root carries the workflow around it.

`.chezmoiroot` names `home/` as the chezmoi source state. Paths inside
`home/` stay unchanged when they describe deployed files or topic layouts.
Repository-only tooling, tests, and project docs stay outside it. Root
`docs/` is the only maintained project-level documentation tree; topic docs
stay with their topics.

The one rule worth repeating here because it is the most common mistake: **one
concern per layer.** chezmoi owns dotfiles and symlinks, Ansible owns package
installs and system state, zsh owns shell runtime config. A symlink task in Ansible
belongs in chezmoi; a `brew install` in a shell script belongs in Ansible.

**Machine-specific values** are resolved at deploy time by the layer that owns
the file, never written as literals. See
[`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) § Machine-specific values for the
rule and why the failure is silent.

## What agents do here — and what they refuse

Agents in this repository work the trunk: deciding and managing **which tools,
services, and configurations belong on which machines** — topics, chezmoi
state, Ansible tasks, with per-machine granularity. Writing an install task or
a config file is the job; that is configuration, not a build.

If satisfying a need would require **building** a tool, service, or bespoke
code, agents do not build it here. The ladder, in order:

1. **Outsource.** Route the work to its home and do it there. AI work —
   skills, evals, policy, tooling — goes to `ai-prompt-library` (impromptu
   eventually), per the author's 2026-09-12 scoping decision.
1. **Notify and ask.** If the destination is unclear or the author is present,
   say what would need building and where it could live, and ask before
   anything is created.
1. **Refuse.** If the author declines outsourcing, the build does not happen.
   There is no middle ground where the tool quietly gets built here anyway.

Machine-specific granularity is part of the question, not an afterthought:
**which machines need this** is asked before **how do we get it**, because the
answer can change the decision — something worth building for one machine may
not be worth it for the fleet.

The boundary is not always visible on the surface. An install task that clones
and compiles a bespoke project, a template that writes substantial new code, a
"config" fragment that embeds logic — each passes a surface check as
configuration while being a build. Until the enforcement tool exists, agents
run the ladder as a deliberate check on their own work and **surface probable
builds to the author** rather than deciding silently; the author decides and
can override. Determinant functions that classify actions mechanically — with
surface-and-override as their minimum contract, never a silent pass or a
silent block — are a recorded requirement on the enforcement tool in
`ROADMAP.md`. Building those functions here would itself be a build: they
land with the tool, or the author decides otherwise.

This policy is a candidate for enforcement by the `topic` CLI
(`docs/ROADMAP-topic-cli.md`, `ROADMAP.md`) or a future CLI agent
that abstracts configuration management and updates: a tool that knows what
each machine should have can also tell an agent what is configuration work —
its job — versus a build, which is out of scope. Until that tool exists, the
ladder is enforced by agent judgment and by review.

## Where the source of truth is

Scripts under `home/bin/` are **chezmoi source files**, named `executable_<name>`. The
deployed copy at `~/bin/<name>` is what actually runs. They drift, in both
directions:

```bash
chezmoi status                 # what differs
chezmoi add ~/bin/<name>       # deployed  -> source   (adopt a hand-edit)
chezmoi apply ~/bin/<name>     # source    -> deployed  (push a repo change)
```

Before editing a `home/bin/` script, check `chezmoi status`. Committing the source while
the deployed copy is ahead silently reverts the working version on the next
`chezmoi apply`.

## Working alongside other sessions

More than one agent session shares this checkout, the deployed tree, and the
machine. Before touching shared state, committing, or changing another repo, read
[`docs/SESSIONS.md`](docs/SESSIONS.md): shared-checkout and commit rules,
provenance notes, the cross-session hazards list, and the cross-repo rules.

## Branches and integration

Read [`docs/BRANCHES.md`](docs/BRANCHES.md) before branching, merging, or opening
a pull request: one branch per work item, the `backlog/` write carve-out, one
session one writer, session budgets, merge gates, PR descriptions, review, and
the merge quiz. No session commits to `main` directly, except the written
`backlog/` carve-out and the changelog collector.

### Answer the roborev reviews

Every commit gets a roborev review. An open review with a failing verdict is a
finding nobody answered: read it (`roborev job show <id>`), fix it or record
why it is invalid (`roborev job comment <id> "..."`), then close it
(`roborev job close <id>`). A pre-push hook fails the push when a commit in
the push range has an open failing review; a daemon that is down does not
block the push, the same rule as the flush hook.

## Trust ladder

Autonomy is earned per task class and blast radius, never globally. The rungs,
promotion counts, incident classes and ageing rules are in
`docs/TRUST-LADDER.md` — read it when an item is being promoted, demoted, or
graded, not while writing code.

Two rules bind regardless, and live here:

- **`docs/BRANCHES.md` § Merge gates decide what must pass.** The ladder decides who
  may self-merge that class of change at all. Keep the two questions separate.
- **Asking is never an incident.** A question whose answer already existed costs
  nothing; making questions expensive teaches silence.

## Commands

The hook runner is **prek** (`prek.toml` at the repo root; `.pre-commit-config.yaml`
was retired with it). When you need a hook's config, flags, or file selection, read
`prek.toml` — not a remembered `.pre-commit-config.yaml`, which no longer exists
and will silently misreport the suite. A stale assertion about hooks is how
"the ruff hook checks X" gets reported as fact from a file that is gone.

### Three commands that fail in a way that looks like a broken repo

Each was measured on 2026-11-09 and each cost a session real time. The failure
is never the thing you assume; check these before diagnosing further.

**`gh pr create` with a slashed branch name.** `--head agent/template-research`
fails with *"No commits between main and agent/template-research"* even when the
branch is fine and `gh api .../compare` reports `ahead_by: 2`. Name the owner:
`--head <owner>:<branch>`. The error describes a repository problem that does
not exist.

**`gh` without `--repo` resolves by remote, not by cwd.** In a tree holding more
than one clone of a similarly-named repo, `gh pr view 1` can read a *different*
repository and report a PR you never created. Pass `--repo <owner>/<name>` on
every `gh` command here; treat any surprising owner name in the output as this
bug rather than as your own mistake.

**`git diff <branch>` is not a claim about what your branch does.** Two-dot
`git diff main` renders main's later additions as deletions, so a branch that
deletes nothing appears to delete everything added since the merge-base. Use
`git diff main...HEAD` for "what my change is" and `git merge-base HEAD main`
before asserting that a merge would remove something. Measured the same day: a
false "this merge deletes six files" alarm, from the two-dot form, on a branch
that deleted nothing.

```bash
# Fast loop — the default for iteration. Tests spread across CPUs. Measured on
# this machine 2026-09-23 (32 cores, 641 passed / 2 pre-existing failures):
# 170s -> 47s. One suite at a time — heavy work takes turns
# (docs/GLOSSARY.md); the pytest-busy adoption (DOT-431) mechanizes this so
# nobody, including coding agents, has to remember it. Until then it is on
# you: two at once contend on the uv cache lock and Hypothesis starts
# reporting deadline failures that are CPU starvation, not bugs — which is
# corrupted evidence, worse than a slow run.
uv run --frozen --with pytest-xdist pytest tests tools -q -n auto --dist worksteal

# Merge gate — the full suite, unsplit, because a merge gate compares the whole
# failure list. Dependencies are locked in uv.lock; --frozen rebuilds the
# environment offline from the cache. Model-calling tests are excluded by
# default (`[tool.pytest]` `addopts` in pyproject.toml); -m llm_judge overrides
# that filter.
uv run --frozen pytest tests tools -q

uv run --frozen --group test-llm pytest tests tools -m llm_judge -q   # only real-model tests

bats tests/<name>.bats         # bash scripts only — see Languages below
bash home/dotfiles/executable_run-role.sh <topic>          # apply one ansible topic
bash home/dotfiles/executable_run-role.sh <topic> remove   # tear it down; stays disabled
bash home/dotfiles/executable_run-role.sh <topic> enable   # re-enable and install
```

A bare `pytest tests` reports "24 passed, 89 skipped" and looks green while testing
almost nothing — the `binned_module` fixture skips without `typer`/`questionary`.

### Reading a PR's CI verdict

After `.github/workflows/branch-sync.yml` updates a PR branch, the
`pull_request` run on the bot-updated head concludes `action_required` in 0s:
GitHub holds it for approval and executes nothing. The real verdict is the
`workflow_dispatch` run that `scripts/sync-pr-branches.py` dispatches on the new
head. If `main` moves again, branch-sync updates the branch and dispatches
again, and `tests.yml`'s concurrency group cancels the superseded dispatched
run — so `gh pr checks` can sit pending or show no checks while the real run is
elsewhere or cancelled. Ignore the `action_required` runs. The local stopgap is
DOT-434; the observed behaviour is recorded in DOT-481.

Find the newest `workflow_dispatch` run on the current head, then watch it
instead of polling `gh pr checks`:

```bash
gh run list --repo bengineerdavis/dotfiles --branch <branch> --workflow Tests --event workflow_dispatch
gh run watch --repo bengineerdavis/dotfiles <id>
```

### Known failures

**The table and `scripts/check_suite_baseline.py` `EXPECTED_FAILURES` move
together.** The table is the readable copy; the frozenset is the enforced one.
`tests/docs/test_suite_baseline_matches_agents_table.py` makes drift a red
suite, so edit both in one commit.

**One suite fails on a clean checkout.** Everything else in the old baseline now
passes; those entries were removed on 2026-11-26 after measuring them green.

| Suite        | Count | Why                                                                                                                                                                                                                                   |
| ------------ | ----- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `tests/docs` | 2     | Only `test_lore_md_rules_survive.py` — trunk red after the 2026-11 `.lore.md` re-distillation rewrites; verified on pristine origin/main 2026-11-19 and in CI run 45331112024 (2026-11-24). Owning task refreshes or fixes the guard. |

CI on 2026-11-24 measured **2 failed, 1658 passed, 109 skipped**, and the gate
passed — both failures are the `tests/docs` pair above. The ten `tests/clipped`
and two `tests/restart_stale` entries the baseline had carried since before
DOT-73 were measured green on 2026-11-26 (82 passed, 13 skipped) and removed.

The `claude_credentials` profile tests run the real shell fragment under bash.
The fragment is deployed under `files/zsh/` because a zsh interactive session
sources it, but it declares `shellcheck shell=bash` and uses no zsh-only
construct, so no zsh interpreter is needed to test or run it. Shell scripts in
this repository are bash; CI does not provision zsh.

**A failure caused by one developer machine's state is not trunk red and must
never be added to the baseline** — that would blind the gate wherever the cause
is fixed.

Keep the fast loop whole — no `--ignore`:

```bash
# Tests spread across CPUs. No --ignore: every suite runs, because every suite
# is now expected to pass.
uv run --frozen --with pytest-xdist pytest tests tools -q -n auto --dist worksteal
```

An earlier version of this section recommended `--ignore=tests/clipped --ignore=tests/restart_stale`. Those entries were removed on 2026-11-26 because
both suites pass, so skipping them would silently drop 82 passing tests — the
coverage the refresh exists to restore. If a suite fails on this machine, read
the table above and fix the cause; do not add an `--ignore`.

**A change is green when the failure LIST matches, not when the count does.**
An empty failure list is green. Otherwise every failure must match a baseline
entry, and any other node ID is a regression. Expected-but-absent entries are
nonfatal (the baseline script's own ruling — a baseline too generous is a lesser
fault than a gate nobody can run).

**CI applies that rule mechanically.** `.github/workflows/tests.yml` runs the
full suite on every pull request and every push to `main`, writes a JUnit XML
report, and passes that report, pytest's recorded exit status, and the
completion marker to `scripts/check_suite_baseline.py`. The script compares the
failure node IDs against the table above and fails on anything outside it, so a
count that holds steady while one suite is fixed and another regresses is
caught.

It refuses to judge a run it cannot trust, and each refusal has a reason:

- **Malformed or missing XML** — the run did not finish, or the file is
  truncated, so there is no result rather than a green one.
- **Zero test cases** — a selection that matched nothing proves nothing.
- **A status other than 0 or 1** — pytest was interrupted, and tests after the
  interruption are absent from the report entirely.
- **A missing completion marker, or one whose reported count is below its
  collected count** — `pytest.exit(returncode=0)` stops the session with a
  success status and a well-formed partial report, so the counts are the only
  evidence that every collected test actually ran.
- **Tallies that exceed the failure detail** — the report claims failures it
  does not list.

The status is a **required** argument, not an optional one: a default would read
as "probably fine", so a hand-run gate would fail open on exactly the run it
cannot judge.

The baseline is a list of exact node IDs, never of directories. An earlier
version matched `tests/clipped/` as a prefix, so a brand-new regression beside a
known clipboard failure passed silently — the same silent-pass shape the script
exists to prevent.

**The gate reads JUnit XML, not the pytest log.** pytest's human-readable output
has no reliable delimiter between a node ID and its explanation and no
unambiguous summary line, which made a text-parsing gate wrong in four ways
(roborev job 853, measured 2026-11-24): a parametrize id containing `-` was
truncated to a baseline entry, `1 failed, 10 passed, 1 error` hid the error, a
test failing in its body and erroring in teardown was rejected as incomplete,
and captured output resembling `=== 999 failed` claimed 999 outcomes. The
workflow now writes `--junitxml` and the gate reads structure.

`junit_family=xunit1` is **required**: it is the family that emits a `file`
attribute, which is what turns a testcase back into a repository-relative node
ID. Under xunit2 the id has to be inferred from a dotted classname, which breaks
on a test file with a dot in its name — so the gate refuses that report instead
of guessing.

Without `pyyaml`, `tests/policy` drops from 22 tests to 15 passed / 1 skipped, and
the skipped module is the one asserting the policy layers grant no permissions —
so the check that matters most is the one that disappears quietest.

The `llm-ctx` half of `tests/policy/test_logging_guards.py` needs `--with llm --with files-to-prompt` on top, because it imports the script and the script
declares those. Without them those five tests SKIP — quietly, and they are the
ones proving a policy guard relents. They are left out of the command above
because those two pull 34 transitive packages onto every run, which is a real
cost against a suite already too slow to run per change. Run them deliberately
when touching a policy caller:

```bash
uv run --frozen --group test-llm pytest tests/policy -q
```

Without `pillow` it is louder but worse: `tests/ollama_evals` produces 53 collection
ERRORS instead of 52 passes, because its `conftest.py` imports the eval harness,
which imports Pillow at module level. An error is not a skip — the suite aborts
rather than running what it can. That the documented command omitted `pillow` for
as long as it did is the argument for running the command as written now and then,
rather than the one in your shell history.

## Commits

[`CONTRIBUTING.md`](CONTRIBUTING.md) § Commit granularity is the source of truth,
with [`spec.md`](spec.md) § Change records carrying the invariants. One commit is
one reviewable decision, the message is sized to the change (the `commit-hygiene`
skill says how), every intermediate state works, and rewriting hooks' residue is
checked before the next commit.

## Languages

Every shell script is bash, even under `files/zsh/`; reach for Python once a
script's logic passes roughly 80–100 lines. The rules, the single-file `bin/`
exceptions, and the per-language profiles live in
[`docs/LANGUAGES.md`](docs/LANGUAGES.md).

## Conventions

Conventions live in **`docs/`**, one file per subject, so the repository root
holds only the documents that govern the project. `docs/README.md` is the index
and carries what each file covers; this list exists because
`tests/docs/test_conventions_referenced.py` requires every convention reachable
from here, and an agent that never reads a convention has a file, not a rule.

Read by name when the work touches them:

- **`docs/PROCESS.md`** — how work runs. Read before your first task.
- **`docs/SESSIONS.md`** — working alongside other sessions: shared checkout,
  commit and note rules, cross-session hazards, cross-repo changes.
- **`docs/BRANCHES.md`** — branching, integration, merge gates, pull request
  descriptions, review, and the merge quiz.
- **`docs/PYTHON.md`** — uv, PEP 723, pytest, ruff, ty, logging.
- **`docs/PERMISSIONS.md`** — what you may run. Read before widening a rule.
- **`docs/REFERENCES.md`** — standards followed and their versions. Add a row
  before adopting one.
- **`docs/LAYOUT.md`** — the `~/code` taxonomy. Cite it, do not paste absolute
  paths into queue prose.
- **`docs/AGENTIC-REPOS.md`** — which personal repositories carry agent
  instructions or a queue. Re-survey before relying on the count.
- **`docs/LANGUAGES.md`** — language inventory and per-language tool profile.
- **`docs/GLOSSARY.md`** — project terminology, linked on first use.
- **`docs/LINK-CHECKING.md`** — the Lychee cadence and its security boundary.
- **`docs/WORKTREES.md`** — the worktree naming contract and lifecycle.
- **`docs/BRANCH-SYNC.md`** — how a branch stays mergeable: the pre-push
  check, and why a declared hook stage without a shim never runs.
- **`docs/TOPICS.md`** — topic structure, lifecycle, dependency and ownership.
- **`docs/TRUST-LADDER.md`** — rungs, incident classes, promotion and ageing.
- **`docs/TESTING.md`** — mutation proving, properties and fuzzing.
- **`docs/REPORT-SUITE-RESULTS.md`** — why the suite gate reads JUnit XML
  rather than the pytest log, and the result formats rejected.
- **`docs/CROSS-PLATFORM.md`** — traps that have bitten on macOS and Debian.
- **`docs/BACKLOG-MIGRATION.md`** — the queue's migration record.
- **`docs/BACKLOG-UPSTREAM-CONFIG.md`** — upstream backlog configuration.
- **`docs/CHERRY-PICK-RECONCILIATION.md`** — why a shared checkout's local
  `main` can hold duplicates of merged work, and the safe way to reconcile it.

## Tests

See `spec.md` § Verification for the properties a suite must have — chiefly that
a mechanism which can decline is proven to RELENT, and that a test is not
finished until it has been seen to fail against a deliberately broken copy. Both
were bought by suites here that passed while testing nothing.

**pytest is primary.** Any Python script gets pytest tests. bats remains correct
only for scripts that are still bash (`home/bin/cleanup`).

When porting a script, keep its bats suite until the pytest suite is proven
equivalent — it tests the CLI as a black box, so it survives a language change
unaltered and is the safety net that proves the port. Then retire it.

Layout: `tests/<script>/conftest.py` plus `test_*.py` split by concern. Mark tests
that call real models with `llm_judge` so they stay out of the default run.

A port is a chance to test what bash could not. `default_output()` in
`pii-redactor` was previously only reachable by running the whole CLI and seeing
which file appeared; called directly, the path edge cases became explicit. Platform
dispatch in `home/bin/clipped` could only be exercised by mocking `uname` on `PATH`, so
in practice only the host platform was ever tested.

### Prove the test fails

A test is not finished until it has been seen to fail against a deliberately
broken copy — `spec.md` § Verification makes this a SHALL. Record the evidence
as commit trailers, `Mutation:` and `Failing-test:`; only trailers are
greppable. `scripts/check_test_evidence.py` (the `test-evidence` commit-msg
hook) requires them, or `Mutation: none — <reason>` for a pure refactor,
whenever a commit changes a test path. It checks presence and shape only; the
reviewer reads the content.

`docs/TESTING.md` has the working detail: which mutations have actually bitten
here, how to read WHICH tests failed, the harness traps, and when a property or
fuzz test earns its place. Read it when writing or repairing a test.

## Writing

Technical docs in this repo use plain language: short sentences, active voice,
common words, the conclusion first, one idea per paragraph. Write for someone
deciding what to do. This covers this file, `docs/`, READMEs, changelog
and release prose, anything a tool prints to a user, and **commit messages, pull
request descriptions and code comments** — the three written most often and
counted least.

Length is part of it. Prose should be proportional to what it describes.

`spec.md` and any skillet spec are the exception. They keep normative language —
SHALL, MUST, MUST NOT — with BDD scenarios, because they are read to decide
whether a rule was met, not what to do next. Softening a SHALL to "should try
to" changes the meaning, so the exemption is about accuracy rather than taste.

Where a doc explains a rule that `spec.md` states, explain it plainly and link to
the spec for the binding wording. Two normative statements of one rule drift
apart; an explanation plus a link does not.

See `spec.md` § Writing — technical docs are plain, specs are normative.

## Models

Local Ollama first, then Anthropic or Google via `llm-openrouter`; no hosted GPT
or Grok as a default; exact `ollama list` tags and measured numbers only. See
[`docs/MODEL-LIFECYCLE.md`](docs/MODEL-LIFECYCLE.md) for the full rules.

## Dependencies

Check every dependency a script shells out to, system tools and hand-rolled
`~/bin` scripts alike. Being topic-managed is not a reason to skip the check: it
only means something *should* have installed it, which is exactly the assumption
that breaks on a fresh or half-applied box. See `require()` in `home/bin/llm-ctx`.

Name the fix in the error, not just the failure: `~/bin` scripts come from
`chezmoi apply ~/bin`, system tools from the Ansible topics via `update.sh`.

Adding a tool to `apps/mise/files/config.toml`: use the `github:` backend for
GitHub release binaries, never `ubi:` — mise deprecates it (removal in
2027.1.0). The convention comment at the top of `[tools]` is the enforcement
point; existing `ubi:` entries migrate to `github:` when touched.

## Cross-platform

macOS and Debian/Ubuntu are both targets. Guard the package manager in-task
rather than abstracting it — `CONTRIBUTING.md` rule 2 has the pattern. A topic
supporting both should not declare `homebrew` in `topic_requires`, or it becomes
unschedulable on Linux; see `apps/ollama/topic.yml`.

Assume tools installed by uv or mise are identical across platforms. Only system
binaries need per-OS handling.

`docs/CROSS-PLATFORM.md` lists the traps that have actually bitten here — launchd
versus systemd user timers, `nc -U` providers, BSD and GNU flag differences.
Read it before writing a task that differs by OS.

## Verification

Prefer evidence over assertion, and say plainly what was and was not checked.

- Render Ansible templates under **both** `os_family` values and run `bash -n` over
  the result. Use Jinja's `StrictUndefined` — it catches missing variables that a
  permissive render silently leaves blank.
- Do not report a template or playbook as working on a platform it has not run on.
  Say it renders and was not yet applied there.
- When a background command's exit code matters, do not read it through a pipe:
  `| head` masks it.
- A model call that times out may just be a cold model load. Loading an 18 GB model
  can exceed a 120 s timeout, and the warmup timing out cascades into every
  subsequent run failing, which looks like a model problem and is not.

## Agent skills

### Issue tracker

`backlog/` via `backlog-py` / `backlog-py-mcp`. The 2026-10-27 cutover is a
breaking change for any branch carrying `TASKS.md` — the conversion procedure
and per-branch disposition live in `docs/BACKLOG-CUTOVER.md`; the decision
record is `docs/BACKLOG-MIGRATION.md`. See `docs/agents/issue-tracker.md`.

### Triage labels

The five canonical roles, label strings unchanged. See
`docs/agents/triage-labels.md`.

### Domain docs

Single-context: `docs/GLOSSARY.md`; ADRs in `backlog/decisions/` via
`backlog-py decision create`. See `docs/agents/domain.md`.
