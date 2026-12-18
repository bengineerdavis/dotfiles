"""scripts/check_roborev_open.py fails on open failing reviews.

Uses a throwaway git repo and a fake roborev on PATH whose output is a
controlled JSON job list.
"""

from __future__ import annotations

import json
import os
import pathlib
import shutil
import subprocess
import sys

SCRIPT = (
    pathlib.Path(__file__).resolve().parents[2] / "scripts" / "check_roborev_open.py"
)

GIT_ENV = {
    "GIT_AUTHOR_NAME": "test",
    "GIT_AUTHOR_EMAIL": "test@example.com",
    "GIT_COMMITTER_NAME": "test",
    "GIT_COMMITTER_EMAIL": "test@example.com",
}


def _git(repo: pathlib.Path, *args: str) -> str:
    env = {**os.environ, **GIT_ENV}
    out = subprocess.run(
        ["git", *args],
        cwd=repo,
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    return out.stdout.strip()


def _repo(tmp_path: pathlib.Path) -> tuple[pathlib.Path, str, str]:
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-b", "main")
    (repo / "a.txt").write_text("a\n")
    _git(repo, "add", "a.txt")
    _git(repo, "commit", "-m", "first")
    main_sha = _git(repo, "rev-parse", "HEAD")
    _git(repo, "checkout", "-b", "feature")
    (repo / "b.txt").write_text("b\n")
    _git(repo, "add", "b.txt")
    _git(repo, "commit", "-m", "feature change")
    feature_sha = _git(repo, "rev-parse", "HEAD")
    _git(repo, "branch", "--set-upstream-to=main", "feature")
    return repo, main_sha, feature_sha


def _fake_bin(tmp_path: pathlib.Path) -> pathlib.Path:
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    fake = bin_dir / "roborev"
    fake.write_text(
        "#!/usr/bin/env bash\n"
        'if [ -n "${FAKE_ROBOREV_EXIT:-}" ]; then exit "$FAKE_ROBOREV_EXIT"; fi\n'
        'cat "$FAKE_ROBOREV_JSON"\n'
    )
    fake.chmod(0o755)
    return bin_dir


def _run(tmp_path, repo, jobs=None, *, exit_code="", path_prefix=None):
    jobs_file = tmp_path / "jobs.json"
    jobs_file.write_text(json.dumps(jobs if jobs is not None else []))
    bin_dir = _fake_bin(tmp_path)
    env = dict(os.environ)
    env["FAKE_ROBOREV_JSON"] = str(jobs_file)
    env["FAKE_ROBOREV_EXIT"] = exit_code
    prefix = path_prefix if path_prefix is not None else bin_dir
    env["PATH"] = f"{prefix}{os.pathsep}{env['PATH']}"
    return subprocess.run(
        [sys.executable, str(SCRIPT)],
        cwd=repo,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def test_open_fail_on_pushed_commit_blocks(tmp_path):
    repo, _main, feature = _repo(tmp_path)
    result = _run(
        tmp_path,
        repo,
        [
            {
                "id": 7,
                "git_ref": feature,
                "verdict": "F",
                "closed": False,
                "commit_subject": "feature change",
                "web_url": "http://127.0.0.1/reviews/7",
            }
        ],
    )

    assert result.returncode == 1
    assert "#7" in result.stderr
    assert "feature change" in result.stderr
    assert "roborev job close" in result.stderr


def test_passing_open_review_does_not_block(tmp_path):
    repo, _main, feature = _repo(tmp_path)
    result = _run(
        tmp_path,
        repo,
        [{"id": 8, "git_ref": feature, "verdict": "P", "closed": False}],
    )

    assert result.returncode == 0


def test_fail_on_commit_outside_the_push_range_does_not_block(tmp_path):
    repo, main, _feature = _repo(tmp_path)
    result = _run(
        tmp_path,
        repo,
        [{"id": 9, "git_ref": main, "verdict": "F", "closed": False}],
    )

    assert result.returncode == 0


def test_daemon_down_does_not_block(tmp_path):
    repo, _main, _feature = _repo(tmp_path)
    result = _run(tmp_path, repo, [], exit_code="1")

    assert result.returncode == 0


def test_unparseable_output_does_not_block(tmp_path):
    repo, _main, _feature = _repo(tmp_path)
    jobs_file = tmp_path / "jobs.json"
    jobs_file.write_text("not json")
    bin_dir = _fake_bin(tmp_path)
    env = dict(os.environ)
    env["FAKE_ROBOREV_JSON"] = str(jobs_file)
    env["PATH"] = f"{bin_dir}{os.pathsep}{env['PATH']}"
    result = subprocess.run(
        [sys.executable, str(SCRIPT)],
        cwd=repo,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "could not parse" in result.stderr


def test_missing_roborev_does_not_block(tmp_path):
    repo, _main, _feature = _repo(tmp_path)
    # A PATH containing git (for the script's git calls) but no roborev.
    git_dir = str(pathlib.Path(shutil.which("git") or "/usr/bin/git").parent)
    env = dict(os.environ)
    env["PATH"] = git_dir
    result = subprocess.run(
        [sys.executable, str(SCRIPT)],
        cwd=repo,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
