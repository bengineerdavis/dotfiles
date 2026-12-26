---
id: DOT-503
title: Make the herdr lifecycle tests hermetic against galaxy outages
status: To Do
created_date: 2026-12-26 16:57
orchestration:
  status_key: inprogress
  lease_owner: ses_d68f32276ffe4Xb4zrAA7P5Bss
  lease_expires_at: '2026-12-26T19:53:29.481820Z'
  version: 1
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`tests/herdr/test_lifecycle_contract.py::test_playbook_passes_ansible_syntax_check` requires galaxy.ansible.com: `ansible-galaxy` installs requirements from the live service, and when it returns 503 (measured directly 2026-12-26 by curl and by the test failing) the Python-matrix pre-push gate fails — blocking every push from every machine until an unrelated upstream recovers. Split from DOT-502 (roborev 1450): the permission-pattern work and this test fix are independent and must not hold each other's reviews.

Ship:

- The lifecycle test hermetic: the real Ansible syntax check executes offline against a local pinned collection fixture (or an equivalent offline mechanism), proven by injecting network unavailability — the check must demonstrably run with galaxy unreachable, not skip.
- The mechanism's tradeoffs recorded: what the fixture pins, what it cannot cover (upstream collection drift), and why the offline path still asserts the property the live install did.

Constraints:

- Test changes carry Mutation:/Failing-test: evidence per the house rule — the hermetic mechanism is seen to fail against a deliberately broken copy.
- A skip is not an acceptable implementation: it is a silent pass on the syntax-check coverage the test exists to assert (roborev 1450).
- The house rule forbids adding environmental failures to `EXPECTED_FAILURES`; the AGENTS.md table and the frozenset move together if the baseline ever legitimately changes (not expected here).

Decision record: maintainer directed the fix work 2026-12-26; the outage was measured live (galaxy 503 verified by curl) and the split from DOT-502 came from roborev 1450.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The herdr lifecycle test executes its real Ansible syntax check with galaxy.ansible.com unreachable, proven by network-unavailability injection, and passes
- [ ] #2 The hermetic mechanism is mutation-proven (seen to fail against a deliberately broken copy) with Mutation:/Failing-test: trailers
- [ ] #3 The full suite stays green offline: uv run --frozen pytest tests tools -q with no new failure-list entries
- [ ] #4 The tradeoff record exists (roborev 1459): what the fixture pins, what it cannot cover (upstream collection drift, and the transitive dependency deliberately left out of scope with its repository name noted), and why the offline path still asserts the property the live install did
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

## Run History
<!-- SECTION:RUN_HISTORY:BEGIN -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-5da4e73b7f7d446fb5acf633fd678a74
type: claim_task
actor: ses_d68f32276ffe4Xb4zrAA7P5Bss
timestamp: '2026-12-26T18:53:29.481875Z'
result: succeeded
task_id: DOT-503
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '3600'
```
Maintainer directed the alternatives fix 2026-12-26 (galaxy 503 verified by curl and by dig; the git-source install probe succeeded with galaxy down). Claim push-pending: the main push rides the DOT-503 merge because the pre-push suite is galaxy-blocked until this fix lands on main.
<!-- RUN_HISTORY_ENTRY:END -->
<!-- SECTION:RUN_HISTORY:END -->
