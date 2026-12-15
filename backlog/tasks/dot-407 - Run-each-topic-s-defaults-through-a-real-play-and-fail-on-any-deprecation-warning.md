---
id: DOT-407
title: Run each topic's defaults through a real play and fail on any deprecation warning
status: To Do
created_date: 2026-12-09 16:24
dependencies:
- DOT-339
labels:
- ansible
- testing
priority: medium
updated_date: 2026-12-09 16:25
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The static lint gate (DOT-340, merged as PR #204) scans source text. It cannot
prove that a code path actually renders clean, because a bare fact in an
unrendered branch never warns and never runs. The two faults are different
classes: `apps/starship/tasks.yaml:117` reads `{{ ansible_date_time.iso8601 }}`
and is invisible to a run that never renders it, yet both layers should catch
it.

Split out of DOT-340 on 2026-12-09: DOT-340 shipped the static gate and is
closing; this is a separate mechanism with its own cost profile.

Ship:

- A per-topic harness that loads the topic's `defaults/main.yaml` as
  `vars_files` in a throwaway play and renders every variable in it.
- An assertion that stderr carries zero `DEPRECATION WARNING` lines, with the
  failure message naming the topic and each offending `file:line` origin.
- The test parametrized over topics so one topic's regression names that topic,
  and skipping cleanly when `ansible-playbook` is absent.

Constraints:

- Probed live 2026-11-18 on ansible-core 2.21.6 with throwaway plays, so this
  does not need re-deriving: `--check` mode DOES fire the warning (no state
  mutation needed); the warning goes to STDERR only (grep on merged streams
  finds one hit, stdout only finds none); and it fires once per rendered
  origin, deduplicated per `(file, var)` pair per run.
- Design unlock from those probes: a play with three vars_files renders three
  distinct origins, so rendering every var in a file surfaces every bare-fact
  origin in that file without executing the topic.
- Extend `tests/topic_resolution/conftest.py`, which already builds throwaway
  plays and runs real `ansible-playbook` via subprocess with a session-scoped
  fixture and a clean skip when the binary is absent.
- Cost is one real `ansible-playbook` per topic per run; keep it to a
  parametrized single play per topic.
- Red on arrival until DOT-339 lands, which is why it depends on it.
- This cannot replace the static scan: it only covers what a render touches.
  Facts-less harnesses, unrendered conditionals and the registry-answers
  dict-key context stay invisible to it.

The full probe record is DOT-340's § Runtime warning check, written 2026-11-18.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A test runs a real ansible-playbook in check mode over each topic's defaults with every var rendered, and asserts stderr carries zero DEPRECATION WARNING lines.
- [ ] #2 The failure message names the topic and each offending file:line origin, not just a count.
- [ ] #3 The test is parametrized over topics and skips cleanly when ansible-playbook is absent, using the session-scoped fixture in tests/topic_resolution/conftest.py.
- [ ] #4 A mutation is recorded proving the runtime test fails: re-adding a bare ansible_env read to one topic default turns that topic's case red, and reverting turns it green.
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
