---
id: DOT-446
title: Explore cheap native-tool state capture so a global install on one machine
  replays on the other
status: To Do
created_date: 2026-12-18 03:18
labels:
- research
- state-capture
- mise
- dotagents
- apt
priority: medium
references:
- backlog/tasks/dot-240 - Decide-and-scope-the-capture-trigger-for-symlinked-chezmoi-managed-files.md
- backlog/tasks/dot-276 - Deploy-the-mise-global-config-as-a-chezmoi-managed-copy.md
- docs/TOPICS.md
updated_date: 2026-12-18 19:09
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Global installs through native tools (`mise use -g`, `dotagents install`, `apt install`, `brew install`) change one machine and leave the dotfiles repo unaware. Replaying the same install by hand on the second machine doubles every task, and an agent session should not be needed to record a one-line add or remove.

Ship:

- A survey, per tool (mise, dotagents, apt, Homebrew; uv tool and npm -g if cheap), of the state file it writes on add and remove, and whether that file can be captured and replayed: mise global config, `agents.toml`, `brew bundle dump`, `apt-mark showmanual`.
- A ranked recommendation for the capture path (re-add on drift, scheduled diff, pre-apply hook, or a native lockfile already tracked), with the rejected options and why.
- A ranked recommendation for the replay path on the other machine (chezmoi `run_onchange_` script keyed on the captured file hash, an Ansible task, or the native sync command).
- A placement decision: how a "manifest-tracked" tool sits beside topics in `docs/TOPICS.md` — when a tool stays a manifest line and when it graduates to a topic — so the two never both own one tool.
- Follow-up backlog tasks for each approved mechanism, one per tool.

Constraints:

- Research only; no capture or replay mechanism is built in this task. Run the AGENTS.md build ladder on each recommendation and surface probable builds to the author.
- Prefer each tool's native state file and sync command over custom glue; a recommendation needs a probe (`--help`, a scratch run) as evidence, not recall.
- The normal path needs no agent session: the author runs the native tool, and capture and replay happen without asking a model.
- Removal is in scope: an uninstall on one machine must reach the other, or the gap is stated per tool.
- Machine-specific values stay resolved on the target; per-machine opt-out (a tool wanted on one machine only) is answered, not assumed.
- Coordinate with DOT-240 (capture trigger for managed files) and DOT-276 (mise config is a chezmoi copy, so `mise use -g` edits only the deployed file); reuse or extend their decisions rather than open a parallel mechanism.
- Respect CRUD ownership from `docs/TOPICS.md`: chezmoi owns files, Ansible owns package state.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Per-tool survey names the state file, add/remove behaviour, and replay command for mise, dotagents, apt and Homebrew, each backed by a cited probe
- [ ] #2 Capture path recommendation is ranked, lists rejected options with reasons, and needs no agent session in normal use
- [ ] #3 Replay path recommendation covers both install and removal on the second machine, or names the per-tool gap
- [ ] #4 Manifest-versus-topic placement rule is written into docs/TOPICS.md or proposed as a decision record for author review
- [ ] #5 Relationship to DOT-240 and DOT-276 is recorded: reused, extended, or superseded
- [ ] #6 One follow-up backlog task exists per approved mechanism, each with the build-ladder outcome stated
- [ ] #7 Follow-up tasks carry the agreed links: the dotagents capture task depends on DOT-410 and DOT-212; the mise capture task references DOT-225 without depending on it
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
