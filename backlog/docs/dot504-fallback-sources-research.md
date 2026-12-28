# Research: DOT-504 — online-resource querying with availability checks, fallback rules, learned source preferences

Date: 2026-12-26. Method: review-best-practices (search → verify → rank → record rejections).
Status: drafted as scratch 2026-12-26; committed durably 2026-12-27 under backlog/docs/ (roborev 1521/1539). Feeds the adhd
divergent pass and then the grilling rounds, per DOT-504's three-method sequence.

## The requirement, in one sentence

An agent-invocable single-skill workflow that (1) probes a primary online source's
availability before relying on it, (2) auto-falls back through ranked alternatives
under a trust-tier rule — equivalent-authority sources auto-fallback, meaning-changing
sources (untrusted mirrors, caches) stay ask-tier — (3) makes ONE batched, evidence-carrying
human ask when no fallback rule resolves, and (4) accumulates learned per-context source
preferences (session → project) via backlog tasks, with all fallback logic held as
data-shaped per-source records.

**The disqualifying capability** (what most candidates lack): semantic trust-tiering of
sources plus a batched human ask. Retry libraries, CDN failover, and provider-fallback
chains all stop short of one or both.

**Send-it-back check:** the search did not surface anything already in place that
satisfies the requirement, and nothing found contradicts its framing. The nearest prior
art (agent web-tool fallback chains) operates at the wrong level: it picks which search
*provider* to call, not which *source* is authoritative. The requirement stands.

---

## Findings, ranked by axis

Ranks: **adopt** (take as-is), **adapt** (take the mechanism, reshape it), **reject**
(for this requirement, with the reason). Every load-bearing claim was verified against
the cited source or a live probe on 2026-12-26; unverified or second-hand items are
marked as such.

### Axis 1 — Resilience patterns (retry, backoff, circuit breakers)

**F1. Polly's Fallback strategy — the retry≠fallback distinction is documented doctrine.**
Polly's docs define fallback as "a substitute if the execution of the callback fails...
typically used as a last resort," and its anti-patterns page addresses our exact case
head-on: "Suppose you have a primary and a secondary endpoint. If the primary fails, you
want to call the secondary" — using retry for that is listed as ❌ DON'T; the ✅ DO is a
FallbackAction that "call[s] the secondary."
https://www.pollydocs.org/strategies/fallback
Rank: **adapt** the named distinction (retry = same operation; fallback = different
operation/source) as skill vocabulary. **Reject** the library itself: .NET runtime,
substitutes a *value*, has no trust tiers, no human ask, no persistence.

**F2. Polly's Hedging strategy — alternate-endpoint execution exists; "fastest wins" does not translate.**
Hedging re-executes via an `ActionGenerator` that may "create a completely new action,"
including "providing an alternate endpoint URL"; it supports latency mode (spawn a hedge
after a delay), parallel mode (all at once, "Use this mode only when absolutely
necessary"), and serial fallback mode (delay < 0).
https://www.pollydocs.org/strategies/hedging
Rank: **adapt** the concurrent-probe mechanism (probe several alternatives at once, don't
walk them serially in an outage). **Reject** its selection criterion: fastest-success
wins, which is wrong for agents — the *most authoritative* source must win, not the
quickest. Also reject the resource-cost framing: three HEAD requests is not a resource
problem for an agent session.

**F3. Tenacity — retry discipline without source switching.**
General-purpose Python retrying: stop conditions (attempts/delay), wait conditions
(exponential, jitter, chains), retry-on-result predicates, `retry_error_callback`.
Nothing about alternate sources — retry is always the same operation.
https://tenacity.readthedocs.io/en/latest/
Rank: **reject** as mechanism. **Adopt** its discipline for the probe itself: bounded
stop conditions, so the skill never retry-loops a 503 outage measured to last hours
(the galaxy case). (Same family, not separately verified: resilience4j, p-retry.)

**F4. Circuit breaker (Fowler, 2014-03-06) — half-open re-probe is the canonical shape.**
States closed → open → half-open; half-open means "ready to make a real call as trial to
see if the problem is fixed." Also names the client-side decision this skill moves to
runtime: "failure to get some data may be mitigated by showing some stale data that's
good enough to display," and insists breaker state changes be logged/monitored.
https://martinfowler.com/bliki/CircuitBreaker.html
Rank: **adapt** — half-open becomes "re-probe the primary after an interval" instead of
retry storms; the logged-state rule becomes the evidence-recording requirement. **Reject**
the thread-pool/cascading-failure framing: an agent's cost is session time, not pooled
threads.

### Axis 2 — Package-manager fallback as prior art for the trust-tier rule

**F5. pip's multi-index model — "equivalent ⇒ interchangeable" is pip's stated axiom; version-priority is its stated hazard.**
pip docs (v26.3.1): "There is no priority in the locations that are searched. Rather they
are all checked, and the 'best' match for the requirements (in terms of version number...)
is selected." And on equivalence: "Where more than one source of the chosen version is
available, it is assumed that any source is acceptable." On mixing authorities, pip's own
warning: using `--extra-index-url` for packages not in the main repository "is unsafe.
This is a class of security issue known as dependency confusion: an attacker can publish
a package with the same name to a public index, which may then be chosen instead of your
private package."
https://pip.pypa.io/en/stable/cli/pip_install/
Rank: **adopt** the axiom — "any source is acceptable (as otherwise the versions would
differ)" is exactly the equivalent-authority test the skill generalizes. **Reject** pip's
selection rule (version-number priority across mixed-authority indexes): that is the
failure mode the trust tier exists to prevent.

