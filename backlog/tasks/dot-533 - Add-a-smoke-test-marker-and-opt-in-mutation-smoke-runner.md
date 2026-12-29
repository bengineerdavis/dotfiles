---
id: DOT-533
title: Add a smoke test marker and opt-in mutation-smoke runner
status: To Do
created_date: 2026-12-28 23:59
labels:
- testing
priority: low
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Mutation proof is manual (AGENTS § Prove the test fails; trailers enforced by
DOT-483). A per-commit mutation runner was rejected on measured cost (DOT-481:
scripts/ 2,557 mutants; 251-line module 281 mutants; focused tests 0.56s →
≈6.6 min per small module; full fast suite 195s → ≈138 h; mutmut could not
evaluate subprocess or importlib-loaded tests without harness changes).

There is no smoke test marker or suite today (only `llm_judge` and
`dotagents_cli` markers exist). An optional, opt-in mutation suite would let a
module be checked on demand without gating commits: a `smoke` selection of
tiny in-process tests plus a script that runs the mutation tool against one
module and its smoke tests.

Ship:

- A `smoke` pytest marker in `pyproject.toml` and an initial curated set of
  small, in-process tests on one module (worked example; `mutmut` requires
  direct package imports, not subprocess or importlib-loaded tests).
- `scripts/run-mutation-smoke.sh <module>` that runs the mutation tool
  (opt-in uvx/--with; not a project dependency) against that module and its
  smoke test selection, reporting surviving mutants without gating.
- An opt-in trigger documented: the local command, and optionally a
  `workflow_dispatch` only job (never automatic, never pre-push).

Constraints:

- Never a commit-msg or pre-push gate; the DOT-483 trailer hook stays the
  enforcement.
- No mutation tool dependency in the default environment; use uvx/--with.
- Smoke tests must import the target module under its package-qualified path
  so mutmut can match mutants (measured failure of both sampled modules).
- Start with one worked example; grow only when a module earns it.

Decision record 2026-12-27: approved optional next step from the session retro;
per-commit mutation runs remain rejected.

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A smoke pytest marker is registered and a named smoke selection runs in seconds on the worked-example module.
- [ ] #2 scripts/run-mutation-smoke.sh <module> runs the mutation tool on that module and its smoke tests without installing it as a project dependency, and reports survivors without failing the commit path.
- [ ] #3 The opt-in trigger is documented (local command and, if added, workflow_dispatch only); no commit-msg, pre-push or automatic CI path runs mutation.
- [ ] #4 The worked-example smoke tests import the target module under its package-qualified path so the mutation tool matches mutants.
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
