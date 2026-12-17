### Fixed

- The branch-sync workflow now dispatches the Tests workflow on the PR head it
  updates. `update-branch` runs under `GITHUB_TOKEN`, so its push started no
  workflow run: the PR kept the superseded head's check, and a PR could merge
  with an unverified tree (a duplicated task id rode in that way on 2026-12-12).
  After the update lands, the sync dispatches `tests.yml` with
  `workflow_dispatch` — the documented exception — and passes main's base SHA
  so the changed-file lint steps keep their diff base.

  This is a local stopgap until `agentic-project-template` ships APT-59; DOT-434
  tracks adoption.
