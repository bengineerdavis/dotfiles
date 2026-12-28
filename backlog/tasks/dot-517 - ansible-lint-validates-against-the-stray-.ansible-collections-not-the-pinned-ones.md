---
id: DOT-517
title: ansible-lint validates against the stray ~/.ansible collections, not the pinned
  ones
status: To Do
created_date: 2026-12-27 23:22
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Measured 2026-12-27 in this session's commit and push hook output: ansible-lint
warned "Another version of 'community.general' 14.1.0 was found installed in
…/pipx-ansible/…/ansible_collections, only the first one will be used,
13.0.1 (~/.ansible/collections)" — and the same for community.docker 5.4.1
vs 5.2.1. The lint gate therefore validated against the unpinned, older
copies in `~/.ansible/collections`, not the pinned channel the repo
installs through. Nothing visibly failed this session (the hook passed), but
the guard's input drifted silently — the same ownerless-second-channel shape
as the roborev install incident (AGENTS.md § Cross-repo changes) and the
sibling of DOT-513's venv shadowing.

Ship:

- the ansible-lint hook resolves collections from the pinned channel only
  (ANSIBLE_COLLECTIONS_PATH pinned in the hook's env, or an equivalent), and
  a probe fails loudly when a stray `~/.ansible/collections` copy shadows it
- the stray channel is removed, or recorded as machine-local state the
  author owns — no repo config silently depends on it
- after the fix the dual-version warnings no longer appear in hook output

Constraints:

- machine-mutation tier: deleting `~/.ansible/collections` is the author's
  call, not an agent's; the task may only name the command
- the pinned-collections mechanism itself is DOT-503/507's territory
  (hermetic galaxy-independent installs); this task covers only the
  resolution-order shadowing in the lint gate
- evidence: the warnings quoted above, from this session's hook runs
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 the lint gate's resolved collection versions are asserted: the hook pins ANSIBLE_COLLECTIONS_PATH (or equivalent) to the pinned channel, and a probe fails loudly when an unpinned ~/.ansible/collections copy shadows it
- [ ] #2 the stray channel is removed or named as machine-local state the author owns; no repo config silently depends on it
- [ ] #3 the dual-version warnings no longer appear in hook output after the fix; the before-state is recorded from the 2026-12-27 session log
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
