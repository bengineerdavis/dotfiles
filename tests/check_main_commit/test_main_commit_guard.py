"""Behavioral tests for the main-commit guard, grouped by concern."""

from __future__ import annotations

import importlib.util
import os
import pathlib

import pytest

_SCRIPT = (
    pathlib.Path(__file__).resolve().parents[2] / "scripts" / "check_main_commit.py"
)
_spec = importlib.util.spec_from_file_location("check_main_commit_guard", _SCRIPT)
assert _spec is not None and _spec.loader is not None
_guard = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_guard)

# The supported marker surface, stated independently of the script so
# that a marker removed from (or added to) AGENT_ENV_VARS fails the
# equality test below rather than silently changing the guard's reach.
INDEPENDENT_MARKERS = ("AGENT", "AI_AGENT", "CLAUDECODE", "CLAUDE_CODE", "OPENCODE")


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


def test_non_utf8_backlog_filename_passes(scenario):
    # Raw non-UTF-8 bytes in a staged path must not crash the guard's
    # path read; the surrogate-escaped name still matches the backlog/
    # prefix. The path is staged through the index: filesystems such as
    # APFS reject such names on disk, so the working tree is never
    # touched and the test is portable to macOS.
    run = scenario(
        allowlist="backlog/\n",
        staged_raw=b"backlog/tasks/x\xff.md",
        staged_omit_default=True,
    )
    assert run.returncode == 0


def test_non_utf8_non_allowlisted_filename_is_blocked(scenario):
    # The block must be the guard's verdict, not a crash: code 1, the
    # block header, the surrogate-escaped name rendered, no traceback.
    # Staged through the index for macOS portability (see above).
    run = scenario(
        allowlist="docs/\n",
        staged_raw=b"backlog/x\xff.md",
        staged_omit_default=True,
    )
    assert run.returncode == 1
    assert "Staged paths outside .main-commit-allowlist" in run.output
    assert r"backlog/x\udcff.md" in run.output
    assert "Traceback" not in run.output


def test_unstaged_allowlist_broadening_does_not_bypass(scenario):
    # The commit comes from the index: an unstaged edit adding docs/ to
    # the allowlist grants nothing, and the bypass would leave no audit
    # trail because the broadening entry is never committed.
    run = scenario(
        allowlist="backlog/\ndocs/\n",
        allowlist_index="backlog/\n",
        staged={"docs/code.py": "x\n"},
    )
    assert run.returncode == 1


def test_unstaged_allowlist_narrowing_does_not_block(scenario):
    # The mirror case: an unstaged narrowing must not block a commit the
    # staged policy permits.
    run = scenario(
        allowlist="backlog/\n",
        allowlist_index="backlog/\ndocs/\n.main-commit-allowlist\n",
        staged={"docs/code.py": "x\n"},
    )
    assert run.returncode == 0


def test_staged_allowlist_broadening_is_honored(scenario):
    # A STAGED broadening is the intended self-authorization: it rides
    # in the commit and is recorded in git history.
    run = scenario(
        allowlist_index="backlog/\ndocs/\n.main-commit-allowlist\n",
        staged={"docs/code.py": "x\n"},
    )
    assert run.returncode == 0


def test_gitlink_change_is_enumerated_under_ignoreSubmodules(scenario):
    # With diff.ignoreSubmodules=all a staged gitlink change is omitted
    # from plain git diff --cached; the guard must still enumerate and
    # block it (reproduced by review 1409).
    run = scenario(
        allowlist="backlog/\n",
        config={"diff.ignoreSubmodules": "all"},
        gitlink=".bats/bats-core",
        staged={"backlog/tasks/x.md": "x\n"},
    )
    assert run.returncode == 1
    assert ".bats/bats-core" in run.output


def test_tag_named_main_does_not_disable_the_guard(scenario):
    # A tag named main makes symbolic-ref --short return heads/main; the
    # guard must compare the unshortened ref and stay armed.
    run = scenario(
        tags=("main",),
        staged={"docs/notes.md": "x\n"},
    )
    assert run.returncode == 1


def test_tag_named_merge_head_does_not_exempt_a_commit(scenario):
    # A tag named MERGE_HEAD satisfies rev-parse --verify; the guard
    # must check the per-worktree MERGE_HEAD file instead.
    run = scenario(
        tags=("MERGE_HEAD",),
        staged={"docs/notes.md": "x\n"},
    )
    assert run.returncode == 1


def test_allowlist_decodes_utf8_under_ascii_locale(scenario):
    # The shipped allowlist carries non-ASCII comment characters; an
    # ASCII-locale child must not crash the guard on them.
    run = scenario(
        allowlist="# café — allowlist\nbacklog/\n",
        run_env={
            "LC_ALL": "C",
            "LANG": "C",
            "PYTHONUTF8": "0",
            "PYTHONCOERCECLOCALE": "0",
        },
        staged={"docs/notes.md": "x\n"},
    )
    assert run.returncode == 1
    assert "Traceback" not in run.output
    run_allowed = scenario(
        allowlist="# café — allowlist\nbacklog/\n",
        run_env={
            "LC_ALL": "C",
            "LANG": "C",
            "PYTHONUTF8": "0",
            "PYTHONCOERCECLOCALE": "0",
        },
        staged={"backlog/tasks/x.md": "x\n"},
    )
    assert run_allowed.returncode == 0
    run_approved = scenario(
        allowlist="# café — allowlist\nbacklog/\n",
        approved=True,
        run_env={
            "LC_ALL": "C",
            "LANG": "C",
            "PYTHONUTF8": "0",
            "PYTHONCOERCECLOCALE": "0",
        },
        staged={"docs/notes.md": "x\n"},
    )
    assert run_approved.returncode == 0
    assert "Traceback" not in run_approved.output


