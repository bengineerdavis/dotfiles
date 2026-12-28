"""Git is one fleet prerequisite, not a package installed by every OS path.

The removal tests execute the role's actual remove.yaml. The refusal checks
leave package-manager modules skipped. The relenting check replaces only those
modules in a temporary copy with a fail-if-called marker, proving the guard
opens without changing packages or touching the live machine.
"""

from __future__ import annotations

import json
import os
import pathlib
import shutil
import subprocess

import pytest
import yaml

# pyrefly: ignore [missing-import]
from payload_seam import PAYLOAD_ROOT

DOTFILES = PAYLOAD_ROOT / "dotfiles"
ROLE = DOTFILES / "apps" / "git"


def _tasks(path: pathlib.Path) -> list[dict]:
    loaded = yaml.safe_load(path.read_text())
    assert loaded is None or isinstance(loaded, list), f"invalid task file {path}"
    return loaded or []


def test_git_package_has_one_topic_owner_and_no_duplicate_prerequisite():
    metadata = yaml.safe_load((ROLE / "topic.yml").read_text())
    assert metadata == {
        "topic_name": "git",
        "topic_provides": ["git"],
        "topic_requires": [],
        "topic_os": ["Darwin", "Debian"],
        "topic_tier": "app",
    }
    for manager in ("homebrew", "apt"):
        tasks = _tasks(DOTFILES / "apps" / manager / "tasks" / "prerequisites.yaml")
        packages = {
            package
            for task in tasks
            for module in ("community.general.homebrew", "ansible.builtin.apt")
            for package in (task.get(module, {}).get("name") or [])
            if isinstance(task.get(module, {}).get("name"), list)
        }
        assert "git" not in packages, f"{manager} still owns the Git package"

    consumers = {
        path.parent.name
        for path in (DOTFILES / "apps").glob("*/topic.yml")
        if "git" in (yaml.safe_load(path.read_text()).get("topic_requires") or [])
    }
    assert {"chrome", "gita"} <= consumers


def test_package_presence_tasks_keep_their_plain_os_guards():
    # The two package-presence tasks predate the PPA block and keep the
    # original single-clause guards: presence is still every-Debian, while
    # only the PPA block is allow-listed to the Ubuntu family.
    tasks = _tasks(ROLE / "tasks" / "prerequisites.yaml")
    expected = {
        "community.general.homebrew": "ansible_facts['os_family'] == 'Darwin'",
        "ansible.builtin.apt": "ansible_facts['os_family'] == 'Debian'",
    }
    for module, condition in expected.items():
        presence = [
            task
            for task in tasks
            if task.get(module, {}).get("name") == "git"
            and task[module].get("state") == "present"
        ]
        assert len(presence) == 1, f"expected exactly one {module} presence task"
        task = presence[0]
        assert task["when"] == condition
    assert _tasks(ROLE / "tasks" / "install.yaml") == []


def test_ppa_block_is_allowlisted_to_the_ubuntu_family():
    # Every PPA-block task (any task whose when mentions git_ubuntu_family)
    # requires BOTH the Debian family and a positively allow-listed
    # distribution. Debian proper and non-Ubuntu derivatives (Linux Mint,
    # whose release codename no PPA suite serves) are declined. The review
    # answer (roborev job 1523): a positive set, not "anything not Debian".
    tasks = _tasks(ROLE / "tasks" / "prerequisites.yaml")
    ppa_tasks = [
        task for task in tasks if "git_ubuntu_family" in str(task.get("when", ""))
    ]
    assert len(ppa_tasks) >= 12, "the PPA block vanished from prerequisites.yaml"
    for task in ppa_tasks:
        when = str(task["when"])
        assert "ansible_facts['os_family'] == 'Debian'" in when, task["name"]
        assert "ansible_facts['distribution'] in git_ubuntu_family" in when, task[
            "name"
        ]
    # The package-presence tasks stay plain: they must not borrow the
    # allow-list (presence is fleet-wide on the Debian family). Only the two
    # presence tasks are checked — the PPA block legitimately contains other
    # apt-module tasks (cache refresh, adoption move).
    for module in ("community.general.homebrew", "ansible.builtin.apt"):
        presence = next(
            task
            for task in tasks
            if task.get(module, {}).get("name") == "git"
            and task[module].get("state") == "present"
        )
        assert "git_ubuntu_family" not in str(presence["when"]), presence["name"]
    # The allow-list itself is the positive set, not a "not Debian" probe.
    vars_text = (ROLE / "vars" / "main.yaml").read_text()
    match = next(
        line for line in vars_text.splitlines() if line.startswith("git_ubuntu_family:")
    )
    assert "Debian" not in match, match


def test_adoptive_move_is_gated_on_a_derived_version_gap():
    # The one-shot adoption runs while installed differs from candidate
    # (derived from apt-cache policy, no stored state), as an upgrade-only
    # action; after success it self-skips and upgrades stay with apps/apt
    # (roborev job 1523: a changed-gate loses the attempt after a partial
    # first run). Eligibility additionally requires a non-PPA installed
    # build (roborev job 1555: a newer PPA release must not re-fire the
    # move — that currency belongs to apps/apt).
    tasks = _tasks(ROLE / "tasks" / "prerequisites.yaml")
    adopt = next(
        task for task in tasks if "only_upgrade" in task.get("ansible.builtin.apt", {})
    )
    assert adopt["ansible.builtin.apt"]["name"] == "git"
    assert adopt["ansible.builtin.apt"]["state"] == "latest"
    when = adopt["when"]
    assert isinstance(when, list)
    assert "git_ppa_adoption_eligible" in when
    assert "git_ppa_installed != git_ppa_candidate" in when
    settle = next(
        task
        for task in tasks
        if "ansible.builtin.set_fact" in task
        and "git_ppa_installed" in task["ansible.builtin.set_fact"]
    )
    installed_expr = str(settle["ansible.builtin.set_fact"]["git_ppa_installed"])
    assert "regex_findall" in installed_expr, installed_expr
    assert "\\\\" not in installed_expr, (
        "a doubled backslash in a folded block scalar reaches the regex "
        "engine literally and never matches (roborev job 1555)"
    )
    assert "default('')" in installed_expr, (
        "a skipped version probe must not make the settle task error"
    )


def test_version_probe_pins_a_stable_locale():
    # apt-cache policy localizes its labels ("Installé :", "Candidat :");
    # the settle task matches the English ones, so the probe must pin the
    # locale — on a non-English host both regexes would otherwise return
    # empty and the one-shot adoption would silently skip forever
    # (roborev job 1576).
    tasks = _tasks(ROLE / "tasks" / "prerequisites.yaml")
    probe = next(
        task
        for task in tasks
        if "apt-cache policy"
        in str(task.get("ansible.builtin.command", {}).get("cmd", ""))
    )
    env = probe.get("environment", {})
    assert env.get("LC_ALL") == "C", probe["name"]
    assert env.get("LANGUAGE") == "C", probe["name"]


def test_deb822_tasks_install_their_python_dependency():
    # deb822_repository's parser needs the Python `debian` library, absent
    # on a minimal supported host; the pinned module installs it on demand
    # with install_python_debian — without it the task fails before the PPA
    # source exists (roborev job 1679). Teardown deliberately does NOT use
    # the module: removing a broken or unreachable source must be offline-
    # capable and dependency-free (roborev job 1740).
    tasks = _tasks(ROLE / "tasks" / "prerequisites.yaml")
    deb = next(task for task in tasks if "ansible.builtin.deb822_repository" in task)
    assert (
        deb["ansible.builtin.deb822_repository"].get("install_python_debian") is True
    ), deb["name"]
    remove_tasks = _tasks(ROLE / "tasks" / "remove.yaml")
    assert not any(
        "ansible.builtin.deb822_repository" in task for task in remove_tasks
    ), "teardown must not need the deb822 module (offline removal)"
    drop = next(
        task
        for task in remove_tasks
        if "drop the managed git-core PPA source file" in str(task.get("name", ""))
    )
    assert drop["ansible.builtin.file"] == {
        "path": "{{ git_ppa_managed_source }}",
        "state": "absent",
    }, drop["name"]


def test_legacy_retire_covers_the_noble_era_sources_suffix():
    # From Ubuntu 24.04, add-apt-repository writes legacy PPAs as
    # deb822-style .sources files (inline Signed-By), not one-line .list —
    # a .list-only glob would leave the legacy source standing beside the
    # managed one and apt would report the repo configured multiple times
    # (roborev job 1679).
    vars_text = (ROLE / "vars" / "main.yaml").read_text()
    match = next(
        line
        for line in vars_text.splitlines()
        if "git-core-ubuntu-ppa-*" in line and ".list" in line
    )
    block = vars_text[vars_text.index(match) :]
    assert ".sources" in block.split("git_ppa_legacy_key_glob")[0], (
        "the legacy source glob must cover both .list and .sources suffixes"
    )


