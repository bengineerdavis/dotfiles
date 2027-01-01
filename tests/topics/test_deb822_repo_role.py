"""roles/deb822_repo — the shared deb822 third-party-repo macro.

DOT-509 extracts the pattern apps/git landed as the reference (PR #256) at
the level docker and mise actually shared, and migrates docker onto it as
the proof consumer. This suite owns the macro's own contract:

- the add direction executed end to end with module doubles, and idempotent
  on a second run (AC#1)
- the guard as a caller-set positive distribution allow-list, proven by
  behavior in both directions: an allowed distribution opens a PPA-style
  repo, Debian and Linux Mint decline it, and a caller needing the whole
  family widens the list explicitly (AC#2)
- teardown that completes both halves and sweeps the legacy one-line source
  and the dearmour residue, offline and dependency-free (AC#3)
- the no-dearmour shape (mise's armoured-keyring-as-signed_by) runs without
  gpg present — the dearmour gate relents in that direction too

The behavioral runs pass the complete caller var set via extra (the
caller-in-production shape) with with_defaults=False, and re-point every
path the macro touches into tmp_path through those vars — the var-driven
design makes the harness hermetic without task surgery for paths. Only the
module doubles (the network fetch, the dearmour, the repo write) are
swapped, mirroring test_git_topic.py's technique.

Mutation provenance lives in the per-test comments and the commit trailers.
"""

from __future__ import annotations

import pathlib
import shutil
from typing import Any

import pytest

# pyrefly: ignore [missing-import]
from payload_seam import PAYLOAD_ROOT

DOTFILES = PAYLOAD_ROOT / "dotfiles"
ROLE = DOTFILES / "roles" / "deb822_repo"

POP_FACTS = {
    "os_family": "Debian",
    "distribution": "Pop!_OS",
    "distribution_release": "jammy",
}
DEBIAN_FACTS = {
    "os_family": "Debian",
    "distribution": "Debian",
    "distribution_release": "trixie",
}
MINT_FACTS = {
    "os_family": "Debian",
    "distribution": "Linux Mint",
    "distribution_release": "xia",
}
DARWIN_FACTS = {"os_family": "Darwin"}

# A docker-shaped caller: dearmour on, architectures set, the whole family
# allowed. The repo name is deliberately not "docker" — the macro is
# caller-agnostic, and a distinct name proves the derived paths follow the
# caller's name, not the proof consumer's.
# The var bags are YAML-ish by nature: string paths beside booleans and
# lists, passed through to Ansible verbatim. Any is the honest type here;
# pyrefly otherwise infers bool from deb822_repo_dearmor and rejects the
# path arithmetic at every use site.
CALLER: dict[str, Any] = {
    "deb822_repo_name": "test-repo",
    "deb822_repo_uris": "https://example.com/linux/deb",
    "deb822_repo_suites": ["jammy"],
    "deb822_repo_components": ["main"],
    "deb822_repo_key_url": "https://example.com/linux/deb/gpg",
    "deb822_repo_distributions": ["Debian", "Ubuntu", "Pop!_OS"],
    "deb822_repo_state": "present",
    # with_defaults=False skips the role's defaults, so the tests carry the
    # defaulted vars a real caller would inherit: the docker-shaped dearmour
    # and an architectures value for the omit-or-pass expression.
    "deb822_repo_dearmor": True,
    "deb822_repo_architectures": "amd64",
}


def _tasks(path: pathlib.Path) -> list[dict]:
    import yaml

    loaded = yaml.safe_load(path.read_text())
    assert isinstance(loaded, list), f"invalid task file {path}"
    return loaded


def _repoint_paths(extra: dict[str, Any], tmp_path: pathlib.Path) -> dict[str, Any]:
    # Every path the macro touches, re-pointed through the very vars a
    # caller sets — the hermeticity mechanism is the macro's own interface.
    keyrings = tmp_path / "keyrings"
    keyrings.mkdir()
    extra = {
        **extra,
        "deb822_repo_keyrings_dir": str(keyrings),
        "deb822_repo_source": str(tmp_path / "test-repo.sources"),
        "deb822_repo_keyring": str(keyrings / "test-repo.gpg"),
        "deb822_repo_asc": str(keyrings / "test-repo.asc"),
        "deb822_repo_legacy_sources": [str(tmp_path / "test-repo.list")],
        "deb822_repo_gpg_bin": str(tmp_path / "gpg"),
    }
    (tmp_path / "gpg").write_text("#!/bin/sh\n")  # the preflight stats existence
    return extra


