---
id: DOT-544
title: 'Triage apps/apt cache-update failure: audiobookshelf PPA release-info change'
status: To Do
created_date: 2027-01-01 16:56
labels:
  - ready-for-agent
references:
  - home/dotfiles/apps/apt/tasks/upgrade.yaml
orchestration:
  status_key: inprogress
  lease_owner: opencode-ses_d2dd25b57ffeS1aBZ6aMzWDI3R-pop-os
  lease_expires_at: '2027-01-01T20:59:17.499038Z'
  version: 1
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

Why: The apt topic's cache-update task (home/dotfiles/apps/apt/tasks/upgrade.yaml:49, ansible.builtin.apt update_cache: true) failed after 5 retries on the run the maintainer reported 2027-01-01. apt blocked the refresh because the audiobookshelf PPA changed its release info — apt-secure(8) requires explicit acceptance — alongside non-fatal i386-skip warnings for deb.gierens.de and Azul Zulu.

apt's lines from the failed run:

```
E: Repository 'https://advplyr.github.io/audiobookshelf-ppa ./ InRelease' changed its 'Origin' value from '' to 'Audiobookshelf'
E: Repository 'https://advplyr.github.io/audiobookshelf-ppa ./ InRelease' changed its 'Label' value from '' to 'Audiobookshelf'
W: Repository 'https://advplyr.github.io/audiobookshelf-ppa ./ InRelease' changed its 'Suite' value from '' to 'stable'
W: Repository 'https://advplyr.github.io/audiobookshelf-ppa ./ InRelease' changed its 'Codename' value from '' to 'stable'
W: This must be accepted explicitly before updates for this repository can be applied. See apt-secure(8) manpage for details.
W: Skipping acquire of configured file 'main/binary-i386/Packages' as repository 'http://deb.gierens.de stable InRelease' doesn't support architecture 'i386'
W: Skipping acquire of configured file 'main/binary-i386/Packages' as repository 'https://repos.azul.com/zulu/deb stable InRelease' doesn't support architecture 'i386'
```

Ship:

- A triage classification recorded in this task's Implementation Notes: every E:/W: line above marked fatal or non-fatal, the single blocking cause named, with an apt-secure(8) or apt-docs citation
- A recommended fix: the exact mechanism (apt module option, one-shot release-info acceptance, or source-entry change), the file:line it touches, its blast radius, and whether the report-only source audit (upgrade.yaml:20, files/apt_source_audit.py) should catch release-info changes going forward
- Follow-up task(s) on the board covering the chosen fix, each with its own done condition

Constraints:

- Investigation only: no edits to apt sources, keyrings, or home/dotfiles/apps/apt, and no release-info acceptance on the host; fixes land via the follow-up task(s)
- One task, one branch, one worktree through worktrunk (decision-12): the claiming session's first act is wt switch --create <branch>; after merge, wt remove
- Verify-then-claim: every claim about apt, the apt module, or apt_source_audit.py cites its probe — the man page, the module docs for the installed ansible-core, the script source, or a measured run
- Read spec.md and docs/TOPICS.md before proposing changes to the topic

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [ ] #1 Implementation Notes classifies every E:/W: line from the failed run as fatal or non-fatal and names the single blocking cause, citing apt-secure(8) or the apt docs
- [ ] #2 The recommendation states the exact change (file:line and args), its blast radius, and whether the source audit should catch release-info changes, with a probe citation for each apt/module behavior claim
- [ ] #3 backlog-py task list --plain shows the follow-up fix task(s) created from this triage, each with its own done condition

<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->

Claimed 2027-01-01T19:59:17Z by opencode session ses_d2dd25b57ffeS1aBZ6aMzWDI3R
(actor opencode-ses_d2dd25b57ffeS1aBZ6aMzWDI3R-pop-os) on pop-os. Agents cannot
push main, so this claim commit is PUSH-PENDING: it exists only on pop-os local
main until the author pushes. Work runs through worktrunk per decision-12;
machine budget raised to 3 writers by the author for this session.

<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done

<!-- DOD:BEGIN -->

<!-- DOD:END -->

## Run History

<!-- SECTION:RUN_HISTORY:BEGIN -->

<!-- RUN_HISTORY_ENTRY:BEGIN -->

```yaml
event_id: run-d8d50b3cfaf64318986974f088bb6353
type: claim_task
actor: opencode-ses_d2dd25b57ffeS1aBZ6aMzWDI3R-pop-os
timestamp: '2027-01-01T19:59:17.499113Z'
result: succeeded
task_id: DOT-544
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '3600'
```

Author-directed apt PPA release-info triage; budget bumped to 3 for this session

<!-- RUN_HISTORY_ENTRY:END -->

<!-- SECTION:RUN_HISTORY:END -->