**F6. pip `--no-deps` is pip's own documented safety mechanism.**
"To be safe, install your project using pip and `--no-deps`" — on the secure-installs
page, about not letting unchecked transitive downloads in.
https://pip.pypa.io/en/stable/topics/secure-installs/
Rank: **adopt** as validation of the worked example: the galaxy recovery's `--no-deps`
tradeoff matches pip's own guidance, which strengthens the DOT-503 record.

**F7. Cargo source replacement — the accidental-vs-malicious line, drawn in cargo's own docs.**
"Cargo has a core assumption about source replacement that the source code is exactly the
same from both sources" — replacement is static config-time substitution, never runtime
failover. Directory sources carry `.cargo-checksum.json` "to protect against accidental
modifications. It is not a security mechanism and does not protect against malicious
changes." Commands that must hit the real registry require `--registry` to avoid ambiguity.
https://doc.rust-lang.org/cargo/reference/source-replacement.html
Rank: **adopt** the trust boundary: mirrors are integrity-checked against *accidents* but
explicitly NOT verified against *malicious or divergent content* — that is the skill's
meaning-changing (ask-tier) category, stated by an existing tool. **Adapt** `[source.*]
replace-with` as the data-shaped per-source record shape. **Reject** as failover: there
is none; you reconfigure and rebuild.

**F8. apt — auto-fallback exists, and its scope IS the trust tier; the mirrorlist is data.**
sources.list(5) (apt 2.6.1, dated 2023-01-29): sources are "listed first" by preference
("the most preferred source listed first"); the `mirror+` scheme's mirrorlist "can contain
many different URIs for mirrors the APT client can transparently pick, choose and fallback
between... ensuring that clients can acquire data even if some configured mirrors are not
available." Per-source trust is a data flag: `Trusted: yes` "even if it doesn't pass
authentication checks," `Trusted: no` handles a source "as untrusted even if the
authentication checks passed successfully." Freshness has a TTL check: `Check-Valid-Until`
"helps users identify mirrors which are no longer updated."
https://manpages.debian.org/bookworm/apt/sources.list.5.en.html
Rank: **adopt** — the strongest precedent in the search: automatic fallback is provided,
but only among mirrors that the *same signed Release files* vouch for (equivalent
authority), while trust itself is a per-source data flag. **Adapt** mirrorlist-as-data,
per-source trust flags, and Valid-Until as the freshness-check shape.

**F9. npm — scoped single registries, four config tiers, per-host credentials; no failover.**
npmrc docs (CLI v10.9.11, edited 2024-08-21): four files (per-project, per-user, global,
builtin), "config options are resolved in priority order"; scoped registries via
`@myorg:registry=https://...`; auth tokens must be scoped by URI fragment so "npm will
never send credentials to the wrong host."
https://docs.npmjs.com/cli/v10/configuring-npm/npmrc
Rank: **adapt** the tier precedence and per-source credential scoping. Absence claim,
how checked: the npm config docs describe resolution, not failover — no fallback
mechanism is documented there; npm-registry-fetch's retry internals were not read this
pass (flagged unverified).

**F10. apt pinning (Pin-Priority)** — static preference ordering of versions across
sources; no availability logic. Lightly verified (noted from sources.list(5)'s
preference-order language; apt_preferences(5) itself not read). Rank: **reject** for this
requirement.

