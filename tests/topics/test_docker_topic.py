"""Docker's deb822 source: dependency-aware install, dependency-free removal.

DOT-529 ports the git topic's settled deb822 pattern (PR #256) onto
apps/docker: the install-path task installs the Python `debian` library on
demand, and the teardown drops the managed source with plain
ansible.builtin.file — offline and dependency-free, so a broken or
unreachable repository never blocks its own removal.

Covered classes (docs/TOPICS.md § Use and edge-case test classes): teardown
reversal and idempotence (the executed removal, twice), and the guard
relenting in both directions (the module-double run). Fresh-install and VM
e2e classes are not exercised here: the module double replaces the whole
task file, so neither of install.yaml's network-touching tasks (the key
fetch, the repo task) executes, and apps/docker has no molecule scenario —
the gap is named rather than skipped silently.

Mutation provenance: removing install_python_debian fails the flag test.
Removing the repo task's Debian guard makes the darwin-skips double fail
by execution — the marker carries the task's own guard, so a guardless
marker runs on Darwin — while debian-opens stays green; the guard's
presence is pinned statically in the flag test.
"""

from __future__ import annotations

import pathlib
import shutil

import pytest

# pyrefly: ignore [missing-import]
from payload_seam import PAYLOAD_ROOT

DOTFILES = PAYLOAD_ROOT / "dotfiles"
ROLE = DOTFILES / "apps" / "docker"
DEBIAN_FACTS = {
    "os_family": "Debian",
    "distribution": "Pop!_OS",
    "distribution_release": "jammy",
}


def test_install_task_installs_the_python_dependency(deb822_tasks):
    # deb822_repository's parser needs the Python `debian` library, absent
    # on a minimal supported host; the module installs it on demand with
    # install_python_debian — without the flag the task fails before the
    # source exists (the gap apps/git measured, roborev job 1679).
    tasks = deb822_tasks(ROLE / "tasks" / "install.yaml")
    deb = next(task for task in tasks if "ansible.builtin.deb822_repository" in task)
    assert (
        deb["ansible.builtin.deb822_repository"].get("install_python_debian") is True
    ), deb["name"]
    assert deb["when"] == "ansible_facts['os_family'] == 'Debian'"
    assert deb["ansible.builtin.deb822_repository"]["state"] == "present"


def test_teardown_is_offline_and_dependency_free(deb822_tasks):
    # Teardown deliberately does NOT use the deb822 module: removing a
    # broken or unreachable source must be offline-capable and
    # dependency-free (the git topic's teardown doctrine, roborev job
    # 1740). The managed source's path is deterministic — the module
    # writes /etc/apt/sources.list.d/<name>.sources — so a plain file
    # removal targets docker.sources.
    tasks = deb822_tasks(ROLE / "tasks" / "remove.yaml")
    assert not any("ansible.builtin.deb822_repository" in task for task in tasks), (
        "teardown must not need the deb822 module (offline removal)"
    )
    drop = next(
        task
        for task in tasks
        if "drop Docker's official apt repository" in str(task.get("name", ""))
    )
    assert drop["ansible.builtin.file"] == {
        "path": "/etc/apt/sources.list.d/docker.sources",
        "state": "absent",
    }, drop["name"]
    legacy = next(
        task for task in tasks if "legacy one-line source" in str(task.get("name", ""))
    )
    assert (
        legacy["ansible.builtin.file"]["path"] == "/etc/apt/sources.list.d/docker.list"
    )
    keyring = next(
        task for task in tasks if "official signing key" in str(task.get("name", ""))
    )
    assert keyring["ansible.builtin.file"]["path"] == "/etc/apt/keyrings/docker.gpg"
    asc = next(
        task for task in tasks if "armoured key download" in str(task.get("name", ""))
    )
    assert asc["ansible.builtin.file"]["path"] == "/etc/apt/keyrings/docker.asc"


