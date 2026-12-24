---
id: DOT-494
title: Platform and machine reference docs agent instructions pull from
status: To Do
created_date: 2026-12-24 22:34
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Agent instruction files in this repo and the fleet — `AGENTS.md` here, `AGENTS.md`/`CLAUDE.md`/`agent.md` in the ten repos `docs/AGENTIC-REPOS.md` counts — point agents at per-subject docs (`LANGUAGES.md`, `CROSS-PLATFORM.md`) but no per-platform or per-machine reference exists for an agent to read before acting on a given box. Machine-facing facts (package manager, ollama tag dialect, GPU memory posture, push/sudo permission posture) surface through incident prose or live probing, and `home/dotfiles/machines.yml` serves provisioning state, not agents.

Ship:

- Platform reference docs in root `docs/` (`LINUX.md`, `MAC_OS.md`, or the split the fleet survey supports), one per OS the fleet runs, carrying agent-facing platform facts with cited evidence.
- A machine-preferences layer carrying per-machine agent-facing facts; shape — per-machine docs, one `MACHINES.md`, or an agent-facing section beside `machines.yml` — is an open call settled with the author at implementation start.
- `AGENTS.md` pull-in hooks: the Conventions list references the new docs the way it references `LANGUAGES.md`, so an agent selects its platform/machine file by name.
- The cross-repo call recorded in `docs/AGENTIC-REPOS.md`: whether fleet agent instruction files reference these docs.

Constraints:

- Agent-facing documentation in root `docs/`, never chezmoi-deployed state: the machine-specific-literals rule (AGENTS.md § Machine-specific values) governs deployed files and does not change; these docs describe machines, they do not resolve values.
- Survey before writing: `docs/CROSS-PLATFORM.md`, `docs/MULTI-MACHINE.md`, `home/dotfiles/machines.yml`, and DOT-342 (the author-preference precedent) are read first; content moves or links, it does not fork into a second copy.
- Every fact lands with its evidence (probed or measured), per the verify-then-claim rule.
- Conventions discipline: one file per subject; every convention reachable from `AGENTS.md` (`tests/docs/test_conventions_referenced.py` stays green); plain-language writing rules apply.

Decision record: maintainer directed the per-platform/per-machine reference structure on the Languages pattern (`LINUX.md`, `MAC_OS.md`), 2026-12-24.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Platform reference docs exist in root `docs/`, one per fleet OS, each fact carrying its evidence
- [ ] #2 The machine-preferences layer exists and carries per-machine agent-facing facts; the shape decision is recorded in this task's final summary
- [ ] #3 `AGENTS.md` references the new docs by name per the Languages pattern, and `uv run --frozen pytest tests/docs/test_conventions_referenced.py -q` passes
- [ ] #4 The cross-repo reference question is answered and recorded in `docs/AGENTIC-REPOS.md` (referenced, or a decision not to, with reason)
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
