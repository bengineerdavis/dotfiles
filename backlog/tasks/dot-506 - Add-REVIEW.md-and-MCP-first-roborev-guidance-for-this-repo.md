---
id: DOT-506
title: Add REVIEW.md and MCP-first roborev guidance for this repo
status: To Do
created_date: 2026-12-27 00:52
labels:
- tooling
priority: medium
references:
- backlog/tasks/dot-374 - Find-why-roborev-MCP-lists-no-repo-for-the-dotfiles-checkout.md
updated_date: 2026-12-28 00:52
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: `roborev doctor` reports 0 failures and 2 warnings, one being "no review guidelines" because this repo has no `REVIEW.md` (or `.roborev.toml` review_guidelines), so reviews run on generic instructions. OpenCode has no roborev Agent Hook profile (`roborev agent hook dump --agent opencode` returns unsupported), so the configured MCP server is the only agent-facing query/comment surface; MCP is passive (review creation/cancellation stay CLI-only) and AGENTS.md does not name its tools or state how review failures surface.

Ship:

- Add `REVIEW.md` at the repo root (or configure `review_guidelines` in `.roborev.toml`) with project review conventions and known non-issues so `roborev doctor` no longer warns.
- Update AGENTS.md § Answer the roborev reviews (and any linked review guidance) with the OpenCode reality: MCP tools are available for review data/comments/closing, CLI remains for review creation/cancellation, and Agent Hook reminders are unsupported in OpenCode; keep the git hooks as the enforcement path.
- Add a check or probe that the repo's review guidelines exist and the documented path names a working tool surface.

Constraints:

- Do not claim MCP enforces reviews; no custom MCP enforcement layer.
- OpenCode configuration source changes stay under `home/`; root `REVIEW.md`/`.roborev.toml`, `AGENTS.md`, and their repository tests are in scope. All changes land by PR; do not edit deployed `~/.config/opencode` directly.
- Keep references aligned with template-layer APT-26/APT-38/APT-69 work; dotfiles owns its own REVIEW.md and local guidance.

Related: DOT-374 (MCP list-repos prefix bug), DOT-304/DOT-505 (roborev waits), DOT-482 (pre-push gate), APT-26, APT-38, APT-69.1, APT-69.3, APT-71.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 REVIEW.md or .roborev.toml review guidelines exist and `roborev doctor` no longer warns about missing review guidelines
- [ ] #2 AGENTS.md documents the MCP tools, CLI fallback, and that OpenCode has no Roborev Agent Hook reminders
- [ ] #3 A check or probe verifies the review-guidelines artifact and documented guidance; relevant tests pass with mutation evidence if a test changes
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->
Baseline before fix (2026-12-26): `roborev doctor` reported 0 failures and 2 warnings, including `[warn] no review guidelines; reviewers only see generic instructions`.
Cross-reference 2026-12-26: template-layer counterpart filed as APT-76 (agentic-project-template PR #32) for stamping/verifying the Roborev MCP server in stamped OpenCode projects; related template tasks APT-26/38/56/69/69.1-69.3/70/71/73.
2026-12-27 retro cross-reference: stale roborev mcp serve processes were observed (7 processes, ~303 MB RSS, oldest ~15 days; later re-check 9) parented by opencode serve; add this count/age/RSS to the doctor/rework check or follow-up task DOT-522 rather than treating MCP as enforcement. Template counterpart APT-76 (PR #32); MCP prefix filtering bug is DOT-374.
<!-- SECTION:IMPLEMENTATION_NOTES:END -->
## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done
<!-- DOD:BEGIN -->
<!-- DOD:END -->
