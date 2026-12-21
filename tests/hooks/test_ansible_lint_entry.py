"""The ansible-lint pre-commit entry handles every path form.

Roborev review (jobs 955/960) found three bugs the manual prek checks
missed: `cd ... && [ "$#" -gt 0 ] || exit 0` exits 0 when the `cd`
FAILS, a printf/xargs pipeline splits paths with spaces and interprets
quotes and backslashes, and a no-file run would lint the whole tree.
Two sessions had already patched the same line blind (dash strips only
the first positional; `./`-prefixed paths slip the naive strip). This
test exercises the entry through a stub `ansible-lint` on PATH.
"""

from __future__ import annotations

import os
import pathlib
import re
import shlex
import subprocess
import tomllib

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
PREK = REPO / "prek.toml"


def _hook() -> dict:
    config = tomllib.loads(PREK.read_text(encoding="utf-8"))
    hooks = [h for repo in config["repos"] for h in repo.get("hooks", [])]
    matches = [h for h in hooks if h.get("id") == "ansible-lint"]
    assert len(matches) == 1, "expected exactly one ansible-lint hook"
    return matches[0]


def _run(
    tmp_path: pathlib.Path,
    args: list[str],
    *,
    cd_ok: bool = True,
    stub_exit: int = 0,
):
    """Run the real hook entry with a stub `ansible-lint` on PATH."""
    workspace = tmp_path / "ws"
    dotfiles = workspace / "home" / "dotfiles"
    if cd_ok:
        dotfiles.mkdir(parents=True)
    else:
        workspace.mkdir(parents=True)

    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    log = tmp_path / "args.log"
    stub = bin_dir / "ansible-lint"
    stub.write_text(
        "#!/usr/bin/env bash\n"
        'printf "%s\\n" "$@" > "$STUB_LOG"\n'
        'exit "${STUB_EXIT:-0}"\n',
        encoding="utf-8",
    )
    stub.chmod(0o755)

    env = dict(os.environ)
    env["PATH"] = f"{bin_dir}:{env['PATH']}"
    env["STUB_LOG"] = str(log)
    env["STUB_EXIT"] = str(stub_exit)

    command = shlex.split(_hook()["entry"]) + args
    result = subprocess.run(
        command,
        cwd=workspace,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    logged = log.read_text(encoding="utf-8").splitlines() if log.exists() else None
    if logged is not None and "--" in logged:
        # Drop the interpreter's own flags; assert on the path
        # arguments.
        logged = logged[logged.index("--") + 1 :]
    return result, logged


def test_multiple_repo_relative_paths_are_stripped(tmp_path):
    result, logged = _run(
        tmp_path,
        ["home/dotfiles/a.yaml", "home/dotfiles/b.yaml"],
    )

    assert result.returncode == 0, result.stderr
    assert logged == ["a.yaml", "b.yaml"]


def test_dot_prefixed_paths_are_stripped(tmp_path):
    """The runner sends `./`-prefixed paths during a real commit."""
    result, logged = _run(tmp_path, ["./home/dotfiles/a.yaml"])

    assert result.returncode == 0, result.stderr
    assert logged == ["a.yaml"]


@pytest.mark.parametrize(
    "name",
    ["a b.yaml", "it's.yaml", "back\\slash.yaml"],
    ids=["space", "apostrophe", "backslash"],
)
def test_argument_boundaries_are_preserved(tmp_path, name):
    """The array preserves spaces, quotes and backslashes."""
    result, logged = _run(tmp_path, [f"home/dotfiles/{name}"])

    assert result.returncode == 0, result.stderr
    assert logged == [name]


def test_no_arguments_exits_zero_without_running_the_linter(tmp_path):
    result, logged = _run(tmp_path, [])

    assert result.returncode == 0, result.stderr
    assert logged is None, "the linter ran for an empty path list"


def test_a_failed_cd_is_not_masked(tmp_path):
    """A failed cd must fail the hook, not exit 0."""
    result, logged = _run(tmp_path, ["./home/dotfiles/a.yaml"], cd_ok=False)

    assert result.returncode != 0, "a failed cd was accepted as success"
    assert logged is None


def test_a_failing_lint_fails_the_hook(tmp_path):
    result, logged = _run(tmp_path, ["home/dotfiles/a.yaml"], stub_exit=2)

    assert result.returncode == 2
    assert logged == ["a.yaml"]


def test_files_pattern_matches_payload_ansible_files_only():
    pattern = re.compile(_hook()["files"])

    assert pattern.search("home/dotfiles/apps/backlog/defaults/main.yaml")
    assert pattern.search("home/dotfiles/apps/loreai/templates/x.j2")
    assert not pattern.search("home/dotfiles/README.md")
    assert not pattern.search("docs/x.yaml")
