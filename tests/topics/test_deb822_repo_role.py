"""roles/deb822_repo — the shared deb822 third-party-repo macro.

DOT-509 extracts the pattern apps/git landed as the reference (PR #256) at
the level docker and mise actually shared, and migrates docker onto it as
the proof consumer. This suite owns the macro's own contract:

- the add direction executed end to end with module doubles, idempotent on
  a second run (AC#1), and rotation-aware: a changed served key
  re-dearmours the keyring on the next run
- the outage contract: a failed key fetch is tolerated while a usable local
  copy exists and fatal when there is neither
- the guard as a caller-set positive distribution allow-list, proven by
  behavior in both directions: an allowed distribution opens a PPA-style
  repo, Debian and Linux Mint decline it, and a caller needing the whole
  family widens the list explicitly (AC#2)
- teardown that completes both halves and sweeps the legacy one-line source
  and the dearmour residue, offline and dependency-free (AC#3)
- the no-dearmour shape (mise's armoured-keyring-as-signed_by) runs without
  gpg present — the dearmour gate relents in that direction too
- caller-contract preflights failing loud before any state change, with a
  seeded legacy source preserved when the caller under-specifies the add

The behavioral runs pass the caller var set via extra and re-point the
path roots (the keyrings dir, the legacy list, the gpg binary) through
those vars — the derived keyring/asc paths then resolve beneath the
override automatically, so every run also exercises the derivation. The
managed source's path is derived inside the task from the name alone (the
module has no filename parameter), so the removal test re-points that one
literal the way test_git_topic.py's region helpers re-point literals — its
expression is pinned statically in test_derived_paths_follow_the_callers_name.
Only the module doubles (the network fetch, the dearmour, the repo write)
are swapped, mirroring test_git_topic.py's technique.

Mutation provenance lives in the per-test comments and the commit trailers.
"""

from __future__ import annotations

import pathlib
import shutil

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
# caller's name, not the proof consumer's. The defaulted vars (dearmor,
# architectures) come from the role's defaults, which every run loads —
# the defaults' own derivations are under test too.
CALLER = {
    "deb822_repo_name": "test-repo",
    "deb822_repo_uris": "https://example.com/linux/deb",
    "deb822_repo_suites": ["jammy"],
    "deb822_repo_components": ["main"],
    "deb822_repo_key_url": "https://example.com/linux/deb/gpg",
    "deb822_repo_distributions": ["Debian", "Ubuntu", "Pop!_OS"],
    "deb822_repo_state": "present",
}

SOURCE_NAME = "test-repo.sources"

# A deletion marker for var overrides: a dict-merge cannot express "this
# caller forgot the var entirely", which is the case the state preflight's
# is-not-defined branch exists for.
_MISSING = object()


def _tasks(path: pathlib.Path) -> list[dict]:
    import yaml

    loaded = yaml.safe_load(path.read_text())
    assert isinstance(loaded, list), f"invalid task file {path}"
    return loaded


def _repoint_paths(extra: dict, tmp_path: pathlib.Path) -> dict:
    # Re-point the path ROOTS through the caller vars. The keyring and .asc
    # paths are derived from deb822_repo_keyrings_dir in the role defaults,
    # so this one override relocates both — every run proves that
    # derivation as a side effect.
    keyrings = tmp_path / "keyrings"
    keyrings.mkdir()
    gpg = tmp_path / "gpg"
    gpg.write_text("#!/bin/sh\n")  # the preflight stats existence
    return {
        **extra,
        "deb822_repo_keyrings_dir": str(keyrings),
        "deb822_repo_legacy_sources": [str(tmp_path / "test-repo.list")],
        "deb822_repo_gpg_bin": str(gpg),
    }


