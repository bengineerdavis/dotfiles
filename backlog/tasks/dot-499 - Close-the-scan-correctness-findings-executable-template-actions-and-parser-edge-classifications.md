---
id: DOT-499
title: 'Close the scan correctness findings: executable template actions and parser-edge
  classifications'
status: To Do
created_date: 2026-12-25 04:50
dependencies:
updated_date: 2026-12-25 04:50
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Roborev review 1365 (of the DOT-493 rearchitecture commit) found seven correctness findings in the new scanner, and review 1373 found the `__pycache__` exclusion lacks regression coverage; the pre-rearchitecture reviews (1280, 1326) left three items whose resolution under the new parser chain is asserted but not proven. DOT-493's coverage AC #2 is reopened until this lands.

Ship:

- Review 1365's seven findings fixed with mutation evidence: (1) Go-action nesting is literal-aware so `{{ "{{" }}` sequences in `.chezmoi.toml.tmpl` parse and literal text between actions is scanned; (2) arguments to command-executing template functions (`output`, `exec`) are classified, so an `@latest` action is rejected and an exact-pin action accepted; (3) shell occurrences are per reconstructed word, so `@sentry/dotag''ents@latest` is flagged and `@sentry/dotagents@"3.4.0"` accepted; (4) byte-string constants are classified with decode failures not suppressed; (5) scan results are not reused across fixture rewrites (distinct filename, cache clear, or content-keyed cache) and all three TOML header spellings independently reach dispatch; (6) whitespace-only template lines pass through verbatim so the promised source-line alignment holds (the `daily_scan.sh.j2` line-247→271 drift fixed); (7) the raw ledger pins `RAW_FILES` in the reverse direction — a repaired file fails the ledger test until its entry is removed.
- Review 1373's finding: a discovery-level regression test proving `__pycache__` bytecode files are excluded while sibling sources are scanned.
- Verify-or-fix items carried from reviews 1280/1326 against the new chain: a behavioral discovery regression for a non-`executable_`-prefixed sourced file (e.g. claude.zsh); version-capture boundaries including the `@sentry/dotagents-lib` sibling-package case; the skip-parts check operating on repository-relative components only.

Constraints:

- Dependency note (2026-12-25, roborev 1401): the formal DOT-493 dependency was removed because it formed a completion cycle — DOT-493's AC #2 is blocked on this task, so a hard dep made this task undispatchable while DOT-493 stays open. The code ordering holds in prose instead: this task's branch **stacks on `dot-493-scan-parse`** (the merged state of `dot-486-guard-callers`), and DOT-493 remains open until this task restores AC #2. The hand edit of the frontmatter dependency list is verified by the board and the eligible check below.
- Extends DOT-493's approved design; accuracy over performance; every fix carries Mutation:/Failing-test: trailers.
- DOT-493's AC #2 stays unchecked until this lands; its restoration is part of the done condition.

Decision record: the findings were measured live by roborev on the merged branch; queued rather than patched silently, 2026-12-25.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 All seven review-1365 findings are fixed with mutation evidence, including the output/exec action classification regression (an `@latest` action rejected, an exact-pin action accepted)
- [ ] #2 The `__pycache__` discovery exclusion has deterministic regression coverage
- [ ] #3 The three carried verify-or-fix items are each verified resolved against the new chain or fixed with mutation evidence
- [ ] #4 DOT-493's AC #2 is restored to checked with the focused suite green: uv run --frozen pytest tests/topics/test_dotagents_version_owner.py -q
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
