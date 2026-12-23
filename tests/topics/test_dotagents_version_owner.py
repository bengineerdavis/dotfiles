"""One dotagents version owns the state: the pin, and only the pin, picks it.

The mise pin owns the installed dotagents. Task surfaces — the approved-sources
guard, the mise tasks, and update.sh's pre-flight — must run that pinned binary
through the mise shims, never an unversioned `@latest`, because an inventory or
sync driven by a different version than the one that installed the state is an
audit judging a different world (measured 2026-12-09: the topic installed
3.4.0 while the guard audited through @latest with 3.5.0 published).

DOT-486 extended this from three hardcoded files to a scan: any executable
file under the payload, tools/, or scripts/ that spells the package spec
`@sentry/dotagents` must either be the mise pin declaration (`npm:`-prefixed)
or pin the exact mise version — an unversioned spelling selects the registry's
default dist-tag, which is @latest by another name. Comments, changelogs, and
markdown prose name the package without running it and are not scanned, the
same command-not-word split the stderr caller guard drew (237d7be85).

Run:
    uv run --frozen pytest tests/topics/test_dotagents_version_owner.py -q
"""

from __future__ import annotations

import pathlib
import re

import tomllib

from payload_seam import PAYLOAD_ROOT  # pyrefly: ignore [missing-import]

REPO = PAYLOAD_ROOT.parent
MISE_CONFIG = PAYLOAD_ROOT / "dotfiles" / "apps" / "mise" / "files" / "config.toml"
GUARD_DEFAULTS = (
    PAYLOAD_ROOT / "dotfiles" / "roles" / "guards" / "defaults" / "main.yaml"
)
UPDATE_SH = PAYLOAD_ROOT / "dotfiles" / "executable_update.sh"

# Surfaces that run dotagents as part of provisioning. Each must invoke the
# pinned binary by name; none may pick a version of its own.
VERSION_CALLING_SURFACES = (MISE_CONFIG, GUARD_DEFAULTS, UPDATE_SH)


def _pin() -> str:
    config = tomllib.loads(MISE_CONFIG.read_text())
    pin = config["tools"]["npm:@sentry/dotagents"]
    assert isinstance(pin, str), (
        f"mise pin for @sentry/dotagents is not a string: {pin!r}"
    )
    return pin


def test_pin_is_declared() -> None:
    """The pin exists and is a concrete version, not latest."""
    assert re.fullmatch(r"\d+\.\d+\.\d+", _pin()), (
        "the dotagents pin must be a concrete semver — 'latest' cannot own a version"
    )


def test_surfaces_do_not_pick_a_version() -> None:
    """No provisioning surface invokes dotagents with a version of its own."""
    for surface in VERSION_CALLING_SURFACES:
        for lineno, line in enumerate(surface.read_text().splitlines(), start=1):
            stripped = line.strip()
            if stripped.startswith("#") or stripped.startswith("//"):
                continue  # comments may cite the pin or history
            assert "@sentry/dotagents@latest" not in line, (
                f"{surface.relative_to(REPO)}:{lineno} invokes @latest — "
                "run the pinned binary by name; the pin owns the version (DOT-410)"
            )


def test_surfaces_call_the_pinned_binary() -> None:
    """Each surface still runs dotagents, by bare name, on the mise shims."""
    guard_cmd = _guard_list_cmd()
    assert guard_cmd.startswith("dotagents "), (
        f"guard_dotagents_list_cmd must run the pinned binary by name, "
        f"got: {guard_cmd!r}"
    )
    update_sh = UPDATE_SH.read_text()
    assert "dotagents --user list --json" in update_sh, (
        "update.sh's skill-trust pre-flight must run the pinned binary by name"
    )


def test_npx_fallback_if_any_uses_the_pin() -> None:
    """A bootstrap npx call may exist, but only at the pinned version."""
    pin = _pin()
    for surface in VERSION_CALLING_SURFACES:
        for lineno, line in enumerate(surface.read_text().splitlines(), start=1):
            if line.strip().startswith(("#", "//")):
                continue
            for match in re.finditer(r"@sentry/dotagents@(\S+)", line):
                assert match.group(1) == pin, (
                    f"{surface.relative_to(REPO)}:{lineno} calls "
                    f"@sentry/dotagents@{match.group(1)} — only the pin ({pin}) "
                    "may be invoked explicitly"
                )


def _guard_list_cmd() -> str:
    import yaml  # placed here: only this test needs the guard default parsed

    defaults = yaml.safe_load(GUARD_DEFAULTS.read_text())
    cmd = defaults["guard_dotagents_list_cmd"]
    assert isinstance(cmd, str)
    return cmd


# ── DOT-486: discovery, not a hardcoded list ─────────────────────────────────
# A caller list that only names known files cannot catch a newly discovered
# caller. The scan below walks every executable file in the trees where
# dotagents can be invoked and rules on each package-spec spelling it finds.

