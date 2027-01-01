---
id: decision-13
title: Dependabot pillow alert 47 waits on upstream — no patched release exists
date: 2027-01-01 18:39
status: accepted
---

## Context

The DOT-545 Dependabot triage (2027-01-01, 47 open alerts measured live) found
one alert that no released version clears: **alert #47**, GHSA-rr9w-vmjp-9cg9
(CVE-2026-137940), medium severity, flagging Pillow in `uv.lock` with
vulnerable range `<= 13.0.0`. Dependabot reports `first_patched_version: null`
— GitHub has recorded no fixed release — and 13.0.0, the newest Pillow on
PyPI, still sits inside the range. Every other Pillow alert (43 of the 44)
clears at 13.0.0 and is queued as DOT-548.

## Decision

Upgrade Pillow as far as released versions allow (DOT-548: 12.3.0 → 13.0.0)
and accept that alert #47 stays open until upstream ships the release that
clears CVE-2026-137940. We do not pin a phantom version, do not vendor a
patch, and do not silence the alert: the correct state is a visible,
explained open alert. When a Pillow release above 13.0.0 lands, DOT-548's
follow-up (or the next triage pass) closes #47 by re-locking — no separate
work item is queued for it, because the action is "wait for upstream."

Reachability context for the record: the vulnerable path is NOT exercised in
this repo. The advisory's affected API is `PIL.ImageMath`, which has zero uses
across `home/dotfiles`, `home/bin`, `tests`, and `tools` (grep-verified) — the
renderer `home/dotfiles/apps/ollama/files/executable_ollama-evals` imports
`Image`/`ImageDraw`/`ImageFont` and works on locally generated images, but
generic Pillow imports do not establish reachability of an ImageMath advisory.
The residual risk while waiting is negligible, and the upgrade remains
verification-only rather than exposure-driven.

## Consequences

- Dependabot will keep reporting 1 open pillow alert after the DOT-548 bump;
  that is the intended end state of this decision, not an incomplete fix.
- The alert-count evidence in future triage passes must name this decision:
  a steady 1 after DOT-548 merges is compliance, not drift.
- If upstream publishes a Pillow release clearing GHSA-rr9w-vmjp-9cg9, the
  bump is a one-line re-lock under DOT-548's scope; re-triage then shows 0.
