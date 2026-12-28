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

import pytest

SCRIPT = (
    pathlib.Path(__file__).resolve().parents[2] / "scripts" / "check_roborev_open.py"
)

ZERO = "0" * 40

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
    real_git = shutil.which("git") or "/usr/bin/git"
    git_wrapper = bin_dir / "git"
    git_wrapper.write_text(
        "#!/usr/bin/env bash\n"
        'if [ -n "${FAKE_GIT_FAIL:-}" ]; then\n'
        '  printf "%s\\n" "$*" | grep -qE "$FAKE_GIT_FAIL" && exit 128\n'
        "fi\n"
        f'exec "{real_git}" "$@"\n'
    )
    git_wrapper.chmod(0o755)
    fake = bin_dir / "roborev"
    fake.write_text(
        "#!/usr/bin/env bash\n"
        '[ -n "${FAKE_ARGS_LOG:-}" ] && printf "%s\\n" "$*" >> "$FAKE_ARGS_LOG"\n'
        'if [ -n "${FAKE_ROBOREV_EXIT:-}" ]; then exit "$FAKE_ROBOREV_EXIT"; fi\n'
        'case "$1 $2" in\n'
        '  "job wait")\n'
        '    if [ -n "${FAKE_ROBOREV_AFTER:-}" ]; then\n'
        '      cp "$FAKE_ROBOREV_AFTER" "$FAKE_ROBOREV_JSON"\n'
        "    fi\n"
        "    exit 0\n"
        "    ;;\n"
        '  "job list")\n'
        '    cat "$FAKE_ROBOREV_JSON"\n'
        "    exit 0\n"
        "    ;;\n"
        "esac\n"
        "exit 0\n"
    )
    fake.chmod(0o755)
    return bin_dir


def _run(
    tmp_path,
    repo,
    jobs=None,
    *,
    exit_code="",
    after_jobs=None,
    input_text="",
    args_log=None,
    fake_git_fail="",
    args=None,
):
    jobs_file = tmp_path / "jobs.json"
    jobs_file.write_text(json.dumps(jobs if jobs is not None else []))
    after_file = ""
    if after_jobs is not None:
        path = tmp_path / "after.json"
        path.write_text(json.dumps(after_jobs))
        after_file = str(path)
    bin_dir = _fake_bin(tmp_path)
    env = dict(os.environ)
    env["FAKE_ROBOREV_JSON"] = str(jobs_file)
    env["FAKE_ROBOREV_EXIT"] = exit_code
    env["FAKE_ROBOREV_AFTER"] = after_file
    if args_log is not None:
        env["FAKE_ARGS_LOG"] = str(args_log)
    env["FAKE_GIT_FAIL"] = fake_git_fail
    env["PATH"] = f"{bin_dir}{os.pathsep}{env['PATH']}"
    return subprocess.run(
        [sys.executable, str(SCRIPT), *(args or [])],
        cwd=repo,
        env=env,
        input=input_text,
        capture_output=True,
        text=True,
        check=False,
    )


def _fail_job(job_id: int, git_ref: str) -> dict:
    return {
        "id": job_id,
        "git_ref": git_ref,
        "verdict": "F",
        "closed": False,
        "commit_subject": "feature change",
        "web_url": f"http://127.0.0.1/reviews/{job_id}",
    }


def test_open_fail_on_pushed_commit_blocks(tmp_path):
    repo, _main, feature = _repo(tmp_path)
    result = _run(tmp_path, repo, [_fail_job(7, feature)])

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
    result = _run(tmp_path, repo, [_fail_job(9, main)])

    assert result.returncode == 0


def test_queued_review_is_waited_then_blocks(tmp_path):
    repo, _main, feature = _repo(tmp_path)
    queued = [
        {
            "id": 11,
            "git_ref": feature,
            "verdict": None,
            "closed": False,
            "status": "queued",
        }
    ]
    result = _run(tmp_path, repo, queued, after_jobs=[_fail_job(11, feature)])

    assert result.returncode == 1
    assert "#11" in result.stderr


def test_ref_update_line_for_non_head_branch(tmp_path):
    repo, main, feature = _repo(tmp_path)
    _git(repo, "checkout", "main")
    line = f"refs/heads/feature {feature} refs/heads/feature {main}\n"
    result = _run(tmp_path, repo, [_fail_job(12, feature)], input_text=line)

    assert result.returncode == 1


def test_first_push_multiple_commits_checks_all(tmp_path):
    repo, _main, first_feature = _repo(tmp_path)
    (repo / "c.txt").write_text("c\n")
    _git(repo, "add", "c.txt")
    _git(repo, "commit", "-m", "second feature change")
    tip = _git(repo, "rev-parse", "HEAD")
    _git(repo, "checkout", "main")
    line = f"refs/heads/feature {tip} refs/heads/feature {ZERO}\n"
    result = _run(tmp_path, repo, [_fail_job(13, first_feature)], input_text=line)

    assert result.returncode == 1


