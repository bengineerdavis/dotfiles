# GLOSSARY.md

Project terminology — the words that mean something specific *here*. This is
not a CS dictionary: a general term (idempotent, hermetic, TOCTOU) gets
glossed inline where it is first used and stays out of this file. The binding
rule is in `spec.md` § Writing: a doc using a term defined here links to the
definition on first use.

One heading per term so the anchor is stable. Definitions are one or two
sentences and point at the doc of record rather than restating it.

## agentic dependency

A skill referenced for its method by a spec, doc, or `AGENTS.md`. The
reference makes the skill a project dependency: declared, installed and kept
current by the machine's skill manager, and skill-trust-checked. Doc of
record: `spec.md` § Dependencies.

## capability manifest

The declaration every subtask carries in the multi-agent coordination layer:
paths, refs, commands, egress, secrets, limits, runtime. Enforced in three
layers — declare, sandbox, gate. Doc of record: `TASKS.md` § Now #1 sub-item
(k).

## claim

A line in `TASKS.md` § Claimed saying a session holds a hot file or a global
resource. Not a lock — a stale claim is checked against `git log` and running
processes before it is removed.

## configuration trial

An agent-driven disposable candidate environment for a behavior-changing topic or chezmoi change, reviewed before any promotion to a live machine. Doc of record: `backlog/tasks/dot-283 - Define-the-configuration-trial-workflow-for-topics-and-machine-configurations.md`.

## consumer / provisioner

The two task classes for parallel agent work. Consumers run offline
(`UV_OFFLINE=1`, `--frozen`) and may run in parallel; provisioners touch the
network and are serialised. The path-intersection guard enforces the split.

## deployed tree / source tree

The deployed tree is what chezmoi manages on the machine — `~/bin`,
`~/dotfiles`, `~/.config`. The payload is the repository's `home/` directory,
which becomes the chezmoi source state. The wider checkout also contains
repository-only tooling, tests and docs that must never deploy.

They drift in both directions; `chezmoi status` is the check. A change
reaching the deployed tree cannot be undone by `git revert`. Doc of record:
`ROADMAP.md` § Move the deployed tree under `.chezmoiroot`.

## fan-out / wave

Fan-out is the orchestrator splitting a work item into parallel subtasks, each
in its own worktree. A wave is one round of that: the independent frontier
runs, merges serially, and the plan is re-derived before the next wave.

## frozen lease

A subtask's write envelope, expanded from `topic.yml` declarations and then
frozen to a literal path list plus metadata (commit hash, resolver version,
TTL). Enforcement reads the frozen artifact and never re-calls the resolver,
which closes the TOCTOU hole where a lease silently widens as others merge.

## handoff

The snapshot in `TASKS.md` § Where things stand: verified facts, settled
decisions, and the task list, written so a fresh session can resume without
the previous one's context. Deleted and rewritten, never appended.

## heavy work takes turns

