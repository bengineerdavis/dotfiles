"""The pre-push matrix delegates its judgement to the baseline gate."""

from __future__ import annotations

import importlib.util
import pathlib
from types import SimpleNamespace

REPO = pathlib.Path(__file__).resolve().parents[2]

_spec = importlib.util.spec_from_file_location(
    "check_python_matrix", REPO / "scripts" / "check_python_matrix.py"
)
assert _spec is not None and _spec.loader is not None
matrix = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(matrix)


def _junit(path: pathlib.Path, name: str) -> pathlib.Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "<testsuites><testsuite tests='1' skipped='1'>"
        f"<testcase classname='tests.x' name='{name}'>"
        "<skipped message='skip'/></testcase>"
        "</testsuite></testsuites>"
    )
    return path


def test_combine_junit_merges_every_env(tmp_path):
    first = _junit(tmp_path / "a.xml", "test_a")
    second = _junit(tmp_path / "b.xml", "test_b")
    destination = tmp_path / "merged.xml"
    matrix._combine_junit([first, second], destination)
    cases = destination.read_text().count("<testcase")
    assert cases == 2
    assert "test_a" in destination.read_text()
    assert "test_b" in destination.read_text()


def test_main_passes_junit_to_the_gate(tmp_path, monkeypatch):
    monkeypatch.setattr(matrix, "REPO", tmp_path)
    monkeypatch.setattr(matrix, "GATE", tmp_path / "gate.py")
    calls: list[list[str]] = []

    def fake_run(command, **kwargs):
        calls.append(command)
        if command[0] == "uv":
            _junit(tmp_path / ".tox" / "3.12" / "tmp" / "junit.xml", "test_a")
            return SimpleNamespace(stdout="1 passed, 1 skipped in 1.0s\n", stderr="")
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(matrix.subprocess, "run", fake_run)
    assert matrix.main() == 0
    gate_command = calls[-1]
    assert "--junit" in gate_command
    assert gate_command[gate_command.index("--junit") + 1].endswith("junit.xml")


def test_main_fails_closed_without_junit(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(matrix, "REPO", tmp_path)
    monkeypatch.setattr(matrix, "GATE", tmp_path / "gate.py")

    def fake_run(command, **kwargs):
        return SimpleNamespace(stdout="1 passed in 1.0s\n", stderr="")

    monkeypatch.setattr(matrix.subprocess, "run", fake_run)
    assert matrix.main() == 2
    assert "no JUnit XML" in capsys.readouterr().err