def _expected_paths(tmp_path: pathlib.Path) -> dict[str, pathlib.Path]:
    keyrings = tmp_path / "keyrings"
    return {
        "keyring": keyrings / "test-repo.gpg",
        "asc": keyrings / "test-repo.asc",
        "legacy": tmp_path / "test-repo.list",
    }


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


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
def test_add_direction_is_idempotent_end_to_end(tmp_path, deb822_runner, deb822_swap):
    # AC#1, executed: the macro fetches the armoured key (double), dearmours
    # it into the binary keyring (double for gpg; the mv runs for real),
    # enforces 0644, retires the legacy one-line source, and writes the
    # managed deb822 source (double). A second run is a clean no-op — the
    # idempotence class — including the now-unconditional fetch: the copy
    # double re-serves identical content, so the fetch reports ok, not
    # changed.
    extra = _repoint_paths(dict(CALLER), tmp_path)
    paths = _expected_paths(tmp_path)
    paths["legacy"].write_text("deb https://example.com/old . /\n")  # pre-managed
    source = tmp_path / SOURCE_NAME
    tasks = _tasks(ROLE / "tasks" / "main.yaml")
    region = deb822_swap(
        _add_half(tasks),
        "download the armoured signing key",
        "ansible.builtin.get_url",
        "ansible.builtin.copy",
        {
            "content": "ARMORED-KEY-BODY",
            "dest": str(paths["asc"]),
            "mode": "0644",
        },
    )
    region = deb822_swap(
        region,
        "dearmour the signing key",
        "ansible.builtin.command",
        "ansible.builtin.command",
        {"cmd": f"cp {paths['asc']} {paths['keyring']}.tmp"},
    )
    region = deb822_swap(
        region,
        "add the managed deb822 source",
        "ansible.builtin.deb822_repository",
        "ansible.builtin.copy",
        {"content": "repo-proof {{ deb822_repo_name }}", "dest": str(source)},
    )

    result = deb822_runner(ROLE, POP_FACTS, region, extra=extra)
    output = result.stdout + result.stderr
    assert result.returncode == 0, output
    assert paths["keyring"].read_text() == "ARMORED-KEY-BODY", "the dearmour+mv ran"
    assert paths["keyring"].stat().st_mode & 0o777 == 0o644, (
        "apt's unprivileged _apt reader needs 0644 on the keyring"
    )
    assert not pathlib.Path(f"{paths['keyring']}.tmp").exists(), (
        "the mv moved the temp away"
    )
    assert paths["asc"].read_text() == "ARMORED-KEY-BODY", "the download landed"
    assert "repo-proof test-repo" in source.read_text(), "the source was written"
    assert not paths["legacy"].exists(), "the legacy one-line source was retired"

    second = deb822_runner(ROLE, POP_FACTS, region, extra=extra)
    assert second.returncode == 0, second.stdout + second.stderr
    assert "changed=0" in second.stdout, second.stdout


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
def test_a_rotated_key_redearmours_on_the_next_run(
    tmp_path, deb822_runner, deb822_swap
):
    # The rotation contract (roborev finding 2165/1): the fetch runs every
    # add-half pass precisely because a docker-shaped key URL is static —
    # the served content is the only rotation signal. Run one provisions
    # key A; a second run whose fetch serves key B must re-dearmour, so the
    # keyring ends up holding B and the stale .gpg.tmp never survives.
    extra = _repoint_paths(dict(CALLER), tmp_path)
    paths = _expected_paths(tmp_path)
    source = tmp_path / SOURCE_NAME
    tasks = _tasks(ROLE / "tasks" / "main.yaml")

    def build(content: str) -> list[dict]:
        region = deb822_swap(
            _add_half(tasks),
            "download the armoured signing key",
            "ansible.builtin.get_url",
            "ansible.builtin.copy",
            {"content": content, "dest": str(paths["asc"]), "mode": "0644"},
        )
        region = deb822_swap(
            region,
            "dearmour the signing key",
            "ansible.builtin.command",
            "ansible.builtin.command",
            {"cmd": f"cp {paths['asc']} {paths['keyring']}.tmp"},
        )
        return deb822_swap(
            region,
            "add the managed deb822 source",
            "ansible.builtin.deb822_repository",
            "ansible.builtin.copy",
            {"content": "repo-proof", "dest": str(source)},
        )

    first = deb822_runner(ROLE, POP_FACTS, build("KEY-A"), extra=extra)
    assert first.returncode == 0, first.stdout + first.stderr
    assert paths["keyring"].read_text() == "KEY-A"

    second = deb822_runner(ROLE, POP_FACTS, build("KEY-B"), extra=extra)
    output = second.stdout + second.stderr
    assert second.returncode == 0, output
    assert paths["asc"].read_text() == "KEY-B", "the rotated download landed"
    assert paths["keyring"].read_text() == "KEY-B", (
        "the rotation must re-dearmour the keyring, not pin the first key"
    )


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
@pytest.mark.parametrize(
    "seed",
    ["keyring", "asc", "none"],
    ids=[
        "outage-tolerated-with-a-local-keyring",
        "outage-recovers-from-a-cached-asc",
        "outage-fatal-with-no-local-key",
    ],
)
def test_a_failed_fetch_is_tolerated_only_with_a_local_key(
    tmp_path, seed, deb822_runner, deb822_swap
):
    # The outage contract (roborev job 1743, sharpened by finding 2165/1):
    # a converged host keeps provisioning on its valid local keyring; a
    # host with a cached .asc but no keyring still provisions — the fetch
    # fails, the dearmour guard fires on the absent keyring, and the cached
    # key dearmours (the branch a regression dropping deb822_repo_asc_present
    # from the outage guard would silently break, roborev finding 2181/4);
    # a host with neither fails loud with the cause and the remedy named,
    # before any package install can fail far from the cause.
    extra = _repoint_paths(dict(CALLER), tmp_path)
    paths = _expected_paths(tmp_path)
    if seed == "keyring":
        paths["keyring"].write_text("LOCAL-KEY")
    elif seed == "asc":
        paths["asc"].write_text("CACHED-KEY")
    tasks = _tasks(ROLE / "tasks" / "main.yaml")
    end = next(
        i
        for i, t in enumerate(tasks)
        if "add the managed deb822 source" in str(t.get("name", ""))
    )
    region = deb822_swap(
        tasks[:end],
        "download the armoured signing key",
        "ansible.builtin.get_url",
        "ansible.builtin.command",
        {"cmd": "exit 1"},  # the key server is down
    )
    # The dearmour runs for real in the cached-asc case; doubled so the
    # fake key material dearmours (the other two cases never reach it).
    region = deb822_swap(
        region,
        "dearmour the signing key",
        "ansible.builtin.command",
        "ansible.builtin.command",
        {"cmd": f"cp {paths['asc']} {paths['keyring']}.tmp"},
    )
    result = deb822_runner(ROLE, POP_FACTS, region, extra=extra)
    output = result.stdout + result.stderr
    if seed == "none":
        assert result.returncode != 0, output
        assert "key server may be down" in output, output
    else:
        assert result.returncode == 0, output
        if seed == "keyring":
            assert paths["keyring"].read_text() == "LOCAL-KEY", (
                "the outage must not disturb the working keyring"
            )
        else:
            assert paths["keyring"].read_text() == "CACHED-KEY", (
                "the cached armoured key must dearmour during the outage"
            )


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
    preflights = tasks[:4]
    for preflight in preflights:
        assert "fail with the fix if" in preflight["name"], preflight["name"]
    extra = {**CALLER, "deb822_repo_distributions": distributions}
    result = deb822_runner(ROLE, facts, [*preflights, marker], extra=extra)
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
    ("extra_overrides", "phrase"),
    [
        ({"deb822_repo_distributions": []}, "positive"),
        ({"deb822_repo_state": _MISSING}, "'present' or 'absent'"),
        ({"deb822_repo_name": ""}, "deb822_repo_name is required"),
        (
            {"deb822_repo_uris": None},
            "deb822_repo_uris, deb822_repo_suites",
        ),
    ],
    ids=[
        "empty-allow-list-fails-loud",
        "missing-state-fails-loud",
        "missing-name-fails-loud",
        "missing-uri-fails-loud",
    ],
)
def test_caller_preflights_fail_loud(tmp_path, extra_overrides, phrase, deb822_runner):
    # The preflights are caller-contract checks: a wrong or missing state
    # would skip every task silently; an empty allow-list would decline
    # everywhere while looking converged; a missing name or add-half var
    # would strand a seeded legacy source (its removal runs before the
    # deb822 task). All fail with the fix named, on any host, before a
    # state-changing task can run.
    tasks = _tasks(ROLE / "tasks" / "main.yaml")
    preflights = tasks[:4]
    # _MISSING deletes the key rather than setting it — {**CALLER, **overrides}
    # would keep CALLER's value for any key the override omits, and the
    # missing-state case exists to exercise the is-not-defined branch.
    extra = {
        k: v for k, v in {**CALLER, **extra_overrides}.items() if v is not _MISSING
    }
    result = deb822_runner(ROLE, POP_FACTS, preflights, extra=extra)
    output = result.stdout + result.stderr
    assert result.returncode != 0, output
    assert phrase in output, output


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
def test_an_underspecified_add_preserves_the_legacy_source(
    tmp_path, deb822_runner, deb822_swap
):
    # The regression the add-half preflight exists for (roborev finding
    # 2165/3): with a URI missing, the old shape sailed through key
    # handling and retired the legacy one-line source before failing at the
    # deb822 task — the host left with its legacy source removed and no
    # managed replacement. The preflight fires first and the legacy file is
    # untouched.
    extra = _repoint_paths(dict(CALLER), tmp_path)
    del extra["deb822_repo_uris"]
    paths = _expected_paths(tmp_path)
    paths["legacy"].write_text("deb https://example.com/old . /\n")
    tasks = _tasks(ROLE / "tasks" / "main.yaml")
    region = _add_half(tasks)
    # The fetch is doubled so the regression never touches the network: the
    # preflight must fire before this task would run at all.
    region = deb822_swap(
        region,
        "download the armoured signing key",
        "ansible.builtin.get_url",
        "ansible.builtin.copy",
        {
            "content": "ARMORED-KEY-BODY",
            "dest": str(paths["asc"]),
            "mode": "0644",
        },
    )
    result = deb822_runner(ROLE, POP_FACTS, region, extra=extra)
    output = result.stdout + result.stderr
    assert result.returncode != 0, output
    assert "deb822_repo_uris" in output, output
    assert paths["legacy"].exists(), (
        "the legacy source must be preserved when the caller under-specifies"
    )


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
def test_a_pre_provenance_keyring_migrates_once_then_converges(
    tmp_path, deb822_runner, deb822_swap
):
    # The migration path (roborev finding 2195/2): a host with a keyring
    # and a cached .asc but no recorded provenance — the state every
    # pre-migration docker host is in. The missing provenance alone must
    # trigger one dearmour (establishing the record), and the following
    # unchanged run must do nothing at all.
    extra = _repoint_paths(dict(CALLER), tmp_path)
    paths = _expected_paths(tmp_path)
    paths["asc"].write_text("CACHED-KEY")
    paths["keyring"].write_text("HAND-WRITTEN-KEY")  # no .src-checksum beside it
    pathlib.Path(extra["deb822_repo_gpg_bin"]).write_text("#!/bin/sh\n")
    source = tmp_path / SOURCE_NAME
    tasks = _tasks(ROLE / "tasks" / "main.yaml")
    end = next(
        i
        for i, t in enumerate(tasks)
        if "add the managed deb822 source" in str(t.get("name", ""))
    )
    region = deb822_swap(
        tasks[:end],
        "download the armoured signing key",
        "ansible.builtin.get_url",
        "ansible.builtin.command",  # unchanged: the bytes are already local
        {"cmd": "true", "changed_when": False},
    )
    region = deb822_swap(
        region,
        "dearmour the signing key",
        "ansible.builtin.command",
        "ansible.builtin.command",
        {"cmd": f"cp {paths['asc']} {paths['keyring']}.tmp"},
    )
    import hashlib

    first = deb822_runner(ROLE, POP_FACTS, region, extra=extra)
    output = first.stdout + first.stderr
    assert first.returncode == 0, output
    assert paths["keyring"].read_text() == "CACHED-KEY", (
        "the missing provenance must trigger the one-time migration dearmour"
    )
    provenance = pathlib.Path(str(paths["keyring"]) + ".src-checksum")
    assert provenance.read_text().strip() == hashlib.sha1(b"CACHED-KEY").hexdigest()

    second = deb822_runner(ROLE, POP_FACTS, region, extra=extra)
    assert second.returncode == 0, second.stdout + second.stderr
    assert "changed=0" in second.stdout, second.stdout


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
def test_an_interrupted_rotation_installs_on_the_unchanged_rerun(
    tmp_path, deb822_runner, deb822_swap
):
    # The interrupted-rotation regression at its worst window (roborev
    # finding 2188/1): the rotated download COMPLETED and the run died
    # before anything else — the host holds rotated key B in the .asc,
    # stale keyring A, and provenance naming A's source. The rotation
    # signal must come from the content difference alone: the rerun's
    # fetch is unchanged, so no marker or fetch change may be required.
    extra = _repoint_paths(dict(CALLER), tmp_path)
    paths = _expected_paths(tmp_path)
    paths["asc"].write_text("KEY-B")  # the rotated download landed
    paths["keyring"].write_text("KEY-A")  # the stale keyring
    provenance = pathlib.Path(str(paths["keyring"]) + ".src-checksum")
    provenance.write_text("checksum-of-the-old-asc\n")
    pathlib.Path(extra["deb822_repo_gpg_bin"]).write_text("#!/bin/sh\n")
    source = tmp_path / SOURCE_NAME
    tasks = _tasks(ROLE / "tasks" / "main.yaml")
    end = next(
        i
        for i, t in enumerate(tasks)
        if "add the managed deb822 source" in str(t.get("name", ""))
    )
    region = deb822_swap(
        tasks[:end],
        "download the armoured signing key",
        "ansible.builtin.get_url",
        "ansible.builtin.command",  # unchanged: the bytes are already local
        {"cmd": "true", "changed_when": False},
    )
    region = deb822_swap(
        region,
        "dearmour the signing key",
        "ansible.builtin.command",
        "ansible.builtin.command",
        {"cmd": f"cp {paths['asc']} {paths['keyring']}.tmp"},
    )
    result = deb822_runner(ROLE, POP_FACTS, region, extra=extra)
    output = result.stdout + result.stderr
    assert result.returncode == 0, output
    assert paths["keyring"].read_text() == "KEY-B", (
        "the rerun must install the rotated key from the content difference alone"
    )
    import hashlib

    assert provenance.read_text().strip() == hashlib.sha1(b"KEY-B").hexdigest(), (
        "the provenance must name the asc that produced the installed keyring"
    )


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
def test_the_gpg_stop_keeps_the_rotation_pending(tmp_path, deb822_runner, deb822_swap):
    # The supported stop inside the same window: run 1 fetches the rotated
    # key and dies at the gpg-missing preflight with keyring A installed;
    # the provenance still names A's source. Run 2 (gpg installed, fetch
    # unchanged) must install B — the same content-difference signal, seen
    # through a real run boundary.
    extra = _repoint_paths(dict(CALLER), tmp_path)
    paths = _expected_paths(tmp_path)
    paths["keyring"].write_text("KEY-A")
    provenance = pathlib.Path(str(paths["keyring"]) + ".src-checksum")
    provenance.write_text("checksum-of-the-old-asc\n")
    pathlib.Path(extra["deb822_repo_gpg_bin"]).unlink()  # gpg missing on run 1
    source = tmp_path / SOURCE_NAME
    tasks = _tasks(ROLE / "tasks" / "main.yaml")
    end = next(
        i
        for i, t in enumerate(tasks)
        if "add the managed deb822 source" in str(t.get("name", ""))
    )

    def fetch_double(content: str) -> list[dict]:
        region = deb822_swap(
            tasks[:end],
            "download the armoured signing key",
            "ansible.builtin.get_url",
            "ansible.builtin.copy",
            {"content": content, "dest": str(paths["asc"]), "mode": "0644"},
        )
        return deb822_swap(
            region,
            "dearmour the signing key",
            "ansible.builtin.command",
            "ansible.builtin.command",
            {"cmd": f"cp {paths['asc']} {paths['keyring']}.tmp"},
        )

    first = deb822_runner(ROLE, POP_FACTS, fetch_double("KEY-B"), extra=extra)
    output = first.stdout + first.stderr
    assert first.returncode != 0, output
    assert "needs gpg" in output, output
    assert paths["keyring"].read_text() == "KEY-A", (
        "the failed run must not have touched the working keyring"
    )
    assert provenance.read_text().strip() == "checksum-of-the-old-asc"

    # Run 2: gpg is installed and the fetch is unchanged — the swapped fetch
    # reports changed=false the way get_url does for identical content.
    pathlib.Path(extra["deb822_repo_gpg_bin"]).write_text("#!/bin/sh\n")
    region = fetch_double("KEY-B")
    download = next(
        t
        for t in region
        if "download the armoured signing key" in str(t.get("name", ""))
    )
    download.pop("ansible.builtin.copy", None)
    download["ansible.builtin.command"] = {"cmd": "true"}
    download["changed_when"] = False
    second = deb822_runner(ROLE, POP_FACTS, region, extra=extra)
    output = second.stdout + second.stderr
    assert second.returncode == 0, output
    assert paths["keyring"].read_text() == "KEY-B", (
        "the rerun must install the rotated key, not keep the stale one"
    )
    import hashlib

    assert provenance.read_text().strip() == hashlib.sha1(b"KEY-B").hexdigest()


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
def test_a_trailing_newline_name_is_rejected(tmp_path, deb822_runner):
    # The preflight's contract is the absolute-match ^[a-z0-9-]+\Z: Python's
    # regex $ also matches immediately before a final newline, so a YAML
    # block scalar ("deb822_repo_name: |") would smuggle "docker\n" past a
    # $-anchored guard — the module's legacy-slug branch could then select
    # a file the teardown does not derive (roborev finding 2181/1). The
    # \\Z anchor rejects it; ordinary names still pass (the slug tests
    # cover that direction).
    extra = _repoint_paths({**CALLER, "deb822_repo_name": "docker\n"}, tmp_path)
    paths = _expected_paths(tmp_path)
    paths["legacy"].write_text("deb https://example.com/old . /\n")
    region = _tasks(ROLE / "tasks" / "main.yaml")[:4]
    result = deb822_runner(ROLE, POP_FACTS, region, extra=extra)
    output = result.stdout + result.stderr
    assert result.returncode != 0, output
    assert "must be a slug" in output, output
    assert paths["legacy"].exists(), "the rejection must land before any state change"


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
def test_a_non_slug_name_is_rejected_before_any_state_change(
    tmp_path, deb822_runner, deb822_swap
):
    # The slug contract (roborev finding 2175/1, module source probed): the
    # pinned deb822_repository writes <name.replace(' ', '-')>.sources when
    # no legacy file exists and reuses a legacy-normalized slug when one
    # does — a spaced name would make the add and the teardown disagree
    # (removal deleting the keyring while the module's source file lives
    # on). The name preflight rejects anything outside ^[a-z0-9-]+$ BEFORE
    # any state change, so the seeded legacy source survives.
    extra = _repoint_paths({**CALLER, "deb822_repo_name": "Test Repo"}, tmp_path)
    paths = _expected_paths(tmp_path)
    paths["legacy"].write_text("deb https://example.com/old . /\n")
    tasks = _tasks(ROLE / "tasks" / "main.yaml")
    region = _add_half(tasks)
    region = deb822_swap(
        region,
        "download the armoured signing key",
        "ansible.builtin.get_url",
        "ansible.builtin.copy",
        {
            "content": "ARMORED-KEY-BODY",
            "dest": str(paths["asc"]),
            "mode": "0644",
        },
    )
    region = deb822_swap(
        region,
        "add the managed deb822 source",
        "ansible.builtin.deb822_repository",
        "ansible.builtin.copy",
        {"content": "repo-proof", "dest": str(tmp_path / SOURCE_NAME)},
    )
    result = deb822_runner(ROLE, POP_FACTS, region, extra=extra)
    output = result.stdout + result.stderr
    assert result.returncode != 0, output
    assert "must be a slug" in output, output
    assert paths["legacy"].exists(), (
        "the rejection must land before the legacy source is touched"
    )
    assert not (tmp_path / SOURCE_NAME).exists(), (
        "the managed source must not be written for a rejected name"
    )


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
def test_removal_completes_both_halves_offline(tmp_path, deb822_runner, deb822_swap):
    # AC#3, executed: the absent half removes the managed source, every
    # legacy one-line source, the keyring, the armoured download, and the
    # dearmour's .tmp residue — the residue the hand-written docker block
    # never swept. No deb822 module anywhere in the half (asserted
    # statically below), so a library-less or offline host can always tear
    # its own repo down. A second run is a clean no-op. The managed
    # source's path is derived inside the task from the name, so this one
    # literal is re-pointed for hermeticity (the expression is pinned
    # statically in test_derived_paths_follow_the_callers_name).
    absent = {**CALLER, "deb822_repo_state": "absent"}
    extra = _repoint_paths(absent, tmp_path)
    paths = _expected_paths(tmp_path)
    source = tmp_path / SOURCE_NAME
    seeds = [
        str(source),
        str(paths["legacy"]),
        str(paths["keyring"]),
        str(paths["asc"]),
        str(paths["keyring"]) + ".tmp",
        str(paths["keyring"]) + ".src-checksum",
    ]
    for seed in seeds:
        pathlib.Path(seed).write_text("seeded\n")
    region = deb822_swap(
        _remove_half(_tasks(ROLE / "tasks" / "main.yaml")),
        "drop the managed source file",
        "ansible.builtin.file",
        "ansible.builtin.file",
        {"path": str(source), "state": "absent"},
    )
    assert not any("deb822_repository" in t for t in region), (
        "teardown must not need the deb822 module (offline removal)"
    )

    result = deb822_runner(ROLE, POP_FACTS, region, extra=extra)
    output = result.stdout + result.stderr
    assert result.returncode == 0, output
    for seed in seeds:
        assert not pathlib.Path(seed).exists(), f"{seed} must be removed"
    second = deb822_runner(ROLE, POP_FACTS, region, extra=extra)
    assert second.returncode == 0, second.stdout + second.stderr
    assert "changed=0" in second.stdout, second.stdout


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
def test_no_dearmor_shape_runs_without_gpg(tmp_path, deb822_runner, deb822_swap):
    # The mise shape: the keyring IS the armoured download (content and
    # extension consistent — apt 1.4+ reads armoured .asc keyrings), so
    # deb822_repo_dearmor: false skips every gpg task. The gpg binary is
    # deliberately absent here and the run still succeeds: the dearmour
    # gate relents in that direction too. The keyring ends up at the .asc
    # path and no .tmp is ever created.
    extra = _repoint_paths(dict(CALLER), tmp_path)
    paths = _expected_paths(tmp_path)
    extra["deb822_repo_dearmor"] = False
    pathlib.Path(extra["deb822_repo_gpg_bin"]).unlink()  # no gpg on this host
    source = tmp_path / SOURCE_NAME
    tasks = _tasks(ROLE / "tasks" / "main.yaml")
    region = deb822_swap(
        _add_half(tasks),
        "download the armoured signing key",
        "ansible.builtin.get_url",
        "ansible.builtin.copy",
        {
            "content": "ARMORED-KEY-BODY",
            "dest": str(paths["asc"]),
            "mode": "0644",
        },
    )
    region = deb822_swap(
        region,
        "add the managed deb822 source",
        "ansible.builtin.deb822_repository",
        "ansible.builtin.copy",
        {"content": "repo-proof {{ deb822_repo_name }}", "dest": str(source)},
    )
    result = deb822_runner(ROLE, POP_FACTS, region, extra=extra)
    output = result.stdout + result.stderr
    assert result.returncode == 0, output
    assert paths["asc"].read_text() == "ARMORED-KEY-BODY"
    # Without dearmour the keyring IS the armoured download: the derived
    # path resolves to the .asc (the defaults' content-extension invariant),
    # so no binary .gpg and no .tmp may exist.
    assert not paths["keyring"].exists(), (
        "with dearmor false the binary .gpg must never be created"
    )
    assert "repo-proof test-repo" in source.read_text()
    assert not pathlib.Path(str(paths["keyring"]) + ".tmp").exists()


