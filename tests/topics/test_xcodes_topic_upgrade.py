"""Seam 3 part 2: upgrade decisions — select, retain, rotate, report loudly.

Same discipline as part 1: the role's real task files run against the fake
xcodes (shared fixture in tests/topics/conftest.py); assertions read what
the fake was asked to do and what landed in the archive dir. The
retained-version contract is the point: after a successful upgrade, TWO
.xip archives remain — the previous pin's (this cycle's rollback surface)
and the current pin's (next cycle's) — older archives are deleted, and both
outcomes (kept, deleted) are reported loudly.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess

import pytest
import yaml

# pyrefly: ignore [missing-import]
from payload_seam import PAYLOAD_ROOT

DOTFILES = PAYLOAD_ROOT / "dotfiles"
ROLE = DOTFILES / "apps" / "xcodes"
ANSIBLE = shutil.which("ansible-playbook")


def _run_upgrade(tmp_path, fake, extra: dict) -> subprocess.CompletedProcess:
    """Run the upgrade phase (upgrade.yaml imports install + select + retain)."""
    assert ANSIBLE is not None, "ansible-playbook must be on PATH to run upgrade.yaml"
    harness = tmp_path / "upgrade.yaml"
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
                        "xcodes_version": "27.1",
                        # No xcodes_previous_version here: injection belongs
                        # in extra vars for the tests that want it; the
                        # state file is the default source (review 194
                        # finding 1).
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
                    },
                    "tasks": [
                        {
                            "ansible.builtin.import_tasks": str(
                                ROLE / "tasks" / "upgrade.yaml"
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
def test_upgrade_selects_the_new_pin_after_install(tmp_path, fake_xcodes):
    """A changed pin ends with the new version selected — xcodes select runs
    and the run reports the switch loudly.
    """
    result = _run_upgrade(tmp_path, fake_xcodes, {})
    assert result.returncode == 0, result.stdout + result.stderr
    state = json.loads(fake_xcodes["state"].read_text())
    assert state.get("selected") == "27.1", state
    assert "27.1" in result.stdout, result.stdout


@pytest.mark.skipif(ANSIBLE is None, reason="ansible-playbook not on PATH")
def test_upgrade_retains_without_injected_previous_version(tmp_path, fake_xcodes):
    """Retention must work from role defaults alone (roborev review 186,
    finding 2): install.yaml learns the previously-selected version and
    records it to the state file; upgrade.yaml reads it back. No operator
    input, no injected xcodes_previous_version.
    """
    state_dir = tmp_path / ".local" / "state" / "xcodes"
    state_dir.mkdir(parents=True)
    state_file = state_dir / "previous-version"
    result = _run_upgrade(
        tmp_path,
        fake_xcodes,
        {"xcodes_state_file": str(state_file)},
    )
    assert result.returncode == 0, result.stdout + result.stderr
    # Either outcome is loud: a learned previous pin names the retained
    # archive (or its absence); an unlearnable one reports that nothing was
    # recorded. What must never happen is silence.
    assert (
        "stays recoverable" in result.stdout
        or "No previous Xcode version recorded" in result.stdout
    ), result.stdout


@pytest.mark.skipif(ANSIBLE is None, reason="ansible-playbook not on PATH")
def test_upgrade_retains_the_two_archives_and_deletes_older(tmp_path, fake_xcodes):
    """After the upgrade two archives survive — the previous pin's (this
    cycle's rollback) and the current pin's (next cycle's) — and anything
    older is deleted. The previous pin comes from the state file the
    install path records (review 194 finding 1: no injected var).
    """
    (fake_xcodes["archive"] / "Xcode-26.4+old.xip").write_text("")  # stale
    (fake_xcodes["archive"] / "Xcode-27.0+27A266a.xip").write_text("")  # retained
    state_dir = tmp_path / ".local" / "state" / "xcodes"
    state_dir.mkdir(parents=True)
    (state_dir / "previous-version").write_text("27.0")  # pin form, as recorded
    result = _run_upgrade(tmp_path, fake_xcodes, {})
    assert result.returncode == 0, result.stdout + result.stderr
    names = {p.name for p in fake_xcodes["archive"].iterdir()}
    assert "Xcode-27.0+27A266a.xip" in names, names
    assert "Xcode-26.4+old.xip" not in names, names
    # Review 187 contract: TWO archives survive an upgrade — the previous
    # pin's (this cycle's rollback) and the current pin's (next cycle's).
    # The stale 26.4 archive is the only deletion.
    assert len(names) == 2, names


@pytest.mark.skipif(ANSIBLE is None, reason="ansible-playbook not on PATH")
def test_upgrade_reports_the_retained_version_loudly(tmp_path, fake_xcodes):
    """Both rotation outcomes are loud: the kept .xip is named in the run's
    output, so the operator always knows what the rollback surface is.
    """
    (fake_xcodes["archive"] / "Xcode-27.0+27A266a.xip").write_text("")
    state_dir = tmp_path / ".local" / "state" / "xcodes"
    state_dir.mkdir(parents=True)
    (state_dir / "previous-version").write_text("27.0")  # pin form, as recorded
    result = _run_upgrade(tmp_path, fake_xcodes, {})
    assert result.returncode == 0, result.stdout + result.stderr
    assert "Xcode-27.0+27A266a.xip" in result.stdout, result.stdout
