---
id: DOT-553
title: 'Retro: capture findings from the DOT-509 macro and six-round review session'
status: To Do
created_date: 2027-01-02 06:49
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Findings from the DOT-509 macro session (PR #261, six roborev review rounds, 2027-01-01/02). Captured per the DOT-536 pattern; work spins out of this record, not alongside it.

Already durable during the session (no action): the phantom-gate watcher lesson (on DOT-547's record); the vars_files eager-templating vs play-vars trap (tests/topics/conftest.py docstring); the register semantics probe (skipped task defines its register with failed:false; a genuinely undefined register ERRORS is failed — in DOT-509's completed record); the deb822_repository module contracts (slug transform, no filename parameter — in the role and its record).

Session findings for disposition:

1. Merge-conflict resolutions are not cherry-pickable. The completed DOT-509 record needed manual reconciliation (972e2ba2) because the AC checkmarks and review history lived only inside merge commit fd523fae's conflict resolution; a cherry-pick of the closeout commit carried only that commit's diff. The honest checks: git cherry origin/main <branch> for patch-equivalence, file-scoped diffs against the branch tip, and expecting git branch -d to refuse on cherry-picked twins (same patches, different SHAs). -> landed in AGENTS.md this session.
2. The push-gate loop's shape: six rounds x (whole-branch review + fix + mutations). Real defects each round, but whole-branch scope on every attempt is the cost. -> DOT-552.
3. zsh word-splitting second instance: the completed-storage move's multiline variables reached git commit -o as single arguments, twice in one command. -> landed in AGENTS.md this session.
4. Handoff commands were not paste-safe: inline # comments broke the author's shell (xargs unmatched quote). -> convention in AGENTS.md this session: comments above the command, never trailing.
5. Stale-review surprise: roborev job 2107 (enqueued on the cherry-pick hours earlier) blocked a push with a finding already fixed by a later commit. The gate behaved correctly; record-only: answer reviews promptly, including on intermediate commits.
6. The independent-duplicate-fix collision: origin's 4d27e642b landed the same DOT-509 Description fix this branch landed independently — the live instance of AGENTS.md's coordinate-before-re-cutting rule, added by another session the same day.

The author's retro question — preventing merge conflicts in the first place — analysis from this session's one real conflict (DOT-509's record, four conflict regions):

- Root cause 1: the branch lived through six push rounds without rebasing onto origin/main; the record divergence accumulated until the end-merge hit four conflicts at once. Prevention (in AGENTS.md this session): rebase onto origin/main before every push attempt once a branch has survived more than one review round — conflicts surface small and early.
- Root cause 2: review responses to a claimed task's record were edited directly on origin/main by another session's stream while pop-os held the claim; the claim's version check could not see across the merge boundary. Prevention (in AGENTS.md this session): a claimed task's record is edited by the claimant's stream; other sessions' review responses land in the roborev job (the durable channel) and the claimant folds them in.
- Open design question for the author: whether either prevention wants mechanical enforcement (a pre-push rebase check; record-edit ownership in the queue tool) or stays a practice. Not tasked here.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Every finding in the Description carries its disposition (landed where, tasked as what, or record-only) so a future reader can trace each one.
- [ ] #2 The prevention analysis names its root causes with their measured evidence and separates what landed in AGENTS.md from what remains an open design question.
- [ ] #3 Verification: each disposition's target exists (the AGENTS.md paragraphs, DOT-552's record) and says what this record says it says.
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
