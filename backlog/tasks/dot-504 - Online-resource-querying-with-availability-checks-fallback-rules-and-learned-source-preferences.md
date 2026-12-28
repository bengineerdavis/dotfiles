---
id: DOT-504
title: Online-resource querying with availability checks, fallback rules, and learned
  source preferences
status: To Do
created_date: 2026-12-27 00:41
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Measured 2026-12-26 (the galaxy outage): `galaxy.ansible.com` returned 503 and blocked every push from every machine for hours; the recovery was improvised live — alternative sources found by probing, judgment calls made inline, and the alternatives presented only when the maintainer asked. DOT-504 mechanizes that recovery. The design was settled through the authorized three-method sequence (review-best-practices research, adhd ideation over it, grilling rounds with the maintainer — four rounds plus plain-English confirmations; the full trail is the committed research corpus under backlog/docs/).

Ship (destination per the build-refusal ladder: authored in `ai-prompt-library`, packaged as an Agent Plugin):

- **One Agent Plugin package** (agent-plugins.org): `plugin.json` + `skills/fallback-querying/` in the Agent Skills format — `SKILL.md` carrying the flow, trust tiers, and tandem-tour script; `scripts/` carrying the stdlib helper (probe, evidence-record validator, record writer); `references/` carrying the source-record, quality-expectation, and evidence-record schemas; `examples/` carrying the worked galaxy fixture. `hooks.json` reserved for later enforcement — activation requires explicit portable-hooks support for the specific events the evidence-deposit design uses, not merely manifest loading (Agent Plugins 1.1.0 permits skills-only loaders that ignore hooks; roborev 1511); no `mcp.json`. One callable surface: query in → validated answer with evidence record, or batched ask out; everything else internal. Callable from opencode today: dotagents 3.4.0's plugin-first install projects a root-`plugin.json` bundle to `~/.agents/plugins/<name>` and links its skills into `~/.config/opencode/skills` (the repo's dotagents README records this) — verify `@fallback-querying` there at implementation time; fully native when a client ships the loader (roborev 1511).
- **The flow:** probe the primary with payload-identity validation (a 200 error page is not "available") → trust tier (equivalent-authority auto-fallback; meaning-changing asks) with independence groups (failure-correlation groups seeded by probe-header proposals with one-time human confirmation; failure-class modulation — a Cloudflare 52x is origin-down and softens the shared-CDN penalty; a decorative-redundancy lint flags alternatives lists built to fail together) → failed queries enter the session's failed-query log (append-only, ticket-simple, no wall-clock deadline; probes continue while it waits) → when rules exhaust, one tandem tour of every dead end → rulings write back as source records plus a backlog task, so each question is paid once.
- **The learning loop:** append-only source records (route, provenance, weight seed, last-hit); evidence deposits as fetch byproducts (stigmergy — recording is never a workflow step); reinforcement ranking (hits × recency, no election); refusals prune future asks; scope promotion gated (session-scoped rulings persist silently; project-wide or cross-machine re-ask once); read-side fails closed (a corrupt record re-enters the ask pool).
- **The thermostat metric:** (asks-prevented, quality-misses) living in the evidence records, surfaced on demand — credit for an ask prevented accrues only when the served answer's record validates; a downstream correction or traceable failure puts negative evidence on the record, decaying weight and re-entering the source into the ask pool, so the skill asks more when quality drops and fewer as records prove out. Quality expectations are per-query-class records in the same registry, pinned as committed plan artifacts, staleness priced per source class.
- **The audit machinery:** a cost ledger recording only directly observable measures (requests, wall-clock, bytes; tokens where APIs report them) with self-stated accuracy limits and a stop-and-join-the-ask escape rule once real data prices the budgets; a bounded backward walk over the evidence-record chain for root records — stopping at the first record whose recorded justification no longer explains the outcome, with misattribution counted as a first-class outcome.
- **Retro readability as an explicit requirement:** the evidence corpus is structured, cumulative, and task-referencing; a retro follow-up session draws its conclusions from the records directly — what is not recorded is not retro-able.
- **The worked example:** the galaxy 503 case (DOT-503) is fixture one — the skill's docs and examples carry it with its tradeoff record.

Constraints:

- The ask tier's philosophy binds: a fallback that changes what an answer *means* is not an automatic substitute; the trust-tier rule is the mechanism's core, not a decoration.
- Interactive-questioning discipline governs the human ask: decision-changing questions only, batched, options pre-checked, no recommended-answer rubber stamps.
- Authored in `ai-prompt-library` per its authoring flow (skillet: interactive spec, rendered SKILL.md, evals); nothing is built in this repo. The package targets the Agent Plugins standard (agent-plugins.org, probed 2026-12-26) so it is portable across agent clients and publishable beyond the fleet.
- Excluded traps: silence-routed defaults (an agent deciding on human silence), standing-scheduler sweeps (probes are opportunistic, never scheduled), emergent trust without scope annotations (preferences carry provenance and scope, never silently flattened).
- Evidence rules carry: a source's availability and content claims cite the probe that produced them.

Decision record: maintainer directed 2026-12-26; the design was settled through grilling rounds the same day — quality-conditioned thermostat metric (maintainer), session-log simplification of the dead-letter bin (maintainer), backtracking adopted with the field's bounded-walk pattern (research + maintainer), record-only cost posture (maintainer), Agent Plugin packaging (maintainer), one-surface boundary, propose-and-confirm group seeding, and observable-only cost measures all confirmed; shared understanding confirmed before landing.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 One Agent Plugin package (agent-plugins.org shape) implementing the one-surface flow — probe with identity checks, trust tier with independence ranking, the session failed-query log, the tandem tour, and the write-back trail — callable from opencode via the compatibility scopes
- [ ] #2 Data-shaped records with fail-closed read-side: source records (route, tier, groups, weight, last-hit, **provenance, scope** — a session-scoped ruling never becomes project-wide or cross-machine without the gated re-ask), quality-expectation records (per query class, pinned plan artifacts), and refusal records (roborev 1521)
- [ ] #3 The thermostat metric lives in the evidence records — credit only on validated answers, downstream corrections decaying weight and re-entering sources into the ask pool — and is reconstructible from the records alone
- [ ] #3b The loop properties are proven: scoped persistence (session → project promotion re-asks), committed-sample authority (the gitignored real file is a cache that re-asks on contradiction with the committed sample), and missing/contradiction fail-closed behavior (a corrupt record re-enters the ask pool) — the pytest suite from the design's first step asserts each, with the mutation that flips it (roborev 1521)
- [ ] #4 The audit machinery: the observable-measures cost ledger with its stated accuracy limits and the bounded backward walk, each with the schema and validator the test fixtures exercise
- [ ] #5 Retro readability: the corpus is structured, cumulative, and task-referencing — a retro session reconstructs conclusions without session memory
- [ ] #6 Completion requires a valid Agent Plugin package — root `plugin.json`, `skills/fallback-querying/SKILL.md`, and the single query entry point (hooks.json deferred, mcp.json absent, as intended) — with the worked galaxy example as fixture one, mutation evidence per the house rule, authored through ai-prompt-library's flow (roborev 1510)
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
