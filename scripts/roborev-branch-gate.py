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


def git(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], text=True, capture_output=True, check=False)


def env(name: str) -> str:
    return os.environ.get(name, "").strip()


def current_branch() -> str:
    head = git("symbolic-ref", "--short", "-q", "HEAD")
    return head.stdout.strip() if head.returncode == 0 else ""


def push_target() -> tuple[str, str]:
    """Return (roborev branch ref, pushed commit), or ("", "") to skip."""
    local = env("PRE_COMMIT_LOCAL_BRANCH")
    remote = env("PRE_COMMIT_REMOTE_BRANCH")
    target = env("PRE_COMMIT_TO_REF") or "HEAD"
    if local.startswith("refs/tags/") or remote.startswith("refs/tags/"):
        return "", ""
    if local == "refs/heads/main" or remote == "refs/heads/main":
        return "", ""
    if set(target) == {"0"}:
        return "", ""
    target_ref = git("rev-parse", "--verify", "--quiet", f"{target}^{{commit}}")
    if target_ref.returncode:
        return "", ""
    sha = target_ref.stdout.strip()
    if local.startswith("refs/heads/"):
        return local.removeprefix("refs/heads/"), target
    head = current_branch()
    if not head:
        return "", ""  # genuine detached HEAD (or unborn branch)
    if remote.startswith("refs/heads/"):
        branch = remote.removeprefix("refs/heads/")
    else:
        branch = head
    if branch == "main":
        return "", ""
    # Name the branch only when it resolves to the pushed commit; an explicit
    # `<sha>:refs/heads/new` push has no local branch with that name to review.
    resolved = git("rev-parse", "--verify", "--quiet", f"refs/heads/{branch}")
    if resolved.returncode == 0 and resolved.stdout.strip() == sha:
        return branch, target
    return sha, target


def main() -> int:
    if shutil.which("roborev") is None:
        return 0
    review_ref, target = push_target()
    if not review_ref:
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
            f"--branch={review_ref}",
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
