"""Review 187 regression guards: cross-cycle rotation and recovery select.

Finding 1: the original rotation deleted the current pin's .xip, so the
archive dir emptied across consecutive upgrades and rollback always
degraded to a fresh 12 GB + 2FA download. The two-cycle test below runs
upgrade.yaml twice against one persistent archive dir and state file.

Finding 2: select was gated on pin absence, so a 2FA-recovery re-run
(pin installed, old toolchain selected) skipped selection. The test runs
the install path with the pin present and a different version selected.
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


def _run_phase(
    tmp_path, fake, phase: str, version: str, extra: dict
) -> subprocess.CompletedProcess:
    assert ANSIBLE is not None, "ansible-playbook must be on PATH to run the phase"
    harness = tmp_path / f"{phase}.yaml"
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
                        "xcodes_version": version,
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
                        **extra,
                    },
                    "tasks": [
                        {
                            "ansible.builtin.import_tasks": str(
                                ROLE / "tasks" / f"{phase}.yaml"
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
        [ANSIBLE, "-i", "localhost,", str(harness)],
        capture_output=True,
        text=True,
        env=env,
        timeout=120,
        check=False,
    )


@pytest.mark.skipif(ANSIBLE is None, reason="ansible-playbook not on PATH")
def test_two_consecutive_upgrades_keep_an_archive_alive(tmp_path, fake_xcodes):
    """Cycle 1 upgrades 26.4 -> 27.0 (the retained 27.0 .xip must survive).
    Cycle 2 upgrades 27.0 -> 27.1: the 27.0 .xip is the retained one, the
    27.1 .xip is next cycle's, and both outlive the run.
    """
    # Cycle 0 state: 26.4 selected, the future 27.0 .xip already cached
    # (as it is on this machine today — rescued from Trash 2026-12-14).
    (fake_xcodes["archive"] / "Xcode-27.0+27A266a.xip").write_text("")
    fake_xcodes["state"].write_text(
        json.dumps({"installed": ["26.4"], "selected": "26.4"})
    )

    # Cycle 1: pin 27.0 (already installed by the human's --select run is
    # NOT the case here — installed list says only 26.4, so the topic
    # installs 27.0 from the cached .xip).
    r1 = _run_phase(tmp_path, fake_xcodes, "upgrade", "27.0", {})
    assert r1.returncode == 0, r1.stdout + r1.stderr
    names1 = {p.name for p in fake_xcodes["archive"].iterdir()}
    assert "Xcode-27.0+27A266a.xip" in names1, names1

    # Cycle 2: pin 27.1. The state file now records the previous pin in
    # PIN form ("26.4" — written by cycle 1's learn step, review 190
    # finding 3), so the keep-glob "Xcode-26.4*" MATCHES the stale
    # 26.4-era archive and the delete exercises a real removal. Seed one:
    (fake_xcodes["archive"] / "Xcode-26.4+oldbuild.xip").write_text("")
    r2 = _run_phase(tmp_path, fake_xcodes, "upgrade", "27.1", {})
    assert r2.returncode == 0, r2.stdout + r2.stderr
    names2 = {p.name for p in fake_xcodes["archive"].iterdir()}
    assert "Xcode-27.0+27A266a.xip" in names2, names2
    assert any(name.startswith("Xcode-27.1") for name in names2), names2
    # The stale 26.4 archive was found via the state-file glob and deleted
    # (a real match-and-delete, not a vacuous no-op).
    assert "Xcode-26.4+oldbuild.xip" not in names2, names2
    state = json.loads(fake_xcodes["state"].read_text())
    assert state.get("selected") == "27.1", state


@pytest.mark.skipif(ANSIBLE is None, reason="ansible-playbook not on PATH")
def test_recovery_rerun_selects_the_installed_pin(tmp_path, fake_xcodes):
    """Pin installed but old toolchain selected (the 2FA-recovery state):
    the run must issue the select call and reconcile selection.
    """
    fake_xcodes["state"].write_text(
        json.dumps({"installed": ["27.0"], "selected": "26.4"})
    )
    result = _run_phase(tmp_path, fake_xcodes, "upgrade", "27.0", {})
    assert result.returncode == 0, result.stdout + result.stderr
    calls = fake_xcodes["calls"]()
    assert any(c and c[0] == "select" for c in calls), calls
    state = json.loads(fake_xcodes["state"].read_text())
    assert state.get("selected") == "27.0", state


@pytest.mark.skipif(ANSIBLE is None, reason="ansible-playbook not on PATH")
def test_triple_pin_selected_is_idempotent(tmp_path, fake_xcodes):
    """Review 198 finding 3: with a triple-form pin (27.0.1) installed AND
    selected, a second run must end changed=0 with NO select call — the
    truncation made the gate always-true and fired sudo select every run."""
    fake_xcodes["state"].write_text(
        json.dumps({"installed": ["27.0.1"], "selected": "27.0.1"})
    )
    result = _run_phase(tmp_path, fake_xcodes, "upgrade", "27.0.1", {})
    assert result.returncode == 0, result.stdout + result.stderr
    calls = fake_xcodes["calls"]()
    verbs = [c[0] for c in calls if c]
    assert "select" not in verbs, verbs
    assert "changed=0" in result.stdout, result.stdout
