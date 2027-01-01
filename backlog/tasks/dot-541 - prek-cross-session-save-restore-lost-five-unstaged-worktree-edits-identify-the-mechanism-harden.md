---
id: DOT-541
title: prek cross-session save/restore lost five unstaged worktree edits — identify
  the mechanism, harden
status: To Do
created_date: 2027-01-01 05:33
labels:
- prek
- cross-session
priority: high
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: on 2026-12-31, five unstaged worktree edits to backlog task files were silently reverted mid-session in the shared checkout (all five files rewritten to their pre-edit state at 21:26:20 local, seconds before the first commit attempt), while another session was committing to the same checkout. The edits were unrecoverable: not in prek's saved patches (/home/bdavis/.cache/prek/patches/), not in dangling blobs (git fsck), not in the stash. Re-landing cost about 20 minutes. Two candidate mechanisms: (a) prek's per-commit save/restore cycle ('Unstaged changes detected. Temporarily saving them to <patch>' / 'Restored unstaged changes from <patch>') runs in the shared checkout for every session's commit - a concurrent session's cycle appears to reset the worktree toward the index and apply only its own patch, dropping other sessions' unstaged work; (b) three stale backlog-py-mcp processes (PIDs 1412494, 1412600, 1413142) still run from the broken 2.1.0 venv - their interpreter file was deleted by the python 3.15.3 uninstall and pipx fleet rebuild (DOT-538) - and a stale in-memory store written back wholesale would revert hand edits to whatever the server last loaded.

Ship:

- The mechanism identified with evidence: a reproduction or instrumented run naming the writer (prek save/restore vs the stale MCP server's store write-back), recorded in the task notes.
- The fix: prek's save/restore made safe for concurrent sessions (for example per-session patch scoping, or a restore that preserves unstaged content of files the commit does not touch), and/or the stale MCP servers replaced or supervised so a stale cache cannot rewrite the store.
- A guard test that fails on the broken behavior.

Constraints:

- The fix touches prek.toml or the hook tooling - a gate change: PR and human review, no self-merge.
- The three stale MCP processes are shared machine state: do not kill them without the author's ruling (other opencode sessions may hold connections to them).

Decision record: incident measured 2026-12-31; the five re-landed edits are commits 8611e6700, 6c97ed96d, 9178527ce, 535657c89, b243a9ebe.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The mechanism is identified with evidence (a reproduction or instrumented run naming the writer), recorded in the task notes
- [ ] #2 The fix lands and the guard test is seen to fail against a deliberately broken copy, with Mutation:/Failing-test: trailers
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