def test_check_mode_contract_is_documented():
    # The module's fail-loud check-mode contract is documented beside the
    # task AND named in the topic README — no silent divergence (DOT-529).
    # The beside-task assertions pin stable tokens (the flag name and the
    # check-mode mention) rather than a full sentence, so a reword that
    # keeps the contract documented cannot break the suite silently.
    install_text = (ROLE / "tasks" / "install.yaml").read_text()
    assert "install_python_debian" in install_text
    assert "check mode" in install_text.lower()
    readme = (ROLE / "README.md").read_text()
    assert "check mode" in readme
    assert "fail-loud" in readme


REMOVAL_SEEDS = (
    "/etc/apt/sources.list.d/docker.sources",
    "/etc/apt/sources.list.d/docker.list",
    "/etc/apt/keyrings/docker.gpg",
    "/etc/apt/keyrings/docker.asc",
)


def _removal_region(
    tasks: list[dict], tmp_path: pathlib.Path
) -> tuple[list[dict], dict[str, pathlib.Path]]:
    # The teardown block from the managed-source drop onward, with every
    # literal machine path re-pointed into tmp_path and privilege stripped —
    # the same shape test_git_topic.py's region helpers use. The apt package
    # removal is excluded: a real run there would uninstall the host's docker.
    start = next(
        i
        for i, task in enumerate(tasks)
        if "drop Docker's official apt repository" in str(task.get("name", ""))
    )
    region = tasks[start:]
    assert len(region) == 4, [task.get("name") for task in region]
    seeded: dict[str, pathlib.Path] = {}
    for task in region:
        task.pop("become", None)
        file_args = task.get("ansible.builtin.file")
        if isinstance(file_args, dict) and file_args.get("path") in REMOVAL_SEEDS:
            target = tmp_path / pathlib.Path(file_args["path"]).name
            seeded[file_args["path"]] = target
            file_args["path"] = str(target)
    assert len(seeded) == len(REMOVAL_SEEDS), (
        "the region must cover every machine path the teardown owns"
    )
    return region, seeded


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
def test_removal_reverses_every_source_offline(tmp_path, deb822_tasks, deb822_runner):
    # The removal direction, executed: the plain-file teardown deletes the
    # managed source, the legacy one-line file, and both key files, with no
    # deb822 module anywhere in the play — no apt operation runs, so a
    # library-less or offline host can always tear its own repo down. A
    # second run is a clean no-op (changed=0), the idempotence class.
    region, seeded = _removal_region(
        deb822_tasks(ROLE / "tasks" / "remove.yaml"), tmp_path
    )
    for target in seeded.values():
        target.write_text("seeded\n")
    result = deb822_runner(ROLE, DEBIAN_FACTS, region)
    output = result.stdout + result.stderr
    assert result.returncode == 0, output
    for path, target in seeded.items():
        assert not target.exists(), f"{path} must be removed"
    second = deb822_runner(ROLE, DEBIAN_FACTS, region)
    assert second.returncode == 0, second.stdout + second.stderr
    assert "changed=0" in second.stdout, second.stdout


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
@pytest.mark.parametrize(
    ("facts", "expect_open"),
    [
        (DEBIAN_FACTS, True),
        ({"os_family": "Darwin"}, False),
    ],
    ids=["debian-opens", "darwin-skips"],
)
def test_repository_task_opens_only_on_debian(
    tmp_path, facts, expect_open, deb822_tasks, deb822_runner
):
    # The install direction as a module double: on Debian facts the repo
    # task opens (its guard relents); anywhere else it skips cleanly. The
    # swap replaces the module with a fail marker carrying the task's own
    # guard, so "opened" is observable without touching the machine and
    # the skip direction is behavioral. The guard's static pin lives in
    # the flag test.
    tasks = deb822_tasks(ROLE / "tasks" / "install.yaml")
    deb = next(task for task in tasks if "ansible.builtin.deb822_repository" in task)
    marker = {
        "name": deb["name"],
        "ansible.builtin.fail": {"msg": "docker-repo-proof: the repo task opened"},
    }
    if "when" in deb:
        marker["when"] = deb["when"]
    result = deb822_runner(ROLE, facts, [marker])
    output = result.stdout + result.stderr
    if expect_open:
        assert result.returncode != 0, output
        assert "docker-repo-proof" in output, output
    else:
        assert result.returncode == 0, output
        assert "docker-repo-proof" not in output, output
