# Dotfiles repo setup-vs-update structure: what trusted repos actually do

Research recorded 2026-12-17, as the second evidence file for DOT-408
(update-vs-setup split). Measured by a research agent from GitHub trees API,
repos API, and raw.githubusercontent.com — star and fork counts from the repos
API the same day. Two load-bearing claims were re-verified by the main session
against the raw files directly (noted inline). Companion file:
`ansible-topic-lifecycle-repo-census.md` (Ansible fleets, same question for
role structure).

## The five repos measured

| Repo | Stars | Topic model | Setup vs update |
|---|---|---|---|
| holman/dotfiles | 7,800 | 12 topic dirs; 1 `install.sh` total | `bin/dot` re-runs `script/install` + `brew upgrade` |
| thoughtbot/dotfiles | 8,176 | flat rc files; rcm-managed | install = update = `rcup` re-run |
| mathiasbynens/dotfiles | 31,528 | flat, no topics | re-run `bootstrap.sh`; "upgrade" = `brew.sh` (update+install) |
| jessfraz/dotfiles | 3,569 | Nix flake or `make`; no Dockerfile anymore | re-run make targets; golang = purge-and-replace |
| alrra/dotfiles | 1,543 | `src/os/installs/macos/*.sh` per-area | per-part update = re-run that installer; script always runs install→update→upgrade |

Premise corrections from the census: sindresorhus/dotfiles is 404 (repo gone);
jessfraz is no longer Dockerfile-based (Docker survives only as the shellcheck
runner in `make test`).

## 1. holman/dotfiles — per-topic contract, but update re-runs the install path

- Topic = a top-level directory. 12 topics: atuin, docker, editors, git,
  homebrew, macos, ruby, system, vim, xcode, yarn, zsh (plus non-topic `bin/`,
  `functions/`, `script/`) (tree:
  `https://api.github.com/repos/holman/dotfiles/git/trees/master?recursive=1`).
- A topic carries `*.zsh` files (env/path/aliases/completion), `*.symlink`
  files, and optionally `install.sh`. Exactly ONE `install.sh` exists in the
  whole tree: `homebrew/install.sh` (tree).
- README defines the topic contract: `topic/*.zsh` auto-loaded; `path.zsh`
  first; `completion.zsh` last; `topic/install.sh` executed by
  `script/install`; `*.symlink` linked into `$HOME` by `script/bootstrap`
  (README: `https://raw.githubusercontent.com/holman/dotfiles/master/README.md`).
- No aggregation file: `zshrc.symlink` globs `$ZSH/**/*.zsh` and sources each
  in place, ordered (`.../zsh/zshrc.symlink`).
- Entry points: `script/bootstrap` = interactive symlink loop +
  gitconfig setup; `script/install` = `brew bundle` + `find . -name install.sh`
  loop (`.../script/install` — verified 2026-12-16 by the main session against
  the raw file).
- Update exists as `bin/dot`, header: "`dot` handles installation, updates,
  things like that. Run it periodically to make sure you're on the latest and
  greatest." Body: `git pull`, set-defaults, set-hostname,
  `homebrew/install.sh`, `brew update`, `brew upgrade --no-ask`,
  `script/install` (`.../bin/dot` — verified 2026-12-16 by the main session
  against the raw file). Update re-runs the install path, adds `brew upgrade`,
  and creates new state (`brew bundle` installs missing formulas).
- Idempotency is a guard, not a lifecycle: `homebrew/install.sh` runs the
  installer only under `test ! $(which brew)`.
- No per-topic update script anywhere (null). Skip-reporting during update:
  null — bootstrap's per-file `skipped` lines fire only in the interactive
  first run.

## 2. thoughtbot/dotfiles — install = update = one rcm command

- Flat rc files plus `zsh/` and `vim/` trees, `bin/` scripts, and one rcm hook
  `hooks/post-up`; no per-topic lifecycle dirs (tree:
  `https://api.github.com/repos/thoughtbot/dotfiles/git/trees/main?recursive=1`).
- No install script in the repo at all; lifecycle is delegated to rcm. Install
  and update are the same command, `rcup`: "you can safely run `rcup` multiple
  times so update early and update often!" (README:
  `.../thoughtbot/dotfiles/main/README.md`).
- `hooks/post-up` runs after every rcup: vim `PlugUpgrade` + `PlugUpdate` +
  `PlugClean!` (`.../thoughtbot/dotfiles/main/hooks/post-up`).
