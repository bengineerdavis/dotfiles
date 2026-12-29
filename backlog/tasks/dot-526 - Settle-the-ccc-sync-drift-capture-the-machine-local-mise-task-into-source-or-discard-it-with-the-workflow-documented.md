---
id: DOT-526
title: 'Settle the ccc-sync drift: capture the machine-local mise task into source
  or discard it with the workflow documented'
status: To Do
created_date: 2026-12-28 01:05
labels:
- mise
- chezmoi
priority: medium
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Measured 2026-12-18: ~/.config/mise/config.toml (the live, chezmoi-managed copy) carries a machine-local [tasks.ccc-sync] block the source lacks - a mise task running `uv tool install --editable --force /home/bdavis/code/projects/personal/templates/copier-cat`. The block holds a machine-specific absolute path, the exact shape AGENTS.md Machine-specific values forbids baking in, and any chezmoi apply of that target deletes it silently (the capture-before-apply trap recorded in 1285effad).

Ship:

- The decision, recorded: capture into source (the path resolved by the owning layer - a .tmpl with the home-dir templated) or discard with the workflow documented in the copier-cat project.
- The corresponding source change.
- A clean-drift proof: czd on the live config exits 0 after the author applies.

Constraints:

- Machine-specific values are resolved, never written out (AGENTS.md Machine-specific values).
- One concern per layer: the mise task belongs in the mise config; the copier-cat project owns its own workflow docs.
- No apply without the author approval (the standing rule).

Surfaced 2026-12-18 during the whisperx lifecycle apply verification; author directed queueing 2026-12-19.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The decision (capture or discard) is recorded with its reasoning and a date, in an ADR or the task record.
- [ ] #2 The source state matches the decision: a templated entry exists in the mise config source, or the block is gone from the live config and the workflow is documented where the copier-cat template lives.
- [ ] #3 After the author applies, czd ~/.config/mise/config.toml exits 0 - apply no longer destroys anything.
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
