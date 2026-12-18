---
id: DOT-420
title: 'Create the apps/xcodes topic: pinned Xcode install, select, retained-version archives, rollback surface'
status: To Do
created_date: 2026-12-14 22:41
dependencies: []
labels:
  - feature
priority: high
updated_date: 2026-12-17 02:50
orchestration:
  status_key: inprogress
  lease_owner: ses_d8a2fc620ffe6LN3H1Ob9OsS6y
  lease_expires_at: '2026-12-15T02:46:58.258076Z'
  version: 1
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

Full Xcode on this machine is 26.4.1 in ~/Applications with no owner: Homebrew's minimum-version check found it stale (macOS 27.2 requires Xcode >= 27.0) and aborted the pkgconf upgrade, while the App Store cannot update a renamed copy and no topic manages Xcode. Ship:

- an apps/xcodes topic (tier runtime-manager, provides [xcode], requires [mise, homebrew] (homebrew added per review 206: prerequisites installs aria2 through brew; Darwin-only so the dual-OS caution does not apply), Darwin only) that installs the version pinned in xcodes_version vars, selects it with xcode-select -s (the topic's single become step), and retains two archives (previous + current pin's .xip)
- retained-version archives hold Apple's own signed .xip fetched with xcodes download --directory (xcodes_archive_dir var, default ~/Archives/xcode); rotation after a successful upgrade keeps the previous pin's .xip and deletes older ones (amended per review 189: two archives survive — the previous pin's and the current pin's); 26.4.1 .app adoption DESCOPED pending author ruling (notes below recommend (b): 26.4.1 stays an unmanaged convenience copy)
- rollback surface, opt-in on BOTH -e xcodes_rollback=retained and -e xcodes_rollback_pin=<old-pin>. Three paths (review 207): select-only when the target is already installed (no archive fetch, no Apple contact — the common case, since superseded .apps are kept), install --path from the retained .xip (no auth), fresh download from Apple when no archive exists (2FA applies). The pin has its own var (reviews 194/195/196): xcodes_version always resolves from defaults, so its presence is not intent — passing only xcodes_rollback would install the DEFAULT pin
- install runs xcodes with --no-superuser and the saved keychain login (XCODES\_\* env vars only for different creds); when login or 2FA needs a human the topic prints the exact command and stops — human-only-step pattern (measured 2026-12-14: background xcodes install fails the 2FA prompt twice with no TTY, then exits)
- the aqua:XcodesOrg/xcodes entry pinned in apps/mise files/config.toml [tools]

Constraints:

- one concern per layer: ~/bin/archive and ~/bin/extract stay untouched (extract has no .xip support; archive prune is count-based — cite it as precedent for DOT-421)
- mise config.toml is a hot file: claim the covering orchestration lease before editing, and capture machine-side drift deliberately before applying over it
- until DOT-346 lands the run order means the homebrew upgrade can fail before this topic's upgrade runs; document running this topic's upgrade before the homebrew upgrade in the topic README
- no DEVELOPER_DIR in zsh: one source of truth for the selected toolchain
- deployed-tree change: PR

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [ ] #1 Topic applies idempotently on this machine: a second run changes nothing (on a CLT-selected machine the select is skipped with a loud report instead — amended per review 195 finding 3)
- [ ] #2 Machine fix recorded: Xcode 27.0 installed via xcodes, xcode-select points at it, brew config sees it, and the apps/homebrew upgrade task runs green
- [ ] #3 Tests at the four agreed seams were seen to fail before they passed. Evidence form (amended per review 193 finding 3): scaffold seams (metadata, lifecycle routing) proven against the topic's absence (FileNotFoundError red runs recorded per commit); behavior seams (upgrade decisions, rollback choice) proven by fault injection through the fake's rc/state overrides
- [ ] #4 Upgrade path proven by simulation against a fake xcodes: the previous pin's and the current pin's .xip both survive (exactly two), older archives are deleted, and the retained surface is reported loudly either way (amended per reviews 187/190)
- [ ] #5 Mise config.toml carries the pinned aqua:XcodesOrg/xcodes entry and survives both mise phase orders (DOT-320 note)

<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->