def test_deletion_does_not_block(tmp_path):
    repo, _main, _feature = _repo(tmp_path)
    args_log = tmp_path / "args.log"
    line = f"(delete) {ZERO} refs/heads/feature {ZERO}\n"
    result = _run(tmp_path, repo, [], input_text=line, args_log=args_log)

    assert result.returncode == 0
    assert not args_log.exists(), "roborev should not be queried for a deletion"


def test_query_is_unlimited_and_all_branches(tmp_path):
    repo, _main, feature = _repo(tmp_path)
    args_log = tmp_path / "args.log"
    result = _run(tmp_path, repo, [], args_log=args_log)

    assert result.returncode == 0
    logged = args_log.read_text()
    assert "--limit 0" in logged
    assert "--all-branches" in logged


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
        input="",
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "could not parse" in result.stderr


def test_missing_roborev_does_not_block(tmp_path):
    repo, _main, _feature = _repo(tmp_path)
    git_dir = str(pathlib.Path(shutil.which("git") or "/usr/bin/git").parent)
    env = dict(os.environ)
    env["PATH"] = git_dir
    result = subprocess.run(
        [sys.executable, str(SCRIPT)],
        cwd=repo,
        env=env,
        input="",
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0


def test_new_ref_at_published_tip_has_nothing_to_check(tmp_path):
    repo, main, _feature = _repo(tmp_path)
    _git(repo, "remote", "add", "origin", "https://example.com/origin.git")
    _git(repo, "update-ref", "refs/remotes/origin/main", main)
    _git(repo, "checkout", "main")
    args_log = tmp_path / "args.log"
    line = f"refs/heads/published {main} refs/heads/published {ZERO}\n"
    result = _run(
        tmp_path, repo, [_fail_job(14, main)], input_text=line, args_log=args_log
    )

    assert result.returncode == 0
    assert not args_log.exists(), "roborev should not be queried with no new commits"


def test_absent_remote_sha_falls_back_to_remote_refs(tmp_path):
    repo, main, feature = _repo(tmp_path)
    _git(repo, "update-ref", "refs/remotes/origin/main", main)
    _git(repo, "checkout", "main")
    absent_remote = "a" * 40
    line = f"refs/heads/feature {feature} refs/heads/feature {absent_remote}\n"
    result = _run(tmp_path, repo, [_fail_job(15, feature)], input_text=line)

    assert result.returncode == 1


def test_destination_remote_is_used_for_exclusion(tmp_path):
    repo, main, _feature = _repo(tmp_path)
    _git(repo, "remote", "add", "upstream", "https://example.com/up.git")
    _git(repo, "update-ref", "refs/remotes/origin/main", main)
    absent_remote = "b" * 40
    line = f"refs/heads/main {main} refs/heads/main {absent_remote}\n"
    result = _run(
        tmp_path,
        repo,
        [_fail_job(16, main)],
        input_text=line,
        args=["upstream", "https://example.com/up.git"],
    )

    assert result.returncode == 1


def test_origin_exclusion_failure_falls_back_to_full_history(tmp_path):
    repo, _main, feature = _repo(tmp_path)
    _git(repo, "remote", "add", "origin", "https://example.com/origin.git")
    absent_remote = "c" * 40
    line = f"refs/heads/feature {feature} refs/heads/feature {absent_remote}\n"
    result = _run(
        tmp_path,
        repo,
        [_fail_job(17, feature)],
        input_text=line,
        fake_git_fail="rev-list .*--not --remotes",
    )

    assert result.returncode == 1
    assert "#17" in result.stderr
    assert "refusing to push unchecked" not in result.stderr


def test_enumeration_failure_refuses_the_push(tmp_path):
    repo, _main, feature = _repo(tmp_path)
    line = f"refs/heads/feature {feature} refs/heads/feature {ZERO}\n"
    result = _run(
        tmp_path,
        repo,
        [],
        input_text=line,
        fake_git_fail="rev-list",
    )

    assert result.returncode == 1
    assert "refusing to push unchecked" in result.stderr


@pytest.mark.parametrize(
    "destination",
    ["https://example.com/other.git", "unknown-remote"],
    ids=["url", "unknown-name"],
)
def test_explicit_url_or_unknown_destination_does_not_fall_back_to_origin(
    tmp_path, destination
):
    repo, main, _feature = _repo(tmp_path)
    _git(repo, "remote", "add", "origin", "https://example.com/origin.git")
    _git(repo, "update-ref", "refs/remotes/origin/main", main)
    absent_remote = "d" * 40
    line = f"refs/heads/main {main} refs/heads/main {absent_remote}\n"
    result = _run(
        tmp_path,
        repo,
        [_fail_job(18, main)],
        input_text=line,
        args=[destination, destination],
    )

    assert result.returncode == 1
    assert "#18" in result.stderr
    assert "refusing to push unchecked" not in result.stderr
