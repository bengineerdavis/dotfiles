---
id: decision-9
title: Each topic owns its chezmoi paths; contributions reach a host only through its extension point
date: 2026-12-17 18:00
status: accepted
---

## Context

Decision-8 settled how a topic removes itself: it reverses every artifact it
created, consumers keep working, and failures surface. It is the base for
this record. Decision-8 does not say who owns a deployed path, how chezmoi
learns that a topic was disabled, or in what order topics that extend each
other are installed and removed.

On 2026-12-15 `update.sh full` failed in `apps/loreai/tasks/prompts.yaml:239`:
`Destination ~/.config/loreai/env.zsh does not exist`. loreai had been removed
and disabled. Two causes:

- A tag mismatch inside the topic. The task that writes `env.zsh` runs under
  `install`/`provision`; the `lineinfile` at line 239 also runs under
  `upgrade`. After `remove` deleted the file, an upgrade run edited a file that
  no longer existed.
- The deployed `~/dotfiles` predated `topic-state` (`7bcc9195`, 2026-12-11), so
  the disabled state in `~/.local/state/dotfiles/topics.json` was never read.

The incident exposed an undeclared link: loreai extends opencode (routes and a
plugin in `opencode.jsonc`, via `apps/loreai/contribs/opencode.config.json`).
`topic_requires`/`topic_provides` only model "needs a package manager".
Within a tier the playbook puts providers before consumers and breaks ties
alphabetically; loreai declares no edge to opencode, so the two come out in
the right removal order by luck.

Settled by a `/grill-with-docs` interview on 2026-12-15/17 (Q1–Q12), then a
roborev design review of `e5236157` whose findings were settled with the
author the same day (Q13–Q20).

## Decision

**One owning topic per path.** Every deployed path belongs to at most one
topic. An extending topic writes into a host topic's files only through the
host's extension point, `apps/<extender>/contribs/<host>.*`. A host never names
its extenders (the rule `09c8de8c` applied to the opencode template). When an
extending topic is removed, it may remove its own contributions inside the
host's paths, as decision-8 requires. It never touches the host's other files.

**Ownership is declared.** `topic.yml` gains `topic_chezmoi:`, listing every
target path the topic owns, templates included. Each entry is tagged with an
ownership type:

| Type        | chezmoi form            | Who edits what                                           |
| ----------- | ----------------------- | -------------------------------------------------------- |
| rendered    | regular file or `.tmpl` | apply overwrites human edits; fold edits into the source |
| seeded      | `create_`               | the human owns it after the first write                  |
| patched     | `modify_`               | apply re-sets only the topic's keys                      |
| human-owned | `.chezmoiignore`        | the topic prints the change a human should make          |

Paths no topic lists belong to no topic and are never removed by this
mechanism.

Only rendered files are removed when their topic is disabled. A seeded file
stays: the run prints its path and the command to delete it. A patched file
stays: the run prints the keys the topic owned. The declaration test fails if
a seeded or patched path appears in `.chezmoiremove`. No `create_` or
`modify_` file exists in `home/` today (checked 2026-12-17); automatic cleanup
for either type is designed when a real case needs it.

