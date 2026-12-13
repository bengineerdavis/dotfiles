"""The absent-convergence include under tagged runs, and OS filtering.

Two roborev findings (job 975, medium) are pinned here:

1. Tags on a dynamic include_role do not reach its included tasks; the
   converge carries `apply` with the lifecycle tag set so remove.yaml
   runs under those runs and is skipped under --tags remove, where the
   full sweep already removes everything — and under arbitrary tag
   probes, which must never execute teardowns.
2. converge_targets filters topic metadata by topic_os, so a topic that
   is absent only on another OS is not torn down here.

The behavioral half runs a miniature playbook that mirrors the shipped
converge task against disposable roles; the structural half pins the
real playbook's block so the two cannot drift apart.
"""

from __future__ import annotations

import os
import platform
import shutil
import socket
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
          - { topic_name: rolea, topic_os: ["__CURRENT_OS__"] }
          - { topic_name: roleb, topic_os: ["__OTHER_OS__"] }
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

# A second miniature for the nested-router shape: rolec's remove.yaml
# tears down through a nested lifecycle-router role (the backlog
# pattern). The fixed form imports the nested role with tasks_from, so
# convergence runs only the nested removal — the mutation drops
# tasks_from, and the applied lifecycle tags then select the nested
# INSTALL branch too.
MINI_NESTED = textwrap.dedent(
    """\
    - name: Converge nested mini
      hosts: localhost
      connection: local
      gather_facts: true
      vars:
        topic_state_absent: [rolec]
        topic_metadata:
          - { topic_name: rolec, topic_os: ["__CURRENT_OS__"] }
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

# rolec models backlog's teardown shape: a remove.yaml that tears down
# through a nested lifecycle-router role. The fixed form selects only
# the nested removal with tasks_from; the mutation drops tasks_from,
# and the applied lifecycle tags then select the INSTALL branch too.
ROLEC_REMOVE = textwrap.dedent(
    """\
    - name: "rolec: tear down via the nested lifecycle router"
      ansible.builtin.import_role:
        name: nested_router
        tasks_from: remove.yaml
      tags: [rolec, remove]
    """
)

NESTED_ROUTER_MAIN = textwrap.dedent(
    """\
    - name: "Import nested install"
      ansible.builtin.import_tasks: install.yaml
      tags: [install]

    - name: "Import nested remove"
      ansible.builtin.import_tasks: remove.yaml
      tags: [remove, never]
    """
)

NESTED_INSTALL = textwrap.dedent(
    """\
    - name: "nested: mark the install"
      ansible.builtin.lineinfile:
        path: "{{ converge_marker }}"
        line: "nested-install"
        create: true
    """
)

NESTED_REMOVE = textwrap.dedent(
    """\
    - name: "nested: mark the removal"
      ansible.builtin.lineinfile:
        path: "{{ converge_marker }}"
        line: "nested-remove"
        create: true
    """
)


def build_mini(tmp_path: Path, current_os: str | None = None) -> Path:
    # The fixture is relative to the running OS (derived from the
    # platform so the test holds on macOS too): rolea is supported here
    # and converges; roleb is supported only on the other OS and fails
    # loudly if the os filter ever selects it (roborev job 983, medium).
    if current_os is None:
        current_os = "Darwin" if platform.system() == "Darwin" else "Debian"
    other = "Darwin" if current_os == "Debian" else "Debian"
    tree = tmp_path / "mini"
    for role in ("rolea", "roleb"):
        d = tree / "roles" / "apps" / role / "tasks"
        d.mkdir(parents=True)
    (tree / "playbook.yaml").write_text(
        MINI_PLAYBOOK.replace("__CURRENT_OS__", current_os).replace(
            "__OTHER_OS__", other
        )
    )
    (tree / "roles" / "apps" / "rolea" / "tasks" / "remove.yaml").write_text(
        ROLEA_REMOVE
    )
    (tree / "roles" / "apps" / "roleb" / "tasks" / "remove.yaml").write_text(
        ROLEB_REMOVE
    )
    return tree / "playbook.yaml"


def build_nested(tmp_path: Path, tasks_from: bool = True) -> Path:
    """The nested-router miniature.

    rolec tears down through a nested lifecycle-router role, the way
    backlog's remove.yaml does. The current OS is derived the same way
    build_mini derives it, so the fixture holds on macOS too.
    """
    current_os = "Darwin" if platform.system() == "Darwin" else "Debian"
    tree = tmp_path / "nested"
    for d in (
        tree / "roles" / "apps" / "rolec" / "tasks",
        tree / "roles" / "nested_router" / "tasks",
    ):
        d.mkdir(parents=True)
    (tree / "playbook.yaml").write_text(
        MINI_NESTED.replace("__CURRENT_OS__", current_os)
    )
    rolec = textwrap.dedent(
        """\
        - name: "rolec: tear down via the nested lifecycle router"
          ansible.builtin.import_role:
            name: nested_router
        """
    )
    if tasks_from:
        rolec = textwrap.dedent(
            """\
            - name: "rolec: tear down via the nested lifecycle router"
              ansible.builtin.import_role:
                name: nested_router
                tasks_from: remove.yaml
            """
        )
    (tree / "roles" / "apps" / "rolec" / "tasks" / "remove.yaml").write_text(rolec)
    (tree / "roles" / "nested_router" / "tasks" / "main.yaml").write_text(
        NESTED_ROUTER_MAIN
    )
    (tree / "roles" / "nested_router" / "tasks" / "install.yaml").write_text(
        NESTED_INSTALL
    )
    (tree / "roles" / "nested_router" / "tasks" / "remove.yaml").write_text(
        NESTED_REMOVE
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
    # Position is load-bearing: an absent topic's teardown may need
    # tooling the tiers install, so convergence must come AFTER every
    # tier block (roborev job 993, medium; pinned low in jobs
    # 1016/1017).
    tier_indexes = [
        i for i, t in enumerate(play["tasks"]) if "tier topics" in t.get("name", "")
    ]
    converge_indexes = [
        i
        for i, t in enumerate(play["tasks"])
        if "Converge absent topics" in t.get("name", "")
    ]
    assert converge_indexes and tier_indexes, (
        "the converge task and the tier blocks must both exist"
    )
    assert converge_indexes[0] > tier_indexes[-1], (
        "convergence must run after every tier block: an absent topic's "
        "remove.yaml may need tooling the tiers install"
    )


def test_nested_router_converges_only_removal(tmp_path):
    # backlog's teardown shape: a remove.yaml that tears down through a
    # nested lifecycle-router role. Under the applied lifecycle tags the
    # router's INSTALL branch must not run — only the removal (roborev
    # job 991, medium).
    mini = build_nested(tmp_path, tasks_from=True)
    marker = tmp_path / "marker"
    result = run_mini(mini, "upgrade", marker)
    assert result.returncode == 0, result.stdout + result.stderr
    lines = marker.read_text().splitlines()
    assert "nested-remove" in lines
    assert "nested-install" not in lines, (
        "convergence ran the nested router's install branch — the applied "
        "lifecycle tags reached through the nested router; teardown must "
        "select only removal (tasks_from)"
    )


def test_nested_router_install_runs_without_tasks_from(tmp_path):
    # The mutation proof: without tasks_from, the applied lifecycle tags
    # select the nested router's install branch, which is the bug the
    # previous test exists to catch.
    mini = build_nested(tmp_path, tasks_from=False)
    marker = tmp_path / "marker"
    result = run_mini(mini, "upgrade", marker)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "nested-install" in marker.read_text().splitlines()


def _collapse(text: str) -> str:
    return " ".join(text.split())


def run_playbook(tmp_path, state, machines=None):
    """Run the real playbook's preflight; mirrors topic_state's harness.

    Self-contained here because pytest test modules cannot import each
    other, and the host-typo scenario needs the real playbook plus an
    injected committed tier.
    """
    import json

    env = dict(os.environ, HOME=str(tmp_path))
    env["XDG_STATE_HOME"] = str(tmp_path / "state")
    if state is not None:
        path = tmp_path / "state" / "dotfiles" / "topics.json"
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps(state))
    cmd = [
        "ansible-playbook",
        "-i",
        "localhost,",
        str(PLAYBOOK),
        "--tags",
        "dot-242-preflight-only",
    ]
    if machines is not None:
        cmd += ["-e", f"topic_machines_file={machines}"]
    return subprocess.run(
        cmd,
        cwd=str(PLAYBOOK.parent),
        env=env,
        capture_output=True,
        text=True,
        timeout=180,
    )


def test_host_typo_latest_cannot_freeze_a_shared_absent(tmp_path):
    # A misspelled per-host latest override (loreia) must fail the run,
    # not silently leave the shared loreai absent in force (roborev
    # job 983, medium).
    machines = tmp_path / "machines-fixture.yml"
    machines.write_text(
        yaml.safe_dump(
            {
                "topics": {"state": {"loreai": "absent"}},
                # Keyed by this machine's ansible_hostname (short form),
                # which is what the playbook's host tier resolves by.
                "machines": {
                    socket.gethostname().split(".")[0]: {
                        "topics": {"state": {"loreia": "latest"}}
                    }
                },
            }
        )
    )
    result = run_playbook(tmp_path, None, machines=machines)
    output = _collapse(result.stdout + result.stderr)
    assert result.returncode != 0, output
    assert "loreia" in output
    assert "match no apps" in output
