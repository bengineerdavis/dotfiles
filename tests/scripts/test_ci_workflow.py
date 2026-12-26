"""The CI gate must keep doing the things that make it a gate.

A workflow file is easy to edit into silence. These tests hold the
properties that decide whether it catches anything:

1. A test job exists at all. The repo's other checks are prek
   hooks, which run only on a machine where `prek install` was done.
   Without a CI job a contributor with no hooks, or one who bypassed
   them, merges untested.
2. The suite is judged by `check_suite_baseline.py`, not by pytest's
   exit status. Twelve known failures make a bare `pytest` exit
   nonzero, so a job keyed on the exit code is either always red or
   silenced with `|| true`.
3. The compare step reads the captured log. Judging a file that was
   never written is the silent-pass shape this repo keeps hitting.
"""

from __future__ import annotations

import pathlib

import yaml

REPO = pathlib.Path(__file__).resolve().parents[2]
WORKFLOW = REPO / ".github" / "workflows" / "tests.yml"


def _workflow() -> dict:
    return yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))


def _runs(job: dict) -> str:
    return "\n".join(str(step.get("run", "")) for step in job["steps"] if "run" in step)


def test_a_test_job_exists():
    workflow = _workflow()
    assert "tests" in workflow["jobs"], (
        "no test job in CI: every check is a local prek hook, so a "
        "fresh clone has none of them"
    )


def test_workflow_dispatch_is_an_entry_point_for_the_branch_sync():
    """The sync dispatches this workflow on an updated PR head.

    update-branch runs under GITHUB_TOKEN, whose push starts no workflow
    run. The sync calls workflow_dispatch — the documented exception —
    and supplies `inputs.base`: a dispatched run has no pull_request
    payload to read the base SHA from.
    """
    workflow = _workflow()
    on_block = workflow.get("on", workflow.get(True))
    dispatch = on_block.get("workflow_dispatch")
    assert dispatch is not None, (
        "the branch sync dispatches this workflow after updating a PR head; "
        "without workflow_dispatch it cannot"
    )
    base_input = (dispatch.get("inputs") or {}).get("base")
    assert base_input is not None, (
        "a dispatched run has no pull_request payload to read the base SHA from"
    )
    assert base_input.get("required") is True, (
        "a dispatch without base would diff against an empty commit and fail"
    )
    runs = _runs(workflow["jobs"]["tests"])
    assert runs.count("inputs.base") == 2, (
        "both changed-file lint steps must diff against inputs.base"
    )


def test_dispatched_runs_report_a_commit_status():
    """Dispatched checks are not PR-eligible; a commit status is.

    GitHub excludes workflow_dispatch job checks from a PR's checks
    section and required-status evaluation even on the head SHA. The
    dispatched run reports the result as a commit status on that SHA.
    """
    job = _workflow()["jobs"]["tests"]
    assert job["permissions"].get("statuses") == "write", (
        "posting a commit status needs statuses: write"
    )
    status_steps = [s for s in job["steps"] if "statuses/" in s.get("run", "")]
    assert len(status_steps) == 2, (
        "report a pending status before the run and the result at the end"
    )
    for step in status_steps:
        condition = step.get("if", "")
        assert "workflow_dispatch" in condition, (
            "only a dispatched run needs the commit status; push/pull_request "
            "checks are already PR-eligible"
        )
    assert any("job.status" in step.get("run", "") for step in status_steps), (
        "the final status must report the job outcome"
    )
    runs = _runs(job)
    assert runs.count("context=branch-sync/tests") == 2, (
        "pending and result must share one required context name"
    )
    assert "statuses/${{ github.sha }}" in runs, (
        "the status must be posted on the dispatched head SHA"
    )


def test_the_suite_runs():
    job = _workflow()["jobs"]["tests"]
    assert "pytest tests tools" in _runs(job), (
        "the CI job does not run the suite AGENTS.md documents"
    )


def test_the_result_is_judged_against_the_baseline():
    """Pytest exits nonzero here, so its status is not the gate."""
    job = _workflow()["jobs"]["tests"]
    assert "check_suite_baseline.py" in _runs(job), (
        "the job does not compare failures against the known-failure "
        "baseline, so it is either always red or silenced"
    )


def test_the_baseline_reads_the_captured_log():
    """Judging a log never written is a pass with no evidence."""
    job = _workflow()["jobs"]["tests"]
    runs = _runs(job)
    assert "tee " in runs, "pytest output is not captured to a file"
    assert "pytest.log" in runs, "the compare does not read the captured log"


