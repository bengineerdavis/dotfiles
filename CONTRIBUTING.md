# Contributing

How work gets into this repository, by an agent or by a person, and what to do
when the agent route fails.

**This file routes; it does not restate.** Three documents already cover pieces
of this and duplicating them is how they drift apart:

- **`CONTRIBUTING.md`** — adding or changing a topic, the CRUD
  teardown invariant, the `<scope>: <imperative>` commit convention, and the
  Ansible checks to run before committing. The detail lives there.
- **`AGENTS.md`** — the agent path: branches, merge gates, decomposition, the
  trust ladder.
- **`docs/`** — per-subject standards (Python, permissions).

What is only here: the **manual path**, what to do when an **agent fails
mid-task**, and pull request mechanics. It is deliberately readable by someone
with no agent running and no context from a session.

It lives at the repository root, which is both vendor-neutral and one of the
three locations GitHub discovers. `.github/` also holds the pull request template
and the workflow that collects changelog fragments after a merge.

## The manual path always works

**Everything here can be done with git, an editor, and a browser.** That is a
requirement rather than a happy accident: an agent that fails mid-task, a
machine without the tooling installed, or a person who simply prefers to do it
by hand must all be able to finish the work.

Where a mechanism helps, it is a *prompt*, never a gate you cannot pass without
it. The commit template suggests; it does not block. The hook checks one thing
and tells you how to proceed.

### Committing, by hand

```bash
git add -p                  # stage deliberately; never `git add -A` on a shared tree
git diff --cached           # is this one reviewable decision?
git commit                  # the template opens with the house rules in comments
git show --stat HEAD        # confirm it contains what you meant
```

The commit template is wired via `git config --local commit.template .gitmessage`
and is **already set** in this clone. On a fresh clone, run that line — it is the
one piece of setup that is not automatic.

`CONTRIBUTING.md` § Commits has the subject convention. The only
addition is size: a subject alone for mechanical edits, a sentence or two for
small ones, one or two short paragraphs for ordinary work. A message longer than
its change warrants means the commit should have been two.

### Writing a changelog entry

`CHANGELOG.md` is for someone asking what changed since they last looked. That
is a different question from the one a commit answers, which is why both exist.

Write the entry when you make the change, not afterwards:

```bash
uv run --with scriv scriv create      # opens a fragment in changelog.d/
```

Uncomment the category that fits, write the entry **in the reader's terms**, and
commit the fragment with the work. Fragments are separate files, so two branches
never conflict over them. When a PR merges, its default-branch workflow runs
`scriv collect` for the fragments in that PR. The collector commits the new
`CHANGELOG.md` entry to `main` and deletes those fragments. Entries have a dated
`PR #N` heading; no semantic version, tag, or GitHub Release is needed.

Not every change earns an entry. If it alters nothing a reader would notice,
the commit is the whole record. An entry that only repeats its commit subject
has been generated rather than written.

Config lives in `changelog.d/scriv.ini` — **not** the repository root, which is
where scriv does not look.

The collector pushes only to `main`, after merge, and never checks out the PR
head. Branch protection must permit those automated commits; change that setting
deliberately if it later blocks the collector. If collection fails, merge nothing
else until you rerun it manually, so a later PR cannot consume the wrong
fragments.

### Commit granularity

One commit should be one reviewable decision. The test is not file count or diff size —
it is whether a reader can hold the *why* in their head, and whether the change can be
reverted on its own without taking unrelated work with it.

Two failure modes, and the repo has an example of each.

**Too coarse.** `491c9ca "fetchurl: download what it finds by default, with live parallel
progress"` touched one file, so it looked atomic, but it bundled four independent
decisions: a stray-character fix in the shebang, a change to what a positional argument
means, a new progress display, and two new pipeline flags. Reverting the progress bars
there means reverting the CLI contract too. The message had to spend five paragraphs
because it was narrating four stories.

**Right-sized.** The Debian port of `apps/clamav` landed as six commits —
`--config-file` plumbing, per-platform path resolution, the netcat dependency, apt
install, the systemd timer, then flipping `topic_os`. Each is independently revertible and
each subject line is a complete thought. That is the shape to aim for.

#### Where to draw the line

| Split when | Keep together when |
|---|---|
| A reader would ask "why is this here?" about part of the diff | The parts are meaningless alone — a flag and the code reading it |
| One part could be reverted while keeping the rest | Splitting would leave a commit that does not run or test green |
| The subject line needs "and" | The change is one decision expressed in several files |
| A drive-by fix rode along with a feature | A rename or signature change touching many call sites |

