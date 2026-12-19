"""LoreAI removal cleans opencode and announces what it preserved.

Removal never runs `opencode plugin remove` (decision-9): the
registration lives in the chezmoi-rendered opencode.jsonc, which the
scoped apply owns, and `plugin remove` would edit that file in place
(measured v2.5.1, 2026-12-17). The downloaded package stays under the
cache until removal deletes it, and a running service keeps reporting
the plugin until restarted. These tests execute tasks/remove.yaml
against an isolated HOME with fake binaries.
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

TOPIC = PAYLOAD_ROOT / "dotfiles" / "apps" / "loreai"
FIXTURES = Path(__file__).resolve().parent / "fixtures"
ANSIBLE = shutil.which("ansible-playbook")


def _install_stub(source: Path, dest: Path) -> None:
    shutil.copyfile(source, dest)
    dest.chmod(dest.stat().st_mode | 0o111)


def _fixture(tmp_path: Path) -> dict[str, Path]:
    home = tmp_path / "home"
    home_local_bin = home / ".local" / "bin"
    home_local_bin.mkdir(parents=True)
    (home / ".config" / "opencode").mkdir(parents=True)
    (home / ".config" / "loreai").mkdir(parents=True)
    (home / ".cache" / "lore").mkdir(parents=True)
    (home / ".local" / "share" / "lore").mkdir(parents=True)
    (home / ".lore").mkdir(parents=True)

    legacy = home / ".config" / "opencode" / "opencode.json"
    legacy.write_text('{"plugins": []}\n')
    rendered = home / ".config" / "opencode" / "opencode.jsonc"
    rendered.write_text(
        '{\n  // rendered by chezmoi\n  "plugins": ["@loreai/opencode"]\n}\n'
    )
    cache = home / ".cache" / "opencode" / "npm" / "@loreai"
    (cache / "opencode@latest" / "dist").mkdir(parents=True)
    (cache / "opencode@latest" / "dist" / "index.js").write_text("// stub\n")
    lore_binary = home_local_bin / "lore"
    _install_stub(FIXTURES / "lore.py", lore_binary)
    (home / ".config" / "loreai" / "env.zsh").write_text("export X=1\n")
    (home / ".cache" / "lore" / "cache").write_text("x\n")
    kept_db = home / ".local" / "share" / "lore" / "keep.txt"
    kept_db.write_text("memory data\n")
    kept_channel = home / ".lore" / "metadata"
    kept_channel.write_text("channel\n")

    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    _install_stub(FIXTURES / "opencode.py", bin_dir / "opencode")
    return {
        "home": home,
        "legacy": legacy,
        "rendered": rendered,
        "cache": cache,
        "lore_binary": lore_binary,
        "config_dir": home / ".config" / "loreai",
        "lore_cache": home / ".cache" / "lore",
        "kept_db": kept_db,
        "kept_channel": kept_channel,
        "bin_dir": bin_dir,
        "log": tmp_path / "commands.log",
    }


def _run_remove(
    tmp_path: Path, paths: dict[str, Path], extra_env: dict[str, str] | None = None
) -> subprocess.CompletedProcess[str]:
    if ANSIBLE is None:
        pytest.skip("ansible-playbook not installed")
    stale_flag = tmp_path / "stale-plugin"
    if extra_env and extra_env.pop("stale", None) == "1":
        stale_flag.write_text("stale\n")
        extra_env["TEST_SERVICE_STALE_FLAG"] = str(stale_flag)
    playbook = tmp_path / "playbook.yaml"
    playbook.write_text(
        "- hosts: localhost\n"
        "  connection: local\n"
        "  gather_facts: false\n"
        "  vars:\n"
        "    ansible_facts:\n"
        "      env:\n"
        f"        HOME: {paths['home']}\n"
        "      os_family: Test\n"
        "  tasks:\n"
        "    - ansible.builtin.include_role:\n"
        "        name: apps/loreai\n"
        "        tasks_from: remove\n"
    )
    env = os.environ.copy()
    env.update(
        {
            "ANSIBLE_LOCALHOST_WARNING": "0",
            "ANSIBLE_NOCOLOR": "1",
            "ANSIBLE_ROLES_PATH": str(PAYLOAD_ROOT / "dotfiles"),
            "ANSIBLE_FILTER_PLUGINS": str(TOPIC / "filter_plugins"),
            "PATH": f"{paths['bin_dir']}:{os.environ['PATH']}",
            "TEST_HOME": str(paths["home"]),
            "TEST_COMMAND_LOG": str(paths["log"]),
        }
    )
    if extra_env:
        env.update(extra_env)
    return subprocess.run(
        [ANSIBLE, str(playbook)],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=False,
        timeout=90,
    )


def test_remove_cleans_opencode_artifacts_and_preserves_data(tmp_path):
    paths = _fixture(tmp_path)
    rendered_before = paths["rendered"].read_bytes()
    result = _run_remove(tmp_path, paths)
    output = result.stdout + result.stderr
    assert result.returncode == 0, output

    log = paths["log"].read_text()
    assert "lore stop" in log
    for agent in ("claude-code", "codex", "pi", "hermes"):
        assert f"lore setup undo {agent}" in log
    assert "opencode plugin remove" not in log, "removal edits the rendered config"
    assert paths["rendered"].read_bytes() == rendered_before, (
        "the chezmoi-rendered opencode.jsonc was modified"
    )

    assert not paths["cache"].exists(), "plugin package cache was left behind"
    assert not paths["legacy"].exists(), "empty legacy opencode.json remained"
    assert not paths["lore_binary"].exists()
    assert not paths["config_dir"].exists()
    assert not paths["lore_cache"].exists()
    assert paths["kept_db"].exists(), "preserved memory data was removed"
    assert paths["kept_channel"].exists(), "preserved .lore state was removed"

    assert "PRESERVED" in output
    assert "rm -rf" in output
    assert str(paths["kept_db"].parent) in output
    assert str(paths["kept_channel"].parent) in output


def test_remove_is_idempotent(tmp_path):
    paths = _fixture(tmp_path)
    first = _run_remove(tmp_path, paths)
    assert first.returncode == 0, first.stdout + first.stderr
    second = _run_remove(tmp_path, paths)
    output = second.stdout + second.stderr
    assert second.returncode == 0, output
    assert paths["kept_db"].exists()


def test_remove_keeps_non_empty_legacy_opencode_config(tmp_path):
    paths = _fixture(tmp_path)
    paths["legacy"].write_text('{"plugins": [], "theme": "x"}\n', encoding="utf-8")
    result = _run_remove(tmp_path, paths)
    assert result.returncode == 0, result.stdout + result.stderr
    saved = json.loads(paths["legacy"].read_text())
    assert saved == {"plugins": [], "theme": "x"}


def test_remove_restarts_a_stale_opencode_service_once(tmp_path):
    paths = _fixture(tmp_path)
    result = _run_remove(
        tmp_path,
        paths,
        extra_env={"TEST_SERVICE_RUNNING": "1", "stale": "1"},
    )
    output = result.stdout + result.stderr
    assert result.returncode == 0, output
    log = paths["log"].read_text()
    assert "opencode service status" in log
    assert "opencode api get /api/plugin" in log
    assert "opencode service restart" in log
    assert not (tmp_path / "stale-plugin").exists()
