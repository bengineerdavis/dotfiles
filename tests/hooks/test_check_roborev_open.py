"""scripts/check_roborev_open.py fails on open failing reviews.

Uses a throwaway git repo and a fake roborev on PATH whose output is a
controlled JSON job list.
"""

from __future__ import annotations

import json
import os
import pathlib
import shutil
import subprocess
import sys

import pytest

SCRIPT = (
    pathlib.Path(__file__).resolve().parents[2] / "scripts" / "check_roborev_open.py"
)

ZERO = "0" * 40

GIT_ENV = {
    "GIT_AUTHOR_NAME": "test",
    "GIT_AUTHOR_EMAIL": "test@example.com",
    "GIT_COMMITTER_NAME": "test",
    "GIT_COMMITTER_EMAIL": "test@example.com",
}


def _git(repo: pathlib.Path, *args: str) -> str:
    env = {**os.environ, **GIT_ENV}
    out = subprocess.run(
        ["git", *args],
        cwd=repo,
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    return out.stdout.strip()


def _repo(tmp_path: pathlib.Path) -> tuple[pathlib.Path, str, str]:
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-b", "main")
    (repo / "a.txt").write_text("a\n")
    _git(repo, "add", "a.txt")
    _git(repo, "commit", "-m", "first")
    main_sha = _git(repo, "rev-parse", "HEAD")
    _git(repo, "checkout", "-b", "feature")
    (repo / "b.txt").write_text("b\n")
    _git(repo, "add", "b.txt")
    _git(repo, "commit", "-m", "feature change")
    feature_sha = _git(repo, "rev-parse", "HEAD")
    _git(repo, "branch", "--set-upstream-to=main", "feature")
    return repo, main_sha, feature_sha


def _fake_bin(tmp_path: pathlib.Path) -> pathlib.Path:
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    real_git = shutil.which("git") or "/usr/bin/git"
    git_wrapper = bin_dir / "git"
    git_wrapper.write_text(
        "#!/usr/bin/env bash\n"
        'if [ -n "${FAKE_GIT_FAIL:-}" ]; then\n'
        '  printf "%s\\n" "$*" | grep -qE "$FAKE_GIT_FAIL" && exit 128\n'
        "fi\n"
        f'exec "{real_git}" "$@"\n'
    )
    git_wrapper.chmod(0o755)
    fake = bin_dir / "roborev"
    fake.write_text(
        "#!/usr/bin/env bash\n"
        '[ -n "${FAKE_ARGS_LOG:-}" ] && printf "%s\\n" "$*" >> "$FAKE_ARGS_LOG"\n'
        'if [ -n "${FAKE_ROBOREV_EXIT:-}" ]; then exit "$FAKE_ROBOREV_EXIT"; fi\n'
        'case "$1 $2" in\n'
        '  "job wait")\n'
        '    if [ -n "${FAKE_ROBOREV_AFTER:-}" ]; then\n'
        '      cp "$FAKE_ROBOREV_AFTER" "$FAKE_ROBOREV_JSON"\n'
        "    fi\n"
        "    exit 0\n"
        "    ;;\n"
        '  "job list")\n'
        '    cat "$FAKE_ROBOREV_JSON"\n'
        "    exit 0\n"
        "    ;;\n"
        "esac\n"
        "exit 0\n"
    )
    fake.chmod(0o755)
    return bin_dir


def _run(
    tmp_path,
    repo,
    jobs=None,
    *,
    exit_code="",
    after_jobs=None,
    input_text="",
    args_log=None,
    fake_git_fail="",
    args=None,
):
    jobs_file = tmp_path / "jobs.json"
    jobs_file.write_text(json.dumps(jobs if jobs is not None else []))
    after_file = ""
    if after_jobs is not None:
        path = tmp_path / "after.json"
        path.write_text(json.dumps(after_jobs))
        after_file = str(path)
    bin_dir = _fake_bin(tmp_path)
    env = dict(os.environ)
    env["FAKE_ROBOREV_JSON"] = str(jobs_file)
    env["FAKE_ROBOREV_EXIT"] = exit_code
    env["FAKE_ROBOREV_AFTER"] = after_file
    if args_log is not None:
        env["FAKE_ARGS_LOG"] = str(args_log)
    env["FAKE_GIT_FAIL"] = fake_git_fail
    env["PATH"] = f"{bin_dir}{os.pathsep}{env['PATH']}"
    return subprocess.run(
        [sys.executable, str(SCRIPT), *(args or [])],
        cwd=repo,
        env=env,
        input=input_text,
        capture_output=True,
        text=True,
        check=False,
    )


def _fail_job(job_id: int, git_ref: str) -> dict:
    return {
        "id": job_id,
        "git_ref": git_ref,
        "verdict": "F",
        "closed": False,
        "commit_subject": "feature change",
        "web_url": f"http://127.0.0.1/reviews/{job_id}",
    }


def test_open_fail_on_pushed_commit_blocks(tmp_path):
    repo, _main, feature = _repo(tmp_path)
    result = _run(tmp_path, repo, [_fail_job(7, feature)])

    assert result.returncode == 1
    assert "#7" in result.stderr
    assert "feature change" in result.stderr
    assert "roborev job close" in result.stderr


def test_passing_open_review_does_not_block(tmp_path):
    repo, _main, feature = _repo(tmp_path)
    result = _run(
        tmp_path,
        repo,
        [{"id": 8, "git_ref": feature, "verdict": "P", "closed": False}],
    )

    assert result.returncode == 0


def test_fail_on_commit_outside_the_push_range_does_not_block(tmp_path):
    repo, main, _feature = _repo(tmp_path)
    result = _run(tmp_path, repo, [_fail_job(9, main)])

    assert result.returncode == 0


def test_queued_review_is_waited_then_blocks(tmp_path):
    repo, _main, feature = _repo(tmp_path)
    queued = [
        {
            "id": 11,
            "git_ref": feature,
            "verdict": None,
            "closed": False,
            "status": "queued",
        }
    ]
    result = _run(tmp_path, repo, queued, after_jobs=[_fail_job(11, feature)])

    assert result.returncode == 1
    assert "#11" in result.stderr


def test_ref_update_line_for_non_head_branch(tmp_path):
    repo, main, feature = _repo(tmp_path)
    _git(repo, "checkout", "main")
    line = f"refs/heads/feature {feature} refs/heads/feature {main}\n"
    result = _run(tmp_path, repo, [_fail_job(12, feature)], input_text=line)

    assert result.returncode == 1


def test_first_push_multiple_commits_checks_all(tmp_path):
    repo, _main, first_feature = _repo(tmp_path)
    (repo / "c.txt").write_text("c\n")
    _git(repo, "add", "c.txt")
    _git(repo, "commit", "-m", "second feature change")
    tip = _git(repo, "rev-parse", "HEAD")
    _git(repo, "checkout", "main")
    line = f"refs/heads/feature {tip} refs/heads/feature {ZERO}\n"
    result = _run(tmp_path, repo, [_fail_job(13, first_feature)], input_text=line)

    assert result.returncode == 1


def test_deletion_does_not_block(tmp_path):
    repo, _main, _feature = _repo(tmp_path)
    args_log = tmp_path / "args.log"
    line = f"(delete) {ZERO} refs/heads/feature {ZERO}\n"
    result = _run(tmp_path, repo, [], input_text=line, args_log=args_log)

    assert result.returncode == 0
    assert not args_log.exists(), "roborev should not be queried for a deletion"


def test_query_is_unlimited_and_all_branches(tmp_path):
    repo, _main, feature = _repo(tmp_path)
    args_log = tmp_path / "args.log"
    result = _run(tmp_path, repo, [], args_log=args_log)

    assert result.returncode == 0
    logged = args_log.read_text()
    assert "--limit 0" in logged
    assert "--all-branches" in logged


def test_daemon_down_does_not_block(tmp_path):
    repo, _main, _feature = _repo(tmp_path)
    result = _run(tmp_path, repo, [], exit_code="1")

    assert result.returncode == 0


def test_unparseable_output_does_not_block(tmp_path):
    repo, _main, _feature = _repo(tmp_path)
    jobs_file = tmp_path / "jobs.json"
    jobs_file.write_text("not json")
    bin_dir = _fake_bin(tmp_path)
    env = dict(os.environ)
    env["FAKE_ROBOREV_JSON"] = str(jobs_file)
    env["PATH"] = f"{bin_dir}{os.pathsep}{env['PATH']}"
    result = subprocess.run(
        [sys.executable, str(SCRIPT)],
        cwd=repo,
        env=env,
        input="",
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "could not parse" in result.stderr


def test_missing_roborev_does_not_block(tmp_path):
    repo, _main, _feature = _repo(tmp_path)
    git_dir = str(pathlib.Path(shutil.which("git") or "/usr/bin/git").parent)
    env = dict(os.environ)
    env["PATH"] = git_dir
    result = subprocess.run(
        [sys.executable, str(SCRIPT)],
        cwd=repo,
        env=env,
        input="",
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0


def test_new_ref_at_published_tip_has_nothing_to_check(tmp_path):
    repo, main, _feature = _repo(tmp_path)
    _git(repo, "remote", "add", "origin", "https://example.com/origin.git")
    _git(repo, "update-ref", "refs/remotes/origin/main", main)
    _git(repo, "checkout", "main")
    args_log = tmp_path / "args.log"
    line = f"refs/heads/published {main} refs/heads/published {ZERO}\n"
    result = _run(
        tmp_path, repo, [_fail_job(14, main)], input_text=line, args_log=args_log
    )

    assert result.returncode == 0
    assert not args_log.exists(), "roborev should not be queried with no new commits"


def test_absent_remote_sha_falls_back_to_remote_refs(tmp_path):
    repo, main, feature = _repo(tmp_path)
    _git(repo, "update-ref", "refs/remotes/origin/main", main)
    _git(repo, "checkout", "main")
    absent_remote = "a" * 40
    line = f"refs/heads/feature {feature} refs/heads/feature {absent_remote}\n"
    result = _run(tmp_path, repo, [_fail_job(15, feature)], input_text=line)

    assert result.returncode == 1


def test_destination_remote_is_used_for_exclusion(tmp_path):
    repo, main, _feature = _repo(tmp_path)
    _git(repo, "remote", "add", "upstream", "https://example.com/up.git")
    _git(repo, "update-ref", "refs/remotes/origin/main", main)
    absent_remote = "b" * 40
    line = f"refs/heads/main {main} refs/heads/main {absent_remote}\n"
    result = _run(
        tmp_path,
        repo,
        [_fail_job(16, main)],
        input_text=line,
        args=["upstream", "https://example.com/up.git"],
    )

    assert result.returncode == 1


def test_origin_exclusion_failure_falls_back_to_full_history(tmp_path):
    repo, _main, feature = _repo(tmp_path)
    _git(repo, "remote", "add", "origin", "https://example.com/origin.git")
    absent_remote = "c" * 40
    line = f"refs/heads/feature {feature} refs/heads/feature {absent_remote}\n"
    result = _run(
        tmp_path,
        repo,
        [_fail_job(17, feature)],
        input_text=line,
        fake_git_fail="rev-list .*--not --remotes",
    )

    assert result.returncode == 1
    assert "#17" in result.stderr
    assert "refusing to push unchecked" not in result.stderr


def test_enumeration_failure_refuses_the_push(tmp_path):
    repo, _main, feature = _repo(tmp_path)
    line = f"refs/heads/feature {feature} refs/heads/feature {ZERO}\n"
    result = _run(
        tmp_path,
        repo,
        [],
        input_text=line,
        fake_git_fail="rev-list",
    )

    assert result.returncode == 1
    assert "refusing to push unchecked" in result.stderr


@pytest.mark.parametrize(
    "destination",
    ["https://example.com/other.git", "unknown-remote"],
    ids=["url", "unknown-name"],
)
def test_explicit_url_or_unknown_destination_does_not_fall_back_to_origin(
    tmp_path, destination
):
    repo, main, _feature = _repo(tmp_path)
    _git(repo, "remote", "add", "origin", "https://example.com/origin.git")
    _git(repo, "update-ref", "refs/remotes/origin/main", main)
    absent_remote = "d" * 40
    line = f"refs/heads/main {main} refs/heads/main {absent_remote}\n"
    result = _run(
        tmp_path,
        repo,
        [_fail_job(18, main)],
        input_text=line,
        args=[destination, destination],
    )

    assert result.returncode == 1
    assert "#18" in result.stderr
    assert "refusing to push unchecked" not in result.stderr


def _diverged_repo(tmp_path: pathlib.Path) -> tuple[pathlib.Path, str, str, str, str]:
    """main: c1 <- c2; feature: branched at c2, then f1 <- f2.

    Range reviews name two endpoints (base..tip), so the tests need a
    history where a range's endpoints sit on different sides of a push.
    """
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-b", "main")
    for content, message in (("a\n", "c1"), ("a2\n", "c2")):
        (repo / "a.txt").write_text(content)
        _git(repo, "add", ".")
        _git(repo, "commit", "-m", message)
    c2 = _git(repo, "rev-parse", "HEAD")
    _git(repo, "checkout", "-b", "feature")
    (repo / "b.txt").write_text("b\n")
    _git(repo, "add", "b.txt")
    _git(repo, "commit", "-m", "f1")
    f1 = _git(repo, "rev-parse", "HEAD")
    (repo / "b.txt").write_text("more feature work\n")
    _git(repo, "add", "b.txt")
    _git(repo, "commit", "-m", "f2")
    f2 = _git(repo, "rev-parse", "HEAD")
    c1 = _git(repo, "rev-parse", "main~")
    return repo, c1, c2, f1, f2


def _push_line(branch: str, local_sha: str, remote_sha: str) -> str:
    return f"refs/heads/{branch} {local_sha} refs/heads/{branch} {remote_sha}\n"


def test_range_review_of_unpushed_commits_does_not_block(tmp_path):
    """A range review over commits all outside the push is green."""
    repo, c1, c2, f1, f2 = _diverged_repo(tmp_path)
    _git(repo, "checkout", "main")
    # Pushing main c1..c2 sends only c2; the feature range f1..f2
    # is unpushed.
    result = _run(
        tmp_path,
        repo,
        [_fail_job(19, f"{f1}...{f2}")],
        input_text=_push_line("main", c2, c1),
    )

    assert result.returncode == 0


def test_range_review_containing_pushed_commit_blocks(tmp_path):
    """A range review that covers commits in the push still blocks."""
    repo, _c1, c2, _f1, f2 = _diverged_repo(tmp_path)
    _git(repo, "checkout", "feature")
    # Pushing feature c2..f2 sends f1 and f2; the branch's range review
    # (base c2...tip f2) covers both of them.
    result = _run(
        tmp_path,
        repo,
        [_fail_job(20, f"{c2}...{f2}")],
        input_text=_push_line("feature", f2, c2),
    )

    assert result.returncode == 1
    assert "#20" in result.stderr


def test_range_review_base_pushed_tip_unpushed_does_not_block(tmp_path):
    """A branch range review whose base endpoint is a pushed commit.

    This is the live bug (DOT-546): the review carries base (pushed) and
    tip (unpushed branch tip) endpoints, but the commits it reviewed
    live only on the branch. Prefix-matching the base token blocked
    every main push that included it; the range's commits, not its
    endpoints, decide.
    """
    repo, c1, c2, f1, _f2 = _diverged_repo(tmp_path)
    _git(repo, "checkout", "main")
    # Pushing main c1..c2 sends only c2 — the range review's base
    # endpoint, not a commit it reviewed.
    result = _run(
        tmp_path,
        repo,
        [_fail_job(21, f"{c2}...{f1}")],
        input_text=_push_line("main", c2, c1),
    )

    assert result.returncode == 0


def test_unresolvable_range_endpoint_falls_back_to_prefix_match(tmp_path):
    """An unresolvable endpoint falls back to prefix matching.

    Rev-parse cannot resolve every endpoint (unknown SHA, pruned
    history). The fallback is the old prefix matching, which blocks on
    any matching token — fail-closed for data problems.
    """
    repo, c1, c2, _f1, _f2 = _diverged_repo(tmp_path)
    _git(repo, "checkout", "main")
    unknown_sha = "d" * 7  # no commit in this repo starts with ddddddd
    # Tip resolves to c2 (a pushed commit), base does not resolve: the
    # fallback must prefix-match the tip token and block.
    result = _run(
        tmp_path,
        repo,
        [_fail_job(22, f"{unknown_sha}...{c2}")],
        input_text=_push_line("main", c2, c1),
    )

    assert result.returncode == 1
    assert "#22" in result.stderr


def test_root_inclusive_range_review_blocks_interior_push(tmp_path):
    """A root-inclusive range review blocks an interior-commit push.

    A range starting at a branch's first commit names the empty tree as
    base — a tree, not a commit, so rev-parse cannot resolve it with
    ^{commit}. Treating that as an unresolvable endpoint would fall back
    to prefix matching and miss a push of an interior commit (reviewed,
    but neither endpoint). The root-inclusive reviewed set is
    rev-list tip.
    """
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-b", "main")
    for content, message in (("a\n", "c1"), ("a2\n", "c2"), ("a3\n", "c3")):
        (repo / "a.txt").write_text(content)
        _git(repo, "add", "a.txt")
        _git(repo, "commit", "-m", message)
    c2 = _git(repo, "rev-parse", "main~")
    c3 = _git(repo, "rev-parse", "main")
    empty_tree = _git(repo, "hash-object", "-t", "tree", "--stdin")
    assert empty_tree == "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
    # The job reviewed c1..c3 (tip c3, unpushed); the push sends c2.
    result = _run(
        tmp_path,
        repo,
        [_fail_job(23, f"{empty_tree}...{c3}")],
        input_text=_push_line("main", c2, _git(repo, "rev-parse", "main~2")),
    )

    assert result.returncode == 1
    assert "#23" in result.stderr


def test_root_inclusive_range_review_blocks_interior_push_abbreviated_base(
    tmp_path,
):
    """The abbreviated empty-tree base resolves like the full form.

    Roborev emits abbreviated refs; a base spelled `4b825dc64...` must
    still be recognized as the empty tree (the full SHA starts with the
    abbreviation). Under prefix-fallback semantics, the exact-match
    comparison misclassified the abbreviated form as unresolvable and
    the tip token alone missed an interior-commit push — the reviewed
    interior commit escaped review. Red against the exact-match
    comparison; green with the prefix recognition.
    """
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-b", "main")
    for content, message in (("a\n", "c1"), ("a2\n", "c2"), ("a3\n", "c3")):
        (repo / "a.txt").write_text(content)
        _git(repo, "add", "a.txt")
        _git(repo, "commit", "-m", message)
    c1 = _git(repo, "rev-parse", "main~2")
    c2 = _git(repo, "rev-parse", "main~")
    c3 = _git(repo, "rev-parse", "main")
    empty_tree = _git(repo, "hash-object", "-t", "tree", "--stdin")
    abbreviated = empty_tree[:9]
    # The job reviewed the abbreviated empty tree..c3 range; the push
    # sends the interior commit c2 — in rev-list c3, missed by the tip
    # token alone when the empty-tree case is lost.
    result = _run(
        tmp_path,
        repo,
        [_fail_job(28, f"{abbreviated}...{c3}")],
        input_text=_push_line("main", c2, c1),
    )

    assert result.returncode == 1
    assert "#28" in result.stderr


def _prune_tip(repo: pathlib.Path) -> str:
    """Create a commit on main, abandon it, and gc it out of the ODB."""
    _git(repo, "commit", "--allow-empty", "-m", "to be pruned")
    pruned = _git(repo, "rev-parse", "HEAD")
    _git(repo, "reset", "--hard", "HEAD~1")
    _git(repo, "reflog", "expire", "--expire=now", "--all")
    _git(repo, "gc", "--prune=now", "--quiet")
    return pruned


def test_pruned_tip_range_still_blocks_on_matching_base(tmp_path):
    """A range whose tip was gc-pruned falls back to endpoint matching.

    The fallback is not a blanket green: the resolvable base token still
    blocks when it names a pushed commit. (gc pruning is how a range tip
    leaves the object database after its branch was reset.)
    """
    repo, c1, c2, _f1, _f2 = _diverged_repo(tmp_path)
    pruned = _prune_tip(repo)
    result = _run(
        tmp_path,
        repo,
        [_fail_job(24, f"{c2}...{pruned}")],
        input_text=_push_line("main", c2, c1),
    )

    assert result.returncode == 1
    assert "#24" in result.stderr


def test_pruned_tip_range_with_unknown_base_stays_green(tmp_path):
    """A range whose endpoints are all unresolvable cannot block.

    With no resolvable token, the fallback can neither confirm nor deny
    overlap; blocking would let one pruned-tip review hold every push
    hostage — the stale-review over-blocking DOT-546 exists to prevent.
    Roborev's review of DOT-546 proposed fail-closed blocking here; the
    test pins the spec ruling (14b91e894) pending the author's revisit.
    """
    repo, c1, c2, _f1, _f2 = _diverged_repo(tmp_path)
    pruned = _prune_tip(repo)
    unknown_sha = "e" * 7  # no object in this repo starts with eeeeeee
    result = _run(
        tmp_path,
        repo,
        [_fail_job(25, f"{unknown_sha}...{pruned}")],
        input_text=_push_line("main", c2, c1),
    )

    assert result.returncode == 0