def test_dearmour_failure_recovers_without_manual_deletion():
    # get_url caches the keyserver response; a bad body served with HTTP 200
    # would otherwise sit in the .asc forever — the download skips (dest
    # exists) and every later run re-attempts dearmouring the same bad
    # bytes. The dearmour soft-fails, the invalid download is removed, and
    # a named fail reports the recovery, so the next run fetches fresh
    # (roborev job 1708).
    tasks = _tasks(ROLE / "tasks" / "prerequisites.yaml")
    dearmour = next(
        task
        for task in tasks
        if "dearmor" in str(task.get("ansible.builtin.command", {}).get("cmd", ""))
    )
    assert dearmour.get("ignore_errors") is True, dearmour["name"]
    assert "failed_when" not in dearmour, (
        "failed_when: false ERASES register.failed even on a non-zero exit — "
        "the recovery guards would never fire (roborev job 1710); "
        "ignore_errors: true preserves it"
    )
    assert "git_ppa_dearmour" in dearmour.get("register", ""), dearmour["name"]
    cleanup = next(
        task
        for task in tasks
        if "remove an undearmourable key download" in task.get("name", "")
    )
    assert cleanup["ansible.builtin.file"]["state"] == "absent"
    assert "git_ppa_dearmour is failed" in str(cleanup["when"])
    report = next(
        task for task in tasks if "fail with the recovery named" in task.get("name", "")
    )
    assert "ansible.builtin.fail" in report
    assert "git_ppa_dearmour is failed" in str(report["when"])
    move = next(
        task
        for task in tasks
        if str(task.get("ansible.builtin.command", {}).get("cmd", "")).startswith("mv ")
    )
    assert "git_ppa_dearmour is not failed" in str(move["when"]), move["name"]


def test_migration_sets_legacy_aside_before_the_managed_source():
    # The managed source and the legacy source describe the same repo with
    # differing Signed-By values — apt REJECTS the combination ("Conflicting
    # values set for option Signed-By", measured 2026-12-28 against the real
    # legacy file), it does not merely warn (roborev job 1722). The legacy
    # files must be found and set aside before the managed source exists,
    # restored if the setup fails, and deleted only after the refresh proves
    # the managed source — the ordering itself is the regression.
    tasks = _tasks(ROLE / "tasks" / "prerequisites.yaml")

    def idx(fragment: str) -> int:
        return next(
            i for i, t in enumerate(tasks) if fragment in str(t.get("name", ""))
        )

    recover = idx("restore legacy sources an interrupted run left renamed")
    recover_mv = idx("restore the interrupted run's renamed sources")
    find = idx("find the manual add-apt-repository era sources")
    snapshot = idx("check whether the managed source already exists")
    setaside = idx("set the legacy sources aside")
    add = idx("add the git-core PPA as a managed deb822 source")
    refresh = idx("refresh the apt cache")
    rollback = idx("remove the managed source a failed migration added")
    restore = idx("restore the legacy sources after a failed migration")
    report = idx("fail with the recovery named after a failed migration")
    delete = idx("remove the set-aside legacy source files")
    assert (
        recover
        < recover_mv
        < find
        < snapshot
        < setaside
        < add
        < refresh
        < rollback
        < restore
        < report
        < delete
    ), (
        recover,
        recover_mv,
        find,
        snapshot,
        setaside,
        add,
        refresh,
        rollback,
        restore,
        report,
        delete,
    )
    argv = tasks[setaside]["ansible.builtin.command"]["argv"]
    assert argv[0] == "mv" and argv[2].endswith(".retiring"), argv
    refresh_task = tasks[refresh]
    assert refresh_task.get("ignore_errors") is True, refresh_task["name"]
    assert "git_ppa_refresh" in refresh_task.get("register", "")
    add_task = tasks[add]
    assert add_task.get("ignore_errors") is True, add_task["name"]
    rollback_task = tasks[rollback]
    assert rollback_task["ansible.builtin.file"]["state"] == "absent"
    assert "git_ppa_rollback" in rollback_task.get("register", "")
    # The rollback removes the managed source when this run created it (it
    # did not pre-exist) OR when this run recovered .retiring residue (the
    # source is an interrupted migration's artifact, not a converged
    # host's settled state — roborev job 1730). A result's changed flag
    # cannot make these distinctions: a failed command-style result
    # carries changed=true (measured in the harness).
    # The rollback fires whenever legacy sources were found and will be
    # restored — in any shape (live, recovered residue, a prior run's
    # half-migrated pair) — or when this run created the managed source.
    # The legacy find is the invariant: per-run residue flags miss
    # intermediate interruption shapes (roborev jobs 1730 and 1732/1733).
    # A result's changed flag cannot make these distinctions: a failed
    # command-style result carries changed=true (measured in the harness).
    assert "git_ppa_legacy_sources" in str(rollback_task["when"]), rollback_task["name"]
    assert "not git_ppa_managed_before.stat.exists" in str(rollback_task["when"]), (
        rollback_task["name"]
    )
    assert "git_ppa_repo is failed or git_ppa_refresh is failed" in str(
        rollback_task["when"]
    ), rollback_task["name"]
    restore_task = tasks[restore]
    assert "git_ppa_repo is failed or git_ppa_refresh is failed" in str(
        restore_task["when"]
    ), restore_task["name"]
    report_task = tasks[report]
    assert "ansible.builtin.fail" in report_task
    assert "git_ppa_repo is failed or git_ppa_refresh is failed" in str(
        report_task["when"]
    )
    # A rewritten pre-existing managed source is restored to its prior
    # contents on failure — the rollback deletes only what this run
    # created, and the restore only fires when no legacy sources are
    # being restored beside it (roborev job 1761).
    snapshot_task = next(
        t
        for t in tasks
        if "snapshot the managed source's pre-run contents" in str(t.get("name", ""))
    )
    assert (
        snapshot_task["ansible.builtin.slurp"]["src"] == "{{ git_ppa_managed_source }}"
    )
    assert snapshot_task.get("failed_when") is False, snapshot_task["name"]
    assert idx("snapshot the managed source's pre-run contents") < add
    restore_task = next(
        t
        for t in tasks
        if "restore the managed source's pre-run contents" in str(t.get("name", ""))
    )
    assert (
        restore_task["ansible.builtin.copy"]["dest"] == "{{ git_ppa_managed_source }}"
    )
    restore_when = str(restore_task["when"])
    assert "git_ppa_managed_prior_contents | length > 0" in restore_when
    assert "git_ppa_repo is changed" in restore_when
    assert "(git_ppa_legacy_sources.files | default([])) | length == 0" in restore_when
    assert rollback < idx("restore the managed source's pre-run contents") < restore


