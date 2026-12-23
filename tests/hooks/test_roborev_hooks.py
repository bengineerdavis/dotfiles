"""The roborev hooks: cheap per commit, expensive before a push.

pre-commit reviews only the staged diff in an isolated worktree, at low
reasoning; only high/critical findings fail. pre-push reviews the whole
branch at high reasoning with a medium failure floor, after
roborev-flush. Hosts without roborev and pushes of main or detached HEAD
are skipped.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PREK = REPO / "prek.toml"
COMMIT_GATE = REPO / "scripts" / "roborev-commit-gate.py"
BRANCH_GATE = REPO / "scripts" / "roborev-branch-gate.py"


def hooks() -> list[dict]:
    config = tomllib.loads(PREK.read_text())
    return [hook for repo in config["repos"] for hook in repo.get("hooks", [])]


def hook(hook_id: str) -> dict:
    return next(item for item in hooks() if item.get("id") == hook_id)


def git_repo(tmp_path: Path, *, branch: str = "feature") -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "init", "-q", "-b", "main", str(repo)], check=True)
    subprocess.run(
        ["git", "-C", str(repo), "config", "user.email", "t@example.com"], check=True
    )
    subprocess.run(["git", "-C", str(repo), "config", "user.name", "Test"], check=True)
    (repo / "seed.txt").write_text("seed\n")
    subprocess.run(["git", "-C", str(repo), "add", "seed.txt"], check=True)
    subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "seed"], check=True)
    if branch != "main":
        subprocess.run(
            ["git", "-C", str(repo), "checkout", "-q", "-b", branch], check=True
        )
    return repo


def add_commit(repo: Path, name: str = "change.txt") -> None:
    (repo / name).write_text("x\n")
    subprocess.run(["git", "-C", str(repo), "add", name], check=True)
    subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", name], check=True)


def git_sha(repo: Path, ref: str = "HEAD") -> str:
    return subprocess.run(
        ["git", "-C", str(repo), "rev-parse", ref],
        text=True,
        capture_output=True,
        check=True,
    ).stdout.strip()


def roborev_env(
    tmp_path: Path,
    *,
    roborev_exit: int = 0,
    with_roborev: bool = True,
    env_extra: dict[str, str] | None = None,
) -> tuple[dict[str, str], Path]:
    log = tmp_path / "roborev.log"
    env = os.environ.copy()
    if with_roborev:
        bindir = tmp_path / "bin"
        bindir.mkdir(exist_ok=True)
        fake = bindir / "roborev"
        fake.write_text(
            "#!/bin/sh\n"
            'printf "%s\\n" "$@" > "$ROBOREV_LOG"\n'
            'if [ -n "$ROBOREV_PROBE" ] && [ -e "$ROBOREV_PROBE" ]; then\n'
            '  echo "probe-present:$ROBOREV_PROBE" >> "$ROBOREV_LOG"\n'
            "fi\n"
            'if [ -n "${ROBOREV_STDOUT:-}" ]; then\n'
            '  printf "%s\\n" "$ROBOREV_STDOUT"\n'
            "fi\n"
            'if [ -n "${ROBOREV_STDERR:-}" ]; then\n'
            '  printf "%s\\n" "$ROBOREV_STDERR" >&2\n'
            "fi\n"
            'exit "${ROBOREV_EXIT:-0}"\n'
        )
        fake.chmod(0o755)
        env["PATH"] = f"{bindir}:{env['PATH']}"
        env["ROBOREV_LOG"] = str(log)
        env["ROBOREV_EXIT"] = str(roborev_exit)
    else:
        empty = tmp_path / "emptybin"
        empty.mkdir(exist_ok=True)
        for name, target in (("sh", "/bin/sh"), ("git", shutil.which("git"))):
            link = empty / name
            if target and not link.exists():
                link.symlink_to(target)
        env["PATH"] = str(empty)
    env.update(env_extra or {})
    return env, log


def run_script(
    script: Path,
    cwd: Path,
    tmp_path: Path,
    *,
    roborev_exit: int = 0,
    with_roborev: bool = True,
    env_extra: dict[str, str] | None = None,
) -> tuple[subprocess.CompletedProcess[str], list[str]]:
    env, log = roborev_env(
        tmp_path,
        roborev_exit=roborev_exit,
        with_roborev=with_roborev,
        env_extra=env_extra,
    )
    result = subprocess.run(
        [sys.executable, str(script)],
        cwd=cwd,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )
    args = log.read_text().splitlines() if log.exists() else []
    return result, args


def run_commit_gate(
    cwd: Path,
    tmp_path: Path,
    *,
    roborev_exit: int = 0,
    with_roborev: bool = True,
    env_extra: dict[str, str] | None = None,
) -> tuple[subprocess.CompletedProcess[str], list[str]]:
    return run_script(
        COMMIT_GATE,
        cwd,
        tmp_path,
        roborev_exit=roborev_exit,
        with_roborev=with_roborev,
        env_extra=env_extra,
    )


def run_branch_gate(
    cwd: Path,
    tmp_path: Path,
    *,
    roborev_exit: int = 0,
    with_roborev: bool = True,
    env_extra: dict[str, str] | None = None,
) -> tuple[subprocess.CompletedProcess[str], list[str]]:
    return run_script(
        BRANCH_GATE,
        cwd,
        tmp_path,
        roborev_exit=roborev_exit,
        with_roborev=with_roborev,
        env_extra=env_extra,
    )


def test_hooks_run_in_the_right_stages() -> None:
    assert hook("roborev-commit-review")["stages"] == ["pre-commit"]
    assert hook("roborev-branch-review")["stages"] == ["pre-push"]


def test_hook_entries_are_the_gate_scripts() -> None:
    assert (
        hook("roborev-commit-review")["entry"]
        == "python3 scripts/roborev-commit-gate.py"
    )
    assert (
        hook("roborev-branch-review")["entry"]
        == "python3 scripts/roborev-branch-gate.py"
    )


def test_branch_review_runs_after_the_existing_flush() -> None:
    ids = [item.get("id") for item in hooks()]
    assert ids.index("roborev-flush") < ids.index("roborev-branch-review")


def test_commit_gate_is_the_cheap_staged_gate(tmp_path: Path) -> None:
    repo = git_repo(tmp_path)
    (repo / "change.txt").write_text("x\n")
    subprocess.run(["git", "-C", str(repo), "add", "change.txt"], check=True)

    result, args = run_commit_gate(repo, tmp_path)

    assert result.returncode == 0, result.stderr
    assert args == [
        "review",
        "--dirty",
        "--wait",
        "--reasoning",
        "low",
        "--min-severity",
        "high",
    ]


def test_commit_gate_skips_a_clean_tree(tmp_path: Path) -> None:
    repo = git_repo(tmp_path)

    result, args = run_commit_gate(repo, tmp_path)

    assert result.returncode == 0
    assert args == []


def test_commit_gate_blocks_the_commit_on_failure(tmp_path: Path) -> None:
    repo = git_repo(tmp_path)
    (repo / "change.txt").write_text("x\n")
    subprocess.run(["git", "-C", str(repo), "add", "change.txt"], check=True)

    result, args = run_commit_gate(
        repo,
        tmp_path,
        roborev_exit=1,
        env_extra={"ROBOREV_STDOUT": "Finding: high issue in change.txt"},
    )

    assert result.returncode != 0
    assert args
    assert "Finding: high issue in change.txt" in result.stderr


def test_commit_gate_warns_and_allows_when_roborev_fails_to_run(
    tmp_path: Path,
) -> None:
    repo = git_repo(tmp_path)
    (repo / "change.txt").write_text("x\n")
    subprocess.run(["git", "-C", str(repo), "add", "change.txt"], check=True)

    result, args = run_commit_gate(
        repo,
        tmp_path,
        roborev_exit=1,
        env_extra={"ROBOREV_STDERR": "Error: failed to connect to daemon"},
    )

    assert result.returncode == 0
    assert "review did not complete" in result.stderr
    assert args


def test_commit_gate_blocks_a_failed_verdict_even_with_a_warning(
    tmp_path: Path,
) -> None:
    repo = git_repo(tmp_path)
    (repo / "change.txt").write_text("x\n")
    subprocess.run(["git", "-C", str(repo), "add", "change.txt"], check=True)

    result, args = run_commit_gate(
        repo,
        tmp_path,
        roborev_exit=1,
        env_extra={"ROBOREV_STDERR": "Warning: ignoring invalid daemon config"},
    )

    assert result.returncode != 0
    assert args


def test_commit_gate_reviews_the_alternate_index_for_commit_paths(
    tmp_path: Path,
) -> None:
    repo = git_repo(tmp_path)
    (repo / "candidate.txt").write_text("candidate\n")
    (repo / "unrelated.txt").write_text("unrelated\n")
    subprocess.run(["git", "-C", str(repo), "add", "unrelated.txt"], check=True)
    alternate = tmp_path / "alternate.index"
    index_env = {**os.environ, "GIT_INDEX_FILE": str(alternate)}
    subprocess.run(
        ["git", "-C", str(repo), "read-tree", "HEAD"], env=index_env, check=True
    )
    subprocess.run(
        ["git", "-C", str(repo), "add", "candidate.txt"], env=index_env, check=True
    )

    candidate, candidate_args = run_commit_gate(
        repo,
        tmp_path,
        env_extra={
            "GIT_INDEX_FILE": str(alternate),
            "ROBOREV_PROBE": "candidate.txt",
        },
    )
    unrelated, unrelated_args = run_commit_gate(
        repo,
        tmp_path,
        env_extra={
            "GIT_INDEX_FILE": str(alternate),
            "ROBOREV_PROBE": "unrelated.txt",
        },
    )

    assert candidate.returncode == 0, candidate.stderr
    assert "probe-present:candidate.txt" in candidate_args
    assert unrelated.returncode == 0, unrelated.stderr
    assert "probe-present:unrelated.txt" not in unrelated_args


def test_commit_gate_does_not_send_untracked_files(tmp_path: Path) -> None:
    repo = git_repo(tmp_path)
    (repo / "change.txt").write_text("x\n")
    subprocess.run(["git", "-C", str(repo), "add", "change.txt"], check=True)
    (repo / "untracked.txt").write_text("secret\n")

    absent, absent_args = run_commit_gate(
        repo, tmp_path, env_extra={"ROBOREV_PROBE": "untracked.txt"}
    )
    present, present_args = run_commit_gate(
        repo, tmp_path, env_extra={"ROBOREV_PROBE": "change.txt"}
    )

    assert absent.returncode == 0, absent.stderr
    assert "probe-present:untracked.txt" not in absent_args
    assert present.returncode == 0, present.stderr
    assert "probe-present:change.txt" in present_args


def test_commit_gate_ignores_external_diff_helpers(tmp_path: Path) -> None:
    repo = git_repo(tmp_path)
    (repo / "change.txt").write_text("x\n")
    subprocess.run(["git", "-C", str(repo), "add", "change.txt"], check=True)
    helper = tmp_path / "extdiff"
    helper.write_text("#!/bin/sh\necho not-a-patch\n")
    helper.chmod(0o755)

    result, args = run_commit_gate(
        repo,
        tmp_path,
        env_extra={
            "GIT_EXTERNAL_DIFF": str(helper),
            "ROBOREV_PROBE": "change.txt",
        },
    )

    assert result.returncode == 0, result.stderr
    assert "probe-present:change.txt" in args


def test_commit_gate_ignores_textconv_drivers(tmp_path: Path) -> None:
    repo = git_repo(tmp_path)
    (repo / ".gitattributes").write_text("*.dat diff=upper\n")
    subprocess.run(
        ["git", "-C", str(repo), "config", "diff.upper.textconv", "tr a-z A-Z"],
        check=True,
    )
    (repo / "sample.dat").write_text("hello\n")
    subprocess.run(
        ["git", "-C", str(repo), "add", ".gitattributes", "sample.dat"],
        check=True,
    )

    result, args = run_commit_gate(
        repo, tmp_path, env_extra={"ROBOREV_PROBE": "sample.dat"}
    )

    assert result.returncode == 0, result.stderr
    assert "probe-present:sample.dat" in args


def test_commit_gate_ignores_an_inherited_git_index(tmp_path: Path) -> None:
    """Prek's GIT_INDEX_FILE must not leak into the linked worktree."""
    repo = git_repo(tmp_path)
    (repo / "change.txt").write_text("x\n")
    subprocess.run(["git", "-C", str(repo), "add", "change.txt"], check=True)

    result, args = run_commit_gate(
        repo, tmp_path, env_extra={"GIT_INDEX_FILE": str(repo / ".git" / "index")}
    )

    assert result.returncode == 0, result.stderr
    assert args


