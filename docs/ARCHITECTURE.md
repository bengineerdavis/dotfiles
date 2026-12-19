# Architecture

Stack overview, topic structure, and the tag hierarchy. For the exact
per-topic contract (file layout, `topic.yml` schema, dependency resolution,
the CRUD-ownership invariant) see [TOPICS.md](TOPICS.md).

## Three tools, three concerns

```
chezmoi    ← driver: manages dotfiles in $HOME, renders OS-specific templates,
             and is the entry point for bootstrapping a machine
Ansible    ← provisioner: installs packages and sets up system state
zsh        ← runtime: sources each topic's shell fragments dynamically
```

They do not overlap. chezmoi owns files in `$HOME`; Ansible owns installed
software and system state; zsh owns interactive-shell wiring. The source
payload lives under `home/` (selected by `.chezmoiroot`); chezmoi deploys the
Ansible tree to `~/dotfiles`, which is where playbooks run from
(`$ZSH="$HOME/dotfiles"`).

## Topics are Ansible roles

Everything under `apps/` is a **topic** — a self-contained Ansible role for one
tool or concern. Each topic can run standalone (`apps/<topic>/playbook.yaml`) or
be loaded by the parent `playbook.yaml`. Required files per topic:

```
apps/<topic>/
├── topic.yml            # metadata (name, provides/requires, os, tier)
└── tasks/
    ├── main.yaml        # lifecycle router — imports the five files below by tag
    ├── bootstrap.yaml   # bring the tool into existence on a fresh machine
    ├── prerequisites.yaml
    ├── upgrade.yaml
    ├── install.yaml
    └── remove.yaml
```

App-tier topics usually leave `bootstrap`/`prerequisites`/`upgrade` as no-op
stubs — the package-manager tier covers them.

## Discovery, tiers, and OS gating

The parent playbook discovers topics dynamically: it finds every `topic.yml`,
reads its metadata, and orders execution by `topic_tier`:

| Tier              | Purpose                                        | Examples                    |
|-------------------|------------------------------------------------|-----------------------------|
| `pkg-manager`     | Foundational system installer                  | `apt`, `homebrew`, `docker` |
| `runtime-manager` | Manages a set of versioned tools/models        | `mise`, `ollama`            |
| `app`             | Normal application, no subordinate state       | everything else             |

Within a tier, declared providers run before consumers, with alphabetical
order breaking ties. Each topic declares the OS families
it supports via `topic_os` (`Darwin`, `Debian`); the parent playbook skips
topics that don't apply to the current host. This is how one capability can
have different providers per OS — e.g. `docker` is provided by `apps/docker`
(apt engine) on Linux and by `apps/rancher-desktop` (Homebrew cask) on macOS.

Dependencies between topics are expressed with `topic_provides` /
`topic_requires` and resolved by the parent playbook before install; see
[TOPICS.md](TOPICS.md#dependency-resolution).

## Lifecycle tags

`tasks/main.yaml` is a pure router that imports the five lifecycle files, each
tagged so a run can target a phase:

| Tag             | Runs                                                        |
|-----------------|-------------------------------------------------------------|
| `bootstrap`     | first-time setup of a system tool                           |
| `prerequisites` | core deps before topics install                             |
| `upgrade`       | refresh installed state                                     |
| `install`       | install the topic                                           |
| `provision`     | bootstrap + prerequisites + upgrade + install               |
| `remove`        | teardown — tagged `never`, runs **only** with `--tags remove`; committed-absent topics also converge through their `remove.yaml` on normal runs (DOT-242.2) |

The `never` tag on `remove` keeps the standalone guarantee: an explicit
single-topic invocation without `remove` never tears its topic down. A
parent `--tags remove` sweep is the only teardown that touches *every*
topic; convergence (DOT-242.2) additionally removes committed-absent
topics on normal parent runs — only those, never the rest. What changed
under DOT-242.2 is exactly that: a topic whose committed state (or
machine-local state) is `absent` runs its `remove.yaml` on normal parent
runs, so a removal survives updates without a manual sweep. The
standalone guarantee is unchanged: a single-topic run without
`--tags remove` never tears its own topic down. New topics inherit this
from `template_dir`.

## zsh runtime

`~/.zshrc` is a thin loader (deployed by chezmoi from a template). It sources
each topic's canonical shell fragments — `apps/<topic>/files/zsh/*.zsh` plus the
top-level `zsh/*.zsh` — exactly once, keeping `PATH`/`fpath` deduplicated. A
topic's runtime shell wiring lives in those fragments; its install/system state
lives in `tasks/`.

## See also

- [TOPICS.md](TOPICS.md) — the full per-topic contract
- [USAGE.md](USAGE.md) — day-to-day commands

## Machine-specific values are resolved, never written out

Anything that differs between machines or environments — home directory, username,
hostname, OS and architecture, the Homebrew prefix, XDG directories, per-machine
toggles — is resolved **on the target at deploy time by the layer that owns the
file**, never pasted in as a literal from whichever machine happened to author it.

Resolve it at the highest layer that already knows the value:

1. **The consuming tool**, where it expands paths itself — `~` in a shell script, or
   in an opencode permission pattern. Nothing to render and nothing to drift.
1. **chezmoi**, for anything it deploys: `{{ .chezmoi.homeDir }}`, `.chezmoi.os`,
   `.chezmoi.arch`, `.chezmoi.username`, `.chezmoi.hostname`. The file becomes
   `*.tmpl`; the target path is unaffected.
1. **Ansible**, for values only a provisioning run can discover or must persist —
   the resolved brew prefix, a fact gathered from the machine, a path written into
   state another run reads back.

Reach for a lower layer only when the one above genuinely cannot supply the value.
Routing a value Ansible discovers through a chezmoi template, or a value chezmoi
knows through an Ansible task, adds a moving part and a second place to be wrong.

**Why this is a rule and not a preference: the failure is silent.** A hardcoded
`/home/bdavis` in an `external_directory` allow-list does not error — the rule
simply never matches, the surrounding deny stays in force, and the config looks
healthy while doing the opposite of what it says. That exact bug sat in
`dot_config/opencode/` until 2026-09-14. A machine-specific literal that has not
broken yet is one whose machine has not differed yet — `dot_zshrc.tmpl` still
carries several, correct only because one box's username happens to match.

So: when a value **must** be baked in, the check that it resolved belongs next to
it. A rule that cannot match is indistinguishable from a rule that is merely
strict, and neither the tool nor the deploy reports the difference.