def test_teardown_keeps_the_source_for_a_retained_ppa_git():
    # A PPA-built installed git that is being kept (the package removal is
    # opt-in and was not requested) must keep its update source: removing
    # it would freeze the retained build with no upgrade path (apps/apt's
    # upgrade: dist will not downgrade) — roborev job 1748. The gate is a
    # locale-pinned probe plus a keep fact; the binary-key sweep patterns
    # are gated with it (the current keyring must survive beside the kept
    # source), and every loop names its loop_var (TOPICS.md § Name inner
    # loop vars).
    tasks = _tasks(ROLE / "tasks" / "remove.yaml")
    probe = next(
        t for t in tasks if "read the installed git version" in str(t.get("name", ""))
    )
    assert probe["ansible.builtin.command"]["cmd"] == "apt-cache policy git"
    env = probe["environment"]
    assert env.get("LC_ALL") == "C" and env.get("LANGUAGE") == "C", probe["name"]
    settle = next(
        t
        for t in tasks
        if "settle whether a retained PPA-built git keeps its source"
        in str(t.get("name", ""))
    )
    # The keep decision reads the POST-removal installed version alone:
    # whether removal was REQUESTED is irrelevant — a declined removal
    # leaves the package installed and the probe sees it (roborev job
    # 1751).
    keep_expr = str(settle["ansible.builtin.set_fact"]["git_ppa_keep_source"])
    assert "'ppa' in" in keep_expr and "git_ppa_remove_policy" in keep_expr, keep_expr
    assert "git_remove_package" not in keep_expr, keep_expr
    pair = next(
        t
        for t in tasks
        if "settle whether the managed source stands" in str(t.get("name", ""))
    )
    pair_expr = str(pair["ansible.builtin.set_fact"]["git_ppa_managed_pair_present"])
    assert "git_ppa_managed_stats.results[0].stat.exists" in pair_expr, pair_expr
    legacy_retire = next(
        t
        for t in tasks
        if "retire the legacy add-apt-repository era pair" in str(t.get("name", ""))
    )
    retire_when = str(legacy_retire["when"])
    assert "git_ppa_managed_pair_present" in retire_when, retire_when
    inert_sweep = next(
        t
        for t in tasks
        if "sweep the inert artifacts and old key generations" in str(t.get("name", ""))
    )
    sweep_when = str(inert_sweep["when"])
    assert "git_ppa_retired_artifact.path != git_ppa_keyring" in sweep_when, sweep_when
    drop = next(
        t
        for t in tasks
        if "drop the managed git-core PPA source file" in str(t.get("name", ""))
    )
    assert "not (git_ppa_keep_source | bool)" in str(drop["when"]), drop["name"]
    keyring_task = next(
        t
        for t in tasks
        if "remove the topic-owned PPA keyring files" in str(t.get("name", ""))
    )
    assert "not (git_ppa_keep_source | bool)" in str(keyring_task["when"]), (
        keyring_task["name"]
    )
    assert keyring_task["loop_control"]["loop_var"] == "git_ppa_keyring_file"
    inert_find = next(
        t for t in tasks if "find the inert downloads" in str(t.get("name", ""))
    )
    # The inert sweep carries no legacy globs (they live in their own gated
    # find) and still sweeps the binary-key generations.
    inert_patterns = str(inert_find["ansible.builtin.find"]["patterns"])
    assert "git_ppa_legacy_source_glob" not in inert_patterns, inert_patterns
    assert "git-core-ppa-*.gpg" in inert_patterns, inert_patterns
    legacy_pair_find = next(
        t
        for t in tasks
        if "find the legacy add-apt-repository era" in str(t.get("name", ""))
    )
    assert "git_ppa_legacy_source_glob" in str(
        legacy_pair_find["ansible.builtin.find"]["patterns"]
    )
    leftovers = next(
        t
        for t in tasks
        if "sweep the inert artifacts and old key generations" in str(t.get("name", ""))
    )
    assert leftovers["loop_control"]["loop_var"] == "git_ppa_retired_artifact"
    # Provisioning's new loops name theirs too (roborev job 1748).
    pre_tasks = _tasks(ROLE / "tasks" / "prerequisites.yaml")
    loop_vars = [
        t["loop_control"]["loop_var"]
        for t in pre_tasks
        if "loop_control" in t and "loop_var" in t["loop_control"]
    ]
    assert "item" not in loop_vars, loop_vars
    assert len(loop_vars) >= 4, loop_vars


def test_armoured_key_destination_carries_the_fingerprint():
    # get_url never re-fetches an existing dest (force defaults false), so a
    # key rotation — a fingerprint bump — must land in a NEW file or the
    # stale download would be dearmoured forever (roborev job 1722). And
    # get_url with force=false still makes a conditional HTTP request when
    # the destination exists, so an unconditional download aborts a fully
    # converged host's provisioning during a keyserver outage — the fetch
    # is gated on the desired .asc being absent, with both stats running
    # before it (roborev job 1743).
    tasks = _tasks(ROLE / "tasks" / "prerequisites.yaml")
    download = next(
        t
        for t in tasks
        if "download the PPA's armoured signing key" in str(t.get("name", ""))
    )
    dest = download["ansible.builtin.get_url"]["dest"]
    assert "git_ppa_fingerprint" in str(dest), dest
    when_text = str(download["when"])
    assert "not git_ppa_asc_present.stat.exists" in when_text, download["name"]
    assert "not git_ppa_gpg_present.stat.exists" in when_text, (
        "the fetch is gated on both desired artifacts being absent "
        "(roborev job 1754: teardown keeps a retained git's keyring and "
        "sweeps its .asc)"
    )
    dearmour = next(
        t
        for t in tasks
        if "dearmor" in str(t.get("ansible.builtin.command", {}).get("cmd", ""))
    )
    # The binary keyring carries the fingerprint too (vars): a rotation
    # changes the desired keyring path, so the stat sees it absent and the
    # new key dearmours even when an interrupted earlier run already
    # downloaded the new .asc — without this both guards go false and the
    # host keeps the old key forever (roborev job 1745).
    vars_text = (ROLE / "vars" / "main.yaml").read_text()
    keyring_line = next(
        line for line in vars_text.splitlines() if line.startswith("git_ppa_keyring:")
    )
    assert "git_ppa_fingerprint" in keyring_line, keyring_line
    managed_source_line = next(
        line
        for line in vars_text.splitlines()
        if line.startswith("git_ppa_managed_source:")
    )
    assert "git-core-ppa.sources" in managed_source_line, managed_source_line
    assert "{{ git_ppa_keyring }}" in str(dearmour["ansible.builtin.command"]["cmd"]), (
        dearmour["name"]
    )

    def idx(fragment: str) -> int:
        return next(
            i for i, t in enumerate(tasks) if fragment in str(t.get("name", ""))
        )

    assert (
        idx("check whether the binary key already exists")
        < idx("check whether the desired armoured key is downloaded")
        < idx("download the PPA's armoured signing key")
    ), "both stats must precede the fetch"


def _no_become(task: dict) -> dict:
    # The harness disables become globally, but these tasks carry
    # become: true — a real module under become would escalate (and only
    # works where passwordless sudo exists). The recovery contract under
    # test is the guard wiring, not privilege; run everything unprivileged.
    stripped = dict(task)
    stripped.pop("become", None)
    return stripped


