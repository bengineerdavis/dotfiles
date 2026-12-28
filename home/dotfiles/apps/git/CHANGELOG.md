# Git — changelog

## 2026-12-27

### release_summary

Manage the git-core PPA on Ubuntu-family machines: a signed deb822 source
with a topic-owned keyring, a one-shot adoption move, and paired teardown.

### minor_changes

- Add the git-core PPA on distributions whose release codename is an Ubuntu
  suite (positive allow-list: Ubuntu, Pop!_OS — the docker_ubuntu_family
  values). Debian proper keeps the distro git; derivatives with non-Ubuntu
  codenames are declined.
- Keyring at `/etc/apt/keyrings/git-core-ppa-<fingerprint>.gpg` referenced via
  Signed-By,
  with the armoured-download/dearmour/0644 pattern apps/docker established.
  Mechanism decided 2026-12-27: deb822 over the deprecated
  add-apt-repository/apt-key route (apt-key(8) deprecation; teardown must
  remove repo AND key per managers.yaml).
- Retire the manual add-apt-repository era's one-line source and shared
  trust-store key files only after the managed source is added and the apt
  cache refresh succeeds — a window with no git source must not exist for a
  fleet prerequisite.
- One-shot adoption: while installed git differs from the PPA candidate, an
  upgrade-only move (`only_upgrade: true`) runs; after success it self-skips
  and upgrades stay with the apt system role. Derived from `apt-cache
  policy`, no stored state — a failed first attempt retries next run.
- Teardown drops the managed source, the keyring, and legacy leftovers on
  every `--tags remove`; package removal keeps its opt-in and
  dependency-index gates unchanged.

### known_issues

- The adoption move's live direction is exercised by real provisioning; the
  unit tests prove the guard directions hermetically with module markers.


## 2026-11-12

### release_summary

Create a cross-platform Git topic and transfer Git package ownership from the
Homebrew and apt core prerequisite lists.

### minor_changes

- Provide Git during fleet prerequisites with OS-specific Homebrew and apt
  tasks. System package-manager roles retain package upgrades.
- Keep global Git settings, local-tool excludes, and a comment-only
  commit-message template in chezmoi.
- Guard package teardown behind explicit opt-in and a complete dependency
  index; shared or unproven removal leaves Git installed.

### known_issues

- `topical new` expects the legacy `dotfiles/` layout by default. This topic
  was scaffolded with explicit `--repo <checkout>/home --into
  <checkout>/home/dotfiles` paths. Its emitted manager blocks also required
  Darwin-only Homebrew and Debian-only apt guards.
- The global `~/.git-template` directory is not captured here. `DOT-316` owns
  its machine-state hook validation.
