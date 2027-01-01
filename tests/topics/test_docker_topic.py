"""Docker's deb822 source: delegated to the shared macro (DOT-509).

DOT-509 extracted the deb822 pattern apps/git landed as the reference
(PR #256) into roles/deb822_repo, and docker is the proof consumer: the
hand-written block this file used to test task-by-task is now one
import_role call per lifecycle half. The macro's own mechanics — the key
fetch gated on both artifacts absent, the dearmour, the
install_python_debian flag, the positive distribution allow-list, the
offline both-halves teardown — are owned by test_deb822_repo_role.py, which
executes them with module doubles; this file pins the caller side of the
contract: what docker passes, that it passes it through the real role path,
and that a host outside the macro's scope runs nothing.

Covered classes (docs/TOPICS.md § Use and edge-case test classes): the
guard's skip direction through the real caller (executed on Darwin facts —
the open direction and the allow-list's per-distribution behavior live in
the macro suite, where they are caller-agnostic). Fresh-install and VM e2e
classes are not exercised here: the macro suite's doubles own the add
direction, and apps/docker has no molecule scenario — the gap is named
rather than skipped silently.
"""

from __future__ import annotations

import shutil

import pytest

# pyrefly: ignore [missing-import]
from payload_seam import PAYLOAD_ROOT

DOTFILES = PAYLOAD_ROOT / "dotfiles"
ROLE = DOTFILES / "apps" / "docker"
MACRO = DOTFILES / "roles" / "deb822_repo"
DARWIN_FACTS = {"os_family": "Darwin"}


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
    # the allow-list — docker's full family per the vars comment, with
    # Linux Mint declined (its codenames match no suite the repo indexes).
    tasks = deb822_tasks(ROLE / "tasks" / "install.yaml")
    imp = _macro_import(tasks)
    assert imp["ansible.builtin.import_role"]["name"] == "roles/deb822_repo"
    assert (MACRO / "tasks" / "main.yaml").exists(), "the referenced role must exist"
    passed = imp["vars"]
    assert passed["deb822_repo_name"] == "docker"
    assert passed["deb822_repo_state"] == "present"
    assert passed["deb822_repo_distributions"] == ["Debian", "Ubuntu", "Pop!_OS"]
    assert "download.docker.com" in passed["deb822_repo_key_url"], passed
    assert "docker_apt_distro" in passed["deb822_repo_uris"], passed
    assert passed["deb822_repo_components"] == ["stable"], passed
    assert "docker_apt_arch" in passed["deb822_repo_architectures"], passed
    assert "distribution_release" in str(passed["deb822_repo_suites"]), passed
    # No deb822 task remains inline in the caller — the macro owns the
    # module and with it the install_python_debian flag (asserted there).
    assert not any("ansible.builtin.deb822_repository" in t for t in tasks)


def test_remove_delegates_to_the_shared_macro(deb822_tasks):
    # The absent half: the caller passes only identity, scope, and state —
    # the derived paths (docker.sources, docker.list, docker.gpg, docker.asc)
    # come from the macro's defaults, byte-identical to what the
    # hand-written block wrote. The package removal stays the caller's own.
    tasks = deb822_tasks(ROLE / "tasks" / "remove.yaml")
    imp = _macro_import(tasks)
    assert imp["vars"]["deb822_repo_name"] == "docker"
    assert imp["vars"]["deb822_repo_state"] == "absent"
    assert imp["vars"]["deb822_repo_distributions"] == ["Debian", "Ubuntu", "Pop!_OS"]
    assert not any("deb822_repository" in t for t in tasks)
    assert any("ansible.builtin.apt" in t for t in tasks)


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
