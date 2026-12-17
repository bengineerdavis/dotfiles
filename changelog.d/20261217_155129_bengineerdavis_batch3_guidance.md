### Changed

- AGENTS.md § Known failures is now a pointer to
  `scripts/check_suite_baseline.py` `EXPECTED_FAILURES` (the single source); the
  stale duplicated table and its drift test are gone — the test now pins the
  single source — and the incident narratives moved to `docs/TESTING.md`. The
  baseline drops the clipped/restart_stale entries DOT-73 fixed.
- `.roborev.toml` gains `review_guidelines`: a review must flag a CI change
  whose claimed verification is not PR-eligible (`workflow_dispatch` job checks
  never appear in a pull request's checks or satisfy required status checks on
  GitHub).
