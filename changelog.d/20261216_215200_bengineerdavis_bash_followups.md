### Fixed

- The sudo-guard tests run under bash instead of skipping on hosts without
  zsh, restoring CI coverage. The Claude profile fragment drops `typeset -g`
  so it works under macOS's Bash 3.2, and the docs no longer call the bash
  standard interim.
