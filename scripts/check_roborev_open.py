#!/usr/bin/env python3
"""Pre-push gate: fail when a pushed commit has an open failing roborev review.

Roborev reviews every commit via its post-commit hook, but nothing surfaced a
failed review before this check: PR #204 and #211 each merged with several
`verdict: fail` reviews still open (`closed=false`), and the findings were
only discovered when someone asked. See roborev job list/show/comment/close.

Scope: the commits named by git's pre-push ref-update lines (stdin). When
there is no hook input (manual run) it falls back to upstream..HEAD, or
origin/main..HEAD. Existing open reviews on older main commits do not block
unrelated pushes — a gate red on arrival is a gate everyone learns to bypass.
A range review (`base..tip`) is matched by the commits its range contains,
never by its endpoint tokens: the base endpoint is routinely a pushed main
commit that the range does not review.

A queued/running review has no verdict yet; the script waits for it so a push
cannot slip past before the review finishes. Fail-open when roborev is
unavailable (not installed, daemon down, bad JSON): the roborev-flush rule —
a daemon that is down must not block a push.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from typing import Any


class _EnumerationError(Exception):
    """Git could not tell us which commits a ref update would send."""


def _git(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        capture_output=True,
        text=True,
        check=False,
    )


def _destination_remote() -> str | None:
    """The configured remote being pushed to, or None when unknown/URL."""
    remotes = set(_git("remote").stdout.split())
    if len(sys.argv) > 1 and sys.argv[1]:
        # An explicit destination (remote name or URL): trust it only when it
        # names a configured remote. A URL or unknown name means we cannot
        # exclude destination refs, so do not fall back to origin's.
        return sys.argv[1] if sys.argv[1] in remotes else None
    branch = _git("symbolic-ref", "--short", "HEAD")
    if branch.returncode == 0:
        cfg = _git("config", "--get", f"branch.{branch.stdout.strip()}.remote")
        if cfg.returncode == 0 and cfg.stdout.strip() not in {"", "."}:
            if cfg.stdout.strip() in remotes:
                return cfg.stdout.strip()
    return "origin" if "origin" in remotes else None


def _commits_for_ref(local_sha: str, remote_sha: str, remote: str | None) -> set[str]:
    revs: subprocess.CompletedProcess[str] | None = None
    if set(remote_sha) != {"0"}:
        revs = _git("rev-list", f"{remote_sha}..{local_sha}")
    if revs is None or revs.returncode != 0:
        # New remote ref, or an old tip not present locally (force-push):
        # scope to commits the destination remote does not already have.
        # A successful empty result is legitimate: nothing new to review.
        if remote is not None:
            revs = _git("rev-list", local_sha, "--not", f"--remotes={remote}")
        if revs is None or revs.returncode != 0:
            # No usable destination refs: fall back to reachable history.
            revs = _git("rev-list", local_sha)
    if revs.returncode != 0:
        print(
            f"roborev-open-reviews: cannot enumerate commits for"
            f" {local_sha}; refusing to push unchecked",
            file=sys.stderr,
        )
        raise _EnumerationError
    return {line2.strip() for line2 in revs.stdout.splitlines() if line2.strip()}


def _stdin_commits(remote: str | None) -> set[str] | None:
    """Commit SHAs from git's pre-push ref-update lines, or None if absent."""
    if sys.stdin.isatty():
        return None
    data = sys.stdin.read()
    if not data.strip():
        return None
    commits: set[str] = set()
    for line in data.splitlines():
        parts = line.split()
        if len(parts) != 4:
            continue
        _local_ref, local_sha, _remote_ref, remote_sha = parts
        if set(local_sha) == {"0"}:
            continue  # deletion: nothing to review
        commits.update(_commits_for_ref(local_sha, remote_sha, remote))
    return commits


