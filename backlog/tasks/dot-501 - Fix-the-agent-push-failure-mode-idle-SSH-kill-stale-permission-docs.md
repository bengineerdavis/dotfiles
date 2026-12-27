---
id: DOT-501
title: 'Fix the agent-push failure mode: idle-SSH kill, stale permission docs'
status: To Do
created_date: 2026-12-26 16:28
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Three agent push attempts and two maintainer pushes failed or hung across 2026-12-25/26 while every pre-push gate passed. Measured root cause (probes and logs in Implementation Notes): `git push` opens its SSH connection before running the pre-push hooks, which take 3-10 minutes on this repo (the Python interpreter matrix dominates); the idle connection is closed by the remote host during the hook window, and the transfer dies with SIGPIPE (exit 141) after all gates pass. The permission layer's role, stated layered- and form-accurately after roborev 1439/1443/1445/1446/1453 corrected successive misreads: the global v2 array allows `git *` with no push rules, while the project-scoped layers enforce the push policy — repo `opencode.jsonc` line 193 asks for plain pushes in the default profile (the autonomous profile allows them at line 476, which is why this session's pushes executed), and force-pushes are denied for argument-carrying forms in every profile and tool (`opencode.jsonc` lines 281-285, 527-530; `.claude/settings.json` lines 171-176, which also deny the bare `--force`/`-f` forms at 172/174). The OpenCode form hole is OpenCode-specific: the bare `--force`/`-f` and trailing-flag forms evade its patterns and fall through to the autonomous allow (measured, roborev 1445/1446); in Claude the trailing-flag form falls to the push ask instead. That hole is DOT-502's work item, not an enforcement gap.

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
1. Attempt 1 and 2 (foreground, this session): `git push origin main dot-486-guard-callers` run in the shared checkout with a 300s tool timeout; **no output captured** — the tool kills the process at the timeout mid-hook-run, which is the evidence loss that motivated the background+log runbook.
2. Attempt 3 (background, wrapper `cd <dir> && git push … > log 2>&1; echo "PUSH_EXIT=$?" >> log`): `~/.cache/tmp/opencode/push-log-20261226.log` — all pre-push gates Passed, then `Connection to github.com closed by remote host`, `PUSH_EXIT=141` (SIGPIPE).
3. Confirming push (background, same wrapper): `~/.cache/tmp/opencode/push-log-20261226-b.log` — `git -c core.sshCommand="ssh -o ServerAliveInterval=60 -o ServerAliveCountMax=15" push origin main dot-486-guard-callers`, `PUSH_EXIT=0`.
4. Remote verification: `git ls-remote origin main dot-486-guard-callers` → main `cff1bca29972e08ebb3a82968b986d9f4da270ae`, branch `4ad103a8d882f477c33c06a10c10eff4f3b8c5ed`; local `git log --oneline origin/main..main | wc -l` → 0.
5. Permission-layer probes: global `home/dot_config/opencode/opencode.jsonc.tmpl` lines 133-213 (`git *` allow, no push rules); deployed copy `grep -c "git push" /home/bdavis/.config/opencode/opencode.jsonc` → 0; repo `opencode.jsonc` line 193 (`git push *`: ask, default), line 476 (autonomous allow), lines 281-285 + 527-530 (force-push denies); `.claude/settings.json` lines 125-126 (push ask), 171-176 (force-push denies). Corrections from roborev 1439/1443 (single-layer misread) and 1445/1446 (form hole).
6. Layered-probe discipline recorded: the effective config is the merged surface; `opencode debug config` reads it. Known gap in this trail: the two timeout-killed attempts carry no captured logs — recorded as lost, not reconstructed.
<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done
<!-- DOD:BEGIN -->
<!-- DOD:END -->
