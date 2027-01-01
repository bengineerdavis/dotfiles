---
id: DOT-538
title: Settle the unpinned mise python@3.15.3 install breaking ansible's module discovery
status: Done
created_date: 2026-12-30 07:02
labels:
  - mise
  - ansible
priority: high
updated_date: 2027-01-01 05:31
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

Why: mise gained an unpinned python@3.15.3 install on 2026-12-26 (installs/python/3.15.3, the latest symlink, the python3.15 shim) while the committed global config pins python@3.14. ansible's module interpreter discovery prefers the newest python3 on PATH, selects the python3.15 shim, and the shim answers 'No version is set for shim: python3.15' - so every ansible module run on this machine fails with 'Module result deserialization failed: No start of json char found'. Measured 2026-12-29 with ansible-core 2.21.5 (the test-vm venv) and 2.22.1 (the pipx-ansible controller): a bare ansible.builtin.ping on localhost fails in both. The last successful provisioning runs were Dec 6-8, before the shim existed. The test suites' hermeticity rides on the DOT-531 conftest pin (ANSIBLE_PYTHON_INTERPRETER), committed on branch backlog-DOT-531 (54c9f555) and landed on trunk only when that PR merges - until then the trunk suites stay exposed to the broken discovery; the real runs - update.sh, run-role.sh - fail until the machine state is settled.

Ship:

- The decision, recorded: uninstall the unpinned 3.15.3 install (discovery falls back to the pinned 3.14 shim), or add 3.15.3 to the committed config's python list so the shim resolves, or pin interpreter_python in the fleet ansible.cfg (resolved by the owning layer, a .tmpl).
- The corresponding machine and/or source change.
- A clean-run proof: a bare ansible.builtin.ping on localhost exits 0 outside the test venv.

Constraints:

- The committed global config pins python@3.14; changing the runtime policy is the author's call, not this task's.
- Machine-specific values are resolved, never written out (AGENTS.md Machine-specific values) - an ansible.cfg interpreter path must be templated, not literal.
- Real ansible runs are the operator's, not an agent's; no update.sh run without the author's approval.

Decision record: surfaced to the author 2026-12-29 with the three options above; the tests' hermeticity (DOT-531) was shipped first because it was needed for the suite gate.

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [ ] #1 A bare ansible.builtin.ping on localhost exits 0 outside the test venv (ansible-playbook from the pipx-ansible controller), recorded with the interpreter it used
- [ ] #2 The decision is recorded with its reasoning and date in an ADR or the task record, and the corresponding source/machine change is in place

<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->

Decision (author-directed 2026-12-29/30): uninstall the unpinned python@3.15.3 install. Executed: mise uninstall python@3.15.3 removed the install, the python3.15 shim, and repointed latest -> 3.14.8. Proof (AC #1): a bare ansible.builtin.ping on localhost under the pipx-ansible 2.22.1 controller exits 0 (ok=1 failed=0) - discovery now falls back to the pinned 3.14 shim; the author's own ./update.sh minimal run shows the same healthy discovery. Fallout handled: the pipx fleet's venvs were built on that same 3.15.3, so the uninstall broke ~33 config-managed pipx tools; the author directed a fleet rebuild on the pinned 3.14 (pipx uses uv for venv creation, so each tool is rebuilt against the active mise python) - completed 2026-12-31: all 33 config-managed tools reinstalled via `mise install --force pipx:<tool>`, zero failures, smoke checks pass (llm, gita, ruff, poetry, yt-dlp, backlog-py); 12 stale old-version venv dirs keep broken interpreter symlinks but are unused (latest points at the rebuilt ones). Follow-up queued: pin interpreter_python in the fleet ansible.cfg so discovery stops auto-selecting (DOT-539).

<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done

<!-- DOD:BEGIN -->

<!-- DOD:END -->
