# Working alongside other sessions

More than one agent session runs against this repo, sharing one checkout, one
deployed tree, and one machine. Most work never collides — in practice the only
real conflict so far came from two sessions rewriting the same large file at once.
These are the cases that do need care.

**A background command starts with an explicit `cd <dir> &&`.** Background
launches ignore the session's workdir parameter: the command runs in the
session's default directory — here the shared checkout — no matter which
worktree the foreground calls were using. Three full-suite runs on 2026-12-16
landed in the shared checkout instead of the worktree they were meant for, and
two were nearly reported as branch evidence before an `lsof` check caught it.
When a background command's results will be cited as evidence, prefix the
command with `cd <dir> && pwd &&` and verify the spawned process's cwd with
`lsof -p <pid>` before reading its output as evidence from that directory.

**Check the tool surface before asserting what a tool does.** A named tool in
working memory can be stale three ways: retired (`.pre-commit-config.yaml` →
`prek.toml`), versioned past its docs (Lima's `sudo`/`ssh` subcommands never
existed in v2.2.1; the real spellings are `sudoers`/`show-ssh`), or installed
and absent from it. Before a claim about a tool's behaviour lands in a report,
a PR body, or an instruction: run its `--help`, probe the binary, or grep its
config file — and cite the probe. When a tool turns out missing or
contradictory (help text disagreesing with the binary, a config key with no
consumer, a retired file still referenced), do not silently route around it:
surface it and queue a reconciliation or resolution task in the backlog, the
same way stale docs land as DOT tasks. Measured 2026-11-08, three instances in
one session: hooks described from a deleted config file, `--help` read as
"read-only" for a command that probes sudo, and a permission rule naming a
subcommand that does not exist.

**Commit with `git commit -o <paths>`, never a bare `git commit`.** All sessions
share one `.git/index`. `git add <paths> && git commit` stages your paths and then
commits *the entire index* — including whatever another session staged and had not
yet committed. This is not hypothetical: it has already happened in both
directions. The now-rewritten `b3ad740` was titled as a clamav systemd change and
also contained another session's pii-redactor rewrite; `5692a86` was titled as a
pii-redactor change and also contained 52 zsh deletions belonging to a third
session. Neither could be reverted without taking unrelated work with it, which
is the whole property commits are supposed to have.

Both were unscrambled on 2026-08-21 into `bc72f5c` (clamav), `0bf73dc`
(pii-redactor) and `118c22e` (the zsh deletions), each carrying a `git notes`
PROVENANCE entry. That was judged worth a force-push *once*, while the branch had
one real consumer; it is not the standing answer. Prevention below is cheaper
than a rewrite every time, and a rewrite stops being available as soon as anyone
else has built on the history.

**The rewrite window is the session that made the mistake.** A compaction or
reword is only cheap while the bad commits sit at the tip and nothing else has
merged over them: do it immediately, in the same session, before the next merge
lands. Once other work sits on top, do not rewrite — document instead (a
backup ref, a correction commit, the resolved-task entry). Measured 2026-10-03:
compaction offered for PR #36 while it sat two commits deep was sixty-plus
commits, four more PR merges and an in-flight session away an hour later, and
was skipped for exactly the reason this paragraph states.

**Notes do not travel with `git push` by default.** Provenance notes live on
`refs/notes/commits`, which the default refspec does not push or fetch — push
them explicitly alongside the branch:
`git push origin main refs/notes/commits` (fetch side: the reset procedure
above already fetches `refs/notes/*`). Without this, a reword's provenance is
invisible on the other machine even though the commits arrive. Notes are also
unversioned markup as far as forges are concerned — GitHub does not render
them; only `git log`/`git notes show` do.

**Notes are the machine channel** (author ruling, 2026-09-19, from the
research-swarm report): notes are for machines to write and read — humans
read them via `git log`/`git notes show` when needed, but nothing
human-facing is built on them. Reconciled same day: origin's
`refs/notes/commits` was a strict subset of local (5 shared shas, the 2
2026-09-19 reword notes unpushed) — local is ahead, and the one push command
above closes it. Origin also publishes `refs/notes/ai` — an AI-session
provenance trail (61 notes, the git-ai tooling writing its own namespace);
it is fetched locally as its own unowned ref and merged into nothing. One
namespace per producer; never force-overwrite a notes ref.

