---
id: DOT-514
title: 'AGENTS.md: document push-gate duration and backgrounding pushes'
status: To Do
created_date: 2026-12-27 21:49
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Three push attempts on 2026-12-27 died mid-gate on shell timeouts (120 s and
600 s) and read as hangs: the pre-push gate runs the full python matrix
(~8 min measured, per prek.toml's own comment) plus branch reviews, so any
foreground push outlives a normal timeout and returns nothing.

Ship:

- one line in AGENTS.md § Commands: a push runs the full pre-push gate — the
  python matrix alone measured ~8m17s (prek.toml, 2026-12-27) and reviews
  and other hooks add variable time on top. Until DOT-515 measures where
  ask-tier approval prompts surface, an ask-tier push stays in a foreground
  shell with an adequate timeout or resolves by explicit author handoff;
  once surfacing is established, non-interactive pushes belong in a
  background shell. Silence mid-gate is normal, not a hang; never re-type a
  timed-out push blindly

Constraints:

- AGENTS.md is a governance doc: branched, PR'd, human-reviewed; one line,
  referencing the existing gate sections instead of restating them
- single source of truth: the gate's mechanics stay in prek.toml and
  docs/BRANCH-SYNC.md; the line adds only the duration-and-backgrounding
  expectation
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 AGENTS.md § Commands carries one line stating that a push runs the full pre-push gate — the python matrix alone measured ~8m17s (prek.toml) with reviews and other hooks adding variable, unmeasured time
- [ ] #2 the line states silence mid-gate is normal, not a hang, so a timed-out foreground push is not re-typed blindly
- [ ] #3 the line makes backgrounding conditional on DOT-515's measured prompt-surfacing result: until then, ask-tier pushes stay foreground with an adequate timeout or resolve by explicit author handoff
- [ ] #4 no duplication: the note references the existing gate sections rather than restating them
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
