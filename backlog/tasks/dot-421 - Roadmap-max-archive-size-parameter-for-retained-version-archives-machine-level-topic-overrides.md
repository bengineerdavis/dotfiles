---
id: DOT-421
title: 'Roadmap: max_archive_size parameter for retained-version archives (machine-level, topic overrides)'
status: To Do
created_date: 2026-12-14 22:41
labels:
  - feature
priority: low
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

DOT-420 retains one rollback copy of the previous Xcode as Apple's signed .xip. Some retained versions may be too large to keep on a small disk. Ship:

- a machine-level parameter (topic-level overrides machine) that caps the size of a retained-version archive
- when the archive exceeds the cap, archiving is skipped; both outcomes (archived, skipped) are reported loudly
- precedent: ~/bin/archive already implements the count-based version of this idea (MAX_ARCHIVES, default 5)

Constraints:

- recorded for the roadmap, not implemented in DOT-420
- naming to settle at implementation: size cap vs count cap (DOT-421 is a size cap; the ~/bin precedent is a count cap)

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->

Author ruling 2026-12-14: separate roadmap task; machine- or topic-level (topic overrides machine); skip when too large; both paths noisy.

<!-- SECTION:IMPLEMENTATION_NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

<!-- SECTION:FINAL_SUMMARY:END -->

## Definition of Done

<!-- DOD:BEGIN -->

<!-- DOD:END -->
