---
id: DOT-523
title: Prune AGENTS.md incident history behind docs pointers
status: To Do
created_date: 2026-12-28 00:47
labels:
- docs
priority: medium
dependencies:
- DOT-463
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: AGENTS.md is 1,173 lines / 66 KB and changed twice mid-session on 2026-12-27. Much of that size is incident narrative and explanation that belongs behind pointers to docs/ per the writing guidance; always-loaded steering material should carry normative rules and navigation pointers, not sediment.

Ship:

- Audit AGENTS.md sections and move incident histories and command-failure narratives (Working alongside other sessions, Three commands that fail, Cross-session hazards histories) into the owning docs/ references, leaving concise rules and pointers; keep the Known-failures table synchronized with scripts/check_suite_baseline.py.
- Preserve every normative rule and pointer reachability test; state a measurable reduction in always-loaded lines/bytes and re-run the docs convention tests.
- Coordinate with DOT-463's AGENTS-vs-docs placement policy so the pruning applies the settled boundary rather than inventing a second one.

Constraints:

- Governance doc change: branch and PR for human review, not direct main.
- Do not delete or weaken normative rules, merge gates, trust-ladder rules, or tests/docs guards; do not edit .lore.md.
- Judgement work, not a new lint budget; no new static check unless a specific drift pattern merits one.

Related: DOT-463, DOT-514, DOT-516.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 AGENTS.md incident/explanation material is moved behind links to owning docs entries, with normative rules and navigation pointers preserved
- [ ] #2 Known-failures table remains synchronized with scripts/check_suite_baseline.py and tests/docs convention checks pass
- [ ] #3 The change records measured before/after always-loaded size and applies DOT-463's placement policy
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
