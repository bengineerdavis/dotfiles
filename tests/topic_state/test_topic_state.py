"""topic-state records machine-local enablement; absent means enabled.

The path contract is shared with the parent playbook and the
chezmoi opencode template, so these tests pin both resolutions:
XDG_STATE_HOME when set, the ~/.local/state default when not. A
malformed file must fail loud — a silent empty merge would enable
a topic the operator believes is off.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys

import pytest

# pyrefly: ignore [missing-import]
from payload_seam import PAYLOAD_ROOT

SCRIPT = PAYLOAD_ROOT / "dotfiles" / "executable_topic-state"


def run(tmp_path, *args, xdg: bool = True) -> subprocess.CompletedProcess:
    home = tmp_path / "home"
    home.mkdir(exist_ok=True)
    env = dict(os.environ, HOME=str(home))
    if xdg:
        env["XDG_STATE_HOME"] = str(tmp_path / "state")
    else:
        env.pop("XDG_STATE_HOME", None)
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )


def state_file(tmp_path, xdg: bool = True):
    base = tmp_path / "state" if xdg else tmp_path / "home" / ".local" / "state"
    return base / "dotfiles" / "topics.json"


def test_absent_state_means_every_topic_enabled(tmp_path):
    listed = run(tmp_path, "list")
    assert listed.returncode == 0, listed.stderr
    assert listed.stdout.strip() == "none"
    assert not state_file(tmp_path).exists()

    checked = run(tmp_path, "check", "uv")
    assert checked.returncode == 0
    assert "enabled" in checked.stdout


def test_disable_writes_the_shared_path(tmp_path):
    disabled = run(tmp_path, "disable", "uv")
    assert disabled.returncode == 0, disabled.stderr
    data = json.loads(state_file(tmp_path).read_text())
    assert data == {"disabled": ["uv"]}

    listed = run(tmp_path, "list")
    assert listed.stdout.split() == ["uv"]


def test_disable_is_idempotent(tmp_path):
    first = run(tmp_path, "disable", "uv")
    second = run(tmp_path, "disable", "uv")
    assert first.returncode == 0
    assert second.returncode == 0
    assert "already disabled" in second.stdout
    assert json.loads(state_file(tmp_path).read_text()) == {"disabled": ["uv"]}


def test_enable_removes_the_entry_and_is_idempotent(tmp_path):
    run(tmp_path, "disable", "uv")
    enabled = run(tmp_path, "enable", "uv")
    assert enabled.returncode == 0, enabled.stderr
    assert json.loads(state_file(tmp_path).read_text()) == {"disabled": []}
    assert run(tmp_path, "list").stdout.strip() == "none"

    again = run(tmp_path, "enable", "uv")
    assert again.returncode == 0
    assert "already enabled" in again.stdout


def test_enable_clears_a_stale_name_with_no_topic_dir(tmp_path):
    path = state_file(tmp_path)
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({"disabled": ["ghost"]}))

    result = run(tmp_path, "enable", "ghost")
    assert result.returncode == 0, result.stderr
    assert json.loads(path.read_text()) == {"disabled": []}


def test_check_reflects_the_state(tmp_path):
    run(tmp_path, "disable", "uv")
    checked = run(tmp_path, "check", "uv")
    assert checked.returncode == 1
    assert "disabled" in checked.stdout


def test_unknown_topic_is_refused(tmp_path):
    result = run(tmp_path, "disable", "no-such-topic")
    assert result.returncode == 2
    assert "no such topic: apps/no-such-topic" in result.stderr
    assert not state_file(tmp_path).exists()


def test_force_records_an_unknown_topic(tmp_path):
    result = run(tmp_path, "disable", "no-such-topic", "--force")
    assert result.returncode == 0, result.stderr
    assert "warning: no such topic" in result.stderr
    assert json.loads(state_file(tmp_path).read_text()) == {
        "disabled": ["no-such-topic"]
    }


def test_malformed_json_fails_loud_naming_the_file(tmp_path):
    path = state_file(tmp_path)
    path.parent.mkdir(parents=True)
    path.write_text("{not json")
    result = run(tmp_path, "list")
    assert result.returncode == 3
    assert str(path) in result.stderr
    assert "delete the file" in result.stderr


def test_invalid_disabled_type_fails_loud(tmp_path):
    path = state_file(tmp_path)
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({"disabled": "uv"}))
    result = run(tmp_path, "list")
    assert result.returncode == 3
    assert "expected a list of topic names" in result.stderr


def test_state_path_defaults_to_home_when_xdg_is_unset(tmp_path):
    result = run(tmp_path, "disable", "uv", xdg=False)
    assert result.returncode == 0, result.stderr
    assert state_file(tmp_path, xdg=False).is_file()
    assert not (tmp_path / "state").exists()
