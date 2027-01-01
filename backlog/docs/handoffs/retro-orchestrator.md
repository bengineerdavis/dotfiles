---
id: DOC-3
title: 'Handoff: retro orchestrator — the six retro findings, one branch/worktree each'
---

# Mission

Land the five remaining retro findings as working changes, one task per branch and worktree, removing each worktree after that task lands and main re-syncs. The sixth retro finding, DOT-526, was already resolved before this handoff was written — discard decided, the live `ccc-sync` block removed from `~/.config/mise/config.toml` (verified: czd exits 0, zero matches), the record in its task file — do not dispatch a lane for it. Entry: claim DOT-551 (this document is its handoff), fetch origin, then work the tasks in the order below. Every task already has measured evidence in its file; this document adds the pointers and the coordination rules the files do not carry.

# The six, with evidence pointers

## DOT-526 — ALREADY LANDED, do not dispatch

The ccc-sync drift was decided (discard; the copier-cat workflow is owned by that project) and the live-config block was removed by an apply after this handoff's draft was written. Its task record carries the decision and the verification. Listed here so the advertised count reconciles — the work cycle is the five below.

## DOT-428 — reap gate (mise queue tooling)

A branch carrying finished work was reaped: the first full implementation of the whisperx removal (agent/mise-remove-whisperx, commit 58442eb, suite green, PR body staged) was deleted after the 30-day unmerged window while the task board still read in-progress with passing tests (DOT-286 notes, 2026-11-09; window expired 2026-12-09). Nothing tied the branch to its open task. The ask: before a reap, cross-reference reap-eligible branches against open tasks and orchestration claims; refuse or demand explicit author override on a match. Constraint: reaping stays author-executed - the gate changes what tooling reports and refuses, never who decides.

## DOT-429 — lease supersession (upstream backlog-md-py)

DOT-280 Oct-30 lease (TTL 3600) blocked a fresh claim on 2026-12-15 until a manual release. doctor suggests `task renumber`, which the binary lacks (see DOT-473) - the same upstream surface. The fix belongs upstream per the build ladder; this task files and tracks.

## DOT-430 — MCP daemon

Every backlog-py MCP tool call failed with "Daemon forwarding failed" across the 2026-12-15/16 sessions while the CLI worked in the same repo. Diagnose the wiring (socket, process, config) or document CLI-first where MCP users will read it. A minor adjacent oddity: `roborev job show` deprecated shim answered 400 while the new form worked.

## DOT-470 — piper-tts footprint

Measured 2026-12-18: the managed mise config never declared piper-tts (pickaxe over config.toml returns nothing), and it is not installed on this machine. Two ffmpeg-consumer comments still name it (apps/mise/tasks/remove.yaml, apps/mise/defaults/main.yaml). Unrelated piper references in home/dotfiles/config/repos.yaml (the forks/piper-voices voices clone and a gists script name) are red herrings - do not fold them in. The whisperx precedent (DOT-280 via PRs #214/#221) is the removal template.

## DOT-473 — self-healing task ids

Two machines allocated the same task ids in one window (443/444, then 457/458/459 while the first was being resolved). The merge put duplicates into committed history, and the queue-integrity pre-commit hook became unpassable: prek evaluates pre-commit hooks against HEAD (the pre-hook index tree is saved - visible in the prek patch header - but hooks run against HEAD), so a HEAD-state violation cannot be committed out of. One documented --no-verify commit (8b0a1fdd) broke the deadlock after the collision fix landed (the batch renumbered the local side into the free 470+ band). Upstream asks: backlog-md-py `task renumber`, and prek hooks evaluating the saved index tree.

# Coordination rules this session bought (mostly codified in AGENTS.md - follow them regardless)

- One task, one branch, one worktree; branch names echo the task id.
- Push claim commits promptly; if you cannot, mark the claim push-pending in the task file.
- Coordinate before re-cutting a fix another session may have landed (PR #251 closed byte-identical after a parallel lane shipped the same content).
- One pre-push chain can take twenty minutes worst-case (the python matrix re-runs the suite across four interpreters on tree changes); never bound a push under that. Check the push exit code directly - a pipe masks it.
- roborev: answer every failing review with --job, close before push; the pre-push gate blocks the whole range otherwise.
- Queue id allocation races across machines: fetch before creating tasks; if a collision happens, renumber the local side into a free band and record the mapping (470+ band precedent).

# Worktree cleanup (standing instruction)

After each task: branch pushed, merged (or PR merged), main re-synced from origin - then remove that task worktree. Worktrees belonging to other sessions or open tasks stay until their own cycle completes. The repo carried ~50 worktrees at handoff; the goal is that a worktree outlives its landing by zero days going forward.
