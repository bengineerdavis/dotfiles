#!/usr/bin/env python3
"""Report whether a PR's current head carries a passing Tests verification.

Advisory only: it blocks nothing. Run it before merging to confirm the CI
evidence belongs to the PR's headRefOid rather than a superseded commit (PR
#203 merged on a Tests run for 12441547b while the head was 256ddc6da).

Verified means the head SHA has a completed successful Tests workflow run (a
branch-sync `workflow_dispatch` run included) or a successful
`branch-sync/tests` commit status. Exit codes: 0 verified, 1 not verified,
2 error.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys

TESTS_WORKFLOW = "Tests"
SYNC_STATUS_CONTEXT = "branch-sync/tests"


def gh(args: list[str]) -> dict | list:
    result = subprocess.run(
        ["gh", "api", *args], text=True, capture_output=True, check=False
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip())
    text = result.stdout.strip()
    return json.loads(text) if text else {}


def repository_from_origin() -> str | None:
    result = subprocess.run(
        ["git", "config", "--get", "remote.origin.url"],
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode:
        return None
    match = re.search(r"github\.com[:/]([^/]+)/([^/]+?)(?:\.git)?\s*$", result.stdout)
    return f"{match.group(1)}/{match.group(2)}" if match else None


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pr", help="pull request number")
    parser.add_argument("--repo", help="owner/name (default: origin remote)")
    args = parser.parse_args(argv)

    repository = args.repo or repository_from_origin()
    if not repository:
        print(
            "could not resolve the repository; pass --repo owner/name", file=sys.stderr
        )
        return 2

    try:
        detail = gh([f"repos/{repository}/pulls/{args.pr}"])
        if not isinstance(detail, dict) or not isinstance(detail.get("head"), dict):
            raise RuntimeError("invalid pull-request detail")
        head = detail["head"]
        sha = head["sha"]
        ref = head.get("ref", "?")
        state = detail.get("state", "?")
        runs = gh(
            [
                "-X",
                "GET",
                f"repos/{repository}/actions/runs",
                "-f",
                f"head_sha={sha}",
                "-f",
                "per_page=100",
            ]
        )
        if not isinstance(runs, dict) or not isinstance(
            runs.get("workflow_runs"), list
        ):
            raise RuntimeError("invalid workflow run list")
        statuses = gh([f"repos/{repository}/commits/{sha}/status"])
        if not isinstance(statuses, dict):
            raise RuntimeError("invalid commit status")
    except (KeyError, TypeError, RuntimeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2

    tests_runs = [
        run
        for run in runs["workflow_runs"]
        if isinstance(run, dict)
        and run.get("name") == TESTS_WORKFLOW
        and run.get("head_sha") == sha
    ]
    passing = [
        run
        for run in tests_runs
        if run.get("status") == "completed" and run.get("conclusion") == "success"
    ]
    sync_status = [
        entry
        for entry in statuses.get("statuses", [])
        if isinstance(entry, dict)
        and entry.get("context") == SYNC_STATUS_CONTEXT
        and entry.get("state") == "success"
    ]

    print(f"PR #{args.pr} head {sha} ({ref}) state={state}")
    for run in passing:
        print(
            f"  Tests run {run.get('id')} event={run.get('event')} "
            f"conclusion=success {run.get('html_url')}"
        )
    if sync_status:
        print(f"  commit status {SYNC_STATUS_CONTEXT}: success")

    if passing or sync_status:
        print("verified")
        return 0

    if tests_runs:
        seen = ", ".join(
            f"{run.get('event')}:{run.get('status')}/{run.get('conclusion')}"
            for run in tests_runs
        )
        print(f"not verified: no completed successful Tests run for {sha} ({seen})")
    else:
        print(
            f"not verified: no Tests run and no {SYNC_STATUS_CONTEXT} success for {sha}"
        )
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
