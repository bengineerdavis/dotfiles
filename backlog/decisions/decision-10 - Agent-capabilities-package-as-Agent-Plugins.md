---
id: decision-10
title: Agent capabilities package as Agent Plugins
date: 2026-12-27 16:24
status: proposed
---

## Context

Fleet-wide agent capabilities need a distribution shape that survives agent-client diversity. DOT-504's fallback-querying capability was the first to face the choice: skill, runtime plugin, MCP server, or a packaging standard. Probed 2026-12-26/27: opencode reads skills from `~/.agents/skills` (a compatibility discovery scope) but does not natively load the agent-plugins.org `plugin.json` format (opencode is not among the standard's TSC implementers); the standard (plugin.json + skills/ + optional hooks.json/mcp.json; TSC: Amazon, Cursor, Microsoft, OpenAI, Vercel) packages Agent Skills portably across clients and is openly specified.

## Decision

Agent capabilities that are meant to travel — usable from more than one agent client, and publishable beyond the author's fleet — package as **Agent Plugins** (agent-plugins.org): `plugin.json` + `skills/<name>/` in the Agent Skills format, with `hooks.json` and `mcp.json` added only when a component genuinely needs them. Distribution rides the discovery paths clients already read (dotagents → `~/.agents/skills`) until a client ships a native loader; the package becomes fully native then, without redesign. Capabilities that are single-client and conversation-shaped stay as plain skills; daemons stay as MCP servers where a daemon is load-bearing.

## Consequences

- DOT-504 (fallback-querying) is the first capability built to this shape; its per-context records are runtime state, not plugin content — the plugin ships the sample.
- `hooks.json` enforcement (e.g., evidence-deposit hooks) activates when a client supports the hook events; the skill works without it.
- Refinement of a packaged capability happens in the package (skills + data records), keeping the one-surface boundary intact.

## Consequences
