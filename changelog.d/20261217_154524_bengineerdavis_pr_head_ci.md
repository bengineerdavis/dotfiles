### Added

- `scripts/check-pr-head-ci.py <pr>`: an advisory pre-merge check that the
  PR's current `headRefOid` carries a completed successful Tests run or a
  `branch-sync/tests` commit status, rather than citing a superseded commit's
  run (PR #203 merged on `12441547b` while the head was `256ddc6da`).
- AGENTS.md § Commands gains the `gh run list --commit` trap: a short SHA is
  accepted and silently returns `[]`; use the full SHA or the new script.
