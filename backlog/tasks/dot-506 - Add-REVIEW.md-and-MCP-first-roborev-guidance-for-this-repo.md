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
updated_date: 2026-12-27 01:08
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
- Source changes stay under `home/` and land by PR; do not edit deployed `~/.config/opencode` directly.
- Keep references aligned with template-layer APT-26/APT-38/APT-69 work; dotfiles owns its own REVIEW.md and local guidance.

Related: DOT-374 (MCP list-repos prefix bug), DOT-304/DOT-505 (roborev waits), DOT-482 (pre-push gate), APT-26, APT-38, APT-69.1, APT-69.3, APT-71.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 REVIEW.md or .roborev.toml review guidelines exist and roborev doctor (v0.79.0)
Repository: /home/bdavis/.local/share/chezmoi

Configuration
  [ok]   global config is valid (/home/bdavis/.roborev/config.toml)
  [ok]   repository config is valid (/home/bdavis/.local/share/chezmoi/.roborev.toml)

Daemon
  [ok]   daemon is running (pid 1584132)

Agents
  [warn] codex integration readiness
         - hooks: missing: This application's hooks are not installed
         - bundled skills: missing
         fix: roborev agent setup --agent codex
  [ok]   agents available to the daemon: codex, opencode
  [ok]   the daemon can run every agent this shell can
  [ok]   reviews use opencode (/home/bdavis/.local/share/mise/shims/opencode)
  [ok]   every agent named in config is available

Recent failures
  [ok]   no failed jobs queued in the last 7 days
  [ok]   post-commit hook log recorded no failed enqueues in the last 7 days

Repository
  [ok]   repository is registered with the daemon
  [ok]   git hooks are installed and current
  [warn] no review guidelines; reviewers only see generic instructions
         fix: add a REVIEW.md at the repository root on origin/main with project conventions and known non-issues (or set review_guidelines in .roborev.toml)

Integrations
  [ok]   usage provider (daemon): agentsview local CLI
  [info] Kata rubric archiving: mode off

0 failures, 2 warnings. no longer warns about missing review guidelines
- [ ] #2 AGENTS.md documents the MCP tools, CLI fallback, and that OpenCode has no Roborev Agent Hook reminders
- [ ] #3 A check or probe verifies the review-guidelines artifact and documented guidance; relevant tests pass with mutation evidence if a test changes
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->
Cross-reference 2026-12-26: template-layer counterpart filed as APT-76 (agentic-project-template PR #32) for stamping/verifying the Roborev MCP server in stamped OpenCode projects; related template tasks APT-26/38/56/69/69.1-69.3/70/71/73.
<!-- SECTION:IMPLEMENTATION_NOTES:END -->
## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done
<!-- DOD:BEGIN -->
<!-- DOD:END -->
