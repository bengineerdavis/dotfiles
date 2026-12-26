---
id: DOT-501
title: 'Fix the agent-push failure mode: idle-SSH kill, stale permission docs'
status: To Do
created_date: 2026-12-26 16:28
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Three agent push attempts and two maintainer pushes failed or hung across 2026-12-25/26 while every pre-push gate passed. Measured root cause (probes and logs in Implementation Notes): `git push` opens its SSH connection before running the pre-push hooks, which take 3-10 minutes on this repo (the Python interpreter matrix dominates); the idle connection is closed by the remote host during the hook window, and the transfer dies with SIGPIPE (exit 141) after all gates pass. The permission layer's role, stated layered-accurately after roborev 1439/1443 corrected a single-layer misread: the global v2 array allows `git *` with no push rules, while the project-scoped layers enforce the push policy — repo `opencode.jsonc` line 193 asks for plain pushes in the default profile (the autonomous profile allows them at line 476, which is why this session's pushes executed), and force-pushes are denied in every profile and tool (`opencode.jsonc` lines 281-285, 527-530; `.claude/settings.json` lines 125-126, 171-176). No enforcement gap exists; the earlier gap claim came from probing only the global layer.

Ship:

- The keepalive fix captured: `core.sshCommand` with `ServerAliveInterval=60`/`ServerAliveCountMax=15` in `home/dot_gitconfig.tmpl` (fleet-wide via chezmoi; applied locally to the shared checkout 2026-12-26, proven by the successful 30-commit + branch push).
- AGENTS.md's push sections corrected to probed, layered reality: agents may push (profile-scoped ask/allow); the runbook is background execution with a unique log file (hooks exceed default shell timeouts), `ls-remote` verification after, and answering new failing reviews before re-pushing.
- docs/PERMISSIONS.md states the layered enforcement with cited line numbers: the global array carries none, the project layers implement the tier table; the v1 rule-mechanics section notes its closures now live in the project layers.
- No force-push posture decision remains: enforcement exists at the config layer; the docs document it rather than proposing to change it.

Constraints:

- Policy-path changes ride a PR with human review, never self-merge.
- Verify-then-claim: every doc claim about the permission layer cites the probe that produced it — and probing one layer is not probing the policy; the merged config is the surface that decides.

Decision record: maintainer directed the fix 2026-12-26 ("yes lets fix it") after the third blocked-push handoff; the misdiagnosis trail (permission deny → single-layer probe → idle-SSH kill confirmed by keepalive) is the evidence for correcting both docs and the probe discipline.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `home/dot_gitconfig.tmpl` carries the keepalive `sshCommand` with the why comment, and the rendered config is valid
- [ ] #2 AGENTS.md's push sections and docs/PERMISSIONS.md state the layered enforcement with cited line numbers — no claim of a rule's absence or presence without the merged-config probe
- [ ] #3 The probe trail (commands, log paths, exit codes) is in this task's Implementation Notes, auditable by a cold reader
- [ ] #4 The full suite is green on the PR (CI), and the doc-link/doc-integrity tests pass locally
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->
Probe trail (2026-12-26, pop-os, ses_d68f32276ffe4Xb4zrAA7P5Bss):
1. Failure logs: `~/.cache/tmp/opencode/push-log-20261226.log` — all pre-push gates Passed, then `Connection to github.com closed by remote host`, `PUSH_EXIT=141` (SIGPIPE); the two earlier attempts died at the orchestrator's 300s timeout mid-hook-run (the maintainer's timed 10m21s hook run explains why 300s was never enough).
2. Confirming push: `~/.cache/tmp/opencode/push-log-20261226-b.log` — `git -c core.sshCommand="ssh -o ServerAliveInterval=60 -o ServerAliveCountMax=15" push origin main dot-486-guard-callers`, `PUSH_EXIT=0`; `git ls-remote` verified main `cff1bca29`, branch `4ad103a8d`.
3. Permission-layer probes: global `home/dot_config/opencode/opencode.jsonc.tmpl` (lines 133-213: `git *` allow, no push rules; deployed copy `grep -c "git push"` = 0); repo `opencode.jsonc` line 193 (`git push *`: ask, default), line 476 (autonomous allow), lines 281-285 + 527-530 (force-push denies); `.claude/settings.json` lines 125-126 (push ask), 171-176 (force-push denies). Corrections from roborev 1439/1443 after the first doc pass claimed single-layer absence.
4. Layered-probe discipline recorded: the effective config is the merged surface; `opencode debug config` reads it.
<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done
<!-- DOD:BEGIN -->
<!-- DOD:END -->
