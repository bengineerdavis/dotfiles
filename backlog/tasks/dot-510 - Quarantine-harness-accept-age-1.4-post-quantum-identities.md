---
id: DOT-510
title: 'Quarantine harness: accept age 1.4 post-quantum identities'
status: To Do
created_date: 2026-12-27 16:47
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
why: age v1.4.0 generates post-quantum identities (`AGE-SECRET-KEY-PQ-1...`) while the quarantine harness regex (`tests/quarantine/quarantine_harness.py` SECRET_RE) predates that format and matches only the classic `AGE-SECRET-KEY-1...` form. On machines running age 1.4 all 15 tests in tests/quarantine/test_quarantine.py error at the `initialised` fixture, and the pre-push python-matrix gate is red there.

Ship:
- The widened SECRET_RE matching both classic and post-quantum identities, with a comment citing the measured PQ format.
- Red-before (measured 15 fixture errors) / green-after evidence, recorded as Mutation:/Failing-test: trailers on the fix commit.
- A changelog.d fragment in the Fixed category.

Constraints:
- The regex must still match classic identities — probe both directions before and after editing.
- No edits to scripts/check_suite_baseline.py EXPECTED_FAILURES or the AGENTS.md known-failures table: a machine-version failure must never be baselined.
- spec.md § Verification: a changed test path is seen to fail first against the unfixed harness.
- Repo commit rules: `git commit -o <paths>`, never a bare `git commit`.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 SECRET_RE accepts both the classic AGE-SECRET-KEY-1... and the post-quantum AGE-SECRET-KEY-PQ-1... forms, and the quarantine suite passes on a machine running age v1.4.0
- [ ] #2 The changed harness was seen failing before the fix (measured 2026-12-27: 15 fixture errors), with Mutation:/Failing-test: trailers on the fix commit verifiable via git interpret-trailers
- [ ] #3 A changelog.d fragment exists, written for a CHANGELOG.md reader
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
