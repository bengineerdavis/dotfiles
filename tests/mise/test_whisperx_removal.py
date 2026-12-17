"""Retire whisperx without touching real tools.

Real Ansible evaluates the guards; the temporary stub tracks its own
installation state. That temporary state is the only mutation.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess

import pytest

# pyrefly: ignore [missing-import]
from payload_seam import PAYLOAD_ROOT

ROLE = PAYLOAD_ROOT / "dotfiles" / "apps" / "mise"
DOTFILES = ROLE.parent.parent  # home/dotfiles: its ansible.cfg sets the roles path
CONFIG = ROLE / "files" / "config.toml"
ANSIBLE = shutil.which("ansible-playbook") or ""
pytestmark = pytest.mark.skipif(not ANSIBLE, reason="ansible-playbook not on PATH")


def run_removal(
    tmp_path: Path, installed: list[str]
) -> tuple[subprocess.CompletedProcess[str], list[str]]:
    """Run removal against a temporary stub tool inventory."""
    state = tmp_path / "tools.json"
    state.write_text(json.dumps(installed))
    stub_dir = tmp_path / "bin"
    stub_dir.mkdir()
    stub = stub_dir / "mise"
    stub.write_text(
        """#!/usr/bin/env python3
import json
import os
import sys

path = os.environ["STUB_STATE"]
tools = json.loads(open(path).read())
args = sys.argv[1:]
if args[:3] == ["ls", "--installed", "pipx:whisperx"]:
    versions = [
        tool.split("@")[1]
        for tool in tools
        if tool.startswith("pipx:whisperx@")
    ]
    print("\\n".join(versions))
    raise SystemExit(0 if versions else 1)
if args[:2] == ["uninstall", "--all"] and args[2:] == ["pipx:whisperx"]:
    tools = [tool for tool in tools if not tool.startswith("pipx:whisperx@")]
    open(path, "w").write(json.dumps(tools))
    raise SystemExit(0)
raise SystemExit(f"unexpected stub invocation: {args}")
"""
    )
    stub.chmod(0o755)
    play = tmp_path / "play.yaml"
    play.write_text(
        f"""- hosts: localhost
  connection: local
  gather_facts: false
  vars:
    mise_remove_ffmpeg: false
    mise_ffmpeg_never_user_owned: true
  tasks:
    - ansible.builtin.import_tasks: {ROLE}/tasks/remove.yaml
"""
    )
    result = subprocess.run(
        [
            ANSIBLE,
            "-i",
            "localhost,",
            str(play),
            "-e",
            '{"ansible_facts": {"os_family": "Darwin"}}',
        ],
        cwd=tmp_path,
        env={
            **os.environ,
            "PATH": f"{stub_dir}:{os.environ['PATH']}",
            "STUB_STATE": str(state),
        },
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    return result, json.loads(state.read_text())


def test_managed_config_no_longer_requests_whisperx():
    assert '"pipx:whisperx"' not in CONFIG.read_text()


def test_upgrade_removes_only_topic_managed_whisperx(tmp_path):
    original = ["ffmpeg@1", "pipx:whisperx@3.8.5", "pipx:whisperx@3.8.6", "pipx:ruff@1"]
    result, remaining = run_removal(tmp_path, original)
    assert result.returncode == 0, result.stdout + result.stderr
    assert remaining == ["ffmpeg@1", "pipx:ruff@1"]
    assert "changed=1" in result.stdout


def test_missing_whisperx_relents_without_a_change(tmp_path):
    original = ["ffmpeg@1", "pipx:ruff@1"]
    result, remaining = run_removal(tmp_path, original)
    assert result.returncode == 0, result.stdout + result.stderr
    assert remaining == original
    assert "changed=0" in result.stdout


def test_upgrade_tag_selection_reaches_the_retire_tasks():
    # The stub-backed tests above import remove.yaml directly, so they
    # never exercise the role router: a tag regression that drops the
    # retirement from --tags upgrade would stay green. The --list-tasks
    # run below is static: it pins the selection without executing
    # anything.
    result = subprocess.run(
        [
            ANSIBLE,
            "-i",
            "localhost,",
            str(ROLE / "playbook.yaml"),
            "--tags",
            "upgrade",
            "--list-tasks",
        ],
        cwd=DOTFILES,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    listed = result.stdout
    assert "Retire: check for topic-managed whisperx installs" in listed
    assert "Retire: uninstall whisperx without touching shared ffmpeg" in listed
    assert "uninstall ffmpeg" not in listed