- State creation during update: yes (new symlinks, vim plugin installs).
  Skip-reporting: null in the repo.

## 3. mathiasbynens/dotfiles — re-run bootstrap; "upgrade" is a brew script

- ~30 flat root dotfiles; no topics (tree:
  `https://api.github.com/repos/mathiasbynens/dotfiles/git/trees/master?recursive=1`).
- Single entry point `bootstrap.sh`: `git pull`, then rsync-copies into
  `$HOME`. Update = re-run the same script (README). Its "upgrade" is
  `brew.sh`: `brew update`, `brew upgrade`, then ~40 `brew install` lines —
  the update path both upgrades existing and installs missing state
  (`.../mathiasbynens/dotfiles/master/brew.sh`). Skip-reporting: null.

## 4. jessfraz/dotfiles — re-run make/install subcommands; one delete-and-replace

- Current `main` has no Dockerfile; Docker survives only as the shellcheck
  runner in `make test` (tree; Makefile:
  `.../jessfraz/dotfiles/main/Makefile`).
- Install: Home Manager module from the flake, or legacy `make` (re-forces all
  symlinks + systemctl enable). `bin/install.sh` is a Debian provisioner with
  area subcommands (base, graphics, wm, dotfiles, vim, golang, rust, …)
  (`.../jessfraz/dotfiles/main/bin/install.sh`).
- Update is explicit inside one function, not a separate path:
  `# install/update golang from source` purges `/usr/local/go` and
  re-downloads — delete-and-replace, not refresh-only. Re-running a
  subcommand re-runs `apt -y upgrade` + installs and clones `.vim` when
  missing. Skip-reporting: null.

## 5. alrra/dotfiles — the closest to a topic fleet; per-area installers are update-inclusive

- Topics = `src/<tool>/` config dirs and
  `src/os/installs/macos/*.sh` per-area installers (16 areas) aggregated by
  `installs/macos/main.sh`; plus per-app defaults scripts (tree:
  `https://api.github.com/repos/alrra/dotfiles/git/trees/main?recursive=1`).
- The only literally-named "update" script in any repo measured,
  `src/os/update_content.sh`, updates ONLY the checkout: `git fetch --all &&
  git reset --hard origin/main && git clean -fd`. It touches no machine state
  (`.../alrra/dotfiles/main/src/os/update_content.sh`).
- Update semantics live inside the same per-area installer:
  `installs/macos/homebrew.sh` defines `install()`, `update()`, `upgrade()`
  and `main()` always runs install → update → upgrade; install is guarded
  `if ! cmd_exists "brew"` (`.../alrra/dotfiles/main/src/os/installs/macos/homebrew.sh`
  — verified 2026-12-17 by the main session against the raw file).
- README update section: per-part update = re-running that part's installer.
  Skip-reporting: null — `print_result` reports executed commands only.

## Answer to the requirement

- **Collective pattern: setup and update are the same entry point, re-run.**
  holman's `bin/dot` calls `script/install`; mathias re-runs `bootstrap.sh`;
  thoughtbot re-runs `rcup`; alrra re-runs `setup.sh` or a per-area installer;
  jessfraz re-runs `make`/`install.sh` subcommands. None maintains a distinct
  update path that refreshes-installed-only, and none forbids state creation
  during update.
- **Per-topic lifecycle exists in exactly two forms, and both are
  update-inclusive.** holman's `topic/install.sh` is per-topic but re-run by
  every update; alrra's per-area installers each always run
  install+update+upgrade. No measured repo separates "install missing things"
  from "upgrade installed things" at topic granularity — the closest, alrra,
  keeps them as sibling functions the same script always runs.
- **"Update" scripts refresh the checkout, not the machine.** The only one
  named for update (alrra `update_content.sh`) is git fetch/reset/clean.
- **Skip-reporting: null in every repo measured.** The only emitted "skipped"
  lines are holman's per-file symlink skips in an interactive first bootstrap.
- **Corollary for the 41-role fleet:** the fleet's install/upgrade split —
  upgrade = refresh-installed-only, never creating state — has no precedent in
  these repos either. Their idempotency is `if ! exists` guards inside
  re-runnable installers; the fleet's rule is stricter than anything measured
  here. The transferable piece is not a split they make, but their reliance on
  guarded, re-runnable single entry points per topic.
