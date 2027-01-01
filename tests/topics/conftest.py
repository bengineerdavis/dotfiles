"""Shared harness for the deb822 topic suites (docker, mise; git migrates later).

The DOT-529 review found the harness runner existing once per topic test
file: test_git_topic.py's richer runner, then near-verbatim copies in
test_docker_topic.py and test_mise_topic.py that had already drifted from
it. This conftest owns the shared shape — task-file loading and the local
harness run — so the next deb822 topic does not grow a fourth copy. The
git topic's runner carries swaps/final_asserts/extra that these two
consumers do not use; it migrates onto this conftest when DOT-509's macro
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
    """

    def run(
        role: pathlib.Path,
        facts: dict,
        tasks_override: list[dict],
    ) -> subprocess.CompletedProcess:
        slug = role.name
        task_file = tmp_path / f"override-{slug}.yaml"
        task_file.write_text(yaml.safe_dump(tasks_override, sort_keys=False))
        harness = tmp_path / f"harness-{slug}.yaml"
        harness.write_text(
            yaml.safe_dump(
                [
                    {
                        "hosts": "localhost",
                        "connection": "local",
                        "gather_facts": False,
                        "vars": {"role_path": str(role), "ansible_facts": facts},
                        "vars_files": [
                            str(role / "defaults" / "main.yaml"),
                            str(role / "vars" / "main.yaml"),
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

    return run
