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

<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done

<!-- DOD:BEGIN -->

<!-- DOD:END -->
