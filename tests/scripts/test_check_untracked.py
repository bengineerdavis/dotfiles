"""The untracked-file gate: refuse root scratch, advise elsewhere.

The gate has two halves that answer different questions, and the tests
are split the same way. Getting this wrong in either direction is a real
failure: too eager and it blocks the normal case of a new file about to
be added; too lax and the files that prompted it accumulate again.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "check_untracked.py"


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """A throwaway git repository, empty and untracked-free."""
    root = tmp_path / "repo"
    root.mkdir()
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    return root


def run(root: Path, *args: str) -> subprocess.CompletedProcess:
    """Invoke the gate as the hook does, through its public CLI."""
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--root", str(root), *args],
        capture_output=True,
        text=True,
        timeout=60,
    )


def touch(root: Path, name: str) -> Path:
    """Create a file with parent directories, returning its path."""
    p = root / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("x\n")
    return p


# refuse: scratch at the repository root


def test_an_untracked_scratch_file_at_the_root_is_refused(
    repo: Path,
) -> None:
    """Measured 2026-11-24: thirty-five of these had accumulated."""
    touch(repo, ".a1")
    result = run(repo)
    assert result.returncode == 1
    assert ".a1" in result.stderr
    assert "Refusing" in result.stderr


def test_the_refusal_names_both_ways_out(repo: Path) -> None:
    """A gate that says only "no" gets worked around.

    The workaround is usually `git add -A`, which is the harm this
    exists to prevent.
    """
    touch(repo, ".d1.txt")
    result = run(repo)
    assert result.returncode == 1
    assert "rm " in result.stderr
    assert ".gitignore" in result.stderr


def test_a_document_at_the_root_is_permitted(repo: Path) -> None:
    """The governing files live at the root; a new one is work."""
    touch(repo, "NOTES.md")
    assert run(repo).returncode == 0


def test_a_non_scratch_file_at_the_root_is_still_refused(
    repo: Path,
) -> None:
    """The rule is the location, not the name."""
    touch(repo, "newtest.py")
    result = run(repo)
    assert result.returncode == 1
    assert "newtest.py" in result.stderr


# advise: everything else


def test_a_file_outside_the_root_never_fails_the_gate(repo: Path) -> None:
    """A new test or module is work about to be added, not debris."""
    touch(repo, "tests/test_new.py")
    result = run(repo)
    assert result.returncode == 0, result.stderr


def test_a_file_outside_the_root_is_still_reported(repo: Path) -> None:
    """It needs a decision; silence lets it drift into a commit."""
    touch(repo, "tests/test_new.py")
    result = run(repo)
    assert "tests/test_new.py" in result.stderr


def test_nested_deep_paths_are_classified_as_elsewhere(repo: Path) -> None:
    """Depth does not make a path a root path."""
    touch(repo, "home/dotfiles/apps/x/files/y.conf")
    assert run(repo).returncode == 0


# the distinction that makes the gate usable


def test_the_same_name_is_scratch_at_the_root_and_fine_elsewhere(
    repo: Path,
) -> None:
    """Location decides, not the name — the whole point of the split."""
    touch(repo, ".d1")
    assert run(repo).returncode == 1

    (repo / ".d1").unlink()
    touch(repo, "tests/.d1")
    assert run(repo).returncode == 0


# what "untracked" excludes


def test_an_ignored_file_is_not_reported(repo: Path) -> None:
    """`--exclude-standard` is what makes this the un-addressed set.

    A file in .gitignore has been decided about. Re-reporting it would
    make the gate noise, and noise is what gets disabled.

    The .gitignore itself is committed first — otherwise it is an
    untracked non-document at the root, and the gate rightly refuses it.
    """
    (repo / ".gitignore").write_text(".z9\n")
    subprocess.run(["git", "-C", str(repo), "add", ".gitignore"], check=True)
    touch(repo, ".z9")
    result = run(repo)
    assert result.returncode == 0, result.stderr
    assert ".z9" not in result.stderr


def test_a_tracked_file_is_never_reported(repo: Path) -> None:
    """Anything staged is intended, so failing here is safe."""
    p = touch(repo, ".a9")
    subprocess.run(["git", "-C", str(repo), "add", ".a9"], check=True)
    result = run(repo)
    assert result.returncode == 0
    assert p.name not in result.stderr


# modes and environments


def test_advisory_mode_never_fails(repo: Path) -> None:
    """Reporting without blocking is the mode for exploratory use."""
    touch(repo, ".a1")
    result = run(repo, "--advisory")
    assert result.returncode == 0
    assert ".a1" in result.stderr


def test_an_empty_repository_passes(repo: Path) -> None:
    """Nothing untracked means nothing to decide."""
    assert run(repo).returncode == 0


def test_a_non_repository_passes(tmp_path: Path) -> None:
    """Failing here would blame the caller for their environment."""
    plain = tmp_path / "plain"
    plain.mkdir()
    assert run(plain).returncode == 0
