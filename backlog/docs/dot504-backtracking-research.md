# Research: DOT-504 — backtracking through the evidence chain when a fallback-served answer turns out bad

Date: 2026-12-26. Method: web research against primary sources; every load-bearing claim
verified against the cited page on 2026-12-26 unless marked otherwise. Drafted as scratch 2026-12-26; committed durably 2026-12-27 under backlog/docs/ (roborev 1521/1539).
nothing. Feeds the DOT-504 design's backtracking question.

**The question.** When a fallback-served answer is later traced (downstream failure or human
correction) to a low-quality source, how far back through the chain of "answers that fed this
outcome" should the agent walk to find the root cause — and has anyone done this, with what
measured success, and how did they define that success?

**Send-it-back check.** No system was found that does exactly this for agent evidence records.
But the mechanism — *each artifact cites its inputs; on failure, walk citations backward to the
first record that no longer explains the outcome* — is a proven pattern in at least four adjacent
fields (lineage, git bisect, Nix, why-provenance). The field's consistent finding: the walk
delivers a **pointer to the right record**, not an automatic explanation of the cause.

---

## Axis 1 — Data lineage (OpenLineage, Marquez, dbt)

**Mechanism.** Instruments emit run events (job, inputs/outputs, run status, facets incl.
column-level lineage) into a graph backend; RCA is a *manual upstream walk* over that graph,
guided by run status and facet evidence. The Marquez tutorial (openlineage.io, 2021-07-08)
demonstrates exactly our shape: start at the failed run, inspect its input dataset versions, and
the author notes "we might do some follow up and discover we have to continue our search
upstream" — i.e., the walk can outlive one hop and has no automatic terminator.

**Measured/claimed success.** Nobody claims automatic root cause; the delivered value is
*narrowing + evidence*:
- OneUptime (2026-09-08) states the limit plainly: "A lineage graph can reduce a dashboard
  incident from dozens of possible systems to one evidence-backed path. It cannot identify the
  root cause by topology alone." Its method — **find the first broken boundary**: walk from the
  symptom toward sources and stop at the boundary between the last-healthy and first-broken
  node, then verify with run/quality evidence.
- Factor House (2026-12-17): "The failed node does not tell you what broke, but it gives the
  engineer a starting point" — walk upstream "until they reach the cause." Anecdote on cost
  without a walkable chain: financial orgs discovering a wrong report months later, tracing a
  change "two and a half months earlier," investigations taking a month.
- Data-engineer incident runbook (dataengineerhub.blog, 2026-12-20): three API queries cover
  the first hour — upstream walk **depth=3** (earliest failing/stale job + owner), downstream
  impact **depth=5**, run history. Bounded depth is standard practice, chosen pragmatically.
- dbt: column-level lineage docs list "root cause analysis" as a use case ("quickly identify
  where the error occurred"); dbt Catalog FAQ claims "work backwards to quickly understand the
  root cause of an incident." Supporting evidence is vendor testimonials (hours saved), not
  independent measurement. Note: no product named "DEX" exists in current dbt docs — dbt
  Explorer was renamed **dbt Catalog**; the task's "DEX" naming could not be verified.

**Verdict: adopt the walk discipline, reject the infrastructure.** The mechanism (graph +
per-node run status + first-broken-boundary walk) is ours already — the evidence records *are*
the graph. Take the **stop predicate** ("first boundary where upstream is healthy and downstream
is first broken") as the walk's terminator; it bounds depth structurally instead of by hop
count. Reject: event collectors, lineage backends, column-lineage machinery — we have no scale
problem that justifies them.

## Axis 2 — Distributed tracing (OpenTelemetry) root-cause practice

**Mechanism.** Spans form a parent-child tree recording direct causality (OTel data model:
"Parent-child relationships describe direct causality"; use parent IDs, not timestamps, because
clocks skew). Practitioner practice on failure is a **manual backward walk**: open failing
traces, find the deepest span marked in error, read its attributes, jump to its logs by trace ID.

**Measured/claimed success.** The routine is documented independently by multiple practitioner
writeups and is remarkably consistent:
- "Errors propagate up the trace, but the *root cause* is the deepest red span: the one with
  **no failing children**" (telemtra.io, 2026-06-02) — a stop predicate again: walk backward
  until failure stops propagating.
- PlayerZero (2026-02-12): "The deepest span with an error status... is usually closer to the
  cause than the service that reported it," plus gap analysis (parent duration minus children =
  uninstrumented work) and "a missing hop" as the signature of broken context propagation.
- Pattern discipline: "Open three bad traces, not one. A single trace can be odd. Three sharing
  a shape are a pattern," and compare against a good trace of the same endpoint (multiple
  writeups).
