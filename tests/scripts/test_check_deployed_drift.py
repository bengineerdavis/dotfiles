"""scripts/check-deployed-drift.py reports unmanaged deployed files.

A throwaway HOME holds the deployed tree and a fake `chezmoi managed` on
PATH supplies the managed list; HOME/REPO are pointed at a temporary
source tree so shadow detection runs without touching the repo.
"""

from __future__ import annotations

import importlib.util
import io
import os
import pathlib
import sys

SCRIPT = (
    pathlib.Path(__file__).resolve().parents[2] / "scripts" / "check-deployed-drift.py"
)


def _load(home: pathlib.Path, repo: pathlib.Path):
    spec = importlib.util.spec_from_file_location("check_deployed_drift", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    setattr(module, "HOME", home)  # noqa: B010 - script globals, set dynamically
    setattr(module, "REPO", repo)
    return module


def test_reports_unmanaged_files_and_shadows(tmp_path, monkeypatch):
    home = tmp_path / "home"
    repo = tmp_path / "repo"
    dep = home / "dotfiles"
    src = repo / "home" / "dotfiles"
    (dep / "apps" / "x" / "tasks").mkdir(parents=True)
    (src / "apps" / "x" / "tasks").mkdir(parents=True)
    (src / "apps" / "x" / "tasks" / "main.yaml").write_text("ok\n")
    (dep / "apps" / "x" / "tasks" / "main.yaml").write_text("ok\n")
    (dep / "apps" / "x" / "tasks" / "main.yml").write_text("stale\n")
    (dep / "apps" / "x" / "stray.txt").write_text("x\n")

    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    chezmoi = fake_bin / "chezmoi"
    chezmoi.write_text(
        "#!/usr/bin/env bash\nprintf '%s\\n' dotfiles/apps/x/tasks/main.yaml\n"
    )
    chezmoi.chmod(0o755)
    monkeypatch.setenv("PATH", f"{fake_bin}:{os.environ['PATH']}")

    module = _load(home, repo)
    buf = io.StringIO()
    old_out = sys.stdout
    try:
        sys.stdout = buf
        rc = module.main(["--target", str(dep)])
    finally:
        sys.stdout = old_out
    out = buf.getvalue()

    assert rc == 0
    assert "unmanaged files: 2" in out
    assert "apps/x/tasks/main.yml  shadows  home/dotfiles/apps/x/tasks/main.yaml" in out
