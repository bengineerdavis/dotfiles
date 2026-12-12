### Added

- Per-machine topic enablement. `run-role.sh <topic> remove` records the
  topic disabled, `install`/`enable` record it enabled, and the parent
  playbook skips a disabled topic. State is machine-local under
  `~/.local/state/dotfiles/topics.json`; the opencode template gates a
  topic's injected runtime config on the same file.
