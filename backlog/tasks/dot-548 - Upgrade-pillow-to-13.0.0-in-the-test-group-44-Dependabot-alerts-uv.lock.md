---
id: DOT-548
title: Upgrade pillow to 13.0.0 in the test group (43 Dependabot alerts, uv.lock)
status: To Do
created_date: 2027-01-01 18:36
references:
  - https://github.com/bengineerdavis/dotfiles/security/dependabot
  - backlog/tasks/dot-545 - Triage-Dependabot-alerts-and-break-them-up-by-topic.md
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

Dependabot alerts #1-#27, #29-#39, #41-#45 excluding #47 (43 open alerts, pip ecosystem, manifest uv.lock) flag Pillow 12.3.0; every flagged range clears at Pillow 13.0.0 (current PyPI release). Severity split across these 43 rows: 5 critical, 24 high, 14 medium. The one pillow alert NOT covered here is #47 (GHSA-rr9w-vmjp-9cg9, range \<=13.0.0, no patched release yet) — tracked as upgrade-wait in decision-13 (backlog/decisions/decision-13 - Dependabot-pillow-alert-47-waits-on-upstream-no-patched-release-exists.md).

Entry path: Python tooling — pillow is a direct dependency of the root pyproject.toml 'test' group (pyproject.toml:14), locked at 12.3.0 in uv.lock. Reachability: reachable — tests/ollama_evals imports PIL at module level, and the eval renderer home/dotfiles/apps/ollama/files/ollama-evals uses Image/ImageDraw/ImageFont; exposure is dev-only (locally generated images, no untrusted input), but the code path runs on every eval-bearing suite run.

Fix: bump pillow to the first release clearing every flagged range (13.0.0 is current on PyPI and clears all of them): uv add --group test 'pillow>=13' and re-lock, never a hand edit of uv.lock. Register the dependency change per AGENTS.md § Cross-repo changes. The deployed ollama-evals script declares its own unpinned PEP 723 pillow dep and resolves independently of uv.lock — no payload change needed.

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [ ] #1 gh api repos/bengineerdavis/dotfiles/dependabot/dependabot alerts for pillow return zero open rows other than alert #47 (GHSA-rr9w-vmjp-9cg9) after uv lock --upgrade-package pillow && uv lock lands with pillow>=13.0.0 — alert #47 stays open and visible per decision-13 (backlog/decisions/decision-13 - Dependabot-pillow-alert-47-waits-on-upstream-no-patched-release-exists.md), which records it upgrade-wait until a Pillow release outside its vulnerable range (<=13.0.0) exists; the suite still passes with the new major version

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
