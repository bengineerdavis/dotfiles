---
id: DOT-448
title: Guard the loreai env.zsh upstream edit so an upgrade after remove does not
  fail
status: To Do
created_date: 2026-12-18 03:31
labels:
- bug
priority: high
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
On 2026-12-15 `update.sh full` failed at `apps/loreai/tasks/prompts.yaml:239`: the lineinfile that converges the OpenAI-protocol upstream runs under `upgrade`, but the task that writes `env.zsh` runs only under install/provision, and `remove` had deleted the file.

Ship:

- the upstream task skips, with a debug line naming the fix, when `env.zsh` does not exist
- a test that runs the upgrade phase with no `env.zsh` and passes

Constraints:

- no change to which phases write `env.zsh`
- decision-9 context; record the mutation in the commit trailers
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The upstream task skips with a named fix when env.zsh is absent
- [ ] #2 A test runs the upgrade phase without env.zsh, passes, and was seen to fail with the guard removed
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