SCAN_TREES = (PAYLOAD_ROOT, REPO / "tools", REPO / "scripts")
_SKIP_PARTS = {"tests", "docs", "changelog.d", ".git", "node_modules"}
_SCAN_SUFFIXES = {".sh", ".py", ".toml", ".yaml", ".yml"}
# The version capture stops at quotes, whitespace, and shell metacharacters:
# a quoted invocation (`npx -y "@sentry/dotagents@3.4.0" --user init`) must
# read as the exact pin, not as `3.4.0"` (roborev review 1281).
_SPEC = re.compile(r"(npm:)?@sentry/dotagents(?:@([\w.+-]+))?")


def _spec_violations(line: str, where: str, pin: str) -> list[str]:
    """The unpinned-spec problems one line carries, each with its fix."""
    problems: list[str] = []
    for match in _SPEC.finditer(line):
        if match.group(1):  # `npm:` — the mise backend spelling
            if match.group(2) not in (None, pin):
                problems.append(
                    f"{where} installs @sentry/dotagents@"
                    f"{match.group(2)} through mise — only the pin "
                    f"({pin}) may be invoked (DOT-486)"
                )
        elif match.group(2) != pin:
            problems.append(
                f"{where} spells the package without the pin "
                f"({match.group(2) or 'no version at all'}) — run the "
                f"pinned binary by name, or npx at exactly {pin} "
                "(DOT-486)"
            )
    return problems


def _scanned_files():
    for tree in SCAN_TREES:
        if not tree.is_dir():
            continue
        for path in sorted(tree.rglob("*")):
            if not path.is_file():
                continue
            if set(path.parts) & _SKIP_PARTS:
                continue
            if path.suffix == ".md" or path.name.startswith("CHANGELOG"):
                continue  # prose and changelogs name the package; they run nothing
            if path.suffix in _SCAN_SUFFIXES or path.name.startswith("executable_"):
                yield path


def test_no_surface_picks_an_unpinned_package_spec() -> None:
    """Every `@sentry/dotagents` spelling in an executable file is either the
    mise pin declaration (`npm:`-prefixed) or carries the exact pin.

    An unversioned spelling selects the registry's default dist-tag and an
    explicit `@latest` follows it — both install a version the pin does not
    own, so both fail. Comments, changelogs, and markdown prose are not
    scanned: they name the package without running it.
    """
    pin = _pin()
    problems: list[str] = []
    for path in _scanned_files():
        for lineno, line in enumerate(
            path.read_text(errors="replace").splitlines(), start=1
        ):
            stripped = line.strip()
            if stripped.startswith("#") or stripped.startswith("//"):
                continue
            problems.extend(
                _spec_violations(line, f"{path.relative_to(REPO)}:{lineno}", pin)
            )
    assert not problems, "\n".join(problems)


def test_quoted_pinned_spec_is_accepted() -> None:
    """A package spec inside shell quoting still reads as its version.

    Quoting is command syntax, not part of the spec: `npx -y
    "@sentry/dotagents@3.4.0"` selects the pin exactly as the unquoted
    spelling does (roborev review 1281). Every quoting-mark-adjacent
    rejection case must keep failing.
    """
    pin = _pin()
    quoted = 'cmd: npx -y "@sentry/dotagents@3.4.0" --user init'.replace("3.4.0", pin)
    assert _spec_violations(quoted, "t:1", pin) == [], quoted

    single_quoted = f"cmd: npx -y '@sentry/dotagents@{pin}' --user list"
    assert _spec_violations(single_quoted, "t:1", pin) == [], single_quoted

    for line in (
        'cmd: npx -y "@sentry/dotagents@latest" --user init',
        "cmd: npx -y '@sentry/dotagents' --user init",
        'cmd: npx -y "@sentry/dotagents@9.9.9" --user init',
    ):
        assert _spec_violations(line, "t:1", pin), line


def test_skill_trust_default_inventory_mirrors_the_guard() -> None:
    """skill-trust's own inventory default and the guard's list command are
    one command. cli.py's comment promises the two stay in step; the promise
    is enforced here because a default that drifts re-splits the audit from
    the state it judges — the DOT-410 failure shape, one layer down.
    """
    cli = (REPO / "tools" / "skill-trust" / "skill_trust" / "cli.py").read_text()
    match = re.search(r'_INVENTORY_CMD_DEFAULT = "([^"]*)"', cli)
    assert match, "skill-trust no longer declares a default inventory command"
    assert match.group(1) == _guard_list_cmd(), (
        "skill-trust's default inventory command must mirror "
        f"guard_dotagents_list_cmd ({_guard_list_cmd()!r}), "
        f"got: {match.group(1)!r} (DOT-486)"
    )
