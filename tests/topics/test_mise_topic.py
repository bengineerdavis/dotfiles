"""Mise's deb822 source: dependency-aware install on the Debian path.

DOT-529 ports the git topic's settled deb822 pattern (PR #256) onto
apps/mise's install path: the repository task installs the Python `debian`
library on demand, the Darwin (Homebrew) path keeps its own guard, and the
check-mode fail-loud contract is documented beside the task and in the
topic README. Mise's repo teardown is the shared macro's job (DOT-509) and
is deliberately not asserted here.

Covered classes (docs/TOPICS.md § Use and edge-case test classes): the
guard opening on Debian and skipping on Darwin (the module-double run).
Fresh-install, teardown and VM e2e classes are not exercised here — the
repo teardown does not exist yet and belongs to DOT-509; the gap is named
rather than skipped silently.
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
ROLE = DOTFILES / "apps" / "mise"
DEBIAN_FACTS = {
    "os_family": "Debian",
    "distribution": "Pop!_OS",
    "distribution_release": "jammy",
}
DARWIN_FACTS = {"os_family": "Darwin"}


def _tasks(path: pathlib.Path) -> list[dict]:
    loaded = yaml.safe_load(path.read_text())
    assert loaded is None or isinstance(loaded, list), f"invalid task file {path}"
    return loaded or []


def test_install_task_installs_the_python_dependency():
    # deb822_repository's parser needs the Python `debian` library, absent
    # on a minimal supported host; the module installs it on demand with
    # install_python_debian — without the flag the task fails before the
    # source exists (the gap apps/git measured, roborev job 1679). The
    # per-OS guards stay single-clause: apt is Debian-only, brew Darwin-only.
    tasks = _tasks(ROLE / "tasks" / "install.yaml")
    deb = next(task for task in tasks if "ansible.builtin.deb822_repository" in task)
    assert (
        deb["ansible.builtin.deb822_repository"].get("install_python_debian") is True
    ), deb["name"]
    assert deb["when"] == "ansible_facts['os_family'] == 'Debian'"
    assert deb["ansible.builtin.deb822_repository"]["state"] == "present"
    brew = next(task for task in tasks if "community.general.homebrew" in task)
    assert brew["when"] == "ansible_facts['os_family'] == 'Darwin'"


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
    tasks_override: list[dict],
) -> subprocess.CompletedProcess:
    """Run a task list in a harness playbook against localhost.

    Mirrors test_git_topic.py's runner: become disabled, facts injected,
    the role's defaults and vars loaded, no network and no escalation. The
    override is always materialized — an ignored override would run the
    whole real task file instead.
    """
    task_file = tmp_path / "override-mise.yaml"
    task_file.write_text(yaml.safe_dump(tasks_override, sort_keys=False))
    harness = tmp_path / "harness-mise.yaml"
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


def _repo_region(tmp_path: pathlib.Path) -> list[dict]:
    # The Debian repo region, sliced from the loaded task list so its
    # execution order cannot diverge from the role's real order: the
    # keyrings dir through the apt install. Machine paths are re-pointed
    # into tmp_path, privilege is stripped, and every network or
    # system-touching module is replaced with an observable marker.
    tasks = _tasks(ROLE / "tasks" / "install.yaml")
    start = next(
        i
        for i, task in enumerate(tasks)
        if "ensure apt keyrings dir" in str(task.get("name", ""))
    )
    end = next(
        i
        for i, task in enumerate(tasks)
        if task.get("name") == "Install mise via apt (Debian)"
    )
    region = tasks[start : end + 1]
    assert len(region) == 4, [task.get("name") for task in region]
    for task in region:
        task.pop("become", None)
        if "ansible.builtin.file" in task:
            task["ansible.builtin.file"] = {
                **task["ansible.builtin.file"],
                "path": str(tmp_path / "keyrings"),
            }
        elif "ansible.builtin.get_url" in task:
            del task["ansible.builtin.get_url"]
            task["ansible.builtin.debug"] = {
                "msg": "mise-key-proof: the key download opened"
            }
        elif "ansible.builtin.deb822_repository" in task:
            del task["ansible.builtin.deb822_repository"]
            task["ansible.builtin.fail"] = {
                "msg": "mise-repo-proof: the repo task opened"
            }
        elif "ansible.builtin.apt" in task:
            del task["ansible.builtin.apt"]
            task["ansible.builtin.debug"] = {
                "msg": "mise-install-proof: the apt install opened"
            }
    return region


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
@pytest.mark.parametrize(
    ("facts", "expect_open"),
    [
        (DEBIAN_FACTS, True),
        (DARWIN_FACTS, False),
    ],
    ids=["debian-opens", "darwin-skips"],
)
def test_repository_task_opens_on_debian_and_skips_on_darwin(
    tmp_path, facts, expect_open
):
    # The library-less-host repo creation as a module double: on Debian
    # facts the repo task opens with its dependency handling in place (the
    # static test pins the flag; the mutation removing it fails that test);
    # on Darwin facts the whole apt region skips and Homebrew's path is the
    # only one. The fail marker makes "opened" observable without touching
    # the machine or the network.
    region = _repo_region(tmp_path)
    result = _run_role_tasks(tmp_path, facts, tasks_override=region)
    output = result.stdout + result.stderr
    if expect_open:
        assert result.returncode != 0, output
        assert "mise-repo-proof" in output, output
        assert (tmp_path / "keyrings").is_dir(), (
            "the keyrings-dir task must really run before the repo task"
        )
    else:
        assert result.returncode == 0, output
        assert "mise-repo-proof" not in output, output
        assert not (tmp_path / "keyrings").exists(), (
            "the apt region must not touch anything on Darwin"
        )
