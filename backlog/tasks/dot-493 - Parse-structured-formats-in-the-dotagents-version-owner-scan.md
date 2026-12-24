---
id: DOT-493
title: Parse-structured-formats in the dotagents version-owner scan
status: To Do
created_date: 2026-12-24 22:16
orchestration:
  status_key: inprogress
  lease_owner: ses_d68f32276ffe4Xb4zrAA7P5Bss
  lease_expires_at: '2026-12-25T00:28:29.583632Z'
  version: 1
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The dotagents version-owner guard (DOT-486, tests/topics/test_dotagents_version_owner.py) scans raw lines with hand-rolled comment/quote parsing; five roborev review rounds (1281, 1332, 1333, 1335, 1337) each found another language corner, and the current scanner is measured wrong on three of them — including a latent false positive on the live opencode.jsonc.tmpl (93 `//` lines). Research (four legs, decision memo in .worktrees/dot-410-semantic-closeout-retro/.scratch/research-dot486-DECISION.md) found no established scanner passes the requirement but established parsers cover every family.

Ship:

- The scan core classifies per family with real parsers: tomllib walk (TOML section context structural), PyYAML compose_all value-walk with line marks, stdlib json plus json5 for .json/.jsonc, ast.Constant walk excluding docstrings with loud SyntaxError failure, shfmt-py (mvdan/sh) AST for shell/zsh with Comment nodes, template-action stripping before inner-language parse (never raw).
- The `_SPEC` domain invariant (siblings, sentence punctuation, version capture) is applied to classified strings, not raw lines.
- The maintained-surface ledger records what was deleted, added, and pinned; new deps (shfmt-py, json5) registered in the test group per docs/PYTHON.md with the mise/pyproject hazard claim flow.
- Coverage tests prove the tool chain catches the register's edge cases (`.scratch/research-dot486-edge-cases.md`, 30 rows); mutation evidence per family.

Constraints:

- Accuracy over performance (maintainer, 2026-12-24); the incumbent is the baseline to beat and loses on measured accuracy.
- Licensing per use-mode: library imports only, MIT/BSD or stdlib (maintainer, 2026-12-24).
- Branch stacks off `dot-486-guard-callers`; DOT-486's code fixes (cli.py, pii-redactor) stand.
- roborev review 1337 is answered against this implementation after it lands, then closed (maintainer, 2026-12-24).

Decision record: maintainer approved the per-family parser architecture, json5, shfmt-py, and all-constants-minus-docstrings Python scope, 2026-12-24.

Implementation handoff: `.cache/tmp/opencode/handoff-dot486-dot493-20261224T224700Z.md` (key phrase `DOT486-DOT493-HANDOFF`) — snapshot, ordered next actions, and the fail-loud deviation this task deliberately takes against docs/PYTHON.md's skip convention.

Subtask facts (2026-12-24, maintainer-authorized subagent execution): worktree `.worktrees/d68f3227_sub_dot493`, branch `dot-493-scan-parse` stacked off `dot-486-guard-callers`, one writer (the subagent), orchestrator ses_d68f32276ffe4Xb4zrAA7P5Bss holds the claim and merges back to the parent branch. Scope, done-condition: this file + the decision memo by reference.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The TOML, YAML, JSON/JSONC, Python, shell, and template families classify through their documented parsers with no hand-rolled comment/quote/escape parsing remaining
- [ ] #2 The 30-row edge-case register passes: every structurally-solvable case is covered by the parser chain and every remaining limitation is recorded with its threat-model reason
- [ ] #3 Each family's classification is seen to fail under mutation of its parser choice or scope
- [ ] #4 shfmt-py and json5 are registered in the test group with the hazard claim flow, and the suite fails loud (not skips) without them
- [ ] #5 uv run --frozen pytest tests/topics/test_dotagents_version_owner.py -q passes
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

## Run History
<!-- SECTION:RUN_HISTORY:BEGIN -->
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-a241081130604b1e9338b42cb9aa1d1e
type: claim_task
actor: ses_d68f32276ffe4Xb4zrAA7P5Bss
timestamp: '2026-12-24T22:28:29.583694Z'
result: succeeded
task_id: DOT-493
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '7200'
```
Maintainer authorized subagent execution 2026-12-24: orchestrator ses_d68f32276ffe4Xb4zrAA7P5Bss claims; writer subagent works in sub-worktree .worktrees/d68f3227_sub_dot493 on stacked branch dot-493-scan-parse (off dot-486-guard-callers); merge-back by the orchestrator. Claim push-pending on pop-os: agents cannot push.
<!-- RUN_HISTORY_ENTRY:END -->
<!-- SECTION:RUN_HISTORY:END -->
