"""Block agent sessions from committing directly on main; point to worktrees.

AGENTS.md § Everything is branched says no session commits to main
directly — work lands by merge — with one carve-out: backlog/ queue
writes go straight to main. Until 2026-12-21 the rule was enforced only
by instruction; this check makes it a gate.

What passes, in order:

- a branch other than `main` — every worktree and feature checkout, and
  a detached HEAD, which this gate cannot attribute and so does not
  block;
- a merge commit on main (`MERGE_HEAD` present) — that is work landing
  by merge, the thing the rule exists to route toward;
- a human shell: no agent marker env var is set, so the commit itself is
  the human's decision;
- one human-approved commit: `MAIN_COMMIT_APPROVED` set in the
  environment of that single command;
- staged paths fully covered by `.main-commit-allowlist`
  (gitignore-style), which is how tools and programs — backlog queue
  writes, the changelog collector — keep their standing carve-out.

Everything else on main from an agent session is blocked, and the
failure message leads with the worktree route, because branch work
landing by merge is the normal fix rather than an exception.

The gate prevents accidental and unilateral main commits, not a
determined one: the override is a deliberate shell action, visible in
the history of the command that ran it.

Usage:
    python3 scripts/check_main_commit.py        # prek pre-commit, always run
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

ALLOWLIST_PATH = ".main-commit-allowlist"

# Agent-session markers observed in the harnesses that work this repo.
# Presence in the environment marks the commit as agent-made, whatever
# the value.
AGENT_ENV_VARS = ("OPENCODE", "AI_AGENT", "AGENT", "CLAUDECODE", "CLAUDE_CODE")

# Set by a human in the environment of ONE commit command to approve it.
APPROVAL_ENV_VAR = "MAIN_COMMIT_APPROVED"

MAIN_REF = "refs/heads/main"


def git(*args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    # encoding="utf-8" pins the decode contract: git emits UTF-8, and a
    # locale whose preferred encoding is not UTF-8 (LC_ALL=C) must not
    # crash the guard on the allowlist's non-ASCII comments.
    return subprocess.run(
        ["git", *args], capture_output=True, text=True, check=check, encoding="utf-8"
    )


def current_branch_ref() -> str | None:
    """Full symbolic-ref target, or None on a detached HEAD.

    The unshortened form is compared because a tag named `main` makes
    --short return `heads/main`, which would silently disable the guard
    on the real main checkout. Ref names are read as bytes and decoded
    with surrogateescape: a ref is filesystem-adjacent bytes, not UTF-8
    blob content, so a non-UTF-8 ref must not crash the helper.
    """
    result = subprocess.run(
        ["git", "symbolic-ref", "--quiet", "HEAD"],
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        return None
    return result.stdout.strip().decode("utf-8", "surrogateescape")


def is_merge() -> bool:
    """True when the per-worktree MERGE_HEAD file exists.

    A tag named MERGE_HEAD would satisfy rev-parse --verify, so the
    file — which only a merge in progress creates — is checked instead.
    The --git-path output is filesystem bytes: os.fsdecode round-trips
    it through the filesystem encoding, so a non-ASCII gitdir (a linked
    worktree under a non-ASCII path) still resolves under a non-UTF-8
    locale.
    """
    result = subprocess.run(
        ["git", "rev-parse", "--git-path", "MERGE_HEAD"],
        capture_output=True,
        check=False,
    )
    path = os.fsdecode(result.stdout.strip())
    return bool(path) and os.path.exists(path)


def staged_paths() -> list[str]:
    # --no-renames: an exact rename must surface BOTH sides, so renaming a
    # non-allowlisted path into an allowlisted one still shows the deletion
    # and is blocked. bytes + NUL split: raw paths — no core.quotePath
    # C-quoting (Unicode filenames keep their allowlist prefixes) and no
    # strict UTF-8 decode (non-UTF-8 filenames survive as surrogate-escaped
    # strings instead of crashing the guard).
    # --ignore-submodules=none: with diff.ignoreSubmodules=all a staged
    # gitlink change is omitted from the enumeration and would ride into
    # the commit unreviewed.
    result = subprocess.run(
        [
            "git",
            "diff",
            "--cached",
            "--name-only",
            "--no-renames",
            "-z",
            "--ignore-submodules=none",
        ],
        capture_output=True,
        check=True,
    )
    # decode("utf-8", "surrogateescape"), NOT os.fsdecode: the allowlist
    # entries are UTF-8 text, so a valid UTF-8 filename must decode to its
    # true string and match them regardless of the locale; invalid bytes
    # stay losslessly surrogate-escaped for prefix checks and diagnostics.
    return [
        part.decode("utf-8", "surrogateescape")
        for part in result.stdout.split(b"\0")
        if part
    ]


def load_allowlist() -> list[str]:
    # The commit is built from the INDEX, so the verdict must evaluate the
    # index's allowlist blob, not the working-tree file: an unstaged
    # broadening edit would otherwise authorize a bypass that leaves no
    # audit trail, and an unstaged narrowing would wrongly block a commit
    # the staged policy permits. An absent or index-deleted allowlist is a
    # fail-closed no allowlist.
    result = git("show", ":" + ALLOWLIST_PATH, check=False)
    if result.returncode != 0:
        return []
    patterns: list[str] = []
    for line in result.stdout.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        patterns.append(stripped)
    return patterns


_GLOB_RE: dict[str, re.Pattern[str]] = {}


def _glob_to_regex(pattern: str) -> str:
    # Documented subset: `*` stays within one path segment, `**` crosses
    # segments (`**/` also matches zero directories), `?` is one
    # non-separator character; everything else is literal.
    out: list[str] = []
    i = 0
    while i < len(pattern):
        chunk = pattern[i:]
        if chunk.startswith("**/"):
            out.append("(?:[^/]+/)*")
            i += 3
        elif chunk.startswith("**"):
            out.append(".*")
            i += 2
        elif chunk[0] == "*":
            out.append("[^/]*")
            i += 1
        elif chunk[0] == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(chunk[0]))
            i += 1
    return "".join(out)


def is_allowed(path: str, patterns: list[str]) -> bool:
    for pattern in patterns:
        if pattern.endswith("/"):
            prefix = pattern[:-1]
            if path.startswith(prefix + "/"):
                return True
        else:
            compiled = _GLOB_RE.get(pattern)
            if compiled is None:
                # DOTALL: a staged path may contain a literal newline, and
                # the documented wildcard semantics (`**` crosses
                # segments) should not stop at one; the explicit [^/]
                # classes already keep `*` within a segment.
                compiled = re.compile(_glob_to_regex(pattern), re.DOTALL)
                _GLOB_RE[pattern] = compiled
            if compiled.fullmatch(path):
                return True
    return False


def _display(path: str) -> str:
    # Surrogate-escaped names (raw non-UTF-8 bytes) must print without
    # raising; backslashreplace renders them visibly and safely.
    return path.encode("utf-8", "backslashreplace").decode("utf-8")


def blocked_message(offending: list[str], markers: list[str]) -> str:
    plural = "s" if len(markers) != 1 else ""
    lines = [
        "BLOCKED: agent session committing directly on main.",
        f"  (agent marker{plural} in environment: {', '.join(markers)})",
        "",
        "  Staged paths outside .main-commit-allowlist:",
    ]
    lines += [f"    {_display(path)}" for path in offending]
    lines += [
        "",
        "  The normal fix is a worktree — branch work lands by merge, not",
        "  by a direct commit to main:",
        "    git worktree add .worktrees/<slug> -b <branch-name>",
        "",
        "  Deliberate main writes stay available two ways:",
        "    - add the paths to .main-commit-allowlist (the standing",
        "      carve-out file for tools and programs, e.g. backlog queue",
        "      writes), or",
        f"    - have a human approve this one commit by running it with",
        f"      {APPROVAL_ENV_VAR}=1 in its environment:",
        f"        {APPROVAL_ENV_VAR}=1 git commit ...",
    ]
    return "\n".join(lines)


def main() -> int:
    if current_branch_ref() != MAIN_REF:
        return 0
    if is_merge():
        return 0
    if os.environ.get(APPROVAL_ENV_VAR) == "1":
        # ASCII-only message: this print reaches stdout, whose pipe
        # encoding is strict, and an ASCII-locale child would raise
        # UnicodeEncodeError here and reject the approved commit.
        print(
            f"main-commit guard: {APPROVAL_ENV_VAR} is set - "
            "human-approved main commit, allowing."
        )
        return 0
    markers = [name for name in AGENT_ENV_VARS if name in os.environ]
    if not markers:
        return 0
    staged = staged_paths()
    patterns = load_allowlist()
    offending = [path for path in staged if not is_allowed(path, patterns)]
    if staged and not offending:
        return 0
    if not staged:
        # --allow-empty and no-diff --amend produce no staged paths at
        # all; on main from an agent session that is a commit with
        # nothing to review or a tip rewrite, and it is blocked like any
        # other non-exempt main write. Reaching here means the merge,
        # human, and approval exemptions did not apply.
        print(
            "BLOCKED: agent session on main with no staged paths.\n"
            "  --allow-empty creates a commit with no content and --amend\n"
            "  rewrites the main tip; neither can be reviewed. Do the work\n"
            "  on a worktree branch instead:\n"
            "    git worktree add .worktrees/<slug> -b <branch-name>",
            file=sys.stderr,
        )
        return 1
    print(blocked_message(offending, markers), file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
