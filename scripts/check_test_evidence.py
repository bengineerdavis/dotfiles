#!/usr/bin/env python3
"""Require mutation-evidence trailers when a commit changes tests.

AGENTS.md § Prove the test fails requires every test change to record the
mutation tried and the test that went red, as `Mutation:` and
`Failing-test:` trailers. This hook rejects a commit touching a test path
without them, and accepts `Mutation: none — <reason>` for a pure refactor.

It checks presence and shape only. Whether the recorded mutation was real
is a question for the reviewer, the same contract as a DCO sign-off.
"""

from __future__ import annotations

import re
import subprocess
import sys
from fnmatch import fnmatchcase
from pathlib import Path

MUTATION = re.compile(r"^Mutation:\s*(.*)$", re.I)
FAILING_TEST = re.compile(r"^Failing-test:\s*(.*)$", re.I)
NONE_ESCAPE = re.compile(r"^none\s*[-–—]\s*(\S.*)$", re.I)
NONE_PREFIX = re.compile(r"^none(?:\b|[-–—])", re.I)


def parse_trailers(message: str) -> tuple[str | None, str | None]:
    """Return the Mutation and Failing-test values, if present."""
    mutation: str | None = None
    failing: str | None = None
    for raw in message.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        found = MUTATION.match(line)
        if found:
            mutation = found.group(1).strip()
            continue
        found = FAILING_TEST.match(line)
        if found:
            failing = found.group(1).strip()
    return mutation, failing


def is_test_path(path: str) -> bool:
    """True for a path the trailer gate treats as a test file."""
    path = path.removeprefix("./")
    if path.startswith("tests/"):
        return True
    name = path.rsplit("/", 1)[-1]
    return (
        name.endswith(".bats")
        or fnmatchcase(name, "test_*.py")
        or fnmatchcase(name, "*_test.py")
    )


def staged_test_paths() -> list[str]:
    """Test paths added, copied, modified or renamed in the staged diff."""
    out = subprocess.run(
        ["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR"],
        capture_output=True,
        text=True,
    )
    if out.returncode != 0:
        return []
    return [p.strip() for p in out.stdout.splitlines() if is_test_path(p.strip())]


def _refusal(test_paths: list[str], detail: str) -> str:
    """Build the refusal message naming every offending path."""
    paths = "\n".join(f"  {path}" for path in test_paths)
    return (
        f"{detail}\n\n"
        f"Test files changed in this commit:\n{paths}\n\n"
        "Record mutation evidence as trailers (AGENTS.md § Prove the test "
        "fails):\n"
        "    Mutation: <what you broke>\n"
        "    Failing-test: <the test that went red>\n\n"
        "For a pure refactor with no failing test:\n"
        "    Mutation: none — <reason>\n\n"
        "This hook checks presence and shape only; the reviewer reads the "
        "content."
    )


def verdict(message: str, test_paths: list[str]) -> tuple[bool, str]:
    """(ok, explanation). Pure, so every refusal path is testable."""
    if not test_paths:
        return True, "no staged test changes"
    mutation, failing = parse_trailers(message)
    if mutation and NONE_ESCAPE.match(mutation):
        return True, "escaped by Mutation: none — <reason>"
    if mutation and NONE_PREFIX.match(mutation):
        return False, _refusal(
            test_paths,
            "Mutation: none needs a non-empty reason after the dash "
            "(Mutation: none — <reason>).",
        )
    missing = []
    if not mutation:
        missing.append("Mutation:")
    if not failing:
        missing.append("Failing-test:")
    if not missing:
        return True, "Mutation: and Failing-test: trailers present"
    return False, _refusal(
        test_paths,
        "Missing or empty trailer(s): " + ", ".join(missing),
    )


def merge_in_progress() -> bool:
    """True while a merge is in progress (MERGE_HEAD resolves)."""
    return (
        subprocess.run(
            ["git", "rev-parse", "-q", "--verify", "MERGE_HEAD"],
            capture_output=True,
        ).returncode
        == 0
    )


def main(argv: list[str]) -> int:
    """Run the commit-msg gate against the message file in argv[1]."""
    if len(argv) < 2:
        return 0
    message = Path(argv[1]).read_text(encoding="utf-8")
    if message.lstrip().startswith("Merge ") or merge_in_progress():
        return 0
    test_paths = staged_test_paths()
    if not test_paths:
        return 0
    ok, why = verdict(message, test_paths)
    if not ok:
        print(why, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
