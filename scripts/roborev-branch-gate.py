#!/usr/bin/env python3
"""Gate a push with roborev's whole-branch review.

pre-push supplies the pushed local branch and commit
(PRE_COMMIT_LOCAL_BRANCH, PRE_COMMIT_TO_REF); those win over the checked-out
HEAD, so `git push origin feature` from main still reviews feature. Skips a
host without roborev, main, a detached HEAD, tags, deletions, and a branch
with no commits beyond its review base (roborev `review --branch` exits 1
on an empty range).
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys


def git(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], text=True, capture_output=True, check=False)


def pushed_branch() -> str:
    local = os.environ.get("PRE_COMMIT_LOCAL_BRANCH", "").strip()
    if local.startswith("refs/heads/"):
        return local.removeprefix("refs/heads/")
    if local in ("", "HEAD"):
        head = git("symbolic-ref", "--short", "-q", "HEAD")
        return head.stdout.strip() if head.returncode == 0 else ""
    return ""


def main() -> int:
    if shutil.which("roborev") is None:
        return 0
    branch = pushed_branch()
    if not branch or branch == "main":
        return 0
    target = os.environ.get("PRE_COMMIT_TO_REF", "").strip() or "HEAD"
    if set(target) == {"0"}:
        return 0
    if git("rev-parse", "--verify", "--quiet", f"{target}^{{commit}}").returncode:
        return 0
    base = "origin/main"
    if git("rev-parse", "--verify", "--quiet", base).returncode:
        base = "main"
    if git("rev-parse", "--verify", "--quiet", base).returncode:
        return 0
    count = git("rev-list", "--count", f"{base}..{target}")
    if count.returncode == 0 and count.stdout.strip() == "0":
        return 0
    return subprocess.run(
        [
            "roborev",
            "review",
            f"--branch={branch}",
            "--base",
            base,
            "--wait",
            "--reasoning",
            "high",
            "--min-severity",
            "medium",
            "--quiet",
        ],
        check=False,
    ).returncode


if __name__ == "__main__":
    sys.exit(main())
