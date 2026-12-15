"""The zsh template reconciles the merged topic state independently.

dot_zshrc.tmpl computes the combined absent set with its own copy of the
resolver (templates cannot share values), so the two reconciliation
regressions that the OpenCode tests pin could silently return here:
host-tier absent overridden by an empty local file, and a warning
reporting the shared tier instead of the merged one (roborev job 987,
low). The tests render with isMac forced on, because the fragment loop
and its emitted absent array live in the macOS branch.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

# pyrefly: ignore [missing-import]
from payload_seam import PAYLOAD_ROOT

TEMPLATE = PAYLOAD_ROOT / "dot_zshrc.tmpl"

pytestmark = pytest.mark.skipif(
    shutil.which("chezmoi") is None, reason="chezmoi not on PATH"
)


def render_zshrc(extra: dict, home) -> subprocess.CompletedProcess:
    # os=darwin so the template's macOS branch renders: the fragment loop
    # and its emitted absent array live there. chezmoi recomputes isMac
    # from the OS, so the branch follows the override.
    data = {
        "chezmoi": {
            "hostname": "test-host",
            "os": "darwin",
            "homeDir": str(home),
        },
        # The computed isMac derives from the real platform, not the
        # overridden os — the data key overrides it (probed: true|darwin).
        "isMac": True,
    }
    data.update(extra)
    env = dict(os.environ)
    env.pop("XDG_STATE_HOME", None)
    env["XDG_STATE_HOME"] = str(Path(home) / ".local" / "state")
    return subprocess.run(
        [
            "chezmoi",
            "-S",
            str(PAYLOAD_ROOT),
            "execute-template",
            "--override-data",
            json.dumps(data),
        ],
        input=TEMPLATE.read_text(),
        capture_output=True,
        text=True,
        env=env,
        timeout=120,
    )


def state_file(home, disabled) -> None:
    p = Path(home) / ".local" / "state" / "dotfiles" / "topics.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"disabled": disabled}))


@pytest.fixture
def machines_file(tmp_path):
    def _write(state: dict) -> Path:
        p = tmp_path / "machines.yml"
        p.write_text(yaml.safe_dump({"topics": {"state": state}}))
        return p

    return _write


def test_host_absent_with_empty_local_enables_the_topic(machines_file, tmp_path):
    # Shared tier: latest; host tier: absent; the local file exists and
    # omits loreai — the local tier wins, so the fragment is NOT filtered.
    machines = tmp_path / "machines.yml"
    machines.write_text(
        yaml.safe_dump(
            {
                "topics": {"state": {"loreai": "latest"}},
                "machines": {"test-host": {"topics": {"state": {"loreai": "absent"}}}},
            }
        )
    )
    # The local tier only speaks when the file exists — an empty disabled
    # list is the machine's word that everything is enabled.
    state_file(tmp_path, [])
    result = render_zshrc({"testMachinesPath": str(machines)}, home=tmp_path)
    assert result.returncode == 0, result.stderr
    assert "_topic_state_absent=()" in result.stdout
    assert "machine-local enable overrides committed absent" in result.stderr


def test_disable_warning_reports_the_merged_tier(machines_file, tmp_path):
    # Shared tier: absent; host tier: latest; the local file disables
    # loreai — the warning must report the effective committed value
    # (latest), not the shared tier's.
    machines = tmp_path / "machines.yml"
    machines.write_text(
        yaml.safe_dump(
            {
                "topics": {"state": {"loreai": "absent"}},
                "machines": {"test-host": {"topics": {"state": {"loreai": "latest"}}}},
            }
        )
    )
    state_file(tmp_path, ["loreai"])
    result = render_zshrc({"testMachinesPath": str(machines)}, home=tmp_path)
    assert result.returncode == 0, result.stderr
    assert "_topic_state_absent=(loreai)" in result.stdout
    assert "machine-local disable overrides committed intent (latest)" in (
        result.stderr
    )
