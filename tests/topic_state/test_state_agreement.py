"""The playbook resolver and the template loader skip the same set.

Two implementations of one rule — committed intent in machines.yml plus
the machine-local file DOT-411 introduced, the local file winning on
disagreement — drift independently. For every contributor (a topic
shipping apps/<topic>/contribs/opencode.config.*), the playbook's absent
set and the template's skip set must agree.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

# pyrefly: ignore [missing-import]
from payload_seam import PAYLOAD_ROOT

PLAYBOOK = PAYLOAD_ROOT / "dotfiles" / "playbook.yaml"
TEMPLATE = PAYLOAD_ROOT / "dot_config" / "opencode" / "opencode.jsonc.tmpl"
BOGUS_TAG = "dot-242-preflight-only"

CONTRIBUTORS = sorted(
    p.parent.parent.name
    for p in (PAYLOAD_ROOT / "dotfiles" / "apps").glob("*/contribs/opencode.config.*")
)

pytestmark = pytest.mark.skipif(
    shutil.which("ansible-playbook") is None or shutil.which("chezmoi") is None,
    reason="ansible-playbook / chezmoi not on PATH",
)


def run_playbook(tmp_path, state) -> subprocess.CompletedProcess:
    env = dict(os.environ, HOME=str(tmp_path))
    env["XDG_STATE_HOME"] = str(tmp_path / "state")
    if state is not None:
        path = tmp_path / "state" / "dotfiles" / "topics.json"
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps(state))
    return subprocess.run(
        ["ansible-playbook", "-i", "localhost,", str(PLAYBOOK), "--tags", BOGUS_TAG],
        cwd=str(PLAYBOOK.parent),
        env=env,
        capture_output=True,
        text=True,
        timeout=180,
    )


def render(home) -> subprocess.CompletedProcess:
    # XDG points at the state root run_playbook writes, so both sides of
    # the agreement read one local tier.
    env = dict(os.environ, HOME=str(home))
    env["XDG_STATE_HOME"] = str(home / "state")
    data = {"chezmoi": {"homeDir": str(home)}}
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


def playbook_absent(result) -> set[str]:
    m = re.search(r"absent \(converge to removed\): (.*)$", result.stdout, re.M)
    if not m:
        return set()
    return {name.strip("\"', ") for name in m.group(1).split(",")} - {"none"}


def template_skips(result) -> set[str]:
    return set(
        re.findall(r"\[topic-contrib\] (\S+): contribution skipped", result.stderr)
    )


SCENARIOS = [
    ("no local file", None),
    ("agreeing local file", {"disabled": ["loreai"]}),
    ("empty local file", {"disabled": []}),
]


@pytest.mark.parametrize("name,state", SCENARIOS)
def test_playbook_and_template_agree(tmp_path, name, state):
    playbook = run_playbook(tmp_path, state)
    assert playbook.returncode == 0, playbook.stderr
    rendered = render(tmp_path)
    assert rendered.returncode == 0, rendered.stderr
    absent = playbook_absent(playbook)
    skips = template_skips(rendered)
    for topic in CONTRIBUTORS:
        assert (topic in skips) == (topic in absent), (
            f"{name}: {topic} playbook-absent={topic in absent} "
            f"template-skipped={topic in skips}"
        )
