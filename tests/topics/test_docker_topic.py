"""Docker's deb822 source: dependency-aware install, dependency-free removal.

DOT-529 ports the git topic's settled deb822 pattern (PR #256) onto
apps/docker: the install-path task installs the Python `debian` library on
demand, and the teardown drops the managed source with plain
ansible.builtin.file — offline and dependency-free, so a broken or
unreachable repository never blocks its own removal.

Covered classes (docs/TOPICS.md § Use and edge-case test classes): teardown
reversal and idempotence (the executed removal, twice), and the guard
relenting in both directions (the module-double run). Fresh-install and VM
e2e classes are not exercised here: the module double replaces the one
network-touching task, and apps/docker has no molecule scenario — the gap
is named rather than skipped silently.
"""

from __future__ import annotations

import os
import pathlib
import shutil
import subprocess

import pytest
import yaml

# pyrefly: ignore [missing-import]
from payload_seam import PAYLOAD_ROOT

DOTFILES = PAYLOAD_ROOT / "dotfiles"
ROLE = DOTFILES / "apps" / "docker"
DEBIAN_FACTS = {
    "os_family": "Debian",
    "distribution": "Pop!_OS",
    "distribution_release": "jammy",
}


def _tasks(path: pathlib.Path) -> list[dict]:
    loaded = yaml.safe_load(path.read_text())
    assert loaded is None or isinstance(loaded, list), f"invalid task file {path}"
    return loaded or []


def test_install_task_installs_the_python_dependency():
    # deb822_repository's parser needs the Python `debian` library, absent
    # on a minimal supported host; the module installs it on demand with
    # install_python_debian — without the flag the task fails before the
    # source exists (the gap apps/git measured, roborev job 1679).
    tasks = _tasks(ROLE / "tasks" / "install.yaml")
    deb = next(task for task in tasks if "ansible.builtin.deb822_repository" in task)
    assert (
        deb["ansible.builtin.deb822_repository"].get("install_python_debian") is True
    ), deb["name"]
    assert deb["when"] == "ansible_facts['os_family'] == 'Debian'"
    assert deb["ansible.builtin.deb822_repository"]["state"] == "present"


def test_teardown_is_offline_and_dependency_free():
    # Teardown deliberately does NOT use the deb822 module: removing a
    # broken or unreachable source must be offline-capable and
    # dependency-free (the git topic's teardown doctrine, roborev job
    # 1740). The managed source's path is deterministic — the module
    # writes /etc/apt/sources.list.d/<name>.sources — so a plain file
    # removal targets docker.sources.
    tasks = _tasks(ROLE / "tasks" / "remove.yaml")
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
    install_text = (ROLE / "tasks" / "install.yaml").read_text()
    assert "Check mode is the module's fail-loud contract" in install_text
    readme = (ROLE / "README.md").read_text()
    assert "check mode" in readme
    assert "fail-loud" in readme


def _run_role_tasks(
    tmp_path: pathlib.Path,
    facts: dict,
    tasks_override: list[dict] | None = None,
) -> subprocess.CompletedProcess:
    """Run a task list in a harness playbook against localhost.

    Mirrors test_git_topic.py's runner: become disabled, facts injected,
    the role's defaults and vars loaded, no network and no escalation. An
    override is materialized even without swaps — an ignored override
    would run the whole real task file instead.
    """
    source = (
        tasks_override
        if tasks_override is not None
        else _tasks(ROLE / "tasks" / "remove.yaml")
    )
    task_file = tmp_path / "override-docker.yaml"
    task_file.write_text(yaml.safe_dump(source, sort_keys=False))
    harness = tmp_path / "harness-docker.yaml"
    harness.write_text(
        yaml.safe_dump(
            [
                {
                    "hosts": "localhost",
                    "connection": "local",
                    "gather_facts": False,
                    "vars": {"role_path": str(ROLE), "ansible_facts": facts},
                    "vars_files": [
                        str(ROLE / "defaults" / "main.yaml"),
                        str(ROLE / "vars" / "main.yaml"),
                    ],
                    "tasks": [{"ansible.builtin.import_tasks": str(task_file)}],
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
            '{"ansible_become": false}',
        ],
        capture_output=True,
        text=True,
        env=env,
        timeout=120,
        check=False,
    )


REMOVAL_SEEDS = (
    "/etc/apt/sources.list.d/docker.sources",
    "/etc/apt/sources.list.d/docker.list",
    "/etc/apt/keyrings/docker.gpg",
    "/etc/apt/keyrings/docker.asc",
)


def _removal_region(
    tmp_path: pathlib.Path,
) -> tuple[list[dict], dict[str, pathlib.Path]]:
    # The teardown block from the managed-source drop onward, with every
    # literal machine path re-pointed into tmp_path and privilege stripped —
    # the same shape test_git_topic.py's region helpers use. The apt package
    # removal is excluded: a real run there would uninstall the host's docker.
    tasks = _tasks(ROLE / "tasks" / "remove.yaml")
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
def test_removal_reverses_every_source_offline(tmp_path):
    # The removal direction, executed: the plain-file teardown deletes the
    # managed source, the legacy one-line file, and both key files, with no
    # deb822 module anywhere in the play — no apt operation runs, so a
    # library-less or offline host can always tear its own repo down. A
    # second run is a clean no-op (changed=0), the idempotence class.
    region, seeded = _removal_region(tmp_path)
    for target in seeded.values():
        target.write_text("seeded\n")
    result = _run_role_tasks(tmp_path, DEBIAN_FACTS, tasks_override=region)
    output = result.stdout + result.stderr
    assert result.returncode == 0, output
    for path, target in seeded.items():
        assert not target.exists(), f"{path} must be removed"
    second = _run_role_tasks(tmp_path, DEBIAN_FACTS, tasks_override=region)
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
def test_repository_task_opens_only_on_debian(tmp_path, facts, expect_open):
    # The install direction as a module double: on Debian facts the repo
    # task opens (its guard relents); anywhere else it skips cleanly. The
    # swap replaces the module with a fail marker, so "opened" is
    # observable without touching the machine.
    tasks = _tasks(ROLE / "tasks" / "install.yaml")
    deb = next(task for task in tasks if "ansible.builtin.deb822_repository" in task)
    marker = {
        "name": deb["name"],
        "when": deb["when"],
        "ansible.builtin.fail": {"msg": "docker-repo-proof: the repo task opened"},
    }
    result = _run_role_tasks(tmp_path, facts, tasks_override=[marker])
    output = result.stdout + result.stderr
    if expect_open:
        assert result.returncode != 0, output
        assert "docker-repo-proof" in output, output
    else:
        assert result.returncode == 0, output
        assert "docker-repo-proof" not in output, output
