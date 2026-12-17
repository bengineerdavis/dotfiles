# Ansible topic lifecycle conventions: what trusted fleets actually do

Research recorded 2026-12-16, before designing the update-vs-setup split
(DOT-408). Every claim below was measured by listing repository artifacts via
GitHub contents/tree APIs and code search — counting by listing, not memory —
by a research agent session; the main session verified the two load-bearing
claims against the raw files directly (noted inline). Evidence base: the
repositories the community trusts and relies on. No style guide or blog post
carries evidence here; earlier background reading against style guides is kept
in scratch (`~/.cache/tmp/opencode/research-ansible-lifecycle-conventions.md`)
and is not load-bearing.

## Fleets and census method

| Fleet | Size | Method |
|---|---|---|
| geerlingguy/ansible-role-* | 102 repos (24 archived → 78 active) | `gh search repos --owner geerlingguy`; contents listings of 14 roles; owner-wide code search |
| debops/debops | 210 roles in one repo | full tree: `https://api.github.com/repos/debops/debops/git/trees/master?recursive=1` (not truncated) |
| kubernetes-sigs/kubespray | 99 role `tasks/main.yml` in one repo | full tree: `https://api.github.com/kubernetes-sigs/kubespray/git/trees/master?recursive=1` |
| dev-sec (hardening collection) | 4 hardening roles in `ansible-collection-hardening` + 9 standalone repos | full tree: `https://api.github.com/repos/dev-sec/ansible-collection-hardening/git/trees/master?recursive=1` |
| robertdebock/ansible-role-* / buluma | 217 / 231 repos | contents listings of 5 / 7 roles; owner-wide code searches; both `upgrade` roles read in full |
| OndrejHome/ansible.* | 11 repos with tasks (not ~100: only 13 ansible-* repos exist) | per-repo tree censuses, all 11 |
| prometheus-community/ansible | 24 roles | full tree: `https://api.github.com/repos/prometheus-community/ansible/git/trees/main?recursive=1` |

## 1. geerlingguy — monolithic + OS dispatch; no phases, no tags, no upgrade

- Layout, all 14 sampled (docker, nginx, java, mysql, kubernetes, certbot,
  postgresql, redis, haproxy, firewall, php, nodejs, security, gitlab):
  `tasks/main.yml` + `setup-<OS>.yml` (OS dispatch) + occasional feature files
  (`configure.yml`, `databases.yml`, `replication.yml`, `secure-installation.yml`,
  `install-from-source.yml`, `vhosts.yml`). Example: docker lists
  `docker-compose.yml docker-users.yml main.yml setup-{Debian,RedHat,Suse}.yml`
  (`https://api.github.com/repos/geerlingguy/ansible-role-docker/contents/tasks`).
- **No role anywhere in the fleet has `tasks/upgrade.yml`:** code search
  `filename:upgrade.yml` over `user:geerlingguy` returns only `geerlingguy/pi-cluster`
  and `geerlingguy/beast-challenge` (playbooks, not roles).
- Tags: none. `tags:` count in docker main.yml (read in full) = 0; nginx and
  java main.yml = 0.
- Upgrade = an overridable state var, defaulting to `present`
  (`docker_packages_state: present`,
  `.../ansible-role-docker/contents/defaults/main.yml`); there is no upgrade
  task path. Upgrade-adjacent: the security role ships
  `autoupdate-{Debian,RedHat}.yml` (unattended-upgrades config),
  `.../ansible-role-security/contents/tasks`.

## 2. debops — feature-split roles, hierarchical colon tags, playbook-level upgrade

- Full census: 210/210 roles have `tasks/main.yml`; 25 also have
  `tasks/main_env.yml`; a small tail of feature files (`install_binary.yml`,
  `manage_lvm.yml`, `manage_contents.yml`, `shell_commands.yml`, 2 each).
  **Zero `tasks/upgrade.yml` in any of 210 roles**; the only upgrade-named role
  is `unattended_upgrades` (auto-update config).
- Tags on task/import lines, hierarchical: `role::apt:keys`, `meta::facts` in
  apt (`.../debops/contents/ansible/roles/apt/tasks/main.yml`);
  `role::apache:vhosts` ×4, `role::apache:modules` ×2 in apache
  (`.../ansible/roles/apache/tasks/main.yml`).
- Presence knob per role: `<role>__deploy_state` (`'present'`/`'absent'`)
  gates every managed item; e.g. `apt__deploy_state` drives `state:` and
  `when:` guards
  (`.../apt/defaults/main.yml` + `.../apt/tasks/main.yml`). Code search
  `deploy_state` in debops/debops: 100+ files (search cap).
- One non-lifecycle split exists: apt has `tasks/main_update.yml`, but its
  header says "Entry point playbook: scope/apt/update.yml" — a host-level
  entry point, not a phase file (`.../apt/tasks/main_update.yml`).
