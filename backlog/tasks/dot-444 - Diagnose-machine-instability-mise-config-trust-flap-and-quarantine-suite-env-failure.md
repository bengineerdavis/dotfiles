---
id: DOT-444
title: 'Diagnose machine instability: mise config-trust flap and quarantine suite
  env failure'
status: To Do
created_date: 2026-12-18 02:53
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Two machine-level test-environment instabilities on the Mac, both reproduced 2026-12-16 independent of any branch diff. (1) Mise config-trust flap: tests/topic_state/test_playbook_state.py::test_reports_a_disabled_topic failed in 1.84s (mise ERROR: config not trusted, module deserialization abort) and passed in 18.68s minutes apart, while ~/.config/mise/config.toml was byte-identical (md5 stable over 10s, mtime Dec 14) and `mise trust` reported nothing untrusted; the flap hit both full-suite runs (dirty main and a clean worktree) and destabilizes the failure-list merge gate. (2) Quarantine suite: 15 collection errors, all via conftest.py:77 "init did not print an identity" — the age binary exists (mise installs/age/1.4.0) and the harness deliberately uses a file: identity, but init's stdout carries no SECRET_RE match on this machine; repros on branch and dirty main.

Ship:

- Root-cause diagnosis of the mise trust flap (what invalidates/revalidates trust under load; why the shim refuses mid-run and recovers)
- Root-cause diagnosis of the quarantine age init failure on this machine
- Disposition per finding: fix, or add to EXPECTED_FAILURES in scripts/check_suite_baseline.py via DOT-314 (baseline refresh owns the list)

Constraints:

- Do not fix by running `mise trust` or mutating deployed config state outside the diagnosis; the flap is the evidence
- DOT-314 owns the baseline list — coordinate, do not edit EXPECTED_FAILURES here
- Quarantine harness uses file: identity deliberately (no keychain/op/bw); the diagnosis must not make the suite machine-state-dependent

Decision record: Session retro 2026-12-17 (whisperx/DOT-280 session): both failures pre-existing, not diff-reachable; diagnosis before disposition.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The mise flap has a named mechanism (what changes the trust state) backed by a captured reproduction (commands + output)
- [ ] #2 The quarantine failure has a named mechanism backed by a captured reproduction of age init's actual stdout
- [ ] #3 Each finding lands as either a fix (tests green) or an EXPECTED_FAILURES entry proposed to DOT-314 with the repro evidence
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
