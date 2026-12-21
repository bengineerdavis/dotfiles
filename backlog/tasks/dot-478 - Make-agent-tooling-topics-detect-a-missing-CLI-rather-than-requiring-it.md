---
id: DOT-478
title: Make agent-tooling topics detect a missing CLI rather than requiring it
status: To Do
created_date: 2026-12-21 02:27
references:
- https://github.com/bengineerdavis/dotfiles/pull/197
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: Agent-CLI topics configure tools that may not exist on a host, and an absent CLI can surface as an obscure failure or a red suite instead of "this host does not have the tool". Lifted from the branch-local DOT-402 in closed PR #197 (that branch ID collided with main's DOT-402 agentsview task).

Status on 2026-12-21: some of the original 2026-11-20 measurements were since mitigated — PR #202 made `apps/dotagents` client wiring skip an absent CLI (wired/declined/absent), and PR #205 runs the Claude profile fragment under bash so it no longer needs zsh. The policy question remains: each agent-CLI topic must state whether the CLI is required or optional, and an optional one must detect absence and name the fix.

Ship:

- Decide, per agent-CLI topic, whether the tool is a hard requirement of the topic or an optional integration; record the answer in the topic's README.
- Where it is optional, make the topic detect an absent CLI and say so plainly instead of failing obscurely — the same fail-closed-with-a-named-fix shape `require()` uses in `home/bin/llm-ctx`.
- Make dependent tests skip (or assert the documented absence) when the CLI is missing, so a host without it reports why rather than red.
- State plainly which topics own installing an agent CLI and which only configure one already present.

Constraints:

- Do not install an agent CLI as a side effect of a topic that only configures one; that is a scope decision for the author.
- A skip must name what is missing and how to install it; a silent skip is the defect this task removes.
- Keep the CI baseline honest: removing a failure from the baseline is only correct if the failure is genuinely gone, not merely skipped.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each agent-CLI topic states whether the CLI is required or optional
- [ ] #2 A host without the CLI gets a named, actionable message rather than an obscure failure
- [ ] #3 Dependent tests skip with a reason naming the missing tool, or pass legitimately
- [ ] #4 No topic installs an agent CLI that it previously only configured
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
