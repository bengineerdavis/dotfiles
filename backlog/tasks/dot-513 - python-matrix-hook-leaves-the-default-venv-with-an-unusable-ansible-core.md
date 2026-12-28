---
id: DOT-513
title: python-matrix hook leaves the default venv with an unusable ansible-core
status: To Do
created_date: 2026-12-27 21:43
updated_date: 2026-12-28 00:51
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Measured 2026-12-27 (~09:57, this machine): after a pre-push python-matrix
run, the worktree's default venv carried ansible-core 2.21.5, which crashes
at import on Python 3.15 (`module 'dataclasses' has no attribute
'_is_type'`) and shadows the working mise-installed ansible on PATH. Every
later ansible-dependent test in that worktree fails until a manual
`uv pip uninstall ansible-core ansible-compat`; 13 spurious suite failures
and a diagnosis cycle were spent on it.

Ship:

- the python-matrix hook (prek.toml `python-matrix` + its runner) leaves the
  default venv usable after a run: the ansible extra is excluded from the
  default sync, or the pre-hook venv state is restored afterwards
- a repeatable post-run probe exercising the interface that actually failed:
  when the venv contains Ansible, run `.venv/bin/ansible-playbook --version`
  (or import `ansible.cli.playbook`) directly and fail on a present-but-
  broken install — a bare `import ansible` does not reach the CLI import
  graph where the `_is_type` failure lives (roborev review 1596). The probe
  must not itself sync the environment (`uv run --frozen --no-sync`)

Constraints:

- machine-venv state is never trunk red: no EXPECTED_FAILURES entries and no
  AGENTS.md § Known failures rows for this (spec.md; AGENTS.md)
- the hook's per-interpreter matrix envs stay intact; only the default
  venv's post-run state is in scope
- the reproduction and diagnosis live in the 2026-12-27 session log; the
  failure signature is `AttributeError: module 'dataclasses' has no
  attribute '_is_type'` from `.venv/bin/ansible-playbook`
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 after any pre-push python-matrix run, the worktree's default venv either has no ansible packages or a working one — a broken ansible-core that shadows the mise install no longer survives the run
- [ ] #2 the failure mode is reproduced once deliberately and the fix is seen to change it, with Mutation:/Failing-test: trailers if a test path changes
- [ ] #3 the repeatable probe is delivered as part of the fix: when the venv contains Ansible it runs `.venv/bin/ansible-playbook --version` (or imports `ansible.cli.playbook`) via the venv Python or `uv run --frozen --no-sync`, accepting an absent or working install and failing against the original present-but-broken one
- [ ] #4 no EXPECTED_FAILURES or AGENTS.md known-failures entries are added for the venv state (machine state is never trunk red)
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->
Cross-reference 2026-12-27 retro item 2: the fresh-worktree Python 3.15 / ansible-core 2.21.5 breakage is this task's scope; no duplicate task filed. Handoff evidence: .venv CPython 3.15.3 crashed .venv/bin/ansible-playbook with AttributeError dataclasses._is_type; host mise Ansible (Python 3.14) passed 3/3; DOT-456 matrix and DOT-371 context.
<!-- SECTION:IMPLEMENTATION_NOTES:END -->
## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done
<!-- DOD:BEGIN -->
<!-- DOD:END -->