```
git commit -o <paths> -F -    # --only: commit exactly these, ignore the rest
git show --stat HEAD          # verify before pushing
```

**For a co-edited file** — a shared governance doc is the likeliest — the sequence is
`git add -p`, then a **bare** `git commit` with nothing else staged, then
`git show --stat HEAD` to verify. `git commit -o` and `git add -p` do not
compose: `--only` commits the working-tree content of the named paths and
discards partial staging, silently taking the other session's hunks. Use
`-o` for paths only you are touching; use add -p plus a bare commit when
another session may share the file.

**A worktree gives you your own index.** That is a stronger reason to use one than
the file-churn argument below — the index is shared on *every* commit, not just
during large rewrites. Weigh it against the chezmoi `-S` requirement, which is easy
to forget and lands work on the wrong branch when you do.

**The shared checkout stays on `main`; branch work runs in a worktree.** Do not
create a feature branch with `git switch -c` inside `~/.local/share/chezmoi`.
When a session does, the background process writing `.lore.md` re-dirties it
continuously in a checkout that is supposed to hold only `main`, so every
rebase or merge there races the rewrite and aborts with "unstaged changes" no
stash or sync rule can win (measured 2026-11-08: the retro-dot59 docs branch was
cut in the shared checkout and three rebase attempts failed this way). Two
consequences, both live: the shared checkout gets stranded off `main` (so a
later `git switch main` fails while another worktree holds it), and
`chezmoi apply` from that checkout deploys whichever branch it happens to be on.
Create the worktree first — `git worktree add .worktrees/<sid> -b <group>-<item>`
— and write there. The `.lore.md` one-liner below is only a fallback for when
this rule was already broken.

**Before `chezmoi apply`, run `chezmoi status`.** Source and deployed drift in both
directions. Applying picks up whatever another session has committed but not yet
deployed, which may not be ready — Debian topic changes have sat committed and
unapplied for exactly this reason. Apply specific paths rather than everything.

**Before benchmarking, run `ollama ps`.** Model memory is global and unforgiving:
loading an 18 GB model while another is resident kills the server, and the failure
looks like a model or timeout bug rather than contention. A cold load can also
exceed a short `--timeout`, and a warmup that times out cascades into every
subsequent run failing.

**For a large rewrite of a single file, use a worktree and a branch.** Small
focused commits straight to `main` are fine and collide far less than the ceremony
would cost. Two caveats if you do branch:

```bash
git worktree add ../chezmoi-<topic> -b <topic>
chezmoi -S "$PWD" add ~/bin/<script>     # -S is required, see below
```

- chezmoi's source directory is **fixed**, not cwd-relative — it resolves to
  `~/.local/share/chezmoi` wherever you run it, and governs whichever branch is
  checked out there. Use `-S "$PWD"` to point at a worktree. See
  `docs/WORKTREES.md` § Main-checkout for what a stale branch fakes.

**Claim hot files with an orchestration lease** before touching anything listed
under § Cross-session hazards below: `backlog-py orchestration claim DOT-N --actor <you> --expected-version <v>` on the covering task (or claim the task
you are doing, which covers its own files). Leases expire on their own;
`orchestration stale-leases` replaces the abandoned-claim check. The lease is
the lock's record — the rule itself is unchanged: one session, one writer,
per file.

**Other global state to check before assuming it is yours:** `~/.binned/config.toml`
(the judge pool and generation model), `~/bin` and `~/dotfiles` (deployed copies),
and long-running background jobs holding the GPU.

## Cross-session hazards

Files with more than one session touching them recently. Check `git log -3 <file>`
and `chezmoi status` before editing. Claim the covering task's lease (above)
first.

- `home/bin/executable_fetchurl` — actively developed; caused the only real merge
  conflict so far.

