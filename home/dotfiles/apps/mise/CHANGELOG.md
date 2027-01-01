# mise — changelog

This topic's own history. See `docs/TOPICS.md` § "Per-topic changelog and
local edge cases". Section names follow antsibull-changelog. Created
2026-12-30 when this topic first needed an entry recorded — the file was
missing although the convention requires one per topic; earlier history
lives in the repo's root CHANGELOG.md.

## 2026-12-30

### minor_changes

- The Debian install path's `deb822_repository` task now sets
  `install_python_debian: true`: the module's parser needs the Python
  `debian` library, and without the flag the task fails on a minimal host
  before the repo source exists (the gap apps/git measured, roborev job
  1679). Parity with the git topic's reference implementation (DOT-529).

### known_issues

- In check mode on a host without the Python `debian` library, the
  repository task fails immediately and the module's message names the fix
  (`install_python_debian` is consulted only on the non-check-mode path).
  The fail-loud contract is deliberate; check mode does not simulate the
  would-be operation (DOT-529).
- The install path creates the apt source and keyring but `remove.yaml`
  removes neither yet. The shared deb822 macro task (DOT-509) owns adding
  that teardown; until it lands, removing the topic leaves the source and
  keyring behind.
