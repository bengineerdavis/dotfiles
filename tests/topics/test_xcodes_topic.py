"""Seam 2: removal routing — refusals, relenting, and no accidental teardown.

The removal tests execute the role's actual remove.yaml. The refusal checks
leave the uninstall module skipped. The relenting check replaces only that
module in a temporary copy with a fail-if-called marker, proving the guard
opens without touching the live machine — the same discipline
tests/topics/test_git_topic.py established.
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
ROLE = DOTFILES / "apps" / "xcodes"

ANSIBLE = shutil.which("ansible-playbook")


def _tasks(path: pathlib.Path) -> list[dict]:
    loaded = yaml.safe_load(path.read_text())
    assert loaded is None or isinstance(loaded, list), f"invalid task file {path}"
    return loaded or []


def _run_remove(
    tmp_path, extra: dict, *, task_file: pathlib.Path | None = None
) -> subprocess.CompletedProcess:
    assert ANSIBLE is not None, "ansible-playbook must be on PATH to run remove.yaml"
    task_file = task_file or (ROLE / "tasks" / "remove.yaml")
    # A fake xcode-select on PATH: the refusal/relent decision parses the
    # REAL xcode-select -p otherwise, so the test's outcome would depend on
    # the live machine's selection state instead of the seeded extra vars.
    # The shared helper (review 198 finding 5) — one shim definition; this
    # harness needs a FIXED selection (not state-driven), so it writes its
    # own shim text with the seeded version baked in.
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    selected = extra.pop("fake_selected_version", None)
    selected_path = (
        f"/Fake/Applications/Xcode-{selected}.0.app/Contents/Developer"
        if selected
        else "/Library/Developer/CommandLineTools"
    )
    shim = bin_dir / "xcode-select"
    shim.write_text(
        "#!/bin/sh\n"
        'if [ "$1" = "-p" ]; then\n'
        f'  echo "{selected_path}"\n'
        "  exit 0\n"
        "fi\n"
        "exit 64\n"
    )
    shim.chmod(0o755)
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
                        "xcodes_directory": "/Fake/Applications",
                        "xcodes_archive_dir": "/Fake/Archives/xcode",
                        "xcodes_state_file": (
                            str(
                                tmp_path
                                / ".local"
                                / "state"
                                / "xcodes"
                                / "previous-version"
                            )
                        ),
                    },
                    "vars_files": [
                        str(ROLE / "defaults" / "main.yaml"),
                        str(ROLE / "vars" / "main.yaml"),
                    ],
                    "tasks": [
                        {"ansible.builtin.import_tasks": str(task_file)},
                        {
                            "name": "Assert no uninstall ran",
                            "ansible.builtin.assert": {
                                "that": [
                                    "xcodes_uninstall is not defined "
                                    "or xcodes_uninstall.skipped"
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
        "PATH": f"{bin_dir}:{os.environ['PATH']}",
    }
    return subprocess.run(
        [
            ANSIBLE,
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


@pytest.mark.skipif(ANSIBLE is None, reason="ansible-playbook not on PATH")
def test_remove_declines_without_opt_in(tmp_path):
    """No explicit opt-in, no uninstall: the retention contract holds."""
    result = _run_remove(tmp_path, {})
    assert result.returncode == 0, result.stdout + result.stderr
    assert "opt-in" in result.stdout, result.stdout
    assert "changed=0" in result.stdout


@pytest.mark.skipif(ANSIBLE is None, reason="ansible-playbook not on PATH")
def test_remove_relents_only_with_opt_in(tmp_path):
    """With the opt-in the guard opens — proven by a fail-if-called marker,
    never by touching the live machine. The swap targets ONLY the uninstall
    task: swapping the xcode-select -p probe too would abort the play
    before the guard is ever reached, proving nothing (review 196
    finding 4).
    """
    remove_tasks = _tasks(ROLE / "tasks" / "remove.yaml")
    swapped = 0
    for task in remove_tasks:
        cmd = task.get("ansible.builtin.command", {}).get("cmd") or ""
        if "xcodes uninstall" in cmd:
            del task["ansible.builtin.command"]
            task["ansible.builtin.fail"] = {
                "msg": "remove-xcodes-proof: the guard relented"
            }
            swapped += 1
    assert swapped == 1, f"expected exactly one uninstall task, swapped {swapped}"
    task_file = tmp_path / "remove-tasks.yaml"
    task_file.write_text(yaml.safe_dump(remove_tasks, sort_keys=False))
    # Selected 26.4 while pinning 27.0: the relent precondition. The fake
    # xcode-select answers from this seeded value, not the live machine.
    result = _run_remove(
        tmp_path,
        {"xcodes_remove_package": True, "fake_selected_version": "26.4"},
        task_file=task_file,
    )
    assert result.returncode != 0, "the guarded uninstall did not relent"
    assert "remove-xcodes-proof" in result.stdout + result.stderr


@pytest.mark.skipif(ANSIBLE is None, reason="ansible-playbook not on PATH")
def test_remove_refuses_to_uninstall_via_raw_rm(tmp_path):
    """The uninstall goes through xcodes, never a bare delete of the bundle:
    receipt state and Trash semantics belong to Apple's tooling.
    """
    modules = {
        module
        for task in _tasks(ROLE / "tasks" / "remove.yaml")
        for module in task
        if module.startswith(("ansible.builtin.", "community.general."))
    }
    forbidden = {
        "ansible.builtin.file",
        "ansible.builtin.shell",
        "community.general.homebrew",
    }
    assert not (modules & forbidden), (
        f"raw removal modules present: {modules & forbidden}"
    )


def test_rollback_is_wired_into_the_router_with_an_opt_in_tag():
    """The rollback surface must be reachable in production, not only in
    tests: the router imports rollback.yaml under tags [rollback, never]
    (roborev review 186, finding 1).
    """
    imports = {
        task["ansible.builtin.import_tasks"]: task["tags"]
        for task in _tasks(ROLE / "tasks" / "main.yaml")
    }
    assert imports.get("rollback.yaml") == ["rollback", "never"], imports


def test_xcodes_topic_metadata_is_exact():
    """The topic's identity and capability edges, asserted exactly — the
    git-topic metadata pattern (review 197 finding 2: AC #3 names the
    metadata seam but no test read topic.yml).
    """
    metadata = yaml.safe_load((ROLE / "topic.yml").read_text())
    assert metadata == {
        "topic_name": "xcodes",
        "topic_provides": ["xcode"],
        # homebrew declared: Darwin-only topic (the dual-OS caution does
        # not apply) and prerequisites.yaml installs aria2 through brew —
        # the dependency map must see the channel (review 206 finding 4).
        "topic_requires": ["mise", "homebrew"],
        "topic_os": ["Darwin"],
        "topic_tier": "runtime-manager",
    }


def test_mise_entry_is_pinned_and_sole_owner():
    """AC #5's evidence (review 197 finding 2): the mise config carries the
    pinned aqua:XcodesOrg/xcodes entry, exactly once — the topic owns the
    binary's install channel.
    """
    config = (DOTFILES / "apps" / "mise" / "files" / "config.toml").read_text()
    pin_lines = [
        line
        for line in config.splitlines()
        if '"aqua:XcodesOrg/xcodes"' in line and "=" in line
    ]
    assert len(pin_lines) == 1, pin_lines
    assert "2.1.0" in pin_lines[0], pin_lines


def test_remove_refuses_to_delete_the_selected_toolchain(tmp_path):
    """Removing the selected Xcode recreates the Homebrew no-toolchain
    incident (roborev review 186, finding 4): the uninstall must be gated on
    the pin not being selected. Review 189 finding 1 replaced the dead
    regex_search guard with a parsed-pin comparison — the BEHAVIOR tests in
    test_xcodes_topic_remove.py own this contract (refuse when selected,
    relent when not, boundary via the pin form); here we assert only that
    the uninstall is gated on the parsed comparison, not the raw stdout.
    """
    tasks = _tasks(ROLE / "tasks" / "remove.yaml")
    uninstall = next(
        task
        for task in tasks
        if "xcodes uninstall"
        in (task.get("ansible.builtin.command", {}).get("cmd") or "")
    )
    last_when = uninstall["when"][-1]
    assert "xcodes_selected_is_pin" in last_when, last_when
    assert "not" in last_when, last_when


def test_install_fails_loud_when_the_xip_glob_matches_nothing(tmp_path):
    """A silent skip after a 12 GB download wastes the download and lies
    green (roborev review 186, finding 7): matched == 0 must fail the run.
    """
    install_tasks = _tasks(ROLE / "tasks" / "install.yaml")
    names = [next(iter(task)) if len(task) == 1 else None for task in install_tasks]
    assert any(
        "No .xip" in str(task.get("ansible.builtin.fail", {}).get("msg", ""))
        for task in install_tasks
    ), names


def test_install_tag_runs_the_full_path_exactly_once():
    """--tags install must execute probe → install → select (review 191,
    finding 1): the upgrade import carries the install tag, and no
    standalone install import double-fires on provision.
    """
    imports = {
        task["ansible.builtin.import_tasks"]: task["tags"]
        for task in _tasks(ROLE / "tasks" / "main.yaml")
    }
    assert "install" in imports["upgrade.yaml"], imports
    assert "install.yaml" not in imports, imports
    # The select task carries the install tag so the tagged run selects.
    upgrade_tasks = _tasks(ROLE / "tasks" / "upgrade.yaml")
    select = next(
        t
        for t in upgrade_tasks
        if "xcodes select" in (t.get("ansible.builtin.command", {}).get("cmd") or "")
    )
    assert "install" in select.get("tags", []), select


@pytest.mark.skipif(ANSIBLE is None, reason="ansible-playbook not on PATH")
def test_tags_install_runs_probe_and_select_exactly_once(tmp_path, fake_xcodes):
    """The tagged run's BEHAVIOR matches its wiring (review 192, finding 6):
    --tags install executes exactly one installed probe and one select —
    no double-fire, no skipped probe.
    """
    import json as _json

    _ = _tasks  # module assert helpers stay importable for readers
    # Recovery state: pin installed, old toolchain selected — the one case
    # where a --tags install run must issue select (review 187 finding 2).
    fake_xcodes["state"].write_text(
        _json.dumps({"installed": ["27.0"], "selected": "26.4"})
    )
    playbook = _playbook_for(tmp_path, fake_xcodes, extra_vars={})
    env = {
        **os.environ,
        "ANSIBLE_BECOME": "false",
        "ANSIBLE_NOCOLOR": "1",
        "ANSIBLE_LOCALHOST_WARNING": "false",
    }
    result = subprocess.run(
        [
            ANSIBLE or "ansible-playbook",
            "-i",
            "localhost,",
            str(playbook),
            "--tags",
            "install",
        ],
        capture_output=True,
        text=True,
        env=env,
        timeout=120,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    calls = fake_xcodes["calls"]()
    verbs = [c[0] for c in calls if c]
    assert verbs.count("installed") == 1, verbs
    assert verbs.count("select") == 1, verbs
    assert verbs.count("install") == 0, verbs  # pin present


def _playbook_for(tmp_path, fake, extra_vars: dict) -> pathlib.Path:
    """A playbook that runs the role through the router (main.yaml), so tag
    routing is exercised the way a real run routes it.
    """
    assert ANSIBLE is not None, "ansible-playbook must be on PATH for tagged runs"
    harness = tmp_path / "tagged" / "site.yaml"
    harness.parent.mkdir(exist_ok=True)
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
                        "xcodes_version": "27.0",
                        "xcodes_directory": str(fake["apps"]),
                        "xcodes_archive_dir": str(fake["archive"]),
                        "xcodes_state_file": str(
                            tmp_path
                            / ".local"
                            / "state"
                            / "xcodes"
                            / "previous-version"
                        ),
                        "xcodes_select_uses_become": False,
                        **extra_vars,
                    },
                    "tasks": [
                        {
                            "ansible.builtin.import_tasks": str(
                                ROLE / "tasks" / "main.yaml"
                            )
                        },
                    ],
                }
            ],
            sort_keys=False,
        )
    )
    return harness