def _key_region_tasks(
    tmp_path: pathlib.Path,
) -> tuple[list[dict], pathlib.Path, pathlib.Path]:
    # The key-fetch region: both stats (they define the registers the
    # dearmour guard reads — an undefined name errors a when), the
    # download, the gpg check, the dearmour, the move, and the recovery
    # pair. The gpg-missing preflight is excluded: a swapped stat leaves
    # .stat undefined, which its guard reads as "missing", and that
    # preflight is a separate concern. Every real machine path is
    # re-pointed: the .asc literal (stat, download dest, dearmour input,
    # recovery cleanup) is rewritten to tmp, and the keyring var resolves
    # through the git_ppa_keyring extra var.
    tasks = _tasks(ROLE / "tasks" / "prerequisites.yaml")
    asc = tmp_path / "git-core-ppa-F911AB184317630C59970973E363C90F8F1B6217.asc"
    keyring = tmp_path / "git-core-ppa-F911AB184317630C59970973E363C90F8F1B6217.gpg"
    real_asc = "/etc/apt/keyrings/git-core-ppa-{{ git_ppa_fingerprint }}.asc"

    def by_name(fragment: str) -> dict:
        return next(t for t in tasks if fragment in str(t.get("name", "")))

    def by_cmd(prefix: str) -> dict:
        return next(
            t
            for t in tasks
            if str(t.get("ansible.builtin.command", {}).get("cmd", "")).startswith(
                prefix
            )
        )

    def repoint(task: dict) -> dict:
        # Rewrite the .asc literal only where it belongs: the armoured-key
        # stat's path, the download's dest, and the dearmour's input. The
        # binary-keyring stat keeps its var path (it re-points via the
        # git_ppa_keyring extra var) — rewriting it too would make the
        # keyring stat read the .asc and silently skip the dearmour.
        name = str(task.get("name", ""))
        stripped = dict(task)
        if (
            "desired armoured key is downloaded" in name
            and "ansible.builtin.stat" in stripped
        ):
            stripped["ansible.builtin.stat"] = {
                **stripped["ansible.builtin.stat"],
                "path": str(asc),
            }
        if (
            "download the PPA's armoured signing key" in name
            and "ansible.builtin.get_url" in stripped
        ):
            stripped["ansible.builtin.get_url"] = {
                **stripped["ansible.builtin.get_url"],
                "dest": str(asc),
            }
        if (
            "remove an undearmourable key download" in name
            and "ansible.builtin.file" in stripped
        ):
            # The recovery cleanup's path is the .asc literal: re-pointed
            # like the others, so a failing dearmour's real removal lands
            # in tmp and never touches the machine's keyrings dir (roborev
            # job 1758).
            stripped["ansible.builtin.file"] = {
                **stripped["ansible.builtin.file"],
                "path": str(asc),
            }
        cmd = stripped.get("ansible.builtin.command", {})
        if "cmd" in cmd and real_asc in str(cmd["cmd"]):
            stripped["ansible.builtin.command"] = {
                **cmd,
                "cmd": str(cmd["cmd"]).replace(real_asc, str(asc)),
            }
        return stripped

    region = [
        by_name("check whether the binary key already exists"),
        by_name("check whether the desired armoured key is downloaded"),
        by_name("download the PPA's armoured signing key"),
        by_name("check gpg is available"),
        next(
            t
            for t in tasks
            if "dearmor" in str(t.get("ansible.builtin.command", {}).get("cmd", ""))
        ),
        by_cmd("mv "),
        by_name("remove an undearmourable key download"),
        by_name("fail with the recovery named"),
    ]
    return [_no_become(repoint(t)) for t in region], asc, keyring


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
def test_dearmour_failure_skips_the_move_and_reports_the_recovery(tmp_path):
    # Executable form of the recovery contract (roborev job 1710): a
    # failing dearmour must skip the mv, run the cleanup, and abort with
    # the named recovery — never move a truncated temp over the keyring.
    # The failed flag must survive the soft-fail: failed_when: false
    # ERASES it (register.failed=False even on a non-zero exit, probed on
    # the installed core), so the guards never fire; ignore_errors: true
    # preserves it.
    region, asc, keyring = _key_region_tasks(tmp_path)
    result = _run_role_tasks(
        tmp_path,
        "prerequisites.yaml",
        facts=POP_FACTS,
        tasks_override=region,
        extra={"git_ppa_keyring": str(keyring)},
        swaps={
            # Order matters: _swap_modules walks swaps per task, so the
            # command swap must come BEFORE the get_url→command replacement,
            # or the download task would be re-swapped to exit 1.
            # The dearmour really exits non-zero: with the soft-fail the
            # play must continue past it, guards reading failed=True.
            "ansible.builtin.command": {
                "module": "ansible.builtin.command",
                "args": {"argv": ["bash", "-c", "exit 1"]},
            },
            # The download registers changed, which opens the dearmour guard.
            "ansible.builtin.get_url": {
                "module": "ansible.builtin.command",
                "args": {"argv": ["printf", "%s", "canned-download"]},
            },
            # The cleanup runs controller-side in the harness: the file
            # module's real removal is pinned by the structure test; here
            # the guard opening is the observable.
            "ansible.builtin.file": {
                "module": "ansible.builtin.debug",
                "args": {"msg": "ppa-key-cleanup-proof: the cleanup guard opened"},
            },
        },
    )
    output = result.stdout + result.stderr
    assert result.returncode != 0, "the named recovery must fail the run"
    assert "could not be dearmoured" in output, output
    assert "ppa-key-cleanup-proof" in output, output


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
def test_dearmour_success_still_moves_the_key(tmp_path):
    # The other direction of the recovery contract (roborev job 1710): a
    # zero-exit dearmour keeps the existing successful move behavior — the
    # mv guard passes and no recovery fires. The command swap gives the
    # dearmour and the mv the same marker, so the marker alone cannot
    # distinguish them (roborev job 1718): the copied mv registers its
    # result and the final assert requires THE MOVE ran, not merely that
    # some command task did.
    region, asc, keyring = _key_region_tasks(tmp_path)
    move_idx = next(
        i
        for i, t in enumerate(region)
        if str(t.get("ansible.builtin.command", {}).get("cmd", "")).startswith("mv ")
    )
    region[move_idx] = {**region[move_idx], "register": "git_ppa_test_move"}
    result = _run_role_tasks(
        tmp_path,
        "prerequisites.yaml",
        facts=POP_FACTS,
        tasks_override=region,
        extra={"git_ppa_keyring": str(keyring)},
        final_asserts=[
            "git_ppa_test_move is not skipped",
            "git_ppa_test_move is succeeded",
        ],
        swaps={
            # Same ordering rule as the failure case: command first, so the
            # get_url→command download replacement is not re-swapped.
            "ansible.builtin.command": {
                "module": "ansible.builtin.debug",
                "args": {"msg": "ppa-key-moved-proof: the move guard passed"},
            },
            "ansible.builtin.get_url": {
                "module": "ansible.builtin.command",
                "args": {"argv": ["printf", "%s", "canned-download"]},
            },
        },
    )
    output = result.stdout + result.stderr
    assert result.returncode == 0, output
    assert "ppa-key-moved-proof" in output, output
    assert "could not be dearmoured" not in output, output


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
@pytest.mark.skipif(shutil.which("gpg") is None, reason="needs gpg")
def test_rotation_dearmours_the_new_key_without_a_download(tmp_path):
    # The rotation-interruption case (roborev job 1745): a prior run
    # downloaded the new fingerprinted .asc and died before dearmouring.
    # The binary keyring carries the fingerprint too, so the desired
    # keyring path is absent while the .asc is present: the download
    # skips (no keyserver contact) and the dearmour still runs — the new
    # key is installed from the local download.
    region, asc, keyring = _key_region_tasks(tmp_path)
    # Valid armoured data: gpg --dearmor validates the payload, so the
    # seeded download must be real armour (gpg --enarmor of arbitrary
    # bytes) for the dearmour-move to succeed.
    enarmoured = subprocess.run(
        ["gpg", "--enarmor"],
        input=b"rotation-test payload\n",
        capture_output=True,
        check=True,
    ).stdout
    asc.write_bytes(enarmoured)
    assert not keyring.exists(), "the interrupted run left no binary key"
    result = _run_role_tasks(
        tmp_path,
        "prerequisites.yaml",
        facts=POP_FACTS,
        tasks_override=region,
        extra={"git_ppa_keyring": str(keyring)},
        swaps={
            "ansible.builtin.get_url": {
                "module": "ansible.builtin.debug",
                "args": {"msg": "ppa-key-download-proof: fetched"},
            },
        },
    )
    output = result.stdout + result.stderr
    assert result.returncode == 0, output
    assert "ppa-key-download-proof" not in output, (
        "the already-downloaded .asc must not be fetched again"
    )
    assert keyring.exists(), "the new key must be dearmoured and moved into place"


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
def test_converged_host_proceeds_offline(tmp_path):
    # The converged host (roborev job 1754): the keyring exists and the
    # .asc was swept by teardown — the fetch is gated on BOTH desired
    # artifacts being absent, so the run proceeds without contacting the
    # keyserver and the dearmour skips (the keyring is present).
    region, asc, keyring = _key_region_tasks(tmp_path)
    keyring.write_bytes(b"existing binary key\n")
    result = _run_role_tasks(
        tmp_path,
        "prerequisites.yaml",
        facts=POP_FACTS,
        tasks_override=region,
        extra={"git_ppa_keyring": str(keyring)},
        swaps={
            "ansible.builtin.get_url": {
                "module": "ansible.builtin.debug",
                "args": {"msg": "ppa-key-download-proof: fetched"},
            },
        },
    )
    output = result.stdout + result.stderr
    assert result.returncode == 0, output
    assert "ppa-key-download-proof" not in output, (
        "a converged host must not contact the keyserver"
    )
    assert not asc.exists(), "no download may land"


