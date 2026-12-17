"""Review 189 finding 1: the selected-toolchain refusal must actually fire.

The previous guard used a regex_search that matches no real xcode-select -p
path (it demanded 'Xcode-<pin>' followed by './' or '/'; real paths continue
'.0…' or '.app'), so the refusal was skipped and the uninstall ran while the
pin was selected — failing open on the destructive path. The test asserting
clause TEXT passed while the guard was dead; these run remove.yaml against
the fake and assert BEHAVIOR: which calls happen under which selection.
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


def _run_remove(tmp_path, fake, extra: dict) -> subprocess.CompletedProcess:
    assert ANSIBLE is not None, "ansible-playbook must be on PATH to run remove.yaml"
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
                        **extra,
                    },
                    "tasks": [
                        {
                            "ansible.builtin.import_tasks": str(
                                ROLE / "tasks" / "remove.yaml"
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
def test_remove_refuses_when_the_pin_is_selected(tmp_path, fake_xcodes):
    """Selected 27.0.0 (pin 27.0) + opt-in → refusal message, NO uninstall
    call. The dead-guard version of this test saw the uninstall run.
    """
    fake_xcodes["state"].write_text(
        json.dumps({"installed": ["27.0"], "selected": "27.0"})
    )
    result = _run_remove(tmp_path, fake_xcodes, {"xcodes_remove_package": True})
    assert result.returncode == 0, result.stdout + result.stderr
    calls = fake_xcodes["calls"]()
    assert not any(c and c[0] == "uninstall" for c in calls), calls
    assert "Select another version first" in result.stdout, result.stdout
    # And no completion report: a 'Removed …' line on the refusal path
    # would tell the operator the destructive op completed (review 193
    # finding 1).
    assert "Removed 27.0 from" not in result.stdout, result.stdout


@pytest.mark.skipif(ANSIBLE is None, reason="ansible-playbook not on PATH")
def test_remove_relents_when_another_version_is_selected(tmp_path, fake_xcodes):
    """Selected 26.4 (pin 27.0) + opt-in → the uninstall call happens."""
    fake_xcodes["state"].write_text(
        json.dumps({"installed": ["26.4", "27.0"], "selected": "26.4"})
    )
    result = _run_remove(tmp_path, fake_xcodes, {"xcodes_remove_package": True})
    assert result.returncode == 0, result.stdout + result.stderr
    calls = fake_xcodes["calls"]()
    assert any(c and c[0] == "uninstall" for c in calls), calls
    # The relent path carries the completion report.
    assert "Removed 27.0 from" in result.stdout, result.stdout


@pytest.mark.skipif(ANSIBLE is None, reason="ansible-playbook not on PATH")
def test_remove_boundary_pin_27_0_does_not_refuse_selected_27_1(tmp_path, fake_xcodes):
    """The boundary property the regex guard claimed: selected 27.1 with
    pin 27.0 must be REMOVABLE (the refusal is for the pin's own minor
    line). Note selected 27.0.1 reduces to pin form 27.0 and IS refused —
    that is the minor-line semantics working, not a bug.
    """
    fake_xcodes["state"].write_text(
        json.dumps({"installed": ["27.0"], "selected": "27.1"})
    )
    result = _run_remove(tmp_path, fake_xcodes, {"xcodes_remove_package": True})
    assert result.returncode == 0, result.stdout + result.stderr
    calls = fake_xcodes["calls"]()
    assert any(c and c[0] == "uninstall" for c in calls), calls
    assert "Select another version first" not in result.stdout, result.stdout


@pytest.mark.skipif(ANSIBLE is None, reason="ansible-playbook not on PATH")
def test_remove_triple_pin_refuses_when_selected(tmp_path, fake_xcodes):
    """Review 198 finding 1: a triple-form pin (27.0.1 — the within-minor
    bump form the pin-semantics comment sanctions) selected and installed
    must be REFUSED, not truncated to '27.0' and uninstalled while
    selected. The fake's xcode-select maps triple selections as-is."""
    fake_xcodes["state"].write_text(
        json.dumps({"installed": ["27.0.1"], "selected": "27.0.1"})
    )
    result = _run_remove(tmp_path, fake_xcodes, {"xcodes_remove_package": True, "xcodes_version": "27.0.1"})
    assert result.returncode == 0, result.stdout + result.stderr
    calls = fake_xcodes["calls"]()
    assert not any(c and c[0] == "uninstall" for c in calls), calls
    assert "Select another version first" in result.stdout, result.stdout


@pytest.mark.skipif(ANSIBLE is None, reason="ansible-playbook not on PATH")
def test_remove_triple_pin_relents_when_not_selected(tmp_path, fake_xcodes):
    """Review 198 finding 1's converse: pin 27.0.1 with 27.0.0 selected
    must relent (the selected toolchain is a different segment)."""
    fake_xcodes["state"].write_text(
        json.dumps({"installed": ["27.0.1"], "selected": "27.0"})
    )
    result = _run_remove(tmp_path, fake_xcodes, {"xcodes_remove_package": True, "xcodes_version": "27.0.1"})
    assert result.returncode == 0, result.stdout + result.stderr
    calls = fake_xcodes["calls"]()
    assert any(c and c[0] == "uninstall" for c in calls), calls


@pytest.mark.skipif(ANSIBLE is None, reason="ansible-playbook not on PATH")
def test_remove_fails_closed_on_an_unparseable_selection(tmp_path, fake_xcodes):
    """Review 207 finding 3: an App-Store-style /Applications/Xcode.app has
    no Xcode-<version> segment, so the parse yields garbage. The guard must
    FAIL CLOSED — refuse the uninstall loudly — instead of counting the
    unparseable selection as 'not the pin'."""
    fake_xcodes["state"].write_text(
        json.dumps({"installed": ["27.0"], "selected": "27.0"})
    )
    bin_dir = tmp_path / "bin"
    (bin_dir / "xcode-select").write_text(
        "#!/bin/sh\n"
        'if [ "$1" = "-p" ]; then echo /Applications/Xcode.app/Contents/Developer; exit 0; fi\n'
        "exit 64\n"
    )
    (bin_dir / "xcode-select").chmod(0o755)
    result = _run_remove(tmp_path, fake_xcodes, {"xcodes_remove_package": True})
    assert result.returncode == 0, result.stdout + result.stderr
    out = result.stdout + result.stderr
    assert "does not parse as an Xcode-<version> layout" in out, out
    calls = fake_xcodes["calls"]()
    assert not any(c and c[0] == "uninstall" for c in calls), calls

