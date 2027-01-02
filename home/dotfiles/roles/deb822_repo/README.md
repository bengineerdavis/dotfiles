# `roles/deb822_repo` — the shared deb822 third-party-repo macro

One task file that adds or tears down a third-party apt repository
(deb822 source + topic-owned keyring) on Debian-family targets. It unifies
the pattern apps/git landed as the reference (PR #256) at the level the
consumers actually shared — before this role, docker and mise each carried
their own hand-written copy of the same block, and every new Debian-family
topic would have grown another.

## Calling it

```yaml
# tasks/install.yaml — the add half
- name: "Manage Docker's official apt repository via the shared macro"
  ansible.builtin.import_role:
    name: "roles/deb822_repo"
  vars:
    deb822_repo_name: docker
    deb822_repo_uris: "https://download.docker.com/linux/{{ docker_apt_distro }}"
    deb822_repo_suites: ["{{ ansible_facts['distribution_release'] }}"]
    deb822_repo_components: [stable]
    deb822_repo_architectures: "{{ docker_apt_arch }}"
    deb822_repo_key_url: "https://download.docker.com/linux/{{ docker_apt_distro }}/gpg"
    deb822_repo_distributions: [Debian, Ubuntu, "Pop!_OS"]
    deb822_repo_state: present

# tasks/remove.yaml — the teardown half
- name: "Tear down Docker's official apt repository via the shared macro"
  ansible.builtin.import_role:
    name: "roles/deb822_repo"
  vars:
    deb822_repo_name: docker
    deb822_repo_distributions: [Debian, Ubuntu, "Pop!_OS"]
    deb822_repo_state: absent
```

`import_role` (static), not `include_role` (dynamic) — the same rule the
other shared roles follow, so tag selection and parse-time visibility work
unchanged. The role name is the path `roles/deb822_repo`, matching how the
parent playbook names topics and how `roles/guards` is called; both resolve
relative to the working directory.

## The var contract

Required — no safe default exists, and the preflight fails loud naming the
fix when one is missing:

| Var                         | What it is                                                                                                                                                                                                                                         |
| --------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `deb822_repo_name`          | Source name; derives every path below. Must be a slug matched absolutely (`^[a-z0-9-]+\Z` — lowercase letters, digits, hyphens; a trailing newline is invalid): the module slug-transforms anything else, and add and teardown would then disagree |
| `deb822_repo_uris`          | The repo's base URI(s)                                                                                                                                                                                                                             |
| `deb822_repo_suites`        | e.g. `["{{ ansible_facts['distribution_release'] }}"]`                                                                                                                                                                                             |
| `deb822_repo_components`    | e.g. `[main]`                                                                                                                                                                                                                                      |
| `deb822_repo_key_url`       | Where the armoured signing key downloads from                                                                                                                                                                                                      |
| `deb822_repo_distributions` | The positive distribution allow-list (next section)                                                                                                                                                                                                |
| `deb822_repo_state`         | `present` in install.yaml, `absent` in remove.yaml                                                                                                                                                                                                 |

Optional — defaults in `defaults/main.yaml`:

| Var                          | Default                                                  | Notes                                                    |
| ---------------------------- | -------------------------------------------------------- | -------------------------------------------------------- |
| `deb822_repo_dearmor`        | `true`                                                   | `false` when the keyring IS the armoured download (mise) |
| `deb822_repo_architectures`  | `null` (parameter omitted)                               | docker and mise both set it                              |
| `deb822_repo_legacy_sources` | `[/etc/apt/sources.list.d/<name>.list]`                  | add a differently named legacy file explicitly           |
| `deb822_repo_keyrings_dir`   | `/etc/apt/keyrings`                                      | overriding it relocates the key artifacts with it        |
| `deb822_repo_gpg_bin`        | `/usr/bin/gpg`                                           | where the dearmour preflight stats gpg                   |
| `deb822_repo_keyring`        | `<keyrings_dir>/<name>.gpg` (or `.asc` without dearmour) | what `signed_by` references                              |
| `deb822_repo_asc`            | `<keyrings_dir>/<name>.asc`                              | the armoured download's destination                      |

There is deliberately **no source-path override**: `deb822_repository` has
no filename parameter — it writes `/etc/apt/sources.list.d/<name>.sources`
from the name, period — so an overridable source path could only ever be
honored by the teardown half and would strand the managed source the add
half actually wrote. Both halves derive it from the name.

The derived paths keep a migrated topic's file names byte-identical to what
its hand-written block wrote — migrating must not rename files on hosts that
already have them.

## The key fetch: rotation and outages

The fetch runs on **every** add-half pass. A docker-shaped key URL is
static — no fingerprint in it — so the served content is the only rotation
signal there is: `get_url` makes a conditional request, reports changed
when the served key differs from the cached `.asc`, and the dearmour guard
re-dearmours on that change. Skipping the fetch on a converged host would
pin the first key forever: once repository metadata is signed by the
rotated key, `apt update` fails with NO_PUBKEY while provisioning keeps
reusing the stale key.

A failed fetch is **tolerated while a usable local copy exists** (the
keyring, or a cached `.asc`) and **fatal when there is neither** — a fresh
host during a key-server outage fails loud with the cause and the remedy,
not silently without the repo. Callers whose key URL carries a fingerprint
(git's shape) get rotation through path change instead; the fetch-every-run
cost is one conditional HTTP request, which is what the hand-written
docker block always did.

A rotation whose run dies **anywhere between the fetch and the
dearmour** (the gpg preflight is exactly such a supported stop) still
recovers on the next run, from the content alone: a successful dearmour
records the cached `.asc`'s checksum beside the keyring
(`<name>.gpg.src-checksum`), and a checksum difference between the cached
`.asc` and that record triggers dearmouring — even when the next fetch is
unchanged, because the rotated bytes are already on disk. A keyring with
no recorded provenance (a pre-migration hand-written keyring, or a first
install) re-dearmours once to establish the record. Without this, a
stale keyring would survive forever while apt failed with NO_PUBKEY
against metadata signed by the rotated key.

## The distribution allow-list

The guard is a **positive, caller-set list** of `ansible_facts['distribution']`
values; the macro declines every distribution the caller does not name. Two
scopes, chosen by the caller:

- **The whole Debian family** — `[Debian, Ubuntu, Pop!_OS]` for a vendor repo
  that serves every apt-based distribution (docker's official repo).
- **The Ubuntu-family-only form** — `[Ubuntu, Pop!_OS]` for a PPA-style repo,
  whose suite codenames no Debian release serves. Debian proper and
  non-Ubuntu derivatives like Linux Mint are declined: their release
  codenames match no PPA suite, and `apt update` would 404.

An empty list is a caller mistake and **fails loud** rather than declining
everywhere silently — a declined distribution skips the macro's tasks (the
honest result for "this repo does not apply here"), but an empty list would
make every host look converged while never adding the repo at all.

The allow-list gates the **add half only**. Teardown runs on every
Debian-family host (`os_family == 'Debian'`): it removes files and adds
nothing, and must stay able to clean up what an older allow-list or a
pre-migration hand-written block left behind.

## Check mode

`deb822_repository` needs the Python `debian` library. On a real run the
macro installs it on demand (`install_python_debian: true`). In check mode
on a host without the library the module fails immediately and its message
names the fix — that fail-loud contract is deliberate; check mode does not
simulate the would-be operation (DOT-529).

## What the macro deliberately does not do

- **Refresh the apt cache.** The caller's package-install task carries
  `update_cache: true`, which is where docker and mise do it today.
- **Install or remove packages.** The caller owns its package tasks; the
  macro owns the repo state only.
- **Absorb apps/git's migration hardening.** The set-aside/restore rollback
  around apt's hard Signed-By conflict, the retention-aware teardown for a
  retained PPA-built package, and the adoption probe stay in `apps/git`
  until git itself migrates (DOT-509's follow-on). The macro is the common
  core, not the reference's whole surface.

## Consumers

- `apps/docker` — migrated onto the macro (the proof consumer).
- `apps/mise` — still carries its own block; its install path migrates in a
  follow-up slice. Its armoured-key keyring (`mise.asc` used directly as
  `signed_by`) is the `deb822_repo_dearmor: false` shape and is covered by
  this role's tests.