Two heavy jobs — two test suites, two topic runs — take turns on one machine;
they never run at once. The general principle: when a recurring constraint has
a classic solution, the classic answer rides in the artifact's default behavior
rather than in a checklist anyone must remember, and a thing that builds other
things carries the constraint so everything it stamps inherits it. An existing
instance is [consumer / provisioner](#consumer--provisioner) — provisioners are
serialised. First mechanized instance: DOT-431 (pytest-busy). Doc of record:
`PRD.md` § What it is also for.

## hot file

A file listed in `docs/SESSIONS.md` § Cross-session hazards — recently touched by
more than one session. Editing one without a claim line is a Class C
incident.

## incident class

The severity taxonomy behind the trust ladder: Class A (disclosure or policy
bypass), Class B (corrupted evidence), Class C (process violation), Class D
(judgment). Defined in `AGENTS.md` § Incident classes.

## ledger

The durable record of agent trust: rungs per task class, promotion streaks,
incidents. Queued, not yet built — until it exists, a first-time agent starts
at rung 0 everywhere.

## merged-state suite

The test suite run on the tree *after* a merge, not on any branch. The only
check that catches semantic coupling between parallel work, and the reason
merges are serial with the suite after each.

## RECL

The working loop this repo runs on: Requirements, Execute, Check, Loop — a
REPL by analogy. The step that gets skipped is Requirements. Doc of record:
`AGENTS.md` § How work runs here.

## resolver

The Ansible role (`roles/topic-resolution`) that derives the topic dependency
maps — `provides_map_all`, `provides_map_run`, `requires_map` — from the
`topic_requires` / `topic_provides` declarations across the topic files.

## provisioning answer

A first-install choice a topic would otherwise prompt for, recorded instead so
the machine answers it once and every later run is unattended. Lives in the
provisioning-answers registry or, for a machine that cannot be committed, in a
machine-local overlay. Doc of record: `docs/LAYOUT.md` § Provisioning answers.

## shared answer

A `provisioning answer` in the registry's fleet tier
(`provisioning.shared.<topic>`): written once, inherited by every machine that
does not override it.

## machine answer

A `provisioning answer` in one machine's tier
(`machines.<ansible_hostname>.provisioning.<topic>` in the registry, or the
matching block of the machine-local overlay). Overrides the shared answer for
that machine only; a machine answer that diverges is reported on every run.

## rung

A level on the trust ladder (0–4), held per task class, never globally. What
an agent may do unsupervised: propose, branch-and-PR, self-merge docs/tests,
self-merge code in a blast radius, work unattended. Doc of record: `AGENTS.md`
§ Trust ladder.

## skill-trust

The vetting a skill passes before this project depends on it — licence,
provenance, behaviour. Lives in `tools/skill-trust/`.

## agent extension

One coding agent's integration inside a topic: the env fragment, config key,
or plugin package the topic writes for that agent. Each extension has an
install test and an undo/removal test. Doc of record: `docs/TOPICS.md` § Use
and edge-case test classes.

## owned state

Reproducible state a topic creates through its lifecycle — files, config
keys, services, plugin registrations, package caches — that its `remove.yaml`
reverses. Not preserved data. Doc of record: `spec.md` § Behavior: Topics —
removal leaves consumers working.

## preserved data

Expensive state a topic keeps through removal (for example LoreAI's memory
database and `.lore` metadata), printed loudly with the command to purge it.
Excluded from "artifacts" when removal is checked. Doc of record:
`docs/TOPICS.md` § CRUD ownership invariant.

## topic state

The combined enablement state for a topic: committed intent in
`dotfiles/machines.yml` (`topics.state`) merged with the machine-local
override file, where the local file wins on disagreement. `latest` runs the
topic; `absent` skips it and converges its removal. Doc of record:
`docs/TOPICS.md` § Per-machine topic enablement.

## topic

The unit of machine configuration: a directory under `home/dotfiles/apps/` carrying a
`topic.yml`, Ansible tasks, and chezmoi-managed files, with one concern per
layer. Doc of record: `docs/TOPICS.md`.

## owning topic

The one topic a deployed path belongs to. It renders, installs and removes that
path; no other topic touches it. Paths no topic lists have no owning topic.
Doc of record: `backlog/decisions/decision-9`.

## extension point

The only route by which one topic adds to another topic's files:
`apps/<extender>/contribs/<host>.*`, merged by the host's template. The host
never names its extenders. Doc of record: `backlog/decisions/decision-9`.

## extends edge

The ordering link from an extending topic to its host, read from the
`contribs/<host>.*` file names. Hosts install first and are removed last. The
edge sets order only and never fails a run. Doc of record:
`backlog/decisions/decision-9`.

## topic_chezmoi

The `topic.yml` list of every chezmoi target path a topic owns, each tagged
rendered, seeded, patched or human-owned. Removal guards and the scoped apply
read it. Doc of record: `backlog/decisions/decision-9`.

## worktree

A git worktree under `.worktrees/`, one per agent session, giving that
session its own index — the structural fix for mixed commits on the shared
index. Naming and lifecycle: `docs/WORKTREES.md`.
