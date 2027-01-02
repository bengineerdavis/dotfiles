# docker — changelog

This topic's own history. See `docs/TOPICS.md` § "Per-topic changelog and local
edge cases". Section names follow antsibull-changelog.

## Unreleased

### bugfixes

- 2026-11-02: install no longer asks apt for Ubuntu's `docker.io` +
  `docker-compose-v2`. That stack is mutually exclusive with the docker-ce
  stack this topic manages: `docker.io` depends on Ubuntu's `containerd`,
  which conflicts with Docker's `containerd.io`, and `docker.io` itself
  conflicts with `docker-ce` — on a host already running the official
  packages apt died with "E: Error, pkgProblemResolver::Resolve generated
  breaks" (seen 2026-11-01). `docker-compose-v2` also ships the same plugin
  file as `docker-compose-plugin`, so those two can never coexist either.
  install.yaml now adds Docker's official repo and installs the CE stack
  (docker-ce, docker-ce-cli, containerd.io, docker-buildx-plugin,
  docker-compose-plugin, docker-ce-rootless-extras).
- 2026-12-30: the repository teardown no longer invokes the
  `deb822_repository` module. The module needs the Python `debian` library
  and would install it on demand — an apt operation that can fail — so a
  broken or unreachable repository could block its own removal. remove.yaml
  now drops `/etc/apt/sources.list.d/docker.sources` with plain
  `ansible.builtin.file`, offline and dependency-free (the git topic's
  teardown doctrine, roborev job 1740).

### minor_changes

- 2027-01-01: the apt repository block (key fetch, dearmour, source add,
  and the whole teardown) migrated onto the shared `roles/deb822_repo`
  macro (DOT-509). The paths are unchanged — `docker.sources`,
  `docker.list`, `docker.gpg`, `docker.asc` — and the behaviour matches the
  hand-written block it replaced, with one deliberate tightening: the
  distribution guard is now the positive allow-list the macro requires
  (`Debian`, `Ubuntu`, `Pop!_OS`), so Linux Mint — which the vars comment
  always declared out of scope, but which the old `os_family` gate let
  through — is now declined explicitly. Teardown additionally sweeps the
  dearmour's `.gpg.tmp` residue, which the hand-written block never did.
- 2026-11-02: the topic owns its whole apt story — repo (deb822
  `/etc/apt/sources.list.d/docker.sources`), signing key
  (`/etc/apt/keyrings/docker.asc`), and packages — instead of assuming the
  repo was configured by hand. A pre-existing one-line
  `/etc/apt/sources.list.d/docker.list` is retired on install so the repo is
  not configured twice. remove.yaml mirrors all of it (packages → repo →
  keyring).
- 2026-11-02: the apt topic's `apt_keyrings` now also covers
  `download.docker.com`, so a rotated Docker signing key is repaired before
  the cache refresh instead of failing it (see apps/apt/CHANGELOG.md).
- 2026-11-02: new tunable `docker_apt_lock_timeout` (default 300s) for the
  same PackageKit lists-lock race apps/apt raised its own timeout for on
  2026-09-20.
- 2026-11-03: `docker_apt_distro` defaults to the Debian path; only the
  recognized Ubuntu family (`docker_ubuntu_family`) opts into the /ubuntu/
  repo. Docker publishes per-distro suites (the /debian/ repo has no jammy),
  so the path must follow the base distro — the docker-ce packages
  themselves are identical and portable either way. Repo-wide standing
  policy recorded the same day (see policy/personal.yaml § packaging): snap
  banned, portability across the Linux/Unix family required, Debian-proper
  mechanisms the default.
- 2026-12-30: the repository task sets `install_python_debian: true`. The
  module's parser needs the Python `debian` library; without the flag the
  install fails on a minimal host before the source exists (the gap
  apps/git measured, roborev job 1679). Parity with the git topic's
  reference implementation (DOT-529).

### known_issues

- Pop!\_OS reports the Ubuntu codename as `ansible_distribution_release`
  (`jammy` on 22.04) and this topic relies on that: Docker publishes no pop
  repo, so the Ubuntu suite is used directly — matching Docker's own install
  docs for Pop!\_OS. Linux Mint would report a Mint codename and is out of
  scope.
