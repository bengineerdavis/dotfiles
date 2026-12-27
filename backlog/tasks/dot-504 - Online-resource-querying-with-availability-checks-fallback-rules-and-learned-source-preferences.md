---
id: DOT-504
title: Online-resource querying with availability checks, fallback rules, and learned
  source preferences
status: To Do
created_date: 2026-12-27 00:41
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Measured 2026-12-26 (the galaxy outage): `galaxy.ansible.com` returned 503 and blocked every push from every machine for hours; the recovery was improvised live by the session — alternative sources found by probing (collection tags on GitHub), judgment calls made inline (`--no-deps`, the galaxy-independent-vs-offline tradeoff), and the alternatives were presented only when the maintainer asked. The same pattern recurs for any third-party resource an agent queries: docs sites, package indexes, APIs. The capability this task specifies mechanizes that recovery so work proceeds without the primary source and the human decides from evidence, not from scratch.

Ship (destination per the build-refusal ladder: the mechanism lands in `ai-prompt-library` as a skill; this repo's role is requirements plus the worked example — hoist to the agentic template's L2 per decision-5/CCC-23 when a second tool needs it):

- The query flow: availability check on the primary source → ranked fallbacks with a trust-tier rule — equivalent-authority sources (the upstream's canonical alternates: source repo, vendor docs, official mirrors) auto-fallback; sources that change what an answer means (untrusted mirrors, cached copies) stay ask-tier — then a human ask only when no fallback rule resolves.
- The batched-ask contract, integrated with the interactive-questioning skill's one-question discipline: when multiple queries fail their fallback rules, ONE ask presents them together, each with the alternatives already probed and the evidence gathered (status codes, what each option contains), so the human chooses from a menu rather than starting cold. This session's grilling rounds (questions + options + recommendations) are the proven UX shape.
- Learned source preferences by context: a per-context record of preferred and alternative sources that accumulates — per-session minimum, per-project target — following the repo's sample-plus-gitignored-file idiom (the `.agent-budget.toml` / `.environment.toml` pattern: committed sample, real file never committed where personal, fail-closed ask when missing). Increments land as backlog tasks or record edits, not just session memory, so preferences survive sessions and are reviewable.
- The DOT-503 case documented as the skill's worked example: galaxy 503 → github-tags fallback → the `--no-deps` and offline tradeoffs recorded → DOT-503/DOT-504 queued — the full loop the mechanism turns into standing behavior.
- An extensibility-first design: fallback logic expressed as **data-shaped rules** (per-source records: availability probe, ranked alternatives with trust tier, evidence expectations), not hardcoded branches — so new scenarios and edge cases are added by editing records, and sophistication (retries, backoff, staleness checks, mirror ranking) refines incrementally without re-architecture.
- The whole capability packaged as **an Agent Plugin** (agent-plugins.org, the vendor-neutral standard): `plugin.json` + `skills/fallback-querying/` in the Agent Skills format — `SKILL.md` carrying the flow, tiers, and tour script; `scripts/` carrying the stdlib helper (probe, evidence-record validator, record writer); `references/` carrying the source-record and evidence-record schemas; `examples/` carrying the worked galaxy fixture. `hooks.json` reserved for later enforcement (evidence-deposit hooks); no `mcp.json` — no daemon. One callable surface: query in → validated answer with evidence record, or batched ask out; everything else internal.

Constraints:

- The ask tier's philosophy binds: a fallback that changes what an answer *means* is not an automatic substitute; the trust-tier rule is the mechanism's core, not a decoration.
- Interactive-questioning discipline governs the human ask: decision-changing questions only, batched, options pre-checked, no recommended-answer rubber stamps.
- The skill is authored where skills live (ai-prompt-library's authoring flow); nothing is built in this repo. The package is built to the Agent Plugins standard (agent-plugins.org, probed 2026-12-26: plugin.json + skills/ + optional hooks.json/mcp.json; skills carry scripts per the Agent Skills spec) so it is portable across agent clients and publishable beyond the fleet. Distribution rides the paths clients already read: opencode's skill docs (fetched 2026-12-26) list `~/.agents/skills` as a compatibility discovery scope, so a dotagents install makes the skill callable (`@fallback-querying`) today; native `plugin.json` loading is not in opencode yet (its docs cover only its own runtime-plugin and skill systems, and opencode is not among the standard's TSC implementers) — the package goes fully native when a client ships the loader, and `hooks.json` enforcement activates then.
- Evidence rules carry: a source's availability and content claims cite the probe that produced them.
- The design work runs the three-method sequence the maintainer authorized 2026-12-26: **review-best-practices** research first (what exists for retry/fallback/health-check/source-preference patterns, ranked with rejections recorded), then **adhd** divergent ideation over the research (scenarios and edge cases beyond the galaxy shape: rate limits, auth-gated sources, stale caches, mirrors with drift), then **grilling** rounds with the docs at hand to settle the design tree — each skill's output feeds the next, and the settled design is what the ai-prompt-library authoring implements.

Decision record: maintainer directed 2026-12-26 ("Add a task we can eventually contribute to my agentic layer...") after the galaxy outage demonstrated the pattern manually end to end.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The query flow exists with the trust-tier rule: availability check → equivalent-authority auto-fallback → ask-tier sources prompt → batched human ask only when no rule resolves
- [ ] #2 The batched ask presents every failed query with its pre-checked alternatives and probe evidence in one interaction, matching the interactive-questioning contract
- [ ] #3 Source preferences persist by context (session minimum, project target) using the sample-plus-gitignored-file idiom, and increments land as backlog tasks or record edits
- [ ] #4 The DOT-503 galaxy case is documented as the worked example with its tradeoff record referenced
- [ ] #5 Fallback logic is expressed as data-shaped per-source records (availability probe, ranked alternatives with trust tiers, evidence expectations) so a new representative source or edge case requires only record edits, not hardcoded branches
- [ ] #6 The complete query flow is reachable through one skill entry point that is the only surface other skills and workflows reference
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