def test_merge_detected_in_nonascii_gitdir_under_ascii_locale(scenario):
    # --git-path output is filesystem bytes: with a non-ASCII common
    # gitdir (separate-git-dir), the MERGE_HEAD path must round-trip
    # through the filesystem encoding so a genuine merge stays exempt.
    # On Python >= 3.15 (UTF-8 mode default) the pre-change code also
    # passes this fixture; the test pins the contract for interpreters
    # whose filesystem encoding is not UTF-8.
    run = scenario(
        separate_git_dir=True,
        merge=True,
        run_env={
            "LC_ALL": "C",
            "LANG": "C",
            "PYTHONUTF8": "0",
            "PYTHONCOERCECLOCALE": "0",
        },
        staged={"docs/notes.md": "x\n"},
    )
    assert run.returncode == 0


def test_non_utf8_symbolic_ref_passes_without_traceback(scenario):
    # A ref whose name carries a raw 0xff byte: the ref read must not
    # raise, and a non-main ref allows the commit.
    run = scenario(
        symbolic_ref=b"refs/heads/feature/\xff",
        agent=False,
        staged={"docs/notes.md": "x\n"},
    )
    assert run.returncode == 0
    assert "Traceback" not in run.output


def test_nonascii_exact_allowlisted_name_matches_under_ascii_locale(scenario):
    # staged path bytes decode as UTF-8-with-surrogateescape, so a valid
    # UTF-8 filename matches its exact UTF-8 allowlist entry anywhere.
    run = scenario(
        allowlist="docs/café.md\n",
        run_env={
            "LC_ALL": "C",
            "LANG": "C",
            "PYTHONUTF8": "0",
            "PYTHONCOERCECLOCALE": "0",
        },
        staged={"docs/café.md": "x\n"},
    )
    assert run.returncode == 0


def test_empty_agent_commit_on_main_is_blocked(scenario):
    # --allow-empty (or a no-diff amend) stages nothing at all; the
    # guard must not treat "nothing to check" as approval.
    run = scenario(staged={}, staged_omit_default=True)
    assert run.returncode == 1
    assert "no staged paths" in run.output


def test_approval_zero_blocks_agent_commit(scenario):
    # The documented approval is MAIN_COMMIT_APPROVED=1; an explicitly
    # disabled value grants nothing.
    run = scenario(approved="0", staged={"docs/notes.md": "x\n"})
    assert run.returncode != 0


def test_approval_empty_blocks_agent_commit(scenario):
    run = scenario(approved="", staged={"docs/notes.md": "x\n"})
    assert run.returncode != 0


def test_double_star_globs_cross_newlines(scenario):
    # A staged path may contain a literal newline; the documented **
    # wildcard covers it, so docs/** must match docs/a\nb.
    run = scenario(
        allowlist="docs/**\n",
        staged={"docs/a\nb": "x\n"},
    )
    assert run.returncode == 0


def test_file_named_exactly_like_the_allowlist_dir_is_blocked(scenario):
    # A trailing-slash entry covers paths BENEATH the directory; a file
    # whose entire path equals the directory name is not beneath it.
    run = scenario(
        allowlist="backlog/\n",
        staged={"backlog": "x\n"},
    )
    assert run.returncode == 1


def test_newline_suffixed_exact_name_is_blocked(scenario):
    # A path can contain a literal newline; the exact allowlist entry
    # CHANGELOG.md must not match CHANGELOG.md\n.
    run = scenario(
        allowlist="CHANGELOG.md\n",
        staged={"CHANGELOG.md\n": "x\n"},
    )
    assert run.returncode != 0


def test_exact_and_glob_matches_still_pass(scenario):
    run = scenario(
        allowlist="CHANGELOG.md\ndocs/*.md\n",
        staged={"CHANGELOG.md": "x\n", "docs/guide.md": "y\n"},
    )
    assert run.returncode == 0


@pytest.mark.parametrize("marker", sorted(INDEPENDENT_MARKERS))
def test_human_shell_passes_with_each_inherited_marker(scenario, marker, monkeypatch):
    # The scrub must remove EVERY marker the guard reads. A leaked
    # marker blocks the human-shell scenario, which this asserts.
    monkeypatch.setenv(marker, "1")
    run = scenario(agent=False, staged={"docs/notes.md": "x\n"})
    assert run.returncode == 0


@pytest.mark.parametrize("marker", sorted(INDEPENDENT_MARKERS))
def test_each_marker_alone_triggers_agent_block(scenario, marker):
    # Detection side: a single marker in the child environment is enough
    # for the guard to treat the commit as agent-made.
    run = scenario(
        agent=False, agent_env={marker: "1"}, staged={"docs/notes.md": "x\n"}
    )
    assert run.returncode != 0


def test_supported_markers_match_the_guard_list():
    assert set(INDEPENDENT_MARKERS) == set(_guard.AGENT_ENV_VARS)


def test_detached_head_passes(scenario):
    # Detached HEAD cannot be attributed to a branch; the gate declines
    # to block what it cannot classify.
    run = scenario(detach=True, staged={"docs/notes.md": "x\n"})
    assert run.returncode == 0
