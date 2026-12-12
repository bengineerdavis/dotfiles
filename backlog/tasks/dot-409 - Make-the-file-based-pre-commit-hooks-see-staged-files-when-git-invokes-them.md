---
id: DOT-409
title: Make the file-based pre-commit hooks see staged files when git invokes them
status: To Do
created_date: 2026-12-09 16:45
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
When prek runs as a git hook in a linked worktree, every hook that filters
by file sees an empty list and prints `(no files to check)Skipped`. Hooks that
take no file list — the untracked-files scan and the commit-msg check — still
run, which is why a commit looks gated while the file hooks are silent.

Measured 2026-12-09, in a detached worktree at `.worktrees/probe-hooks`:

- `probe_bad.py` containing `import os` (F401) was staged, then committed with
  `git commit -o probe_bad.py`. The commit succeeded. `ruff check`,
  `ruff format`, `shellcheck` and the queue-integrity hook each reported
  `(no files to check)Skipped`.
- A second file `probe_bad2.py` containing `import sys` was staged and committed
  with a bare `git commit`. Same result, so `--only` is not the cause.
- `prek run ruff-check` in the same worktree, with a `.py` file staged,
  selected the file and ran.

So the defect is specific to prek invoked by git, not to the worktree's index
(which `git diff --cached` reports correctly) and not to `git commit -o`.

The consequence is that the local half of the merge gates is off in exactly
the worktrees AGENTS.md requires for branch work. A Python file with a lint
error commits clean, and the reviewer sees a green hook run.

Not established: whether the primary checkout behaves the same (committing to
main there is not available to test), and what the cause is — prek's index
resolution, the shim scripts `default_install_hook_types` depends on, or the
worktree's `.git` file.

Ship:

- The cause, established by reading prek's own resolution path or its version's
  source, not by inference from the symptom.
- A fix in `prek.toml` or the shims if the fault is configuration.
- A deliberate failure: a staged file the hook must reject, committed, and the
  hook seen to refuse it. Prove it the way the earlier probes did.

Constraints:

- Do not treat a passing `prek run` as evidence. That is the measurement that
  hides this defect; the defect is in the hook invocation.
- Do not weaken any hook, and do not remove `git commit -o` from the workflow
  to work around it.
- If the fault is upstream, record the version and the report before changing
  anything locally.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The cause is identified from prek's source or documented behaviour, not inferred from the symptom
- [ ] #2 A staged file the hook must reject is refused by `git commit`, not only by a manual `prek run`
- [ ] #3 The same deliberate failure is shown against a linked worktree, since that is where the defect appears
- [ ] #4 The fix lands in `prek.toml` or the hook shims, or an upstream report is linked from the task
- [ ] #5 The primary checkout's behaviour is stated explicitly, or explicitly recorded as untested and why
- [ ] #6 `git commit -o` stays the documented commit form; the fix does not depend on abandoning it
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
