---
id: DOT-438
title: Remove the stale unmanaged ~/dotfiles files that shadow 16 topics' role entries
status: Done
created_date: 2026-12-17 05:35
labels:
- ansible
- tooling
priority: medium
updated_date: 2026-12-17 05:36
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Measured 2026-12-17 after applying PR #211: the deployed `~/dotfiles` holds **238 unmanaged files** (deployed file count minus `chezmoi managed ~/dotfiles`). 169 are under `apps/`, 35 under `docs/`, 21 under `template_dir/`, the rest run logs and old top-level scripts.

Of those, **80 are stale `main.yml` role files** — 16 topics × `tasks/`, `defaults/`, `vars/`, `handlers/`, `meta/`. Ansible resolves `main.yml` before `main.yaml`, so the stale files **shadow the source role entry for 16 topics**, and those topics run old pre-roles code on this machine:

    anki, cursor, eza, firefox, fzf, ghostty, gnu-tools, homebrew,
    meld, mise, ollama, starship, trash-cli, visual-studio-code,
    zim, zoxide

Confirmed with `--list-tasks` on `apps/starship/playbook.yaml` (shows the old tasks, not the current role router) and by diffing the two files.

**No topic is missing.** Source and deployed app sets are identical (41 each); every source topic's `playbook.yaml`, `topic.yml` and `tasks/main.yaml` exists deployed. This is stale files inside topics, not absent topics.

One consequence of the flip (DOT-339): the only remaining bare top-level fact in the deployed tree is in the stale `apps/starship/tasks/main.yml:117` (`ansible_date_time.iso8601`), gated on `ansible_facts['system'] == "Darwin"` — harmless on this Linux box, fatal for a macOS run through that stale role.

Ship:

- An audit verdict per class of unmanaged file: delete as stale, or fold a local edit into the source before discarding.
- Removal of the 80 stale `main.yml` role files (at minimum the 48 that shadow `main.yaml`), so the 16 topics execute the current role code.
- A check or cleanup path so this cannot silently accumulate again, or a recorded decision that no guard is needed.

Constraints:

- Do not delete silently. AGENTS.md § Applying: a target that differs from source is a judgement call — inspect `czd` and either fold the edit into source or discard it deliberately.
- `chezmoi apply` does not remove unmanaged files; cleanup is explicit.
- Confirm the 16 topics still run after deletion (a `--list-tasks` walk over each role is enough to prove resolution).
- Other sessions were mid-edit in the shared checkout when the count was taken, so re-measure `chezmoi managed ~/dotfiles` before deleting.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Each class of the 238 unmanaged files has a recorded verdict — delete as stale, or fold a local edit into source first — and the verdict is written down.
- [x] #2 No deployed topic has a main.yml shadowing a source main.yaml: the 80 stale role files (at minimum the 48 shadows) are removed, verified by a scan of ~/dotfiles/apps.
- [x] #3 The 16 affected topics still resolve after cleanup: --list-tasks on each shows the current role router tasks, not the old role body.
- [x] #4 Either a check/cleanup path exists so stale deployed files cannot accumulate silently, or the task records why no guard is needed.
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->
Cleaned 2026-12-28/29 on bdavis@pop-os. All 238 unmanaged files in ~/dotfiles
moved to trash via `trash-put` (manifest: ~/.cache/tmp/opencode/dot438-removed.txt);
83 empty directories they left removed with `find -depth -empty -delete`.

Verdict per class (all stale pre-roles / pre-payload-move copies; no local
edit worth folding — the few recent mtimes were logs and old copies, and the
relevant content lives in the repo source or docs):

- apps/ 169 files: 80 stale role main.yml (tasks/defaults/vars/handlers/meta
  across 16 topics; 48 shadowing a source main.yaml), plus old tasks.yaml
  copies, old zsh fragments (alias/completion/env/fpath/init/path/prompt.zsh),
  vscode manual export/import and vs_extensions/settings copies, deb-get
  old tests, backlog old templates, loreai/files/opencode/lore-plugin.jsonc
  (superseded in CHANGELOG), apt/main.yaml and docker/main.yaml old routers.
- docs/ 35: pre-relocation copies of docs/ and docs/research (all in repo).
- template_dir/ 21: scaffold retired to the topical repo (commit 4ecc595bf).
- top level 12: .lore.md, .profile, .zprofile, .zshrc, AGENTS.md copies,
  run-1/2/3.log, run-role.yaml, init-config.sh, pull-models.sh,
  topic_module_formatter.py — all superseded or logs.
- zsh/install.sh 1: old fragment.

Verification: `python3 scripts/check-deployed-drift.py` → unmanaged 0,
shadows 0. `ansible-playbook --list-tasks` on all 16 formerly-shadowed topics
with ANSIBLE_ROLES_PATH=/home/bdavis/dotfiles: rc=0 for every one and none
shows the old "Set home path" role body (current role router tasks instead).

Guard for AC #4: scripts/check-deployed-drift.py (PR #222) is the read-only
report of unmanaged files and .yml shadows, linked from docs/WORKTREES.md;
no automated deletion is added deliberately — cleanup is a judgement call
(AGENTS § Applying).

<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Removed 238 stale unmanaged files (80 role main.yml, 48 shadowing source main.yaml for 16 topics) and 83 empty dirs from ~/dotfiles via trash-put; check-deployed-drift.py reports 0 unmanaged/0 shadows; all 16 topics --list-tasks rc=0 with current role router tasks.
<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done
<!-- DOD:BEGIN -->
<!-- DOD:END -->