- Upgrade lives at **playbook** level: `ansible/playbooks/upgrade.yml`
  ("Upgrade packages which are safe to be updated. This means no packages will
  be removed", chainable with `reboot.yml`) and
  `ansible/playbooks/tools/dist-upgrade.yml`,
  `.../debops/contents/ansible/playbooks/upgrade.yml`.

## 3. kubespray — phase-ish imports, component tags, upgrade as dedicated roles + playbooks

- Census: 99 `tasks/main.yml`, 208 total tasks files (≈2.1/role). Phases in
  filenames: `pre.yml`, `check.yml`, `pre-upgrade.yml` ×2, `check_upgrade.yml`,
  `install.yml` ×3, `reset.yml` ×7, plus per-feature files. The node role's
  main.yml is a chain of imports: `facts.yml / install.yml /
  loadbalancer/{kube-vip,nginx-proxy,haproxy}.yml / kubelet.yml`
  (`.../kubespray/contents/roles/kubernetes/node/tasks/main.yml`).
- Tags are **component** tags, not lifecycle: `kubelet`, `kube-apiserver`,
  `etcd-secrets`, `download`, `upload`, `facts`, `kubectl`, `kube-vip`, on
  individual tasks; plus upgrade-specific tags `k8s-pre-upgrade` and
  `system-upgrade-apt` / `system-upgrade-yum`
  (`.../kubespray/contents/roles/upgrade/system_upgrade/tasks/main.yml`);
  playbook-level role tags `tags: preinstall`, `tags: download`
  (`.../kubespray/contents/playbooks/upgrade_cluster.yml`).
- Upgrade = separate playbooks + dedicated roles:
  `playbooks/upgrade_cluster.yml`, `extra_playbooks/upgrade-only-k8s.yml`,
  `roles/upgrade/{pre_upgrade,post_upgrade,system_upgrade}`, per-role
  `pre-upgrade.yml` / `check_upgrade.yml` / `kubeadm-upgrade.yml`. **No role
  has a generic `tasks/upgrade.yml`.**
- **Refuse-missing-state precedent (playbook level, prose not mechanism):**
  `upgrade-only-k8s.yml` header: "This playbook cannot be used to deploy any
  new nodes to the cluster… Will not upgrade etcd / network plugins / Docker"
  (`.../kubespray/contents/extra_playbooks/upgrade-only-k8s.yml`).
- **Loud-gate precedent:** `roles/etcd/tasks/check_upgrade.yml` runs `fail:`
  with a message if version preconditions are unmet ("You need to upgrade etcd
  to 3.6.11 or later…"). `system_upgrade/tasks/apt.yml` does host-level
  `apt upgrade: dist` + reboot check — not presence-gated.
- `package_facts` appears once in the fleet, in
  `roles/container-engine/docker/tasks/reset.yml` (removal context), not for
  upgrade gating.

## 4. dev-sec — domain-split hardening, enabled knob, no upgrade

- Full tree: `os_hardening` has 25 tasks files split by domain (`sysctl.yml`,
  `pam.yml`, `pam_debian.yml`, `pam_rhel.yml`, `auditd.yml`, `suid_sgid.yml`,
  `limits.yml`, …) under a `hardening.yml` umbrella included from main.yml
  with `tags: [always]` and `when: os_hardening_enabled | bool`
  (`.../dev-sec/ansible-collection-hardening/contents/roles/os_hardening/tasks/main.yml`).
  `ssh_hardening` similarly splits `crypto_{ciphers,hostkeys,kex,macs}.yml`,
  `install.yml`, `selinux.yml` behind `ssh_hardening_enabled`.
- **Zero upgrade-named files, zero upgrade handling** (tree grep `upgrad` = 0).
  Hardening roles are config-only; the only `install.yml` in the fleet is
  ssh's openssh install.

## 5. robertdebock / buluma — skeleton fleet; the one presence-gated upgrade role does not work

- Sampled robertdebock (bootstrap, docker, mysql, common, upgrade) and buluma
  (upgrade, docker, ntp, users, mysql, git): `tasks/` = `assert.yml` +
  monolithic `main.yml`; occasional feature files (users: `group.yml`/`user.yml`;
  mysql: `detect_engine.yml`). No phase files, no tags in sampled mains.
- **The one upgrade role in either fleet is described "Upgrade a package only
  if it is installed otherwise do nothing"** (repo metadata description,
  `https://api.github.com/repos/robertdebock/ansible-role-upgrade`; buluma's
  identical). Shape: `package: state: present` probe with `check_mode: true`
  over `upgrade_packages`, then `package: state: latest` looping over the
  probe's registered results. **Closest existing shape to "upgrade =
  refresh-installed-only".**
- **But the code no-ops as written, in both repos identically — verified
  2026-12-16 by the main session against the raw `tasks/main.yml`:** the probe
  task has no `register:`, so `upgrade_check_if_package_is_installed.results
  is defined` in the upgrade task's `when` is false and it always skips;
  `assert.yml` defines nothing of that name. Also missing any per-item
  installed filter (a working version would still upgrade all listed packages,
  contradicting the description). Molecule `verify.yml` only pings after
  converging — it never asserts the upgrade happened, so CI cannot catch the
  no-op. Static reading, not a run.

## 6. OndrejHome — single role per repo, feature-split, no upgrade

- 11 repos with tasks; `tasks/` at repo root. Pacemaker: `main.yml` + ~20
  includes (`install_normal.yml`, `install_local_media.yml`, `firewall.yml`,
  `fence_*.yml`, `cluster_*.yml`, `*_repos.yml`, `debian_tasks.yml`)
  (`https://api.github.com/repos/OndrejHome/ansible.ha-cluster-pacemaker/contents/tasks`).
  No tags in its main.yml include lines. **No upgrade-named tasks file in any
  of the 11 repos** (per-repo tree census).

## 7. prometheus-community — the closest existing lifecycle shape

- Every role: `tasks/main.yml` chaining `preflight.yml` → `_common` install →
  configure → systemd run, with **tags on the include directives**:
  `node_exporter_install` / `node_exporter_configure` / `node_exporter_run`
  (`.../prometheus-community/ansible/contents/roles/prometheus/tasks/main.yml`,
  read in full — verified 2026-12-16 by the main session against the raw
  file).
- Shared `_common` role carries `install.yml`, `configure.yml`,
  `preflight.yml`, `selinux.yml` and validates it can only run as a parented
  role: `assert: ansible_parent_role_names is defined … cannot be invoked
  directly` (`.../ansible/contents/roles/_common/tasks/install.yml`).
- Install pins a version and downloads the binary; upgrade = bump the version
  var; **no `upgrade.yml` anywhere** (tree grep `upgrad` = 0).

## Upgrade handling across fleets — measured summary

- `state: latest`/`only_upgrade`/`package_facts` presence-gating in role
  tasks: **0 real uses in all seven fleets.** `only_upgrade` code search:
  geerlingguy 0, debops 0, dev-sec 0, buluma 0, kubespray 0,
  prometheus-community 0, OndrejHome 0; robertdebock's 30 hits are all stale
  CI HTML reports (`robertdebock/reports/.../index.html`), not role code.
- Upgrades happen through three mechanisms, none role-lifecycle: (a) user
  overrides a `*_state` var (geerlingguy); (b) dedicated upgrade playbooks +
  upgrade roles with scope narrowing and version precondition `fail:` gates
  (kubespray); (c) host package-manager upgrade playbooks ("safe to be
  updated… no packages will be removed") (debops `playbooks/upgrade.yml`; same
  shape as kubespray `system_upgrade/tasks/apt.yml`).
- **Report-don't-fill is absent as a mechanism everywhere.** No fleet ships a
  guard, filter, assert block, or report task that says "upgrade must not
  install missing things, and must say so". The closest artifacts are:
  kubespray's prose header on `upgrade-only-k8s.yml` (refuses new nodes, by
  documentation only), the etcd `fail:` version gate (loud refusal, different
  precondition), and the robertdebock/buluma `upgrade` role's stated intent
  (presence-gated upgrade) whose implementation no-ops. This null result held
  for every fleet searched.

