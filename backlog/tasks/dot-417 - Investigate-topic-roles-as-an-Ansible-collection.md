---
id: DOT-417
title: Investigate topic roles as an Ansible collection
status: To Do
priority: medium
created_date: 2026-12-12 05:16
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Investigate refactoring how topic-styled roles are packaged so shared machine state can move into traditional Ansible config, probably as a collection. The investigation decides. Eventually its own project: branch off the refactor needed here, then seed the new repository from that branch carrying this work history (git filter-repo or subtree split, chosen during investigation).

Unverified leads from an AI search, to check against primary docs:
- wrapper role via include_role for single-repo reuse
- meta/main.yml dependencies always run first and are rigid
- collections for multi-repo sharing: FQCN references, playbooks dir, git requirements.yml

Fact already verified in this repo: the parent playbook already uses the wrapper pattern (include_role over topics_in_run with apply tags).

Constraints:

- review-best-practices method
- cross-repo rules apply: declare the repo, inventory before staging, point back from here
- the build ladder applies to the new repository
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 options are ranked against the requirement with rejections recorded
- [ ] #2 the seeding mechanism preserves history and is verified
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