### Axis 3 — Health/availability conventions

**F11. RFC 9110 503 semantics (via MDN, which cites rfc9110#status.503).**
503 "should be used for temporary conditions and the Retry-After HTTP header should
contain the estimated time for the recovery of the service, if possible"; and a caching
trap worth encoding: "responses shouldn't usually be cached as clients may receive
outdated error pages after a fix has been deployed."
https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/503 (modified 2026-06-22)
Rank: **adopt** as probe-evidence fields: status code, Retry-After when present,
no-caching rule.

**F12. Retry-After (RFC 9110 §10.2.1, via MDN).**
Two syntaxes: `Retry-After: <http-date>` or `Retry-After: <delay-seconds>`; used on 503,
429, and redirects. Honest caveat in the doc itself: "Support for the Retry-After header
on both clients and servers is still inconsistent."
https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Retry-After (modified 2025-11-21)
Rank: **adopt**, absence-tolerant: capture it when present, never depend on it.

**F13. Cloudflare's 5xx taxonomy — provider codes distinguish *who* is down.**
521 "web server is down", 522 connection timed out, 523 "origin is unreachable", 524
timeout, 525 SSL handshake failed, 520 unknown error; 503 gets its own page ("service
temporarily unavailable").
https://developers.cloudflare.com/support/troubleshooting/http-status-codes/cloudflare-5xx-errors/ (dateModified 2026-10-15)
Rank: **adopt** provider-specific code parsing as probe enrichment, held as per-provider
data (not a global axiom). **Correction to record:** DOT-504's shorthand "Cloudflare 503
= origin down" is looser than Cloudflare's docs — the origin-down signals are the 52x
family; 503 can be origin or edge. The galaxy measurement (503 observed) stands as
evidence; the code→meaning mapping belongs in per-source records. The owning session
should carry this into the adhd/grilling rounds.

**F14. RFC 8615 well-known URIs.**
`/.well-known/` is reserved per origin for "site-wide metadata" discovered "before making
a request"; names must be registered; scope is the origin root only.
https://www.rfc-editor.org/rfc/rfc8615.txt (May 2019)
Rank: **adopt** as the standards anchor for any probe-location conventions the skill
defines. Note: llms.txt deliberately did NOT use .well-known because path-scoped authors
can't write to the origin root (see F15).

**F15. llms.txt v2.1 — sources increasingly self-describe to agents.**
The proposal (Jeremy Howard, published 2024-09-03, updated to v2.1): "Agents are expected
to view or search llms.txt to find the information they need"; markdown alternates are
discoverable via `rel="alternate" type="text/markdown"` (HTML link or HTTP Link header).
Verified adoption: Mintlify, GitBook, Wix generate it automatically; Chrome Lighthouse
audits for it under agentic browsing; OpenAI, Anthropic, and Gemini publish their own.
https://llmstxt.org/
Rank: **adopt** — the probe should look for llms.txt and `.md` alternates. Two payoffs:
it upgrades fallback-evidence quality (canonical clean markdown beats scraped HTML), and
it turns "is it up" into "what can I get from it" — the source answers part of the
probe itself.

**F16. Statuspage-style status APIs — machine-readable partial-outage data, but no discovery convention.**
Every Atlassian Statuspage exposes an unauthenticated per-page JSON API: `/api/v2/status.json`
(overall `indicator`: none | minor | major | critical), `summary.json`, and
`components.json` with per-component statuses (operational | degraded_performance |
partial_outage | major_outage). Atlassian's docs: "Each status page has its own dedicated
set of endpoints" — you must already know the status page's hostname; a 2026-10 survey
found 246 live pages only by probing candidate hostnames (secondary source).
https://support.atlassian.com/statuspage/docs/what-are-the-different-apis-under-statuspage (2020-03-17);
https://shopify.statuspage.io/api; survey: https://plainworkdigital.com/d20261009a10/status-page-json-api-guide (2026-10-15, secondary)
Rank: **adapt** — status-page checks belong as an optional per-source record field
(the product→status-page mapping is data), and they are the one cheap way to detect
*partial* outage, which a single HTTP probe cannot.

**F17. Kubernetes probe taxonomy — the ecosystem's own docs state what a health probe cannot tell you.**
Liveness: "catch a deadlock, where an application is running, but unable to make
progress." Readiness: "determine when a container is ready to accept traffic... useful
later... when recovering from temporary faults or overloads." The load-bearing sentence:
"The liveness probe passes when the app itself is healthy, but the readiness probe
additionally checks that each required back-end service is available. This helps you
avoid directing traffic to Pods that can only respond with error messages."
https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/ (retrieved 2026-12-26)
Rank: **adopt** the vocabulary: the skill's availability check is a *liveness-class*
probe. The docs concede that a passing generic health check coexists with "can only
respond with error messages" for your actual request — the citable form of "what a probe
can NOT tell you."

**F18. Probe-limits synthesis** (analysis, built on F11/F13/F16/F17 — not a citation):
one cheap probe yields reachability, status code, Retry-After. It does not yield: partial
outage (unless the record names a status page), auth-gating (403 from a healthy service),
content correctness (200 ≠ the right answer), or freshness. The skill's evidence rules
should record what the probe proved, not imply more.

### Axis 4 — Agent-side source ranking/fallback that already exists

**F19. mono-agent's local-first web research — ordered fallback chains as config data, with enumerated advance semantics.**
"A provider name is strict; a non-empty array is an ordered fallback chain. Duplicate or
unknown names are config errors. Providers returning ordinary failures, empty, irrelevant
or out-of-domain results advance the chain, as do local access/robots refusals: a refused
local attempt stops further local attempts, but the chain still advances... Budget
exhaustion or unsafe host coordination stops the whole call."
https://docs.mono-agent.dev/tools/web-research (retrieved 2026-12-26)
Rank: **adapt** — the closest existing shape to ranked-fallbacks-as-data. Its enumerated
advance/stop conditions (failure, empty, irrelevant, refusal, budget) are worth stealing
verbatim as record semantics. Limitation: it ranks search *providers*, not source
*authority*, and it never routes to a human.

**F20. better-ccflare provider fallback — priority order + health recording.**
"Detected requests are served by the first provider that succeeds, walking the enabled
`search_providers` rows in priority order... ── throw ──► record health, next provider."
https://github.com/tombii/better-ccflare/blob/main/docs/web-search.md
Rank: **adapt** the record-health-on-failure step (probe outcomes must be written back,
feeding the learned-preferences store).

**F21. Capability-level fallback (Pydantic AI, Datus) — vendor-native tool silently replaced by a local one.**
Pydantic AI's WebSearch "uses the provider's native web search when the model supports it
and can fall back to a local implementation on other models"; Datus does the same swap.
https://pydantic.dev/docs/ai/capabilities/web-search/ ; https://docs.datus.ai/dev/configuration/web_tool
Rank: **reject** the silent-substitution semantics — the swap changes provenance without
asking, which is precisely what the ask tier exists to prevent. Recorded as evidence the
pattern is common and considered acceptable in that ecosystem; this skill's values
disagree, deliberately.

**F22. Haystack conditional routing — RAG falls back to web search on an explicit signal.**
Tutorial 36: if the LLM replies with the `"no_answer"` keyword, the pipeline routes the
query to `SerperDevWebSearch`; otherwise it answers from retrieved documents.
https://haystack.deepset.ai/tutorials/36_building_fallbacks_with_conditional_routing (updated 2026-11-03)
Rank: **adopt** the explicit-signal routing idea (route on a declared condition, not a
vibe). Companion practitioner guidance — "the fallback condition must be tested rather
than based on an opaque confidence number" (chatnexus.io, secondary, 2025-08-29) —
consistent but not primary.

**F23. Wayback Machine availability API — live-probed; fallback infrastructure has its own availability risk.**
Live probe, 2026-12-26: `GET https://archive.org/wayback/available?url=galaxy.ansible.com`
returned `{"url": "galaxy.ansible.com", "archived_snapshots": {}, "error": {"code":
"timeout", "message": "client timeout at 5.0 seconds"}}`.
Rank: **adopt** as the ask-tier archive mechanism, with two cautions measured, not
assumed: (a) the API itself can fail — the skill must apply its own availability probe to
fallback sources too; (b) snapshot existence is not guaranteed (the worked example's
domain had none at root) — "no snapshot" is a normal ask outcome, not an error.

**F24. Google cache is dead — must not appear in the skill's data.**
Cache links removed from results February 2024; Google confirmed the `cache:` operator
no longer works in September 2024 and pointed users to the Wayback Machine.
https://searchengineland.com/google-search-completely-kills-the-cache-feature-446904 (2024-09-24);
https://www.seroundtable.com/google-cache-dead-38112.html
Rank: **reject** — any fallback record naming Google cache is building on a retired
source.

**F25. RFC 9309 robots — Crawl-delay is not standard; handling splits by status class (4xx permits crawling; 5xx/network requires disallow).**
RFC 9309 (2022-09-09) defines `user-agent`, `allow`, `disallow`; Crawl-delay is not in it
— Google's spec page names it among unsupported fields ("other fields such as
`crawl-delay` aren't supported"), and an independent text search found zero occurrences
in the RFC. On fetch failure the handling splits by status class (corrected 2026-12-27, roborev
1558): a **4xx** response (including ordinary 404 = no robots.txt) means the file is
*unavailable* and crawling is **permitted** (RFC 9309 §2.3.1.3); a **5xx or network
error** means *unreachable* and requires **complete disallow** (§2.3.1.4). The ~30-day
figure is the §2.3.1.4 example for prolonged unreachability, after which a crawler may
treat the file as unavailable or keep a cached copy — not a general cache TTL. For normal
caching, §2.4 recommends at most **24 hours** unless the file is unreachable. Quoted via a
secondary source (aethelforge.ai, 2026-12-14); the RFC text itself was not fetched this
pass (flagged). A stricter fail-closed stance on 4xx would be this skill's local policy
choice, not RFC-required behavior.
https://www.rfc-editor.org/rfc/rfc9309 ; https://developers.google.com/crawling/docs/robots-txt/robots-txt-spec (updated 2026-08-31)
Rank: **adapt** politeness (probe gently; do not rely on Crawl-delay being honored), and
**adopt** two conventions: fail-closed on policy-fetch failure, and TTL-bounded caching
of fetched policy — the only TTL-on-fetched-authority precedent found.

**F26. OpenAlex `locations` + `best_oa_location` — per-source provenance as data; the ranking lesson is partial.** [corrected 2026-12-27, roborev 1521: `locations` is an UNRANKED candidate collection — OpenAlex documents only `best_oa_location` as a documented-ranking selection, and the live response places preprints ahead of the published copy. The design must define its own ordering (query-class authority, version/equivalence, independence) rather than inheriting array order.]
Live probe of `https://api.openalex.org/works/W2741809807` returned a 12-entry
`locations` array — each entry carrying `landing_page_url`, `pdf_url`,
`version` (submittedVersion | publishedVersion), `license`, source identity and type
(journal vs repository) — plus a single `best_oa_location` selection.
Rank: **adopt** as the schema precedent for the skill's ranked-alternatives record: one
"best" selection with provenance metadata, fully data-shaped — but `locations` itself is unranked, so the skill defines the rest-order itself. (Field shapes
verified from the API response; the docs page was not separately fetched.)

### Axis 5 — Preference/config persistence patterns

**F27. pip config tiers.**
Three levels — global, user, site (per-venv) — loaded in order global → user → site →
`PIP_CONFIG_FILE`, "each file read overrides any values read from previous files";
per-command sections (`[install]`) override `[global]`.
https://pip.pypa.io/en/stable/topics/configuration/
Rank: **adopt** the tier model: session ≈ the site/venv tier's lifetime, project = the
repo file. Most-specific-wins is the invariant.

**F28. npmrc tiers.** per-project > per-user > global > builtin (F9's citation).
Rank: **adopt** (same invariant, different spelling).

**F29. Cargo config hierarchy.**
Config probed from the working directory through all parents, then `$CARGO_HOME`;
"values... in the deeper config directory taking precedence over ancestor directories,
where the home directory is the lowest priority"; arrays join; env vars and `--config`
override files.
https://doc.rust-lang.org/cargo/reference/config.html
Rank: **adapt** — the directory-walk variant matters if preferences ever need per-subtree
scoping; otherwise redundant with F27/F28.

**F30. LangMem / LangGraph store — per-context memory scoping exists; source-trust judgment is not a memory type.**
LangMem's memory tools are namespace-scoped (`create_manage_memory_tool(namespace=
("memories",))`), with a dynamic-namespace guide for per-context scoping, and a
"Background memory manager that automatically extracts, consolidates, and updates agent
knowledge."
https://langchain-ai.github.io/langmem/
Rank: **adapt** the namespace-tuple scoping for the preferences store (session/project
as namespaces). Gap: no existing memory system treats "which sources are trustworthy for
what" as a first-class, reviewable record type.

**F31. The house idiom is the incumbent baseline to beat.**
`.agent-budget.toml`-style sample-plus-gitignored-file with fail-closed ask (AC #3b's
specified pattern). Rank: **adopt the incumbent** — nothing found serves the
committed-sample + personal-real-file + fail-closed triad better. Switching would have
to beat all three properties at once; nothing surveyed even attempts the third.

**F32. TTL on trust — no prior art found.**
Nearest: apt's `Valid-Until` (freshness of repository *data*), robots.txt's bounded
cached-copy window (freshness of fetched *policy*), HTTP cache lifetimes. Nothing found
defines when a *learned source preference* expires or demands re-validation. Honest gap;
see § Gaps.

### Axis 6 — The batched-ask pattern

**F33. Renovate's Dependency Dashboard — many pending decisions, one interaction surface.**
Renovate creates one issue showing "an overview of the status of all updates," with
dynamic Markdown checkboxes; the approval workflow gates PR creation on a human checkbox;
and rejected/deferred items stay visible: "If you later change your mind about the
update, you can get a new PR by selecting the corresponding checkbox on the dashboard."
https://docs.renovatebot.com/key-concepts/dashboard/ (docs v45.55.0, retrieved 2026-12-26)
Rank: **adopt** as the batched-ask template: one surface, per-item context, checkbox
resolution, and — the property the skill needs — the ask is *stateful*: it persists
until resolved, which maps onto AC #1's session failed-query log and write-back
trail; persistence and gated promotion of *resolved* source preferences is
AC #3b's. (Same family, not separately verified: Dependabot grouped updates.)

**F34. interaction-questioning's one-question rule — and how the batch squares with it.**
SKILL.md v2.3.2 (2026-09-07): "Ask only the single highest-value user-facing question,"
question-fatigue protection, stakes-sensitive depth. The batched ask is compatible only
under a specific reading: ONE interaction (the batch), not N interruptions; every item is
decision-changing (the skill's own triage category); options are pre-checked; no
recommended-answer rubber stamps (matching the repo's quiz-before-merge rule).
Local: `~/.agents/skills/interaction-questioning/SKILL.md` (v2.3.2).
Rank: **adopt** with this reconciliation stated explicitly in the skill, because a
literal N-question reading would violate it.

**F35. Error-aggregation UX in compilers/linters** — general practice (batch all
diagnostics into one report) but not verified against a primary source this pass;
unranked, noted for completeness.

---

## Decision table

| # | Finding | Rank | One-line reason |
|---|---------|------|-----------------|
| F1 | Polly Fallback (retry≠fallback doctrine) | adapt | Named distinction is doctrine; library is value-substitute, no tiers |
| F2 | Polly Hedging (alternate endpoints, concurrency modes) | adapt | Concurrent probing yes; "fastest wins" no — authority selects |
| F3 | Tenacity (bounded retry discipline) | reject / adopt discipline | No source switching; stop-conditions discipline carries over |
| F4 | Circuit breaker half-open (Fowler) | adapt | Re-probe-after-interval + logged state changes |
| F5 | pip multi-index axiom + dependency-confusion warning | adopt axiom / reject selection | "Any source is acceptable" is the tier test; version-priority is the hazard |
| F6 | pip `--no-deps` as documented safety mechanism | adopt | Validates the worked example's tradeoff |
| F7 | Cargo accidental-vs-malicious checksum line | adopt | Ask-tier boundary stated by an existing tool |
| F8 | apt mirror+ transparent fallback within same-signature mirrors | adopt | Auto-fallback scoped to equivalent authority — the tier rule, in production |
| F9 | npm scoped registries, 4-tier precedence, per-host auth | adapt | Tier shape + per-source credential scoping |
| F10 | apt pinning | reject | Static preference; no availability logic |
| F11 | RFC 9110 503 + no-cache trap | adopt | Probe-evidence fields |
| F12 | Retry-After (both syntaxes, inconsistent support) | adopt | Capture when present, never depend |
| F13 | Cloudflare 5xx origin-vs-edge codes | adopt as per-provider data | Distinguishes who is down; corrects the task's 503 shorthand |
| F14 | RFC 8615 well-known URIs | adopt | Standards anchor for probe locations |
| F15 | llms.txt v2.1 (+ .md alternates) | adopt | Probe learns what a source offers; canonical markdown evidence |
| F16 | Statuspage /api/v2 (indicator + components) | adapt | Partial-outage detection; mapping product→status page is data |
| F17 | K8s liveness vs readiness | adopt | Probe is liveness-class; docs concede the readiness limit |
| F18 | Probe-limits synthesis | analysis | What one probe can and cannot prove |
| F19 | mono-agent ordered fallback chains as config | adapt | Closest data-shape; wrong level (providers, not authority) |
| F20 | better-ccflare health-recording on failure | adapt | Probe outcomes written back |
| F21 | Pydantic AI / Datus silent capability fallback | reject | Silent substitution changes meaning without asking |
| F22 | Haystack explicit-signal routing | adopt | Route on declared conditions, not opaque confidence |
| F23 | Wayback availability API (live-probed) | adopt | Ask-tier mechanism; probe the fallback too; absence is normal |
| F24 | Google cache | reject | Retired Sept 2024; must not appear in data |
| F25 | RFC 9309 (no Crawl-delay) | adapt | 4xx permits, 5xx/network disallows; ~24h cache guidance; stricter stances are local policy |
| F26 | OpenAlex locations/best_oa_location | adapt | Per-source provenance schema; the skill defines ranking (locations is unranked) |
| F27–F29 | pip/npm/cargo config tiers | adopt | Session→project precedence shape |
| F30 | LangMem namespace-scoped memory | adapt | Per-context scoping; no trust-record type |
| F31 | House sample-plus-gitignored idiom | adopt (incumbent) | Beats all candidates on fail-closed |
| F32 | TTL on trust | gap | Nothing found |
| F33 | Renovate Dependency Dashboard | adopt | Batched-ask template; stateful until resolved |
| F34 | interaction-questioning one-question rule | adopt (reconciled) | One interaction, N decision-changing items, no recommended answers |
| F35 | Compiler-style error aggregation | noted | Unverified this pass |

---

## Top 5 design inputs

1. **The trust-tier rule has four independent precedents — write it as data, scoped like apt.**
   pip's axiom ("any source is acceptable") defines the equivalent-authority tier; pip's
   dependency-confusion warning and cargo's "not a security mechanism" line define the
   meaning-changing tier; apt proves auto-fallback belongs *only* inside the equivalent
   tier (its transparent fallback runs among mirrors vouched for by the same signature);
   F21 shows what violating the boundary looks like (silent substitution). Per-source
   record: `{source, authority_tier, probe, ranked_alternatives[], evidence_expectations}` —
   TOML/TOML-like, editable without re-architecture, mirroring apt's mirrorlist-as-data
   and cargo's `[source.*]` tables.

2. **Probe = bounded liveness-class check + evidence enrichment, not a retry loop.**
   Bounded stop conditions (F3), liveness-not-readiness framing stated openly (F17),
   Retry-After captured when present (F12), provider-specific 5xx parsing held as
   per-provider data (F13), optional status-page component check for partial outage
   (F16), llms.txt/`.md` preference for evidence quality (F15). Re-probe the primary
   after an interval (half-open, F4) instead of retrying into an hours-long outage.

3. **Alternatives record schema: one best selection plus an unranked candidate
   collection.**
   NOT OpenAlex's array order: F26 documents `locations` as every unique
   location — only `best_oa_location` is selection-ranked, and the measured
   response places submitted-version preprints ahead of the published copy.
   The skill defines its own ordering (query-class authority, version/
   equivalence, independence); each entry carries provenance metadata
   (version/edition, license, source type, URL). Renovate's per-item context
   shows the same shape works as human-facing ask content (F33).

4. **Preferences store: config-tier precedence + namespace scoping + the house idiom.**
   Three tiers from pip/npm/cargo (F27–F29) map cleanly to session (ephemeral) → project
   (repo file) → optional user-global; LangMem's namespace tuples (F30) give the
   in-memory scoping. House the whole thing in the incumbent sample-plus-gitignored,
   fail-closed idiom (F31); increments land as backlog tasks (the write-back trail, AC #1). TTL/decay
   on trust remains an open design decision (gap below) — the adhd pass should generate
   scenarios that stress it (mirrors that drift *after* being learned-good).

5. **The batched ask is a stateful dashboard, executed under one-question discipline.**
   Renovate's Dependency Dashboard (F33) is the proven UX: one surface, every failed
   query as an item with its pre-probed alternatives and evidence, checkbox-style
   resolution, unresolved items stay visible. Run it under interaction-questioning's
   reconciliation (F34): one interaction, all items decision-changing, no recommended
   answers. Persist the batch (task or record edit) so it outlives the session, per AC #1's write-back trail.

---

## Honest gaps (what nothing covers — where the skill is genuinely novel)

1. **Semantic trust-tiering of arbitrary sources.** Package managers hold fragments of it
   (F5–F8), but no tool implements an authority-vs-meaning-change tier rule over
   arbitrary web/docs/API sources with an ask tier. The rule itself is the novelty;
   the precedents legitimize it rather than provide it.
2. **TTL/decay semantics for learned trust.** Valid-Until and the robots cached-copy
   window are freshness TTLs on *data*; nothing defines when a learned *preference*
   expires, or how a source that drifted after being learned-good gets re-validated.
3. **The batched ask over failed source queries.** Renovate batches update decisions,
   not availability failures carrying probe evidence; interaction-questioning governs
   single questions. Their composition — N evidence-carrying items, one interaction —
   is design work, not adoption.
4. **Status-page discovery.** No convention maps a product domain to its status page;
   the mapping must live in the per-source records (F16).
5. **Partial outage and auth-gating from a single probe.** The ecosystem's own docs
   concede the limit (F17); only per-source status records or the human resolve it.
   The skill should say this in its evidence rules rather than imply the probe proves
   more than it does.
6. **Fallback sources with their own availability risk.** Observed live (F23): the
   Wayback availability API timed out on the worked example's domain. "Probe the
   fallback" is a requirement the prior art does not state; it follows from the
   evidence rules, but nothing existing enforces it.
7. **The "system-status RDF" premise in the research axes was not established.** The
   search found building-automation ontologies (Mapped/Brick `System_Status`) and no
   web-service status RDF vocabulary in use. Nearest live artifact: IETF individual
   draft `draft-dallariva-web-service-status-json-00` ("Service Status Resource Format
   for Web Services", published 2025-11-25, expires 2026-05-25) — draft-00, no follow-on
   revision verified. Treat status formats as per-vendor JSON (F16) until that draft
   goes anywhere.

---

## Sources consulted

Primary/docs (fetched and read, 2026-12-26): pip CLI reference + secure installs +
configuration (pip 26.3.1 docs); Cargo Book source-replacement + configuration;
npm CLI v10 npmrc; Debian sources.list(5) (apt 2.6.1); Polly fallback + hedging strategy
docs; Tenacity docs; Martin Fowler CircuitBreaker (2014-03-06); MDN 503 (2026-06-22) and
Retry-After (2025-11-21), each citing RFC 9110; Cloudflare 5xx errors (2026-10-15);
RFC 8615 (May 2019); llmstxt.org v2.1; Atlassian Statuspage API docs (2020-03-17) +
Shopify status API page; Kubernetes liveness/readiness/startup probes (current);
mono-agent web-research docs; Pydantic AI WebSearch; Datus web tool; Haystack tutorial 36
(2026-11-03); Renovate Dependency Dashboard (docs 45.55.0); LangMem docs.

Live probes (2026-12-26): `archive.org/wayback/available?url=galaxy.ansible.com`
(returned archived_snapshots {} + internal timeout error);
`api.openalex.org/works/W2741809807` (locations/best_oa_location shapes).

Secondary (used with that marking): Search Engine Land / Search Engine Roundtable on the
Google cache retirement (2024-02/2024-09, quoting Google's Search Liaison);
plainworkdigital status-API survey (2026-10-15); aethelforge RFC 9309 reading
(2026-12-14, for the §2.3.1.4 quote — RFC text not fetched); chatnexus RAG guidance
(2025-08-29); Lantad crawl-delay analysis (2026-09-20).

Local: DOT-504 and DOT-503 task files; interaction-questioning SKILL.md v2.3.2; repo
AGENTS.md (merge gates, quiz-before-merge, sample-plus-gitignored idiom).

Not verified (time-box honesty): resilience4j and p-retry docs individually (same-family
note only); npm-registry-fetch retry internals; apt_preferences(5) full text; RFC 9309
text itself (§2.3.1.4 via secondary quote); OpenAlex *docs* page (API response used
instead); statuspage.io's original doers.statuspage.io v2 doc (found via search snippet;
per-page /api/v2 endpoints verified via multiple live-host docs pages); whether Renovate
dashboard behavior differs on non-GitHub platforms (the docs flag platform support as
conditional).
