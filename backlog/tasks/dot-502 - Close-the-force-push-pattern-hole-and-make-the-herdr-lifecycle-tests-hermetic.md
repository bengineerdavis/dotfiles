---
id: DOT-502
title: Close the force-push pattern hole and make the herdr lifecycle tests hermetic
status: To Do
created_date: 2026-12-26 16:51
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Two enforcement/robustness holes measured on 2026-12-26 during DOT-501's push work:

1. **The force-push deny patterns have a form hole** (roborev 1445, High): the repo `opencode.jsonc` denies (`git push --force *`, `git push -f *`, `git push --force-with-lease *`, `git push --force-with-lease=*`) and `.claude/settings.json` denies all require a following argument, so the bare forms (`git push --force`, `git push -f`) and a trailing flag (`git push origin main --force`) match none of them and fall through to the autonomous profile's `git push *` allow — an unattended agent can rewrite published history with those forms today.
2. **`tests/herdr/test_lifecycle_contract.py::test_playbook_passes_ansible_syntax_check` requires galaxy.ansible.com**: `ansible-galaxy` installs requirements from the live service, and when it returns 503 (measured directly 2026-12-26) the Python-matrix pre-push gate fails — blocking every push from every machine until an unrelated upstream recovers.

Ship:

- Deny patterns covering the bare `-f`/`--force`/`--force-with-lease` forms and force flags appearing after other arguments, added to both OpenCode profiles in `opencode.jsonc` and to `.claude/settings.json`, with regression cases in the permission-tier suites proving each form is caught while ordinary pushes keep their ask/allow behavior.
- The herdr galaxy-dependent test made hermetic — a pinned/local requirements fixture or the suite's recorded-skip pattern applied so the lifecycle contract still asserts its property offline — or, if the author rules it out, the network dependence recorded with the outage tradeoff named (a skip is a silent pass on that coverage; the house rule forbids adding environmental failures to `EXPECTED_FAILURES`).

Constraints:

- Policy-path change: PR with human review, no self-merge.
- Prefix matching cannot see mid-string flags; if a form is not expressible as a deny, record it as a documented bypass and keep the AGENTS.md convention warning (AGENTS.md § Pushing currently describes this exact hole, roborev 1445).
- Test changes carry Mutation:/Failing-test: evidence per the house rule.

Decision record: maintainer directed the fix work 2026-12-26; the holes were measured by roborev 1445 and the live gate, not assumed.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each force-push form that previously evaded the denies is now denied in both OpenCode profiles and `.claude/settings.json`, with regression cases in the permission-tier suites; any form not expressible as a deny is recorded as a documented bypass with the AGENTS.md convention warning kept
- [ ] #2 The herdr lifecycle test runs green with galaxy.ansible.com unreachable, with Mutation:/Failing-test: evidence for the hermetic mechanism
- [ ] #3 No ordinary push behavior changed: default-profile pushes still ask, autonomous-profile plain pushes still allow (regression-proven)
- [ ] #4 uv run --frozen pytest tests/policy -q passes (with --group test-llm extras when the policy callers change)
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
