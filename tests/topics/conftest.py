"""Shared harness for the deb822 suites (docker, mise, roles/deb822_repo).

The DOT-529 review found the harness runner existing once per topic test
file: test_git_topic.py's richer runner, then near-verbatim copies in
test_docker_topic.py and test_mise_topic.py that had already drifted from
it. This conftest owns the shared shape — task-file loading and the local
harness run — so the next deb822 consumer does not grow a fourth copy. The
git topic's runner carries swaps/final_asserts/extra that these consumers
do not use; it migrates onto this conftest when DOT-509's macro
work touches that file.

These are fixtures rather than importable helpers because harnesses cannot
import conftest modules by name (pytest imports every conftest as the flat
module `conftest`; see tests/conftest.py's payload_seam note).

The contract both consumers rely on: run REAL task lists against localhost
with module doubles, become disabled, facts injected, defaults and vars
loaded, and no network or escalation.
"""

from __future__ import annotations

import os
import pathlib
import subprocess
from collections.abc import Callable

import pytest
import yaml


@pytest.fixture
def deb822_tasks() -> Callable[[pathlib.Path], list[dict]]:
    """Load an Ansible task file, asserting it parses to a task list."""

    def load(path: pathlib.Path) -> list[dict]:
        loaded = yaml.safe_load(path.read_text())
        assert loaded is None or isinstance(loaded, list), f"invalid task file {path}"
        return loaded or []

    return load


@pytest.fixture
def deb822_runner(tmp_path: pathlib.Path) -> Callable[..., subprocess.CompletedProcess]:
    """Run a task list in a harness playbook against localhost.

    Mirrors test_git_topic.py's runner: become disabled, facts injected,
    the role's defaults and vars loaded, no network and no escalation.
    tasks_override is required and always materialized — an ignored
    override would run the whole real task file instead.

    extra injects caller-level vars as harness play vars: they override the
    role's defaults but lose to a caller's own `vars:` on an import_role —
    which is exactly the precedence a test of a macro-calling role needs.
    roles_path, when given, is exported as ANSIBLE_ROLES_PATH so an
    import_role inside the override resolves (the macro suite proves the
    docker caller this way). vars/main.yaml is loaded only when the role
    has one — roles/deb822_repo carries defaults only.

    with_defaults=False skips vars_files entirely, for tests that pass the
    complete caller var set via extra: vars_files outrank play vars, so
    loading the macro's own defaults through vars_files would defeat the
    extra overrides of its derived paths (the caller-in-production shape —
    caller vars over role defaults — is preserved instead).
    """

    def run(
        role: pathlib.Path,
        facts: dict,
        tasks_override: list[dict],
        extra: dict | None = None,
        roles_path: pathlib.Path | None = None,
        with_defaults: bool = True,
    ) -> subprocess.CompletedProcess:
        slug = role.name
        task_file = tmp_path / f"override-{slug}.yaml"
        task_file.write_text(yaml.safe_dump(tasks_override, sort_keys=False))
        harness = tmp_path / f"harness-{slug}.yaml"
        play_vars: dict = {"role_path": str(role), "ansible_facts": facts}
        if extra:
            play_vars.update(extra)
        vars_files = []
        if with_defaults:
            vars_files.append(str(role / "defaults" / "main.yaml"))
            if (role / "vars" / "main.yaml").exists():
                vars_files.append(str(role / "vars" / "main.yaml"))
        harness.write_text(
            yaml.safe_dump(
                [
                    {
                        "hosts": "localhost",
                        "connection": "local",
                        "gather_facts": False,
                        "vars": play_vars,
                        "vars_files": vars_files,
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
        if roles_path is not None:
            env["ANSIBLE_ROLES_PATH"] = str(roles_path)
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

    return run
