---
id: DOT-423
title: Retire pyenv and remove shims for undeclared tools
status: To Do
created_date: 2026-11-25 01:06
updated_date: 2026-11-25 01:07
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

Two shim systems compete on this machine. mise's shims are deliberate: `mise activate zsh` adds them so non-interactive contexts that never source `.zshrc` still find mise tools. pyenv's are vestigial.

pyenv manages nothing. `~/.pyenv` holds 0 bytes, `pyenv versions` reports only `system`, and `~/.pyenv/shims` is empty. `pyenv-virtualenv` is not installed, yet `.zshrc` calls `pyenv virtualenv-init -` on every shell start. `.zprofile` still runs `pyenv init --path`, which prepends the empty shim directory and reorders PATH at every login.

A separate fault hides behind the shim directory rather than inside it. `gh` is declared in no mise config, so PATH falls through roughly 85 activation entries to the shim at position 86. That shim parses every `mise.toml` in scope and dies on a malformed one, which is how a template-repo typo broke `gh` in an unrelated session. The dotfiles already name this pattern: `apps/claude-code/README.md` calls a shim for an undeclared install a defect and removes it.

Ship:

- `pyenv init --path` and the `PYENV_ROOT` PATH prepend removed from `home/dot_zprofile`
- `pyenv init -` and `pyenv virtualenv-init -` removed from `home/dot_zshrc.tmpl`
- `brew "pyenv"` removed from `home/dotfiles/bootstrap/Brewfile`, and the formula uninstalled
- an audit of `~/.local/share/mise/shims` against declared tools, with each undeclared shim either declared in the owning mise config or removed and reshimmed
- `gh` resolved through a declared path rather than a fall-through shim
- the stale `~/code/personal/jirassic/.python-version`, which names a pyenv-virtualenv that no longer exists, reported to the author rather than silently edited

Constraints:

- keep `mise activate zsh` and keep mise's shim directory on PATH: non-interactive contexts depend on it, and removing it is a separate decision with its own blast radius
- verify in a clean login shell (`env -i HOME=$HOME zsh -lic 'echo $PATH'`), never by inspecting the current session's inherited PATH
- the author runs `chezmoi apply`; this task prepares the source and reports the diff
- `~/.pyenv` is empty today, so confirm that again at implementation time before deleting anything
- record what each removed shim resolved to before removing it, so a regression is traceable

Agreed with the author 2026-11-24: retire pyenv and fix undeclared-tool shims; mise's own shim directory stays.

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [ ] #1 home/dot_zprofile no longer references pyenv, PYENV_ROOT, or pyenv-virtualenv
- [ ] #2 home/dot_zshrc.tmpl no longer runs pyenv init or pyenv virtualenv-init
- [ ] #3 brew "pyenv" is gone from the Brewfile and the formula is uninstalled
- [ ] #4 A clean login shell shows no ~/.pyenv/shims entry on PATH
- [ ] #5 Every remaining mise shim corresponds to a tool declared in a mise config; undeclared ones are declared or removed with what they resolved to recorded
- [ ] #6 gh resolves through a declared mise tool or an explicit path, and keeps working when a project mise.toml is malformed
- [ ] #7 mise activate zsh and the mise shim directory remain in place
- [ ] #8 The stale jirassic/.python-version is reported to the author, not edited by this task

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