def _migration_tasks(
    tmp_path: pathlib.Path,
) -> tuple[list[dict], pathlib.Path, pathlib.Path]:
    # The migration region, SLICED from the loaded task list so its
    # execution order cannot diverge from the role's real order (roborev
    # jobs 1724 and 1729): from the interrupted-run recovery through the
    # post-success deletion. The legacy file is real (in tmp_path), the
    # finds and the pre-migration snapshot are re-pointed at hermetic
    # paths, the rollback targets a sentinel file, and every privileged
    # module is stripped or swapped.
    legacy = tmp_path / "git-core-ubuntu-ppa-jammy.list"
    legacy.write_text(
        "deb https://ppa.launchpadcontent.net/git-core/ppa/ubuntu/ jammy main\n"
    )
    managed = tmp_path / "git-core-ppa.sources"
    tasks = _tasks(ROLE / "tasks" / "prerequisites.yaml")

    def idx(fragment: str) -> int:
        return next(
            i for i, t in enumerate(tasks) if fragment in str(t.get("name", ""))
        )

    start = idx("restore legacy sources an interrupted run left renamed")
    end = idx("remove the set-aside legacy source files")
    region = tasks[start : end + 1]
    # Re-point the four tasks whose real paths are machine state: both
    # finds at the hermetic sources dir, the snapshot and the rollback at
    # the sentinel file.
    for i, task in enumerate(region):
        name = str(task.get("name", ""))
        if name.startswith("Prerequisites: find ") or name.startswith(
            "Prerequisites: restore legacy sources"
        ):
            region[i] = {
                **task,
                "ansible.builtin.find": {
                    **task["ansible.builtin.find"],
                    "paths": str(tmp_path),
                },
            }
        elif "check whether the managed source already exists" in name:
            region[i] = {
                **task,
                "ansible.builtin.stat": {
                    **task["ansible.builtin.stat"],
                    "path": str(managed),
                },
            }
        elif "remove the managed source a failed migration added" in name:
            region[i] = {
                **task,
                "ansible.builtin.file": {
                    **task["ansible.builtin.file"],
                    "path": str(managed),
                },
            }
        elif "snapshot the managed source's pre-run contents" in name:
            region[i] = {
                **task,
                "ansible.builtin.slurp": {
                    **task["ansible.builtin.slurp"],
                    "src": str(managed),
                },
            }
        elif "restore the managed source's pre-run contents" in name:
            region[i] = {
                **task,
                "ansible.builtin.copy": {
                    **task["ansible.builtin.copy"],
                    "dest": str(managed),
                },
            }
    return [_no_become(t) for t in region], legacy, managed


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
@pytest.mark.parametrize(
    "phase",
    [
        "converged-failure-preserves-managed",
        "setup-writes-then-fails-rolls-back",
        "refresh-fails-rolls-back-managed",
        "managed-plus-legacy-failure-rolls-back-managed",
        "refresh-fails-restores-rewritten-managed",
        "refresh-succeeds-retires-legacy",
    ],
)
def test_migration_restores_or_retires_the_legacy_sources(tmp_path, phase):
    # The migration contract (roborev jobs 1722, 1724, 1726, 1729 and
    # 1732/1733): the legacy sources are set aside before the managed
    # setup; ANY failure after the rename rolls back the managed source
    # whenever legacy sources were found and will be restored — in any of
    # their shapes (live, recovered from residue, or a prior run's half-
    # migrated pair) — and aborts with the recovery named. Only a
    # converged host (managed source, no legacy sources anywhere)
    # preserves it. The failure cases' swaps really create or rewrite the
    # managed file, so the rollback's deletion is proven on the
    # filesystem; the final asserts are omitted on failure paths (the
    # terminal fail aborts the play before appended asserts run).
    region, legacy, managed = _migration_tasks(tmp_path)
    converged = phase == "converged-failure-preserves-managed"
    swaps: dict[str, dict] = {}
    final_asserts: list[str] = []
    if phase == "refresh-fails-restores-rewritten-managed":
        # A converged host whose managed source this run REWROTE (a key
        # rotation or release change) and whose refresh then failed: the
        # prior working contents are restored, not the rewritten ones
        # (roborev job 1761). Converged means no legacy sources: the
        # helper's legacy fixture is removed.
        legacy.unlink()
        managed.write_text("managed-source sentinel\n")
        swaps["ansible.builtin.deb822_repository"] = {
            "module": "ansible.builtin.command",
            "args": {"argv": ["bash", "-c", f"printf 'rewritten\\n' > {managed}"]},
        }
        swaps["ansible.builtin.apt"] = {
            "module": "ansible.builtin.command",
            "args": {"argv": ["bash", "-c", "exit 1"]},
        }
    elif converged:
        # A converged host: the managed source exists and there are no
        # legacy sources anywhere — the rollback preserves it.
        legacy.unlink()
        managed.write_text("managed-source sentinel\n")
        # The fail module reports failed without a changed flag: the
        # snapshot (not the changed flag) preserves the pre-existing file.
        swaps["ansible.builtin.deb822_repository"] = {
            "module": "ansible.builtin.fail",
            "args": {"msg": "ppa-migration-proof: setup failed"},
        }
        swaps["ansible.builtin.apt"] = {
            "module": "ansible.builtin.debug",
            "args": {"msg": "ppa-migration-proof: cache refreshed"},
        }
    elif phase == "setup-writes-then-fails-rolls-back":
        # The setup writes the managed file AND exits non-zero — a failed
        # result that carries changed=true. The snapshot decides: the file
        # did not pre-exist, so the rollback removes it anyway.
        swaps["ansible.builtin.deb822_repository"] = {
            "module": "ansible.builtin.command",
            "args": {
                "argv": ["bash", "-c", f"printf 'managed\\n' > {managed}; exit 1"]
            },
        }
        swaps["ansible.builtin.apt"] = {
            "module": "ansible.builtin.debug",
            "args": {"msg": "ppa-migration-proof: cache refreshed"},
        }
    elif phase == "refresh-fails-rolls-back-managed":
        # The setup succeeds and really creates the managed file; the
        # refresh then fails and the rollback must delete it.
        swaps["ansible.builtin.deb822_repository"] = {
            "module": "ansible.builtin.command",
            "args": {"argv": ["bash", "-c", f"printf 'managed\\n' > {managed}"]},
        }
        swaps["ansible.builtin.apt"] = {
            "module": "ansible.builtin.command",
            "args": {"argv": ["bash", "-c", "exit 1"]},
        }
    elif phase == "managed-plus-legacy-failure-rolls-back-managed":
        # A half-migrated pair with no residue: a prior run recovered the
        # residue and died before the set-aside, leaving the managed
        # source and the live legacy source side by side (roborev jobs
        # 1732 and 1733). A failed migration must roll the managed source
        # back — preserving it would re-create the Signed-By conflict the
        # moment the legacy source is restored.
        managed.write_text("managed-source from the interrupted run\n")
        swaps["ansible.builtin.deb822_repository"] = {
            "module": "ansible.builtin.command",
            "args": {"argv": ["bash", "-c", f"printf 'managed\\n' > {managed}"]},
        }
        swaps["ansible.builtin.apt"] = {
            "module": "ansible.builtin.command",
            "args": {"argv": ["bash", "-c", "exit 1"]},
        }
    else:
        managed.write_text("managed-source sentinel\n")
        swaps["ansible.builtin.deb822_repository"] = {
            "module": "ansible.builtin.command",
            "args": {"argv": ["bash", "-c", f"printf 'managed\\n' > {managed}"]},
        }
        swaps["ansible.builtin.apt"] = {
            "module": "ansible.builtin.debug",
            "args": {"msg": "ppa-migration-proof: cache refreshed"},
        }
        final_asserts = ["git_ppa_rollback is skipped"]
    result = _run_role_tasks(
        tmp_path,
        "prerequisites.yaml",
        facts=POP_FACTS,
        tasks_override=region,
        swaps=swaps,
        final_asserts=final_asserts or None,
    )
    output = result.stdout + result.stderr
    retiring = pathlib.Path(str(legacy) + ".retiring")
    if phase == "refresh-succeeds-retires-legacy":
        assert result.returncode == 0, output
        assert not legacy.exists(), "the legacy file must be retired"
        assert not retiring.exists()
        assert managed.exists(), "a pre-existing managed source is preserved"
    elif converged:
        assert result.returncode != 0, "the named recovery must fail the run"
        assert managed.exists(), "a converged host's managed source must be preserved"
        assert not legacy.exists(), "no legacy source exists on a converged host"
    else:
        assert result.returncode != 0, "the named recovery must fail the run"
        assert "legacy sources set aside by this run were restored" in output, output
        assert not retiring.exists(), "no rename residue may remain"
        if phase == "refresh-fails-restores-rewritten-managed":
            assert not legacy.exists(), "a converged host has no legacy source"
        else:
            assert legacy.exists(), "the legacy file must be restored"
        if phase == "refresh-fails-restores-rewritten-managed":
            assert managed.read_text() == "managed-source sentinel\n", (
                "the rewritten managed source must be restored to its pre-run contents"
            )
        else:
            assert not managed.exists(), (
                "the managed source must roll back — preserving it beside "
                "the restored legacy source re-creates the Signed-By conflict"
            )


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
def test_migration_recovers_residue_from_an_interrupted_run(tmp_path):
    # A run killed between the set-aside and the restore leaves the legacy
    # source named .retiring — invisible to apt and to the legacy find.
    # The next run recovers it first and migrates normally (roborev jobs
    # 1726 and 1729). ONLY the residue is seeded: the helper's live legacy
    # fixture is removed, so the recovery is what makes this test pass —
    # without it, the find discovers nothing and the residue survives
    # (roborev job 1730).
    residue = tmp_path / "git-core-ubuntu-ppa-jammy.list.retiring"
    residue.write_text(
        "deb https://ppa.launchpadcontent.net/git-core/ppa/ubuntu/ jammy main\n"
    )
    region, legacy, managed = _migration_tasks(tmp_path)
    legacy.unlink()
    assert not legacy.exists(), "this test seeds only the residue"
    result = _run_role_tasks(
        tmp_path,
        "prerequisites.yaml",
        facts=POP_FACTS,
        tasks_override=region,
        swaps={
            "ansible.builtin.deb822_repository": {
                "module": "ansible.builtin.debug",
                "args": {"msg": "ppa-migration-proof: managed source added"},
            },
            "ansible.builtin.apt": {
                "module": "ansible.builtin.debug",
                "args": {"msg": "ppa-migration-proof: cache refreshed"},
            },
        },
    )
    output = result.stdout + result.stderr
    assert result.returncode == 0, output
    assert not residue.exists(), "the residue must be recovered and retired"
    assert not legacy.exists(), "the recovered source must be migrated"


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
def test_interrupted_retry_failure_rolls_back_the_managed_source(tmp_path):
    # The interrupted-retry state (roborev job 1730): a prior run created
    # the managed source and was killed before retiring the renamed legacy
    # residue. The snapshot therefore sees the managed source as
    # "pre-existing" — but alongside residue it is the interrupted run's
    # artifact: on a failed retry it must roll back, or the restored
    # legacy source and the managed source re-create the measured
    # Signed-By conflict. After the failure the machine is back to the
    # true pre-migration state: legacy live, no managed source.
    residue = tmp_path / "git-core-ubuntu-ppa-jammy.list.retiring"
    residue.write_text(
        "deb https://ppa.launchpadcontent.net/git-core/ppa/ubuntu/ jammy main\n"
    )
    region, legacy, managed = _migration_tasks(tmp_path)
    legacy.unlink()  # the interrupted run already renamed it aside
    managed.write_text("managed-source from the interrupted run\n")
    result = _run_role_tasks(
        tmp_path,
        "prerequisites.yaml",
        facts=POP_FACTS,
        tasks_override=region,
        swaps={
            "ansible.builtin.deb822_repository": {
                "module": "ansible.builtin.command",
                "args": {"argv": ["bash", "-c", f"printf 'managed\\n' > {managed}"]},
            },
            "ansible.builtin.apt": {
                "module": "ansible.builtin.command",
                "args": {"argv": ["bash", "-c", "exit 1"]},
            },
        },
    )
    output = result.stdout + result.stderr
    assert result.returncode != 0, "the named recovery must fail the run"
    assert "legacy sources set aside by this run were restored" in output, output
    assert legacy.exists(), "the recovered legacy source must be live again"
    assert not managed.exists(), (
        "the interrupted run's managed source must roll back — leaving it "
        "beside the restored legacy source re-creates the Signed-By conflict"
    )


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
@pytest.mark.parametrize(
    ("installed", "managed_seeded", "case"),
    [
        ("1:2.34.1-1ubuntu1.15", True, "distro-built-sweeps-everything"),
        ("1:2.56.1-0ppa1~ubuntu22.04.1", True, "ppa-built-keeps-managed-pair"),
        ("1:2.56.1-0ppa1~ubuntu22.04.1", False, "ppa-built-keeps-legacy-pair"),
        (
            "1:2.56.1-0ppa1~ubuntu22.04.1",
            True,
            "rotation-kept-source-preserves-referenced-key",
        ),
        (
            "1:2.56.1-0ppa1~ubuntu22.04.1",
            False,
            "residue-only-recovery-restores-the-live-source",
        ),
    ],
)
def test_teardown_sweeps_or_keeps_by_retained_state(
    tmp_path, installed, managed_seeded, case
):
    # The teardown's retention contract, executable and hermetic (roborev
    # jobs 1748 and 1751): the keep decision reads the POST-removal
    # installed version (a requested removal can be declined and the
    # package then remains — the canned policy models both "not
    # requested" and "requested but declined"). A retained PPA-built git
    # keeps its live source — the managed pair on a converged host, the
    # legacy pair on a legacy-only host — and its current keyring; the
    # legacy pair retires whenever the managed source stands (the
    # Signed-By conflict) and the inert artifacts always sweep; a
    # distro-built or absent git sweeps everything. Every task in the
    # slice targets tmp_path only.
    sources = tmp_path / "sources.list.d"
    trusted = tmp_path / "trusted.gpg.d"
    keyrings = tmp_path / "keyrings"
    for d in (sources, trusted, keyrings):
        d.mkdir()
    fp = "F911AB184317630C59970973E363C90F8F1B6217"
    old_fp = "0D22E6BB9F9BB26A0E1B41B4A1B6A9BBD44C771D"
    artifacts = {
        sources / "git-core-ubuntu-ppa-jammy.list": "legacy source\n",
        sources / "git-core-ubuntu-ppa-jammy.list.retiring": "residue\n",
        trusted / "git-core-ubuntu-ppa.gpg": "legacy key\n",
        keyrings / "git-core-ppa.asc": "pre-rotation download\n",
        keyrings / f"git-core-ppa-{fp}.asc": "fingerprinted download\n",
        keyrings / "git-core-ppa.gpg": "pre-rotation binary key\n",
        keyrings / "git-core-ppa.gpg.tmp": "old-generation temp\n",
    }
    if managed_seeded:
        if case == "rotation-kept-source-preserves-referenced-key":
            # Mid-rotation: the kept source's Signed-By still names the
            # OLD keyring generation, which exists; the sweep must
            # preserve the referenced key, not merely the configured one
            # (roborev job 1754).
            artifacts[sources / "git-core-ppa.sources"] = (
                "Types: deb\n"
                "URIs: https://ppa.launchpadcontent.net/git-core/ppa/ubuntu\n"
                f"Signed-By: {keyrings / f'git-core-ppa-{old_fp}.gpg'}\n"
            )
            artifacts[keyrings / f"git-core-ppa-{old_fp}.gpg"] = "referenced old key\n"
        else:
            artifacts[sources / "git-core-ppa.sources"] = "managed source\n"
        artifacts[keyrings / f"git-core-ppa-{fp}.gpg"] = "current binary key\n"
        artifacts[keyrings / f"git-core-ppa-{fp}.gpg.tmp"] = "current temp\n"
    for path, content in artifacts.items():
        path.write_text(content)
    if case == "residue-only-recovery-restores-the-live-source":
        # The interrupted-provisioning state: the legacy source was
        # renamed .retiring and no managed source was ever created — the
        # residue is the retained package's only PPA source, and teardown
        # must recover it, not sweep it (roborev job 1758).
        (sources / "git-core-ubuntu-ppa-jammy.list.retiring").write_text(
            "legacy source\n"
        )
        (sources / "git-core-ubuntu-ppa-jammy.list").unlink()
    sentinel = sources / "github-cli.list"
    sentinel.write_text("unrelated\n")
    tasks = _tasks(ROLE / "tasks" / "remove.yaml")

    def idx(fragment: str) -> int:
        return next(
            i for i, t in enumerate(tasks) if fragment in str(t.get("name", ""))
        )

    start = idx("read the installed git version")
    end = idx("report why the PPA source was kept")
    region = tasks[start : end + 1]
    # Re-point every task that carries a real machine path: the managed-
    # source stat loop, the drop, both finds, and the keyring var (via the
    # extra var). The installed-version probe is canned DIRECTLY on the
    # task dict: a module-level command swap would also clobber the
    # Signed-By read task (the slice's other command task), whose real awk
    # must run — its register feeds the kept-keyring path (roborev job
    # 1754).
    probe_idx = next(
        i
        for i, t in enumerate(region)
        if "read the installed git version" in str(t.get("name", ""))
    )
    region[probe_idx]["ansible.builtin.command"] = {
        "argv": [
            "printf",
            "%s",
            f"git:\n  Installed: {installed}\n  Candidate: {installed}\n",
        ]
    }
    for i, task in enumerate(region):
        name = str(task.get("name", ""))
        if "check whether the managed source and current keyring exist" in name:
            region[i] = {
                **task,
                "loop": [
                    str(sources / "git-core-ppa.sources"),
                    str(keyrings / f"git-core-ppa-{fp}.gpg"),
                ],
            }
        elif "drop the managed git-core PPA source file" in name:
            region[i] = {
                **task,
                "ansible.builtin.file": {
                    **task["ansible.builtin.file"],
                    "path": str(sources / "git-core-ppa.sources"),
                },
            }
        elif "find the legacy add-apt-repository era" in name:
            region[i] = {
                **task,
                "ansible.builtin.find": {
                    **task["ansible.builtin.find"],
                    "paths": [str(sources), str(trusted)],
                },
            }
        elif "find the inert downloads" in name:
            region[i] = {
                **task,
                "ansible.builtin.find": {
                    **task["ansible.builtin.find"],
                    "paths": [str(sources), str(trusted), str(keyrings)],
                },
            }
        elif "recover the interrupted migration's renamed source" in name:
            region[i] = {
                **task,
                "ansible.builtin.find": {
                    **task["ansible.builtin.find"],
                    "paths": [str(sources)],
                },
            }
    result = _run_role_tasks(
        tmp_path,
        "remove.yaml",
        facts=POP_FACTS,
        tasks_override=[_no_become(t) for t in region],
        extra={
            "git_ppa_keyring": str(keyrings / f"git-core-ppa-{fp}.gpg"),
            "git_ppa_managed_source": str(sources / "git-core-ppa.sources"),
        },
    )
    output = result.stdout + result.stderr
    assert result.returncode == 0, output
    legacy_pair = [
        sources / "git-core-ubuntu-ppa-jammy.list",
        trusted / "git-core-ubuntu-ppa.gpg",
    ]
    current_keyring = keyrings / f"git-core-ppa-{fp}.gpg"
    if case == "distro-built-sweeps-everything":
        for path in artifacts:
            assert not path.exists(), f"teardown must remove {path.name}"
        # The report's message (not its task name) must be absent.
        assert "kept: the installed git" not in output, output
    elif case == "ppa-built-keeps-managed-pair":
        assert (sources / "git-core-ppa.sources").exists()
        assert current_keyring.exists()
        assert not legacy_pair[0].exists(), (
            "the legacy source retires when the managed source stands"
        )
        assert "Managed git-core PPA source and current keyring kept" in output
    elif case == "residue-only-recovery-restores-the-live-source":
        # The recovered residue is live again, beside its key: the
        # retained package's upgrade path survives teardown.
        assert (sources / "git-core-ubuntu-ppa-jammy.list").exists(), (
            "the residue must be recovered, not swept"
        )
        assert not (sources / "git-core-ubuntu-ppa-jammy.list.retiring").exists()
        assert legacy_pair[1].exists()
        assert "Legacy git-core PPA source and key kept" in output
    elif case == "rotation-kept-source-preserves-referenced-key":
        # The kept source's Signed-By names the OLD keyring: that key
        # survives the sweep beside the source; the inert downloads and
        # temps still sweep.
        assert (sources / "git-core-ppa.sources").exists()
        assert (keyrings / f"git-core-ppa-{old_fp}.gpg").exists(), (
            "the referenced old key must survive the sweep"
        )
        assert not (keyrings / "git-core-ppa.asc").exists()
        assert not (keyrings / f"git-core-ppa-{fp}.gpg.tmp").exists()
        assert "Managed git-core PPA source and current keyring kept" in output
    else:
        assert legacy_pair[0].exists(), (
            "on a legacy-only host the legacy pair is the only upgrade path"
        )
        assert legacy_pair[1].exists()
        assert "Legacy git-core PPA source and key kept" in output
        # The inert artifacts still sweep around the kept pair.
        assert not (keyrings / "git-core-ppa.asc").exists()
        assert not (keyrings / "git-core-ppa.gpg").exists()
        assert not (sources / "git-core-ppa.sources").exists()
    assert sentinel.exists(), "teardown must not touch unrelated files"


