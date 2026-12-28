---
id: DOT-507
title: Make the herdr ansible-galaxy test independent of live galaxy availability
status: To Do
created_date: 2026-12-27 01:09
dependencies:
- DOT-503
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The herdr lifecycle test installs the pinned collections with a real `ansible-galaxy collection install` before running its syntax check, so the whole test fails whenever galaxy.ansible.com is unavailable — observed 2026-12-27: galaxy returned HTTP 503, `ansible-galaxy` reported "Error when finding available api versions from default", the python-matrix pre-push gate refused the outcome, and a PR push was blocked. The test's validity has two separable halves: the syntax check only needs the collections PRESENT, while the real install proves requirements.yml resolves against the live service. The directive from the maintainer: improve mocking of expensive IO, and make web-resource availability explicit rather than incidental.

Sequencing: DOT-503's short-term GitHub-tag fixture lands first as the immediate outage fix (PR #251). This task depends on DOT-503 and supersedes that network-dependent mechanism once DOT-503 lands: replace the GitHub-tag install with a guaranteed-offline fixture and separate the online verification into its own coverage with an explicit reachability skip. DOT-503's declined-vendoring/no-skip decisions are overridden for the final state; annotate its record when this lands.

Ship:

- A fixture guaranteed populated before the test starts, supplying the exact pinned collection versions without contacting galaxy (vendored exact-version collections or another locally available seeded artifact checked into/maintained by the repo), so the syntax-check coverage runs with an initially empty cache and network access denied.
- The real install kept as separate, visibly-marked online coverage that verifies the pinned references resolve live. Object amended 2026-12-27 (roborev 1613 F2, superseded by DOT-518's git transport): requirements.yml now carries GitHub-tag git sources, so the online check verifies the pinned GitHub refs and the dependency closure against the live remotes — the galaxy API is no longer in the resolve path. The architecture (offline fixture + marked online coverage + honest skip) is unchanged.
- A reachability preflight that skips the online coverage with the HTTP status in the skip reason — never faking a pass — verified with a deterministic injected HTTP 503 response while preserving execution when the service is reachable.

Constraints:

- The syntax check must still fail on a genuinely broken playbook; the fixture may not weaken what the syntax check asserts.
- Skipping is honest only with the reason visible; a fake pass or an invisible skip is out of bounds.
- The pinned versions in home/dotfiles/requirements.yml are the graded contract (pin policy O1); the fixture supplies those exact versions.

Diagnosed 2026-12-27: galaxy 503 reproduced via ansible-galaxy and an independent curl; the failure is an external outage, not machine-local or trunk red — it blocks the python-matrix pre-push gate for any push until galaxy recovers or this fixture lands.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The syntax-check coverage runs with an initially empty cache and network access denied, using a fixture guaranteed populated before the test (vendored exact-version collections or locally available seeded artifact); the evidence names the network-denied probe
- [ ] #2 The real install remains as separate, visibly-marked online coverage that verifies the pinned GitHub-tag sources resolve against the live remotes (object amended for DOT-518's git transport; originally the galaxy API)
- [ ] #3 A deterministic test injects HTTP 503 into the reachability preflight and asserts the online coverage skips with `503` in the visible reason while the normal reachable path runs; the live outage remains supplementary evidence
- [ ] #4 uv run pytest tests/herdr -q is green against the live GitHub remotes' state: when GitHub is reachable the real install runs even if galaxy is down, and when the remotes are unavailable (a deterministic injected GitHub HTTP 503) the offline syntax coverage stays green while the online coverage skips visibly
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
