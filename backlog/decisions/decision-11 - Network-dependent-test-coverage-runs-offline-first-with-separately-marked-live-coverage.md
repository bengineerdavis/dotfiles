---
id: decision-11
title: Network-dependent test coverage runs offline-first with separately marked live
  coverage
date: 2026-12-27 16:24
status: accepted
---

## Context

The galaxy.ansible.com 503 outage of 2026-12-26/27 blocked every push from every machine for hours: the herdr lifecycle test ran a real `ansible-galaxy collection install` against the live service, so an upstream outage failed the Python-matrix pre-push gate through no fault of the repo. The recovery arc (DOT-503's git-source interim fix, PR #251; DOT-507's final-state design) surfaced the general rule, and the maintainer directed "improve mocking of expensive IO, and make web-resource availability explicit rather than incidental."

## Decision

Test coverage that can run offline **must** run offline; a dependency on a live third-party service is separated into its own, visibly-marked coverage. Concretely:

- The assertion that matters (here: the playbook syntax check) executes against a local fixture (pinned collections, vendored artifacts) with network access denied — it never skips, never silently degrades.
- The live-service verification (here: do the pinned GitHub-tag sources resolve against their live remotes — object amended 2026-12-27, roborev 1616 F1: DOT-518's git transport moved requirements.yml's resolve off the galaxy API, so the example tracks the transport; the principle is unchanged) is a separate, explicitly-marked test whose reachability preflight **skips with the HTTP status in the skip reason** when the service is down — an honest, visible skip, never a fake pass, never a silent one.
- Pins remain the version contract (requirements.yml, pin policy O1); the offline fixture supplies those exact versions, so the offline path asserts the same property the live path did.

This extends spec.md § Verification's relent rule to network-dependent coverage: a mechanism that can decline (reachability) must be proven to relent, and its declining must be visible.

## Consequences

- DOT-503's interim GitHub-tag mechanism is a temporary galaxy-outage mitigation, not compliance with this decision: it remains network-dependent on GitHub and has no separately marked online coverage. DOT-507 implements this decision's requirements (the offline fixture and the marked live coverage); DOT-507 supersedes DOT-503's declined-vendoring/no-skip choices for the final state, recorded in both task records (roborev 1534).
- An upstream outage can no longer block pushes: the offline path carries the gate; only the marked online coverage waits.
- New tests with third-party dependencies default to this shape; a live-service dependency in the gate path requires this decision's structure as a review question.
