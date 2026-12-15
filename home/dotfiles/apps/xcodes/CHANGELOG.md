# apps/xcodes changelog

## 2026-12-14 — topic created (DOT-420)

The topic that exists because Homebrew's toolchain check failed on a stale
Xcode 26.4.1 while macOS 27.2 required >= 27.0, and nothing on the machine
owned full Xcode's lifecycle.

Known-issue-class findings measured live during the build; they travel with
the topic so they are never re-derived or re-broken silently:

- **Apple's 2FA step is human-only under Ansible.** `xcodes install` and
  `xcodes download` prompt for a 6-digit code that needs a TTY; under
  Ansible's non-TTY the prompt reads empty input twice, then fails
  (measured 2026-12-14, background run). The topic prints the exact human
  command and stops — see README § The human-only 2FA step.
- **`xcodes installed` shows NO (Selected) marker under a non-TTY.**
  Selection must be read from `xcode-select -p` (measured 2026-12-15: the
  marker-based parse yielded '' and the select task fired every run).
- **Regex backreferences degrade to literal '\\1' in YAML folded scalars.**
  Three escaping forms all failed in topic tasks while working in flat
  probes (measured 2026-12-15). Parse with split; put multi-step
  derivations in their own set_fact tasks — a set_fact mapping cannot
  reference a sibling defined in the same mapping.
- **Apple's mover refuses same-name .xip collisions.** The download skips
  when the archive dir already holds the version's .xip (measured
  2026-12-14: the second 27.0 run died on "same name already exists").
- **Pin semantics: a pin names a minor line.** A 27.0 pin is satisfied by
  an installed 27.0.1 (prefix match with a dot boundary); a within-minor
  bump needs the pin moved to take effect.
- **Retention keeps two archives** (reviews 187/190): the previous pin's
  .xip is this cycle's rollback surface, the current pin's is next cycle's;
  the delete is gated on the retained archive being found — a lookup miss
  can never delete.
- **aria2 is not mise-manageable** (verified 2026-12-14: no mise registry
  entry, no aqua package, source-only GitHub releases) — it arrives via
  homebrew in prerequisites; xcodes falls back to URLSession without it.
