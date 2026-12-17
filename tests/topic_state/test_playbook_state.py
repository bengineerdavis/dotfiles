"""The parent playbook loads the per-machine state and reports it.

The role and the script have their own suites; this one exercises
the seam between them — the pre-task that reads the state file,
validates it, and hands the list to topic-resolution. A malformed
file must stop the run naming the file; a silent empty merge would
enable a topic the operator believes is off.

The play runs with a tag nothing else uses, so every untagged task
and role skips and only the `always` pre-tasks execute.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess

import yaml

import pytest

# pyrefly: ignore [missing-import]
from payload_seam import PAYLOAD_ROOT

PLAYBOOK = PAYLOAD_ROOT / "dotfiles" / "playbook.yaml"
BOGUS_TAG = "dot-411-preflight-only"

pytestmark = pytest.mark.skipif(
    shutil.which("ansible-playbook") is None,
    reason="ansible-playbook not on PATH — run: mise install",
)


def _collapse(text: str) -> str:
    return " ".join(text.split())


def run_playbook(tmp_path, state, machines=None) -> subprocess.CompletedProcess:
    env = dict(os.environ, HOME=str(tmp_path))
    env["XDG_STATE_HOME"] = str(tmp_path / "state")
    if state is not None:
        path = tmp_path / "state" / "dotfiles" / "topics.json"
        path.parent.mkdir(parents=True)
        path.write_text(state if isinstance(state, str) else json.dumps(state))
    cmd = [
        "ansible-playbook",
        "-i",
        "localhost,",
        str(PLAYBOOK),
        "--tags",
        BOGUS_TAG,
    ]
    if machines is not None:
        # Extra vars outrank set_fact, so this overrides the playbook's
        # committed-tier source with a test fixture.
        cmd += ["-e", f"topic_machines_file={machines}"]
    return subprocess.run(
        cmd,
        cwd=str(PLAYBOOK.parent),
        env=env,
        capture_output=True,
        text=True,
        timeout=180,
    )


def test_unknown_committed_topic_fails_loud(tmp_path):
    machines = tmp_path / "machines-fixture.yml"
    machines.write_text(yaml.safe_dump({"topics": {"state": {"loreia": "absent"}}}))
    result = run_playbook(tmp_path, None, machines=machines)
    output = _collapse(result.stdout + result.stderr)
    assert result.returncode != 0, output
    assert "loreia" in output
    assert "match no apps" in output


def test_reports_a_disabled_topic(tmp_path):
    result = run_playbook(tmp_path, {"disabled": ["uv"]})
    output = _collapse(result.stdout + result.stderr)
    assert result.returncode == 0, output
    assert "[topic-state] disabled: uv" in output
    assert str(tmp_path / "state" / "dotfiles" / "topics.json") in output


def test_absent_state_reports_all_enabled(tmp_path):
    result = run_playbook(tmp_path, None)
    output = _collapse(result.stdout + result.stderr)
    assert result.returncode == 0, output
    assert "[topic-state] all topics enabled" in output


def test_malformed_json_stops_the_run_naming_the_file(tmp_path):
    result = run_playbook(tmp_path, "{not json")
    output = _collapse(result.stdout + result.stderr)
    assert result.returncode != 0
    assert "is not usable topic state" in output
    assert str(tmp_path / "state" / "dotfiles" / "topics.json") in output


def test_wrong_schema_stops_the_run(tmp_path):
    result = run_playbook(tmp_path, {"disabled": "uv"})
    output = _collapse(result.stdout + result.stderr)
    assert result.returncode != 0
    assert "is not usable topic state" in output
    assert str(tmp_path / "state" / "dotfiles" / "topics.json") in output


# --- DOT-242.2: the committed tier and the combined absent set ---
#
# The real machines.yml carries the committed tier (loreai: absent).
# These scenarios exercise the combination against it: with no local
# file the committed tier stands; a local file is the machine's word
# and wins, with the disagreement reported on every run.

ABSENT_REPORT = "absent (converge to removed):"
DISAGREEMENT = "the machine-local tier overrides committed intent"


def test_committed_tier_stands_without_a_local_file(tmp_path):
    result = run_playbook(tmp_path, None)
    assert result.returncode == 0, _collapse(result.stdout + result.stderr)
    assert f"{ABSENT_REPORT} loreai" in _collapse(result.stdout)


def test_empty_local_file_enables_and_reports(tmp_path):
    result = run_playbook(tmp_path, {"disabled": []})
    output = _collapse(result.stdout + result.stderr)
    assert f"{DISAGREEMENT} — enabled despite committed absent: loreai" in output


def test_agreeing_local_file_reports_no_disagreement(tmp_path):
    result = run_playbook(tmp_path, {"disabled": ["loreai"]})
    output = _collapse(result.stdout + result.stderr)
    assert f"{ABSENT_REPORT} loreai" in output
    assert DISAGREEMENT not in output


def test_split_local_file_reports_both_directions(tmp_path):
    result = run_playbook(tmp_path, {"disabled": ["starship"]})
    output = _collapse(result.stdout + result.stderr)
    assert "enabled despite committed absent: loreai" in output
    assert "disabled despite committed latest: starship" in output