def test_the_baseline_script_exists_where_the_workflow_calls_it():
    job = _workflow()["jobs"]["tests"]
    assert (REPO / "scripts" / "check_suite_baseline.py").is_file(), (
        "the workflow calls a script that is not in the repo"
    )
    assert pathlib.Path("scripts/check_suite_baseline.py").as_posix() in _runs(job)


# Reviewed action pins: every `uses:` in the test workflow.
# Moving a pin needs the new value confirmed upstream, so it
# lands here in the same commit. A hallucinated SHA is
# well-formed, which is why shape is not a check — the VALUE
# is.
#
# Measured 2026-11-05: `upload-artifact` carried
# `ea165f8d…b4889e4b46c9ffb`, which agrees with the real
# v4.6.2 commit `ea165f8d…b4886f43607fa02` for 28
# characters and invents the last twelve. GitHub could not
# resolve it, and the job failed loading the action after the
# tests had already run.
REVIEWED_PINS = {
    "actions/checkout": "11d5960a326750d5838078e36cf38b85af677262",
    "astral-sh/setup-uv": "d0cc045d04ccac9d8b7881df0226f9e82c39688e",
    "actions/upload-artifact": "ea165f8d65b6e75b540449e92b4886f43607fa02",
}


def test_every_action_pin_is_the_reviewed_one():
    """A pin must be the value someone confirmed, not just a hex string.

    Shape is not evidence: the broken SHA was 40 valid hex
    characters and passed a shape check unchanged. This
    compares the value, so an invented pin fails.
    """
    job = _workflow()["jobs"]["tests"]
    uses = [step["uses"] for step in job["steps"] if "uses" in step]
    assert uses, "the job uses no actions — this guard would pass vacuously"

    for ref in uses:
        action, _, pinned = ref.partition("@")
        # `owner/repo/path` is legal for a subdirectory action.
        owner_repo = "/".join(action.split("/")[:2])
        assert owner_repo in REVIEWED_PINS, (
            f"{owner_repo} is pinned but not reviewed; add its SHA to "
            f"REVIEWED_PINS after confirming it upstream"
        )
        expected = REVIEWED_PINS[owner_repo]
        assert pinned == expected, (
            f"{owner_repo} is pinned to {pinned}, not the reviewed {expected}. "
            f"Confirm the new value against the upstream repo before changing it."
        )


def test_the_history_a_lint_diff_needs_is_fetched():
    """A lint step that diffs against the base needs that commit.

    Measured 2026-11-05: the checkout defaulted to depth 1,
    the lint step ran `git diff "$base" HEAD`, and git
    answered `fatal: bad object <base>`. The job summary
    showed a failed lint step, which reads as a lint finding
    and sends the reader to the wrong cause.

    Two things must hold: the checkout fetches enough
    history, and the step refuses to run when the commit is
    absent rather than letting git's own error stand in for a
    lint result.
    """
    job = _workflow()["jobs"]["tests"]

    checkout = [
        step
        for step in job["steps"]
        if step.get("uses", "").startswith("actions/checkout@")
    ]
    assert checkout, "no checkout step — this guard would pass vacuously"
    for step in checkout:
        depth = step.get("with", {}).get("fetch-depth")
        assert depth == 0, (
            "checkout must fetch full history; the lint step "
            "diffs against a base commit a shallow clone lacks"
        )

    runs = _runs(job)
    assert "cat-file -e" in runs, (
        "the lint step does not verify the base commit exists, "
        "so a missing commit surfaces as a generic lint failure"
    )


def _suite_index(steps):
    return next(
        index
        for index, step in enumerate(steps)
        if "pytest tests tools" in step.get("run", "")
    )


def test_ci_does_not_install_zsh():
    """Shell scripts here are bash; CI must not provision zsh.

    The Claude fragment is bash-authored and runs under bash, so
    a zsh interpreter is not a test dependency. Installing one in
    CI would make the suite depend on a shell this repository
    does not write.
    """
    steps = _workflow()["jobs"]["tests"]["steps"]

    offenders = [
        step.get("name", "") + ": " + step.get("run", "")
        for step in steps
        if "zsh" in step.get("run", "")
    ]

    assert not offenders, (
        "CI installs or invokes zsh, but every shell script here is bash: "
        + "; ".join(offenders)
    )