Do **not** split to the point where commits cannot stand alone. A commit that leaves the
tree broken so the next one can fix it is worse than a slightly coarse one: it breaks
`git bisect`, and it makes every intermediate state a lie. Atomic means *self-contained*,
not *small*.

One mechanical trap after a rename: `git commit -o <new-path>` commits the new path and
silently leaves the old path's staged deletion uncommitted, so the branch tip carries two
copies of one change (measured 2026-11-02 on the docker-limactl-perms fragment). After any
rename committed with `-o`, check `git status` for the old path's staged deletion and land
it in the same change.

A second trap in the same sequence: `git rm <path>` already stages the deletion, so a
following `git add <path> && git commit -o <path>` fails the `git add` ("pathspec did not
match any file(s) known to git") and the `&&` chain short-circuits — no commit runs, but
the *next* command (a `git show --stat HEAD`) reads a pre-existing commit and reads as if
yours landed. After any commit chain that touches a deleted path, verify `HEAD` has actually
moved (measured 2026-11-08: a `git add` on an already-`git rm`'d fragment aborted the
commit; `git show --stat HEAD` displayed the prior merge).

**`git commit --amend` amends the tip only.** Wanting to fold a change into an
earlier commit, then running `--amend -o <path>`, edits the branch tip instead —
scattering the work across the wrong commit with no error (measured 2026-11-08 on
the DOT-59 prek revert). To fold into an earlier *local, unpushed* commit: `git
reset --soft <that-commit>` and re-commit, never `--amend` on a non-tip. Rewriting
a pushed commit is a different class of decision (§ Commits, rewrite window).

**`git rev-list --left-right --count` reports left first.** `origin/main...main`
counts `origin/main` on the *left* and `main` on the *right*; reading the two
numbers as "ahead / behind" out of habit flips the direction (measured 2026-11-08:
local main read as "5 ahead" when it was "0 ahead, 5 behind"). For the
unambiguous direction check, use `git merge-base --is-ancestor origin/main main`
(or plain `git status`'s ahead/behind line) instead of parsing two bare numbers.

#### Commit messages

Subject: `scope: imperative statement`, lower case after the colon, no trailing period,
under ~72 characters. Scope is the topic or script the change belongs to (`clamav:`,
`fetchurl:`, `docs:`, `tests:`).

The body explains **why**, not what — the diff already says what. Worth the words:
measurements that justify a choice, the failure the change prevents, an option considered
and rejected, and any blind spot knowingly accepted. Those are the things a reader cannot
reconstruct from the code, and they are the reason the body exists at all.

If the body is enumerating unrelated changes rather than explaining one, that is the
signal to go back and split.

**Size the message to the change.** A subject line alone for mechanical edits, a
sentence or two for small single-purpose changes, one or two short paragraphs for
ordinary features and fixes. The `commit-hygiene` skill is the source of truth and
says why: a message longer than the change warrants is not thoroughness, it is
evidence the commit should have been two. Reach for splitting before you reach for
more prose.

This was measured, not asserted. Across one session the median body ran 232 words
against a repository median of 114, topping out at 521 — roughly double the house
norm, while a skill stating the rule sat installed and unread.

Sequence commits so every intermediate state works. Land the inert parts first and
the switch that activates them last — for an Ansible topic that is usually
`topic_os`, which gates whether any of the preceding commits run at all.

**Creating a task is itself a commit.** Every task you create lands as its own
commit of its task file, immediately, separate from whatever work is in flight —
two tasks are two commits, and revising a task is a further commit rather than a
rewrite of the one that added it. The point is that a task survives the session
that thought of it: a task still sitting uncommitted when context runs out is a
task nobody ever had. Under the carve-out, queue commits go straight to main;
anything bigger than a task goes on a branch as before.

Durable *why* belongs in a code comment next to the decision, where it survives
rebases and is read by people who never open git log. The commit body carries only
what a reverter needs.

Splitting is also a review pass in its own right. Re-reading the clamav Debian port
as six commits surfaced a bug the single commit had hidden: a new
`clamav_clamd_conf` var collided with an existing `register:` of the same name, and
registered vars outrank role vars — so the rendered script would have received a
task-result dict instead of a path.

**Rewriting hooks leave residue.** Formatter-type hooks (trailing-whitespace,
end-of-file-fixer, ruff-format) modify the working tree and fail the commit, so
re-committing without looking can land a mix nobody reviewed as a unit. After any
commit in a repo whose hooks rewrite files, `git status` must be clean or the
residue is staged and committed deliberately. This repo's hooks only check, so
`git show --stat HEAD` covers it here — the rule bites in other repos, like
ai-prompt-library, where formatters run.

### Opening a pull request, by hand

A pushed branch is **not** a pull request. `git push` prints a
`.../pull/new/<branch>` URL — that is an offer, not an artifact.

```bash
git push -u origin <branch>
gh pr create --base main --head <branch> --body-file <file>   # or open the URL
```

`.github/pull_request_template.md` fills the body automatically in the browser
and via `gh`. **PR descriptions are not length-limited.** They serve a reviewer
deciding on several commits at once, who was not in your session.

### When the agent fails mid-task

1. `git status` and `git stash list` — find what it left behind.
2. `git log --oneline -5` — check whether it committed to the branch you expect.
   An agent committing to the wrong branch and pushing a different one has
   happened here.
3. `TASKS.md` § Claimed — delete its claim line so nothing else waits on it.
4. Finish by hand, or revert: `git reset --hard origin/<branch>` discards local
   work, `git revert <sha>` undoes a published commit safely.

`chezmoi apply` reaches outside git, so it requires the author's approval.
Run it only from main after showing `chezmoi status` and `chezmoi diff`; see
`docs/BRANCHES.md` § Applying is main-only.

### Shell scripts and their tests

A script at `<subdir>/foo.sh` is tested by `tests/foo.bats`; the runner flags
scripts with no matching test. Run the suite before pushing:

```bash
bats tests/
```

## What is enforced, and by what

| Rule | Enforced by | Fails how |
|---|---|---|
| Shell scripts lint clean | `prek` pre-commit hook | blocks the commit |
| Message proportional to change | `commit-msg` hook | blocks, and says to split |
| Conventions reachable from AGENTS.md | `tests/docs` | fails the suite |
| Governance docs not deployed | `tests/chezmoi` | fails the suite |
| Everything else | review | nothing |

Hooks are **not installed automatically**. Run `prek install` on a fresh clone,
then prove it works rather than assuming: commit a shell script with an unquoted
`$var` in a test and watch it be rejected. This repository's hook config sat
inert for its entire history because nobody checked.

## Skills an agent should have loaded

These are standards in their own right, not shortcuts. Each is a separate
concern, and an agent working here should have all four available.

| Skill | When it fires |
|---|---|
| `commit-hygiene` | committing, or deciding how to split finished work |
| `review-best-practices` | before committing to an approach, or adopting a convention |
| `no-ai-slop` | editing any prose — docs, PR descriptions, commit bodies |
| `pii-redaction` | anything that strips or sends personal data |

They live in `~/.claude/skills/`, which is machine-local and chezmoi-ignored, so
installing them recurs on each host. `TASKS.md` carries the command.

**`no-ai-slop` is vendored from a third party** (MIT, see its `PROVENANCE.md`)
and carries one recorded deviation. Its em-dash rule allows one or two per
longer draft and says to cut clusters and decorative dashes. Density in this
repository is around 12 per 1000 words — and identical in documents written
before any agent touched it, so that baseline is the author's voice rather than
an AI tell. Apply the rule as written; do not read the raw count as slop.

**The manual equivalent** is the skill files themselves: they are prose, and a
person can read `~/.claude/skills/<name>/SKILL.md` and apply it by hand. Nothing
in them executes.

## Conventions that were considered and rejected

Recorded so the search is not repeated, per the `review-best-practices` skill.

- **Conventional Commits** — only 12% of this history uses it, and its payoff is
  automated changelog and semantic versioning. This project keeps no
  `CHANGELOG.md` by design and does not release. It would impose a rewrite for
  benefits it does not want.
- **commitlint / gitlint / commitizen** — they enforce *format*. The house style
  is already 71% consistent informally, and the measured problem is length, not
  format. None is installed; adding one buys little.
- **cursor's `unslop`** — rejected in favour of `no-ai-slop`, which is adopted
  above. Its rule is "Em dash overuse. Avoid em dashes entirely", an absolute
  that conflicts with measured house style: 12 per 1000 words in documents
  predating any agent. `no-ai-slop` reaches the same goal with a calibrated
  rule — cut clusters and decoration, keep the ones that beat a comma — and is
  MIT with a clear license file, where the cursor skill sits in a monorepo whose
  licensing is less clear to vendor from.
  Worth noting what neither catches: **length**. The measured defect in this
  repository's agent-written commits was a 232-word median against a 114-word
  baseline, and no lexical rule in either skill would have flagged one of them.
  That is what the commit-msg hook is for.