def pushed_commits(remote: str | None) -> set[str]:
    """Full SHAs this push would send."""
    from_stdin = _stdin_commits(remote)
    if from_stdin is not None:
        return from_stdin

    for base in ("@{upstream}", "origin/main"):
        rev = _git("rev-parse", "--verify", "--quiet", base)
        if rev.returncode != 0:
            continue
        out = _git("rev-list", f"{base}..HEAD")
        if out.returncode == 0:
            return {line.strip() for line in out.stdout.splitlines() if line.strip()}
    head = _git("rev-parse", "HEAD")
    if head.returncode == 0:
        return {head.stdout.strip()}
    return set()


def _is_fail(verdict: Any) -> bool:
    return str(verdict).lower() in {"f", "fail"}


def _is_pending(job: dict[str, Any]) -> bool:
    return not job.get("closed", False) and job.get("verdict") in (None, "")


_EMPTY_TREE_SHA = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"


def _resolve_commit(token: str) -> str | None:
    rev = _git("rev-parse", "--verify", "--quiet", f"{token}^{{commit}}")
    if rev.returncode != 0:
        return None
    return rev.stdout.strip() or None


def _range_commit_set(git_ref: str) -> set[str] | None:
    """Commits a base..tip range review covers, or None when git_ref is not a
    range or its endpoints cannot be resolved.

    A range's endpoint tokens are not what it reviews: `base..tip` covers
    the commits between them. The base endpoint is routinely a pushed main
    commit, so prefix-matching the tokens blocks unrelated pushes
    (DOT-546). Match on the range's commits instead. A range starting at
    a root commit names the empty tree as base — a tree, so rev-parse
    cannot peel it to a commit; its reviewed set is rev-list tip. An
    unresolvable range (unknown SHA, pruned history) falls back to the
    pre-DOT-546 prefix match by design: blocking every push on one
    unresolvable review would recreate the stale-review over-blocking
    this gate exists to prevent. Roborev unavailability is a separate
    fail-open rule (module docstring).
    """
    tokens = re.findall(r"[0-9a-f]{7,40}", git_ref)
    if ".." not in git_ref or len(tokens) < 2:
        return None
    base = _resolve_commit(tokens[0])
    tip = _resolve_commit(tokens[-1])
    if base is None and _EMPTY_TREE_SHA.startswith(tokens[0].lower()):
        if tip is None:
            return None
        revs = _git("rev-list", tip)
    elif base is None or tip is None:
        return None
    else:
        revs = _git("rev-list", f"{base}..{tip}")
    if revs.returncode != 0:
        return None
    return {line.strip() for line in revs.stdout.splitlines() if line.strip()}


def _ref_matches(git_ref: Any, commits: set[str]) -> bool:
    """True when the job's git_ref names one of the pushed commits."""
    if not isinstance(git_ref, str):
        return False
    range_commits = _range_commit_set(git_ref)
    if range_commits is not None:
        return bool(range_commits & commits)
    for token in re.findall(r"[0-9a-f]{7,40}", git_ref):
        if any(sha.startswith(token) or token.startswith(sha) for sha in commits):
            return True
    return False


def _list_open() -> list[dict[str, Any]] | None:
    listed = subprocess.run(
        [
            "roborev",
            "job",
            "list",
            "--open",
            "--json",
            "--limit",
            "0",
            "--all-branches",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if listed.returncode != 0:
        return None
    try:
        jobs = json.loads(listed.stdout)
    except json.JSONDecodeError:
        print(
            "roborev-open-reviews: could not parse job list; skipping", file=sys.stderr
        )
        return None
    return jobs if isinstance(jobs, list) else None


def main() -> int:
    if shutil.which("roborev") is None:
        return 0

    remote = _destination_remote()
    try:
        commits = pushed_commits(remote)
    except _EnumerationError:
        return 1
    if not commits:
        return 0

    jobs = _list_open()
    if jobs is None:
        return 0

    pending = [
        str(job["id"])
        for job in jobs
        if isinstance(job, dict)
        and _is_pending(job)
        and _ref_matches(job.get("git_ref"), commits)
    ]
    if pending:
        # job wait exits 1 on a FAIL verdict, so ignore its code and re-list.
        subprocess.run(
            ["roborev", "job", "wait", "--job", *pending],
            capture_output=True,
            text=True,
            check=False,
        )
        jobs = _list_open()
        if jobs is None:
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