CANNED_PASS_THROUGH = {
    module: {
        "module": "ansible.builtin.debug",
        "args": {"msg": "ppa-canned-path: passed through"},
    }
    for module in (
        "ansible.builtin.file",
        "ansible.builtin.find",
        "ansible.builtin.get_url",
        "ansible.builtin.stat",
        "ansible.builtin.deb822_repository",
        "community.general.homebrew",
        "ansible.builtin.apt",
    )
}
POP_FACTS = {
    "os_family": "Debian",
    "distribution": "Pop!_OS",
    "distribution_release": "jammy",
}


def _canned_policy(installed: str, candidate: str) -> dict:
    canned = (
        f"git:\n  Installed: {installed}\n  Candidate: {candidate}\n  Version table:\n"
    )
    return {
        "ansible.builtin.command": {
            # The replacement stays the real command module, running
            # `printf`: the task's register stores the module RESULT, and
            # only a real command result carries `.stdout` — a set_fact
            # swap would register the set_fact's result dict instead, and
            # the settle task would read empty.
            "module": "ansible.builtin.command",
            "args": {"argv": ["printf", "%s", canned]},
        }
    }


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
@pytest.mark.parametrize(
    ("installed", "candidate", "expect_move"),
    [
        ("1:2.34.1-1ubuntu1.15", "1:2.56.1-0ppa1~ubuntu22.04.1", True),
        ("1:2.56.0-0ppa1~ubuntu22.04.1", "1:2.56.1-0ppa1~ubuntu22.04.1", False),
        ("1:2.56.1-0ppa1~ubuntu22.04.1", "1:2.56.1-0ppa1~ubuntu22.04.1", False),
        ("(none)", "1:2.56.1-0ppa1~ubuntu22.04.1", False),
    ],
    ids=[
        "distro-behind-adopts",
        "ppa-behind-does-not-re-adopt",
        "adopted-equal-skips",
        "fresh-machine-skips-presence-installs",
    ],
)
def test_adoption_gate_moves_only_a_non_ppa_build_to_the_candidate(
    tmp_path, installed, candidate, expect_move
):
    # Representative apt-cache policy output, canned through the command
    # module's replacement: the gate's decision is exercised, not the probe.
    # The last case is a fresh machine: "(none)" is not an installed build —
    # the adoption must skip so the plain presence task (state: present)
    # installs straight from the PPA candidate.
    #
    # Only the gate block runs: the upstream keyring/source tasks need real
    # registered shapes (stat .stat, deb822 results) the canned replacements
    # cannot fake, and their guards are covered by the marker tests above.
    gate = _tasks(ROLE / "tasks" / "prerequisites.yaml")
    start = next(
        i
        for i, task in enumerate(gate)
        if "apt-cache policy"
        in str(task.get("ansible.builtin.command", {}).get("cmd", ""))
    )
    end = next(
        i
        for i, task in enumerate(gate)
        if "report the PPA adoption state" in str(task.get("name", ""))
    )
    result = _run_role_tasks(
        tmp_path,
        "prerequisites.yaml",
        facts=POP_FACTS,
        tasks_override=gate[start : end + 1],
        # The pass-through matters: without it the adoption task's real apt
        # module would run against localhost, so the positive case's outcome
        # would depend on the host's git state (roborev job 1565) — a root
        # run could even upgrade git for real.
        swaps={**CANNED_PASS_THROUGH, **_canned_policy(installed, candidate)},
        final_asserts=[
            f"git_ppa_adopt is {'skipped' if not expect_move else 'not skipped'}"
        ],
    )
    output = result.stdout + result.stderr
    assert result.returncode == 0, output


