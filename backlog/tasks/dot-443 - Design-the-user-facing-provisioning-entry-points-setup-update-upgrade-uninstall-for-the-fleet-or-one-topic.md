---
id: DOT-443
title: 'Design the user-facing provisioning entry points: setup, update, upgrade,
  uninstall for the fleet or one topic'
status: To Do
created_date: 2026-12-18 16:29
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The author has been using update.sh as a cheap way to run the full playbook, and it has become overloaded: one script answers provisioning questions it was never shaped for (ruling 2026-12-18). Wanted: a small, learnable script interface to set up, update, upgrade, and uninstall the whole fleet or one specific topic, with failures isolated to a topic and its dependents — the rough interface the future topical CLI then absorbs.

Ship:

- Research against trusted sources on how established projects expose human entry points for setup/update/upgrade/uninstall, whole-target and per-target (package-manager verb sets, trusted dotfiles repos entry points, Ansible playbook/entry-point conventions). Extends docs/research/dotfiles-repo-setup-vs-update-census.md and concepts-for-topic-lifecycle.md, which measured setup-vs-update but not uninstall or per-topic selection.
- A decision record (backlog/decisions/) naming the verb set, the script names, what each runs, and the per-topic targeting scheme.
- Follow-on tasks cut from the record: the scripts themselves, and topic-level failure isolation per the 2026-12-18 ruling.

Constraints:

- review-best-practices method: requirement first, primary sources, rejections recorded.
- update.sh keeps working during migration; the new layer wraps the playbook and tags, adding no new provisioning mechanism.
- Coordinate with DOT-408 (verb semantics), DOT-412/413/414 (topic state), and the topical roadmap (docs/ROADMAP-topic-cli.md).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A research file exists under docs/research/ with per-claim citations covering entry-point conventions for setup, update, upgrade and uninstall, whole-target and per-target
- [ ] #2 A decision record in backlog/decisions/ names the verb set, script names, what each runs, and the per-topic targeting scheme
- [ ] #3 Follow-on tasks exist for the scripts and for topic-level failure isolation, each with its own done condition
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