Decisions 2026-12-14 (author-approved): topic owns xcode-select; version pinned in topic vars; upgrade archives old version removing the previous archive first (exactly one retained version); rollback interactive; .xip archive pattern per review-best-practices search (Gaige's xcodes+Ansible farm validates it; nobody ships the full lifecycle). 2FA is human-only — measured live.
Bookmark 2026-12-14, session paused before topic authoring. Auth research (review-best-practices): no established setup automates Apple 2FA — all reduce it to once-per-machine or once-per-download. xcodes keychain persistence (measured live: saved login authenticated; only the 2FA prompt needs a human); Gaige's farm caches installers with xcodes download --directory then installs non-interactively from the cached .xip via --path — the retained-.xip archive IS that cache, so rollback reinstalls need no auth; macstadium requires a pre-downloaded .xip plus a UI session; mas/App Store setups sign in once in the app then mas upgrade runs unattended but cannot pin versions; fastlane spaceship session (--use-fastlane-auth, FASTLANE_SESSION) is closest to headless but needs periodic interactive refresh. Conclusion: the print-command-and-stop fallback matches practitioner practice; manual cost is one 2FA code per version bump, not per run. aria2: NOT mise-manageable (verified 2026-12-14: mise registry has no entry, aqua-registry.yaml has no aria2 package, aria2 GitHub ships source tarballs only so the github: backend has no binaries). If the 3-5x download speedup is wanted it lands as a homebrew formula guarded in this topic's prerequisites (system-dep pattern for no-mise-backend tools) — decide at implementation; URLSession fallback works meanwhile. Claim note: orchestration claim needs --expected-version 0; DOT-420 was created with --dep DOT-320 and shows blocked_by_dependencies — author to rule whether the edge stays.
Author ruling 2026-12-14: aria2 becomes a default dependency of this topic, installed through each OS's native package manager (homebrew on macOS, apt on Debian/Ubuntu) — not mise (verified not mise-manageable). It belongs in the topic's prerequisites task file with OS guards, per the cross-platform pattern; xcodes falls back to URLSession if it is ever absent.
Author directive 2026-12-14: translate Gaige's xcodes+Ansible approach into this topic format (download --directory cache -> install --path non-interactively) and extend the topic to capture 2FA/SMS codes as they arrive and feed them into the process, with the author still typing the code when required. Design question to settle in implementation: whether human-in-the-loop code capture is an apps/xcodes-local mechanism or a general topic-format capability (extend the format where the benefit is general).
Roborev review 186 (2026-12-14, verdict fail, 3 high) — all fixed in 5b94c7ff: rollback wired into the router (tags [rollback, never]); retention learned from a state file instead of requiring xcodes_previous_version; selected-pin removal refusal; harness deduped to conftest; loud fail on empty .xip glob; select tagged [install, upgrade, provision]; rollback fallback + both-vars decline message; README. OPEN DECISION for the author (review finding 3, descoped): the task text promised the 26.4.1 .app install is adopted as the one-time retained version on first run. The rollback surface reads .xip archives only and cannot restore a .app. Either (a) implement .app adoption + .app-aware rollback in a follow-up, or (b) rule the promise descoped — 26.4.1 stays as an unmanaged convenience copy and the retained version is the 27.0 .xip already in ~/Archives/xcode. Recommend (b): the .xip is the faithful rollback artifact (signed, installable via xcodes install --path) while a .app restore has no clean mechanism.
Review 187 (2026-12-14, verdict fail, 1 high) — all fixed: rotation now keeps BOTH the previous and current pin's .xip with the delete gated on the retained archive being found (two-consecutive-upgrades test added); select gated on selected-vs-pin so the 2FA-recovery re-run reconciles selection (test added); state file records the full triple with archive globs derived as pin-prefix; README run-order uses the -K playbook form inline; removal selected-check uses the boundary match with a behavior test; aria2 ruling annotated (Darwin-only topic, homebrew is the only leg).
aria2 ruling annotation (review 187 finding 6): the ruling text names apt for Linux, but topic.yml is Darwin-only — the apt leg is unreachable by design. If the topic ever ships Linux support, add the apt task then.
Review 189 (2026-12-14, verdict fail, 1 high 3 medium 3 low) — fixed: removal guard rewritten as parsed-pin comparison with behavior tests (the regex_search guard matched no real path — failed open; the clause-text test asserted shape while the guard was dead, now three behavior tests); stale one-archive comments updated to the two-archive contract; pin semantics stated honestly (a pin names a minor line — a 27.0 pin is satisfied by 27.0.1, a within-minor bump needs the pin moved); README .app lifecycle documented (no auto-prune; ~12-15 GB each). Finding 4 (Selected-marker parse) superseded by a870c190 — verified in-branch. FOLLOW-UP noted (finding 6): update.sh passes -K on Linux only and run-role.sh never does, so the macOS fleet-upgrade path stops at the select step until DOT-345 or a -K-on-macOS change — README documents the workaround, the next fleet-upgrade session should treat it as known, not new.
Review 191 (2026-12-15, verdict fail, 1 high 1 medium 4 low) — all addressed in the final commit: --tags install fixed by adding 'install' to the upgrade import's tags (the probe/parse/download/install/select path runs once under install AND provision); README state-file bullet corrected to the pin form; duplicate task name renamed; stale upgrade-test docstring updated to two archives; CHANGELOG.md added carrying the known-issue-class findings; flag surface of the pinned 2.1.0 binary probed live and recorded — install: --path/--no-superuser confirmed in help text; select/installed/download: --directory confirmed in usage lines. Review-190's double-fire concern is preserved: one import carries both tags, so provision and install each fire once.
Review 192 (2026-12-15, verdict fail, 0 high 4 medium 3 low) — all addressed: README title + phase table updated to the two-archive wording; the 2FA-capture directive ruled (b) — capture declined, print-command-and-stop is the contract, citing the measured no-TTY evidence; remove.yaml relent path reports the state file and the retained .xip names+sizes, and the state file's deliberate retention is documented as the contract's exception in README + task record; --directory on install/uninstall VERIFIED against the pinned 2.1.0 binary (xcodes help install shows --directory twice, uninstall usage confirms it — probe recorded here); playbook usage comment lists rollback with its required extra vars; tagged-execution test added asserting exactly one probe and one select under --tags install; the install fallback message gains the partial-.xip remedy line.
Review 196 (2026-12-15, verdict fail, 1 high 2 medium 3 low) — all fixed in the final commit: (1) HIGH contract-spelling: all four operator surfaces (README rollback row, playbook usage, main.yaml invocation comment, task Ship bullet) updated to -e xcodes_rollback_pin=<old-pin>, matching the enforced sentinel (no xcodes_version fallback — that reintroduces the default-pin hazard); (2) selection-switch report now fires only when the select actually ran and succeeded (rc==0), never on the CLT-skip path; (3) never-delete scope stated in the README retained-version section (previous pin's .xip + current pin's .xip + state file never deleted; rotation deletes only neither-glob matches, only after the retained archive was found), cross-referencing decision-8; (4) the seam-2 relent test's swap narrowed to the uninstall task only (swapping the xcode-select probe aborted the play before the guard, proving nothing) and the remove harness fakes xcode-select + PATH so outcomes no longer depend on the live machine's selection; (5) README intro + upgrade row updated to two-archive wording; (6) README run-order states the serialized-runs assumption.
Review 204 (2026-12-15, verdict fail, 0 high 1 medium 2 low) — all fixed: README run-role spellings corrected to the deployed bare name (verified: ~/dotfiles/run-role.sh exists, executable_run-role.sh does not — chezmoi strips the executable\_ prefix); vars/main.yaml comment and Ship bullet updated to the two-archive contract; upgrade module docstring and test renamed so prose, name, and assertion all state two archives.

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
event_id: run-c8e1356b080f4488866f17b2a4ec7092
type: claim_task
actor: ses_d8a2fc620ffe6LN3H1Ob9OsS6y
timestamp: '2026-12-15T01:46:58.258135Z'
result: succeeded
task_id: DOT-420
from_status: todo
to_status: inprogress
metadata:
  lease_ttl_seconds: '3600'
```

author-approved session: author the apps/xcodes topic

<!-- RUN_HISTORY_ENTRY:END -->

<!-- SECTION:RUN_HISTORY:END -->
