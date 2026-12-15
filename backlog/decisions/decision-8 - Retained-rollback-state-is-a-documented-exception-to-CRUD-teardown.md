---
id: decision-8
title: Retained rollback state is a documented exception to CRUD teardown
date: 2026-12-15 19:36
status: accepted
---

## Context

apps/xcodes (DOT-420) deliberately does not tear down two pieces of state it creates: the previous-version state file (`~/.local/state/xcodes/previous-version`) and the retained `.xip` archives. The state file self-heals on the next install; the archives ARE the rollback surface — deleting them in remove would defeat the retention contract.

## Decision

docs/TOPICS.md's CRUD-ownership doctrine (any state a topic creates MUST have a matching teardown) admits this documented exception: remove reports what it leaves behind loudly, and the README documents the disposition.

## Consequences

Topic authors may retain state with a matching loud report and README documentation; silent retention remains a defect. TOPICS.md may cite this decision when the doctrine text is next amended.
