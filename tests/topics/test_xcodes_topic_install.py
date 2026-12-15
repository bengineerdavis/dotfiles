"""Seam 3: upgrade decisions — the topic's core verb against a fake xcodes.

Every case runs the role's real task files with a stub `xcodes` first on
PATH that records its invocations and prints canned output. No live
machine state is touched: installs, selects, and rotations all happen
against the fake, and the assertions read what the fake was asked to do.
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

# The fake xcodes shim and its fixture live in tests/topics/conftest.py —
# one definition for every suite in this directory. Do not shadow it here:
# the local copy that used to live in this file drifted from the conftest
# one and silently disabled the conftest fixture for this suite (roborev
# review 186, finding 5).


def _run_install(
    tmp_path, fake, extra: dict, tasks_file: str = "install.yaml"
) -> subprocess.CompletedProcess:
    assert ANSIBLE is not None, "ansible-playbook must be on PATH to run install.yaml"
    harness = tmp_path / "install.yaml"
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
                        "xcodes_directory": str(tmp_path / "Fake" / "Applications"),
                        "xcodes_archive_dir": str(fake["archive"]),
                        "xcodes_state_file": str(
                            tmp_path
                            / ".local"
                            / "state"
                            / "xcodes"
                            / "previous-version"
                        ),
                    },
                    "tasks": [
                        {
                            "ansible.builtin.import_tasks": str(
                                ROLE / "tasks" / tasks_file
                            )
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
    }
    return subprocess.run(
        [
            ANSIBLE,
            "-i",
            "localhost,",
            str(harness),
            "-e",
            json.dumps(extra),
        ],
        capture_output=True,
        text=True,
        env=env,
        timeout=120,
        check=False,
    )


@pytest.mark.skipif(ANSIBLE is None, reason="ansible-playbook not on PATH")
def test_upgrade_noops_when_the_pin_is_present(tmp_path, fake_xcodes):
    """The pinned version installed → xcodes is probed, then nothing happens.

    Regression guard: xcodes prints the full release triple ("27.0.0+27A266a")
    for a pin of "27.0" (measured live 2026-12-14). The first probe matched
    only "^27.0 " and declared 27.0 missing, so the topic re-downloaded 12 GB
    over the existing .xip. The fake now speaks xcodes' real format, so a
    pin-present run must still no-op.
    """
    fake_xcodes["state"].write_text(
        json.dumps({"installed": ["27.0"], "selected": "27.0"})
    )
    result = _run_install(tmp_path, fake_xcodes, {})
    assert result.returncode == 0, result.stdout + result.stderr
    verbs = [call[0] for call in fake_xcodes["calls"]() if call]
    assert "installed" in verbs
    assert "download" not in verbs, "the pin is present; download must not run"
    assert "install" not in verbs, "the pin is present; install must not run"
    assert "changed=0" in result.stdout


@pytest.mark.skipif(ANSIBLE is None, reason="ansible-playbook not on PATH")
def test_install_downloads_then_installs_from_the_xip(tmp_path, fake_xcodes):
    """Missing pin → download into the archive dir, then install --path from
    that .xip (Gaige's cache pattern: rollback needs no re-download).
    """
    result = _run_install(tmp_path, fake_xcodes, {})
    assert result.returncode == 0, result.stdout + result.stderr
    calls = fake_xcodes["calls"]()
    verbs = [call[0] for call in calls if call]
    assert verbs == ["installed", "download", "install"], verbs
    install_call = next(call for call in calls if call and call[0] == "install")
    assert "--no-superuser" in install_call, install_call
    assert any("--path" in part for part in install_call), install_call


@pytest.mark.skipif(ANSIBLE is None, reason="ansible-playbook not on PATH")
def test_install_prints_the_human_command_and_stops_on_2fa_failure(
    tmp_path, fake_xcodes
):
    """No-TTY 2FA (measured live 2026-12-14): the topic prints the exact
    human command and fails — the next run is uninterrupted.
    """
    fake_xcodes["state"].write_text(json.dumps({"installed": [], "install_rc": 1}))
    result = _run_install(tmp_path, fake_xcodes, {})
    assert result.returncode != 0, "the human-only step must stop the run"
    out = result.stdout + result.stderr
    assert "xcodes install 27.0" in out, out
    assert "2FA" in out or "2fa" in out.lower(), out
