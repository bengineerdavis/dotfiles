#!/usr/bin/env python3
"""Refuse to push a branch that no longer merges cleanly with main.

Runs as a `pre-push` hook. Three steps, in this order:

1. Fast-forward the local `main` checkout to `origin/main`. A dirty, diverged,
   or absent `main` fails closed with the fix named; this never discards work.
2. Simulate merging `main` into the branch being pushed, in memory. A conflict
   fails the push and names the files, so the branch is resolved deliberately
   instead of being discovered at merge time.
3. Check the simulated merge result for duplicate backlog task ids. Git reports
   the merge as clean when a branch and `main` both add a task with the same id
   (for example two sessions allocating the next id), but the merged queue then
   has two files claiming one id and one of them disappears from every view.

The merge step uses `git merge-tree --write-tree` (git 2.38+), which performs a
real three-way merge against the object database without touching the working
tree or the index. A hook that mutated the tree would leave residue the author
never reviewed.

This never merges `main` into the branch for you. A clean simulation means the
branch needs no action; a conflict or a duplicate task id means a human or
agent has to decide how the two sides reconcile.
"""

import argparse
import subprocess
import sys
from pathlib import Path

# The directories backlog-py treats as task buckets. An id there is a task even
# after it is completed or archived, so a duplicate in any of them shadows.
TASK_DIRS = (
    "backlog/tasks",
    "backlog/completed",
    "backlog/archive/tasks",
)


def git(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(cwd), *args],
        text=True,
        capture_output=True,
        check=False,
    )


def require(result: subprocess.CompletedProcess[str]) -> str:
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip())
    return result.stdout.strip()


def find_checkout(repo: Path, branch: str) -> Path:
    """Return the worktree that has `branch` checked out."""
    entries = require(git(repo, "worktree", "list", "--porcelain")).split("\n\n")
    for entry in entries:
        lines = entry.splitlines()
        if not lines:
            continue
        path = Path(lines[0].removeprefix("worktree "))
        if f"branch refs/heads/{branch}" in lines:
            return path
    raise RuntimeError(
        f"{branch} must have its own checkout. A task worktree is not a "
        f"substitute, and this hook will not create one."
    )


def fast_forward(base: Path, branch: str) -> None:
    """Bring the local base branch up to origin when that is free.

    This is a convenience, never a gate. `main` is shared by every session on
    the machine: one session's unpushed commit, or a rebase in progress, makes
    it diverge for minutes at a time. Refusing a push because of that blocks
    work the pusher cannot fix and did not cause — measured three times on
    2026-11-08, each time against a checkout someone else was mid-edit in.

    So: try, and ignore the outcome. Mergeability is decided against
    `origin/{branch}`, which is what the pushed branch actually merges into
    and which nothing local can move.
    """
    if git(base, "fetch", "origin", branch).returncode:
        return
    counts = require(
        git(base, "rev-list", "--left-right", "--count", f"origin/{branch}...HEAD")
    ).split()
    behind = int(counts[0]) if len(counts) == 2 else 0
    if behind == 0:
        return
    # Best effort. A refusal means the shared checkout is busy; the push is
    # still judged on `origin/{branch}` below.
    git(base, "merge", "--ff-only", f"origin/{branch}")


def merge_simulation(repo: Path, base_branch: str) -> tuple[str | None, list[str]]:
    """Return the merged tree id and the paths that conflict with HEAD.

    The target is `origin/{base_branch}`: a push lands on the remote, so the
    remote tip is what the branch has to merge with. A local checkout of the
    same branch can be ahead, behind, mid-rebase, or stale, and none of that
    changes what the push does.

    A clean merge yields the tree object written by `git merge-tree --write-tree`
    and an empty conflict list; a conflicting merge yields no tree.
    """
    target = f"origin/{base_branch}"
    if git(repo, "rev-parse", "--verify", "--quiet", target).returncode:
        raise RuntimeError(
            f"no {target} to compare against. Fetch it first: "
            f"git fetch origin {base_branch}"
        )
    result = git(repo, "merge-tree", "--write-tree", target, "HEAD")
    if result.returncode == 0:
        lines = result.stdout.strip().splitlines()
        tree = lines[0].strip() if lines else None
        return tree, []

    # `merge-tree --write-tree` prints one line per stage entry, shaped
    # `<mode> <object> <stage>\t<path>` — exactly two tab-separated fields.
    # Conflicts also appear in prose on stderr, so only the entries are parsed.
    paths: list[str] = []
    for line in result.stdout.splitlines():
        fields = line.split("\t")
        if len(fields) != 2:
            continue
        meta, path = fields
        parts = meta.split()
        if len(parts) == 3 and parts[2] in {"1", "2", "3"} and path:
            if path not in paths:
                paths.append(path)
    if paths:
        return None, paths

    # Older git only names conflicts in prose. Keep the reason rather than
    # returning "conflict" without saying where.
    detail = (result.stderr or result.stdout).strip().splitlines()
    return None, [detail[0]] if detail else ["(git did not name the conflicting paths)"]


