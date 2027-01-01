# Docker

Owns Docker Engine and the Compose plugin on Debian-family machines,
installed from Docker's official apt repository. On macOS `docker` comes
from the rancher-desktop topic instead — this topic is Debian-only
(`topic_os: [Debian]`).

| Concern                                         | Owner                                 |
| ----------------------------------------------- | ------------------------------------- |
| docker-ce stack + compose plugin (apt)          | this topic, `tasks/install.yaml`      |
| Docker's apt source and signing key             | this topic, `tasks/install.yaml`      |
| Package upgrades                                | the system package-manager topics     |
| `/var/lib/docker` (images, containers, volumes) | user data — teardown never touches it |

## The apt repository

The repo is a deb822 source at `/etc/apt/sources.list.d/docker.sources`
with a topic-owned keyring at `/etc/apt/keyrings/docker.gpg`, dearmoured
from the armoured download and forced to mode 0644 so apt's unprivileged
reader can open it. A pre-existing one-line `docker.list` is retired on
install so apt never sees the repo configured twice.

The `deb822_repository` module needs the Python `debian` library. On a
real run the task installs it on demand (`install_python_debian: true`).
In check mode on a host without the library the module fails immediately
and its message names the fix — that fail-loud contract is deliberate;
check mode does not simulate the would-be operation (DOT-529).

## Removal

`--tags remove` uninstalls the packages, then drops the managed source,
the legacy one-line file, and both key files. The source removal is plain
`ansible.builtin.file` work — offline and dependency-free, so a broken or
unreachable repository never blocks its own removal. `/etc/apt/keyrings`
stays: it is shared with other topics (mise).
