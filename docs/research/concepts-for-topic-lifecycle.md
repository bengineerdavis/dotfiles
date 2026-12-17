# Concepts for a two-verb topic lifecycle: provisioning systems and Python's object vocabulary

Research recorded 2026-12-17, as the third evidence file for DOT-408
(update-vs-setup split). It is a concepts survey: what established
provisioning systems and Python's object-oriented vocabulary can inform about
the interface being designed — install = create + configure (idempotent, safe
anytime), upgrade = refresh-installed-only (never creating missing state,
reporting skips), a machine-level topic enabled/disabled state, and one shared
check-classify-report mechanism. Every quote was pulled from the cited primary
source on 2026-12-16 by a research agent; "pointer only" marks a claim that
could not be quote-verified. Companion files:
`ansible-topic-lifecycle-repo-census.md` (what trusted fleets do) and
`dotfiles-repo-setup-vs-update-census.md` (what trusted dotfiles repos do);
this file is the vocabulary the ADR round can name these designs with.

## A. Convergence and desired state

**1. Promise theory / convergence (Burgess, CFEngine).** "Every promise… is
continuously verified and maintained. It is not a one-off operation, but a
self-repairing process should anything deviate… This is known as
*convergence*" — contrasted with tools that "roll out an image… once and hope
for the best" (docs.cfengine.com/docs/3.27/overview). `cf-promises` checks
policy code and "does not execute any promises"
(docs.cfengine.com/docs/lts/reference/components/cf-promises/).
→ **Informs:** install is a promise ("present and configured"), safe anytime
because it converges rather than updates; the check verb is cf-promises-like
(validate, don't execute); "upgrade" is the one-shot-update shape Burgess's
model deliberately demotes.

**2. Puppet RAL: declaration vs provider; observe vs act.** `puppet resource`
—"The resource abstraction layer shell… converting current system state into
Puppet code, along with some ability to modify the current state using
Puppet's RAL" (puppet-resource(8),
manpages.debian.org/trixie/puppet-agent/puppet-resource.8.en.html);
`--noop`: "no-op or dry-run mode… seeing what changes Puppet would make
without actually executing the changes" (puppet-agent(8)). An `audit`
metaparameter also exists for observe-without-change (pointer only:
puppet.com JS-rendered, not quote-verified).
→ **Informs:** the observe/act split has a tool shape: a read verb (our
check/classify), a report-only mode, and a declaration layer that says *what*
while providers decide *how* — topic files keep the "what", the router is the
dispatcher.

**3. Chef: converge, resource actions, why-run.** "converge phase" is the
official name for the run stage that configures the node
(docs.chef.io/resources/); the `:nothing` action — "This resource block
doesn't act unless notified by another resource" (same page); why-run: "a type
of Chef Infra Client run that does everything except modify the system"
(docs.chef.io/client/18/reference/ctl_chef_client, `-W, --why-run`).
→ **Informs:** `:nothing` is precedent for an action that declines when not
triggered — upgrade's skip-if-absent is that shape; why-run is exactly a
check-classify-report: everything up to the point of change, then report.

**4. Terraform/OpenTofu: plan, refresh-only, lifecycle, data sources.**
`terraform plan` "creates an execution plan with a preview of the changes"
(developer.hashicorp.com/terraform/cli/commands/plan); refresh-only mode
"creates a plan whose goal is only to update the Terraform state… to match
changes made to remote objects outside of Terraform" (same page). Lifecycle:
"`prevent_destroy`… Terraform rejects plans that would destroy the… object and
returns an error"; also `create_before_destroy`, `ignore_changes`
(developer.hashicorp.com/terraform/language/meta-arguments/lifecycle). Data
sources "fetch data from the provider, but do not create or modify resources"
(developer.hashicorp.com/terraform/language/data-sources).
→ **Informs:** plan is the canonical report-not-apply (check and apply are
separate verbs); `-refresh-only` is the closest published analog to upgrade's
contract — reconcile records with reality, propose nothing new;
`prevent_destroy` shows a refusal guard as declared policy next to the
resource; data sources are the read-only half of the language.

## B. Unit / enable semantics

