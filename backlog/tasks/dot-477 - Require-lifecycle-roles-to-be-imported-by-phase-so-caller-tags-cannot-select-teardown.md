---
id: DOT-477
title: Require lifecycle roles to be imported by phase, so caller tags cannot select
  teardown
status: To Do
created_date: 2026-12-21 02:27
references:
- https://github.com/bengineerdavis/dotfiles/pull/197
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: A role imported as a whole carries the importing task's tags down into every phase underneath it. `--tags install` then selects the teardown too, and `never` cannot stop it: `never` skips a task only when nothing else selects it, and the inherited `install` tag does select it.

Measured 2026-11-20 on PR #197's branch, and re-measured 2026-12-21 on main: `ansible-playbook apps/backlog/playbook.yaml --tags install --list-tasks` lists `services: stop` and `services: remove` with TAGS [backlog, install, never, provision, remove, upgrade]. PR #197 was closed unmerged — the structural fix is not on main. `apps/backlog/tasks/install.yaml` still imports `roles/services` as a whole, `roles/services/tasks/main.yaml` still routes both phases, and `tests/topics/test_services_role.py::test_remove_import_is_never_tagged` currently asserts the router.

Lifted from the branch-local DOT-401 in closed PR #197 (that branch ID collided with main's DOT-401 antigravity-guard task).

Ship:

- Apply PR #197's structural fix: callers import by phase (`tasks_from: install.yaml` / `remove.yaml`), `roles/services/tasks/main.yaml` fails loudly on a whole-role import, and the routing tests shell out to real `ansible-playbook --list-tasks` for install, bare, and remove.
- Audit every lifecycle role and record whether a whole-role import is possible: `roles/services`, `roles/guards`, `roles/restart-stale`, `roles/topic-resolution`, `roles/secrets-session`.
- Give each lifecycle role a loud whole-role-import guard, including `roles/guards` and `roles/secrets-session`, which currently have no `tasks/main.yaml` (a whole-role import silently no-ops instead of failing).
- State the phase-import rule where role authoring is taught (`docs/TOPIC-RECIPES.md` and role READMEs).

Constraints:

- Do not remove `tasks/main.yaml` from any role: Ansible treats a role without one as having no tasks, a silent no-op rather than a failure.
- Do not change a role's task behaviour; this is import routing only.
- `roles/services` is the reference shape; the `never` tag pair from #191 is necessary but not sufficient.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 --tags install no longer selects any teardown task; a bare run selects no teardown; --tags remove selects no install tasks
- [ ] #2 Every lifecycle role is audited and its whole-role-import behaviour recorded
- [ ] #3 Each lifecycle role fails loudly on a whole-role import, matching roles/services, including guards and secrets-session
- [ ] #4 The phase-import rule is stated in docs/TOPIC-RECIPES.md and the role READMEs
- [ ] #5 No role loses its tasks/main.yaml
- [ ] #6 Routing tests run real ansible-playbook --list-tasks; a mutation restoring a whole-role import fails them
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
