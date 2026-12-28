# Git

Owns the Git package relationship as a fleet prerequisite on Darwin and
Debian: package presence, and — on the Ubuntu family — the git-core PPA that
supplies the current stable Git.

| Concern | Owner |
| --- | --- |
| Git package presence | this topic, in `tasks/prerequisites.yaml` |
| git-core PPA source, keyring and adoption (Ubuntu family) | this topic, in `tasks/prerequisites.yaml` |
| Homebrew and apt package upgrades | the system package-manager topics |
| Global Git configuration, excludes, and commit-message guidance | chezmoi, under `home/` |
| git-ai and its shell integration | `DOT-134`, not this base topic |

`topic_provides: [git]` lets gita and Chrome declare Git as a dependency. No
`homebrew` requirement is declared: that would make this topic unschedulable
on Debian. Each package task has its own OS guard.

## Install and upgrade

The parent playbook discovers this topic automatically. A full provisioning
run installs Git during the prerequisites phase. Homebrew and apt continue to
upgrade all their managed packages; this topic does not add a second upgrade
path.

```sh
ansible-playbook playbook.yaml --tags provision
```

## The git-core PPA on the Ubuntu family

On Ubuntu-based machines the distro git is dated (jammy: 2.34.x), while the
git-core PPA publishes the most current stable git for each Ubuntu release.
This topic manages that source on distributions whose release codename is an
Ubuntu suite — a positive allow-list (`git_ubuntu_family`, the values docker's
topic uses: Ubuntu and Pop!_OS). Debian proper keeps the distro package, and
Debian-family derivatives whose codename is not an Ubuntu suite (Linux Mint)
are declined: the PPA serves no such suite, and adding it would make apt
update 404.

Mechanism, decided 2026-12-27 by the author: `ansible.builtin.deb822_repository`
with a topic-owned keyring at
`/etc/apt/keyrings/git-core-ppa-<fingerprint>.gpg`, referenced
via Signed-By. The literal `add-apt-repository ppa:` route was rejected: the
apt-key(8) man page states *"Use of apt-key is deprecated"*, and the module
route cannot complete teardown's key half — the key would stay in the shared
`/etc/apt/trusted.gpg.d/` trust store. The same man page recommends the
managed shape used here: *"Since APT 2.4, /etc/apt/keyrings is provided as
the recommended location for keys not managed by packages"*
(https://manpages.debian.org/bookworm/apt/apt-key.8.en.html). The PPA's
identity and signing key were measured from two official sources that agree:
the Launchpad API
(https://api.launchpad.net/1.0/~git-core/+archive/ubuntu/ppa) and the PPA
page (https://launchpad.net/~git-core/+archive/ubuntu/ppa), fingerprint
`F911AB184317630C59970973E363C90F8F1B6217`. If the PPA ever rotates its key,
re-verify there before touching the keyring.

Ordering is deliberate, and its premise was measured, not assumed. The
manual `add-apt-repository` era's leftovers — a one-line
`/etc/apt/sources.list.d/git-core-ubuntu-ppa-*.list` (or, from Ubuntu 24.04,
a `.sources` file with an inline key) and the key files under
`/etc/apt/trusted.gpg.d/` — describe the same repository as the managed
source with a *different* `Signed-By`, and apt **rejects** that combination
("Conflicting values set for option Signed-By", measured 2026-12-28 against
the real legacy file — it errors, it does not warn). So the migration sets
the legacy sources **aside** (renamed with a `.retiring` suffix, which apt
ignores) before the managed source is added, restores them if the managed
setup or its cache refresh fails, and deletes them only after a successful
refresh — a failed migration leaves the machine exactly as it found it, and
the legacy trust-store keys are retired last, only once the managed keyring
is proven. (apps/docker retires first; git cannot, for the measured reason
above, and says so in a comment beside the task.)

The PPA's armoured key is downloaded to a fingerprint-specific path: a key
rotation — a fingerprint bump, a deliberate re-verify per the paragraph
above — lands in a new file, so the stale download can never shadow the
rotated key; teardown sweeps every generation.

The installed git moves to the PPA candidate through a one-shot, derived
gate: while the installed version differs from the candidate (read from
`apt-cache policy`, no stored state), the topic runs one upgrade-only move
(`state: latest` with `only_upgrade: true` — it cannot resurrect a removed
git). A first attempt that fails on an apt lock or network error is retried
by the next run; once installed matches candidate the gate self-skips, and
upgrades stay with apps/apt. This is the one deliberate use of `state:
latest` in the fleet: a gated adoption action, not a standing upgrade path —
TOPICS.md § Presence vs currency's ban targets install-pass habits.

## Removal is deliberately restricted

Git is shared by gita, Chrome, and the operator's repositories. Ordinary
`--tags remove` leaves the package installed. Removal additionally requires:

```sh
ansible-playbook playbook.yaml --tags remove -e git_remove_package=true
```

Even then, package removal is skipped when any other topic requires Git.
Running the standalone playbook has no parent-built `requires_map`, so it
also leaves Git installed rather than assume the package is unshared.

The PPA teardown is different from apps/docker's in one deliberate way:
when the installed git is a **PPA build that is being kept** (removal is
opt-in and was not performed — not requested, declined for a dependency
index, or declined because another topic requires Git), teardown **keeps
the source and its current keyring**, because removing them would freeze
the retained build with no upgrade path. Everything inert still sweeps:
old download generations, rename residue, and the pre-rotation static
names. The legacy `add-apt-repository` era's source and key retire
whenever the managed source stands or goes — but on a legacy-only host
(a PPA-built git the migration never completed on) they **are** the
package's upgrade path, so they are kept too, and the run reports which
source was kept and why. When the installed git is distro-built or
absent — or the package removal was actually performed — the source,
keyring, and every legacy leftover are dropped, like apps/docker drops
its source and keyring.

## Configuration

`home/dot_gitconfig.tmpl` retains the existing chezmoi identity prompts and
points at `~/.gitignore_global` and `~/.commit-message-template`. The latter
contains comments only: Git supplies no reusable commit message. See
[git-commit](https://git-scm.com/docs/git-commit) for template and cleanup
behavior.

The `~/.git-template` directory remains operator-owned machine state. Its
retired shim and the follow-up check are tracked in `DOT-316`, outside this
configuration-capture task.
