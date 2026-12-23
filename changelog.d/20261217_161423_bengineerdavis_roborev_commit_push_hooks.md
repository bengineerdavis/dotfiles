### Added

- prek roborev gates: `roborev-commit-review` at pre-commit runs
  `roborev review --dirty --wait --reasoning low --min-severity high` (cheap,
  fails only on high/critical findings, skips clean trees); at pre-push
  `roborev-branch-review` runs `roborev review --branch --wait --reasoning
  high --min-severity medium` after roborev-flush (whole branch, before a PR).
  Both skip a host without roborev; the branch hook skips main, a detached
  HEAD, tags, deletions and empty ranges, and reviews the pushed commit for an
  explicit `<sha>:refs/heads/<branch>` push. The commit gate reads the index
  Git supplies (so `git commit -o` is reviewed), blocks only a completed
  high/critical verdict, and warns and allows a runtime failure; failed
  reviews print their findings. prek 0.5.7
  runs pre-push hooks only for the first ref in a multi-ref push, so push
  branches separately.

### Changed

- `.roborev.toml` `review_reasoning` is now `low`, so automatic post-commit
  reviews stay cheap; the pre-push hook overrides with high reasoning.
