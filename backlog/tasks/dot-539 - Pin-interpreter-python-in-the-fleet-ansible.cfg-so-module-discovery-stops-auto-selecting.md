---
id: DOT-539
title: Pin interpreter_python in the fleet ansible.cfg so module discovery stops auto-selecting
status: To Do
created_date: 2026-12-30 18:55
labels:
  - ansible
  - mise
priority: medium
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

Why: ansible's module interpreter discovery prefers the newest python3 on PATH. Measured twice this week: with the unpinned mise python@3.15.3 present (2026-12-26 to 2026-12-29), discovery selected the python3.15 shim whose version the global config does not set, and every module run failed with 'Module result deserialization failed: No start of json char found'; after the 3.15.3 uninstall (DOT-538) discovery correctly selects the pinned 3.14 shim, but the author's ./update.sh minimal run still shows the instability warning - 'future installation of another Python interpreter could cause a different interpreter to be discovered' - which is exactly the failure mode that broke the runs before. The fleet's ansible.cfg (home/dotfiles/ansible.cfg, chezmoi-managed) currently sets callback_result_format and inject_facts_as_vars only.

Ship:

- interpreter_python pinned in the fleet ansible.cfg, resolved by the layer that owns the file: the file becomes a .tmpl and the interpreter comes from lookPath python3 (the mise shim resolving the committed 3.14 pin), never a literal.
- The pin documented beside the existing settings with the incident that bought it.
- The test suites keep their own conftest pin (DOT-531); this covers the real runs - update.sh, run-role.sh, molecule converge.

Constraints:

- Machine-specific values are resolved, never written out (AGENTS.md Machine-specific values) - a template, not a literal path.
- The payload change is a deployed-tree file: PR and human review, no self-merge.
- The tox matrix and the test-vm group are unaffected: the tests already pin their own interpreter.

Decision record: author surfaced the update.sh minimal discovery warning 2026-12-30 and directed queuing for the current session. Supersedes DOT-331 (2026-12-31, roborev review 1943): DOT-331's non-author-machine verification requirement is carried here as AC #4; DOT-331 is closed via supersession.

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [ ] #1 home/dotfiles/ansible.cfg is a .tmpl whose interpreter_python resolves via lookPath python3 on both Darwin and Linux, and the literal is gone
- [ ] #2 A bare ansible.builtin.ping on localhost with ANSIBLE_CONFIG pointing at the rendered ansible.cfg resolves the pinned interpreter and exits 0, recorded with the interpreter used
- [ ] #3 The changed test is seen to fail against a deliberately broken copy, with Mutation:/Failing-test: trailers
- [ ] #4 Verified on a non-author machine shape where python differs, so the pin does not silently depend on this box's mise layout (carried from DOT-331)

<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->

<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done

<!-- DOD:BEGIN -->

<!-- DOD:END -->
