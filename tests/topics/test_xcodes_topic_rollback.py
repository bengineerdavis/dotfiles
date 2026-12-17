"""Seam 4: the rollback choice — return to the retained version.

Runs the role's rollback task file against the fake xcodes. The choice is
author-approved (2026-12-14): restore the retained version from its
archived .xip (xcodes install --path), or reinstall the last-installed
version. The fake records which path the role asked for; the archive's
presence decides which path is even possible.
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


def _run_rollback(tmp_path, fake, extra: dict) -> subprocess.CompletedProcess:
    """Run the rollback task file with the retained version selected."""
    assert ANSIBLE is not None, "ansible-playbook must be on PATH to run rollback.yaml"
    harness = tmp_path / "rollback.yaml"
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
                        "xcodes_previous_version": "27.1",
                        "xcodes_directory": str(fake["apps"]),
                        "xcodes_archive_dir": str(fake["archive"]),
                        "xcodes_select_uses_become": False,
                    },
                    "tasks": [
                        {
                            "ansible.builtin.import_tasks": str(
                                ROLE / "tasks" / "rollback.yaml"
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
        "PATH": os.environ["PATH"],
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
def test_rollback_restores_from_the_retained_xip(tmp_path, fake_xcodes):
    """With the previous pin's .xip in the archive dir, rollback reinstalls
    from it — no Apple download, no auth needed (Gaige's cache pattern).
    """
    (fake_xcodes["archive"] / "Xcode-27.0+27A266a.xip").write_text("")
    result = _run_rollback(
        tmp_path,
        fake_xcodes,
        {"xcodes_rollback": "retained", "xcodes_rollback_pin": "27.0"},
    )
    assert result.returncode == 0, result.stdout + result.stderr
    calls = fake_xcodes["calls"]()
    install_calls = [c for c in calls if c and c[0] == "install"]
    assert install_calls, "rollback must run an install"
    assert any("--path" in c for c in install_calls), install_calls
    state = json.loads(fake_xcodes["state"].read_text())
    assert state.get("selected") == "27.0", state


@pytest.mark.skipif(ANSIBLE is None, reason="ansible-playbook not on PATH")
def test_rollback_without_an_archive_reports_and_installs_fresh(tmp_path, fake_xcodes):
    """No retained .xip → the rollback still works, but says loudly that it
    had to download from Apple instead of restoring the local archive.
    """
    result = _run_rollback(
        tmp_path,
        fake_xcodes,
        {"xcodes_rollback": "retained", "xcodes_rollback_pin": "27.0"},
    )
    assert result.returncode == 0, result.stdout + result.stderr
    out = result.stdout + result.stderr
    assert "no archive" in out.lower(), out
    calls = fake_xcodes["calls"]()
    assert any(c and c[0] == "install" for c in calls), calls


@pytest.mark.skipif(ANSIBLE is None, reason="ansible-playbook not on PATH")
def test_rollback_refuses_without_an_explicit_choice(tmp_path, fake_xcodes):
    """Rollback is a deliberate act: a bare --tags rollback with no vars
    must still PRINT the decline (review 197 finding 3 — silence at rc 0
    is a defect) and call nothing.
    """
    result = _run_rollback(tmp_path, fake_xcodes, {})
    assert result.returncode == 0, result.stdout + result.stderr
    out = result.stdout + result.stderr
    assert "decline while the opt-in is incomplete" in out, out
    assert "xcodes_rollback_pin" in out, out
    calls = fake_xcodes["calls"]()
    verbs = [c[0] for c in calls if c]
    assert "install" not in verbs, verbs
    assert "select" not in verbs, verbs


@pytest.mark.skipif(ANSIBLE is None, reason="ansible-playbook not on PATH")
def test_rollback_reports_the_human_command_when_the_restore_fails(
    tmp_path, fake_xcodes
):
    """A failed restore must not fall through to a cryptic select failure
    (roborev review 186, finding 9): the fallback names the exact command.
    """
    fake_xcodes["state"].write_text(json.dumps({"installed": [], "install_rc": 1}))
    (fake_xcodes["archive"] / "Xcode-27.0+27A266a.xip").write_text("")
    result = _run_rollback(
        tmp_path,
        fake_xcodes,
        {"xcodes_rollback": "retained", "xcodes_rollback_pin": "27.0"},
    )
    assert result.returncode != 0, "a failed restore must stop the run"
    out = result.stdout + result.stderr
    assert "xcodes install 27.0" in out, out
    assert "2FA" in out, out


@pytest.mark.skipif(ANSIBLE is None, reason="ansible-playbook not on PATH")
def test_rollback_decline_without_the_pin_var(tmp_path, fake_xcodes):
    """Rollback with xcodes_rollback but no pin var declines (review 195
    finding 1): xcodes_version always resolves from defaults, so the pin
    comes from its own var — passing only xcodes_rollback must NOT
    silently install the default pin.
    """
    result = _run_rollback(tmp_path, fake_xcodes, {"xcodes_rollback": "retained"})
    assert result.returncode == 0, result.stdout + result.stderr
    out = result.stdout + result.stderr
    # The decline task runs (its name is in the output) and nothing else does.
    # The decline task runs; the contract is no xcodes CALLS (checked
    # below), not an exact task count — the report tasks' when-gates
    # evolve and counting ok=N would churn with them.
    assert "decline while the opt-in is incomplete" in out, out
    calls = fake_xcodes["calls"]()
    assert not any(c and c[0] == "install" for c in calls), calls
    assert not any(c and c[0] == "select" for c in calls), calls


@pytest.mark.skipif(ANSIBLE is None, reason="ansible-playbook not on PATH")
def test_rollback_opt_out_spelling_declines(tmp_path, fake_xcodes):
    """Review 205 finding 2: -e xcodes_rollback=false is an opt-OUT — the
    | bool gate treats it as absent so the run declines loudly instead of
    enabling the rollback (the length check let it through)."""
    result = _run_rollback(
        tmp_path,
        fake_xcodes,
        {"xcodes_rollback": "false", "xcodes_rollback_pin": "27.0"},
    )
    assert result.returncode == 0, result.stdout + result.stderr
    out = result.stdout + result.stderr
    assert "decline while the opt-in is incomplete" in out, out
    assert "not the opt-in value" in out, out
    calls = fake_xcodes["calls"]()
    assert not any(c and c[0] == "install" for c in calls), calls
    assert not any(c and c[0] == "select" for c in calls), calls


@pytest.mark.skipif(ANSIBLE is None, reason="ansible-playbook not on PATH")
def test_rollback_on_a_clt_selected_machine_skips_select_loudly(tmp_path, fake_xcodes):
    """Review 205 finding 3: a rollback on a CLT-selected machine must NOT
    sudo over the CLT selection — the same guard as upgrade.yaml — and
    must report the CLT state with the deliberate override command."""
    (fake_xcodes["archive"] / "Xcode-27.0+27A266a.xip").write_text("")
    # The fake xcode-select answers /Fakedeveloper when state.selected is
    # empty — that path contains no 'CommandLineTools', so reseed selection
    # semantics via the state file: empty selected + the fixture's CLT
    # fallback prints /Fakedeveloper. This harness pins the CLT case by
    # pointing the fake's no-selection output at CommandLineTools.
    fake_xcodes["state"].write_text(json.dumps({"installed": ["27.0"], "selected": ""}))
    # Write a fixed CLT shim over the fixture's state-driven one.
    bin_dir = tmp_path / "bin"
    (bin_dir / "xcode-select").write_text(
        "#!/bin/sh\n"
        'if [ "$1" = "-p" ]; then echo /Library/Developer/CommandLineTools; exit 0; fi\n'
        "exit 64\n"
    )
    (bin_dir / "xcode-select").chmod(0o755)
    result = _run_rollback(
        tmp_path,
        fake_xcodes,
        {"xcodes_rollback": "retained", "xcodes_rollback_pin": "27.0"},
    )
    assert result.returncode == 0, result.stdout + result.stderr
    out = result.stdout + result.stderr
    assert "Command Line Tools" in out, out
    assert "Override deliberately" in out, out
    calls = fake_xcodes["calls"]()
    verbs = [c[0] for c in calls if c]
    # Review 207 finding 1: the select-only path skips BOTH install
    # branches (installed=["27.0"], target 27.0) — no Apple contact.
    assert "install" not in verbs, verbs
    assert "installed" in verbs, verbs
    # Review 205 finding 3: select is still skipped on the CLT path.
    assert "select" not in verbs, verbs


@pytest.mark.skipif(ANSIBLE is None, reason="ansible-playbook not on PATH")
def test_rollback_skips_the_install_when_the_target_is_installed(tmp_path, fake_xcodes):
    """Review 207 finding 1: superseded .app installs are kept (the README's
    own lifecycle note), so target-already-installed is the common rollback
    case. The run must skip both install branches (no Apple contact) and go
    straight to selection."""
    fake_xcodes["state"].write_text(
        json.dumps({"installed": ["27.0"], "selected": "26.4"})
    )
    (fake_xcodes["archive"] / "Xcode-27.0+27A266a.xip").write_text("")
    result = _run_rollback(
        tmp_path,
        fake_xcodes,
        {"xcodes_rollback": "retained", "xcodes_rollback_pin": "27.0"},
    )
    assert result.returncode == 0, result.stdout + result.stderr
    out = result.stdout + result.stderr
    assert "already installed" in out, out
    calls = fake_xcodes["calls"]()
    verbs = [c[0] for c in calls if c]
    assert "install" not in verbs, verbs
    assert "select" in verbs, verbs
