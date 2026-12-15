### Removed

- **`pipx:whisperx` is no longer requested by the managed mise toolset.** Its
  Python 3.14 toolchain cannot resolve torch 2.8 (no cp314 wheel), so every
  `mise upgrade` retried a reinstall that could not succeed and warned about
  it (DOT-280). Leftover installs on each machine are cleaned up by a later
  lifecycle change, not by this one.
