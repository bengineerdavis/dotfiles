---
id: DOT-550
title: Upgrade setuptools to >=84.1.0 in the test-llm group (1 Dependabot alert, uv.lock)
status: To Do
created_date: 2027-01-01 18:38
references:
- backlog/tasks/dot-545 - Triage-Dependabot-alerts-and-break-them-up-by-topic.md
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Dependabot alert #40 (GHSA-xmj3-9gf7-h52w, low severity, vulnerable >=38.2.2 <84.1.0) flags setuptools 84.0.0 pinned in uv.lock — one short of the 84.1.0 patch floor.

Entry path: Python tooling — setuptools is a transitive dependency of llm 0.36 in the opt-in test-llm group; the repo never imports setuptools directly. Reachability: imported at llm plugin/entry-point load; dev-only, opt-in group, low advisory severity.

Fix: uv lock --upgrade-package setuptools to >=84.1.0 (84.2.1 current on PyPI). Verify llm's constraint permits the bump before re-locking; never a hand edit of uv.lock. See DOT-545 for the full triage.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 uv lock lands with setuptools>=84.1.0 and llm 0.36 still resolves; the llm_judge marker tests still import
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
