"""apps/topical's upgrade tier runs only when the tool is already present.

The lifecycle router runs upgrade before install. Before DOT-424 the upgrade
task called `uv tool upgrade topical` unconditionally, so a fresh machine
failed before install could create the tool. These tests execute the real
upgrade task against a fake `uv` on PATH, with no host state touched.

The no-op marker matters in both directions: `uv tool upgrade` prints
"Nothing to upgrade" on stderr, so an expression checking only stdout reports
a change on every repeated provision and breaks Molecule idempotence.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

# pyrefly: ignore [missing-import]
from payload_seam import PAYLOAD_ROOT

DOTFILES = PAYLOAD_ROOT / "dotfiles"
ANSIBLE = shutil.which("ansible-playbook")

FAKE_UV = """#!/usr/bin/env bash
set -euo pipefail
printf '%s\\n' "$*" >> "$UV_STUB_LOG"
if [ "${1:-}" = "tool" ] && [ "${2:-}" = "list" ]; then
  if [ "${UV_STUB_PRESENT:-0}" = "1" ]; then
    echo "topical v0.1.0"
  fi
  exit 0
fi
if [ "${1:-}" = "tool" ] && [ "${2:-}" = "upgrade" ]; then
  if [ "${UV_STUB_PRESENT:-0}" != "1" ]; then
    echo "error: topical is not installed" >&2
    exit 1
  fi
  if [ "${UV_STUB_NOOP:-0}" = "1" ]; then
    echo "Nothing to upgrade" >&2
  else
    echo "Upgraded topical to v0.2.0"
  fi
  exit 0
fi
echo "unexpected uv invocation: $*" >&2
exit 1
"""


def _run_upgrade(
    tmp_path: Path, *, present: bool, noop: bool = False
) -> tuple[subprocess.CompletedProcess[str], str]:
    if ANSIBLE is None:
        pytest.skip("ansible-playbook not installed")

    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    uv = fake_bin / "uv"
    uv.write_text(FAKE_UV, encoding="utf-8")
    uv.chmod(0o755)
    log = tmp_path / "uv-invocations.log"

    if not present:
        expected = "topical_upgrade_result.skipped | default(false)"
    elif noop:
        expected = "not topical_upgrade_result.changed"
    else:
        expected = "topical_upgrade_result.changed"

    playbook = tmp_path / "playbook.yaml"
    playbook.write_text(
        "- hosts: localhost\n"
        "  connection: local\n"
        "  gather_facts: false\n"
        "  vars:\n"
        "    ansible_facts:\n"
        "      env:\n"
        f"        HOME: {tmp_path / 'home'}\n"
        "  tasks:\n"
        "    - ansible.builtin.include_role:\n"
        "        name: apps/topical\n"
        "        tasks_from: upgrade\n"
        "    - ansible.builtin.assert:\n"
        "        that:\n"
        f"          - {expected}\n",
        encoding="utf-8",
    )

    env = os.environ.copy()
    env.update(
        {
            "ANSIBLE_BECOME": "false",
            "ANSIBLE_NOCOLOR": "1",
            "ANSIBLE_LOCALHOST_WARNING": "false",
            "ANSIBLE_ROLES_PATH": str(DOTFILES),
            "PATH": f"{fake_bin}:{os.environ['PATH']}",
            "UV_STUB_LOG": str(log),
            "UV_STUB_PRESENT": "1" if present else "0",
            "UV_STUB_NOOP": "1" if noop else "0",
        }
    )
    result = subprocess.run(
        [ANSIBLE, "-i", "localhost,", str(playbook), "-e", json.dumps({})],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    return result, log.read_text(encoding="utf-8") if log.exists() else ""


def test_upgrade_tier_skips_when_topical_is_absent(tmp_path):
    result, log = _run_upgrade(tmp_path, present=False)
    output = result.stdout + result.stderr

    assert result.returncode == 0, output
    assert "tool list" in log
    assert "tool upgrade" not in log, "upgrade ran although topical is absent"


def test_upgrade_tier_reports_no_change_when_uv_says_nothing_to_upgrade(tmp_path):
    result, log = _run_upgrade(tmp_path, present=True, noop=True)
    output = result.stdout + result.stderr

    assert result.returncode == 0, output
    assert "tool upgrade topical" in log


def test_upgrade_tier_reports_a_change_when_uv_upgrades(tmp_path):
    result, log = _run_upgrade(tmp_path, present=True)
    output = result.stdout + result.stderr

    assert result.returncode == 0, output
    assert "tool upgrade topical" in log
