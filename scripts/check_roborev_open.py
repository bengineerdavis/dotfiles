#!/usr/bin/env python3
"""Pre-push gate: fail when a pushed commit has an open failing roborev review.

Roborev reviews every commit via its post-commit hook, but nothing surfaced a
failed review before this check: PR #204 and #211 each merged with several
`verdict: fail` reviews still open (`closed=false`), and the findings were
only discovered when someone asked. See roborev job list/show/comment/close.

Scope: only commits this push would send (upstream..HEAD, or origin/main..HEAD
for a branch without upstream). Existing open reviews on older main commits do
not block unrelated pushes — a gate red on arrival is a gate everyone learns
to bypass.

Fail-open when roborev is unavailable (not installed, daemon down, bad JSON):
the same rule the roborev-flush hook carries — a daemon that is down must not
block a push.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from typing import Any


def _git(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        capture_output=True,
        text=True,
        check=False,
    )


def pushed_commits() -> set[str]:
    """Full SHAs this push would send."""
    for base in ("@{upstream}", "origin/main"):
        rev = _git("rev-parse", "--verify", "--quiet", base)
        if rev.returncode != 0:
            continue
        out = _git("rev-list", f"{base}..HEAD")
        if out.returncode == 0:
            return {line.strip() for line in out.stdout.splitlines() if line.strip()}
    # No upstream or origin/main: check only HEAD so a first push is covered.
    head = _git("rev-parse", "HEAD")
    if head.returncode == 0:
        return {head.stdout.strip()}
    return set()


def _is_fail(verdict: Any) -> bool:
    return str(verdict).lower() in {"f", "fail"}


def _ref_matches(git_ref: Any, commits: set[str]) -> bool:
    """True when the job's git_ref names one of the pushed commits."""
    if not isinstance(git_ref, str):
        return False
    for token in re.findall(r"[0-9a-f]{7,40}", git_ref):
        if any(sha.startswith(token) or token.startswith(sha) for sha in commits):
            return True
    return False


def main() -> int:
    if shutil.which("roborev") is None:
        return 0

    commits = pushed_commits()
    if not commits:
        return 0

    branch = _git("symbolic-ref", "--short", "HEAD")
    branch_name = branch.stdout.strip() if branch.returncode == 0 else ""
    cmd = ["roborev", "job", "list", "--open", "--json", "--limit", "1000"]
    if branch_name:
        cmd += ["--branch", branch_name]
    listed = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if listed.returncode != 0:
        # Daemon down or CLI unusable: a push must not hang on roborev.
        return 0

    try:
        jobs = json.loads(listed.stdout)
    except json.JSONDecodeError:
        print(
            "roborev-open-reviews: could not parse job list; skipping", file=sys.stderr
        )
        return 0
    if not isinstance(jobs, list):
        return 0

    failing = [
        job
        for job in jobs
        if isinstance(job, dict)
        and not job.get("closed", False)
        and _is_fail(job.get("verdict"))
        and _ref_matches(job.get("git_ref"), commits)
    ]
    if not failing:
        return 0

    print(
        "roborev-open-reviews: open failing review(s) on pushed commits:",
        file=sys.stderr,
    )
    for job in failing:
        print(
            f"  #{job.get('id')} {job.get('commit_subject', '')}"
            f" — {job.get('web_url', '')}",
            file=sys.stderr,
        )
    print(
        '\nRead with `roborev job show <id>`, then `roborev job comment <id> "..."`'
        " and `roborev job close <id>` before pushing.",
        file=sys.stderr,
    )
    return 1


if __name__ == "__main__":
    sys.exit(main())
