### Fixed

- **A `pytest.exit(returncode=0)` early stop can no longer pass the gate.** It
  writes a JUnit report structurally identical to a clean run of whatever tests
  ran first, so the gate reported green while later tests — and any regression
  among them — never executed. A root `conftest.py` now writes a completion
  marker counting collected and reported tests; the gate requires the marker and
  refuses when fewer outcomes were reported than items collected.

- **A collection error now says the file, not the junit family.** pytest reports
  a syntax error as a testcase with an empty classname, and the gate blamed
  `-o junit_family=xunit1` although the workflow already used it.

### Changed

- `AGENTS.md` no longer recommends `--ignore=tests/clipped --ignore=tests/restart_stale`;
  those suites pass and skipping them would drop 82 tests.
