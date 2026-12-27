---
id: DOT-518
title: Make the CI ansible-collection install galaxy-independent
status: To Do
created_date: 2026-12-27 23:44
labels:
- bug
- infrastructure
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
why: galaxy.ansible.com returned HTTP 503 all day 2026-12-27 and CI's
"Install the pinned Ansible collections" step calls `ansible-galaxy`
against galaxy directly — so every PR's Tests run and main's push run
fails at that step regardless of the change under test (observed twice on
PR #252: runs 52184560922, 52189046179). The pins are already exact
versions; only the transport needs to leave the galaxy API. DOT-503/507
made the payload's lifecycle TESTS hermetic; this makes the CI PREP step
hermetic the same way.

Ship:
- requirements.yml entries carry git transport (name: the
  ansible-collections GitHub URL, type: git, version: the existing pin)
  so the same `ansible-galaxy collection install -r requirements.yml`
  command resolves from GitHub tags.
- CI's step command stays byte-identical (tests/scripts/test_ci_workflow.py
  asserts it literally).
- Tags verified by git ls-remote; a local install to a temp path succeeds
  with no galaxy contact.
- changelog.d fragment in Fixed.

Constraints:
- Pinned versions unchanged — a bump is a deliberate re-grade (the file's
  O1 policy comment).
- The CI step command unchanged.
- One source of truth — no second pin list.
- The herdr lifecycle test and run-molecule.sh consume the same command
  and must keep working unmodified.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 every collection in requirements.yml installs via its pinned GitHub tag (type: git, version = the existing pin), tags verified by git ls-remote
- [ ] #2 a local `ansible-galaxy collection install -r requirements.yml -p <tmp>` succeeds with no galaxy.ansible.com contact
- [ ] #3 the CI step command in tests.yml is byte-identical and tests/scripts/test_ci_workflow.py passes unmodified
- [ ] #4 changelog.d fragment in the Fixed category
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
