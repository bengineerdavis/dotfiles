### Changed

- CI runs on `main` are no longer cancelled by queue commits, a macOS job runs
  the Claude profile and sudo-guard tests under stock Bash 3.2, and the
  baseline gate fails on new skipped tests beyond its recorded per-file list.
