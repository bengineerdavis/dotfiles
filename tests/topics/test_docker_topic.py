"""Docker's deb822 source: delegated to the shared macro (DOT-509).

DOT-509 extracted the deb822 pattern apps/git landed as the reference
(PR #256) into roles/deb822_repo, and docker is the proof consumer: the
hand-written block this file used to test task-by-task is now one
import_role call per lifecycle half. The macro's own mechanics — the key
fetch and its rotation/outage contract, the dearmour, the
install_python_debian flag, the positive distribution allow-list, the
offline both-halves teardown — are owned by test_deb822_repo_role.py,
which executes them with module doubles; this file pins the caller side of
the contract: what docker passes, that it passes it through the real role
path, and that the distribution scope this topic declares governs BOTH the
repository tasks and the package install — on Linux Mint neither opens
(exercised through the real caller), while on an allowed distribution the
package install does.

Fresh-install and VM e2e classes are not exercised here: the macro suite's
doubles own the add direction, and apps/docker has no molecule scenario —
the gap is named rather than skipped silently.
"""

from __future__ import annotations

import shutil

import pytest

# pyrefly: ignore [missing-import]
from payload_seam import PAYLOAD_ROOT

DOTFILES = PAYLOAD_ROOT / "dotfiles"
ROLE = DOTFILES / "apps" / "docker"
MACRO = DOTFILES / "roles" / "deb822_repo"
POP_FACTS = {
    "os_family": "Debian",
    "distribution": "Pop!_OS",
    "distribution_release": "jammy",
}
MINT_FACTS = {
    "os_family": "Debian",
    "distribution": "Linux Mint",
    "distribution_release": "xia",
}
DARWIN_FACTS = {
    "os_family": "Darwin",
    "distribution": "MacOS",
    "distribution_release": "26.1",
}


def _macro_import(tasks: list[dict]) -> dict:
    imports = [
        task
        for task in tasks
        if "ansible.builtin.import_role" in task
        and "deb822_repo" in str(task["ansible.builtin.import_role"].get("name", ""))
    ]
    assert len(imports) == 1, [task.get("name") for task in imports]
    return imports[0]


def test_install_delegates_to_the_shared_macro(deb822_tasks):
    # The caller contract: the exact role path (a typo here would surface
    # only at parse time on a real run, so the referenced role's existence
    # is pinned too), the repo identity and URI docker actually serves, and
    # the allow-list — one shared variable governs the repo tasks and the
    # package install, so a declined distribution never reaches an apt
    # request for packages that repo alone supplies.
    tasks = deb822_tasks(ROLE / "tasks" / "install.yaml")
    imp = _macro_import(tasks)
    assert imp["ansible.builtin.import_role"]["name"] == "roles/deb822_repo"
    assert (MACRO / "tasks" / "main.yaml").exists(), "the referenced role must exist"
    passed = imp["vars"]
    assert passed["deb822_repo_name"] == "docker"
    assert passed["deb822_repo_state"] == "present"
    assert passed["deb822_repo_distributions"] == "{{ docker_apt_distributions }}"
    assert "download.docker.com" in passed["deb822_repo_key_url"], passed
    assert "docker_apt_distro" in passed["deb822_repo_uris"], passed
    assert passed["deb822_repo_components"] == ["stable"], passed
    assert "docker_apt_arch" in passed["deb822_repo_architectures"], passed
    assert "distribution_release" in str(passed["deb822_repo_suites"]), passed
    vars_text = (ROLE / "vars" / "main.yaml").read_text()
    assert 'docker_apt_distributions: [Debian, Ubuntu, "Pop!_OS"]' in vars_text
    install = next(task for task in tasks if "ansible.builtin.apt" in task)
    when_text = str(install["when"])
    assert "docker_apt_distributions" in when_text, install["name"]
    # No deb822 task remains inline in the caller — the macro owns the
    # module and with it the install_python_debian flag (asserted there).
    assert not any("ansible.builtin.deb822_repository" in t for t in tasks)


