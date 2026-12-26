---
id: DOT-501
title: 'Fix the agent-push failure mode: idle-SSH kill, stale permission docs'
status: To Do
created_date: 2026-12-26 16:28
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Three agent push attempts and two maintainer pushes failed or hung across 2026-12-25/26 while every pre-push gate passed. Measured root cause (probes cited in task history): `git push` opens its SSH connection before running the pre-push hooks, which take 3-10 minutes on this repo (the Python interpreter matrix dominates); the idle connection is closed by the remote host during the hook window, and the transfer dies with SIGPIPE (exit 141) after all gates pass. Agent push was never permission-blocked: the shipped v2 permission array allows `git *` with no push carve-outs (probed `home/dot_config/opencode/opencode.jsonc.tmpl` and the deployed copy 2026-12-26) — AGENTS.md and docs/PERMISSIONS.md still describe v1 deny rules that no longer exist, and this session misdiagnosed two push failures from that stale premise.

Ship:

- The keepalive fix captured: `core.sshCommand` with `ServerAliveInterval=60`/`ServerAliveCountMax=15` in `home/dot_gitconfig.tmpl` (fleet-wide via chezmoi; applied locally to the shared checkout 2026-12-26, proven by the successful 30-commit + branch push).
- AGENTS.md's push sections corrected to probed reality: agents may push; the runbook is background execution with log capture (hooks exceed default shell timeouts), `ls-remote` verification after, and answering new failing reviews before re-pushing; the stale "denied at the permission layer" claims removed.
- docs/PERMISSIONS.md's v1 rule-mechanics section corrected: the documented `Bash(git push *)` deny rules and the `--force-with-lease=*` hole analysis describe machinery the shipped config no longer carries.
- The force-push posture surfaced as a decision for the author: no config rule denies force-pushes anymore (probed 2026-12-26); restoring them in the v2 array or ratifying convention-only enforcement is recorded either way.

Constraints:

- Policy-path changes ride a PR with human review, never self-merge.
- Verify-then-claim: every doc claim about the permission layer cites the probe that produced it.
- The keepalive values are client-side and benign fleet-wide (they also survive NAT idle drops); no server-side changes.

Decision record: maintainer directed the fix 2026-12-26 ("yes lets fix it") after the third blocked-push handoff; the misdiagnosis trail (permission deny → actual idle-SSH kill) is the evidence for correcting both docs.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `home/dot_gitconfig.tmpl` carries the keepalive `sshCommand` with the why comment, and the rendered config is valid
- [ ] #2 AGENTS.md's push sections and docs/PERMISSIONS.md agree with the probed config — no claim of a permission deny that the shipped rules do not contain, with probe dates cited
- [ ] #3 The force-push posture decision is recorded (restored in the v2 array, or ratified convention-only) with its rationale
- [ ] #4 The full suite is green on the PR (CI), and the doc-link/doc-integrity tests pass locally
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
