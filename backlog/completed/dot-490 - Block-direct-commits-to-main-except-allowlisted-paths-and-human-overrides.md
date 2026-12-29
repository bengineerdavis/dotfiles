---
id: DOT-490
title: Block direct commits to main except allowlisted paths and human overrides
status: Done
created_date: 2026-12-21 15:34
updated_date: 2026-12-27 21:43
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The multi-agent rules say no session commits to main directly — work lands by merge — but the rule is enforced only by instruction, and carve-out paths (backlog/ queue writes) are legitimate main commits. This hook turns the rule into a gate: a prek pre-commit check blocks a commit on main when an agent session is detected and the staged paths fall outside a gitignore-style allowlist; merge commits pass, human shells pass, and a human can approve one commit with MAIN_COMMIT_APPROVED=1.

Ship:

- scripts/check_main_commit.py: blocks non-merge commits on main when an agent marker env var is present and staged paths fall outside the allowlist; failure names the offending paths, points to the worktree route as the normal fix with a copyable command, and lists both override routes (allowlist edit, human-approved MAIN_COMMIT_APPROVED=1).
- A gitignore-style allowlist file covering the standing carve-outs (backlog/ queue writes, changelog collector) with its subset of pattern syntax documented in the file.
- A prek pre-commit hook wiring the check (pass_filenames false, always run).
- A pytest suite with mutation proof for the agent block, the merge exemption, the human pass, and allowlist matching.

Constraints:

- Policy surface: PR with human review, no self-merge.
- The hook never edits anything; it only blocks and diagnoses.
- The shell-level override is deliberately simple and forgivable: the gate prevents accidental and unilateral main commits, not a determined one — a determined override is visible in the shell history and the commit itself.
- gitignore semantics are matched by a documented stdlib subset (comments, blanks, trailing-slash directory prefixes, fnmatch globs); full gitignore semantics are out of scope.

Agreed with the maintainer 2026-12-21: build the main-commit guard now, with an ignore-styled allowlist for tools and programs such as backlog.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A commit on main with non-allowlisted staged paths fails the hook and names the paths plus the override routes (mutation-verified)
- [x] #2 A merge commit on main passes (MERGE_HEAD present)
- [x] #3 Staged paths matching an allowlist pattern pass
- [x] #4 uv run pytest tests/check_main_commit -q is green
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->
2026-12-21 — maintainer direction captured as follow-up scope; the
in-flight PR stays as reviewed, without mid-review churn:

- The guard's surface should be configurable with a recommended utility
  or command: the agent marker list, allowlist path, and approval
  variable become named knobs rather than constants, with recommended
  defaults documented.
- The block message should reorient agents to the documented
  instructions (AGENTS.md § Everything is branched, docs/WORKTREES.md)
  in addition to the worktree command it already prints.

Cut into a follow-up after the first PR lands.
<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Landed by PR #247, merged 2026-12-27T01:31Z as c8221ac06 (verified ancestor of origin/main 2026-12-27). Review loop: ~22 roborev jobs answered and closed; ten real fixes each with a regression test seen failing first; independent judge (job 1475) added the macOS/APFS raw-byte path finding. AC #4 re-verified on this machine 2026-12-27: uv run --frozen pytest tests/check_main_commit -q -> 43 passed. Completion recorded by a pickup session per the eager-panda II state capture (keyword DOT410-SEMANTIC-CLOSEOUT-RETRO) after its owning session compacted; AC #1-#3 mutation evidence is the PR's review-loop record, not re-derived here. Follow-up knobs (configurable marker list/allowlist/approval var, message reorientation) were cut into a follow-up per Implementation Notes.
Follow-up: DOT-512 carries the deferred knobs and block-message reorientation (review 1572).
<!-- SECTION:FINAL_SUMMARY:END -->
## Definition of Done
<!-- DOD:BEGIN -->
<!-- DOD:END -->
