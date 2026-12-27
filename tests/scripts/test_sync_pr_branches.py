import json
import os
import subprocess
import sys
from pathlib import Path

import yaml

SCRIPT = Path(__file__).parents[2] / "scripts" / "sync-pr-branches.py"
REPO = "owner/project"
BRANCH_SYNC_WORKFLOW = (
    Path(__file__).parents[2] / ".github" / "workflows" / "branch-sync.yml"
)


def run_pulse(
    tmp_path: Path,
    *,
    pages: list[list[dict]] | None = None,
    settings: dict | None = None,
    failures: dict | None = None,
    hold_heads: list[int] | None = None,
    dispatch_failure: str | None = None,
    runs: list[dict] | None = None,
    env_extra: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    fixture = tmp_path / "fixture.json"
    fixture.write_text(
        json.dumps(
            {
                "pages": pages or [],
                "settings": settings
                or {"allow_update_branch": True, "default_branch": "main"},
                "failures": failures or {},
                "hold_heads": hold_heads or [],
                "dispatch_failure": dispatch_failure or "",
                "runs": runs or [],
                "details": {
                    **{
                        f"repos/{REPO}/pulls/{item['number']}": item
                        for page in pages or []
                        for item in page
                    },
                    **{
                        f"repos/{REPO}/compare/main...{item['head']['sha']}": {
                            "behind_by": item.get("behind_by", 1)
                        }
                        for page in pages or []
                        for item in page
                        if not item["head"]["repo"]["full_name"] != REPO
                        if item["base"]["ref"] == "main"
                    },
                },
            }
        )
    )
    env = os.environ.copy()
    env.pop("MISE_CONFIG_FILE", None)
    (tmp_path / "gh").write_text(
        (Path(__file__).parents[1] / "fixtures" / "gh")
        .read_text()
        .replace("#!/usr/bin/env python3", f"#!{sys.executable}", 1)
    )
    (tmp_path / "gh").chmod(0o755)
    env.update(
        GH_TOKEN="fixture",
        GH_REPOSITORY=REPO,
        BRANCH_SYNC_FIXTURE=str(fixture),
        PATH=f"{tmp_path}:{env['PATH']}",
        **(env_extra or {}),
    )
    return subprocess.run(
        [sys.executable, str(SCRIPT)],
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )


def pr(number: int, *, behind: int = 1, fork: bool = False, base: str = "main") -> dict:
    return {
        "number": number,
        "behind_by": behind,
        "head": {
            "ref": f"feature-{number}",
            "sha": f"head-{number}",
            "repo": {"full_name": "someone/fork" if fork else REPO},
        },
        "base": {"ref": base, "sha": f"base-{number}"},
    }


def test_only_behind_same_repository_prs_get_expected_head_updates(
    tmp_path: Path,
) -> None:
    result = run_pulse(
        tmp_path,
        pages=[[pr(1), pr(2, behind=0), pr(3, fork=True)]],
        runs=[{"head_sha": "head-2", "event": "pull_request", "conclusion": "success"}],
    )

    assert result.returncode == 0, result.stderr
    calls = json.loads((tmp_path / "calls.json").read_text())
    assert calls == [
        {
            "endpoint": f"repos/{REPO}/pulls/1/update-branch",
            "expected_head_sha": "head-1",
        },
        {
            "endpoint": f"repos/{REPO}/actions/workflows/tests.yml/dispatches",
            "ref": "feature-1",
            "base": "base-1",
        },
    ]


def test_all_pages_are_processed(tmp_path: Path) -> None:
    result = run_pulse(
        tmp_path,
        pages=[
            [pr(number, behind=0) for number in range(1, 101)],
            [pr(101)],
        ],
        runs=[
            {
                "head_sha": f"head-{number}",
                "event": "pull_request",
                "conclusion": "success",
            }
            for number in range(1, 101)
        ],
    )

    assert result.returncode == 0
    calls = json.loads((tmp_path / "calls.json").read_text())
    assert [call["endpoint"] for call in calls] == [
        f"repos/{REPO}/pulls/101/update-branch",
        f"repos/{REPO}/actions/workflows/tests.yml/dispatches",
    ]


def test_stacked_pr_is_reported_without_an_update(tmp_path: Path) -> None:
    result = run_pulse(tmp_path, pages=[[pr(1, base="parent-feature")]])

    assert result.returncode == 0
    assert "parent-feature" in result.stdout
    assert not (tmp_path / "calls.json").exists()


def test_disabled_native_update_capability_fails_before_listing(tmp_path: Path) -> None:
    result = run_pulse(
        tmp_path,
        pages=[[pr(1)]],
        settings={"allow_update_branch": False, "default_branch": "main"},
    )

    assert result.returncode != 0
    assert "allow_update_branch" in result.stderr
    assert not (tmp_path / "calls.json").exists()


def test_one_conflict_does_not_hide_other_updates_and_fails_the_run(
    tmp_path: Path,
) -> None:
    result = run_pulse(
        tmp_path,
        pages=[[pr(1), pr(2)]],
        failures={"1": {"status": 422, "message": "merge conflict"}},
    )

    assert result.returncode != 0
    assert "#1" in result.stderr
    calls = json.loads((tmp_path / "calls.json").read_text())
    assert [call["endpoint"] for call in calls] == [
        f"repos/{REPO}/pulls/1/update-branch",
        f"repos/{REPO}/pulls/2/update-branch",
        f"repos/{REPO}/actions/workflows/tests.yml/dispatches",
    ]


def test_update_that_never_lands_fails_without_dispatching(tmp_path: Path) -> None:
    result = run_pulse(
        tmp_path,
        pages=[[pr(1)]],
        hold_heads=[1],
        env_extra={
            "BRANCH_SYNC_POLL_ATTEMPTS": "2",
            "BRANCH_SYNC_POLL_SECONDS": "0",
        },
    )

    assert result.returncode != 0
    assert "not observed" in result.stderr
    calls = json.loads((tmp_path / "calls.json").read_text())
    assert [call["endpoint"] for call in calls] == [
        f"repos/{REPO}/pulls/1/update-branch",
    ]


def test_dispatch_failure_fails_the_run(tmp_path: Path) -> None:
    result = run_pulse(
        tmp_path,
        pages=[[pr(1)]],
        dispatch_failure="workflow access denied",
    )

    assert result.returncode != 0
    assert "workflow access denied" in result.stderr


def test_branch_sync_workflow_can_dispatch_tests() -> None:
    """Dispatching Tests from the sync needs actions: write."""
    workflow = yaml.safe_load(BRANCH_SYNC_WORKFLOW.read_text())
    assert workflow["permissions"]["actions"] == "write", (
        "the sync dispatches Tests after update-branch, which needs actions: write"
    )


def test_retry_dispatches_an_up_to_date_head_without_a_tests_result(
    tmp_path: Path,
) -> None:
    """A failed dispatch leaves behind_by 0; the next pulse retries."""
    result = run_pulse(
        tmp_path,
        pages=[[pr(1, behind=0)]],
        runs=[
            {
                "head_sha": "head-1",
                "event": "pull_request",
                "conclusion": "action_required",
            }
        ],
    )

    assert result.returncode == 0, result.stderr
    assert "up to date; tests dispatched" in result.stdout
    calls = json.loads((tmp_path / "calls.json").read_text())
    assert calls == [
        {
            "endpoint": f"repos/{REPO}/actions/workflows/tests.yml/dispatches",
            "ref": "feature-1",
            "base": "base-1",
        }
    ]


def test_up_to_date_head_with_a_dispatched_run_is_left_alone(tmp_path: Path) -> None:
    result = run_pulse(
        tmp_path,
        pages=[[pr(1, behind=0)]],
        runs=[{"head_sha": "head-1", "event": "workflow_dispatch"}],
    )

    assert result.returncode == 0
    assert "up to date" in result.stdout
    assert not (tmp_path / "calls.json").exists()


def test_up_to_date_head_with_a_real_pull_request_run_is_left_alone(
    tmp_path: Path,
) -> None:
    result = run_pulse(
        tmp_path,
        pages=[[pr(1, behind=0)]],
        runs=[{"head_sha": "head-1", "event": "pull_request", "conclusion": "success"}],
    )

    assert result.returncode == 0
    assert "up to date" in result.stdout
    assert not (tmp_path / "calls.json").exists()


def test_a_failed_dispatch_is_retried_on_the_next_pulse(tmp_path: Path) -> None:
    first = run_pulse(tmp_path, pages=[[pr(1)]], dispatch_failure="transient")
    assert first.returncode != 0

    retried = pr(1, behind=0)
    retried["head"]["sha"] = "updated-head-1"
    second = run_pulse(
        tmp_path,
        pages=[[retried]],
        runs=[
            {
                "head_sha": "updated-head-1",
                "event": "pull_request",
                "conclusion": "action_required",
            }
        ],
    )
    assert second.returncode == 0, second.stderr
    calls = json.loads((tmp_path / "calls.json").read_text())
    assert [call["endpoint"] for call in calls] == [
        f"repos/{REPO}/pulls/1/update-branch",
        f"repos/{REPO}/actions/workflows/tests.yml/dispatches",
        f"repos/{REPO}/actions/workflows/tests.yml/dispatches",
    ]
