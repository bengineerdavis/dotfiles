---
id: DOT-497
title: Extend the scan's parser families for the RAW_INNER_SUFFIXES gap
status: To Do
created_date: 2026-12-25 01:20
dependencies:
- DOT-493
updated_date: 2026-12-25 04:50
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
DOT-493's approved family set has no parser for plist/ini/tsv/js/gitconfig template innards (28 files) or the two suffixless non-program `dot_` files, so they scan raw — every line a candidate, zero false negatives, a documented false-positive window recorded in `RAW_INNER_SUFFIXES` at suffix granularity. Stdlib `xml` and `configparser` cover at least the plist and ini families; whether js and gitconfig deserve walkers or stay raw with justification is open.

Ship:

- Parser families for the gap where stdlib covers them (xml for plist, configparser for ini), with the same structural classification and loud-failure semantics as the DOT-493 families.
- A recorded decision per remaining suffix: walker implemented, or raw with its threat-model reason.

Constraints:

- Extends the DOT-493 approved design — the claiming session confirms scope with the maintainer before adding families beyond stdlib.
- Accuracy over performance; every new family carries mutation evidence per DOT-493 AC #3's rule.
- No dependency additions expected; if one is needed, the licensing and registration rules of DOT-493 apply.

Decision record: the gap was measured during DOT-493's corpus run and queued rather than silently extended, 2026-12-24.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Plist and ini template innards classify structurally through stdlib parsers, with mutation evidence per family
- [ ] #2 Every raw-scan gap named by this task carries a recorded walker-or-raw decision with its threat-model reason — the remaining `RAW_INNER_SUFFIXES` entries, `home/dot_gitconfig.tmpl` (in `RAW_FILES` for having no inner suffix), and the two suffixless non-program `dot_` files
- [ ] #3 The focused scan suite passes: uv run --frozen pytest tests/topics/test_dotagents_version_owner.py -q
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