CHEZMOI_SHA256 = "ae01c66b1a6dbf563667c63fbbd9986b3cfa3c98dd266ddee732f63e8af2e9d1"


def test_chezmoi_is_installed_before_the_suite_runs():
    """CI installs a pinned, checksum-verified chezmoi before pytest.

    The Ubuntu runner provides no chezmoi. This hash was read from
    the v2.74.1 release's chezmoi_2.74.1_checksums.txt on 2026-11-19;
    update both the version and this value together.
    """
    steps = _workflow()["jobs"]["tests"]["steps"]
    suite_index = _suite_index(steps)
    install_index = next(
        (
            index
            for index, step in enumerate(steps)
            if "chezmoi_2.74.1_linux_amd64.tar.gz" in step.get("run", "")
        ),
        None,
    )

    assert install_index is not None, "CI must install chezmoi for its consumers"
    assert install_index < suite_index
    command = steps[install_index]["run"]
    assert CHEZMOI_SHA256 in command
    assert "shasum --algorithm 256 --check" in command
    assert "get.chezmoi.io" not in command


def test_the_install_step_provides_what_the_later_steps_run():
    """A sync that installs nothing makes every later step unrunnable.

    Measured 2026-11-05: the project declares no runtime
    dependencies, so a bare `uv sync --frozen` built an
    empty environment. The job passed install and interpreter
    checks, then failed at the type check because `pyrefly`
    was absent — and pytest would have been next.

    The install step must ask for the dependency group that
    holds pytest, and any tool the workflow invokes with a
    bare name must come from somewhere the workflow installs.
    """
    job = _workflow()["jobs"]["tests"]
    runs = _runs(job)

    sync = [s.get("run", "") for s in job["steps"] if "uv sync" in s.get("run", "")]
    assert sync, "no uv sync step — this guard would pass vacuously"
    assert any("--group test" in line for line in sync), (
        "uv sync must include the test group; the project has no runtime "
        "dependencies, so a bare sync installs no test runner"
    )

    # pyrefly is not a project dependency: it comes from mise
    # locally, so it must be named where it is used.
    if "pyrefly check" in runs:
        assert "uv tool run" in runs or "pyrefly==" in runs, (
            "the workflow runs pyrefly but never installs it; use "
            "`uv tool run --from pyrefly==<pin>` "
            "so the CI command matches the local mise pin"
        )


def test_the_ansible_lint_gate_provisions_its_inputs_before_linting():
    """The ansible-lint gate installs its collections and pins its env.

    Measured 2026-12-12: the gate's first real run failed with
    syntax-check[unknown-module] for community.general.homebrew_cask
    because --offline skips Galaxy installs, and ansible-galaxy was
    absent until --with-executables-from ansible-core was added.
    Roborev job 875: pinning ansible-lint alone lets ansible-core,
    ansible-compat and yamllint float.
    """
    steps = _workflow()["jobs"]["tests"]["steps"]

    def index_of(needle: str) -> int | None:
        for i, step in enumerate(steps):
            if needle in step.get("run", ""):
                return i
        return None

    install_lint = index_of("ansible-lint==26.11.0")
    install_collections = index_of(
        "ansible-galaxy collection install -r home/dotfiles/requirements.yml"
    )
    lint = index_of("ansible-lint --offline")

    assert install_lint is not None, "no ansible-lint install step"
    assert install_collections is not None, (
        "the gate never installs the requirements.yml collections; --offline "
        "then reports collection modules as unknown-module"
    )
    assert lint is not None, "no ansible-lint run step"
    assert install_lint < install_collections < lint, (
        "install ansible-lint, then the collections, then lint"
    )

    install_run = steps[install_lint]["run"]
    assert "--with-executables-from ansible-core" in install_run, (
        "ansible-galaxy is not exposed without it"
    )
    assert "--constraints .github/ansible-lint-constraints.txt" in install_run, (
        "ansible-lint alone floats ansible-core and ansible-compat"
    )
    assert "--python 3.14" in install_run, "the gate's interpreter must be pinned"

    constraints = (REPO / ".github" / "ansible-lint-constraints.txt").read_text(
        encoding="utf-8"
    )
    for name in ("ansible-lint==", "ansible-core==", "ansible-compat==", "yamllint=="):
        assert name in constraints, f"constraints file does not pin {name}"
