# DOT-504 design synthesis — fallback-aware online querying

Written 2026-12-26 from leg 1 (review-best-practices research: committed as `backlog/docs/dot504-fallback-sources-research.md`; drafted in scratch 2026-12-26), 25 verified findings and leg 2 (adhd ideation: 30 ideas, 5 isolated frames, 3 deepened). This doc is the grilling input; the settled design lands in DOT-504's record and the ai-prompt-library authoring.

## Requirement (anchor)

One agent-invocable skill: availability check on the primary source → ranked fallbacks under a trust-tier rule (equivalent-authority auto; meaning-changing asks) → one batched human ask presenting every failed query with pre-checked alternatives and probe evidence → learned per-context source preferences incrementing via backlog tasks. Fallback logic is data-shaped (per-source records); sophistication refines incrementally. Worked example: the galaxy.ansible.com 503 that blocked every push; recovery = github-tag installs + `--no-deps` + recorded tradeoffs (DOT-503).

## Settled by the maintainer during ideation (2026-12-26)

**The success metric is quality-conditioned.** "Asks prevented" alone is Goodhart-able (optimizing it teaches the agent to stop asking — silence). The measure is the **pair**: asks prevented × quality misses, never either alone. Mechanism:
- Credit for an ask prevented accrues only when the served answer's evidence record validates (identity + equivalence). Declared deviations = partial credit (they flagged themselves).
- **Downstream correction is the quality signal**: a human correction or a downstream failure traceable to the served source puts negative evidence on the record — weight decays, the source re-enters the ask pool, and the skill asks *more* (thermostat, not ratchet).
- Quality expectations are themselves data-shaped per-context records (pinned, reviewable, incrementable like source preferences).

## Research findings the design leans on

- **Trust tier has four independent precedents**: pip's "any source acceptable" + dependency-confusion warning; cargo's explicit not-a-security-mechanism line; apt's mirror fallback scoped to mirrors vouched by the same signed Release files (equivalent-authority auto-fallback, in production); agent tools' silent vendor→local swaps as the reject case.
- **Ranked fallbacks as data**: apt mirrorlist, cargo `[source.*]`, mono-agent's ordered provider chains, OpenAlex's `locations`/`best_oa_location` (per-source provenance — live-verified; `locations` is unranked, so the skill defines its own ordering — corrected per roborev 1521).
- **Batched ask**: Renovate's Dependency Dashboard (one issue, per-item context, checkbox approval, stateful until resolved).
- **Measured corrections**: Cloudflare 503 is ambiguous (origin-down is the 52x family — per-provider mapping belongs in data); Wayback's availability API itself timed out probing galaxy (fallback sources need probing); Google cache dead since 2024; Crawl-delay is not in RFC 9309.
- **Gaps (genuinely novel here)**: semantic trust-tiering over arbitrary sources; TTL/decay semantics for learned trust; the evidence-carrying batched ask.

## Ideation: three deepened branches (the design's load-bearing layers)

### 1. Learning writes back (ask → record → preference loop)
Batched ask → structured rulings → append-only records (route, provenance, weight seed, last-hit) → identical payload lands as a backlog task → stigmergy: every fetch deposits an evidence row, ranking = hit-count × recency, no curation step. Refusals prune future asks (same schema, "never route X"). Scope promotion is gated: session-scoped rulings persist silently; project-wide or cross-machine ones re-ask once. Read-side fails closed — a corrupt record re-enters the ask pool.
**Load-bearing risk:** the loop becomes an unreviewed second config authority. Mitigation: the committed sample is the single authority; the real file is a cache that re-asks on contradiction; validation-on-read fails closed.
**First step:** record schema + `record_ruling()` writer + pytest proving the loop properties (resolve→persist→restart-resolves→relent-on-corruption→refusal-suppresses).

### 2. Infrastructure independence (failure-correlation groups)
Records carry `groups: [cloudflare, github-com, pypi-ecosystem, region]` — probe headers propose (cf-ray, x-served-by), human confirms. Selectors rank out-of-group first; correlated alternates are documented last resort, not false rescue. Composes orthogonally with the trust tier: authority = may I trust it; independence = will it be up when the primary isn't; auto-fallback requires both. Failure-class modulation: shared-CDN after origin-down (Cloudflare 52x) is a soft penalty, after edge-down near-disqualifying.
**Load-bearing risk:** annotation rot — wrong group data silently recreates the failure the design prevents. Backstop: empirical co-failure history corrects declared groups (declared proposes, measured corrects).
**First step:** optional `groups: []` field + a selector unit test pinning out-of-group-first ranking, seeded with the galaxy→github pair. Plus the decorative-redundancy lint: any alternatives list whose members all share the primary's groups scores zero real redundancy.

### 3. Evidence discipline (the audit spine)
One versioned evidence record per fallback decision — probe (observed_at + ttl), identity (checksum/content-type/schema vs pinned expectation), equivalence (match/deviation verdict), bypassed (each skipped resolver decision, flagged meaning-changing or not). Fail-closed validator: absent field = unauthorized; no "n/a" escape. Cheap by reusing probe byproducts (checksum what you already fetched). Tier routing becomes a pure predicate over the record: all-valid + match = auto; declared meaning-changing deviation = ask; invalid/expired = refuse.
**Load-bearing risk:** expectation provenance — an expectation constructed during the incident proves nothing. Mitigation is structural: pinned expectations live in a committed plan artifact; the record cites the pin.
**First step:** `evidence-record@1` JSON Schema + fail-closed validator + the worked `--no-deps` example as fixture one.

## Traps flagged (excluded or constrained)

- **Silence-routed defaults** (deadline + self-action on asks): an agent auto-routing on human silence decides for the human — violates the ask tier. The thermostat metric above constrains it; any default must be a recorded, reviewable policy, never improvised per-incident.
- **Standing-scheduler sweeps**: a scheduled milk-run probe daemon is the repo's rejected second-daemon pattern + cadence egress. Reframed: probes are opportunistic (fired when a record is touched or a query needs it), never scheduled.
- **Emergent trust without scope annotations**: reinforcement ranking (ant-colony) risks one lucky untrusted success becoming permanent. Constrained by the scope-annotation rule: preferences carry provenance and scope, never silently flattened to global.

## Open questions for the grilling rounds

1. Where do quality expectations live — per-query-class records in the same registry (pinned plan artifacts), global defaults, or hybrid?
2. Negative-evidence semantics: weight decay + re-enter ask pool (thermostat) vs immediate refusal entry vs human adjudication first?
3. Batched-ask mechanics: dead-letter-queue-then-drain vs tandem-run-then-trail; and the never-ask-on-first-failure pending set (how long does it wait, and what runs while waiting?).
4. Independence groups' seeding: probe-header auto-annotation with human confirmation — confirm the confirm-requirement.
5. Destination and shape: ai-prompt-library skill (single entry point) — confirm the plugin-workflow boundary (what the one skill exposes vs what stays internal data).
6. The metric's reporting surface: where does the (asks-prevented, quality-misses) pair live so it is auditable but not gamed?
