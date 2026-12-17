---
id: DOT-433
title: Clear worktree-local uv state when worktrunk removes a worktree
status: To Do
created_date: 2026-12-17 03:16
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Worktree cleanup through worktrunk (`wt remove` / branch cleanup) leaves
local uv state behind: each worktree gets its own `.venv` (and any
worktree-local uv cache or scratch), so removed or abandoned worktrees strand
reproducible artifacts. Measured 2026-12-16: 30 registered worktrees, several
on already-merged branches. `.config/wt.toml` currently declares only the
`pre-switch` hook; no remove/cleanup hook exists.

This is one slice of a larger "small" project: automate worktree CRUD
(creation hygiene, cleanup and reaping, artifact removal, dangling-worktree
detection) so sessions stop accumulating dangling worktrees and artifacts.
Related work: DOT-291 and DOT-143 (worktrunk topic), DOT-307 (worktree state
visibility), `docs/WORKTREES.md` § Lifecycle.

Ship:

- A `.config/wt.toml` cleanup hook for worktree/branch removal, using
  worktrunk's documented hook name (verify against `wt` docs/`--help`, not
  memory), that clears the removed worktree's local uv state — its `.venv`
  and any worktree-local cache/scratch (e.g. `.pytest_cache`, `.hypothesis`)
  — while leaving the shared global uv cache and every other worktree
  untouched.
- A test that exercises the hook resolution and cleanup: the target's uv
  state is gone after removal, shared cache/other worktrees are unchanged,
  and a repeat run is a no-op.
- The task records the surrounding worktree-CRUD small-project scope and its
  follow-up slices so the cleanup is not an isolated patch.

Constraints:

- Never delete the user-global uv cache (`~/.cache/uv` / `UV_CACHE_DIR`), the
  main checkout, or a sibling worktree's state.
- Idempotent and fail-safe on macOS and Debian; resolve paths on the target.
- Hook behavior verified against worktrunk's own docs or binary, not recalled.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Worktrunk worktree/branch cleanup invokes the hook and removes the removed worktree's `.venv` plus worktree-local uv cache/scratch
- [ ] #2 The global uv cache and other worktrees' state remain untouched; a repeat cleanup is a no-op
- [ ] #3 A test proves hook resolution and cleanup, with a mutation recorded in the commit message
- [ ] #4 The task records the larger worktree-CRUD automation project scope and links its related tasks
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