def _add_half(tasks: list[dict]) -> list[dict]:
    end = next(
        i
        for i, t in enumerate(tasks)
        if "add the managed deb822 source" in str(t.get("name", ""))
    )
    return tasks[: end + 1]


def _remove_half(tasks: list[dict]) -> list[dict]:
    start = next(
        i
        for i, t in enumerate(tasks)
        if "drop the managed source file" in str(t.get("name", ""))
    )
    return tasks[start:]


def _swap(
    tasks: list[dict],
    match: str,
    old: str,
    new: str,
    args: dict,
) -> list[dict]:
    # Task-targeted module replacement: unlike a module-name-keyed swap map,
    # the matcher picks ONE task (git's suite needed ordered swap maps for
    # exactly this — two command tasks cannot share one replacement).
    out = []
    for task in tasks:
        if match in str(task.get("name", "")):
            task = dict(task)
            task.pop(old, None)
            task[new] = args
        out.append(task)
    return out


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
def test_add_direction_is_idempotent_end_to_end(tmp_path, deb822_runner):
    # AC#1, executed: the macro fetches the armoured key (double), dearmours
    # it into the binary keyring (double for gpg; the mv runs for real),
    # enforces 0644, retires the legacy one-line source, and writes the
    # managed deb822 source (double). A second run is a clean no-op — the
    # idempotence class.
    extra = _repoint_paths(dict(CALLER), tmp_path)
    legacy = pathlib.Path(extra["deb822_repo_legacy_sources"][0])
    legacy.write_text("deb https://example.com/old . /\n")  # a pre-managed host
    tasks = _tasks(ROLE / "tasks" / "main.yaml")
    region = _swap(
        _add_half(tasks),
        "download the armoured signing key",
        "ansible.builtin.get_url",
        "ansible.builtin.copy",
        {
            "content": "ARMORED-KEY-BODY",
            "dest": "{{ deb822_repo_asc }}",
            "mode": "0644",
        },
    )
    region = _swap(
        region,
        "dearmour the signing key",
        "ansible.builtin.command",
        "ansible.builtin.command",
        {"cmd": "cp {{ deb822_repo_asc }} {{ deb822_repo_keyring }}.tmp"},
    )
    region = _swap(
        region,
        "add the managed deb822 source",
        "ansible.builtin.deb822_repository",
        "ansible.builtin.copy",
        {
            "content": "repo-proof {{ deb822_repo_name }}",
            "dest": "{{ deb822_repo_source }}",
        },
    )

    result = deb822_runner(ROLE, POP_FACTS, region, extra=extra, with_defaults=False)
    output = result.stdout + result.stderr
    assert result.returncode == 0, output
    keyring = pathlib.Path(extra["deb822_repo_keyring"])
    asc = pathlib.Path(extra["deb822_repo_asc"])
    source = pathlib.Path(extra["deb822_repo_source"])
    assert keyring.read_text() == "ARMORED-KEY-BODY", "the dearmour+mv ran"
    assert keyring.stat().st_mode & 0o777 == 0o644, (
        "apt's unprivileged _apt reader needs 0644 on the keyring"
    )
    assert not pathlib.Path(f"{keyring}.tmp").exists(), "the mv moved the temp away"
    assert asc.read_text() == "ARMORED-KEY-BODY", "the download landed"
    assert "repo-proof test-repo" in source.read_text(), "the source was written"
    assert not legacy.exists(), "the legacy one-line source was retired"

    second = deb822_runner(ROLE, POP_FACTS, region, extra=extra, with_defaults=False)
    assert second.returncode == 0, second.stdout + second.stderr
    assert "changed=0" in second.stdout, second.stdout


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
@pytest.mark.parametrize(
    ("facts", "distributions", "expect_open"),
    [
        (POP_FACTS, ["Ubuntu", "Pop!_OS"], True),
        (DEBIAN_FACTS, ["Ubuntu", "Pop!_OS"], False),
        (MINT_FACTS, ["Ubuntu", "Pop!_OS"], False),
        (DEBIAN_FACTS, ["Debian", "Ubuntu", "Pop!_OS"], True),
        (DARWIN_FACTS, ["Debian", "Ubuntu", "Pop!_OS"], False),
    ],
    ids=[
        "pop-opens-a-ppa-style-repo",
        "debian-declines-a-ppa-style-repo",
        "mint-declines-a-ppa-style-repo",
        "the-caller-widens-to-the-whole-family-explicitly",
        "darwin-declines-everything",
    ],
)
def test_allow_list_guard_relents_and_declines(
    tmp_path, facts, distributions, expect_open, deb822_runner
):
    # AC#2, behavioral: the guard is the caller's positive allow-list. The
    # marker swap replaces the repo task with a fail carrying the macro's
    # own when, so "opened" is observable without touching the machine and
    # the decline direction is behavioral, not a static assertion. The last
    # case pins that widening is an explicit caller act — the macro never
    # widens on its own.
    tasks = _tasks(ROLE / "tasks" / "main.yaml")
    repo_task = next(
        t for t in tasks if "add the managed deb822 source" in str(t.get("name", ""))
    )
    marker = {
        "name": repo_task["name"],
        "ansible.builtin.fail": {"msg": "macro-repo-proof: the repo task opened"},
        "when": repo_task["when"],
    }
    preflights = tasks[:2]
    assert "fail with the fix if" in preflights[0]["name"]
    assert "fail with the fix if" in preflights[1]["name"]
    extra = {**CALLER, "deb822_repo_distributions": distributions}
    result = deb822_runner(
        ROLE, facts, [*preflights, marker], extra=extra, with_defaults=False
    )
    output = result.stdout + result.stderr
    if expect_open:
        assert result.returncode != 0, output
        assert "macro-repo-proof" in output, output
    else:
        assert result.returncode == 0, output
        assert "macro-repo-proof" not in output, output


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
@pytest.mark.parametrize(
    ("extra", "phrase"),
    [
        ({**CALLER, "deb822_repo_distributions": []}, "positive"),
        (
            {k: v for k, v in CALLER.items() if k != "deb822_repo_state"},
            "'present' or 'absent'",
        ),
    ],
    ids=["empty-allow-list-fails-loud", "missing-state-fails-loud"],
)
def test_caller_preflights_fail_loud(tmp_path, extra, phrase, deb822_runner):
    # The preflights are caller-contract checks: a wrong or missing state
    # would skip every task silently, and an empty allow-list would decline
    # everywhere while looking converged. Both fail with the fix named, on
    # any host, before a guarded task can evaluate.
    tasks = _tasks(ROLE / "tasks" / "main.yaml")
    # Positional: the preflights ARE the first two tasks — the file's own
    # ordering guarantees a caller-contract failure lands before any
    # guarded task evaluates its when.
    preflights = tasks[:2]
    assert "fail with the fix if" in preflights[0]["name"], preflights[0]["name"]
    assert "fail with the fix if" in preflights[1]["name"], preflights[1]["name"]
    result = deb822_runner(
        ROLE, POP_FACTS, preflights, extra=extra, with_defaults=False
    )
    output = result.stdout + result.stderr
    assert result.returncode != 0, output
    assert phrase in output, output


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
def test_removal_completes_both_halves_offline(tmp_path, deb822_runner):
    # AC#3, executed: the absent half removes the managed source, every
    # legacy one-line source, the keyring, the armoured download, and the
    # dearmour's .tmp residue — the residue the hand-written docker block
    # never swept. No deb822 module anywhere in the half (asserted
    # statically below), so a library-less or offline host can always tear
    # its own repo down. A second run is a clean no-op.
    absent = {**CALLER, "deb822_repo_state": "absent"}
    extra = _repoint_paths(absent, tmp_path)
    seeds = [
        extra["deb822_repo_source"],
        extra["deb822_repo_legacy_sources"][0],
        extra["deb822_repo_keyring"],
        extra["deb822_repo_asc"],
        extra["deb822_repo_keyring"] + ".tmp",
    ]
    for seed in seeds:
        pathlib.Path(seed).write_text("seeded\n")
    region = _remove_half(_tasks(ROLE / "tasks" / "main.yaml"))
    assert not any("deb822_repository" in t for t in region), (
        "teardown must not need the deb822 module (offline removal)"
    )

    result = deb822_runner(ROLE, POP_FACTS, region, extra=extra, with_defaults=False)
    output = result.stdout + result.stderr
    assert result.returncode == 0, output
    for seed in seeds:
        assert not pathlib.Path(seed).exists(), f"{seed} must be removed"
    second = deb822_runner(ROLE, POP_FACTS, region, extra=extra, with_defaults=False)
    assert second.returncode == 0, second.stdout + second.stderr
    assert "changed=0" in second.stdout, second.stdout


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
def test_no_dearmor_shape_runs_without_gpg(tmp_path, deb822_runner):
    # The mise shape: the keyring IS the armoured download (content and
    # extension consistent — apt 1.4+ reads armoured .asc keyrings), so
    # deb822_repo_dearmor: false skips every gpg task. The gpg binary is
    # deliberately absent here and the run still succeeds: the dearmour
    # gate relents in that direction too. The keyring ends up at the .asc
    # path and no .tmp is ever created.
    extra = _repoint_paths(dict(CALLER), tmp_path)
    # In-place updates keep extra's declared dict[str, Any]: a dict literal
    # rebinding would re-infer bool from the False and reject every path use
    # below (pyrefly).
    extra["deb822_repo_dearmor"] = False
    extra["deb822_repo_keyring"] = extra["deb822_repo_asc"]
    pathlib.Path(extra["deb822_repo_gpg_bin"]).unlink()  # no gpg on this host
    tasks = _tasks(ROLE / "tasks" / "main.yaml")
    region = _swap(
        _add_half(tasks),
        "download the armoured signing key",
        "ansible.builtin.get_url",
        "ansible.builtin.copy",
        {
            "content": "ARMORED-KEY-BODY",
            "dest": "{{ deb822_repo_asc }}",
            "mode": "0644",
        },
    )
    region = _swap(
        region,
        "add the managed deb822 source",
        "ansible.builtin.deb822_repository",
        "ansible.builtin.copy",
        {
            "content": "repo-proof {{ deb822_repo_name }}",
            "dest": "{{ deb822_repo_source }}",
        },
    )
    result = deb822_runner(ROLE, POP_FACTS, region, extra=extra, with_defaults=False)
    output = result.stdout + result.stderr
    assert result.returncode == 0, output
    assert pathlib.Path(extra["deb822_repo_keyring"]).read_text() == "ARMORED-KEY-BODY"
    assert (
        "repo-proof test-repo" in pathlib.Path(extra["deb822_repo_source"]).read_text()
    )
    assert not pathlib.Path(extra["deb822_repo_keyring"] + ".tmp").exists()


