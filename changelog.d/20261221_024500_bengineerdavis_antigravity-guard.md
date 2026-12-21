### Fixed

- The dotagents skills-migration guard now covers Google Antigravity's
  `~/.gemini/config` skills directory, introduced in `@sentry/dotagents` 3.5.0.
  A pre-existing `~/.gemini/config/skills` directory colliding with a declared
  skill now fails the guard instead of being waved through. The guard's
  stale agent-home list comment is corrected to match the 3.5.0 registry.
