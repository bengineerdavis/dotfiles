# apps/xcodes — pinned Xcode, selected, with a two-archive rollback surface

The topic installs the Xcode version pinned in `xcodes_version`
(defaults/main.yaml), selects it, and keeps two `.xip` archives recoverable:
the previous pin's (this cycle's rollback surface) and the current pin's
(next cycle's). Apple's 2FA step is the one part no automation can do.

## What each phase does

| Phase         | Does                                                                                                                                                                                                                                                                                                                                                                                                         |
| ------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| prerequisites | Installs aria2 (3–5× faster downloads; xcodes falls back to URLSession without it)                                                                                                                                                                                                                                                                                                                           |
| install       | No-op when the pin is present; otherwise downloads the pin's `.xip` into `xcodes_archive_dir` (skipping the download when the archive dir already holds it), installs from it with `--no-superuser`, then selects it                                                                                                                                                                                         |
| upgrade       | Runs the install path, then retains two archives: the previous pin's `.xip` (this cycle's rollback) and the current pin's (next cycle's); only older archives are deleted, and only after the retained one was found                                                                                                                                                                                         |
| remove        | Opt-in twice over: `-e xcodes_remove_package=true` **and** the pin must not be the selected toolchain                                                                                                                                                                                                                                                                                                        |
| rollback      | Opt-in: `--tags rollback -e xcodes_rollback=retained -e xcodes_rollback_pin=<old-pin>`. Three paths: select-only when the target is already installed (no archive fetch, no Apple contact), reinstall from the retained `.xip` when an archive exists, fresh download (2FA applies) when it does not. The pin has its own var: `xcodes_version` always resolves from defaults, so its presence is not intent |

## Run order: this topic before the homebrew upgrade

> **Serialization:** the topic assumes serialized runs — the fleet's
> `update.sh` path is serial; concurrent topic runs (e.g. an upgrade
> interleaved with a rollback from another session) are not supported and
> could race the rotation's find-and-delete against another run's
> `install --path`.

Until DOT-346 (preflight) lands, the fleet upgrade runs the homebrew topic
before this one. A stale Xcode then fails Homebrew's toolchain check before
this topic ever runs. Run this topic's upgrade first — and because the
select step needs sudo, use the playbook form with `-K` directly:

```sh
cd ~/dotfiles && ansible-playbook apps/xcodes/playbook.yaml -K
bash ~/dotfiles/run-role.sh homebrew upgrade
```

The playbook must be invoked from `~/dotfiles` (role paths resolve
relative to it; sibling topics document the same form). A
`run-role.sh xcodes` run works when you have a cached sudo
timestamp; without one it stops at the select step with
`sudo: a password is required`.

## The sudo password for select

`xcodes select` runs `sudo xcode-select -s` — the topic's one become step.
The standalone playbook needs the password on the command line:

```sh
cd ~/dotfiles && ansible-playbook apps/xcodes/playbook.yaml -K
```

`run-role.sh` does not pass `-K` yet; the fleet `update.sh` passes
`-K` on Linux only (macOS topics were user-owned until this one). When the
upgrade tag hits the select step without a cached password it fails with
`sudo: a password is required` — supply `-K`, or run the playbook directly.

## The human-only 2FA step

Downloading a new Xcode needs Apple's 2FA code, and there is no terminal to
type it into under Ansible (measured live 2026-12-14: the prompt fails twice
with no TTY, then exits). The topic prints the exact command to run once in
your terminal and stops. Your keychain login (saved by xcodes after the first
successful auth) covers the Apple ID; only the 2FA code needs you.

The --no-superuser safety net runs on the run that INSTALLS the pin: after a
successful install the topic re-probes `xcodes installed` and fails loud if
the pin does not resolve. On a 2FA-recovery re-run no install runs (the human
command installed it), so the idempotence probe establishes presence and the
select step reconciles the toolchain — no verify fires there because there is
no --no-superuser step to verify.

One 2FA code per version bump — never per run: rollback reinstalls from the
retained `.xip` with no Apple contact at all.

## The retained version

- Archives live in `xcodes_archive_dir` (default `~/Archives/xcode`), named
  `Xcode-<version>+<build>.xip` — Apple's own signed installer.
- After an upgrade, exactly two survive: the previous pin's (this cycle's
  rollback surface) and the current pin's (the next cycle's). Anything
  older is deleted, and the run reports what it kept (and deleted) loudly.
  A delete only happens after the previous pin's archive was actually
  found — a lookup miss can never delete.
- The previous pin is learned automatically: install.yaml records the
  currently-selected version in PIN form (major.minor, e.g. `27.0`) to
  `~/.local/state/xcodes/previous-version` before installing a new one.
  The archive globs are pin prefixes (`Xcode-27.0*`), matching Apple's
  triple-named .xip either way, so the state file agrees with the names
  it is globbed against. Override with
  `-e xcodes_previous_version=<old-pin>` if the file is missing.
- Rollback from a retained `.xip` needs no auth; from no archive it
  downloads fresh (2FA applies) and says so loudly.
- A 2FA-recovery re-run (pin installed, old toolchain still selected)
  reconciles selection: select is gated on selected-vs-pin, not on
  pin absence.
- Superseded `.app` installs have no automatic lifecycle: each occupies
  ~12–15 GB in `xcodes_directory` until explicitly removed (the remove
  phase, opt-in per pin). Repeated upgrades grow disk usage; prune old
  `.app`s you no longer want, or ask for an opt-in prune as a follow-up.
- **Never-delete guarantee and rotation are different scopes.** The
  never-delete promise covers the previous pin's `.xip`, the current
  pin's `.xip`, and the state file — those are the rollback surface and
  are never deleted. Rotation deletes ONLY archives matching neither
  pin's glob, and only after the retained archive was found (a lookup
  miss can never delete). See decision-8 for the teardown exception.
