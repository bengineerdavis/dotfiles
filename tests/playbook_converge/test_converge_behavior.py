"""The absent-convergence include under tagged runs, and OS filtering.

Two roborev findings (job 975, medium) are pinned here:

1. Tags on a dynamic include_role do not reach its included tasks; the
   converge carries `apply: tags [always]` so remove.yaml runs under
   --tags upgrade and --tags provision, not only bare runs — and is
   skipped under --tags remove, where the full sweep already removes
   everything.
2. converge_targets filters topic metadata by topic_os, so a topic that
   is absent only on another OS is not torn down here.

The behavioral half runs a miniature playbook that mirrors the shipped
converge task against disposable roles; the structural half pins the
real playbook's block so the two cannot drift apart.
"""

from __future__ import annotations

import shutil
import subprocess
import textwrap
from pathlib import Path

import pytest
import yaml

# pyrefly: ignore [missing-import]
from payload_seam import PAYLOAD_ROOT

PLAYBOOK = PAYLOAD_ROOT / "dotfiles" / "playbook.yaml"

pytestmark = pytest.mark.skipif(
    shutil.which("ansible-playbook") is None,
    reason="ansible-playbook not on PATH — run: mise install",
)

MINI_PLAYBOOK = textwrap.dedent(
    """\
    - name: Converge mini
      hosts: localhost
      connection: local
      gather_facts: true
      vars:
        topic_state_absent: [rolea, roleb]
        topic_metadata:
          - { topic_name: rolea, topic_os: [Debian] }
          - { topic_name: roleb, topic_os: [Darwin] }
        resolution_os_family: "{{ ansible_facts['os_family'] }}"
        resolution_run_remove: false
      tasks:
        - name: "Converge absent topics to removed (DOT-242.2)"
          vars:
            converge_targets: >-
              {{ topic_state_absent | default([])
                 | intersect(topic_metadata
                    | selectattr('topic_os', 'contains', resolution_os_family)
                    | map(attribute='topic_name') | list)
                 | sort }}
          ansible.builtin.include_role:
            name: "apps/{{ item }}"
            tasks_from: remove.yaml
            apply:
              tags: [bootstrap, prerequisites, upgrade, install, provision]
          loop: "{{ converge_targets }}"
          loop_control:
            label: "{{ item }} [absent: converge to removed]"
          when: >-
            converge_targets | length > 0
            and not (resolution_run_remove | default(false) | bool)
          tags: [bootstrap, prerequisites, upgrade, install, provision]
    """
)

ROLEA_REMOVE = textwrap.dedent(
    """\
    - name: "rolea: mark the converge"
      ansible.builtin.lineinfile:
        path: "{{ converge_marker }}"
        line: "rolea"
        create: true
    """
)

# roleb is Darwin-only; its teardown must never run on this OS. A fail
# turns a broken os filter into a loud red instead of a silent skip.
ROLEB_REMOVE = textwrap.dedent(
    """\
    - name: "roleb: must never converge on this OS"
      ansible.builtin.fail:
        msg: roleb remove.yaml ran on the wrong OS - the os filter is broken
    """
)


def build_mini(tmp_path: Path) -> Path:
    tree = tmp_path / "mini"
    for role in ("rolea", "roleb"):
        d = tree / "roles" / "apps" / role / "tasks"
        d.mkdir(parents=True)
    (tree / "playbook.yaml").write_text(MINI_PLAYBOOK)
    (tree / "roles" / "apps" / "rolea" / "tasks" / "remove.yaml").write_text(
        ROLEA_REMOVE
    )
    (tree / "roles" / "apps" / "roleb" / "tasks" / "remove.yaml").write_text(
        ROLEB_REMOVE
    )
    return tree / "playbook.yaml"


def run_mini(mini: Path, tags: str, marker: Path, extra: str | None = None):
    cmd = [
        "ansible-playbook",
        "-i",
        "localhost,",
        str(mini),
        "--tags",
        tags,
        "-e",
        f"converge_marker={marker}",
    ]
    if extra:
        cmd += ["-e", extra]
    return subprocess.run(cmd, capture_output=True, text=True, timeout=180)


def test_converge_runs_under_upgrade_and_filters_os(tmp_path):
    mini = build_mini(tmp_path)
    marker = tmp_path / "marker"
    result = run_mini(mini, "upgrade", marker)
    assert result.returncode == 0, result.stdout + result.stderr
    assert marker.read_text().splitlines() == ["rolea"], (
        "rolea should converge exactly once under --tags upgrade (tags "
        "propagate through apply), and roleb should never run on this OS"
    )


def test_converge_skipped_under_the_remove_sweep(tmp_path):
    mini = build_mini(tmp_path)
    marker = tmp_path / "marker"
    result = run_mini(mini, "remove", marker, extra="resolution_run_remove=true")
    assert result.returncode == 0, result.stdout + result.stderr
    assert not marker.exists(), (
        "under --tags remove the sweep already removes every topic; the "
        "converge block must not run a second teardown"
    )


def test_shipped_converge_block_stays_pinned():
    """The miniature mirrors the shipped block."""
    play = yaml.safe_load(PLAYBOOK.read_text())[0]
    converge = [
        t for t in play["tasks"] if "Converge absent topics" in t.get("name", "")
    ]
    assert len(converge) == 1
    task = converge[0]
    include = task["ansible.builtin.include_role"]
    lifecycle = ["bootstrap", "prerequisites", "upgrade", "install", "provision"]
    assert include["apply"]["tags"] == lifecycle
    assert include["tasks_from"] == "remove.yaml"
    assert task["tags"] == lifecycle
    assert "remove" not in task["tags"]
    assert "topic_os" in task["vars"]["converge_targets"]
    assert "resolution_run_remove" in task["when"]
