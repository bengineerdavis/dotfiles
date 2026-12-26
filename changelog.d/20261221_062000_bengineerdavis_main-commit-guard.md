### Added

- prek `main-commit-guard` hook: on main, an agent session (marker env
  vars `OPENCODE`, `AI_AGENT`, `AGENT`, `CLAUDECODE`, `CLAUDE_CODE`) is
  blocked from committing unless every staged path is covered by
  `.main-commit-allowlist` (gitignore-style carve-outs for tools and
  programs such as backlog) or the human set `MAIN_COMMIT_APPROVED=1`
  for that one command. Merge commits pass — work lands by merge. Human
  shells pass. The failure message leads with the worktree route.
