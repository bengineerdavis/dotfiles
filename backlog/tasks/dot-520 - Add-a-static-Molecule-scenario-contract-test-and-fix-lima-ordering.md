---
id: DOT-520
title: Add a static Molecule scenario-contract test and fix lima ordering
status: To Do
created_date: 2026-12-28 00:45
labels:
- topics
- tests
priority: medium
references:
- backlog/tasks/dot-424 - topical-guard-upgrade.yaml-against-an-uninstalled-tool.md
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: The 2026-12-27 retro found the salvaged topical scenario had side_effect before verify, and apps/lima/molecule/debian/molecule.yml still orders side_effect before verify (verify only checks guest properties, so latent). No static test enforces scenario phase order, cleanup/destroy, or shared Lima adapter paths.

Ship:

- Add a pytest contract over home/dotfiles/apps/*/molecule/*/molecule.yml: scenarios with an explicit test_sequence must place verify before side_effect and include cleanup/destroy after the lifecycle; ansible-verifier scenarios have verify.yml; testinfra scenarios have tests/test_verify.py and keep their intentional post-removal verify semantics; default-driver Lima scenarios reference the shared apps/lima create/destroy/cleanup adapters and those files resolve.
- Fix apps/lima/molecule/debian/molecule.yml to put verify before side_effect, updating its README phase order to match.
- Prove the contract fails against a broken sequence and passes on the fixed scenarios, with mutation evidence in commit trailers.

Constraints:

- Do not force verify-before-side_effect onto testinfra final-state scenarios whose side_effect removes the topic before testinfra checks; encode the verifier-specific contract explicitly.
- Coordinate with DOT-435/DOT-436 (decision-8 test classes); no VM run required for this static contract, note that live VM verification remains separate.
- Keep existing tests/lima and tests/loreai scenario tests green.

Related: DOT-424 (topical scenario reference), DOT-303/309 (Molecule state), DOT-519.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A pytest contract enforces explicit test_sequence verify-before-side_effect + cleanup/destroy, verifier artifacts, and shared Lima adapter paths across all scenarios
- [ ] #2 apps/lima/molecule/debian/molecule.yml orders verify before side_effect and README matches; existing lima/loreai tests pass
- [ ] #3 The contract was seen to fail against a deliberately broken sequence and passes on the fixed tree, with Mutation:/Failing-test: trailers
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
