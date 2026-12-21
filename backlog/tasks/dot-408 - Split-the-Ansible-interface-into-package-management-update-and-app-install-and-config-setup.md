---
id: DOT-408
title: Split the Ansible interface into package management (update) and app install
  and config (setup)
status: To Do
created_date: 2026-12-09 16:42
updated_date: 2026-12-18 16:29
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Every apps topic mixes two concerns in one run: setting an app up (install plus config) and updating what is already installed (package management). update.sh drives the parent playbook with upgrade tags, and topics gate install-only and config-only tasks with tags like [dotagents_skills, upgrade], so an update run also performs setup work. Measured 2026-12-09: an apps/dotagents run failed in client plugin wiring, a setup concern, and aborted the whole update; skipping had to be built per topic by hand (DOT-341). There is no interface-level rule for what a run may skip, what must fail, and which verbs exist.

Ship:

- A decision record in backlog/decisions/ that defines the split: the verb set (setup vs update, or better names), the entry point that drives each verb, and what each verb runs inside a topic.
- The topic interface (topic.yml schema, role task layout, tags) expresses the split, so an update run only updates what is installed and a setup run installs and configures.
- An interface-level failure policy replaces per-topic ad hoc handling: which failures skip an item and continue, which abort the run.
- Follow-on per-topic migration tasks cut from the decision record; migrating every topic is too large for this task.

Constraints:

