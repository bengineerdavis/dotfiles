### Fixed

- **CI no longer fails on galaxy outages.** The collection install CI uses
  (`ansible-galaxy collection install -r requirements.yml`) resolved from
  galaxy.ansible.com, so its 503 outage on 2026-12-27 failed every Tests
  run — including runs of changes unrelated to Ansible (observed twice on
  PR #252's head). The pinned collections now install from their GitHub
  tags (`type: git`, versions unchanged, command unchanged), and
  `community.docker`'s dependency is pinned explicitly so no resolve ever
  falls through to the galaxy API. Local installs behave identically.