@pytest.mark.skipif(
    shutil.which("ansible-playbook") is None, reason="ansible-playbook not on PATH"
)
def test_overriding_the_keyrings_dir_relocates_the_key_artifacts(
    tmp_path, deb822_runner, deb822_swap
):
    # The base-dir override must move the KEYS, not just create a directory
    # elsewhere (roborev finding 2165/6): the derived keyring and .asc paths
    # are built from deb822_repo_keyrings_dir, so overriding only that var
    # lands both artifacts beneath it.
    extra = _repoint_paths(dict(CALLER), tmp_path)
    paths = _expected_paths(tmp_path)
    source = tmp_path / SOURCE_NAME
    tasks = _tasks(ROLE / "tasks" / "main.yaml")
    region = deb822_swap(
        _add_half(tasks),
        "download the armoured signing key",
        "ansible.builtin.get_url",
        "ansible.builtin.copy",
        {
            "content": "ARMORED-KEY-BODY",
            "dest": str(paths["asc"]),
            "mode": "0644",
        },
    )
    region = deb822_swap(
        region,
        "dearmour the signing key",
        "ansible.builtin.command",
        "ansible.builtin.command",
        {"cmd": f"cp {paths['asc']} {paths['keyring']}.tmp"},
    )
    region = deb822_swap(
        region,
        "add the managed deb822 source",
        "ansible.builtin.deb822_repository",
        "ansible.builtin.copy",
        {"content": "repo-proof", "dest": str(source)},
    )
    result = deb822_runner(ROLE, POP_FACTS, region, extra=extra)
    output = result.stdout + result.stderr
    assert result.returncode == 0, output
    keyrings = pathlib.Path(extra["deb822_repo_keyrings_dir"])
    assert (keyrings / "test-repo.gpg").exists(), (
        "the keyring must be created beneath the overridden keyrings dir"
    )
    assert (keyrings / "test-repo.asc").exists(), (
        "the armoured download must land beneath the overridden keyrings dir"
    )
    assert not pathlib.Path("/etc/apt/keyrings/test-repo.gpg").exists()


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
    assert args["name"] == "{{ deb822_repo_name }}", deb["name"]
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
    # The defaults derive the key artifacts from exactly two caller vars
    # (the keyrings dir and the name), so a migration never renames files on
    # hosts that already have them and one override relocates everything.
    # The keyring extension follows the content: .gpg with dearmour, .asc
    # without — the invariant the docker NO_PUBKEY lesson bought. The
    # managed source has NO override: the module derives it from the name,
    # and the remove task's inline expression must match.
    defaults = (ROLE / "defaults" / "main.yaml").read_text()
    assert "deb822_repo_source" not in defaults, (
        "a source-path override can only be honored by the teardown half — "
        "the module has no filename parameter (roborev finding 2165/4)"
    )
    assert "{{ deb822_repo_keyrings_dir }}/{{ deb822_repo_name }}" in defaults
    # The derivation is a folded scalar, so the expression lives on the
    # line AFTER the key — search the whole text.
    assert "'.gpg' if (deb822_repo_dearmor | bool) else '.asc'" in defaults
    # The derivation holds only for slug names — the module slug-transforms
    # anything else (roborev finding 2175/1) — so the preflight's regex is
    # part of the path contract.
    tasks_text = (ROLE / "tasks" / "main.yaml").read_text()
    assert "a-z0-9" in tasks_text
    assert '"/etc/apt/sources.list.d/{{ deb822_repo_name }}.sources"' in tasks_text
