---
id: DOT-515
title: Verify ask-tier prompts surface for background and subagent commands
status: To Do
created_date: 2026-12-27 21:50
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
On 2026-12-27, ask-tier `git push` commands inside background shells and a
subagent produced no visible approval prompt and timed out twice; the agent
could not distinguish "awaiting approval" from "hung", and the work fell to
a manual author handoff. Whether the prompt surfaces at all in those
contexts is unverified.

Ship:

- a measured answer recorded as a backlog doc under `backlog/docs/`: does an
  ask-tier command inside (a) a background shell and (b) a subagent session
  surface the interactive approval prompt, with the reproduction steps and
  the observed behaviour for each
- if a context swallows the prompt: an opencode upstream issue (or the
  finding queued with repro steps if filing is blocked), so agents stop
  burning timeouts on invisible approvals

Constraints:

- read-only verification; the deliberate probe uses a command whose approval
  is wanted anyway, never a widening of the permission rules
- the finding names the harness (opencode) behaviour, not this repo's rules;
  docs/PERMISSIONS.md stays untouched unless the outcome changes a rule
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 a measured answer exists for BOTH surfaces — a background shell AND a subagent session — each with reproduction steps and the observed result, recorded as a backlog doc under backlog/docs/ (roborev 1616 F2: the Ship section requires both contexts; a worker could otherwise close on one)
- [ ] #2 for EACH context where the prompt does not surface, an opencode upstream issue is filed or the finding is queued with the reproduction steps (roborev 1616 F2)
- [ ] #3 no permission rules are widened by the verification; probes are read-only except the deliberate approved-command test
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
