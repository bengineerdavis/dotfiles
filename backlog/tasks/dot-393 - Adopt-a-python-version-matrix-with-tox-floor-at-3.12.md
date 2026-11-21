---
id: DOT-393
title: Adopt a python version matrix with tox, floor at 3.12
status: To Do
created_date: 2026-11-19 20:58
updated_date: 2026-11-19 21:31
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

Why: the repo claimed `requires-python = ">=3.14"` with the comment "what
both machines run" — a statement about the author's machines, not the code — and
tested only whatever interpreter mise happened to provision. A floor that is
never exercised is a claim, not a guarantee.

Author decision 2026-11-19: versions still receiving upstream security fixes
count as supported, so 3.12 is the absolute floor and 3.10/3.11 are disregarded
entirely (3.10 is EOL 2026-10-01; 3.11 cannot resolve because `ansible-core` in
the test-vm group requires >=3.12 — measured, not assumed).

This is the immediate blocker for the streaming work too: a 26.5 MB HAR needs
12,234,508 tokens against a 262,144 context, so large-input handling has to be
proven across interpreters before it is trusted.

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [ ] `tox.toml` declares 3.12, 3.13, 3.14, 3.15 plus an on-demand `dev` env
- [ ] `tox list` shows the four versions as defaults and `dev` as additional
- [ ] `tox run -e 3.12` runs the suite green apart from the known-failure baseline
- [ ] the `python-matrix` pre-push hook passes when actually exercised as a push hook
- [ ] PR #180 merged, and the worktree retired

<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->

Work is committed on branch `pii-redactor-streaming` (HEAD `fb12d64d`,
31 ahead of `origin/main`, 0 behind, clean tree) in worktree
`~/.local/share/chezmoi/.worktrees/pii-redactor-streaming`.

HANDOFF DOCUMENT: `.worktrees/handoff-tox-matrix.md` in that worktree (gitignored
via `.worktrees/`). Read it first — it carries the exact resume commands.

BLOCKER: publishing needs a force-push. The remote tip `96dad3fa` is a
`github-actions[bot]` "Merge branch 'main' into pii-redactor-streaming" commit
that is not in the checkout's object database (no `git fetch`, which is
prohibited). A normal push is rejected; force-push is deny-tier for agents.
The author must run:

```
cd ~/.local/share/chezmoi/.worktrees/pii-redactor-streaming
git push --force-with-lease=refs/heads/pii-redactor-streaming:96dad3fa8925adc5612b12a0e706b7f1e41a3df5 \
  origin pii-redactor-streaming
```

Safe: the only discarded commit is the bot's merge, which the next automated
branch update recreates.

CHECKS RUN: `pytest tests/test_python_floors.py` 175 passed; the herdr ansible
syntax test passed; `tox run -e 3.12` 1622 passed with 2 baselined lore
failures; `tox p -e 3.14,3.15` ~1622 passed; full suite on 3.14 1548 passed with
gate exit 0; ruff/ruff-format/pyrefly clean on changed files; prek commit hooks
passed on every commit.

VERIFIED: all four environments pass together in parallel (1624 passed, 2
baselined lore failures), and `python3 scripts/check_python_matrix.py` exits 0.
The hook has not been exercised by an actual `git push`, because the push is
blocked below.

The matrix earned its keep immediately: running 3.12 for the first time found
that `tools/skill-trust` used PEP 758 syntax while declaring 3.14, so a 3.12 run
could not import it, and that the floors guard probed with a 3.14-only construct
so it failed on 3.12 for a reason unrelated to what it guards. It also exposed
two test-isolation bugs: the ansible collections path was shared machine state,
and the ansible probe reached the shared uv cache — both of which made parallel
runs fail on races rather than defects.

TWO DEFECTS FOUND by running 3.12 (the argument for the matrix in one line):
`tools/skill-trust` used PEP 758 syntax while declaring 3.14, and the root suite
collects `tools/`, so a 3.12 run could not import it; the floors guard probed
with a 3.14-only construct, so on 3.12 it failed for a reason unrelated to what
it guards.

FOLLOW-UPS: `docs/CROSS-PLATFORM.md` may name the wrong Python (says Debian 12
ships 3.10.12; it ships 3.11.2 — verify on the host). `tools/skill-trust` has no
standalone test invocation, which is how its floor drifted from its formatter
target. The baseline gate's EXPECTED_FAILURES is ~86% stale (DOT-314).

RETRO: `docs/PYTHON.md` § Support window records the five measured findings
(a floor nothing runs is a choice; a formatter target can silently redefine
the floor; `feature_version` cannot teach an old parser new syntax; shared
machine state defeats parallelism; the interpreters are the cheap part).
Changelog fragment: `changelog.d/20261119_210000_python_matrix_retro.md`.
Decision record: `docs/research/tox-python-matrix.md` § Decided (2026-11-19).

Do not hand-edit `.lore.md`; a daemon rewrites it and it conflicts. Do not delete
the baselined lore assertions — DOT-305 owns that content loss.

<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done

<!-- DOD:BEGIN -->

<!-- DOD:END -->
