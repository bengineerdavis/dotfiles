---
id: DOT-443
title: Background shell commands must begin with an explicit cd <dir> &&
status: Done
created_date: 2026-12-18 02:53
updated_date: 2026-12-18 02:55
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Background shell launches silently ignore the session workdir parameter, so a command meant for a worktree runs in the shared checkout. Three full-suite pytest runs on 2026-12-16 landed in ~/.local/share/chezmoi instead of .worktrees/mise-remove-whisperx; two were nearly reported as branch evidence before an lsof cwd check caught it (t:b56bb0b02917a578757a8f8d584881e4, t:9ad26186a6f7dc945e30b57d733f2192). Only an inline `cd <dir> &&` prefix produced the right cwd (verified via lsof -p <pid>).

Ship:

- AGENTS.md rule: any background shell command starts with an explicit `cd <dir> &&` — never rely on the workdir parameter
- Ops/verification guidance: confirm the spawned process cwd with `lsof -p <pid>` before treating run output as branch evidence

Constraints:

- Docs-only change (AGENTS.md + docs/); no code, no test harness changes
- Fold the related tool-economy nits if touched in the same doc pass: macOS `stat -f %Sm` needs `-t` format string, and a typo'd probe path consumes pytest args as path filters

Decision record: Session retro 2026-12-17 (whisperx/DOT-280 session): corrupted-evidence class, High severity.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 AGENTS.md carries the explicit cd rule for background shell commands in a visible section (grep finds it)
- [ ] #2 The rule names the failure mode (workdir param ignored) and the verification step (lsof -p <pid>)
- [ ] #3 skillet validate . exits 0 and the doc-link/doc-integrity tests stay green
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
