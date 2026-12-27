---
id: DOT-502
title: Close the force-push pattern hole in the agent configs
status: To Do
created_date: 2026-12-26 16:51
updated_date: 2026-12-26 16:57
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Two enforcement/robustness holes measured on 2026-12-26 during DOT-501's push work:

**The force-push deny patterns have a form hole** (roborev 1445/1446, High): the repo `opencode.jsonc` denies (`git push --force *`, `git push -f *`, `git push --force-with-lease *`, `git push --force-with-lease=*`) and `.claude/settings.json`'s argument-carrying forms all require a following argument, so `git push origin main --force` (the trailing-flag form) matches none of them and falls through to the autonomous profile's `git push *` allow — an unattended agent can rewrite published history with that form today (a *leading* flag like `git push --force origin main` is already denied everywhere — roborev 1457/1469). The bare `--force`/`-f` forms are missing from the OpenCode profiles while `.claude/settings.json` lines 172/174 already deny them; bare `--force-with-lease` is missing from Claude. Scope below is per-layer, not blanket.

Ship:

- Per-layer denies covering the forms each layer actually lacks: the bare `-f`/`--force` and bare `--force-with-lease` forms where missing (OpenCode profiles; Claude's bare `--force-with-lease`), and the argument-placement forms that no layer covers — the evading trailing-flag form is `git push origin main --force` (a *leading* flag like `git push --force origin main` is already covered by the existing `git push --force *` denies in every layer — roborev 1457), with regression cases in the permission-tier suites proving each previously-evading form resolves to deny while ordinary pushes keep their ask/allow behavior.
- An argument-placement audit that distinguishes **leading, trailing, and bare** flag placements per layer: enumerate the valid force-flag placements and record, per layer, which are covered and which are documented bypasses (prefix matching cannot see mid-string flags — if a placement is not expressible as a deny, the AGENTS.md convention warning stays and says so).

Constraints:

- Policy-path change: PR with human review, no self-merge.
- Preserve and regression-test Claude's existing bare `-f`/`--force` denies (lines 172/174) rather than re-adding them.
- Prefix matching cannot see mid-string flags; if a form is not expressible as a deny, record it as a documented bypass and keep the AGENTS.md convention warning (AGENTS.md § Pushing describes this exact hole, roborev 1445).

Decision record: maintainer directed the fix work 2026-12-26; the holes were measured by roborev 1445/1446, and the per-layer scoping came from roborev 1450's correction.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each force-push form that previously evaded the denies is denied in the layers that lacked it (bare forms in the OpenCode profiles; bare `--force-with-lease` in Claude; argument-placement forms per the audit), with regression cases in the permission-tier suites
- [ ] #2 The argument-placement audit exists: per layer, covered vs documented-bypass placements are recorded, and no ordinary push behavior changed (default asks, autonomous plain-punch allow regression-proven)
- [ ] #3 The regression suites run green with the new cases: `uv run --frozen pytest tests/permissions tests/policy -q` (the permission run must cover both OpenCode profiles and the Claude settings — roborev 1457; the test-llm extras are added only when the policy callers change)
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