- Known failure modes are all *evidence-completeness* failures: sampling drops the trace that
  mattered; unpropagated context creates phantom hops; "collected data does not always contain
  the root span" (OTel data model). SkyWalking's profiling docs name the complementary trap:
  ad-hoc instrumentation added for one incident lingers as permanent overhead.
- Automated trace RCA exists as research (MicroRCA: 89% precision / 97% mAP on *injected single
  faults* in a lab Kubernetes benchmark; TraceRCA; MicroRank; DejaVu). It does not survive
  realistic conditions: the fault-propagation-aware benchmark in Proc. ACM Softw. Eng.
  (2026-06-30) re-evaluated 11 SOTA RCA models at **avg Top-1 accuracy 0.21, best 0.37**, with
  runtimes from seconds to hours; the ASE 2024 "How Far Are We?" study of causal-inference RCA
  found "no method stands out in all situations" and that synthetic-dataset results do not
  transfer to real systems.

**Verdict: adapt the routine, reject the automation.** Adopt: (1) deepest-failure-first walk
with the no-failing-children stop rule; (2) the attributes-carry-the-inputs principle — our
records must carry the probe evidence at each hop so the walk ends at a self-explanatory record;
(3) multi-instance confirmation before naming a culprit. Reject: any automated causal-RCA
component — the measured record (0.21 Top-1 on realistic benchmarks) is disqualifying.

## Axis 3 — Taint tracking / information-flow control

**Mechanism.** Dynamic taint analysis (DIFT) propagates a provenance tag through *every*
operation automatically, so any output can be traced to its inputs without anyone having
recorded citations. Perl's taint mode is the language-level version: externally derived data is
marked, the mark propagates through expressions, and dangerous operations on marked data are
blocked (perlsec).

**Measured/claimed success.** The cost story is the lesson:
- Perl: p5p's 2021 removal proposal (Neil Bowers, blogs.perl.org, 2021-08-18) — taint overhead
  "on the order of 10% in some scenarios" paid by **all** programs whether or not they use it,
  and "very few people use taint mode"; the plan was a build option, then default-off, then
  removal (as of Perl 5.38's perlsec, taint mode is still documented; which step has formally
  landed could not be verified). Practitioner verdict (brian d foy): taint "shows you where you
  have problems, but it relies on you to handle them properly" — a pointer generator, not a fix.
- DIFT research: overhead is the persistent blocker — 3×–100× for binary-instrumented tracking,
  1.5×–3× compiled (TFA, NDSS 2012); the ACM Computing Surveys 2021 survey names the two
  structural limits: high implementation overhead and **incomplete information-flow tracking
  (low accuracy)** — a QEMU-based system at 56× is cited as representative. Best engineered
  cases: Iodine (IEEE S&P 2019) 9% overhead for policy enforcement; HardTaint (OOPSLA 2024)
  8.37% via selective hardware tracing (instructions traced cut 70% → 11%). JetStream (OSDI
  2016): interactive flow queries ran up to ~100× slower than execution even before
  parallelization. Modern production taint is mostly *static* analysis (security scanning),
  which sidesteps runtime cost by giving up dynamic precision.

**Verdict: reject the mechanism, keep the sparse version.** Full automatic propagation is the
expensive, accuracy-decaying version of what our evidence chain does deliberately: record
provenance only at decision boundaries (fallback decisions), not at every data operation. That
is why our chain is cheap — but the taint literature's "incomplete tracking" warning applies
verbatim: any decision boundary that fails to write a record silently breaks the chain, and the
breakage surfaces only as misattribution later. The policy lesson (overhead + low adoption, measured): provenance
paid always is worse than provenance paid at investigation time.