def test_commit_gate_handles_non_utf8_staged_file(tmp_path: Path) -> None:
    repo = git_repo(tmp_path)
    (repo / "latin1.txt").write_bytes(b"caf\xe9\n")
    subprocess.run(["git", "-C", str(repo), "add", "latin1.txt"], check=True)

    result, args = run_commit_gate(repo, tmp_path)

    assert result.returncode == 0, result.stderr
    assert args


def test_commit_gate_fails_when_worktree_add_fails(tmp_path: Path) -> None:
    repo = git_repo(tmp_path)
    (repo / "change.txt").write_text("x\n")
    subprocess.run(["git", "-C", str(repo), "add", "change.txt"], check=True)
    bindir = tmp_path / "gitbin"
    bindir.mkdir()
    wrapper = bindir / "git"
    real_git = shutil.which("git")
    assert real_git is not None
    wrapper.write_text(
        "#!/bin/sh\n"
        'if [ "$1" = worktree ] && [ "$2" = add ]; then\n'
        "  echo 'simulated worktree failure' >&2\n"
        "  exit 1\n"
        "fi\n"
        f'exec "{real_git}" "$@"\n'
    )
    wrapper.chmod(0o755)

    result, args = run_commit_gate(
        repo,
        tmp_path,
        env_extra={"PATH": f"{bindir}:{tmp_path / 'bin'}:{os.environ['PATH']}"},
    )

    assert result.returncode != 0
    assert "worktree add failed" in result.stderr
    assert args == []


