---
id: DOT-486
title: Make the dotagents version-owner guard cover every caller and npm spelling
status: Done
created_date: 2026-12-21 04:29
updated_date: 2026-12-30 06:54
orchestration:
  status_key: todo
  version: 2
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

The DOT-410 drift test scans three hardcoded files and rejects only `@latest` or an explicitly different version. Session review found that standalone `skill-trust resolve` still fetches through `@latest`, while `npx -y @sentry/dotagents` has no version suffix for the regex to catch but still selects the registry's default dist-tag.

Ship:

- Route standalone `skill-trust resolve` through the pinned `dotagents` executable and cover every executable dotagents inventory or sync surface, including `tools/skill-trust/skill_trust/cli.py`, without treating comments or changelogs as invocations.
- Reject unversioned npm package specs; accept only the bare pinned executable or an explicit package version equal to the mise pin.
- Add mutation coverage proving that a newly discovered caller and an unversioned-npx spelling each fail the guard.

Constraints:

- Preserve the documented bootstrap path that invokes npx with the exact pin, and preserve PR #187's false-positive fix for prose that merely mentions dotagents.
- Coordinate with the active PR #225 and skill-trust owners; land this as follow-up work rather than rewriting their branches.
- Prove each mutation fails before running `uv run --frozen pytest tests/topics/test_dotagents_version_owner.py -q` as the focused verification.

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [x] #1 Standalone skill-trust resolve uses the pinned executable, and every executable inventory or sync surface is covered without comment or changelog false positives
- [x] #2 An unversioned npm package spec fails, while the bare pinned executable and an explicit spec equal to the mise pin remain valid
- [x] #3 Removing a caller from the hardcoded surface list and inserting unversioned npx are both seen to fail the guard
- [x] #4 uv run --frozen pytest tests/topics/test_dotagents_version_owner.py -q passes

<!-- AC:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->

<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->

Implemented on branch `dot-486-guard-callers` (worktree `dot-410-semantic-closeout-retro`, reused at the maintainer's direction), commit bb480fbf: skill-trust's default inventory is the bare pinned binary mirroring `guard_dotagents_list_cmd` (mirror enforced by a test reading both); the pii-redactor shim's not-found message points at the pinned binary instead of unpinned npx; the version-owner test now discovers callers by scanning executable files under the payload, `tools/`, and `scripts/` — only the mise pin declaration (`npm:`-prefixed) or an explicit version equal to the pin is accepted.

Mutation evidence, each seen to fail before the fix commit: a newly created executable invoking `npx @sentry/dotagents@latest` fails `test_no_surface_picks_an_unpinned_package_spec` (a hardcoded list could never have seen it), and restoring the unversioned npx spelling in the pii-redactor message fails the same test. AC #3's "remove a caller from the hardcoded list" is structurally vacuous under discovery — there is no gating list left — so the stronger equivalent (a caller outside any list) was proven instead.

Scope decisions: the pii-redactor line is heredoc prose but a command spelling instructing an install, so it is in scope and fixed rather than exempted; markdown, changelogs, and comment lines stay excluded per the command-not-word split. The task constraint's "PR #187" pointer is stale — 187 is the ADHD loader merge; the actual prose false-positive fix is 237d7be85. CI does not invoke skill-trust (no workflow references it), and the pinned bootstrap npx path in the mise config comment is preserved.

Focused verification: 6 passed (was 4). `tools/skill-trust` suite: 122 passed. Full suite deferred at implementation time: three other sessions' python-matrix runs held the machine (load 25); CI runs the authoritative suite on the PR. Deployed-copy note: `~/bin/pii-redactor` still carries the pre-shim Python (source is ahead; apply pending with the author) — observed, not caused by this change.

2026-12-24 status: branch `dot-486-guard-callers` carries five commits (eb2c95f4f, 98bd40a8, 5b90fb0e, 67cff3c0, b6c25641) answering roborev reviews 1281, 1331, 1332, 1333, 1335 — every fix mutation-proven (5b90fb0e answers 1331; 1332 reviewed that commit and was closed with answers). The whole-branch review loop (1337 round 4) demanded per-language string-escape tables, shebang interpreter sniffing, and JSONC block-comment parsing — a multi-language lexer accreting one corner per round. The maintainer directed research before answering: community tools (semgrep, bandit, detect-secrets, bashlex, stdlib tokenize/tomllib/yaml) vs the hand-rolled scanner, per-language, with a license constraint (personal+work) and an edge-case coverage matrix as the deliverable. Branch push is held pending the design decision; open review 1337 records the pause.

2026-12-24 (2): the maintainer separated licensing from use-mode (library import vs CLI/subprocess vs vendored) and directed that edge cases come from this repo's backlog and history, not just reviewer rounds. The edge-case register (30 cases, cited, including the measured raw-text-vs-parsed-structure lesson in `.ansible-lint-rules/injected_fact.py` and the ansible-lint custom-rule wiring precedent) lives at `backlog/docs/dot486-edge-case-register.md`, with the decision memo at `backlog/docs/dot486-decision-memo.md` — both committed 2026-12-25 (the three research legs' raw findings remain in the worktree's gitignored `.scratch/`). The decision memo will cross-feed DOT-414, which mandates the same review-best-practices method.

<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

Landed 2026-12-29: merged to main as 795d049b (dot-486-guard-callers at 8127954ce, which had merged origin/main twice — zero conflicts both times). Full suite on the merged tree: 2 failed / 2001 passed, both the known tests/docs baseline pair (test_lore_md_rules_survive, trunk red). The post-research commits 0aa1ad3a0 (parser-based scan — stdlib/shfmt-py/json5; deps registered in 670827166) and 4ad103a8d (pycache skip) answered the 1337 round-4 pause; review 1337 closed, no open reviews on the branch. Apply of the deployed-tree shim docstring is held with the author (targeted apply pending).

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done

<!-- DOD:BEGIN -->

<!-- DOD:END -->

## Run History

<!-- SECTION:RUN_HISTORY:BEGIN -->

<!-- RUN_HISTORY_ENTRY:BEGIN -->

```yaml
event_id: run-e570c8991c8b43809ccd62badd70a3c7
type: claim_task
actor: ses_d68f32276ffe4Xb4zrAA7P5Bss
timestamp: '2026-12-21T05:34:39.191821Z'
result: succeeded
task_id: DOT-486
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '3600'
```

DOT-486 implementation from the dot-410 retro handoff; worktree dot-410-semantic-closeout-retro, branch renamed dot-486-guard-callers; maintainer chose this slice

<!-- RUN_HISTORY_ENTRY:END -->

<!-- RUN_HISTORY_ENTRY:BEGIN -->

```yaml
event_id: run-ae7c9dfd029e4879a529180b7598a843
type: release_task
actor: ses_d68f32276ffe4Xb4zrAA7P5Bss
timestamp: '2026-12-24T22:23:19.346661Z'
result: succeeded
task_id: DOT-486
from_status: inprogress
to_status: todo
```

<!-- RUN_HISTORY_ENTRY:END -->

<!-- SECTION:RUN_HISTORY:END -->