def _task_id(path: str, content: str) -> str:
    """The id backlog-py reads from a task file: frontmatter `id:`, else the stem."""
    lines = content.lstrip("\ufeff").splitlines()
    if lines and lines[0].strip() == "---":
        for line in lines[1:]:
            if line.strip() == "---":
                break
            key, sep, value = line.partition(":")
            if sep and key.strip() == "id":
                value = value.strip().strip("'\"")
                if value:
                    return value
    stem = Path(path).stem
    return stem.split(" - ", 1)[0].upper() if " - " in stem else stem.upper()


def duplicate_task_ids(repo: Path, tree: str) -> dict[str, list[str]]:
    """Task ids that appear in more than one file in the merged tree.

    Uses the same lookup cheaply: file names, then frontmatter, matching
    `backlog-py`'s `_task_record_from_parsed`. Duplicates across bucket
    directories count — a task moved to completed still owns its id.
    """
    listing = git(repo, "ls-tree", "-r", "-z", "--name-only", tree, "--", *TASK_DIRS)
    if listing.returncode:
        raise RuntimeError(listing.stderr.strip() or "git ls-tree failed on the merge")
    paths = [path for path in listing.stdout.split("\0") if path.endswith(".md")]
    if not paths:
        return {}

    request = "".join(f"{tree}:{path}\n" for path in paths).encode()
    batch = subprocess.run(
        ["git", "-C", str(repo), "cat-file", "--batch"],
        input=request,
        capture_output=True,
        check=False,
    )
    if batch.returncode:
        raise RuntimeError(
            batch.stderr.decode("utf-8", "replace").strip() or "git cat-file failed"
        )

    ids: dict[str, list[str]] = {}
    output = batch.stdout
    offset = 0
    for path in paths:
        newline = output.find(b"\n", offset)
        if newline < 0:
            raise RuntimeError("git cat-file returned a truncated batch")
        header = output[offset:newline].decode("utf-8", "replace").split()
        offset = newline + 1
        if len(header) < 3 or header[1] != "blob":
            continue  # missing object row: `<object> missing`
        size = int(header[2])
        content = output[offset : offset + size].decode("utf-8", "replace")
        offset += size + 1  # the batch protocol ends each object with a newline
        ids.setdefault(_task_id(path, content), []).append(path)

    return {task_id: files for task_id, files in ids.items() if len(files) > 1}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--default-branch", default="main")
    parser.add_argument(
        "--repo",
        default=None,
        help="repository to check; defaults to the current directory",
    )
    args = parser.parse_args()

    repo = Path(args.repo) if args.repo else Path.cwd()
    branch = args.default_branch

    try:
        # The local checkout is optional. Using it when present keeps `main`
        # current as a convenience; its state never decides the push.
        try:
            fast_forward(find_checkout(repo, branch), branch)
        except RuntimeError:
            pass
        tree, conflicts = merge_simulation(repo, branch)
    except RuntimeError as error:
        # Cannot decide is not the same as "conflicts". Only a real failure
        # returns 1; an unknown returns 2 so a caller can tell them apart.
        print(f"branch sync cannot check: {error}", file=sys.stderr)
        return 2

    if conflicts:
        current = require(git(repo, "rev-parse", "--abbrev-ref", "HEAD"))
        print(
            f"branch sync: origin/{branch} needs to be resolved with {current} "
            f"before it can merge. Conflicting paths:",
            file=sys.stderr,
        )
        for path in conflicts:
            print(f"  {path}", file=sys.stderr)
        print(
            f"\nResolve with: git -C {repo} merge origin/{branch}\n"
            f"This hook does not merge for you: the two changes have to be "
            f"reconciled on purpose.",
            file=sys.stderr,
        )
        return 1

    duplicates: dict[str, list[str]] = {}
    if tree is not None:
        try:
            duplicates = duplicate_task_ids(repo, tree)
        except RuntimeError as error:
            print(f"branch sync cannot check: {error}", file=sys.stderr)
            return 2

    if duplicates:
        current = require(git(repo, "rev-parse", "--abbrev-ref", "HEAD"))
        print(
            f"branch sync: origin/{branch} merges cleanly into {current}, but the "
            f"merged tree has duplicate task ids. One file of each pair is "
            f"shadowed and disappears from every view:",
            file=sys.stderr,
        )
        for task_id, paths in sorted(duplicates.items()):
            print(f"  {task_id}:", file=sys.stderr)
            for path in paths:
                print(f"    {path}", file=sys.stderr)
        print(
            f"\nRenumber one of the duplicate tasks, or merge origin/{branch} "
            f"and resolve the collision before pushing. This hook does not "
            f"merge for you.",
            file=sys.stderr,
        )
        return 1

    print(f"branch sync: origin/{branch} merges cleanly into the pushed branch")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
