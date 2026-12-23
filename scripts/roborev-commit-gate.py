#!/usr/bin/env python3
"""Quick pre-commit roborev review of only the staged change.

roborev review --dirty reads the live worktree and appends every untracked
file (git ls-files --others --exclude-standard), which is not part of this
commit. Build a detached worktree at HEAD, apply the staged diff there, and
review that. Skips a host without roborev, an empty staged diff, and an
unborn HEAD.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# prek sets these for the hook; inherited into a linked worktree they would
# target the outer checkout's index/tree.
GIT_ENV_STRIP = ("GIT_DIR", "GIT_INDEX_FILE", "GIT_WORK_TREE", "GIT_PREFIX")


def clean_env() -> dict[str, str]:
    return {k: v for k, v in os.environ.items() if k not in GIT_ENV_STRIP}


def git(
    *args: str, cwd: str | None = None, env: dict[str, str] | None = None
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=cwd,
        env=clean_env() if env is None else env,
        text=True,
        capture_output=True,
        check=False,
    )


def main() -> int:
    if shutil.which("roborev") is None:
        return 0
    # Read the candidate diff through the caller's index: `git commit -o`
    # and `git commit <paths>` pass the commit candidate in GIT_INDEX_FILE.
    outer = dict(os.environ)
    if git("diff", "--cached", "--quiet", env=outer).returncode == 0:
        return 0
    if git("rev-parse", "--verify", "--quiet", "HEAD").returncode:
        return 0
    tmp = Path(tempfile.mkdtemp(prefix="roborev-commit-"))
    worktree = tmp / "wt"
    try:
        added = git("worktree", "add", "--detach", str(worktree), "HEAD")
        if added.returncode:
            message = added.stderr.strip() or added.stdout.strip()
            print(
                f"roborev commit gate: git worktree add failed: {message}",
                file=sys.stderr,
            )
            return 1
        diff = subprocess.run(
            ["git", "diff", "--cached", "--binary", "--no-ext-diff", "--no-textconv"],
            env=outer,
            capture_output=True,
            check=False,
        )
        if diff.returncode:
            print("roborev commit gate: git diff --cached failed", file=sys.stderr)
            return 1
        applied = subprocess.run(
            ["git", "-C", str(worktree), "apply", "--index", "-"],
            input=diff.stdout,
            env=clean_env(),
            capture_output=True,
            check=False,
        )
        if applied.returncode:
            print(applied.stderr.decode("utf-8", "replace").strip(), file=sys.stderr)
            return 1
        hooks_dir = tmp / "hooks"
        hooks_dir.mkdir(exist_ok=True)
        review_env = clean_env()
        review_env.update(
            {
                "GIT_CONFIG_COUNT": "1",
                "GIT_CONFIG_KEY_0": "core.hooksPath",
                "GIT_CONFIG_VALUE_0": str(hooks_dir),
            }
        )
        review = subprocess.run(
            [
                "roborev",
                "review",
                "--dirty",
                "--wait",
                "--reasoning",
                "low",
                "--min-severity",
                "high",
            ],
            cwd=worktree,
            env=review_env,
            text=True,
            capture_output=True,
            check=False,
        )
        if review.returncode == 0:
            return 0
        # A completed FAIL verdict exits 1 with no error line (warnings may
        # still appear on stderr). Cobra prints "Error: ..." for runtime
        # failures such as daemon down or an agent error; those are not
        # findings, so warn and allow the commit.
        has_error = any(
            line.startswith("Error:") for line in review.stderr.splitlines()
        )
        if has_error:
            print(
                f"roborev commit gate: review did not complete: "
                f"{review.stderr.strip()}",
                file=sys.stderr,
            )
            return 0
        output = review.stdout.strip() or review.stderr.strip()
        if output:
            print(output, file=sys.stderr)
        return review.returncode
    finally:
        if worktree.exists():
            git("worktree", "remove", "--force", str(worktree))
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
