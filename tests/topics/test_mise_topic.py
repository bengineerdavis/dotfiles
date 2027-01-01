"""Mise's deb822 source: dependency-aware install on the Debian path.

DOT-529 ports the git topic's settled deb822 pattern (PR #256) onto
apps/mise's install path: the repository task installs the Python `debian`
library on demand, the Darwin (Homebrew) path keeps its own guard, and the
check-mode fail-loud contract is documented beside the task and in the
topic README. Mise's repo teardown does not exist yet — the shared macro
(DOT-509) owns adding it, and the gap is recorded in this topic's README
and changelog rather than only here.

Covered classes (docs/TOPICS.md § Use and edge-case test classes): the
guard opening on Debian and skipping on Darwin (the module-double run over
the real region). Fresh-install, teardown and VM e2e classes are not
exercised here — the repo teardown does not exist yet and belongs to
DOT-509; the gap is named rather than skipped silently.

Mutation provenance: removing install_python_debian fails the flag test.
Removing the repo task's Debian guard makes the darwin-skips run fail by
execution — the region keeps the real task order and the fail marker
fires on Darwin — while debian-opens stays green.
"""

from __future__ import annotations

import pathlib
import shutil

import pytest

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


def test_install_task_installs_the_python_dependency(deb822_tasks):
    # deb822_repository's parser needs the Python `debian` library, absent
    # on a minimal supported host; the module installs it on demand with
    # install_python_debian — without the flag the task fails before the
    # source exists (the gap apps/git measured, roborev job 1679). The
    # per-OS guards stay single-clause: apt is Debian-only, brew Darwin-only.
    tasks = deb822_tasks(ROLE / "tasks" / "install.yaml")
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
    # The beside-task assertions pin stable tokens (the flag name and the
    # check-mode mention) rather than a full sentence, so a reword that
    # keeps the contract documented cannot break the suite silently.
    install_text = (ROLE / "tasks" / "install.yaml").read_text()
    assert "install_python_debian" in install_text
    assert "check mode" in install_text.lower()
    readme = (ROLE / "README.md").read_text()
    assert "check mode" in readme
    assert "fail-loud" in readme


def _repo_region(tasks: list[dict], tmp_path: pathlib.Path) -> list[dict]:
    # The Debian repo region, sliced from the loaded task list so its
    # execution order cannot diverge from the role's real order: the
    # keyrings dir through the apt install. Machine paths are re-pointed
    # into tmp_path, privilege is stripped, and every network or
    # system-touching module is replaced with an observable marker.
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
    tmp_path, facts, expect_open, deb822_tasks, deb822_runner
):
    # The library-less-host repo creation as a module double: on Debian
    # facts the repo task opens with its dependency handling in place (the
    # static test pins the flag; the mutation removing it fails that test);
    # on Darwin facts the apt region this test observes skips entirely —
    # Homebrew's path is outside the region and pinned statically in
    # test_install_task_installs_the_python_dependency. The fail marker
    # makes "opened" observable without touching the machine or the
    # network.
    region = _repo_region(deb822_tasks(ROLE / "tasks" / "install.yaml"), tmp_path)
    result = deb822_runner(ROLE, facts, region)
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
