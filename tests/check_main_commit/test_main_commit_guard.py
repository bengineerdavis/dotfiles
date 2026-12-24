"""Behavioral tests for the main-commit guard, grouped by concern."""

from __future__ import annotations

import importlib.util
import pathlib

import pytest

_SCRIPT = (
    pathlib.Path(__file__).resolve().parents[2] / "scripts" / "check_main_commit.py"
)
_spec = importlib.util.spec_from_file_location("check_main_commit_guard", _SCRIPT)
assert _spec is not None and _spec.loader is not None
_guard = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_guard)


def test_agent_blocked_on_main_points_to_worktree(scenario):
    run = scenario(staged={"docs/notes.md": "x\n"})
    assert run.returncode != 0
    assert "docs/notes.md" in run.output
    assert "git worktree add" in run.output
    assert "MAIN_COMMIT_APPROVED=1" in run.output
    assert ".main-commit-allowlist" in run.output


def test_merge_commit_on_main_passes(scenario):
    run = scenario(merge=True, staged={"docs/notes.md": "x\n"})
    assert run.returncode == 0


def test_human_shell_passes(scenario):
    run = scenario(agent=False, staged={"docs/notes.md": "x\n"})
    assert run.returncode == 0


def test_allowlisted_carveout_passes(scenario):
    run = scenario(
        allowlist="backlog/\n",
        staged={"backlog/tasks/dot-999 - Example.md": "x\n"},
    )
    assert run.returncode == 0


def test_approval_env_passes(scenario):
    run = scenario(approved=True, staged={"docs/notes.md": "x\n"})
    assert run.returncode == 0
    assert "human-approved" in run.output


def test_feature_branch_passes(scenario):
    run = scenario(branch="feature/x", staged={"docs/notes.md": "x\n"})
    assert run.returncode == 0


def test_partial_allowlist_blocks_only_offender(scenario):
    run = scenario(
        allowlist="backlog/\n",
        staged={"backlog/tasks/a.md": "x\n", "docs/notes.md": "x\n"},
    )
    assert run.returncode != 0
    assert "docs/notes.md" in run.output
    assert "backlog/tasks/a.md" not in run.output


def test_dir_prefix_exact_and_single_star_globs(scenario):
    run = scenario(
        allowlist="changelog.d/\nCHANGELOG.md\ndocs/*.md\n",
        staged={
            "changelog.d/x.md": "a\n",
            "CHANGELOG.md": "b\n",
            "docs/guide.md": "c\n",
        },
    )
    assert run.returncode == 0


def test_star_does_not_cross_separators(scenario):
    run = scenario(
        allowlist="docs/*.md\n",
        staged={"docs/sub/deep.md": "x\n"},
    )
    assert run.returncode != 0


def test_double_star_globs_cross_separators(scenario):
    run = scenario(
        allowlist="docs/**/*.md\n",
        staged={"docs/sub/deep.md": "x\n"},
    )
    assert run.returncode == 0


def test_double_star_slash_matches_zero_dirs(scenario):
    run = scenario(
        allowlist="docs/**/*.md\n",
        staged={"docs/shallow.md": "x\n"},
    )
    assert run.returncode == 0


def test_exact_rename_into_allowlist_is_blocked(scenario):
    # Renaming a non-allowlisted path INTO an allowlisted directory
    # deletes that path; the guard must see the deletion side, not only
    # the destination.
    run = scenario(
        allowlist="backlog/\n",
        staged={"docs/notes.md": "x\n"},
        rename=("docs/notes.md", "backlog/notes.md"),
    )
    assert run.returncode != 0
    assert "docs/notes.md" in run.output


def test_unicode_backlog_filename_passes(scenario):
    # core.quotePath C-quotes non-ASCII names; the allowlist prefix must
    # match the raw path, so backlog/tasks/DOT-1 - café.md keeps its
    # carve-out.
    run = scenario(
        allowlist="backlog/\n",
        staged={"backlog/tasks/dot-999 - café.md": "x\n"},
    )
    assert run.returncode == 0


@pytest.mark.parametrize("marker", sorted(set(_guard.AGENT_ENV_VARS)))
def test_human_shell_passes_with_each_inherited_marker(scenario, marker, monkeypatch):
    # The scrub must remove EVERY marker the guard reads. A leaked
    # marker blocks the human-shell scenario, which this asserts.
    monkeypatch.setenv(marker, "1")
    run = scenario(agent=False, staged={"docs/notes.md": "x\n"})
    assert run.returncode == 0


def test_detached_head_passes(scenario):
    # Detached HEAD cannot be attributed to a branch; the gate declines
    # to block what it cannot classify.
    run = scenario(detach=True, staged={"docs/notes.md": "x\n"})
    assert run.returncode == 0
