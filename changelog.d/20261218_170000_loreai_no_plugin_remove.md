### Changed

- **Removing LoreAI no longer runs `opencode plugin remove`.** The plugin's
  registration lives in the chezmoi-rendered `opencode.jsonc`, and that command
  edits the rendered file in place (measured opencode v2.5.1), which would make
  every later scoped apply refuse the file. The render drops the registration
  while LoreAI is absent; removal still deletes the downloaded package and
  restarts a stale opencode service. See decision-9.
