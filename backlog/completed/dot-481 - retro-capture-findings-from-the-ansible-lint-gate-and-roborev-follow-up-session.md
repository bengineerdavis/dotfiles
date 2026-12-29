---
id: DOT-481
title: 'retro: capture findings from the ansible-lint gate and roborev follow-up session'
status: Done
created_date: 2026-12-21 02:45
labels:
- process
priority: medium
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Session retro (2026-11-09 → 2026-12-21): the ansible-lint deprecation gate
(DOT-340, PR #204), the ansible_facts migration and flip (DOT-339, PR #211),
the deployed-tree drift finding (DOT-438), the retro follow-ups (PR #222), and
the roborev open-review gate (DOT-482, PR #241).

Findings and disposition:

1. Roborev findings never gated the merge: 9 fail verdicts sat open on #204 and
   #211. Fixed by DOT-482 (pre-push open-review gate, PR #241). The gate itself
   went through five reviews (1158, 1160, 1163, 1170, 1172) before push.
2. Test-change commits carried no enforced mutation evidence. Approved to
   implement in DOT-483 with measured mutation costs as the reason a per-commit
   mutation runner was rejected:
   - scripts/ (11 Python files, 2100 lines) generates 2557 mutants in ~2s;
     251-line check_commit_proportionality.py = 281 mutants; 126-line
     check_roborev_open.py = 363 mutants.
   - Focused test selection (15 tests) 0.56s (1.4s wall with uv); full xdist
     fast loop 194.6s wall / 1250.9 CPU s on 8 cores; single-process full
     suite 342–478s; CI Tests job 6–9 min.
   - Full-suite-per-mutant lower bound: 2557 × 195s ≈ 138 hours wall;
     per-file scoped: 281 mutants × 1.4s ≈ 6.6 min for one small module.
   - mutmut could not evaluate either sampled module without harness changes
     (subprocess-tested script: no in-process coverage; importlib-loaded
     script: trampoline key mismatch).
3. PR CI status is misleading: pull_request runs sit action_required after
   branch-sync bot pushes; branch-sync dispatches workflow_dispatch Tests runs
   on the new head; concurrency cancels superseded dispatched runs. Approved
   for documentation in DOT-484.
4. Already tracked, no new action: DOT-434 (branch-sync stale-head stopgap),
   DOT-328 (branch-id allocation), DOT-438 (stale deployed files).
5. Author likes specific bot sessions doing a Signed-off-by; deferred to
   DOT-485.

Related tasks: DOT-340, DOT-339, DOT-338, DOT-407, DOT-438, DOT-434, DOT-328.
Related PRs: #204, #211, #222, #241.

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The retro findings and their disposition are recorded here with the measured numbers and links to related tasks/PRs.
- [x] #2 Each finding has an owner task or an explicit no-new-action record.
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->

<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Retro findings captured 2026-12-21; owner tasks filed: DOT-482 (item 1, PR #241), DOT-483 (item 2, PR #243), DOT-484 (item 3, PR #244), DOT-485 (Signed-off-by design, deferred). Item 4 tracked already: DOT-434, DOT-328, DOT-438.

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done
<!-- DOD:BEGIN -->
<!-- DOD:END -->