def test_branch_gate_refuses_during_a_paused_rebase(tmp_path: Path) -> None:
    repo = git_repo(tmp_path)
    add_commit(repo)
    (repo / ".git" / "rebase-merge").mkdir()

    result, args = run_branch_gate(repo, tmp_path)

    assert result.returncode != 0
    assert "rebase in progress" in result.stderr
    assert args == []


def test_branch_review_is_the_expensive_gate(tmp_path: Path) -> None:
    repo = git_repo(tmp_path)
    add_commit(repo)
    sha = git_sha(repo, "feature")

    result, args = run_branch_gate(repo, tmp_path)

    assert result.returncode == 0, result.stderr
    assert args == [
        "review",
        f"--branch={sha}",
        "--base",
        "main",
        "--wait",
        "--reasoning",
        "high",
        "--min-severity",
        "medium",
    ]


def test_branch_review_uses_origin_main_when_present(tmp_path: Path) -> None:
    repo = git_repo(tmp_path)
    add_commit(repo)
    subprocess.run(
        ["git", "-C", str(repo), "update-ref", "refs/remotes/origin/main", "HEAD~1"],
        check=True,
    )

    result, args = run_branch_gate(repo, tmp_path)

    assert result.returncode == 0, result.stderr
    assert args[args.index("--base") + 1] == "origin/main"