## Answer to the requirement

Across ~770 measured roles in the fleets the community trusts, three layouts
recur — none is a lifecycle split:

1. **Monolithic main + OS dispatch + feature files**, no tags (geerlingguy,
   robertdebock/buluma, OndrejHome).
2. **main.yml + domain/feature files with hierarchical colon tags**
   `role::<role>:<phase>` (debops; phases here are functional, e.g. `:keys`,
   `:vhosts`, never install/upgrade).
3. **main.yml + named phase includes with phase tags on the include
   directives** (prometheus-community `preflight/install/configure/run`;
   kubespray `facts/install/kubelet` → component tags) — prometheus-community's
   preflight/install/configure split is the closest existing shape to our
   six-file layout, minus bootstrap/upgrade/remove and with phases as tags
   rather than files.

Upgrade-only gating has **no working role-level prior art**: kubespray does
upgrade at playbook level with dedicated roles and scope-narrowing (its
`upgrade-only-k8s.yml` refuses new nodes in prose; its etcd check fails loudly
on version preconditions); debops does host dist-upgrade playbooks; every
package-level "upgrade if installed" attempt (the robertdebock/buluma
`upgrade` role) is inert as written, and its molecule test cannot detect that.
`upgrade-never-creates` with a report has no prior art in any measured fleet —
the nearest analogues are kubespray's prose-scoped playbook and its `fail:`
precondition gate, and the nearest analogue in spirit is a role that exists
precisely for this need and does not work.

## Corollary for DOT-408

Our six-file layout is novel, not community-derivable: nothing to adopt or
copy. That makes the structure test (decision 8 in the DOT-408 interview
notes) the enforcement that makes the layout real rather than convention, and
it argues the upgrade-never-creates pattern (decisions 2–3) must be proven the
way this repo proves everything else — by mutation, since the one public
implementation of the pattern shipped broken and its tests never noticed.
