"""The test-evidence commit-msg gate.

A test is not finished until it has been seen to fail; AGENTS.md § Prove
the test fails requires that evidence in commit trailers. This hook is a
presence gate — it cannot verify the mutation was real — and these tests
pin both what it refuses and what it lets through.
"""

from __future__ import annotations

import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "scripts" / "check_test_evidence.py"
PREK = REPO / "prek.toml"
TEMPLATE = REPO / ".github" / "pull_request_template.md"

VALID = (
    "subject\n\nbody\n\n"
    "Mutation: broke the guard\n"
    "Failing-test: tests/x.py::test_guard\n"
)


def git(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Run git in the throwaway repository, failing on an error."""
    return subprocess.run(
        ["git", *args],
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
    )


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """A throwaway git repository with an empty index."""
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.email", "test@example.com")
    git(root, "config", "user.name", "Test")
    return root


def stage(repo: Path, path: str, content: str = "x\n") -> None:
    """Create and stage one file in the throwaway repository."""
    target = repo / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    git(repo, "add", path)


def run_hook(repo: Path, message: str) -> subprocess.CompletedProcess[str]:
    """Invoke the real commit-msg script against a message file."""
    message_file = repo.parent / "COMMIT_EDITMSG"
    message_file.write_text(message, encoding="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(message_file)],
        cwd=repo,
        capture_output=True,
        text=True,
        timeout=60,
    )


# refusals: test changes without evidence


def test_test_change_without_trailers_is_refused_and_names_paths(repo: Path):
    stage(repo, "tests/test_alpha.py")
    stage(repo, "pkg/alpha_test.py")
    result = run_hook(repo, "subject\n\nbody\n")
    assert result.returncode == 1
    assert "tests/test_alpha.py" in result.stderr
    assert "pkg/alpha_test.py" in result.stderr
    assert "Mutation:" in result.stderr
    assert "Failing-test:" in result.stderr
    assert "Mutation: none — <reason>" in result.stderr


@pytest.mark.parametrize(
    "message",
    [
        "subject\n\nMutation: broke guard\n",
        "subject\n\nFailing-test: tests/x.py::test_guard\n",
        "subject\n\nMutation:\nFailing-test:\n",
    ],
    ids=["missing-failing-test", "missing-mutation", "empty-values"],
)
def test_an_incomplete_trailer_pair_is_refused(repo: Path, message: str):
    stage(repo, "tests/test_alpha.py")
    result = run_hook(repo, message)
    assert result.returncode == 1
    assert "tests/test_alpha.py" in result.stderr


@pytest.mark.parametrize(
    "escape",
    [
        "Mutation: none — ",
        "Mutation: none\n",
        "Mutation: none —\n",
        "Mutation: none -\n",
    ],
    ids=["trailing-space", "no-reason", "em-dash-missing-reason", "hyphen-only"],
)
def test_the_none_escape_needs_a_non_empty_reason(repo: Path, escape: str):
    stage(repo, "tests/test_alpha.py")
    result = run_hook(repo, f"subject\n\n{escape}")
    assert result.returncode == 1
    assert "non-empty reason" in result.stderr


# the relenting direction


def test_complete_trailers_pass(repo: Path):
    stage(repo, "tests/test_alpha.py")
    result = run_hook(repo, VALID)
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize("dash", ["-", "–", "—"], ids=["hyphen", "en-dash", "em-dash"])
def test_the_none_escape_passes_with_a_reason(repo: Path, dash: str):
    stage(repo, "tests/test_alpha.py")
    result = run_hook(repo, f"subject\n\nMutation: none {dash} pure refactor\n")
    assert result.returncode == 0, result.stderr


def test_non_test_change_passes_without_trailers(repo: Path):
    stage(repo, "scripts/thing.py")
    stage(repo, "docs/guide.md")
    result = run_hook(repo, "subject\n\nbody\n")
    assert result.returncode == 0, result.stderr


# merge commits are skipped


def test_message_starting_with_merge_passes(repo: Path):
    stage(repo, "tests/test_alpha.py")
    result = run_hook(repo, "Merge branch 'feature'\n")
    assert result.returncode == 0, result.stderr


def test_merge_head_passes_even_with_another_subject(repo: Path):
    stage(repo, "README.md")
    git(repo, "commit", "-qm", "init")
    sha = git(repo, "rev-parse", "HEAD").stdout.strip()
    (repo / ".git" / "MERGE_HEAD").write_text(f"{sha}\n", encoding="utf-8")
    stage(repo, "tests/test_alpha.py")
    result = run_hook(repo, "subject\n\nbody\n")
    assert result.returncode == 0, result.stderr


# test-path detection


@pytest.mark.parametrize(
    "path",
    [
        "tests/anything.txt",
        "tests/sub/test_alpha.py",
        "pkg/test_alpha.py",
        "pkg/alpha_test.py",
        "scripts/check.bats",
        "check.bats",
    ],
    ids=[
        "tests-tree",
        "nested-test",
        "test-prefix",
        "test-suffix",
        "bats",
        "root-bats",
    ],
)
def test_every_test_path_shape_triggers_the_gate(repo: Path, path: str):
    stage(repo, path)
    result = run_hook(repo, "subject\n\nbody\n")
    assert result.returncode == 1
    assert path in result.stderr


@pytest.mark.parametrize(
    "path",
    [
        "scripts/check.py",
        "docs/testing.md",
        "tests_notes.md",
        "src/contest.txt",
        "src/mytest.py",
        "tests_backup/foo.py",
    ],
    ids=[
        "script",
        "doc",
        "prefix-name",
        "suffix-name",
        "python-like",
        "near-tests-dir",
    ],
)
def test_non_test_paths_do_not_trigger_the_gate(repo: Path, path: str):
    stage(repo, path)
    result = run_hook(repo, "subject\n\nbody\n")
    assert result.returncode == 0, result.stderr


# wiring and template


def test_prek_wires_the_hook_at_commit_msg():
    config = tomllib.loads(PREK.read_text(encoding="utf-8"))
    hooks = [
        hook
        for repo in config["repos"]
        for hook in repo.get("hooks", [])
        if hook.get("id") == "test-evidence"
    ]
    assert len(hooks) == 1, "expected exactly one test-evidence hook"
    hook = hooks[0]
    assert hook["entry"] == "python3 scripts/check_test_evidence.py"
    assert hook["stages"] == ["commit-msg"]
    assert hook["pass_filenames"] is True


def test_pr_template_asks_for_test_evidence():
    text = TEMPLATE.read_text(encoding="utf-8")
    assert "## Test evidence" in text
    assert "Mutation:" in text
    assert "Failing-test:" in text