def test_pushed_branch_is_reviewed_when_main_is_checked_out(tmp_path: Path) -> None:
    repo = git_repo(tmp_path)
    add_commit(repo)
    feature_sha = git_sha(repo, "feature")
    subprocess.run(["git", "-C", str(repo), "checkout", "-q", "main"], check=True)

    result, args = run_branch_gate(
        repo,
        tmp_path,
        env_extra={
            "PRE_COMMIT_LOCAL_BRANCH": "refs/heads/feature",
            "PRE_COMMIT_TO_REF": feature_sha,
        },
    )

    assert result.returncode == 0, result.stderr
    assert args[:3] == ["review", f"--branch={feature_sha}", "--base"]


def test_tag_push_is_skipped(tmp_path: Path) -> None:
    repo = git_repo(tmp_path)
    add_commit(repo)

    result, args = run_branch_gate(
        repo,
        tmp_path,
        env_extra={
            "PRE_COMMIT_LOCAL_BRANCH": "refs/tags/v1",
            "PRE_COMMIT_TO_REF": "HEAD",
        },
    )

    assert result.returncode == 0
    assert args == []


def test_branch_deletion_is_skipped(tmp_path: Path) -> None:
    repo = git_repo(tmp_path)
    add_commit(repo)

    result, args = run_branch_gate(
        repo,
        tmp_path,
        env_extra={
            "PRE_COMMIT_LOCAL_BRANCH": "refs/heads/feature",
            "PRE_COMMIT_TO_REF": "0" * 40,
        },
    )

    assert result.returncode == 0
    assert args == []


def test_explicit_sha_push_to_a_new_remote_branch_is_reviewed(
    tmp_path: Path,
) -> None:
    repo = git_repo(tmp_path)
    add_commit(repo)
    feature_sha = git_sha(repo, "feature")
    subprocess.run(["git", "-C", str(repo), "checkout", "-q", "main"], check=True)

    result, args = run_branch_gate(
        repo,
        tmp_path,
        env_extra={
            "PRE_COMMIT_LOCAL_BRANCH": feature_sha,
            "PRE_COMMIT_REMOTE_BRANCH": "refs/heads/remote-only",
            "PRE_COMMIT_TO_REF": feature_sha,
        },
    )

    assert result.returncode == 0, result.stderr
    assert args == [
        "review",
        f"--branch={feature_sha}",
        "--base",
        "main",
        "--wait",
        "--reasoning",
        "high",
        "--min-severity",
        "medium",
    ]


