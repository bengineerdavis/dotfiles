---
id: DOT-545
title: Triage Dependabot alerts and break them up by topic
status: To Do
created_date: 2027-01-01 17:25
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

GitHub reported 47 Dependabot vulnerabilities on the default branch (5 critical, 24 high, 17 moderate, 1 low) when branch backlog-DOT-529 pushed 2027-01-01; no record shows the alerts triaged, and the flagged dependencies span several owners.

Ship:

- a triage of every open Dependabot alert: dependency, severity, entry path (payload, CI workflow, Python tooling), and whether the vulnerable code is reachable in this repo's use
- a per-topic breakdown mapping every flagged dependency to its owning topic per docs/TOPICS.md, with none left unassigned
- a disposition per alert (fix now / upgrade-wait / wontfix with reason), with fix-now work queued as tasks and wontfix choices recorded as decisions

Constraints:

- fixes land in the owning topic per docs/TOPICS.md CRUD ownership; no ad hoc edits outside topic trees
- the triage and breakdown are durable in the repo (the task record or a doc), not only in the GitHub UI
- counts come from the live alerts API at triage time, not from the 2027-01-01 push banner

Directed by the author 2027-01-01: this task evaluates and breaks down by topic; fixes land as follow-up tasks.

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [ ] #1 Every open Dependabot alert has a triage row naming the dependency, severity, entry path, and reachability.
- [ ] #2 The triage row count equals the live open-alert count: gh api 'repos/bengineerdavis/dotfiles/dependabot/alerts?state=open' --paginate --jq 'length'.
- [ ] #3 Every flagged dependency maps to exactly one owning topic per docs/TOPICS.md, and the breakdown lists zero unassigned dependencies.
- [ ] #4 Every alert carries a disposition; every fix-now disposition has a queued backlog task (not merely a recorded decision), and every wontfix disposition has its recorded decision in backlog/decisions/.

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
