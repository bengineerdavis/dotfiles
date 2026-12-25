---
id: DOT-493
title: Parse-structured-formats in the dotagents version-owner scan
status: To Do
created_date: 2026-12-24 22:16
orchestration:
  status_key: todo
  version: 2
dependencies:
- DOT-486
updated_date: 2026-12-25 04:50
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The dotagents version-owner guard (DOT-486, tests/topics/test_dotagents_version_owner.py) scans raw lines with hand-rolled comment/quote parsing; five roborev review rounds (1281, 1332, 1333, 1335, 1337) each found another language corner, and the current scanner is measured wrong on three of them — including a latent false positive on the live opencode.jsonc.tmpl (93 `//` lines). Research (four legs, decision memo in .worktrees/dot-410-semantic-closeout-retro/.scratch/research-dot486-DECISION.md) found no established scanner passes the requirement but established parsers cover every family.

Ship:

- The scan core classifies per family with real parsers: tomllib walk (TOML section context structural), PyYAML compose_all value-walk with line marks, stdlib json plus json5 for .json/.jsonc, ast.Constant walk excluding docstrings with loud SyntaxError failure, `shfmt --to-json` via the shfmt-py-packaged binary — a CLI-subprocess integration at dev time (the package ships no importable API; approved use-mode), whose AST separates Comment nodes — and template-action stripping before inner-language parse (never raw).
- The `_SPEC` domain invariant (siblings, sentence punctuation, version capture) is applied to classified strings, not raw lines.
- The maintained-surface ledger records what was deleted, added, and pinned; new deps (shfmt-py, json5) registered in the test group per docs/PYTHON.md with the mise/pyproject hazard claim flow.
- Coverage tests prove the tool chain catches the register's edge cases (`backlog/docs/dot486-edge-case-register.md`, committed 2026-12-25; the approved design beside it as `backlog/docs/dot486-decision-memo.md`); mutation evidence per family.

Constraints:

- Accuracy over performance (maintainer, 2026-12-24); the incumbent is the baseline to beat and loses on measured accuracy.
- Licensing per use-mode: library imports only, MIT/BSD or stdlib (maintainer, 2026-12-24) — except json5, whose Python package (dpranke/pyjson5) is Apache-2.0; the memo's MIT citation pointed at the JS implementation. Apache-2.0 is permissive and the maintainer approved the package by name; explicit confirmation of the license posture is requested in the final summary.
- Branch stacks off `dot-486-guard-callers`; DOT-486's code fixes (cli.py, pii-redactor) stand.
- roborev review 1337 is answered against this implementation after it lands, then closed (maintainer, 2026-12-24).

Decision record: maintainer approved the per-family parser architecture, json5, shfmt-py, and all-constants-minus-docstrings Python scope, 2026-12-24.

Implementation handoff: `~/.cache/tmp/opencode/handoff-dot486-dot493-20261224T224700Z.md` — machine-local to pop-os (not in the repo; the other machine has no copy). The durable design record is this task plus the committed decision memo (`backlog/docs/dot486-decision-memo.md`). Key phrase `DOT486-DOT493-HANDOFF`; the handoff carries the snapshot, ordered next actions, and the fail-loud deviation this task deliberately takes against docs/PYTHON.md's skip convention.

Subtask facts (2026-12-24, maintainer-authorized subagent execution): worktree `.worktrees/d68f3227_sub_dot493`, branch `dot-493-scan-parse` stacked off `dot-486-guard-callers`, one writer (the subagent), orchestrator ses_d68f32276ffe4Xb4zrAA7P5Bss holds the claim and merges back to the parent branch. Scope, done-condition: this file + the decision memo by reference.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The TOML, YAML, JSON/JSONC, Python, shell, and template families classify through their documented parsers with no hand-rolled comment/quote/escape parsing remaining
- [ ] #2 The 30-row edge-case register passes: every structurally-solvable case is covered by the parser chain and every remaining limitation is recorded with its threat-model reason — reopened 2026-12-25: executable Go-template actions (`output`/`exec`) are discarded before classification, so an unpinned invocation inside one passes the guard (roborev 1365 finding 2); DOT-499 carries the fix and this checkbox's restoration
- [x] #3 Each family's classification is seen to fail under mutation of its parser choice or scope
- [x] #4 shfmt-py and json5 are registered in the test group with the hazard claim flow, and the suite fails loud (not skips) without them
- [x] #5 uv run --frozen pytest tests/topics/test_dotagents_version_owner.py -q passes
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->

<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Implemented 2026-12-24/25 by the subagent writer in `.worktrees/d68f3227_sub_dot493` (branch `dot-493-scan-parse`), merged back to `dot-486-guard-callers` by the orchestrator. Commits: 670827166 (test deps), 0aa1ad3a0 (the rearchitecture), 4ad103a8d (__pycache__ skip). Focused suite 25 passed; full suite's failure list equals the two documented trunk-red entries only; corpus run: 781 files, 0 strip failures, one spec occurrence found (the pin key, structurally).

Seven mutations prove the parser chain (M1 TOML→raw, M2 shfmt→hand-rolled, M3 Python scope+docstrings, M4 .jsonc→stdlib json, M5 YAML→raw, M6 raw template parse, M7 downgrade→re-raise), recorded as trailers on 0aa1ad3a0. Review 1337 answered per finding (comment #123) and closed — all six findings dissolve structurally or are fixed (A16 included).

Deviations from the memo, recorded: (1) shfmt-py ships a binary only — the integration is the `shfmt --to-json` subprocess (CLI-subprocess use-mode at dev time, as leg B measured), not a library import; (2) json5's Python package (dpranke/pyjson5) is **Apache-2.0**, not MIT — the memo cited the JS implementation's license; maintainer confirmation requested; (3) template strip is position-aware (whole-action lines become inner comments, inline actions the atom `0`, skeleton line N = source line N) because vacuum and bare substitution each break real files; (4) family-parse failures raw-downgrade with a recorded ledger pinned in both directions (`test_raw_surfaces_match_the_recorded_ledger`) — four pre-existing unparseable surfaces queued as DOT-496; (5) no-family inner languages (plist/ini/tsv/js/gitconfig — 28 files) scan raw by policy, queued as DOT-497; (6) `__pycache__` added to discovery skips.

Remaining for the maintainer: push the branch, open the PR (refresh the stale body; carry the fail-loud deviation and the json5 license correction), and confirm the Apache-2.0 posture. Push-gate state, corrected 2026-12-25 (roborev 1385): 1337 is closed, but further open failing reviews existed on the branch's commits (1280, 1311, 1326, 1336, 1365, 1373) and on the queue commits — all are answered and closed alongside this record's revision; the live correctness findings (1365's seven, 1373's regression gap) are queued as DOT-499, and AC #2 stays unchecked until DOT-499 lands.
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
<!-- RUN_HISTORY_ENTRY:BEGIN -->
```yaml
event_id: run-0d5287904ae94f13a5ae1348091fa0b8
type: release_task
actor: ses_d68f32276ffe4Xb4zrAA7P5Bss
timestamp: '2026-12-25T01:24:47.748896Z'
result: succeeded
task_id: DOT-493
from_status: inprogress
to_status: todo
```
Implementation complete and merged to dot-486-guard-callers; review 1337 closed; PR awaits the maintainer's push (agents cannot push).
<!-- RUN_HISTORY_ENTRY:END -->
<!-- SECTION:RUN_HISTORY:END -->
