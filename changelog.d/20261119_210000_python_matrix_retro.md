### Changed

- Recorded the Python support window and where it is enforced
  (`docs/PYTHON.md` § Support window): `requires-python = ">=3.12"`, checked by
  `tox.toml` across 3.12-3.15 plus an on-demand `dev` env. The retro below names
  why each part exists.

### Added

- Python matrix retro notes in `docs/PYTHON.md`: five findings from proving the
  3.12 floor, each a measured incident rather than a preference:
  - **A floor is a choice unless something runs it.** `requires-python` said
    `>=3.14` with the comment "what both machines run" — true of the machines,
    unrelated to the code. Parsing at 3.11/3.12/3.13 succeeded for every file
    under `tests/` and `scripts/`, and 3.12 resolves in 8ms. Only 3.11 is
    genuinely unreachable, and only because `ansible-core` in the `test-vm`
    group requires 3.12.
  - **A formatter can silently define the floor.** `tools/skill-trust` carried
    PEP 758's bare `except A, B:` because its ruff target was `py314` and ruff
    rewrites the parenthesized form into it. The root suite collects `tools/`,
    so a 3.12 run could not even import the package — `SyntaxError: multiple exception types must be parenthesized`. Floor and formatter target must move
    together, or the toolchain re-breaks what the floor promises.
  - **`feature_version` cannot teach an old parser new syntax.** The floors
    guard probed with a 3.14-only construct; on 3.12 the second assertion raised
    `SyntaxError` and the guard failed for a reason unrelated to what it guards.
    `ast.parse(feature_version=...)` only makes the running parser stricter.
    PEP 695 type parameters behave identically on both interpreters, so the
    probe belongs there.
  - **Shared machine state defeats parallelism.** The ansible syntax test
    installed collections into `~/.ansible/collections`, so two concurrent tox
    envs raced and one failed with a half-installed collection — a symptom that
    reads as a playbook defect. It needs `tmp_path` plus `--force`, because
    galaxy reports "Nothing to do" when the collections already exist in the
    shared default, leaving the private path empty.
  - **The interpreters are the cheap part.** Four environments in parallel
    measured 8m17s against 7m22s for one; the ansible and subprocess work
    dominates either way. That is what makes a whole matrix affordable in a push
    hook instead of a CI-only concern. Serially it is ~30 minutes.
- `docs/PYTHON.md` § Support window: SPEC 0 does not govern this repo, and that
  is stated rather than implied. SPEC 0 answers "which Pythons must strangers
  install my package on"; the payload scripts here run under whatever interpreter
  a host provides. The repo follows the documented-ADR position (versions still
  receiving upstream security fixes count as supported) and records that this
  contradicts SPEC 0's letter, so the next reader does not have to rediscover it.