def test_the_deb822_task_carries_the_settled_contract():
    # The flag is the DOT-529 contract (install on demand on a real run),
    # the signed_by references the keyring var (never a literal), and the
    # check-mode contract is documented beside the task AND in the README —
    # the macro carries the documentation with the pattern, or the
    # migrating topic's README becomes the only place that names it.
    tasks = _tasks(ROLE / "tasks" / "main.yaml")
    deb = next(t for t in tasks if "ansible.builtin.deb822_repository" in t)
    args = deb["ansible.builtin.deb822_repository"]
    assert args["install_python_debian"] is True, deb["name"]
    assert args["state"] == "present", deb["name"]
    assert args["signed_by"] == "{{ deb822_repo_keyring }}", deb["name"]
    assert args["types"] == ["deb"], deb["name"]
    text = (ROLE / "tasks" / "main.yaml").read_text()
    assert "check mode" in text.lower()
    readme = (ROLE / "README.md").read_text()
    assert "check mode" in readme
    assert "fail-loud" in readme


def test_teardown_runs_everywhere_apt_runs():
    # The allow-list gates the ADD half only: teardown removes files and
    # must stay able to clean up what an older allow-list or a
    # pre-migration hand-written block left behind. Every remove-half
    # task's when carries os_family and the absent state but no
    # distribution check.
    tasks = _tasks(ROLE / "tasks" / "main.yaml")
    region = _remove_half(tasks)
    assert len(region) == 3, [t.get("name") for t in region]
    for task in region:
        when = task["when"]
        assert any("os_family" in str(item) for item in when), task["name"]
        assert any("'absent'" in str(item) for item in when), task["name"]
        assert not any("deb822_repo_distributions" in str(item) for item in when), task[
            "name"
        ]


