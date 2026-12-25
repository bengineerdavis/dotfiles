---
id: DOT-498
title: 'Close the cross-machine queue-ID gap: restore fetch-and-reserve or document
  the pre-create check'
status: To Do
created_date: 2026-12-25 03:25
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Two machines assign backlog task IDs from a local max+1 scan only, so concurrent queue work collides silently — the collision surfaces later as a shadowed (invisible) task file at merge or doctor time, the DOT-246/DOT-353 failure class. Investigation 2026-12-25 (subagent, probes cited in task history): backlog-py 2.1.0 *has* the mechanism — `remoteOperations` + `checkActiveBranches` fetch remote refs before ID computation (`runtime/git.py:103-122,240-278,455-458`, `core/repository.py:286,349-353`) — but this store's `backlog/config.yml` has both flags explicitly disabled by DOT-353's temporary repair (stale snapshots shadowed current tasks; DOT-286 owns the scanner fix and safe re-enablement, still open). copier-cat runs the same tool with both flags on — structurally protected, but the unpushed-window gap remains everywhere: a task assigned-but-unpushed on either machine is invisible to any fetch. Measured today: dotfiles local max dot-497 (15→16 unpushed commits) vs origin max dot-492 — clean now, hazardous while unpushed. `docs/BACKLOG-CUTOVER.md`'s post-hoc remediation references `backlog-py task renumber`, which does not exist in 2.1.0 (only archive/demote/create/edit/list are dispatched; stale tool-surface doc).

Ship:

- The closure decided with the maintainer and landed: (a) DOT-286 accelerated — scanner fix proven, then both flags re-enabled in `backlog/config.yml` (matches copier-cat's posture); or (b) an interim pre-create rule in `docs/agents/issue-tracker.md` and AGENTS.md's queue section — fetch origin and confirm origin's max task ID before `task create` whenever unpushed queue commits exist, with the exact verified commands; or (c) an upstream request to backlog-md-py for a create-time remote check independent of the branch-snapshot scanner (filed by the author only).
- `docs/BACKLOG-CUTOVER.md`'s `task renumber` reference corrected to the real remediation (file rename + frontmatter id edit), with the probe cited.
- The residual unpushed-window gap stated in whichever doc carries the rule, beside the existing § Claimed gap.

Constraints:

- Re-enablement must satisfy DOT-286's acceptance criteria, not bypass them; the 2026-11-04/11 shadowing failures are the regression set.
- A `config.yml` behavior change is a review gate: PR, not self-merge.
- Verify the tool surface before writing any documented command (the renumber probe is the precedent).
- No upstream filing without the author (DOT-286's standing note).

Decision record: maintainer directed the investigation and task 2026-12-25 after repeated cross-machine collisions; the investigation found the mechanism present-but-disabled and the remediation doc stale.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 One closure option is decided with the maintainer and landed — flags re-enabled per DOT-286's ACs, or the verified pre-create rule documented in both docs, or the upstream request filed by the author
- [ ] #2 The gap is demonstrated by test: with flags off, a create in a tree whose origin carries a higher ID succeeds locally, recorded with Mutation:/Failing-test: trailers
- [ ] #3 docs/BACKLOG-CUTOVER.md's `backlog-py task renumber` reference is corrected to the real remediation, with the tool probe cited
- [ ] #4 The unpushed-window residual gap (invisible to any fetch on either side) is documented beside the § Claimed gap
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