**5. systemd enabled-vs-active.** `is-active`: "Check whether any of the
specified units are active (i.e. running)"; `is-enabled`: "Checks whether any
of the specified unit files are enabled", with a named state vocabulary —
`enabled` (via `.wants/` symlinks), `disabled` ("not enabled, but contains an
[Install] section with installation instructions"), `static`, `masked`
(freedesktop.org/software/systemd/man/latest/systemctl.html). Enablement is
declared in `[Install]` (`WantedBy=`) — boot-time membership, orthogonal to
runtime state (freedesktop.org/.../systemd.unit.html).
→ **Informs:** topic-state as two axes: enabled/disabled (recorded membership
choice) vs applied/present (what install did); `disabled` is a first-class
named state, not "merely not enabled".

**6. Debian update-rc.d / systemctl disable.** `update-rc.d` "updates the
System V style init script links /etc/rc\<N\>.d/NNname" — enable/disable
manipulates recorded links
(manpages.debian.org/trixie/init-system-helpers/update-rc.d.8.en.html).
`systemctl disable` "removes all symlinks… from the unit configuration
directory… does not implicitly stop the units that are being disabled"
(freedesktop.org/.../systemctl.html).
→ **Informs:** disabled is a recorded choice, not a run result: disable
removes the machine's opt-in but leaves installed state untouched — topic
disable should leave installed artifacts alone (which run-role.sh's
disable-alongside-remove split already does).

## C. Verb semantics from protocols

**7. RFC 9110 / RFC 5789.** Safe methods: "essentially read-only" (RFC 9110
§9.2.1); idempotent: "the intended effect… of multiple identical requests… is
the same as… a single such request… PUT, DELETE, and safe request methods are
idempotent" (§9.2.2); PUT: "requests that the state of the target resource be
created or replaced" (§9.3.4). PATCH: "If the Request-URI does not point to an
existing resource, the server MAY create a new resource, depending on the
patch document type… and permissions" (RFC 5789 §2), and its status guidance:
"Resource not found: Can be specified with a 404… when the client attempted to
apply a patch document to a non-existent resource, but the patch document
chosen cannot be applied to a non-existent resource" (RFC 5789 §2.2). 409:
"the request could not be completed due to a conflict with the current state
of the target resource" (RFC 9110 §15.5.10).
→ **Informs:** install = **PUT** (create-or-replace, idempotent — "safe
anytime" is a defined protocol property, not an aspiration); upgrade =
**PATCH in its strict dialect**: act only on an existing resource, answer
404-shaped skip when absent, *declining the RFC's "MAY create" branch* (the
RFC permits creation; our upgrade must not take it — the ADR can cite the
escape hatch it deliberately refuses); check = a safe method; 409 = acting
against contradictory state (configure-without-install, upgrade on a
disabled-and-never-installed topic).

**8. CRUD as the minimal verb set.** The repo invariant: "Any state a topic
creates in `bootstrap.yaml`, `prerequisites.yaml`, `install.yaml`, or
`upgrade.yaml` must have a matching teardown in `remove.yaml`" (docs/TOPICS.md
as quoted in docs/CRUD-AUDIT.md — file read 2026-12-16; the audit also shows
remove sometimes broader than install, which is fine). CRUD is commonly
attributed to James Martin, *Managing the Data-base Environment*
(Prentice-Hall, 1983) — book record: archive.org/details/managingdatabase00mart;
ACM record: dl.acm.org/doi/10.5555/538746.
→ **Informs:** install=C, check=R, upgrade=U, remove=D: the two-verb
interface is a deliberate 2-of-4 subset; the repo's invariant already forces D
for every C, and upgrade is the verb CRUD defines that convergence tools
rarely name — hence its need for the RFC 9110/PATCH contract to not collapse
into install.

## D. Python object vocabulary

**9. Two-phase init: construct, then load.** No official docs rule says
"__init__ must not do I/O"; the convention is instantiated in stdlib and major
libraries: `ConfigParser` constructs empty, then `read(filenames)` does
"Attempt to read and parse an iterable of filenames, returning a list of
filenames which were successfully parsed" — the loader returns a *report* of
what it consumed (docs.python.org/3/library/configparser.html). SQLAlchemy's
`Session.__init__` takes only configuration; acquisition is a separate
`refresh()` — "Expire and refresh attributes on the given instance"
(docs.sqlalchemy.org/en/20/orm/session_api.html).
→ **Informs:** topics built cheaply from topic.yml; install/upgrade do the
I/O and return what-they-touched; "refresh" already means *re-read what
exists* — a natural name for upgrade if the ADR round revisits verb names.

**10. typing.Protocol / PEP 544.** Structural subtyping: "an object that has
certain properties is treated independently of its actual runtime class";
protocols are checked by member presence, not inheritance
(peps.python.org/pep-0544/).
→ **Informs:** the uniform per-topic file layout is a protocol satisfied by
shape, no base class; the structure test (interview decision 8) is the
protocol check — a topic that claims upgrade must *have* `tasks/upgrade.yaml`.

**11. abc.ABC / @abstractmethod.** "A class that has a metaclass derived from
ABCMeta cannot be instantiated unless all of its abstract methods and
properties are overridden" (docs.python.org/3/library/abc.html).
→ **Informs:** fail-at-construction enforcement: the bootstrap dependency
check refuses at validation time, before any task runs — not mid-apply.