- `home/bin/executable_pii-redactor` — a shim. The implementation and its suite
  moved to the `pii-redaction` skill in `ai-prompt-library`
  (`skills/pii-redaction/scripts/pii-redactor`), because the skill specifies the
  tool. This repo keeps only the wrapper that makes it callable as
  `pii-redactor`; run the suite from that repository. Its conftest default mock
  is a *working* model, not `cat`: a pass-through mock plus exit-status
  assertions is green exactly when the tool leaks, which is the defect the
  layers exist to prevent. Ask for `mock_llm("cat")` explicitly.

- `home/bin/executable_model-bench` — multi-case judge suite; the reference scorecards
  in `CASES` must be re-derived if a case script changes.

- `home/dotfiles/apps/mise/files/config.toml` — two sessions edited it within an hour
  on 2026-09-11 (`b038cbe` removed two broken pipx tools, `907f3d0` pinned
  skillet). It rebased cleanly because the edits were in different regions, but
  it is a long flat list of tools that everything installs through, so the next
  pair of edits may not be so lucky. `~/.config/mise/config.toml` is a regular
  chezmoi-managed copy, so editing this source does not change what mise reads
  until the author applies the config. A tool writing the deployed file can
  drift it from this source; capture that deliberately rather than applying
  over it unseen.

  2026-09-22: seen live again — during an unrelated commit, a mise run
  auto-bumped `github:danielmiessler/fabric` 1.4.478 → 1.4.479 in the working
  tree (reverted; the pin is deliberate, see the comment above the fabric
  line) and the `npm:@openai/codex` install failed with Permission denied
  (os error 13) on `/tmp/fslock/...`. Standing machine issue, not a one-off.

- `pyproject.toml` / `uv.lock` — the root project's declaration pair. A
  lockfile conflict is resolved by merging `pyproject.toml` and re-running
  `uv lock`, never by editing the lock. Both are ignored by chezmoi (never
  deploy); `.gitattributes` carries `uv.lock merge=binary`. Register any
  dependency change here.

## Cross-repo changes

Sessions home in one repository, but the family is connected: an
agentic-layer session lands dotfiles changes, a template change ripples into
stamped projects, a tool decision here becomes another repo's dependency.
Working in another local repository is allowed; doing it silently or
carelessly is not. Each rule below carries the incident that bought it, all
from 2026-10-14/17.

**Declare the foreign repo before committing to it.** An agent session
working in repo X that needs to change repo Y says so and gets the
maintainer's acknowledgment first — direction of the work is a human
decision, not the agent's. The 2026-10-14 zshenv work was legitimate only
because the maintainer directed it from the agentic-layer session; an
autonomous session discovering "this needs a dotfiles change" stops and
asks instead.

**Inventory the foreign repo before staging anything.** `git status` first;
pre-existing uncommitted work in a foreign repo is the maintainer's, in
flight, and is never staged, never swept, never "cleaned up". `git add -A`
and bare `git commit` are forbidden twice over here — once by the shared
table above, and again because the maintainer's pending
fabric/pipx pins sat in the working tree while an outside session committed
around them on 2026-10-14; a restore script that failed its assertion nearly
lost them, which is why partial-staging scripts assert every replacement
in-tree before committing.

**Submit per the target repository's flow, discovered before the first
commit.** This repo: `agent/*` branch, pull request, merge gates — a
2026-10-14 session stacked seven commits directly on `main`, unpushed, and
was only movable because nothing else had built on them. Solo direct-to-main
repos exist in the family; this one is not one of them.

**Check channel ownership before adding tool installs to another repo's
global state.** A `mise use -g` run from a foreign session created an
ownerless second roborev install channel shadowing the `apps/roborev`
topic's checksum-verified binary — caught by a roborev review of the
commit, not by the session that made it. TOPIC-RECIPES.md's
tool-entry-ownership recipe is the standing rule; foreign sessions read it
before touching `home/dotfiles/apps/mise/files/config.toml`.

**Point back.** A change here that another local repository depends on gets
a provenance pointer in that repository's HANDOFF or spec (the zshenv TMPDIR
work is referenced from agentic-project-template's HANDOFF; the naming-skill
watchlist handoff is the pattern). A dependency without a pointer is a
surprise waiting for the next session.
