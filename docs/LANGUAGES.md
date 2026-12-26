# LANGUAGES.md

What languages this repository is written in, and the reusable tool profile
that goes with each. The inventory is here so reuse across languages and
projects is explicit rather than by memory. Python detail lives in
`docs/PYTHON.md`; this file points at it rather than repeats it.

## Where the languages are

| Directory | Languages |
|---|---|
| `home/bin/` (chezmoi source; deploys to `~/bin`) | bash; Python, both stdlib and PEP 723 (`#!/usr/bin/env -S uv run --script`) |
| `scripts/` | bash (`run-bats.sh`), Python (`check_commit_proportionality.py`), and a zsh-sourced function (`chezmoi_symlink_config.zsh`), not a script |
| `tools/skill-trust/` | Python (uv tool project) |
| `tests/` | Python (pytest) and bash (bats) |
| `home/dotfiles/apps/*/tasks/`, `home/dotfiles/playbook.yaml` | YAML + Jinja2 (Ansible) |
| `home/dot_config/` | zsh configuration sourced by the interactive shell, and chezmoi `*.tmpl` templates (Go template syntax) |

The bash-versus-Python choice is § Choosing bash or Python below; the Python toolchain
is `docs/PYTHON.md`.

### Shell scripts are bash

Every shell script here is bash. This holds whatever the file is called and
wherever it deploys: `.zsh` marks who sources a file, not which interpreter
runs it. A file under `files/zsh/` is sourced by the author's interactive zsh,
but tests and non-interactive callers run it under bash, so it uses bash
syntax.

A genuine zsh-only construct is allowed only with an inline
`# shellcheck disable=...` naming the check and a comment giving the reason,
so the deviation is visible at the line that needs it. DOT-248 owns the full
enforcement, including shellharden.

This is why the Claude profile tests run the real fragment under bash: the
fragment is bash-authored, and requiring a zsh binary made the suite fail on
hosts that have none.

## Reusable profiles

One row per language: the tools that go with it, so a profile can be lifted
for another project. **Installed** means wired into the documented workflow;
**queued** means a `TASKS.md` item owns it; **TBD** means the choice is still
open.

| Language | Formatter | Linter | Typecheck | Test | LSP |
|---|---|---|---|---|---|
| Python | ruff (enforced on commit) | ruff (enforced on commit) | pyrefly 1.3.2 (enforced on commit) | pytest + hypothesis; xdoctest (queued) | pyrefly + ruff (wired in the repo `opencode.jsonc`) |
| bash | — | shellcheck | — | bats | bash-language-server (TBD) |
| zsh | — | shellcheck (bash syntax; see above) | — | — | — |
| YAML / Ansible | ansible-lint `--fix` (not wired) | ansible-lint 26.11.0 (enforced on commit and in CI) | — | molecule (queued) | yaml-ls (TBD) |

Ansible detail: the linter reads `.ansible-lint` at the repo root and loads one
custom rule from `.ansible-lint-rules/`. Both live outside the payload, so no
ignore rule is needed and nothing reaches a target machine's `~/dotfiles`. The
linter must be *run* from `home/dotfiles`, though: that is the Ansible project
root, and running from the repo root resolves `role: apps/<topic>` imports
against the wrong directory. Both the hook and the CI step change into it. The
gate runs on changed files only; a whole-tree run reports pre-existing debt the
change did not cause.

Notes:

- **Python's LSP servers are wired for this repo, not globally.** The
  repo-scoped `opencode.jsonc` runs pyrefly's type server and ruff's
  lint/format server, and disables pyright (the pyrefly-only decision,
  made deterministic); `tests/permissions/test_opencode_tiers.py` pins
  the section. Whether a global profile belongs in the chezmoi template —
  all projects — is still the open question owned by the queued "Configure
  opencode LSP profiles" task in `TASKS.md`. opencode loads config at
  startup, so wiring takes effect on restart.
- **ruff and pyrefly enforce on commit** (ruff-check, ruff-format and
  pyrefly-check hooks). The doc-line rules ruff selects carry per-path
  grandfathers while the docstring campaign runs; pyrefly carries a 69-comment
  suppress baseline that shrinks over time.
  See `docs/PYTHON.md`.
- **`.zsh` marks how a file is used, not a different language.** These files are
  zsh lifecycle fragments sourced into the shell config; the extension says where
  the file fits, not that it needs its own toolchain. Bash syntax is the settled
  requirement (see § Shell scripts are bash): the pre-commit shellcheck hook runs
  on every `types: [shell]` file, and identify tags `.zsh` as `shell`, so
  fragments are already linted as shell. DOT-248 owns the remaining enforcement
  work, including installing shellharden and applying it across `.zsh` and `.sh`
  files.
- **This table is a tracking doc, not config.** Promoting a row into global or
  per-project config is a per-entry decision made when a tool is actually wired.
  Python's LSP row is the one wired so far (this repo); the global home for a
  profile is the queued task's to settle.

## Choosing bash or Python

**Bash while a script is small; Python once it is not.** Short bash needs nothing
but a shell, which is why it wins for small jobs. Past roughly 80–100 lines that
trade stops paying: argument parsing, temp files and error paths are where bash gets
verbose and subtly wrong.

Count lines of **logic**, not lines of file. A script that is mostly an interface to
other programs does not qualify however long it is — `home/bin/findline` is 256 code
lines that pipe `rg` into `fzf` with a `bat` preview, so all the behaviour and all
the speed live in three Rust binaries. Porting it would add interpreter startup to
an interactive tool and make it worse. Its header records this so the question is
not reopened. Contrast `home/bin/clipped`: similar size, but genuinely branchy platform
dispatch, and worth porting.

Stdlib-only Python needs no dependency block — use `#!/usr/bin/env python3` like
`home/bin/mailbox`. Reach for `#!/usr/bin/env -S uv run --script` with inline PEP 723
deps only when third-party packages are genuinely needed, as `home/bin/llm-ctx` does.

`home/bin/binned` applies this rule to the scripts it generates: it counts effective
lines, recommends Python above 100, and asks a model in the 80–100 band.