**12. Template Method.** "defines the skeleton of an algorithm in the
superclass but lets subclasses override specific steps of the algorithm
without changing its structure" (refactoring.guru/design-patterns/template-method
— secondary, as permitted; original: Gamma, Helm, Johnson, Vlissides, *Design
Patterns* (1994), ch. 3.8).
→ **Informs:** the six-file router is the skeleton, per-topic phase files the
hooks; the pattern's partial-hook trade-off argues for `:nothing`-style
defaults at the skeleton level rather than per-topic improvisation.

**13. Mixins and cooperative multiple inheritance.** `super()`'s documented
second use case is "to support cooperative multiple inheritance in a dynamic
execution environment" (docs.python.org/3/library/functions.html#super).
→ **Informs:** the shared guard (interview decision 9) is a mixin/role
included across topics — one definition on every topic's chain, the same
single-definition property MRO linearization guarantees.

**14. Context managers / PEP 343.** "adds a new statement 'with'… to make it
possible to factor out standard uses of try/finally"; "context managers
provide `__enter__()` and `__exit__()` methods that are invoked on entry to
and exit from the body" (peps.python.org/pep-0343/, Abstract).
→ **Informs:** TOPICS.md's create/teardown pairing (see #8) is the same
paired-entry/exit discipline: the pairing is a protocol requirement on the
topic's shape, not a runtime courtesy.

**15. SQLAlchemy session object states.** The glossary defines a named
four-state machine, each state defined by predicate and transition:
`transient` — "a new object that doesn't have any database identity and has
not been associated with a session yet. When the object is added to the
session, it moves to the pending state"; then `pending` → `persistent` after
flush; `detached` (docs.sqlalchemy.org/en/20/glossary.html).
→ **Informs:** topic-state as a small *named* machine (enabled/disabled)
rather than ad-hoc booleans; SQLAlchemy adds a state only when it has a
distinct predicate and transitions — so "provisioned but stale" earns
existence only if it has its own transition path, otherwise it is a derived
observation (the check's output), not state.

**16. Pydantic validators / model_config.** "In addition to Pydantic's
built-in validation capabilities, you can leverage custom validators at the
field and model levels to enforce more complex constraints"
(docs.pydantic.dev/latest/concepts/validators/).
→ **Informs:** interview decision 6 — a topic.yml field has no behavior until
a declared consumer (validator/router hook) exists; unconsumed fields are
inert data.

## E. Version pinning as a contract

**17. pip constraints files.** "Constraints files are requirements files that
only control which version of a requirement is installed, not whether it is
installed or not… Including a package in a constraints file does not trigger
installation of the package" (pip.pypa.io/en/stable/user_guide/, Constraints
Files); since the 20.3 resolver, "Constraints don't override the existing
requirements; they simply constrain what versions are visible as input to the
resolver" (same page).
→ **Informs:** the pin-vs-`@latest` mismatch (DOT-410/DOT-414) resolves by
role separation: the mise pin is the constraints file (owns the version,
installs nothing); the task surfaces saying `@latest` are the requirements
files (decide whether installed, defer version) — three surfaces can keep
referencing the tool while one source governs its version.

## Synthesis: the five concepts carrying the most design weight

**(1) Convergence/promise (CFEngine)** gives install its license to be safe
anytime — a declared promise continuously re-checkable, not a one-shot update,
which also demotes upgrade from primary verb to a specialized one. **(2) The
report-before-apply family (Chef why-run, Puppet noop, Terraform plan)** shows
all three mature tools ship exactly one shared report-only mechanism — strong
precedent for a single check-classify-report guard instead of per-verb dry
runs. **(3) systemd's enabled-vs-active** is a battle-tested two-axis model
recording a deliberate membership choice separately from present/running
state, including `disable`'s documented "does not stop" semantics. **(4) The
RFC 9110/5789 method taxonomy** supplies precise, citable verb contracts:
install=PUT (idempotent create-or-replace), upgrade=PATCH constrained to its
404-on-absent dialect and declining the RFC's MAY-create escape hatch,
check=safe, 409 for contradictory state. **(5) pip constraints files**
dissolve the pin-vs-`@latest` mismatch with exact published wording — a
version source that controls *which* version, never *whether* installed. The
Python vocabulary (two-phase init, Protocol, ABC, SQLAlchemy states, pydantic)
matters mostly as design hygiene — structure test, bootstrap fail-fast, named
topic states, no-field-without-consumer — load-bearing for implementation,
less decisive for the ADR's verb semantics.
