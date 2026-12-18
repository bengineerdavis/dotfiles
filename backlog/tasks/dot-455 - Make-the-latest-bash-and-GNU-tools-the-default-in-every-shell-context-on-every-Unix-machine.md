---
id: DOT-455
title: Make the latest bash and GNU tools the default in every shell context on every
  Unix machine
status: To Do
created_date: 2026-12-18 03:37
dependencies:
- DOT-327
priority: high
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The author's hard requirement (2026-12-17): the latest bash and the GNU tools are the default on every Unix machine. decision-6 made Homebrew GNU the primary userland on macOS, but on 2026-12-17 `awk` still resolved to BSD `/usr/bin/awk` (gawk is installed, its gnubin is not on PATH), `files/zsh/executable_path.zsh` hardcodes the `/opt/homebrew` prefix, and decision-6 measured that login shells, `/bin/sh`, launchd and Ansible still get BSD tools.

Ship:

- a review, following the review-best-practices skill, of how others make GNU tools and current bash the default on macOS and Linux (Homebrew gnubin, `/etc/paths.d`, `launchctl config user path`, zshenv, others found), ranked against this requirement, with rejected options recorded
- an inventory of the bash-environment utilities the shell relies on (coreutils, sed, awk, grep, find, tar, make, diff, getopt, readline-based tools, others found), naming which build each context resolves to today
- `apps/gnu-tools` installs and removes every GNU package in the inventory, including gawk
- the gnubin PATH entries resolve the brew prefix on the target instead of hardcoding it, and reach the contexts the review recommends (interactive and login zsh at least)
- a check that fails when any inventoried tool or `bash` resolves to a non-GNU or system build in a covered context
- `spec.md` states the requirement as a binding rule, linked from decision-6

Constraints:

- one concern per layer: Ansible installs packages, chezmoi deploys the PATH fragment, zsh owns runtime config
- machine-specific values are resolved on the target (AGENTS.md); no literal brew prefix
- Linux is GNU natively; the topic must stay schedulable there and change nothing it does not need to
- probe each tool's `--version` rather than assuming a dialect; record measurements with date and context
- coordinate with DOT-327, which owns Homebrew bash

Agreed with the author 2026-12-17: one task, with a best-practices review of the utilities before choosing the mechanism.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The review ranks the options against the requirement and records rejected ones, citing sources
- [ ] #2 The inventory lists each utility and the build it resolves to in each shell context
- [ ] #3 apps/gnu-tools installs and removes every inventoried GNU package, including gawk
- [ ] #4 The PATH fragment resolves the brew prefix on the target and reaches the recommended contexts
- [ ] #5 A check fails when an inventoried tool or bash resolves to a non-GNU build in a covered context, and was seen to fail
- [ ] #6 spec.md states the requirement and links decision-6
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
