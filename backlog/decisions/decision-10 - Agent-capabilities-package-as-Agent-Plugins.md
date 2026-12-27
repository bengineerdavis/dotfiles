---
id: decision-10
title: Agent capabilities package as Agent Plugins
date: 2026-12-27 16:24
status: accepted
---

## Context

Fleet-wide agent capabilities need a distribution shape that survives agent-client diversity. DOT-504's fallback-querying capability was the first to face the choice: skill, runtime plugin, MCP server, or a packaging standard. Probed 2026-12-26/27: opencode reads skills from `~/.agents/skills` (a compatibility discovery scope) but does not natively load the agent-plugins.org `plugin.json` format (opencode is not among the standard's TSC implementers); the standard (plugin.json + skills/ + optional hooks.json/mcp.json; TSC: Amazon, Cursor, Microsoft, OpenAI, Vercel) packages Agent Skills portably across clients and is openly specified.

## Decision

Agent capabilities that are meant to travel — usable from more than one agent client, and publishable beyond the author's fleet — package as **Agent Plugins** (agent-plugins.org): `plugin.json` + `skills/<name>/` in the Agent Skills format, with `hooks.json` and `mcp.json` added only when a component genuinely needs them. Distribution rides the discovery paths clients already read. Measured on this fleet (dotagents 3.4.0, plugin-first): a root-`plugin.json` bundle installs under `~/.agents/plugins/<name>` and its OpenCode skills link into `~/.config/opencode/skills`; `~/.agents/skills` is the plain-skill store. Until a client ships a native `plugin.json` loader, the package becomes fully native then, without redesign. Capabilities that are single-client and conversation-shaped stay as plain skills; daemons stay as MCP servers where a daemon is load-bearing.

**Installers resolve what the standard leaves open (amended 2026-12-27).** The Agent Plugins standard deliberately leaves install sources, update UX, and per-client adaptation to clients — the cross-client incompatibility it exists to reduce. An **intermediary agentic package manager** — one that installs agentic primitives across harnesses and handles each agent's peculiarities (formats, discovery paths, versioning) — is the resolver for that gap, **but only for agents and tools that do not support the standard directly**: where a client loads `plugin.json` natively, that is the primary path and the intermediary is unnecessary. Whichever intermediary the fleet adopts should be **one tool that guarantees the agentic dependencies are present on a machine, treated the way a project treats its dependencies**: declared in a manifest, pinned by a lockfile, and installed reproducibly — presence guaranteed by the tool, not remembered by the operator. These are examples, not an exhaustive list: **dotagents**, the fleet's own installer (measured on 3.4.0, plugin-first: root-`plugin.json` bundles under `~/.agents/plugins/<name>` with OpenCode skill links into `~/.config/opencode/skills`; `~/.agents/skills` stays the plain-skill store), and **APM**, Microsoft's open Agent Package Manager (github.com/microsoft/apm, docs probed 2026-12-27) — a manifest-plus-lockfile dependency manager (`apm.yml` / `apm.lock.yaml`, SHA-256 content hashes, byte-identical installs) that targets OpenCode alongside Copilot, Claude Code, Codex, Cursor and others, installs the Agent Plugin format natively where a harness supports it, and supplies the versioning and update mechanism (semver ranges, tag pinning, lockfile replay) that plain skill copies lack. Any intermediary meeting that shape qualifies; fleet adoption of a specific one is a separate step, and this decision records the category as the resolver for cross-client distribution and updates when that step is taken.

## Consequences

- DOT-504 (fallback-querying) is the first capability built to this shape; its per-context records are runtime state, not plugin content — the plugin ships the sample.
- `hooks.json` enforcement (e.g., evidence-deposit hooks) activates when a client supports the hook events; the skill works without it.
- Refinement of a packaged capability happens in the package (skills + data records), keeping the one-surface boundary intact.
