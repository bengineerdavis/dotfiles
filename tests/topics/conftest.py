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
def deb822_swap() -> Callable[..., list[dict]]:
    """Task-targeted module replacement for harness runs.

    Replaces ONE task's module (matched by a name fragment) with another
    module and args — the module-name-keyed swap map test_git_topic.py uses
    cannot give two same-module tasks different replacements (its ordered
    swap maps exist for exactly that reason). Returns the new list; the
    input list is copied per task, never mutated in place.
    """

    def swap(
        tasks: list[dict],
        match: str,
        old: str,
        new: str,
        args: dict,
    ) -> list[dict]:
        out = []
        for task in tasks:
            if match in str(task.get("name", "")):
                task = dict(task)
                task.pop(old, None)
                task[new] = args
            out.append(task)
        return out

    return swap


@pytest.fixture
def deb822_runner(tmp_path: pathlib.Path) -> Callable[..., subprocess.CompletedProcess]:
    """Run a task list in a harness playbook against localhost.

    Mirrors test_git_topic.py's runner: become disabled, facts injected,
    the role's defaults and vars loaded, no network and no escalation.
    tasks_override is required and always materialized — an ignored
    override would run the whole real task file instead.

    extra injects caller-level vars as harness play vars. The role's
    defaults and vars files are read with yaml.safe_load and merged into
    the same play-var space BENEATH extra — not passed as vars_files,
    whose values ansible templates eagerly at play load, which would fix
    the defaults' own references (e.g. the keyring path derived from
    deb822_repo_keyrings_dir) before a caller override could influence
    them. Merged raw, the templates stay lazy and resolve at task time
    through the final var space — the caller-over-defaults precedence a
    macro-calling role needs, with the derivation chaining through
    overrides exactly as it does in production.
    roles_path, when given, is exported as ANSIBLE_ROLES_PATH so an
    import_role inside the override resolves (the macro suite proves the
    docker caller this way).
    """

    def run(
        role: pathlib.Path,
        facts: dict,
        tasks_override: list[dict],
        extra: dict | None = None,
        roles_path: pathlib.Path | None = None,
    ) -> subprocess.CompletedProcess:
        slug = role.name
        task_file = tmp_path / f"override-{slug}.yaml"
        task_file.write_text(yaml.safe_dump(tasks_override, sort_keys=False))
        harness = tmp_path / f"harness-{slug}.yaml"
        play_vars: dict = {"role_path": str(role), "ansible_facts": facts}
        defaults_file = role / "defaults" / "main.yaml"
        if defaults_file.exists():
            play_vars.update(yaml.safe_load(defaults_file.read_text()) or {})
        vars_file = role / "vars" / "main.yaml"
        if vars_file.exists():
            play_vars.update(yaml.safe_load(vars_file.read_text()) or {})
        if extra:
            play_vars.update(extra)
        harness.write_text(
            yaml.safe_dump(
                [
                    {
                        "hosts": "localhost",
                        "connection": "local",
                        "gather_facts": False,
                        "vars": play_vars,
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
