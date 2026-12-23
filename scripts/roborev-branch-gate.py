#!/usr/bin/env python3
"""Gate a push with roborev's whole-branch review.

pre-push supplies the pushed ref and commit (PRE_COMMIT_LOCAL_BRANCH,
PRE_COMMIT_REMOTE_BRANCH, PRE_COMMIT_TO_REF); those win over the checked-out
HEAD, so `git push origin feature` from main still reviews feature and an
explicit `<sha>:refs/heads/feature` push reviews the pushed commit. Skips a
host without roborev, main, a detached HEAD, tags, deletions, and a branch
with no commits beyond its review base (roborev `review --branch` exits 1 on
an empty range). prek 0.5.7 runs pre-push hooks only for the first ref in a
multi-ref push (prek #2842), so push branches separately.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def git(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], text=True, capture_output=True, check=False)


def env(name: str) -> str:
    return os.environ.get(name, "").strip()


def current_branch() -> str:
    head = git("symbolic-ref", "--short", "-q", "HEAD")
    return head.stdout.strip() if head.returncode == 0 else ""


def rebase_in_progress() -> bool:
    gitdir = git("rev-parse", "--absolute-git-dir")
    if gitdir.returncode:
        return False
    base = Path(gitdir.stdout.strip())
    return any((base / name).is_dir() for name in ("rebase-merge", "rebase-apply"))


def pushed_commit() -> str:
    """The immutable pushed commit to review, or "" when the push is skipped."""
    local = env("PRE_COMMIT_LOCAL_BRANCH")
    remote = env("PRE_COMMIT_REMOTE_BRANCH")
    target = env("PRE_COMMIT_TO_REF") or "HEAD"
    destination = remote or local
    if destination.startswith("refs/tags/"):
        return ""
    if destination == "refs/heads/main":
        return ""
    if set(target) == {"0"}:
        return ""
    resolved = git("rev-parse", "--verify", "--quiet", f"{target}^{{commit}}")
    if resolved.returncode:
        return ""
    sha = resolved.stdout.strip()
    if remote:
        return sha if remote.startswith("refs/heads/") else ""
    if local.startswith("refs/heads/"):
        return "" if local == "refs/heads/main" else sha
    head = current_branch()
    if not head or head == "main":
        return ""  # genuine detached HEAD (or on main)
    return sha


def main() -> int:
    if shutil.which("roborev") is None:
        return 0
    sha = pushed_commit()
    if not sha:
        return 0
    if rebase_in_progress():
        print(
            "roborev branch gate: rebase in progress; finish it before pushing",
            file=sys.stderr,
        )
        return 1
    base = "origin/main"
    if git("rev-parse", "--verify", "--quiet", base).returncode:
        base = "main"
    if git("rev-parse", "--verify", "--quiet", base).returncode:
        return 0
    count = git("rev-list", "--count", f"{base}..{sha}")
    if count.returncode == 0 and count.stdout.strip() == "0":
        return 0
    with tempfile.TemporaryDirectory(prefix="roborev-hooks-") as hooks_dir:
        review_env = dict(os.environ)
        review_env.update(
            {
                "GIT_CONFIG_COUNT": "1",
                "GIT_CONFIG_KEY_0": "core.hooksPath",
                "GIT_CONFIG_VALUE_0": hooks_dir,
            }
        )
        review = subprocess.run(
            [
                "roborev",
                "review",
                f"--branch={sha}",
                "--base",
                base,
                "--wait",
                "--reasoning",
                "high",
                "--min-severity",
                "medium",
            ],
            env=review_env,
            text=True,
            capture_output=True,
            check=False,
        )
    if review.returncode == 0:
        return 0
    output = review.stdout.strip() or review.stderr.strip()
    if output:
        print(output, file=sys.stderr)
    return review.returncode


if __name__ == "__main__":
    sys.exit(main())
