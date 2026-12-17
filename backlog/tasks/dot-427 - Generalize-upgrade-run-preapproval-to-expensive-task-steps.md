---
id: DOT-427
title: Generalize upgrade-run preapproval to expensive task steps
status: To Do
created_date: 2026-12-17 01:34
labels:
- mechanism
- policy
- build-decision
priority: P2
references:
- 'PR #215 (bd3ab76a)'
- home/dotfiles/playbook.yaml ollama post_tasks
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Why

PR #215 (merged bd3ab76a) made the ollama model re-pull pause preapproved on upgrade-tagged runs: an explicit `update.sh full` upgrade IS the approval, so the play no longer re-asks what the caller already answered by choosing the run. That behavior is currently hardcoded to ONE task (`playbook.yaml` ollama re-pull pause).

The author wants the same semantics available for ANY task/task step where a computationally or storage-expensive operation would otherwise pause on an upgrade run.

## Current state (inventoried 2026-12-15)

Every `pause`/`prompt` gate in the repo and its preapproval status:

| Gate | What it gates | Preapproved on upgrade? |
|---|---|---|
| playbook.yaml ollama re-pull | tens-of-GB downloads | Yes (PR #215) |
| apps/homebrew + apps/deb-get bootstrap | one-time bootstrap | No — bootstrap is inherently interactive, never reached from upgrade tags |
| apps/ollama remove/uninstall | destructive uninstall | No — must NEVER be preapproved |
| roles/secrets-session | master passwords | No — secrets stay interactive |
| apps/starship + apps/loreai prompts | config generation | No — cheap, not expensive |

Non-interactive safeguard that must survive any generalization: with no TTY, prompt policy degrades to report (playbook.yaml resolution logic), so unattended/scheduled runs never download anything. Preapproval may only bite on interactive runs where a human chose upgrade.

## Constraints

- Preapproval bypasses the PAUSE only, never an explicit policy: report/skip keep their never-auto-download contract on upgrade runs too (PR #215 scoping).
- Destructive/uninstall and secrets prompts are permanently out of scope.
- Machine-specific values resolved at deploy time (no literals).
- One concern per layer; anything that turns into a general mechanism/guard is a build decision per the AGENTS.md ladder — this task records that decision rather than improvising the build.

## Done condition

A decision + (if approved) implementation that gives any flagged expensive step the upgrade-run preapproval semantics, with tests proving: preapproval fires on upgrade-tagged interactive runs, does not fire on bare attachments/other runs, and never overrides report/skip policies.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Mechanism allows marking a task step as expensive compute/storage such that an upgrade-tagged interactive run treats the step's pause as preapproved
- [ ] #2 Pause still fires on non-upgrade runs (bare attachments or otherwise) for flagged steps
- [ ] #3 Explicit report/skip policies are never overridden by the preapproval on any run
- [ ] #4 Destructive/uninstall and secrets-session prompts are explicitly excluded from eligibility
- [ ] #5 No-TTY runs degrade to report and never execute the expensive step unattended
- [ ] #6 New or changed tests have been seen to fail against a deliberately broken copy (mutation recorded)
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
