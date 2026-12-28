---
id: DOT-503
title: Make the herdr lifecycle tests hermetic against galaxy outages
status: To Do
created_date: 2026-12-26 16:57
orchestration:
  status_key: todo
  version: 2
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`tests/herdr/test_lifecycle_contract.py::test_playbook_passes_ansible_syntax_check` requires galaxy.ansible.com: `ansible-galaxy` installs requirements from the live service, and when it returns 503 (measured directly 2026-12-26 by curl and by the test failing) the Python-matrix pre-push gate fails — blocking every push from every machine until an unrelated upstream recovers. Split from DOT-502 (roborev 1450): the permission-pattern work and this test fix are independent and must not hold each other's reviews.

Ship:

- The lifecycle test galaxy-independent: the real Ansible syntax check executes with galaxy.ansible.com unreachable (proven live during the 2026-12-26 outage), installing the pinned collections from their GitHub tags — the mechanism and its `--no-deps` rationale live in the test comment.
- The tradeoff record (this file's Implementation Notes and the test comment): the mechanism is **galaxy-independent, not fully offline** — GitHub remains a dependency, which the push itself shares, so the test can no longer fail on a host the push does not also need. A fully-offline variant (vendored ~5 MB of pinned tarballs in-repo) was considered and declined for repo weight; the author can direct it later if a no-network full-suite run ever becomes a requirement.
- The mechanism's other tradeoffs recorded: what the fixture pins (the three requirements.yml collections at their tags), what it cannot cover (upstream collection drift, and the transitive dependency deliberately left out of scope with its repository name noted), and why the offline-path-equivalent still asserts the property the live install did.

Constraints:

- Test changes carry Mutation:/Failing-test: evidence per the house rule — the mechanism is seen to fail against a deliberately broken copy.
- A skip is not an acceptable implementation: it is a silent pass on the syntax-check coverage the test exists to assert (roborev 1450).
- The house rule forbids adding environmental failures to `EXPECTED_FAILURES`; the AGENTS.md table and the frozenset move together if the baseline ever legitimately changes (not expected here).

Decision record: maintainer directed the fix work 2026-12-26 via alternatives ("reference an index or website or have some other alternatives"); galaxy 503 measured live by curl and dig; the git-source mechanism chosen for the reasons above, re-scoped from strict-offline after roborev 1467 named the distinction.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The herdr lifecycle test executes its real Ansible syntax check with galaxy.ansible.com unreachable (proven live during the 2026-12-26 503 outage), installing the pinned collections from their GitHub tags
- [ ] #2 The mechanism is mutation-proven (seen to fail against a deliberately broken copy — the org mapping mutated to ansible-collections-BROKEN) with Mutation:/Failing-test: trailers
- [ ] #3 The full suite stays green: uv run --frozen pytest tests tools -q with no new failure-list entries
- [ ] #4 The tradeoff record exists (roborev 1459): galaxy-independent vs fully-offline is named with the declined vendoring option and its repo-weight reason; fixture pins, uncovered upstream drift, and the out-of-scope transitive dependency (with its repository name) are recorded
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->
2026-12-26 sequencing: DOT-507 (queued after this task's interim fix) depends on DOT-503 and supersedes this task's GitHub-source mechanism with a guaranteed-offline fixture and separately marked online coverage with an HTTP-503 reachability skip. This task's GitHub-tag/--no-deps fix (PR #251) is the short-term outage fix; its declined-vendoring/no-skip decisions are overridden for the final state by DOT-507.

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
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-92ae3671c8064708a098f5921d682c50
type: release_task
actor: ses_d68f32276ffe4Xb4zrAA7P5Bss
timestamp: '2026-12-28T01:51:18.414030Z'
result: succeeded
task_id: DOT-503
from_status: inprogress
to_status: todo
```
Superseded: the branch's content is fully landed on main (the herdr git-source fix via the stream; the gate shape via PR #254); PR #251's diff is empty after the 46e90b61 merge. Awaiting the maintainer's call on closing #251. 2026-12-27.
<!-- RUN_HISTORY_ENTRY:END -->
<!-- SECTION:RUN_HISTORY:END -->
