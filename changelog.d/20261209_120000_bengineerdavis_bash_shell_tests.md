### Fixed

- The Claude credential tests run their real-shell fragment under bash. The
  fragment declares `shellcheck shell=bash` and uses no zsh-only construct, so
  the previous harness — which required a zsh binary on PATH — failed on hosts
  that have none. CI no longer installs zsh; shell scripts in this repository
  are bash.