- Decisions to settle with the author before implementation (owner: author; safe default: keep tags, add no new tooling): verb names; whether the split rides tags, separate task files, or topic.yml lifecycle fields; where mise-managed tools sit relative to package management; the failure policy per verb; how the future topic CLI (docs/ROADMAP-topic-cli.md) takes over the entry points.
- Keep the one-concern-per-layer rule: chezmoi owns dotfiles and symlinks, Ansible owns package installs and system state (AGENTS.md).
- Per-OS package managers stay guarded in-task; a cross-platform topic must not declare homebrew in topic_requires (CONTRIBUTING rule 2).
- update.sh behavior does not change until the split has working entry points; existing tags keep working during migration.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The decision record exists in backlog/decisions/ and names the verb set, the entry point per verb, and what each verb runs inside a topic
- [ ] #2 A tagged update run on a migrated topic performs only package-management tasks; install and config tasks run only under the setup verb
- [ ] #3 The failure policy is declared at the interface level, so a topic cannot invent its own skip-versus-abort rule
- [ ] #4 Follow-on migration tasks exist for the topic families, each with its own done condition
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->
2026-12-16 interview, nine decisions settled but held as PROVISIONAL pending research: (1) keep install/upgrade tag names, define semantics; install = create+configure, upgrade = refresh-only; (2) upgrade never creates missing state, reports it; (3) the [install, upgrade] double-tag carve-out complies via fact-gated presence checks (probe once into a fact, gate each task, report absents); (4) four failure classes — optional-client absent skip+report, declined-by-flag skip+report, missing dependency owned elsewhere abort, real error abort; (5) entry points unchanged (update.sh upgrade-only, provision converge, run-role verbs stand); (6) no topic.yml schema field now, structure test instead; (7) mise tools are package management; (8) the uniform six-file layout becomes a documented, test-enforced contract; (9) the probe/classify/report mechanism promotes from dotagents into roles/guards/. Evidence-base ruling from the author: the decision record must cite community-trusted repositories measured at source, NOT style guides (Computacenter, Red Hat CoP excluded from evidence). Research file: ~/.cache/tmp/opencode/research-ansible-repo-evidence.md (repo census); earlier scratch ~/.cache/tmp/opencode/research-ansible-lifecycle-conventions.md stays as background only. DECISION RECORD AND FOLLOW-ON MIGRATION TASKS DEFERRED — the author keeps the current interface for now and returns via the backlog; ADRs to be recorded when the research lands.
2026-12-16 repo census landed and verified: ~/.cache/tmp/opencode/research-ansible-repo-evidence.md (scratch, volatile — re-verify before citing at ADR time). ~770 roles measured across 7 trusted fleets by listing artifacts, not memory: geerlingguy 78 active, debops 210, kubespray 99 role mains, dev-sec 13, robertdebock/buluma 217/231, OndrejHome 11 (corrected from assumed ~100), prometheus-community 24. Findings: no fleet splits roles by lifecycle phase files; zero tasks/upgrade.yml anywhere. Three layouts recur: monolithic main + OS dispatch, no tags (geerlingguy, robertdebock/buluma, OndrejHome); feature-split with hierarchical role::<role>:<phase> tags, upgrade only as host-level playbooks (debops); named phase includes preflight/install/configure/run with phase tags on the include directives (prometheus-community — closest existing shape to our six-file layout, minus bootstrap/upgrade/remove). Upgrade-never-creates-plus-report: NO prior art in any fleet — kubespray scopes upgrade in prose and gates preconditions with fail:; debops runs dist-upgrade playbooks; the one presence-gated upgrade role (robertdebock/buluma, "only if installed otherwise do nothing") NO-OPS as written — its probe task lacks register:, so the upgrade always skips, and its molecule test only pings (verified 2026-12-16 against raw tasks/main.yml in both repos). Corollaries for the nine provisional decisions: the six-file layout is novel, not community-derivable — decision 8 (structure test) is what makes it real rather than convention; decisions 1-3 have no prior art to adopt and stand as our own design; decision 9 (shared guard) is also novel, built from our own working dotagents copy. ADR round remains deferred by the author.
2026-12-17 second census landed (dotfiles repos, verified): ~/.cache/tmp/opencode/research-dotfiles-repo-evidence.md. Five trusted repos measured at source — holman (7,800 stars, 12 topic dirs, 1 install.sh), thoughtbot (8,176, rcm), mathiasbynens (31,528, flat), jessfraz (3,569, now Nix flake/make — Dockerfile era gone), alrra (1,543, per-area installers). Findings: none separates install from update at topic granularity; every update path re-runs the installer and creates state (holman bin/dot calls script/install + brew upgrade; alrra per-area main() always runs install-update-upgrade — verified against raw files by the main session); the only update-named script (alrra update_content.sh) refreshes only the git checkout; skip-reporting null in all five. Premise corrections: sindresorhus/dotfiles is 404; jessfraz no longer Dockerfile-based. Corollary: the fleet upgrade-never-creates rule is stricter than anything measured in either census; the transferable idea from dotfiles repos is guarded re-runnable per-topic entry points, not the split itself. Evidence now persisted in the repo on branch dot-408-research / PR #219: docs/research/ansible-topic-lifecycle-repo-census.md and docs/research/dotfiles-repo-setup-vs-update-census.md. ADR round remains deferred with the author.
2026-12-17 third evidence file landed and merged: docs/research/concepts-for-topic-lifecycle.md (PR #224). Seventeen primary-source concepts for the ADR round; the five carrying design weight: convergence/promise (CFEngine) licenses install as safe-anytime; the report-before-apply family (Chef why-run, Puppet noop, Terraform plan) is precedent for one shared check-classify-report guard; systemd enabled-vs-active models topic-state two-axis with documented disable-leaves-state-alone semantics; RFC 9110/5789 gives install=PUT, upgrade=PATCH-declining-MAY-create verb contracts; pip constraints wording resolves the pin-vs-@latest role split (informs DOT-410/DOT-414: the mise pin is the constraints file, the @latest task surfaces are requirements files). Evidence set complete: three files under docs/research/ merged via PR #219 and #224. ADR round remains deferred with the author.
AUTHOR RULINGS 2026-12-18, amending the provisional decisions: (4) failure policy amended — a failing topic takes down only that topic and its dependencies/dependents; the rest of an update or install run continues. Interface-level rule, needs per-topic rescue/isolation in the parent playbook. (5) entry points amended — a user-facing script interface is wanted: setup, update, upgrade, uninstall, whole fleet or one specific topic, easy for the author as a user, later informing the topical CLI. update.sh was acting as an overloaded cheap full-playbook runner; the interface work is queued as its own task with best-practices research (extends the two merged censuses, which measured setup-vs-update but not uninstall or per-topic verbs). (6) pre-flight prerequisites work or fail immediately — no silent skips on a provisioned machine; implemented on PR #225. The never-provisioned bootstrap case still skips, visibly, so first provisioning keeps working.
<!-- SECTION:IMPLEMENTATION_NOTES:END -->
## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done
<!-- DOD:BEGIN -->
<!-- DOD:END -->