def test_remove_delegates_to_the_shared_macro(deb822_tasks):
    # The absent half: the caller passes only identity, scope, and state —
    # the derived paths (docker.sources, docker.list, docker.gpg, docker.asc)
    # come from the macro's defaults, byte-identical to what the
    # hand-written block wrote. The package removal keeps the broad
    # Debian-family gate: teardown must clean up what an older allow-list
    # installed.
    tasks = deb822_tasks(ROLE / "tasks" / "remove.yaml")
    imp = _macro_import(tasks)
    assert imp["vars"]["deb822_repo_name"] == "docker"
    assert imp["vars"]["deb822_repo_state"] == "absent"
    assert imp["vars"]["deb822_repo_distributions"] == "{{ docker_apt_distributions }}"
    assert not any("deb822_repository" in t for t in tasks)
    apt = next(task for task in tasks if "ansible.builtin.apt" in task)
    assert apt["when"] == "ansible_facts['os_family'] == 'Debian'", apt["name"]


def test_check_mode_contract_is_documented():
    # The fail-loud check-mode contract's documentation moved with the
    # mechanism: the macro's task file carries it beside the task and the
    # macro README names it; the topic README keeps the operator-facing
    # statement and points at the macro. No silent divergence either way.
    install_text = (ROLE / "tasks" / "install.yaml").read_text()
    assert "roles/deb822_repo" in install_text
    readme = (ROLE / "README.md").read_text()
    assert "check mode" in readme
    assert "fail-loud" in readme
    assert "deb822_repo" in readme
    macro_readme = (MACRO / "README.md").read_text()
    assert "check mode" in macro_readme
    assert "fail-loud" in macro_readme


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
def test_darwin_runs_nothing_through_the_real_caller(
    tmp_path, deb822_tasks, deb822_runner
):
    # The skip direction executed through the real caller: the import
    # resolves (roles_path), the caller's preflights pass — they are
    # caller-contract checks, not host checks — and every macro task skips
    # on Darwin facts, so nothing is fetched, dearmoured, or written
    # (changed=0). The open direction through this same caller is proven by
    # ansible-lint's syntax check plus the macro suite's behavioral guard
    # tests; a Debian-facts run here would fetch the real key.
    imp = _macro_import(deb822_tasks(ROLE / "tasks" / "install.yaml"))
    result = deb822_runner(ROLE, DARWIN_FACTS, [imp], roles_path=DOTFILES)
    output = result.stdout + result.stderr
    assert result.returncode == 0, output
    assert "changed=0" in output, output


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
def test_mint_opens_neither_the_repo_nor_the_package_install(
    tmp_path, deb822_tasks, deb822_runner
):
    # The full install caller on Linux Mint facts (roborev finding 2165/2):
    # the macro's allow-list declines every repository task AND the
    # package-install task — sharing docker_apt_distributions — skips with
    # them, so a fresh Mint host fails nowhere: nothing is fetched, no apt
    # request for docker-ce goes out without the repository that supplies
    # it, and the run converges as an honest no-op (changed=0).
    tasks = deb822_tasks(ROLE / "tasks" / "install.yaml")
    result = deb822_runner(ROLE, MINT_FACTS, tasks, roles_path=DOTFILES)
    output = result.stdout + result.stderr
    assert result.returncode == 0, output
    assert "changed=0" in output, output


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
def test_an_allowed_distribution_opens_the_package_install(
    tmp_path, deb822_tasks, deb822_runner, deb822_swap
):
    # The open direction of the shared scope gate, on Pop!_OS facts: the
    # package-install task opens — the apt marker carrying the task's own
    # when fires. The macro's internals are deliberately not part of this
    # run: a module double cannot reach inside an import_role (the swap
    # applies to the caller's own tasks), and the real module would write
    # the machine's sources.list.d — the repo tasks' behavior is the macro
    # suite's domain, proven there with the caller vars this file pins.
    apt = next(
        task
        for task in deb822_tasks(ROLE / "tasks" / "install.yaml")
        if "ansible.builtin.apt" in task
    )
    region = deb822_swap(
        [apt],
        "Install Docker engine",
        "ansible.builtin.apt",
        "ansible.builtin.fail",
        {"msg": "apt-proof: the package install opened"},
    )
    region[0]["when"] = apt["when"]  # the gate travels at task level
    result = deb822_runner(ROLE, POP_FACTS, region)
    output = result.stdout + result.stderr
    assert result.returncode != 0, output
    assert "apt-proof" in output, output
