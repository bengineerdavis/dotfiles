---
id: DOT-507
title: Make the herdr ansible-galaxy test independent of live galaxy availability
status: To Do
created_date: 2026-12-27 01:09
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The herdr lifecycle test installs the pinned collections with a real `ansible-galaxy collection install` before running its syntax check, so the whole test fails whenever galaxy.ansible.com is unavailable — observed 2026-12-27: galaxy returned HTTP 503, `ansible-galaxy` reported "Error when finding available api versions from default", the python-matrix pre-push gate refused the outcome, and a PR push was blocked. The test's validity has two separable halves: the syntax check only needs the collections PRESENT, while the real install proves requirements.yml resolves against the live service. The directive from the maintainer: improve mocking of expensive IO, and make web-resource availability explicit rather than incidental.

Ship:

- A fixture supplying the pinned collections without contacting galaxy (a persistent cache seeded on first successful install, or vendored copies), so the syntax-check coverage runs offline.
- The real galaxy install kept as separate, visibly-marked online coverage (llm_judge-style marker or a dedicated path) that verifies requirements.yml resolves live.
- A reachability preflight that skips the online coverage with the HTTP status in the skip reason — never faking a pass.

Constraints:

- The syntax check must still fail on a genuinely broken playbook; the fixture may not weaken what the syntax check asserts.
- Skipping is honest only with the reason visible; a fake pass or an invisible skip is out of bounds.
- The pinned versions in home/dotfiles/requirements.yml are the graded contract (pin policy O1); the fixture supplies those exact versions.

Diagnosed 2026-12-27: galaxy 503 reproduced via ansible-galaxy and an independent curl; the failure is an external outage, not machine-local or trunk red — it blocks the python-matrix pre-push gate for any push until galaxy recovers or this fixture lands.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The syntax-check coverage runs without network access, using a fixture that supplies the pinned collections without contacting galaxy (cached or vendored), proven by running the suite with galaxy unreachable
- [ ] #2 The real galaxy install remains as separate, visibly-marked online coverage that verifies requirements.yml resolves against the live service
- [ ] #3 A reachability preflight skips the online coverage with the HTTP status in the reason, never faking a pass, verified against a live 503 (galaxy.ansible.com outage observed 2026-12-27)
- [ ] #4 uv run pytest tests/herdr -q is green with galaxy down and the skip is visible in output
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