**chezmoi removes a disabled topic's files; Ansible never deletes a file
chezmoi deployed.** A whole-file template renders empty when its topic is
disabled (chezmoi's documented pattern: an empty render removes the target).
Files that are not templates are listed by a `.chezmoiremove` template that
reads every `topic.yml` and the topic state. Both read one shared partial,
`.chezmoitemplates/topic-state`, which replaces the inline logic in
`dot_config/opencode/opencode.jsonc.tmpl:45-73` (the contribution loop that
reads it starts at line 84). Topics never edit
`.chezmoiignore` or templates at run time: the source is shared, so a run-time
edit would change every machine.

**A state change converges immediately, scoped.** After `run-role.sh` changes
topic state (`install`, `enable`, `provision`, `remove`, `disable`, bare), it
runs `chezmoi apply --parent-dirs` on the topic's `topic_chezmoi:` paths plus
the `topic_chezmoi:` paths of every host its `contribs/` feed. Guards:

- Refuse unless the chezmoi source checkout is on `main` (exit 2).
- Refuse when an agent runs it without holding the apply claim in an
  orchestration lease (exit 2). The author running it by hand needs no lease.
  This is the rule AGENTS.md § Applying is main-only already states.
- Print the `czd` diff for every path about to be applied, before applying.
- Check `chezmoi status <path>` first. A file changed since chezmoi last wrote
  it is skipped, its `czd` diff printed, and the command to finish printed
  (exit 3). A local edit is never lost silently.

The step order depends on the action:

- Remove-type (`remove`, `disable`): write state, run the playbook phase
  (extenders before hosts, while each host still works), then the scoped
  apply.
- Install-type (`install`, `enable`, `provision`, bare): write state, run the
  scoped apply, then the playbook phase, so the host's install sees every
  contribution in its rendered config.

`update.sh` shares the same apply step. The playbook converges
committed-absent topics through their `remove.yaml` (`playbook.yaml:315-339`)
and writes the names of the topics it removed to a file in the dotfiles state
directory. After the playbook, `update.sh` reads that file and runs the same
scoped apply, with the same guards, on those topics' paths. One apply step
serves both entry points, so every state change removes its files, including
the committed-`absent` path that started this incident. The playbook never
calls chezmoi itself (one concern per layer).

A refused apply (exit 2 or 3) never rolls back the recorded state and never
skips the playbook. On remove it reports after the playbook; on install it
reports, and the playbook still runs against the previous render. State is
written first for the reason `run-role.sh` already gives: a half-finished run
must not reinstall over a half-removed tree.

**The extends edge comes from `contribs/` file names.** The name is
`contribs/<host>.<extension-point>.<ext>`, for example
`contribs/opencode.config.json`. The host is the first dot-separated segment,
so topic names never contain a dot. The file declares that `<extender>`
extends `<host>`. Nothing new goes into `topic.yml`. The edge sets order only: it
never fails a run, so loreai still runs when opencode is absent.

**Extensions install last and remove first.** The `topic-resolution` role
orders topics from their edges, not by reversing the install list:

- Install and upgrade: tiers run pkg-manager → runtime-manager → app. Within a
  tier, providers before consumers and hosts before extenders.
- Remove: tiers run app → runtime-manager → pkg-manager, so homebrew goes
  last. Within a tier, extenders before hosts and consumers before providers.
  An extender's `remove.yaml` runs while the host still works, so any step
  that needs the host's binary can use it.
- A topic with no edges stays in its tier and keeps its alphabetical slot
  within that tier.

The playbook decides the order in one place and calls each topic's existing
phase file (`include_role` with `tasks_from`). Topics never call each other.
Edge cases specific to one topic stay in that topic's own phase file, behind a
`block`/`rescue` where needed. No topic gains new files for ordering.

**Who deletes a file depends on who wrote it.** chezmoi removes only files it
deployed. The topic's Ansible `remove.yaml` removes what the program itself
wrote, which chezmoi never tracked. Files one topic's tooling wrote into
another topic's directory are removed by the topic whose tooling wrote them.
`topic_chezmoi:` lists files, never directories. For opencode:

| Path                                                       | Written by   | Removed by                          |
| ---------------------------------------------------------- | ------------ | ----------------------------------- |
| `~/.config/opencode/opencode.jsonc`                        | chezmoi      | chezmoi (empty render)              |
| `~/.cache/opencode`, plugin loader, legacy `opencode.json` | opencode     | opencode's `remove.yaml`            |
| `~/.config/opencode/opencode.json.lore-backup` etc.        | `lore setup` | loreai's `remove.yaml` (decision-8) |

**The host cleans up what extenders put in its files; the extender re-checks.**
Removing opencode removes loreai's contributions with it: they live in
`opencode.jsonc` (empty render) and in opencode's plugin cache. loreai's next
run probes the opencode binary only (not
the config file) and skips its opencode steps when opencode is gone. Removing
opencode warns and leaves loreai installed.

**The host installs what its rendered config lists; nobody edits the rendered
file.** The opencode template and loreai's contribution render the `plugins`
key (plural, the key the v2 CLI writes). After the scoped apply, opencode's
`install` runs `opencode plugin add` for each listed plugin, only to download
the package. Removing a plugin is the render's job: the empty render or the
skipped contribution drops the line, and the extender deletes the downloaded
package. No topic runs `opencode plugin remove` against the rendered file.

Measured for DOT-447, 2026-12-17/18, opencode v2.5.1 on disposable Lima
Debian guests with no other opencode service:

- `plugin add` with the entry already under `plugins` prints "already
  configured", exits 0, and leaves the file byte-identical (checksum
  `293ae405` before and after). So the scoped apply sees no local edit.
- A plugin listed under `plugins` loads without `plugin add` only when its
  package is already downloaded (log: `loading plugin id=@loreai/opencode`).
  Listing alone triggers no download, so `plugin add` stays necessary on a
  fresh machine.
- v2's loader reads the singular `plugin` key too, but `plugin remove` ignores
  it and `plugin add` writes a separate `plugins` key beside it. Rendering
  `plugins` keeps the file and the CLI on one key.
- `plugin add` or `plugin remove` against an entry not already listed edits
  `opencode.jsonc` in place (comments survive).
