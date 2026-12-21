---
id: DOT-460
title: Keep task dependencies and references current across tasks, PRs, docs, and
  other repos
status: To Do
created_date: 2026-12-20 22:34
labels:
- backlog
- links
- research
priority: high
references:
- backlog/tasks/dot-139 - Extend-tests-tasks-doc-to-fail-on-referenced-paths-that-do-not-exist.md
- backlog/tasks/dot-293 - Adopt-Lychee-with-reviewed-external-link-checks.md
- backlog/tasks/dot-446 - Explore-cheap-native-tool-state-capture-so-a-global-install-on-one-machine-replays-on-the-other.md
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
backlog-py 2.2.0 does not maintain links between tasks. Verified 2026-12-18 against the installed package: `dependencies` only gates eligibility (orchestration/reports.py:130, 188-190); `references` is read only by task rename (cli/main.py:464); `doctor` checks unreadable files and duplicate ids; the daemon serves MCP over HTTP and runs no scan. The repo's queue-integrity hook (tests/backlog) checks ids, statuses and decision uniqueness, not links. A link that goes stale, or a new task, PR or upstream change that should alter a task, is noticed only when a session happens to read it. The DOT-410 semantic-review/closeout retro (2026-12-21) found the same gap for change history: there is no single human-readable task change register — `git log --follow` is the full content timeline, Run History records claims and runs only, and `updated_date` holds only the latest edit.

Ship:

- A survey of what already does this: backlog-md upstream and backlog-md-py features, GitHub linked issues/PRs, Lychee (DOT-293), DOT-139's path validator, and practitioner patterns, with a ranked recommendation and rejected options.
- A defined check: which link kinds are in scope (task to task, task to PR, task to repo doc, task to another local repo, task to third-party URL) and what "stale" means for each (missing target, closed or merged PR, done dependency, moved path, changed upstream).
- A trigger decision: a prek hook on `backlog/` changes, a scheduled run, an on-demand skill, or a combination, with the reason each was kept or rejected.
- A placement decision run through the AGENTS.md build ladder: upstream backlog-md-py feature, a skill in ai-prompt-library, or a check in this repo.
- Follow-up tasks for the approved mechanism, filed in the repo that owns each.
- An interim register practice this repo can adopt now, ahead of the survey: semantic decisions (scope, done-condition, ownership, supersession, evidence disposition) are recorded as dated decision records inside the task file itself, one commit per semantic revision; git carries the full content timeline and `orchestration record-run` the execution evidence; no parallel append-only feed is created.

Constraints:

- Research and design only; nothing is built in this task.
- The check reports and proposes; it never edits a task's scope or dependencies without a human or the owning session approving.
- Network checks of other repos and third-party URLs follow the Lychee security boundary (docs/LINK-CHECKING.md) and stay out of the default commit hook unless proven cheap and offline-safe.
- Capability claims about backlog-py or any candidate tool cite a probe of the installed version.
- The register stays limited to semantic decisions; it never becomes an append-only activity feed.

Requested by the author 2026-12-18 while settling DOT-446's links: tasks that reference others must re-check them as new items arrive. Agreed with the maintainer 2026-12-21: this task also owns the artifact-register question; the interim practice ships as the patch until the survey picks a mechanism.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Survey ranks existing options, each capability backed by a cited probe, and lists rejected options with reasons
- [ ] #2 Link kinds in scope and the staleness rule for each are written down
- [ ] #3 Trigger decision names the chosen hook, schedule or skill and why the others were rejected
- [ ] #4 Placement decision records the build-ladder outcome: upstream backlog-md-py, ai-prompt-library skill, or this repo
- [ ] #5 Follow-up tasks exist in each owning repo, or the task closes with a recorded negative result
- [ ] #6 The interim register practice is written into this task and adoptable before the survey concludes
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