def test_lifecycle_routes_remove_only_when_explicit():
    expected = {
        "bootstrap.yaml": ["bootstrap", "provision"],
        "prerequisites.yaml": ["prerequisites", "provision"],
        "upgrade.yaml": ["upgrade", "provision"],
        "install.yaml": ["install", "provision"],
        "remove.yaml": ["remove", "never"],
    }
    imports = {
        task["ansible.builtin.import_tasks"]: task["tags"]
        for task in _tasks(ROLE / "tasks" / "main.yaml")
    }
    assert imports == expected
    for filename in ("bootstrap.yaml", "upgrade.yaml", "install.yaml"):
        assert _tasks(ROLE / "tasks" / filename) == []


def _swap_modules(
    tasks: list[dict],
    swaps: dict[str, dict[str, str | dict]],
) -> list[dict]:
    """Replace module keys with marker tasks, in a temp copy.

    swaps maps the original module to {"module": <replacement>, "args": <...>}.
    """
    for task in tasks:
        for module, swap in swaps.items():
            if module in task:
                task[swap["module"]] = swap["args"]
                if module != swap["module"]:
                    del task[module]
    return tasks


def _run_role_tasks(
    tmp_path: pathlib.Path,
    source: str,
    facts: dict,
    extra: dict | None = None,
    swaps: dict[str, dict[str, str | dict]] | None = None,
    final_asserts: list[str] | None = None,
    tasks_override: list[dict] | None = None,
) -> subprocess.CompletedProcess:
    task_file = ROLE / "tasks" / source
    source_tasks = tasks_override if tasks_override is not None else _tasks(task_file)
    if swaps:
        source_tasks = _swap_modules(source_tasks, swaps)
        task_file = tmp_path / f"swapped-{source}"
        task_file.write_text(yaml.safe_dump(source_tasks, sort_keys=False))
    elif tasks_override is not None:
        # Materialize the override even without swaps — an ignored override
        # would run the whole real task file instead (caught by the
        # teardown test: its unprivileged removal loop hit the machine's
        # real legacy file and failed on permissions, roborev job 1729).
        task_file = tmp_path / f"override-{source}"
        task_file.write_text(yaml.safe_dump(source_tasks, sort_keys=False))
    harness = tmp_path / f"harness-{source}"
    harness_tasks: list[dict] = [{"ansible.builtin.import_tasks": str(task_file)}]
    if final_asserts:
        harness_tasks.append(
            {
                "name": "Assert the canned-gate outcome",
                "ansible.builtin.assert": {"that": final_asserts},
            }
        )
    harness.write_text(
        yaml.safe_dump(
            [
                {
                    "hosts": "localhost",
                    "connection": "local",
                    "gather_facts": False,
                    "vars": {
                        "role_path": str(ROLE),
                        "ansible_facts": facts,
                    },
                    "vars_files": [
                        str(ROLE / "defaults" / "main.yaml"),
                        str(ROLE / "vars" / "main.yaml"),
                    ],
                    "tasks": harness_tasks,
                }
            ],
            sort_keys=False,
        )
    )
    env = {
        **os.environ,
        "ANSIBLE_BECOME": "false",
        "ANSIBLE_NOCOLOR": "1",
        "ANSIBLE_LOCALHOST_WARNING": "false",
    }
    cmd = ["ansible-playbook", "-i", "localhost,", str(harness)]
    if extra:
        cmd += ["-e", json.dumps(extra)]
    cmd += ["-e", '{"ansible_become": false}']
    return subprocess.run(
        cmd, capture_output=True, text=True, env=env, timeout=120, check=False
    )


