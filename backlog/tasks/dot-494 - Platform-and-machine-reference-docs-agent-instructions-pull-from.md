---
id: DOT-494
title: Platform and machine reference docs agent instructions pull from
status: To Do
created_date: 2026-12-24 22:34
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Agent instruction files in this repo and the fleet point agents at per-subject docs (`LANGUAGES.md`, `CROSS-PLATFORM.md`) but no per-platform or per-machine reference exists for an agent to read before acting on a given box; machine-facing facts surface through incident prose or live probing, and `machines.yml` serves provisioning state, not agents. The 2026-12-24 grilling session (subagent-mediated, maintainer answering) settled the design; the decisions below are its record.

Ship:

- Platform reference docs in root `docs/` — `LINUX.md` (Debian/Ubuntu family) and `MAC_OS.md` — agent-facing platform facts on the Languages pattern; every asserted fact carries its measured date, the inline re-check command that produced it, and the re-check triggers (contradiction by live probe, tool upgrade, quarter boundary) per the `docs/REFERENCES.md` pattern.
- `AGENTS.md` pull-in: § Conventions bullets naming both platform docs and the local environment file, so an agent selects its platform file and knows where per-clone truth lives.
- The local environment layer: committed `.environment.sample.toml` + gitignored `.environment.toml` per clone — per-clone machine facts (hostname cross-check, hardware, tool states, judge-pool pointer, permission posture), agent-readable, never committed, fail-closed ask when missing. No committed machine doc; the file points at existing local state rather than duplicating it.
- `AGENTS.md` § Models migration: author policy and general tool rules stay; the build-tag dialect moves to the platform docs as an environment-general probe recipe; the memory-posture rule stays outcome-level, its figure moves local; DOT-342 proceeds untouched in `AGENTS.md`.
- The cross-repo calls recorded in `docs/AGENTIC-REPOS.md` against a re-run survey defined per `docs/LAYOUT.md`'s taxonomy — covering both machines' transitional states (this machine: `~/code/projects/…`; the Mac: `~/code/personal/…`), neither root treated as fleet-wide: no path references from fleet repos into this checkout; stamped projects get the convention via the template stamp; linked tasks created — the `apt-N` task in agentic-project-template (L2 hook + seeded stub + seam), the copier-cat CCC task with its decision-record dependency, the llocal-labs bootstrap + research task, and a `ROADMAP.md` ref-link to the SCS record.

Constraints:

- The environment-general test (`docs/MULTI-MACHINE.md`) governs every committed line: platform docs stay per-OS and environment-general; machine-keyed content commits only where the key passes spec § Data's string test AND the content is writable by a reader ignorant of the author's machines; spec § Data stays the floor. DOT-180's non-reproduction rule binds all machine-identity prose.
- Nothing personal is stamped: template work carries convention + generic best-practice starter content only; author-fleet content stays chezmoi-side.
- `machines.yml` stays provisioning-only; DOT-168/169 bound what the local file may hold; no duplication of function or purpose across files — pointers, not copies.
- Freshness per `docs/REFERENCES.md`: measured date + inline re-check command + event-driven triggers; no new cadence machinery, no CI check.
- Outcome-level wording (rule + outcome + stable reason, labeled record-rows over narrative) is a design constraint of every doc this task writes, so future semantic merges resolve meaning, not bytes.
- Builds route out: semantic-merge tooling is recorded where its lineage owns it (copier-cat), not built here; DOT-463 owns the placement/router policy — this task records a pointer, not a ruling.

Decision record: maintainer approved the full design through the 2026-12-24 grilling session (five rounds, sixteen questions) — environment-general privacy bar; assert+probe fact style with REFERENCES.md freshness; gitignored `.environment.toml`, no MACHINES.md; § Models trichotomy; template-stamp distribution; shape-(a) linked-task mechanics; SCS routing to copier-cat with llocal-labs research feeding it; DOT-463 extended to own placement + router + measurement.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Platform docs (`LINUX.md`, `MAC_OS.md`) exist in root `docs/` with dated, re-checkable facts (assert stable per-OS facts; probe recipes for machine-varying values)
- [ ] #2 The local environment layer exists — committed `.environment.sample.toml`, the gitignored `.environment.toml` pattern, the § Conventions bullet — and no committed machine doc was created
- [ ] #3 `AGENTS.md` references both platform docs and the environment file per the Languages pattern, and the § Models migration landed; `uv run --frozen pytest tests/docs/test_conventions_referenced.py -q` passes
- [ ] #4 Cross-repo calls recorded in `docs/AGENTIC-REPOS.md` against a re-run survey, and the linked tasks exist: `apt-N` (template), the copier-cat CCC task with its decision-record dependency, the llocal-labs bootstrap + research task, with the `ROADMAP.md` ref-link
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->
2026-12-24 closeout probe: the agentic-project-template checkout is measured ahead 24 / behind 71 of origin with an untracked in-flight task file (`apt-40`) — reconcile it before creating the linked `apt-N` task there; its creation is deferred, not abandoned (AC #4 still requires it).
<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done
<!-- DOD:BEGIN -->
<!-- DOD:END -->
