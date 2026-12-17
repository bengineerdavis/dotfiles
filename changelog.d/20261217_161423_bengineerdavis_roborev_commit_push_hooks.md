### Added

- prek roborev gates: `roborev-commit-review` at pre-commit runs
  `roborev review --dirty --wait --reasoning low --min-severity high` (cheap,
  fails only on high/critical findings, skips clean trees); at pre-push
  `roborev-branch-review` runs `roborev review --branch --wait --reasoning
  high --min-severity medium` after roborev-flush (whole branch, before a PR).
  Both skip a host without roborev; the branch hook skips main and detached
  HEAD.

### Changed

- `.roborev.toml` `review_reasoning` is now `low`, so automatic post-commit
  reviews stay cheap; the pre-push hook overrides with high reasoning.
