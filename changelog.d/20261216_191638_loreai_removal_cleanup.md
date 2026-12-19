### Fixed

- **Disabling LoreAI now removes its OpenCode integration artifacts.**
  Teardown removes the plugin registration and the package cache, deletes an
  empty legacy `opencode.json`, restarts a running OpenCode service that
  still reports the plugin, and prints the preserved Lore data with a
  `rm -rf` purge command. Real `opencode plugin remove` failures now surface
  instead of being swallowed.
