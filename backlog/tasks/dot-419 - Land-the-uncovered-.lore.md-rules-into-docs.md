---
id: DOT-419
title: Land the uncovered .lore.md rules into docs
status: To Do
created_date: 2026-12-13 16:24
labels:
- docs
- conventions
priority: medium
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Lore is absent on this machine (machines.yml topics.state.loreai), but its 38 .lore.md files held 1,260 unique entries. A 273-entry triage found 189 durable for this repo, 106 already documented, and 83 uncovered rules consolidating into 29 candidates. The union and triage are archived in ~/.cache/tmp/opencode/ (machine-local). This task lands the uncovered rules, re-verified against current main.

Ship:

- AGENTS.md: chezmoi add on a .tmpl captures rendered values; broken live config before merge / denied-command handoff; one config file per tool + new repo files need .chezmoiignore + Ansible-owned paths never deploy; chezmoi apply <dir> does not create missing parents; exit 0 is not deployed content.
- docs/WORKTREES.md: diff managed sets before/after a chezmoi layout change; every shell starts in the main checkout; worktrees lack submodules/untracked files and deletion fails silently; the lore-churn workaround for checkout/worktree remove.
- docs/PROCESS.md + docs/agents/issue-tracker.md: stale task state and expired leases are not abandonment; close a task in its own backlog commit and AC evidence is the AC's proof; backlog id allocation/renumber/drafts; duplicate frontmatter keys and --- titles; name leftovers, never auto-delete.
- docs/TESTING.md + new docs/VM-TESTING.md: harness rules (real ansible-playbook, three-state gates, skip is not pass, payload_seam); CI gate compares pins by value and never relaxes a test to observed behaviour; molecule state in the source breaks apply while status is green; VM harness contract (gate, rootless Lima, scenario layout, destroy safety).
- docs/TOPICS.md + docs/PYTHON.md + docs/TOPIC-RECIPES.md + new docs/ZSH.md: role imports by phase and producer tags cover consumers; Ansible filter plugins run under the controller's Python; mise unuse/reshim traps and the worktrunk --yes install; zsh expansion traps and OS-conditional PATH loads.
- docs/PERMISSIONS.md + docs/CROSS-PLATFORM.md: secrets never on disk and telemetry/egress needs explicit approval; push-deny misses +main, --delete, and trailing-flag forms; Linux become handling and mise-shim diagnostics; stale init.templateDir.
- docs/README.md + new docs/INCIDENTS.md: index the new docs; incidents are decision records with a Reach-by-Scope rubric.
- Resolve the 8 author decisions the triage flagged, or record each as an explicit deferral with its reason.

The 29 candidates (UUID prefix, rule, destination; from the triage table):

