### Fixed

- **The changelog collector now deletes the fragments it collects.** The
  collect step moved each fragment into a scratch directory before the
  cleanup loop ran, so `git rm` never found the file and the deletion never
  reached the commit. Thirteen fragments already present in CHANGELOG.md
  were still tracked on main when measured 2026-12-02. The collector now
  copies fragments into the scratch directory, leaving the repo path for
  `git rm` to stage in the same commit, and a test runs the collector
  against a synthetic PR to assert the entry and the deletion land together.