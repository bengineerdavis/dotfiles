#!/usr/bin/env python3
"""Clean-merge behind same-repository GitHub PRs, or report in dry-run mode."""

import argparse
import json
import os
import subprocess
import sys
import time


def call(args: list[str]) -> dict | list:
    result = subprocess.run(
        ["gh", "api", *args], text=True, capture_output=True, check=False
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip())
    text = result.stdout.strip()
    return json.loads(text) if text else {}


def wait_for_new_head(repository: str, number: int, previous_sha: str) -> str | None:
    """The update-branch endpoint answers 202 and merges asynchronously."""
    attempts = int(os.environ.get("BRANCH_SYNC_POLL_ATTEMPTS", "15"))
    delay = float(os.environ.get("BRANCH_SYNC_POLL_SECONDS", "2"))
    for attempt in range(attempts):
        detail = call([f"repos/{repository}/pulls/{number}"])
        head = detail.get("head") if isinstance(detail, dict) else None
        sha = head.get("sha") if isinstance(head, dict) else None
        if isinstance(sha, str) and sha and sha != previous_sha:
            return sha
        if attempt + 1 < attempts:
            time.sleep(delay)
    return None


def head_has_tests_result(repository: str, sha: str) -> bool:
    """True when Tests ran or will run on this head by an eligible event.

    A pull_request run created by the sync's github.token update stays in
    action_required and executes nothing. A workflow_dispatch run (this
    sync's verification) or any other pull_request run is a real result.
    """
    runs = call(
        [
            "-X",
            "GET",
            f"repos/{repository}/actions/workflows/tests.yml/runs",
            "-f",
            f"head_sha={sha}",
            "-f",
            "per_page=100",
        ]
    )
    if not isinstance(runs, dict) or not isinstance(runs.get("workflow_runs"), list):
        raise RuntimeError("invalid workflow run list")
    for run in runs["workflow_runs"]:
        if not isinstance(run, dict):
            continue
        if run.get("event") == "workflow_dispatch":
            return True
        if (
            run.get("event") == "pull_request"
            and run.get("conclusion") != "action_required"
        ):
            return True
    return False


def dispatch_tests(repository: str, ref: str, base: str) -> None:
    """The update ran under GITHUB_TOKEN, so its push starts no workflow run
    (checks from workflow_dispatch are PR-ineligible). workflow_dispatch is the
    documented exception that starts a run; the run reports itself as a commit
    status on the head.
    """
    call(
        [
            "-X",
            "POST",
            f"repos/{repository}/actions/workflows/tests.yml/dispatches",
            "-f",
            f"ref={ref}",
            "-f",
            f"inputs[base]={base}",
        ]
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    repository = os.environ.get("GH_REPOSITORY")
    if not repository:
        print("GH_REPOSITORY must be owner/repo", file=sys.stderr)
        return 2

    try:
        settings = call([f"repos/{repository}"])
        if not isinstance(settings, dict) or not settings.get("allow_update_branch"):
            raise RuntimeError(
                "allow_update_branch is disabled. On GitHub, enable "
                "'Always suggest updating pull request branches'."
            )
        default_branch = settings.get("default_branch")
        if not isinstance(default_branch, str) or not default_branch:
            raise RuntimeError("the repository did not report its default branch")

        failures = []
        page = 1
        while True:
            prs = call(
                [
                    "-X",
                    "GET",
                    f"repos/{repository}/pulls",
                    "-f",
                    "state=open",
                    "-f",
                    "per_page=100",
                    "-f",
                    f"page={page}",
                ]
            )
            if not isinstance(prs, list):
                raise RuntimeError("GitHub returned an invalid pull-request list")
            for item in prs:
                if not isinstance(item, dict) or not isinstance(
                    item.get("number"), int
                ):
                    raise RuntimeError("GitHub returned an invalid pull-request entry")
                number = item["number"]
                try:
                    detail = call([f"repos/{repository}/pulls/{number}"])
                    if not isinstance(detail, dict):
                        raise RuntimeError("invalid pull-request detail")
                    head = detail["head"]
                    if head["repo"]["full_name"] != repository:
                        print(f"#{number}: fork; no update attempted")
                        continue
                    base = detail["base"]["ref"]
                    if base != default_branch:
                        print(f"#{number}: stacked on {base}; manual update required")
                        continue
                    comparison = call(
                        [f"repos/{repository}/compare/{default_branch}...{head['sha']}"]
                    )
                    if not isinstance(comparison, dict) or not isinstance(
                        comparison.get("behind_by"), int
                    ):
                        raise RuntimeError("invalid branch comparison")
                    if comparison["behind_by"] == 0:
                        # A head that is up to date still needs verification: a
                        # dispatch that failed, or an update that landed after
                        # the poll timeout, leaves it without a Tests run and
                        # behind_by stays 0 on every later pulse.
                        if not args.dry_run and not head_has_tests_result(
                            repository, head["sha"]
                        ):
                            dispatch_tests(
                                repository, head["ref"], detail["base"]["sha"]
                            )
                            print(f"#{number}: up to date; tests dispatched")
                        else:
                            print(f"#{number}: up to date")
                        continue
                    if args.dry_run:
                        print(
                            f"#{number}: {comparison['behind_by']} commits behind; "
                            "clean merge would be requested"
                        )
                        continue
                    call(
                        [
                            "-X",
                            "PUT",
                            f"repos/{repository}/pulls/{number}/update-branch",
                            "-f",
                            f"expected_head_sha={head['sha']}",
                        ]
                    )
                    if wait_for_new_head(repository, number, head["sha"]) is None:
                        raise RuntimeError(
                            "branch update not observed; tests not dispatched"
                        )
                    dispatch_tests(repository, head["ref"], detail["base"]["sha"])
                    print(f"#{number}: clean merge update requested; tests dispatched")
                except (KeyError, TypeError, RuntimeError) as error:
                    failures.append(f"#{number}: {error}")
            if len(prs) < 100:
                break
            page += 1
    except (KeyError, TypeError, RuntimeError) as error:
        print(f"branch sync failed: {error}", file=sys.stderr)
        return 1

    for failure in failures:
        print(f"branch sync needs attention: {failure}", file=sys.stderr)
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
