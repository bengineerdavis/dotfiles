---
id: DOT-496
title: Repair or decide the four raw-downgraded broken surfaces
status: To Do
created_date: 2026-12-25 01:20
dependencies:
- DOT-493
updated_date: 2026-12-25 04:50
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
DOT-493's rearchitected scan raw-downgrades four pre-existing surfaces it cannot parse — every line a candidate, zero false negatives, a documented false-positive window — and each needs the author's intent before repair. Measured 2026-12-24/25: `home/bin/executable_cd` (broken bash: the `if` at line 10 has no `fi`; `bash -n` rc=2), `home/bin/executable_upgrade-all.sh` (broken beyond safe repair: missing `fi`s, a spliced subshell, dead code; the target scripts are never executed — intent unclear), `home/dotfiles/bootstrap/tasks-hold.yaml` (the `.yaml` suffix lies; content is shell/prose for a parked topic), `home/dot_config/opencode/opencode.jsonc.tmpl` (branchy Go template; the static skeleton spans both if/else arms so it is not valid JSONC; render-time scanning was rejected by the DOT-486 research as machine-state-dependent).

Ship:

- Per surface: repaired with mutation evidence, or its raw-downgrade justified in the scan's ledger with the intent decision recorded.
- The raw-surface ledger (`test_raw_surfaces_match_the_recorded_ledger`) shrinks or each entry stays justified in both directions.

Constraints:

- Behavior changes to payload files are the author's call — repair candidates are proposed, not applied silently; ambiguous intent (upgrade-all.sh) stops for a decision.
- `bash -n` and the mutation rule bind any shell repair; chezmoi status before editing `home/bin` sources (drift check).
- The scan's FN=0 guarantee is never weakened to fix a surface.

Decision record: the four surfaces were measured unparseable during DOT-493's corpus run and queued rather than repaired, 2026-12-24.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each of the four surfaces is either repaired with mutation evidence or carries a recorded intent decision keeping its raw-downgrade justified
- [ ] #2 The scan's raw-surface ledger and `test_raw_surfaces_match_the_recorded_ledger` agree with the post-task state in both directions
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