def test_explicit_sha_push_to_main_is_skipped(tmp_path: Path) -> None:
    repo = git_repo(tmp_path)
    add_commit(repo)
    feature_sha = git_sha(repo, "feature")
    subprocess.run(["git", "-C", str(repo), "checkout", "-q", "main"], check=True)

    result, args = run_branch_gate(
        repo,
        tmp_path,
        env_extra={
            "PRE_COMMIT_LOCAL_BRANCH": feature_sha,
            "PRE_COMMIT_REMOTE_BRANCH": "refs/heads/main",
            "PRE_COMMIT_TO_REF": feature_sha,
        },
    )

    assert result.returncode == 0
    assert args == []


def test_named_main_pushed_to_feature_is_reviewed(tmp_path: Path) -> None:
    repo = git_repo(tmp_path, branch="main")
    add_commit(repo)
    subprocess.run(
        ["git", "-C", str(repo), "update-ref", "refs/remotes/origin/main", "HEAD~1"],
        check=True,
    )
    sha = git_sha(repo, "main")

    result, args = run_branch_gate(
        repo,
        tmp_path,
        env_extra={
            "PRE_COMMIT_LOCAL_BRANCH": "refs/heads/main",
            "PRE_COMMIT_REMOTE_BRANCH": "refs/heads/feature",
            "PRE_COMMIT_TO_REF": sha,
        },
    )

    assert result.returncode == 0, result.stderr
    assert args[:3] == ["review", f"--branch={sha}", "--base"]
    assert args[args.index("--base") + 1] == "origin/main"


def test_named_feature_pushed_to_main_is_skipped(tmp_path: Path) -> None:
    repo = git_repo(tmp_path)
    add_commit(repo)
    sha = git_sha(repo, "feature")

    result, args = run_branch_gate(
        repo,
        tmp_path,
        env_extra={
            "PRE_COMMIT_LOCAL_BRANCH": "refs/heads/feature",
            "PRE_COMMIT_REMOTE_BRANCH": "refs/heads/main",
            "PRE_COMMIT_TO_REF": sha,
        },
    )

    assert result.returncode == 0
    assert args == []


def test_branch_review_uses_the_pushed_sha_not_the_moved_branch(
    tmp_path: Path,
) -> None:
    repo = git_repo(tmp_path)
    add_commit(repo, "old.txt")
    old_sha = git_sha(repo, "feature")
    add_commit(repo, "new.txt")

    result, args = run_branch_gate(
        repo,
        tmp_path,
        env_extra={
            "PRE_COMMIT_LOCAL_BRANCH": "refs/heads/feature",
            "PRE_COMMIT_REMOTE_BRANCH": "refs/heads/feature",
            "PRE_COMMIT_TO_REF": old_sha,
        },
    )

    assert result.returncode == 0, result.stderr
    assert args[:2] == ["review", f"--branch={old_sha}"]


def test_empty_branch_is_skipped_without_a_review(tmp_path: Path) -> None:
    repo = git_repo(tmp_path)

    result, args = run_branch_gate(repo, tmp_path)

    assert result.returncode == 0
    assert args == []


def test_branch_review_skips_main(tmp_path: Path) -> None:
    repo = git_repo(tmp_path, branch="main")
    add_commit(repo)
    subprocess.run(
        ["git", "-C", str(repo), "update-ref", "refs/remotes/origin/main", "HEAD~1"],
        check=True,
    )

    result, args = run_branch_gate(repo, tmp_path)

    assert result.returncode == 0
    assert args == []


def test_branch_review_skips_detached_head(tmp_path: Path) -> None:
    repo = git_repo(tmp_path)
    add_commit(repo)
    subprocess.run(
        ["git", "-C", str(repo), "checkout", "-q", "--detach", "HEAD"], check=True
    )
    add_commit(repo, "detached.txt")

    result, args = run_branch_gate(repo, tmp_path)

    assert result.returncode == 0
    assert args == []


def test_failed_branch_review_blocks_the_push(tmp_path: Path) -> None:
    repo = git_repo(tmp_path)
    add_commit(repo)

    result, args = run_branch_gate(repo, tmp_path, roborev_exit=1)

    assert result.returncode != 0
    assert args


def test_gates_skip_a_host_without_roborev(tmp_path: Path) -> None:
    repo = git_repo(tmp_path)
    add_commit(repo)
    (repo / "staged.txt").write_text("x\n")
    subprocess.run(["git", "-C", str(repo), "add", "staged.txt"], check=True)
    for runner in (run_commit_gate, run_branch_gate):
        result, args = runner(repo, tmp_path, with_roborev=False)
        assert result.returncode == 0
        assert args == []


def test_auto_post_commit_reviews_use_low_reasoning() -> None:
    data = tomllib.loads((REPO / ".roborev.toml").read_text())
    assert data.get("review_reasoning") == "low"
