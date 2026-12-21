---
id: DOT-488
title: Run the roborev daemon as a managed service on both machines
status: To Do
created_date: 2026-12-20 22:57
updated_date: 2026-12-20 22:57
priority: medium
labels:
  - roborev
  - ansible
  - cross-platform
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

The roborev daemon currently starts on demand only — no launchd or systemd unit
exists, so it sits dormant after a reboot until a command probes it, and
cost/agent readiness checks fail when it is not up. Both target machines run
roborev through the apps/roborev topic (Darwin via Homebrew, Debian via .deb).

Ship:

- launchd user plist for the roborev daemon, managed by the apps/roborev topic
  (Darwin branch)
- systemd user unit for the roborev daemon, managed by the topic (Debian branch)
- keep the daemon's existing on-demand auto-start working so a unit failure
  never blocks a review

Constraints:

- Cross-platform rule: guard the service manager in-task by os_family; do not
  declare `homebrew` in topic_requires (it would make the topic unschedulable
  on Debian — see the topic.yml comment)
- Follow the restart-stale / xcodes service pattern already in the repo for
  plist and unit shape
- Teardown: `run-role.sh roborev remove` stops and unloads both unit forms
- Verify rendered service files with bash -n / ansible render checks under
  both os_family values; do not report a platform as working without a run

Decision record — Agreed with the author 2026-12-20: manage the daemon as a
topic-managed service on both machines rather than relying on auto-start.

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [ ] #1 launchd plist renders and loads: launchctl list shows the roborev daemon on the Mac after apply
- [ ] #2 systemd user unit renders and starts: systemctl --user is-active reports active on the Linux box after apply
- [ ] #3 daemon survives reboot without a probe command on each machine (service restarts automatically)
- [ ] #4 roborev remove stops and unloads the service on both platforms
- [ ] #5 on-demand auto-start still works with the units installed (doctor probe path unaffected)

<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->

Measured 2026-12-20 (this Mac, roborev v0.79.0): the daemon's environment is
what decides codex auth. The daemon must see OPENROUTER_API_KEY in its own
environment — a bare `codex` under the daemon still 401s against the Lore
gateway even with the key exported in the shell, because the daemon was
started before the export. `roborev daemon restart` after exporting the key
fixed it; a launchd/systemd unit that inherits the key fixes it permanently,
which is part of this task's case for units.

Codex-through-OpenRouter works via `ori codex`, not bare codex:

- `~/.local/bin/codex-ori` (unmanaged wrapper, created 2026-12-20):
  `exec ori codex --model openai/gpt-5.3-codex "$@"`
- `roborev config set codex_cmd codex-ori --global` points the daemon at it.
- `roborev agent check --agent codex` → OK; `roborev run --agent codex`
  verified output; roborev job 233 reviewed the DOT-488 commit cleanly.
- Daemon restart was required once for the key to reach the daemon env; a
  service unit restart covers that on every boot.

Bare codex is still broken on this machine (401, gateway wants a bearer the
bare client never sends; no codex login exists). `codex_cmd` was re-set to
`codex` after the codex-ori experiment and then set back to `codex-ori` —
current live value: `codex_cmd = codex-ori` (global config).

When the topic work lands, this wrapper + codex_cmd keying becomes a managed
artifact of apps/roborev (or apps/ori, see the dependency question in the
description's decision record path) — the hand-maintained copy here is the
reference behavior, not the ship shape.

<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done

<!-- DOD:BEGIN -->

<!-- DOD:END -->
