---
id: DOT-530
title: Migrate this repo onto the agentic-project-template layer via copier
status: To Do
created_date: 2026-12-28 19:42
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

ROADMAP.md § Migrating this repo onto the project templates warns that ancillary fixes here risk colliding with a restamp that was never scheduled. The agentic-project-template layer now exists, is copier-based, and carries the task and orchestration conventions this repo already runs on; backlog-md-py-demo (prepped 2026-12-28, its TASK-3) is the worked example at demo scale. The migration has never been scheduled as a task with a done-condition.

Ship:

- a reconciliation inventory mapping what this repo carries (AGENTS.md, spec.md, PRD.md, PROCESS.md, TRUST-LADDER.md, hook config, backlog conventions) against what the layer stamps, each item marked keep-ours, adopt-theirs, or conflict-with-reason
- the copier stamp onto this repo through the layer's existing-project path
- each conflict resolved deliberately and recorded: the .lore.md rewrite churn, the DOT-353 checkActiveBranches repair, prek versus any hooks the layer ships
- the ROADMAP § Migrating line retired once the migration exists
- the APT-side coordination task queued in agentic-project-template's own backlog, its id recorded in this task's notes

Constraints:

- chezmoi apply stays main-only; the migration branch is no exception
- the chezmoi-format template (HANDOFF-chezmoi-template.md, option D) is a separate deliverable, not blocked on this task
- worktree and branch per the house rules; policy paths are touched, so PR with human review
- agentic-project-template's queue was 26 ahead and 71 behind on 2026-12-28 — its tree must be reconciled before its task is queued

Agreed with the maintainer 2026-12-28: prep the demo first, then task this migration; the APT-side task follows that repo's reconciliation.

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [ ] #1 the reconciliation inventory covers every root governance file and docs/ file that the layer also stamps, each marked keep-ours, adopt-theirs, or conflict
- [ ] #2 the stamp ran and git diff main...HEAD touches only layer-owned paths, with no chezmoi payload changes
- [ ] #3 from the migrated worktree, `chezmoi -S "$PWD" diff --use-builtin-diff` shows no unintended payload drift (czd reads the shared checkout, so it cannot verify a worktree branch; plain `chezmoi status` prints status entries, not a unified diff, and is not an equivalent fallback)
- [ ] #4 uv run --frozen pytest tests tools -q matches the known-failures baseline in AGENTS.md
- [ ] #5 skillet validate . exits 0
- [ ] #6 the ROADMAP migration line is retired or points at this task
- [ ] #7 the APT task id is recorded in this task's implementation notes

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
