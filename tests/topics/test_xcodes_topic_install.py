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
import textwrap

import pytest
import yaml

# pyrefly: ignore [missing-import]
from payload_seam import PAYLOAD_ROOT

DOTFILES = PAYLOAD_ROOT / "dotfiles"
ROLE = DOTFILES / "apps" / "xcodes"

ANSIBLE = shutil.which("ansible-playbook")

# The fake xcodes: a stdlib script that records each invocation as a JSON
# line in $XCODES_LOG and answers from $XCODES_FAKE_STATE (a JSON file the
# test writes: installed versions, rc overrides). Written by the fixture.
FAKE_XCODES = textwrap.dedent(
    """\
    #!/usr/bin/env python3
    import json, os, sys
    log = os.environ["XCODES_LOG"]
    state = json.load(open(os.environ["XCODES_FAKE_STATE"]))
    with open(log, "a") as fh:
        fh.write(json.dumps({"argv": sys.argv[1:]}) + "\\n")
    argv = sys.argv[1:]
    if argv[:1] == ["installed"]:
        versions = state.get("installed", [])
        selected = state.get("selected", "")
        for v in versions:
            line = f"{v} (build) [Apple Silicon]"
            if v == selected:
                line += " (Selected)"
            print(line + "\\t/Fake/Applications/Xcode-" + v + ".app")
        sys.exit(0)
    if argv[:1] == ["download"]:
        version = argv[1]
        # Simulate the .xip landing in the archive dir.
        xip = os.path.join(
            os.environ["XCODES_ARCHIVE_DIR"], f"Xcode-{version}+fake.xip"
        )
        open(xip, "w").close()
        sys.exit(state.get("download_rc", 0))
    if argv[:1] == ["install"]:
        rc = state.get("install_rc", 0)
        if "needs-2fa" in argv or rc != 0:
            print(
                "Enter the 6 digit code from one of your trusted devices:",
                file=sys.stderr,
            )
        else:
            state.setdefault("installed", []).append(argv[1])
            json.dump(state, open(os.environ["XCODES_FAKE_STATE"], "w"))
        sys.exit(rc)
    if argv[:1] == ["select"]:
        state["selected"] = argv[1]
        json.dump(state, open(os.environ["XCODES_FAKE_STATE"], "w"))
        sys.exit(state.get("select_rc", 0))
    if argv[:1] == ["uninstall"]:
        sys.exit(state.get("uninstall_rc", 0))
    sys.exit(64)
    """
)


@pytest.fixture()
def fake_xcodes(tmp_path, monkeypatch):
    """A PATH-shimmed fake xcodes with a per-test state file and log."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    fake_apps = tmp_path / "Fake" / "Applications"
    fake_apps.mkdir(parents=True)
    shim = bin_dir / "xcodes"
    shim.write_text(FAKE_XCODES)
    shim.chmod(0o755)
    state = tmp_path / "state.json"
    log = tmp_path / "calls.log"
    archive = tmp_path / "Archives" / "xcode"
    archive.mkdir(parents=True)
    state.write_text(json.dumps({"installed": [], "selected": ""}))
    monkeypatch.setenv("PATH", f"{bin_dir}:{os.environ['PATH']}")
    monkeypatch.setenv("XCODES_LOG", str(log))
    monkeypatch.setenv("XCODES_FAKE_STATE", str(state))
    monkeypatch.setenv("XCODES_ARCHIVE_DIR", str(archive))
    return {
        "state": state,
        "log": log,
        "archive": archive,
        "calls": lambda: [
            json.loads(line)["argv"] for line in log.read_text().splitlines()
        ],
    }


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
