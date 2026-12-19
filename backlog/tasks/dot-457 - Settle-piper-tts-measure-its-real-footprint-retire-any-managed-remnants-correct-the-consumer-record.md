---
id: DOT-457
title: 'Settle piper-tts: measure its real footprint, retire any managed remnants,
  correct the consumer record'
status: To Do
created_date: 2026-12-18 17:00
labels:
- mise
- teardown
priority: medium
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Measured 2026-12-18: the managed mise config never declared piper-tts in reachable history - a pickaxe of piper over home/dotfiles/apps/mise/files/config.toml returns nothing, and mise ls shows no piper-tts installed on this machine. Yet two ffmpeg-consumer comments still name it (apps/mise/tasks/remove.yaml, apps/mise/defaults/main.yaml), a claim the repo record cannot substantiate. Unrelated piper references exist in home/dotfiles/config/repos.yaml (a personal gists install script and the forks/piper-voices voices clone) that an investigator must not confuse with the TTS tool.

Ship:

- The footprint record: every piper reference classified with its probe, and both machines installed-copy state recorded.
- The correction: the two consumer-list comments either drop piper-tts or cite the consumer that justifies keeping it.
- The disposition: managed remnants retired via the DOT-280 pattern if the investigation finds any; otherwise a documented no-op decision.

Constraints:

- DOT-280 precedent: no live uninstall outside the approved upgrade run; stub-proven tests with mutation trailers if tasks change; both-machine disposition recorded.
- The repos.yaml piper entries are out of scope unless the investigation ties them to the TTS tool.
- Do not repair a piper-tts incompatibility - drop rather than repair is the whisperx precedent, and the author decides.

Author directed 2026-12-18: queue the piper-tts removal, expecting a more complex removal because no topic or documentation exists for it. First filed as DOT-444 on this machine, renumbered after the id collided with a task the other machine pushed in the same window.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Every piper reference in the repo is classified with a cited probe (tool vs voices-repo vs script name), and installed-copy state is recorded for both machines - this machine measured, the Mac probed or marked unprobed.
- [ ] #2 The two ffmpeg consumer-list comments match the measured record: piper-tts dropped, or kept with a citation to the consumer that justifies it.
- [ ] #3 If managed remnants exist they are retired via the DOT-280 pattern with stub-proven tests carrying Mutation and Failing-test trailers; if none exist, the no-op decision is recorded in this task.
- [ ] #4 No live uninstall was performed outside an approved upgrade run.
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