## Axis 4 — LLM answer attribution (RARR, ALCE, citation grounding)

**Mechanism.** Attributed QA attaches citations to generated claims; verification then checks
each claim against its cited evidence. RARR (ACL 2023) does post-hoc attribution + revision;
ALCE (EMNLP 2023, Gao/Yen/Yu/Chen) established the standard automatic metrics — **citation
recall** (is the claim fully supported by its citations) and **citation precision** (are the
citations relevant) — scored with an NLI model, with demonstrated strong correlation to human
judgment.

**Measured/claimed success.**
- ALCE abstract (verified): "on the ELI5 dataset, even the best models lack complete citation
  support 50% of the time." Attribution rates for real systems sit well below 1 even with
  retrieval; later work (FIDES, arXiv 2509.00765) reports attribution recall/precision in the
  0.4–0.8 band across modern models.
- RARR's measured table: post-hoc revision lifts attribution but from low bases — e.g., PaLM on
  NQ: auto-AIS 45.6 → 54.9, human AIS 35.4 → 43.4; retrieval *without* revision leaves
  attribution "in the low 10s to mid 30s." Gains are ~13% absolute while changing 10–20% of the
  text. Even after the best post-hoc pipeline, roughly half of sentences remain unattributed.
- Crucially for our question: this literature measures **support rates** (did the citation back
  the claim), not **diagnosis rates** (did the citation structure help locate *why* an answer
  was wrong). No paper found measures attribution-as-debugging. The 2026 survey ("Attribution,
  Citation, and Quotation," ACL 2026) catalogs metric families (Citation NLI, AutoAIS,
  FActScore) with the same orientation.

