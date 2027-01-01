---
id: DOT-540
title: Update tox.toml to the specific python versions this repo supports for its use case
status: To Do
created_date: 2027-01-01 05:19
labels:
  - python
  - tox
priority: medium
dependencies:
  - DOT-531
updated_date: 2027-01-01 05:25
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

Why: the ansible constraint (ansible-core 2.21.5 in the test-vm group breaks on 3.15 - DOT-531) and the runtime pin (.python-version = 3.14.8) changed which python versions the repo actually runs its tooling on, while tox.toml still checks 3.12, 3.13, 3.14 and 3.15 as a blanket claim. The matrix proves the suite runs on every version it names; the named set should be the versions the repo actually supports for its use case, not the largest set that happens to pass (today the 3.15 env only passes because the tox environments carry no ansible and resolve the pipx-ansible 2.22.1 controller).

Ship:

- tox.toml env_list updated to the settled version set, with the reasoning recorded beside the env_list - why each version is in or out, dated.
- The matrix green after the change, measured by the same command the pre-push hook runs.
- docs/PYTHON.md's version claims agree with the tox env_list: the floor (requires-python >= 3.12), the runtime policy, and the matrix named in one place each and cross-checked by a test.

Constraints:

- ansible-core 2.21.5 breaks on 3.15 until a 3.15-compatible release ships (DOT-531); the test-vm group's python ceiling follows ansible-core, not this task.
- The matrix keeps testing the declared floor: requires-python is >= 3.12, so 3.12 stays in unless the floor moves in the same change.
- The pre-push hook runs the matrix; keep the cost within the measured budget (the four envs ran 8m17s against 7m22s for one - the interpreters are the cheap part).
- A change to the pre-push gate's behavior is a gate change: PR and human review, no self-merge.

Decision record: author directed 2026-12-31: settle the supported python versions for this repo's use case and encode them in tox.toml.

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [ ] #1 tox.toml env_list names exactly the settled version set, with a dated reasoning comment beside it naming what is out and why
- [ ] #2 `python3 scripts/check_python_matrix.py` exits 0 on the settled set (the pre-push gate's invocation - a bare tox run is not the gate: it exits nonzero on the two known tests/docs baseline failures, so the gate script's baseline-aware judgment is the success condition), and the 3.15 case is explicitly decided in or out
- [ ] #3 tests/docs (or an equivalent guard) fails when docs/PYTHON.md's named versions and the tox.toml env_list disagree - Mutation recorded in the commit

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
