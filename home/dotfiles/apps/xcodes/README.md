# apps/xcodes — pinned Xcode, selected, with one retained version

The topic installs the Xcode version pinned in `xcodes_version`
(defaults/main.yaml), selects it, and keeps exactly one previous version
recoverable. Apple's 2FA step is the one part no automation can do.

## What each phase does

| Phase         | Does                                                                                                                                                                                                                 |
| ------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| prerequisites | Installs aria2 (3–5× faster downloads; xcodes falls back to URLSession without it)                                                                                                                                   |
| install       | No-op when the pin is present; otherwise downloads the pin's `.xip` into `xcodes_archive_dir` (skipping the download when the archive dir already holds it), installs from it with `--no-superuser`, then selects it |
| upgrade       | Runs the install path, then retains exactly one previous version: the previously-selected pin's `.xip` stays, older archives are deleted                                                                             |
| remove        | Opt-in twice over: `-e xcodes_remove_package=true` **and** the pin must not be the selected toolchain                                                                                                                |
| rollback      | Opt-in: `--tags rollback -e xcodes_rollback=retained -e xcodes_version=<old-pin>` — reinstalls from the retained `.xip` when one exists, fresh from Apple when it does not                                           |

## Run order: this topic before the homebrew upgrade

Until DOT-346 (preflight) lands, the fleet upgrade runs the homebrew topic
before this one. A stale Xcode then fails Homebrew's toolchain check before
this topic ever runs. Run this topic's upgrade first:

```sh
bash home/dotfiles/executable_run-role.sh xcodes
bash home/dotfiles/executable_run-role.sh homebrew upgrade
```

## The sudo password for select

`xcodes select` runs `sudo xcode-select -s` — the topic's one become step.
The standalone playbook needs the password on the command line:

```sh
ansible-playbook home/dotfiles/apps/xcodes/playbook.yaml -K
```

`executable_run-role.sh` does not pass `-K` yet; the fleet `update.sh` passes
`-K` on Linux only (macOS topics were user-owned until this one). When the
upgrade tag hits the select step without a cached password it fails with
`sudo: a password is required` — supply `-K`, or run the playbook directly.

## The human-only 2FA step

Downloading a new Xcode needs Apple's 2FA code, and there is no terminal to
type it into under Ansible (measured live 2026-12-14: the prompt fails twice
with no TTY, then exits). The topic prints the exact command to run once in
your terminal and stops. Your keychain login (saved by xcodes after the first
successful auth) covers the Apple ID; only the 2FA code needs you. The next
topic run finishes select, retention and verification.

One 2FA code per version bump — never per run: rollback reinstalls from the
retained `.xip` with no Apple contact at all.

## The retained version

- Archives live in `xcodes_archive_dir` (default `~/Archives/xcode`), named
  `Xcode-<version>+<build>.xip` — Apple's own signed installer.
- Exactly one survives: the previous pin's. Anything older is deleted, and
  the run reports what it kept (and what it deleted) loudly.
- The previous pin is learned automatically: install.yaml records the
  currently-selected version to `~/.local/state/xcodes/previous-version`
  before installing a new one. Override with
  `-e xcodes_previous_version=<old-pin>` if the file is missing.
- Rollback from a retained `.xip` needs no auth; from no archive it
  downloads fresh (2FA applies) and says so loudly.
