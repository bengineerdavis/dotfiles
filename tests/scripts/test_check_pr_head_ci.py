"""CLI tests for the advisory PR-head CI check."""

import json
import os
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).parents[2] / "scripts" / "check-pr-head-ci.py"
FIXTURE_SCRIPT = Path(__file__).parents[1] / "fixtures" / "gh_pr_head"
HEAD = "a" * 40
REPO = "owner/project"


def run_script(
    tmp_path: Path,
    *,
    args: list[str] | None = None,
    detail: dict | None = None,
    runs: list[dict] | None = None,
    status: dict | None = None,
    cwd: Path | None = None,
) -> subprocess.CompletedProcess[str]:
    fixture = tmp_path / "fixture.json"
    fixture.write_text(
        json.dumps(
            {
                "detail": detail
                or {"head": {"sha": HEAD, "ref": "feature"}, "state": "open"},
                "runs": runs or [],
                "status": status or {"statuses": []},
            }
        )
    )
    (tmp_path / "gh").write_text(
        FIXTURE_SCRIPT.read_text().replace(
            "#!/usr/bin/env python3", f"#!{sys.executable}", 1
        )
    )
    (tmp_path / "gh").chmod(0o755)
    env = os.environ.copy()
    env.pop("MISE_CONFIG_FILE", None)
    env.update(PR_HEAD_FIXTURE=str(fixture), PATH=f"{tmp_path}:{env['PATH']}")
    return subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            *(args if args is not None else ["7", "--repo", REPO]),
        ],
        env=env,
        cwd=str(cwd or tmp_path),
        text=True,
        capture_output=True,
        check=False,
    )


def make_tests_run(**overrides) -> dict:
    run = {
        "id": 42,
        "name": "Tests",
        "head_sha": HEAD,
        "event": "pull_request",
        "status": "completed",
        "conclusion": "success",
        "html_url": "https://example.invalid/run/42",
    }
    run.update(overrides)
    return run


def test_verified_by_a_successful_tests_run(tmp_path: Path) -> None:
    result = run_script(tmp_path, runs=[make_tests_run()])

    assert result.returncode == 0, result.stderr
    assert "verified" in result.stdout
    assert HEAD in result.stdout


def test_action_required_run_is_not_verification(tmp_path: Path) -> None:
    result = run_script(tmp_path, runs=[make_tests_run(conclusion="action_required")])

    assert result.returncode == 1
    assert "not verified" in result.stdout
    assert "action_required" in result.stdout


def test_verified_by_the_branch_sync_commit_status(tmp_path: Path) -> None:
    result = run_script(
        tmp_path,
        status={"statuses": [{"context": "branch-sync/tests", "state": "success"}]},
    )

    assert result.returncode == 0, result.stderr
    assert "branch-sync/tests" in result.stdout
    assert "verified" in result.stdout


def test_a_failed_status_and_no_successful_run_is_not_verified(tmp_path: Path) -> None:
    result = run_script(
        tmp_path,
        status={"statuses": [{"context": "branch-sync/tests", "state": "failure"}]},
        runs=[make_tests_run(conclusion="failure")],
    )

    assert result.returncode == 1
    assert "not verified" in result.stdout


def test_repository_defaults_to_the_origin_remote(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True)
    subprocess.run(
        [
            "git",
            "-C",
            str(repo),
            "remote",
            "add",
            "origin",
            "git@github.com:owner/project.git",
        ],
        check=True,
    )

    result = run_script(tmp_path, args=["7"], runs=[make_tests_run()], cwd=repo)

    assert result.returncode == 0, result.stderr
    calls = json.loads((tmp_path / "calls.json").read_text())
    assert calls[0] == "repos/owner/project/pulls/7"


def test_missing_repository_and_no_origin_is_an_error(tmp_path: Path) -> None:
    empty = tmp_path / "empty"
    empty.mkdir()

    result = run_script(tmp_path, args=["7"], cwd=empty)

    assert result.returncode == 2
    assert "--repo" in result.stderr
