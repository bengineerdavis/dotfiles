---
id: DOT-483
title: Enforce test-evidence trailers on test changes and add a PR-template test-evidence
  section
status: Done
created_date: 2026-12-21 02:45
labels:
- testing
priority: medium
orchestration:
  status_key: inprogress
  lease_owner: coordinator
  lease_expires_at: '2026-12-21T04:03:00.685140Z'
  version: 1
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
AGENTS.md § Prove the test fails requires mutation evidence in commit trailers
(`Mutation:`, `Failing-test:`), but no hook enforces them: PR #222 changed six
test files with no such trailers. Retro item 2.

A per-commit mutation runner was rejected on measured cost (2026-12-20):
scripts/ 11 files → 2557 mutants; 251-line script → 281 mutants; focused test
run 0.56s → ≈6.6 min per small module; full fast suite 194.6s → ≈138 hours for
2557 mutants; mutmut could not evaluate two sampled modules without harness
changes. The hook is a commit-msg presence gate; the PR template asks for the
concrete evidence.

Ship:

- `scripts/check_test_evidence.py` commit-msg hook.
- `prek.toml` hook entry at commit-msg.
- `.github/pull_request_template.md` "Test evidence" section.
- Tests for the hook; AGENTS pointer to the hook if the trailer doc lives
  elsewhere.

Constraints:

- Trigger when staged diff touches a test path (tests/**, **/test_*.py,
  ***_test.py, *.bats).
- Require `Mutation:` and `Failing-test:` trailers; accept the escape
  `Mutation: none — <reason>` for pure refactors; skip merge commits.
- Presence and shape only — it cannot verify the mutation was real; the
  reviewer reads the content (DCO analogy).
- Keep the trailer convention already documented in AGENTS § Prove the test
  fails.

Related: DOT-340, DOT-339, DOT-481, DOT-482. PRs #204, #211, #222.
Decision record 2026-12-18: approved retro item 2 (hook + PR-template prompt).

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A commit that changes a test path without a Mutation:/Failing-test: trailer (or Mutation: none — reason) fails the commit-msg hook with a message naming the paths.
- [x] #2 Commits without test-path changes and merge commits pass.
- [x] #3 Tests cover each acceptance/refusal path and the escape hatch.
- [x] #4 prek.toml wires the hook at commit-msg and the hook is tested through the real script.
- [x] #5 The PR template carries a Test evidence section that names what to record when tests changed.
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->
Implemented by a fresh execution session (subagent ses_d69722ccfffeYExy90HHN0vtFf) in worktree `.worktrees/dot-483-test-evidence`, branch `dot-483-test-evidence`; PR #243.

Commits: a0213c7dc (hook + tests + prek), 99087ac85 (PR template), 13b085cba (AGENTS pointer).
Tests: tests/test_evidence/test_test_evidence.py 29 passed; mutations: is_test_path False -> 14 failed, empty-reason escape accepted -> 3 failed. ruff/format/pyrefly clean; prek validate-config OK.
Measurement record (2026-12-20): scripts/ 2557 mutants; 251-line script 281 mutants; focused tests 0.56s; fast xdist 194.6s; single-process 342-478s; CI 6-9 min; per-commit mutation runner rejected on this cost.

<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Merged as PR #243 (`7feda2b66`) on 2026-12-23, CI green. `scripts/check_test_evidence.py` commit-msg hook enforces `Mutation:`/`Failing-test:` trailers (or `Mutation: none — reason`) when tests change; prek hook `test-evidence`; PR template `Test evidence` section; AGENTS pointer. 29 tests passed; mutations verified red before green. Mutation-cost measurement recorded in DOT-481.

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done
<!-- DOD:BEGIN -->
<!-- DOD:END -->

## Run History
<!-- SECTION:RUN_HISTORY:BEGIN -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-de918049b9944693bca8c66419d91d15
type: claim_task
actor: coordinator
timestamp: '2026-12-21T03:03:00.685204Z'
result: succeeded
task_id: DOT-483
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '3600'
```
retro item 2: test-evidence hook + PR template
<!-- RUN_HISTORY_ENTRY:END -->
<!-- SECTION:RUN_HISTORY:END -->