**Verdict: adopt the framing, reject the machinery.** Adopt: the contract that every served
claim carries a checkable pointer (our identity + equivalence fields already are citation
recall/precision at the record level), and the measured caution that verification catches only
what the citation covers — so the downstream-correction signal (the design's thermostat) stays
necessary; attribution is not a substitute for it. Reject: NLI evaluators, post-hoc revision
pipelines, attribution benchmarks — research-grade tooling, and it answers a generation-quality
question, not a backtracking question.

## Axis 5 — Observability-product "automatic root cause"

**Mechism.** Products advertise automated RCA; the documented mechanisms are narrower:
- **Datadog Watchdog RCA** (docs, current): defines root cause as "a state change that leads to
  application performance issues" and supports exactly **four** types: version changes
  (deployment tracking), traffic increases, AWS instance failures, disk exhaustion. The FAQ
  admits the boundary: "If you don't see a root cause, it's likely that the specific root cause
  is not one of the types described above or there isn't instrumentation configured to capture
  it." It chains root cause → critical failure → impact and links sample traces.
- **Datadog Metric Correlations** (2019-12-20): "automatically finds candidates for the
  causes... by searching your system for correlated metrics" — correlation ranking as
  investigation leads, explicitly not causes.
- **Honeycomb BubbleUp**: comparative outlier analysis — diff the anomalous selection against a
  baseline across every dimension and rank by difference. The 2026 AI BubbleUp post states the
  epistemic limit: "statistical difference and causal relevance aren't always the same thing,
  and context always matters." It surfaces *what changed*; the human decides why.
- **Pyrra** (prometheus-community/pyrra, v0.10.2): generates multi-window burn-rate SLO alerts
  and budget dashboards. It detects *that* reliability is degrading and never claims to find
  why — the honest end of the spectrum.

**Measured/claimed success.** Success is claimed as MTTR reduction (Watchdog GA post) with no
published precision numbers for the RCA feature itself; the verifiable facts are the scope
admissions above. The pattern across products: "automatically find the root cause" = (a) a
narrow classifier over pre-instrumented state-change types, (b) correlation ranking, or (c)
comparative diffs — with the human still walking the graph or trace.

**Verdict: adopt the scoping discipline, reject the marketing pattern.** The field's honest
finding is that claiming full automation forces either a tiny cause vocabulary (Watchdog) or
correlation dressed as causation. Our backtracking should claim exactly what BubbleUp claims —
*it points at the records worth inspecting* — and never "finds the root cause." Pyrra is the
positive example that a tool can stop at the signal and still be worth having.

## Axis 6 — Minimal chain-walk practice (bisect, Nix, why-provenance, audit trails)

**Mechanism.** The closest existing practice to our candidate mechanism, in three forms:
- **git bisect**: the canonical backward walk over a commit chain. Binary search between a
  known-bad and known-good boundary, ~log2(n) steps (200 commits ≈ 8 answers); automatable via
  `bisect run` exit codes; `skip` for untestable nodes; `bisect log`/`replay` exists because
  **one wrong verdict silently sends the walk to an innocent commit**. The docs' own doctrine
  (git-bisect-lk2009): small, single-purpose commits are what make bisect effective — *chain
  granularity is chain quality*. And the standard post-walk step: "The first bad commit tells
  you *where* the behavior changed, not *why*" — the human explains the mechanism next.
- **nix why-depends** (Nix manual, e.g. 2.28.8): answers "why does this output contain this
  input" by printing "a shortest sequence in the references graph," and — the key design detail
  — for each hop it shows "a file fragment containing a reference to the next store path"
  (`--precise`). Per-hop *evidence embedded in the artifacts*, not just edges.
- **Why-provenance in databases** (Buneman et al., "Why and Where," 2000; DBNotes, SIGMOD 2005;
  Trio 2004–2010): for any output tuple, lineage = the input tuples that contributed; why-
  provenance = minimal witnesses; how-provenance adds the operator tree. Debugging practice
  (2022 Tübingen demo): inspect the witness tuples, drill into unexpected provenance to find a
  predicate bug. One sharp documented trap (LIN 2009): "**wrong transformations**" — a tuple
  can be wrong even when *every* base tuple in its lineage is correct, because the filter or
  transformation itself is the bug.

**Measured/claimed success.** These are working production practices, but with human-in-the-loop
success, not automated-success numbers. On depth: no field reports a magic hop count. The
working bounds are structural, not numeric — bisect's log2(n) under a discriminating predicate;
lineage runbooks' pragmatic depth 3–5; Nix's shortest-path-first. The documented failure that
depth tuning solves for is actually *evidence quality* (wrong verdicts, untestable nodes,
missing hops), not depth.

**Verdict: adopt — this is the requirement's native shape.** git bisect contributes the walk's
epistemology (bracket with a known-good reference, expect one wrong verdict, replay to recover);
nix why-depends contributes the per-hop evidence requirement; why-provenance contributes the
witness framing and the wrong-transformation trap. Reject: none of it — but none of it is
infrastructure; all of it is discipline over records we already have.

---

## (a) Recommended simplest mechanism for DOT-504

**A bounded backward walk over the existing evidence records with a stop predicate — no new
infrastructure, no scoring, no causal inference.** Given a traced-back failure or correction:

1. Start at the failed outcome's **serving record** (the fallback decision that served the bad
   answer).
2. Walk backward through the record's cited justifications, one hop at a time: probe evidence
   (observed_at + ttl), the pinned expectation it validated against, the equivalence verdict,
   the bypassed-alternative records (why the primary wasn't used), and the preference/ranking
   record that put the source in play.
3. At each hop, check the record's own claims against the failure facts. **Stop at the first
   broken boundary**: the first record whose recorded justification no longer explains the
   outcome. That record is the finding. Everything below it is exonerated.
4. If the walk reaches the chain root with no culprit, record that as a finding too — a schema
   gap (the chain did not capture the thing that was wrong), which feeds record evolution.

Concretely this is one small function over records we already specified (the `evidence-record@1`
family from the design synthesis): input = failure facts + the chain; output = boundary record +
the contradicting claim. Likely under ~100 lines. Depth needs no fixed cap — fallback chains are
shallow by construction (a serving decision has on the order of four to five record types of
justification) — and the stop predicate bounds it structurally, the same way "first broken
boundary," "deepest red span," and "shortest path" bound the field's walks. Walk the whole chain;
the chain is the cap.

Two inherited epistemology rules from bisect, cheap to keep: (i) the walk brackets against a
known-good reference — the primary source's last validated serve — so the walk needs that record
to exist, which is one more reason the fail-closed validator is load-bearing; (ii) records are
append-only, so any walk is replayable — if a verdict looks wrong, the walk can be re-run and
checked, rather than silently trusted.

## (b) How success is measured for OUR case

"The backtracking was useful" = **a walk that terminates at a human-confirmed boundary record
whose correction demonstrably changes future behavior** — not merely "we found a record to look
at." Log one line per incident (this composes with the design's thermostat metric, where
negative evidence lands on a record and decays its weight):