# The markers distinguish which guard opened: PPA-block tasks fire
# ppa-guard-proof (a fail task aborts the play at the first opened guard),
# package-presence tasks only debug-print package-task-proof, so the
# Debian-facts decline run completes with exit 0 and one visible proof. No
# module escalates or changes anything.
PPA_SWAPS = {
    module: {
        "module": "ansible.builtin.fail",
        "args": {"msg": "ppa-guard-proof: the PPA guard opened"},
    }
    for module in (
        "ansible.builtin.file",
        "ansible.builtin.find",
        "ansible.builtin.get_url",
        "ansible.builtin.stat",
        "ansible.builtin.command",
        "ansible.builtin.deb822_repository",
        "ansible.builtin.set_fact",
    )
}
PACKAGE_SWAPS = {
    "community.general.homebrew": {
        "module": "ansible.builtin.debug",
        "args": {"msg": "package-task-proof: the Homebrew guard opened"},
    },
    "ansible.builtin.apt": {
        "module": "ansible.builtin.debug",
        "args": {"msg": "package-task-proof: the apt guard opened"},
    },
}


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
def test_prerequisites_decline_the_ppa_outside_the_ubuntu_family(tmp_path):
    # Debian proper: every PPA-block task skips; only plain package presence
    # (the apt install) opens. Nothing escalates, nothing is changed.
    result = _run_role_tasks(
        tmp_path,
        "prerequisites.yaml",
        facts={
            "os_family": "Debian",
            "distribution": "Debian",
            "distribution_release": "bookworm",
        },
        swaps={**PPA_SWAPS, **PACKAGE_SWAPS},
    )
    output = result.stdout + result.stderr
    assert result.returncode == 0, output
    assert "package-task-proof" in output, output
    assert "ppa-guard-proof" not in output, output


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
def test_prerequisites_proceed_inside_the_ubuntu_family(tmp_path):
    # Pop!_OS (this fleet's Ubuntu-family box): the guard opens — the first
    # PPA task fires its marker and aborts the play before any package task.
    result = _run_role_tasks(
        tmp_path,
        "prerequisites.yaml",
        facts={
            "os_family": "Debian",
            "distribution": "Pop!_OS",
            "distribution_release": "jammy",
        },
        swaps={**PPA_SWAPS, **PACKAGE_SWAPS},
    )
    output = result.stdout + result.stderr
    assert result.returncode != 0, "the allow-listed guard did not open"
    assert "ppa-guard-proof" in output, output
    assert "package-task-proof" not in output, output


def _run_remove(
    tmp_path,
    extra: dict,
    *,
    replacement_module: str | None = None,
    swaps: dict[str, dict[str, str | dict]] | None = None,
) -> subprocess.CompletedProcess:
    remove_tasks = _tasks(ROLE / "tasks" / "remove.yaml")
    task_file = ROLE / "tasks" / "remove.yaml"
    if replacement_module:
        for task in remove_tasks:
            for module in ("community.general.homebrew", "ansible.builtin.apt"):
                if module in task:
                    task[replacement_module] = {
                        "msg": "remove-git-package-proof: the guard relented"
                    }
                    del task[module]
        task_file = tmp_path / "remove-swapped.yaml"
        task_file.write_text(yaml.safe_dump(remove_tasks, sort_keys=False))
    if swaps:
        remove_tasks = _swap_modules(remove_tasks, swaps)
        task_file = tmp_path / "remove-swapped.yaml"
        task_file.write_text(yaml.safe_dump(remove_tasks, sort_keys=False))
    harness = tmp_path / "remove.yaml"
    harness.write_text(
        yaml.safe_dump(
            [
                {
                    "hosts": "localhost",
                    "connection": "local",
                    "gather_facts": False,
                    "vars": {
                        "role_path": str(ROLE),
                        "ansible_facts": {"os_family": "Darwin"},
                    },
                    "vars_files": [
                        str(ROLE / "defaults" / "main.yaml"),
                        str(ROLE / "vars" / "main.yaml"),
                    ],
                    "tasks": [
                        {"ansible.builtin.import_tasks": str(task_file)},
                        {
                            "name": "Assert no package manager was invoked",
                            "ansible.builtin.assert": {
                                "that": [
                                    "git_remove_report is not defined "
                                    "or git_remove_report.skipped"
                                ]
                            },
                        },
                    ],
                }
            ],
            sort_keys=False,
        )
    )
    env = {
        **os.environ,
        "ANSIBLE_BECOME": "false",
        "ANSIBLE_NOCOLOR": "1",
        "ANSIBLE_LOCALHOST_WARNING": "false",
    }
    return subprocess.run(
        [
            "ansible-playbook",
            "-i",
            "localhost,",
            str(harness),
            "-e",
            json.dumps(extra),
            "-e",
            '{"ansible_become": false}',
        ],
        capture_output=True,
        text=True,
        env=env,
        timeout=120,
        check=False,
    )


PPA_TEARDOWN_SWAPS = {
    module: {
        "module": "ansible.builtin.fail",
        "args": {"msg": "ppa-teardown-proof: the teardown guard opened"},
    }
    for module in (
        "ansible.builtin.deb822_repository",
        "ansible.builtin.file",
        "ansible.builtin.find",
    )
}


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
@pytest.mark.parametrize(
    ("extra", "reason"),
    [
        ({"git_remove_package": False}, "opt-in"),
        (
            {
                "git_remove_package": True,
                "ansible_facts": {"os_family": "Darwin"},
            },
            "requires_map",
        ),
        (
            {
                "git_remove_package": True,
                "requires_map": {"git": ["gita"]},
                "ansible_facts": {"os_family": "Darwin"},
            },
            "gita",
        ),
    ],
    ids=["default-off", "missing-index", "required-by-another-topic"],
)
def test_remove_declines_safely(tmp_path, extra, reason):
    result = _run_remove(tmp_path, extra)
    assert result.returncode == 0, result.stdout + result.stderr
    assert reason in result.stdout, result.stdout
    assert "changed=0" in result.stdout


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
def test_remove_keeps_git_on_an_unsupported_os(tmp_path):
    result = _run_remove(
        tmp_path,
        {
            "git_remove_package": True,
            "requires_map": {},
            "ansible_facts": {"os_family": "Unsupported"},
        },
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "changed=0" in result.stdout


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
def test_remove_relents_only_with_opt_in_and_an_empty_dependency_index(tmp_path):
    result = _run_remove(
        tmp_path,
        {
            "git_remove_package": True,
            "requires_map": {},
            "ansible_facts": {"os_family": "Darwin"},
        },
        replacement_module="ansible.builtin.fail",
    )
    assert result.returncode != 0, "the guarded package removal did not relent"
    assert "remove-git-package-proof" in result.stdout + result.stderr
    assert "not os_family" not in result.stdout + result.stderr


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
def test_ppa_teardown_declines_outside_the_ubuntu_family(tmp_path):
    # Debian proper: the PPA teardown skips; the package tasks stay behind
    # their own gates and nothing runs.
    result = _run_remove(
        tmp_path,
        {
            "git_remove_package": False,
            "ansible_facts": {
                "os_family": "Debian",
                "distribution": "Debian",
                "distribution_release": "bookworm",
            },
        },
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "changed=0" in result.stdout


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
def test_ppa_teardown_proceeds_inside_the_ubuntu_family(tmp_path):
    # Pop!_OS: the teardown guard opens. The gated package tasks stay out of
    # the way (git_remove_package defaults off), so the first task to open is
    # the teardown itself — its marker aborts the play there.
    result = _run_remove(
        tmp_path,
        {
            "git_remove_package": False,
            "ansible_facts": {
                "os_family": "Debian",
                "distribution": "Pop!_OS",
                "distribution_release": "jammy",
            },
        },
        swaps=PPA_TEARDOWN_SWAPS,
    )
    output = result.stdout + result.stderr
    assert result.returncode != 0, "the teardown guard did not open"
    assert "ppa-teardown-proof" in output, output


def test_dot134_retains_only_git_ai_and_shell_integration():
    task = next((PAYLOAD_ROOT.parent / "backlog" / "tasks").glob("dot-134 -*"))
    description = task.read_text()
    assert "git-ai" in description
    assert "shell integration" in description
    assert "Git config is not managed at all today" not in description
    assert "no `dot_gitconfig` in the source" not in description
