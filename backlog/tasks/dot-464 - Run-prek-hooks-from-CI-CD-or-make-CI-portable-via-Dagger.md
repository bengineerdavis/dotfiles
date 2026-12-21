---
id: DOT-464
title: Run prek hooks from CI/CD or make CI portable via Dagger
status: To Do
created_date: 2026-12-21 02:18
labels:
- ci
- hooks
- research
- group:branch-sync-ci-gate
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: the prek roborev gates from dotfiles PR #229 run only as local git hooks, so they are skippable and prek's pre-push stage sees only the first pushed ref (prek #2842). Author direction 2026-12-18: prek should be called from CI/CD, or CI should be portable via a tool like Dagger. DOT-337 already evaluates Dagger for local CI parity; this task covers running the hooks in CI and the portable-CI route without duplicating DOT-337.

Ship:

- A research-best-practices evaluation of running prek hooks in GitHub Actions (e.g. prek run over the pushed range) versus a Dagger-defined portable CI that invokes the same prek.toml/hooks, weighing against DOT-337's Dagger evaluation.
- A named decision/ADR with rejected options (e.g. GitHub Actions calling prek; Dagger local+CI; pre-commit.ci).
- If adopted, one CI/CLI entry point that invokes the hook definitions rather than duplicating their commands, and covers refs beyond the single local pre-push ref.

Constraints:

- Coordinate with DOT-337 so Dagger is evaluated once, not twice.
- Do not turn prek into a second CI definition; the workflow and portable entry must share one source of hook commands.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Evaluation ranks at least three options, including calling prek from GitHub Actions and a Dagger-based portable CI, with measured costs.
- [ ] #2 Decision recorded (ADR or task decision) naming rejected options.
- [ ] #3 If adopted, one CI entry point runs the prek hooks and covers multi-ref pushes.
- [ ] #4 DOT-337 is linked and the Dagger evaluation is shared, not duplicated.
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
