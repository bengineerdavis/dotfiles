---
id: DOT-408
title: Split the Ansible interface into package management (update) and app install
  and config (setup)
status: To Do
created_date: 2026-12-09 16:42
updated_date: 2026-12-17 05:32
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
<!-- SECTION:IMPLEMENTATION_NOTES:END -->
## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done
<!-- DOD:BEGIN -->
<!-- DOD:END -->
