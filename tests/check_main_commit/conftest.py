"""Run scripts/check_main_commit.py against disposable git repositories."""

from __future__ import annotations

import os
import pathlib
import subprocess
import sys
from dataclasses import dataclass

import pytest

SCRIPT = (
    pathlib.Path(__file__).resolve().parents[2] / "scripts" / "check_main_commit.py"
)

AGENT_ENV = {"OPENCODE": "1", "AI_AGENT": "opencode", "AGENT": "1"}
APPROVAL_ENV_VAR = "MAIN_COMMIT_APPROVED"


@dataclass
class Run:
    returncode: int
    output: str


def _git(repo: pathlib.Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


def _seed_second_commit(repo: pathlib.Path) -> str:
    """Two commits so a parent SHA exists for a realistic MERGE_HEAD."""
    (repo / "seed2.txt").write_text("seed2\n")
    _git(repo, "add", "seed2.txt")
    _git(repo, "commit", "-q", "-m", "seed2")
    return subprocess.run(
        ["git", "rev-parse", "HEAD~1"],
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


@pytest.fixture
def scenario(tmp_path: pathlib.Path):
    """Build a disposable repo, stage files, run the guard script in it."""

    def _scenario(
        *,
        branch: str = "main",
        agent: bool = True,
        approved: bool = False,
        merge: bool = False,
        detach: bool = False,
        allowlist: str | None = None,
        staged: dict[str, str] | None = None,
    ) -> Run:
        repo = tmp_path / "repo"
        repo.mkdir()
        _git(repo, "init", "--initial-branch", "main", "-q")
        _git(repo, "config", "user.email", "test@example.com")
        _git(repo, "config", "user.name", "Test")
        (repo / "seed.txt").write_text("seed\n")
        _git(repo, "add", "seed.txt")
        _git(repo, "commit", "-q", "-m", "seed")
        if merge:
            parent = _seed_second_commit(repo)
            (repo / ".git" / "MERGE_HEAD").write_text(parent + "\n")
        if branch != "main":
            _git(repo, "switch", "-q", "-c", branch)
        if detach:
            _git(repo, "checkout", "-q", "--detach")
        if allowlist is not None:
            # The real file self-covers (.main-commit-allowlist authorizes
            # edits to itself); mirror that invariant so a scenario's
            # allowlist behaves like the shipped one.
            (repo / ".main-commit-allowlist").write_text(
                allowlist + ".main-commit-allowlist\n"
            )
            _git(repo, "add", ".main-commit-allowlist")
        for name, content in (staged or {"docs/notes.md": "x\n"}).items():
            target = repo / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content)
            _git(repo, "add", name)
        env = {
            key: value
            for key, value in os.environ.items()
            if key not in AGENT_ENV and key != APPROVAL_ENV_VAR
        }
        if agent:
            env.update(AGENT_ENV)
        if approved:
            env[APPROVAL_ENV_VAR] = "1"
        result = subprocess.run(
            [sys.executable, str(SCRIPT)],
            cwd=repo,
            env=env,
            capture_output=True,
            text=True,
        )
        return Run(result.returncode, result.stdout + result.stderr)

    return _scenario
