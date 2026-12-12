"""run-role.sh must resolve the playbook relative to itself, not cwd.

AGENTS.md § Commands invokes the source `run-role.sh` through bash from
the repo root. The lifecycle verbs also record the machine's topic state
(DOT-411): remove/disable stay removed, install/provision/enable come
back, and upgrade never touches the choice.
"""

from __future__ import annotations

import json


def test_resolves_the_playbook_from_a_foreign_cwd(run_script, tmp_path):
    run, log, _ = run_script
    foreign = tmp_path / "elsewhere"
    foreign.mkdir()
    result = run(foreign, "uv")
    assert result.returncode == 0, result.stderr
    assert log.exists(), "mise was never invoked — the playbook check failed first"
    argv = log.read_text()
    assert "ansible-playbook" in argv
    assert "apps/uv/playbook.yaml" in argv


def test_unknown_topic_fails_with_the_named_path(run_script, tmp_path):
    run, _, state = run_script
    result = run(tmp_path, "no-such-topic")
    assert result.returncode != 0
    assert "no such topic playbook: apps/no-such-topic/playbook.yaml" in (
        result.stdout + result.stderr
    )
    assert not state.exists()


def test_second_argument_becomes_the_tags_flag(run_script, tmp_path):
    run, log, _ = run_script
    result = run(tmp_path, "uv", "install")
    assert result.returncode == 0, result.stderr
    argv = log.read_text()
    assert "--tags" in argv
    assert "install" in argv


def test_missing_topic_argument_prints_usage(run_script, tmp_path):
    run, log, _ = run_script
    result = run(tmp_path)
    assert result.returncode == 2
    assert "usage: run-role.sh <topic>" in result.stderr
    assert not log.exists()


def test_remove_records_a_durable_disabled_state(run_script, tmp_path):
    run, log, state = run_script
    result = run(tmp_path, "uv", "remove")
    assert result.returncode == 0, result.stderr
    assert "uv: disabled" in result.stdout
    assert "uv stays disabled on this machine" in result.stderr
    assert json.loads(state.read_text()) == {"disabled": ["uv"]}
    assert "--tags" in log.read_text()
    assert "remove" in log.read_text()


def test_disable_is_the_explicit_alias_for_remove(run_script, tmp_path):
    run, log, state = run_script
    result = run(tmp_path, "uv", "disable")
    assert result.returncode == 0, result.stderr
    assert json.loads(state.read_text()) == {"disabled": ["uv"]}
    assert "remove" in log.read_text()


def test_install_re_enables_and_runs_install(run_script, tmp_path):
    run, log, state = run_script
    state.parent.mkdir(parents=True)
    state.write_text(json.dumps({"disabled": ["uv"]}))

    result = run(tmp_path, "uv", "install")
    assert result.returncode == 0, result.stderr
    assert "uv: enabled" in result.stdout
    assert json.loads(state.read_text()) == {"disabled": []}
    assert "install" in log.read_text()


def test_enable_installs_and_runs_install(run_script, tmp_path):
    run, log, state = run_script
    state.parent.mkdir(parents=True)
    state.write_text(json.dumps({"disabled": ["uv"]}))

    result = run(tmp_path, "uv", "enable")
    assert result.returncode == 0, result.stderr
    assert json.loads(state.read_text()) == {"disabled": []}
    assert "install" in log.read_text()


def test_bare_run_enables_the_topic(run_script, tmp_path):
    run, _, state = run_script
    state.parent.mkdir(parents=True)
    state.write_text(json.dumps({"disabled": ["uv"]}))

    result = run(tmp_path, "uv")
    assert result.returncode == 0, result.stderr
    assert json.loads(state.read_text()) == {"disabled": []}


def test_upgrade_leaves_the_state_alone(run_script, tmp_path):
    run, log, state = run_script
    state.parent.mkdir(parents=True)
    state.write_text(json.dumps({"disabled": ["uv"]}))

    result = run(tmp_path, "uv", "upgrade")
    assert result.returncode == 0, result.stderr
    assert json.loads(state.read_text()) == {"disabled": ["uv"]}
    assert "upgrade" in log.read_text()


def test_remove_of_a_disabled_topic_is_idempotent(run_script, tmp_path):
    run, _, state = run_script
    state.parent.mkdir(parents=True)
    state.write_text(json.dumps({"disabled": ["uv"]}))

    first = run(tmp_path, "uv", "remove")
    second = run(tmp_path, "uv", "remove")
    assert first.returncode == 0, first.stderr
    assert second.returncode == 0, second.stderr
    assert "already disabled" in second.stdout
    assert json.loads(state.read_text()) == {"disabled": ["uv"]}
