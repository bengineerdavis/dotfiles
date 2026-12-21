---
id: DOT-458
title: Build one topic-map reader that chezmoi and Ansible both call
status: To Do
created_date: 2026-12-19 00:23
dependencies:
- DOT-457
labels:
- refactor
priority: high
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
chezmoi and Ansible each rebuild the topic map from source files with copied logic, and each sees only part of it: chezmoi reads extends links but not tiers, Ansible reads tiers but not links. Both can run a command and parse its JSON (measured 2026-12-18: chezmoi v2.75.0 `output … | fromJson`, Ansible `lookup('pipe', …) | from_json`).

Ship:

- `topic-state map --host <h> --os <o>` printing one JSON map: per-topic state, absent set, tier, requires, provides, OS, extends edges, install order and remove order
- the code split into a reader layer (YAML today, swappable later), a pure resolver over plain data, and a writer layer (JSON today)
- `dot_zshrc.tmpl`, `opencode.jsonc.tmpl` and `playbook.yaml` consume the map instead of their copied logic
- a generic `.chezmoitemplates/topic-contribs` partial that merges `apps/*/contribs/<host>.<point>.*` for a given host and extension point, used by the opencode template, documented as the pattern for new hosts
- tests for each layer, plus one asserting both tools receive the same map for a fixture tree

Constraints:

- Python, not bash; PyYAML as a third-party dependency, declared where the script runs
- run under the interpreter that already carries PyYAML on every machine; the Ansible venv measured here (`pipx-ansible`, Python 3.14.8, PyYAML 6.0.4) is the default candidate, with the bootstrap order checked so chezmoi can call it at render time
- machine answers (`provisioning`) stay out of scope
- one concern per layer: chezmoi and Ansible each call the reader; neither calls the other
- the opencode render stays byte-identical across the switch

Agreed with the author 2026-12-18: one reader feeding both tools, YAML read by default, JSON out, reader and writer separated.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 topic-state map prints the full topic map as JSON
- [ ] #2 Reader, resolver and writer are separate layers, each with tests
- [ ] #3 The three copied readers are replaced and the opencode render is byte-identical
- [ ] #4 The topic-contribs partial is used by opencode and documented as the host pattern
- [ ] #5 A test shows chezmoi and Ansible receive the same map for a fixture tree, and was seen to fail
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
