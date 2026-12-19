---
id: DOT-472
title: Point skill-trust's default inventory command at the pinned dotagents binary
status: To Do
created_date: 2026-12-18 17:07
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
One version owns dotagents state (DOT-410, PR #225): the mise pin owns the version, and provisioning surfaces run the pinned binary by name. skill-trust grew a configurable inventory command while DOT-410 was in flight — tools/skill-trust/skill_trust/cli.py:41 carries _INVENTORY_CMD_DEFAULT = "npx -y @sentry/dotagents@latest --user list --json" (committed on main), a fifth @latest surface the DOT-410 test deliberately left to the owning session. Measured 2026-12-18: an in-flight edit in another session extended the DOT-410 test to cover this surface and fixed the default, then discarded the edit; the finding is handed off here rather than folded into PR #225, because skill-trust/cli.py has an active writer.

Ship:

- _INVENTORY_CMD_DEFAULT runs the pinned binary by name (dotagents --user list --json) or takes the command from a parameter whose default is pinned-version-only; @latest leaves the default.
- The DOT-410 drift test (tests/topics/test_dotagents_version_owner.py) adds skill-trust/skill_trust/cli.py to VERSION_CALLING_SURFACES and the pinned-version npx rule covers it.

Constraints:

- Coordinate with the active skill-trust session before editing cli.py; one writer per file.
- The DOT-410 rule stands: the pin is the only version source; a bootstrap npx call is allowed only at the pinned version.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 skill-trust's default inventory command invokes the pinned dotagents binary by name, or a pinned-version-only parameter default
- [ ] #2 The DOT-410 drift test covers skill-trust/skill_trust/cli.py and passes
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
