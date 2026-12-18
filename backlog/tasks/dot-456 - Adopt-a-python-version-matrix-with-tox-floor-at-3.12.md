---
id: DOT-456
title: Adopt a python version matrix with tox, floor at 3.12
status: Done
created_date: 2026-11-19 20:58
updated_date: 2026-12-18 03:49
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

- [x] `tox.toml` declares 3.12, 3.13, 3.14, 3.15 plus an on-demand `dev` env
- [x] `tox list` shows the four versions as defaults and `dev` as additional
- [x] `tox run -e 3.12` runs the suite green apart from the known-failure baseline
- [ ] the `python-matrix` pre-push hook passes when actually exercised as a push hook
  (run via `python3 scripts/check_python_matrix.py` — exit 0; not yet fired on a real `git push`)
- [x] PR #180 merged, and the worktree retired
  (superseded: #180 closed, work merged as #230 + #233)

<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->

MERGED 2026-12-18 — landed as two PRs:
- #230 `pii-redactor: move the tool into its skill` (branch `pii-redactor-skill-home`)
  — the shim, the `-R` reasoning-leak fix, the moved suite.
- #233 `tox: prove the python matrix, and run it at push` (branch `python-matrix`)
  — `tox.toml`, floor `>=3.12`, the `python-matrix` pre-push hook, the CI
  `requires-python` assertion change, the DOT-448/456 renumber.

Verified on main after merge: `tox.toml` present, `requires-python = ">=3.12"`,
`home/bin/executable_pii-redactor` is the 95-line shim, `prek.toml` carries
the `python-matrix` hook.

CHECKS RUN (branch): `tox p -e 3.12,3.13,3.14,3.15` 1624 passed / 2 baselined
lore failures; `python3 scripts/check_python_matrix.py` exit 0; full suite
1775 passed; ruff/ruff-format/pyrefly clean; prek hooks passed per commit.
CI on #233 passed (`workflow_dispatch` run 50218763878 success).

NOT VERIFIED: the pre-push hook has not fired on a real `git push` yet — the
push is by the author and the hook runs locally.

What the matrix found the first time 3.12 ran: `tools/skill-trust` used PEP 758
syntax while declaring 3.14 (so a 3.12 run could not import it); the floors
guard probed with a 3.14-only construct (so on 3.12 it failed for a reason
unrelated to what it guards); two test-isolation races (shared ansible
collections path, shared uv cache) made parallel runs fail on races.

FOLLOW-UPS: `docs/CROSS-PLATFORM.md` may name the wrong Python (says Debian 12
ships 3.10.12; it ships 3.11.2 — verify on the host). `tools/skill-trust` has
no standalone test invocation. Baseline EXPECTED_FAILURES is ~86% stale
(DOT-314).

RETRO: `docs/PYTHON.md` § Support window (five measured findings);
`changelog.d/20261119_210000_python_matrix_retro.md`;
`docs/research/tox-python-matrix.md` § Decided (2026-11-19).

Do not hand-edit `.lore.md`; a daemon rewrites it. Do not delete the baselined
lore assertions — DOT-305 owns that content loss.

<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done

<!-- DOD:BEGIN -->

<!-- DOD:END -->
