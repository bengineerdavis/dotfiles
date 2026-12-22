---
id: DOT-489
title: Move roborev to mise pipx (uv) on both OSes
status: To Do
created_date: 2026-12-21 20:36
labels:
- roborev
- mise
priority: medium
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: roborev went offline on 2026-12-21 because three install channels competed (kenn-io/tap brew formula, mise github:kenn-io/roborev 0.74/0.75/0.79, .deb on Debian). The mise shim ran v0.75, which cannot open the v0.79 daemon database (schema 27 > 14), and the opencode MCP server died with it. Stopgap applied 2026-12-21: stale github: installs uninstalled; daemon runs the brew v0.79 binary.

Ship:
- install claims pipx:roborev through mise use -g, probe-first (gita pattern), then probes roborev on PATH and fails with the fix
- migration removes the kenn-io/tap formula and any github:kenn-io/roborev installs; the Debian .deb route is retired
- upgrade restarts the roborev daemon when the installed version changed
- remove runs mise unuse --global pipx:roborev; hooks and review database stay
- topic_requires lists mise and uv; tests follow tests/gita with a mutation seen to fail

Constraints: mise use -g writes the deployed config, not source — commit the source entry in the same PR (DOT-240). Measured 2026-12-21: pipx:roborev installed 0.79.0 in 4.3s via uv; PyPI provenance publisher is kenn-io/kenn-dist publish-pypi.yml.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 install claims pipx:roborev probe-first and fails with the fix when roborev is absent
- [ ] #2 brew tap formula and github: installs are removed; Debian .deb route retired
- [ ] #3 upgrade restarts the daemon after a version change
- [ ] #4 remove unuses pipx:roborev and keeps hooks and review data
- [ ] #5 topic.yml requires mise and uv; a test is seen to fail under mutation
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