- `opencode api get /api/plugin --standalone` returned an empty list in every
  case, even while the debug log showed the plugin loading. It is not evidence
  of load state; the service's `/api/plugin` was not probed.
- The loader rejected `@loreai/opencode` 0.40.0 ("Plugin must export a
  default definition"), the upstream defect recorded 2026-10-27.

**An extended service runs with any set of agents, including none.** loreai's
gateway does not depend on any agent. Finding zero supported agents is a loud
warning, never a failure; the run continues.

## Consequences

- `run-role.sh` and `update.sh` become a second `chezmoi apply` path besides
  the author's manual one. An agent is prompted for the script itself
  (`shell *` → ask, `opencode.jsonc` line 301), not separately for the apply
  inside it. The diff it prints and the lease it requires keep the two checks
  AGENTS.md § Applying is main-only exists for. That section and
  `docs/TOPICS.md` must name this path.
- A test can enforce the declarations: every listed template carries a
  topic-state guard, no path appears under two topics, and every
  `contribs/<host>.<extension-point>.<ext>` names a topic that exists.
- The ordering change touches `roles/topic-resolution` and `playbook.yaml`
  only. Today `--tags remove` runs tiers in install order
  (`playbook.yaml:262-302`), so homebrew is removed before the apps that need
  it; the edge-derived remove order fixes that too.
- A path in `.chezmoiignore` is never removed (chezmoi: ignore beats remove).
  A human-owned file cannot be cleaned up by its topic.
- chezmoi's JSONC functions failed on plain-string values in v2.75.0, and
  parsing then re-emitting JSONC drops comments. A patched JSONC target needs
  care; prefer rendered.
- The template and `apps/loreai/contribs/opencode.config.json` switch from
  `plugin` to `plugins`.
- loreai's `remove.yaml` stops running `opencode plugin remove`. Decision-8
  and PR #218 run it (PR #218 `remove.yaml:109`); against a rendered
  `plugins` entry it empties the list, so the scoped apply would see a local
  edit and exit 3 on every teardown. loreai still deletes the downloaded
  package and its own backups.
- The plugin package can live in two places. On the guest, `plugin add`
  installed it only under `~/.cache/opencode/npm/`. On this Mac
  (2026-12-17) it is also installed globally in mise's node prefix
  (`npm ls -g` lists `@loreai/opencode@0.40.0`), and no task in this repo
  installs it there; loreai's probe at `agents/opencode.yaml:44` reads only
  that global copy.

Rejected:

- **Keep the singular `plugin` key** — the loader reads it, but `plugin remove` ignores it and `plugin add` writes a second `plugins` key beside it,
  so the file and the CLI disagree about where plugins live.

- **Render the entry and never run `plugin add`** — nothing downloads the
  package, so the plugin never loads on a fresh machine.

- **Literal reversal of the install order for remove** — too blunt; within a
  tier it flips topics with no edges and surfaces ordering edge cases per
  topic. Only the tier order flips; edges decide within a tier.

- **Install tier order on remove** — homebrew would still go before the apps
  that need it.

- **Edges only, no tiers, on remove** — needs every app to declare homebrew in
  `topic_requires`, which AGENTS.md forbids for cross-platform topics.

- **`topic_extends:` in `topic.yml`** — a second place to keep in step with
  `contribs/`.

- **Alphabetical order for extenders** — breaks for any extender whose name
  sorts after its host.

- **Host first, extender skips what is gone** — loreai's plugin cleanup would
  always hit the no-binary path.

- **`block:` for reuse across files** — tested (ansible-core 2.22.1): a block
  cannot be called by name.

- **`.chezmoiignore` when disabled** — tested: the file stays on disk.

- **Symlink, contents written by Ansible** — two layers own one path; opencode
  may replace the link when it writes its own config (unverified).

- **`chezmoi forget`** — edits the shared source, so every machine loses the
  file.

- **Teardown hooks per extender** (`contribs/<host>.remove.yaml`) — unnecessary
  while no extender keeps host-specific state outside the host's paths.
  Revisit when one does.

- **Direct topic-to-topic calls** (`run-role.sh loreai` from opencode) — the
  host would name its extender, undoing `09c8de8c`.

- **Print the apply command instead of running it** — leaves the file behind
  until someone runs it. Prototyped the scoped apply instead (2026-12-16,
  chezmoi v2.75.0, throwaway source): first apply, disable-removes,
  re-enable, hand-edit skip (exit 3), off-main refusal (exit 2) all behaved
  as above.

- **Let chezmoi prompt on local edits** — tested: without a TTY it exits 1 on
  every non-interactive run.
