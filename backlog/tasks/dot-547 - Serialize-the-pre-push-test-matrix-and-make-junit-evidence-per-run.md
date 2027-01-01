---
id: DOT-547
title: Serialize the pre-push test matrix and make junit evidence per-run
status: To Do
created_date: 2027-01-01 18:35
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

Measured 2026-12-31: three concurrent git pushes each triggered a pre-push gate whose matrix wrote the same .tox/junit/<interpreter>.xml paths — last writer wins the evidence file, so one gate's verdict can be silently swapped for another's. The same pile-up had gates stacking 30+ minutes under load and sessions hand-rolling poll-waiters to find a push window.

Ship:

- a serialization point for the matrix phase of the pre-push gate (a lock the hook respects, or equivalent) so a second concurrent push waits instead of running its matrix at the same time
- junitxml paths unique per run (branch- or run-bound) so concurrent gates cannot overwrite each other's evidence
- the waiting behavior documented where the gate is documented, so the second pusher knows what it is waiting for
- a watcher that polls for "is a gate running" must not match its own command line: a literal `pgrep -f 'hook-type=pre-push'` inside the watcher matches the watcher's shell and reads as an eternal gate (measured 2027-01-01: a 20-minute phantom wait on an idle machine). Split the pattern when polling.

Constraints:

- the gate's verdict semantics stay unchanged: the same interpreters must still run against the pushed head
- the fix lives where the gate already lives (prek hook config and tox wiring), not a new standalone tool
- matrix slowness itself is DOT-540's scope; this task owns only concurrency correctness

Directed by the author 2027-01-01 after the DOT-529 session's three-way gate pile-up; adjacent to DOT-540 but independent of it.

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [ ] #1 Two concurrent pushes cannot write the same junit evidence path: each gate's report lands under its own per-run path — unique per invocation (per-run id such as PID, timestamp, or mktemp, not merely per-branch: two pushes of the same branch and head must not collide).
- [ ] #2 A push started while another gate holds the matrix waits for it to finish instead of running concurrently.
- [ ] #3 Verification: the junit path scheme is inspectable in the gate's config and distinguishes runs — tox/pytest invocation shows a per-run component in the --junitxml value.
- [ ] #4 The gate-start watcher avoids self-matching: with no gate running, a watcher whose own command string contains the polling pattern reports no gate promptly; with a real gate running, the same watcher still detects it (the measured 20-minute idle phantom cannot recur).
- [ ] #5 The existing gate documentation explains the lock-waiting behavior: a later push waits for the active matrix, what it is waiting on, and what the pusher should do (Ship item 3's documentation deliverable).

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
