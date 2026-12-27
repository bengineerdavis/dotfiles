"""Run scripts/check_main_commit.py against disposable git repositories."""

from __future__ import annotations

import os
import pathlib
import subprocess
import sys
from dataclasses import dataclass

import importlib.util

import pytest

SCRIPT = (
    pathlib.Path(__file__).resolve().parents[2] / "scripts" / "check_main_commit.py"
)

_spec = importlib.util.spec_from_file_location("check_main_commit", SCRIPT)
assert _spec is not None and _spec.loader is not None
_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_module)

AGENT_ENV = {"OPENCODE": "1", "AI_AGENT": "opencode", "AGENT": "1"}
APPROVAL_ENV_VAR = "MAIN_COMMIT_APPROVED"

# Every marker the guard reads, plus the approval variable: scrubbed from
# the inherited environment so a harness-launched pytest run (CLAUDECODE=1,
# etc.) cannot leak into scenario(agent=False).
INHERITED_MARKERS = set(_module.AGENT_ENV_VARS) | {_module.APPROVAL_ENV_VAR}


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
    invocation = iter(range(1, 1000))

    def _scenario(
        *,
        branch: str = "main",
        agent: bool = True,
        approved: bool | str | None = None,
        merge: bool = False,
        detach: bool = False,
        allowlist: str | None = None,
        allowlist_index: str | None = None,
        config: dict[str, str] | None = None,
        gitlink: str | None = None,
        staged_raw: bytes | None = None,
        tags: tuple[str, ...] = (),
        run_env: dict[str, str] | None = None,
        repo_suffix: str = "",
        separate_git_dir: bool = False,
        symbolic_ref: bytes | None = None,
        agent_env: dict[str, str] | None = None,
        staged: dict[str, str] | None = None,
        staged_omit_default: bool = False,
        rename: tuple[str, str] | None = None,
    ) -> Run:
        repo = tmp_path / f"{repo_suffix}repo{next(invocation)}"
        repo.mkdir()
        gitdir = repo / ".git"
        if separate_git_dir:
            # A non-ASCII common gitdir: --git-path output then carries the
            # non-ASCII bytes that the decode contract must survive.
            gitdir = tmp_path / f"gitdir-café-{next(invocation)}"
            subprocess.run(
                [
                    "git",
                    "init",
                    "--quiet",
                    "--initial-branch",
                    "main",
                    f"--separate-git-dir={gitdir}",
                    str(repo),
                ],
                check=True,
                capture_output=True,
            )
        else:
            _git(repo, "init", "--initial-branch", "main", "-q")
        _git(repo, "config", "user.email", "test@example.com")
        _git(repo, "config", "user.name", "Test")
        for key, value in (config or {}).items():
            _git(repo, "config", key, value)
        (repo / "seed.txt").write_text("seed\n")
        _git(repo, "add", "seed.txt")
        _git(repo, "commit", "-q", "-m", "seed")
        for tag in tags:
            _git(repo, "tag", tag)
        if symbolic_ref is not None:
            subprocess.run(
                [b"git", b"symbolic-ref", b"HEAD", symbolic_ref],
                cwd=str(repo),
                check=True,
                capture_output=True,
            )
        if merge:
            parent = _seed_second_commit(repo)
            (gitdir / "MERGE_HEAD").write_text(parent + "\n")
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
        if allowlist_index is not None:
            # Stage a DIFFERENT allowlist than the working tree carries:
            # the index text is what a correct guard evaluates; the
            # worktree text is what an index-reading bug would see.
            (repo / ".main-commit-allowlist").write_text(allowlist_index)
            _git(repo, "add", ".main-commit-allowlist")
            if allowlist is not None:
                (repo / ".main-commit-allowlist").write_text(
                    allowlist + ".main-commit-allowlist\n"
                )
        if not staged_omit_default:
            for name, content in (staged or {"docs/notes.md": "x\n"}).items():
                target = repo / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(content)
                _git(repo, "add", name)
        if rename is not None:
            source, destination = rename
            _git(repo, "commit", "-q", "-m", "seed rename source")
            pathlib.Path(repo, destination).parent.mkdir(parents=True, exist_ok=True)
            _git(repo, "mv", source, destination)
        if gitlink is not None:
            # A gitlink (submodule pointer) staged via the index directly,
            # with a placeholder SHA — the guard must still enumerate it.
            _git(
                repo,
                "update-index",
                "--add",
                "--cacheinfo",
                "160000",
                "0123456789abcdef0123456789abcdef01234567",
                gitlink,
            )
        if staged_raw is not None:
            # A path with raw non-UTF-8 bytes, staged through the INDEX
            # only: APFS and other filesystems reject such names on disk,
            # so the blob is hashed from bytes and the path enters the
            # index via --index-info without ever touching the working
            # tree. The guard reads the staged diff, which is all it needs.
            blob = subprocess.run(
                ["git", "hash-object", "-w", "--stdin", "--path", "x"],
                cwd=str(repo),
                input=staged_raw + b"\n",
                check=True,
                capture_output=True,
            ).stdout.strip()
            index_info = b"100644 " + blob + b"\t" + staged_raw + b"\n"
            subprocess.run(
                ["git", "update-index", "-z", "--index-info"],
                cwd=str(repo),
                input=index_info,
                check=True,
                capture_output=True,
            )
        env = {
            key: value
            for key, value in os.environ.items()
            if key not in INHERITED_MARKERS
        }
        if agent:
            env.update(AGENT_ENV)
        if agent_env is not None:
            env.update(agent_env)
        if approved is not None:
            env[APPROVAL_ENV_VAR] = "1" if approved is True else str(approved)
        for key, value in (run_env or {}).items():
            env[key] = value
        result = subprocess.run(
            [sys.executable, str(SCRIPT)],
            cwd=repo,
            env=env,
            capture_output=True,
            text=True,
        )
        return Run(result.returncode, result.stdout + result.stderr)

    return _scenario
