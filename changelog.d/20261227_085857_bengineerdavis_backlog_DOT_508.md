### Added

- The git topic now manages the git-core PPA on Ubuntu-family machines
  (Ubuntu, Pop!_OS): a signed deb822 source with a topic-owned keyring at
  `/etc/apt/keyrings/`, one-shot adoption that moves an installed distro git
  to the PPA candidate once (a failed attempt retries next run), and paired
  teardown. The manual `add-apt-repository` era's source and key files are
  retired once the managed source works. Debian proper keeps the distro git;
  Debian-family derivatives with non-Ubuntu codenames (e.g. Linux Mint) are
  declined, because the PPA serves no such suite.