```
{incident, outcome-facts, boundary-record, hops, verdict: confirmed | misattributed | no-culprit,
 fix-applied, recurrence-clean?}
```

- **Termination + confirmation rate**: the walk ends at a boundary record, and the maintainer
  confirms it is the right culprit. Misattribution — negative evidence landing on the wrong
  record — is the one failure mode that must be visible (it is bisect's known poisoning mode);
  every misattribution should be caught in review and corrected.
- **Recurrence prevention**: after the boundary record is fixed (source demoted to ask pool,
  expectation pin corrected, rule edited), the same query class re-runs clean. That is the real
  test; hops and time are convenience proxies.
- **Null results are deliverables**: a walk ending at chain-root-without-culprit means the
  record schema missed an evidence type — counted and turned into a schema increment, per the
  repo's observations-as-deliverables loop.

Zero new plumbing beyond the log line; the walk itself is manual-cheap because the chain is
short and the records are self-contained.

## (c) The three sharpest things the field learned

1. **The walk finds the boundary record, not the cause — design the deliverable as the pointer.**
   Every system that works this way stops at a pointer and outsources the *why* to evidence in
   the record or a human: bisect ("the first bad commit tells you *where*, not *why*"), lineage's
   first-broken-boundary ("it cannot identify the root cause by topology alone"), tracing's
   deepest-red-span ("no failing children"). Watchdog shows the opposite trade: to claim
   "root cause" automatically it restricted itself to a four-type vocabulary. Do not promise
   automatic causes; promise the cheapest reliable pointer to the right record.

2. **A chain is only as strong as its weakest recorded hop; silent gaps produce confident
   misattribution.** The top documented failures of both tracing and DIFT are
   evidence-completeness failures — missing context propagation ("a missing hop" reads as a
   skipped service), sampling that dropped the trace, incomplete flow tracking (CSUR 2021's
   second structural limit). And taint's history shows the cost answer: overhead killed adoption
   always-on overhead (~10% for everyone, "very few people use taint mode"), while DIFT's
   production-usable forms cut cost by tracking less (8–9% best case). Our design already
   tracks less — provenance only at decision boundaries — so the load-bearing rule is that
   **every** boundary writes a record, enforced fail-closed (a serving decision without a
   complete record refuses to serve). One unrecorded shortcut turns every later walk into a
   false exoneration, which is worse than no walk.

3. **The bug can live in the decision rule, not the served content — the rule records must be
   walkable too.** Why-provenance's documented "wrong transformations" case: all base tuples
   correct, output still wrong, because the filter/transform was the bug. Bisect's dependence
   on commit granularity makes the same point structurally: chain granularity decides whether
   the culprit is even *in* the chain. If the walk only covers served answers (probes,
   checksums, verdicts) it stalls exactly when the trust-tier rule, the expectation pin, or the
   source-preference ranking was the culprit — the most interesting failure class for DOT-504.
   Include preference and rule records as first-class nodes in the walk, or accept that the
   walk ends with "every record checks out but the outcome was still wrong" — the known
   signature that the culprit is the transformation, not the data.

---

## Sources (verified 2026-12-26)

- OpenLineage/Marquez lineage-walk tutorial: https://openlineage.io/blog/explore-lineage-api (2021-07-08)
- Lineage RCA method, "first broken boundary": https://oneuptime.com/blog/post/2026-09-08-lineage-root-cause-broken-dashboard/view
- Lineage incident walk + investigation-cost anecdote: http://www.factorhouse.io/articles/openlineage-kafka-to-lakehouse (2026-12-17)
- Incident runbook with depth=3/5 walks: https://dataengineerhub.blog/articles/data-lineage-openlineage-queryable-incident-tool (2026-12-20)
- dbt column-level lineage (RCA use case): https://docs.getdbt.com/docs/explore/column-level-lineage ; dbt Catalog FAQ: https://docs.getdbt.com/docs/explore/dbt-explorer-faqs
- OTel trace data model (causality, incomplete traces): https://opentelemetry.io/docs/specs/otel/trace/data-model
- Practitioner trace routines: https://telemtra.io/blog/debug-500-errors-with-distributed-tracing ; https://playerzero.ai/resources/debugging-distributed-systems-in-production ; https://newsletter.signoz.io/p/how-to-read-distributed-traces-when ; https://www.vertexcybertech.com/blog/distributed-tracing
- Trace+log correlation: https://cloud.google.com/blog/products/devops-sre/using-cloud-trace-and-cloud-logging-for-root-cause-analysis (2024-01-13)
- MicroRCA lab numbers: https://inria.hal.science/hal-02441640/document ; realistic-benchmark collapse: https://dl.acm.org/doi/10.1145/3797100 (Proc. ACM Softw. Eng., 2026) ; causal RCA "how far are we": https://dl.acm.org/doi/10.1145/3691620.3695065 (ASE 2024) ; RCAEval: https://dl.acm.org/doi/10.1145/3701716.3715290 (WWW 2025 companion)
- DIFT survey (limits, 56× QEMU): https://dl.acm.org/doi/full/10.1145/3483790 (ACM CSUR 2021) ; TFA NDSS 2012: https://nsl.cs.columbia.edu/papers/2012/tfa.ndss12.pdf ; Iodine IEEE S&P 2019: https://store.computer.org/csdl/proceedings-article/sp/2019/666000a490/1dlwiZ3eWuQ ; HardTaint OOPSLA 2024: https://dl.acm.org/doi/10.1145/3689768 ; JetStream OSDI 2016: https://www.usenix.org/system/files/conference/osdi16/osdi16-quinn.pdf
- Perl taint: https://perldoc.perl.org/perlsec ; removal proposal: https://blogs.perl.org/users/neilb/2021/08/making-taint-support-optional-in-perl.html (2021-08-18)
- RARR (ACL 2023): https://aclanthology.org/2023.acl-long.910 (numbers verified in paper tables) ; ALCE (EMNLP 2023): https://arxiv.org/abs/2305.14627 ; attribution survey: https://aclanthology.org/2026.acl-long.1430.pdf (ACL 2026) ; FIDES: https://arxiv.org/html/2509.00765v1
- Datadog Watchdog RCA docs: https://docs.datadoghq.com/watchdog/rca.md ; scope FAQ: https://docs.datadoghq.com/watchdog/faq/root-cause-not-showing.md ; GA post: https://www.datadoghq.com/blog/datadog-watchdog-automated-root-cause-analysis ; Metric Correlations: https://www.datadoghq.com/blog/metric-correlations (2019-12-20)
- Honeycomb BubbleUp: https://docs.honeycomb.io/investigate/analyze/identify-outliers ; AI BubbleUp limits: https://www.honeycomb.io/blog/introducing-ai-bubbleup (2026-08-05)
- Pyrra: https://pyrra.dev/ ; https://github.com/pyrra-dev/pyrra
- git bisect: https://git-scm.com/docs/git-bisect ; kernel doctrine: http://git-scm.com/docs/git-bisect-lk2009 ; practice writeups: https://devopsmissions.com/articles/find-bad-commit-git-bisect ; https://blog.openreplay.com/git-bisect-find-bad-commit
- nix why-depends: https://nix.dev/manual/nix/2.28/command-ref/new-cli/nix3-why-depends
- Why/where-provenance: Buneman et al. 2000 https://page-one.springer.com/pdf/preview/10.1007/3-540-44503-X_20 ; DBNotes SIGMOD 2005: https://dl.acm.org/doi/10.1145/1066157.1066296 ; query-debugging demo (Tübingen 2022): https://db.cs.uni-tuebingen.de/publications/2022/how-where-and-why-data-provenance-improves-query-debugging--a-visual-demonstration-of-fine-grained-provenance-analysis-for-sql/how-where-why-data-provenance-improves-query-debugging.pdf ; "wrong transformations" trap: http://adrem.uantwerpen.be/sites/default/files/lin_final.pdf