| UUID | Rule | Destination |
|---|---|---|
| 01a1b79a | chezmoi add on a .tmpl captures rendered values | AGENTS |
| 01a183e3, 01a18638 | diff managed sets before/after a layout change | WORKTREES |
| 01a1aa5e | every shell starts in the main checkout | WORKTREES |
| 01a18525, 01a18498 | worktrees lack submodules/untracked; deletion silent | WORKTREES |
| 01a20c38 | lore churn blocks checkout + worktree remove | WORKTREES |
| 01a18483, 01a1b7da | zsh expansion traps; OS-conditional PATH | new ZSH |
| 01a1bd13, 01a1b80c, 01a1892e | Ansible filter plugins use the controller Python | PYTHON |
| 01a1bc2f, 01a1bf60 | mise unuse prunes; reshim installs nothing | TOPIC-RECIPES |
| 01a1bf5e, 01a1b810 | worktrunk plugin: first-party --yes, never vendor | TOPIC-RECIPES |
| 01a1fa32, 01a1f9f8, 01a1bf82 | role imports by phase; producer tags cover consumers | TOPICS |
| 01a1a8ec, 01a1a97a, 01a1c67b, 01a1bf62, 01a1c100, 01a1b81b, 01a1899a | backlog ids: tool allocates; renumber before push; drafts separate | issue-tracker |
| 01a1aa59, 01a20ba7, 01a1b7f1 | frontmatter duplicate keys; --- in titles | issue-tracker |
| 01a1989b, 01a1e2d3 | stale task state/expired leases are not abandonment | PROCESS |
| 01a1c3e4 | close a task in its own commit; AC evidence is proof | PROCESS |
| 01a1db63, 01a1d215, 01a1db5f, 01a1e15a | incidents as decision records; Reach-by-Scope rubric | new INCIDENTS |
| 01a1b7a0, 01a1bebd | molecule state in the source breaks apply while status is green | new VM-TESTING |
| 01a1b81f, 01a18b66, 01a1bebd, 01a1bf6f, 01a1bebc, 01a1bf3d, 01a1b7cb, 01a1b810, 01a18569, 01a18ad0, 01a183df | VM harness contract: gate, rootless Lima, scenario, destroy | new VM-TESTING |
| 01a1839f, 01a18932, 01a1c129, 01a186a7, 01a1b81b, 01a1891f, 01a183d1, 01a1868d, 01a1beb4, 01a19f95 | test harness rules; skip is not pass; payload_seam | TESTING |
| 01a18979, 01a1840e, 01a1bf90, 01a18af5 | broken live config first; merge before apply; denied handoff | AGENTS |
| 01a19f9a, 01a18385 | secrets never on disk; telemetry/egress approval | PERMISSIONS |
| 01a1beea | name leftovers; never auto-delete | PROCESS |
| 01a1beb7 | push-deny misses +main, --delete, trailing flags | PERMISSIONS |
| 01a189ac, 01a1837d, 01a1c0ee | one config file per tool; .chezmoiignore; Ansible-owned paths | AGENTS |
| 01a1bcec | chezmoi apply <dir> does not create missing parents | AGENTS |
| 01a18b94 | exit 0 is not deployed content | AGENTS |
| 01a1bead, 01a1c19b, 01a1a8f4 | Linux become handling; mise-shim diagnostics | CROSS-PLATFORM |
| 01a1bdb0, 01a1c118 | stale init.templateDir breaks new repos | CROSS-PLATFORM |
| 01a1b71b, 01a183a6 | CI gate: pins by value; never relax a test to green | TESTING |
| 01a1b81c, 01a1e149 | .lore.md drift guard: likely obsolete with lore absent; confirm and drop | docs/README |

Constraints:

- Re-verify every candidate against current main before writing; DOT-242.2's state/contribution work and other merges may already cover some.
- One home per fact; link to spec.md where a rule is normative rather than restating it.
- Plain language, proportional length; no ratings or claims without a measured run.
- The cache files are reference material, not a dependency: this task must stand without them.
- Distil, do not dump: 29 candidates become concise rules, not entries pasted from .lore.md.
- Any new convention doc is referenced from AGENTS.md and docs/README.md (tests/docs/test_conventions_referenced.py).

Decision record: 2026-12-13, author chose a follow-up docs task over landing a subset now or archiving only.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 AGENTS.md rules landed; the commit names which were new and which were already covered.
- [ ] #2 docs/WORKTREES.md rules landed.
- [ ] #3 docs/PROCESS.md and docs/agents/issue-tracker.md rules landed.
- [ ] #4 docs/TESTING.md and new docs/VM-TESTING.md rules landed.
- [ ] #5 docs/TOPICS.md, docs/PYTHON.md, docs/TOPIC-RECIPES.md and new docs/ZSH.md rules landed.
- [ ] #6 docs/PERMISSIONS.md and docs/CROSS-PLATFORM.md rules landed.
- [ ] #7 docs/README.md indexes the new docs; docs/INCIDENTS.md landed.
- [ ] #8 The eight triage decisions are settled or explicitly deferred with reasons.
- [ ] #9 Verification: tests/docs doc-link and conventions-referenced tests pass, and skillet validate . exits 0.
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
