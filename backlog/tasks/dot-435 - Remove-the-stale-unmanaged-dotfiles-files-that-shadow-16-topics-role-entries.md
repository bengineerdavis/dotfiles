---
id: DOT-435
title: Remove the stale unmanaged ~/dotfiles files that shadow 16 topics' role entries
status: To Do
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
- [ ] #1 Each class of the 238 unmanaged files has a recorded verdict — delete as stale, or fold a local edit into source first — and the verdict is written down.
- [ ] #2 No deployed topic has a main.yml shadowing a source main.yaml: the 80 stale role files (at minimum the 48 shadows) are removed, verified by a scan of ~/dotfiles/apps.
- [ ] #3 The 16 affected topics still resolve after cleanup: --list-tasks on each shows the current role router tasks, not the old role body.
- [ ] #4 Either a check/cleanup path exists so stale deployed files cannot accumulate silently, or the task records why no guard is needed.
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
