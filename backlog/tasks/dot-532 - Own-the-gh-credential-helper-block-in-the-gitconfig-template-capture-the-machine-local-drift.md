---
id: DOT-532
title: Own the gh credential-helper block in the gitconfig template (capture the machine-local
  drift)
status: In Progress
created_date: 2026-12-28 23:35
labels:
- git
- chezmoi
priority: high
assignee:
- bdavis
updated_date: 2026-12-28 23:57
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: the live ~/.gitconfig carries gh credential-helper sections (github.com and gist.github.com, the two-line helper pattern gh auth setup-git writes) that the committed dot_gitconfig.tmpl has never had. The next chezmoi apply of that target deletes them silently, taking https credential auth with them; the drift only shows as a first-column M in chezmoi status. The helper's gh path is machine-specific (/usr/bin/gh here, /opt/homebrew/bin/gh on Darwin).

Ship:

- The credential sections captured into dot_gitconfig.tmpl with the gh path resolved by lookPath at apply time.
- Tests covering the block under both os values in the existing chezmoi gitconfig test suite.
- Ownership stays where PR #178 put it: global Git configuration is chezmoi-owned under home/; the apps/git topic keeps owning only the package relationship.

Constraints:

- Machine-specific values are resolved, never written out (AGENTS.md Machine-specific values) - lookPath, not a literal path.
- Preserve the empty first helper line: it resets inherited helpers before the gh helper is added, the shape gh itself writes.
- Deployed-tree file: PR and human review, no self-merge.
- No apply without author approval; the drift closes only when the author applies.

Decision record: Author directed 2026-12-28: capture into the source template on its own branch and worktree, rather than keeping it machine-local or discarding it.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 dot_gitconfig.tmpl renders [credential] sections for github.com and gist.github.com with the leading empty helper line and helper = !<resolved gh> auth git-credential, under both Darwin and Linux renders
- [ ] #2 uv run --frozen pytest tests/chezmoi/test_git_global_config.py tests/chezmoi/test_gitconfig_tools.py -q is green and the new test has been seen failing against a copy with the block removed (Mutation recorded in the commit)
- [ ] #3 After the author applies the merged change, czd ~/.gitconfig exits 0 - apply no longer deletes anything
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->
Branch backlog-DOT-532 in .worktrees/backlog-DOT-532. Template block + tests committed (f387a883); PR next. The live ~/.gitconfig keeps its block until the author applies after merge (AC #3).
Push pending: agents are denied git push at the permission layer; the branch push and PR creation await the author (commands handed off 2026-12-28). The roborev pre-commit review of the change passed (job 1834).
<!-- SECTION:IMPLEMENTATION_NOTES:END -->
## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done
<!-- DOD:BEGIN -->
<!-- DOD:END -->