def test_loops_carry_dedicated_loop_vars():
    # TOPICS.md § Name inner loop vars: the parent playbook imports every
    # topic with include_role under a loop whose variable is `item`; a bare
    # item here shadows it and Ansible warns on every run.
    tasks = _tasks(ROLE / "tasks" / "main.yaml")
    loops = [t for t in tasks if "loop" in t]
    assert loops, "the macro's loops went missing"
    for task in loops:
        loop_var = task["loop_control"]["loop_var"]
        assert loop_var.startswith("deb822_repo_"), task["name"]
        assert loop_var != "item"


def test_derived_paths_follow_the_callers_name():
    # The defaults derive every path from the caller's name, so a migration
    # never renames files on hosts that already have them. The keyring
    # extension follows the content: .gpg with dearmour, .asc without — the
    # invariant the docker NO_PUBKEY lesson bought.
    defaults = (ROLE / "defaults" / "main.yaml").read_text()
    assert '"/etc/apt/sources.list.d/{{ deb822_repo_name }}.sources"' in defaults
    assert "{{ deb822_repo_name }}.list" in defaults
    # The keyring derivation is a folded block: the expression sits on the
    # line after the key, so the assertion reads the whole file, not a line.
    assert "'.gpg' if (deb822_repo_dearmor | bool) else '.asc'" in defaults
