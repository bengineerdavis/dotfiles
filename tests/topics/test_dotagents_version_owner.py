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
    """A bootstrap npx call may exist, but only at the pinned version.

    Shares `_spec_violations` with the discovery scan — one parser, so the
    quote handling proven there holds here too (roborev review 1331,
    finding 4).
    """
    pin = _pin()
    problems: list[str] = []
    for surface in VERSION_CALLING_SURFACES:
        for lineno, line in enumerate(surface.read_text().splitlines(), start=1):
            if line.strip().startswith(("#", "//")):
                continue
            problems.extend(
                _spec_violations(
                    _strip_trailing_comment(line),
                    f"{surface.relative_to(REPO)}:{lineno}",
                    pin,
                    versionless_npm_is_pin_key=surface == MISE_CONFIG,
                )
            )
    assert not problems, "\n".join(problems)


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
_SCAN_SUFFIXES = {".sh", ".py", ".toml", ".yaml", ".yml", ".zsh", ".bash", ".tmpl"}
# The version capture stops at quotes, whitespace, and shell metacharacters:
# a quoted invocation (`npx -y "@sentry/dotagents@3.4.0" --user init`) must
# read as the exact pin, not as `3.4.0"` (roborev review 1281). The lookahead
# keeps sibling packages (`@sentry/dotagents-lib`) out of the match; a
# versionless `npm:` spelling is the mise pin key only in MISE_CONFIG — a
# versionless `mise use npm:@sentry/dotagents` requests latest (review 1331).
_SPEC = re.compile(r"(npm:)?@sentry/dotagents(?![\w.-])(?:@([\w.+-]+))?")


def _is_excluded(relative_parts) -> bool:
    """Exclusions judge paths *inside* the repo. Judging absolute parts would
    silence the whole scan on a checkout whose ancestors contain e.g. `docs`
    (roborev review 1331, finding 3).
    """
    return bool(set(relative_parts) & _SKIP_PARTS)


def _strip_trailing_comment(line: str) -> str:
    """The code part of a line: everything before the first unquoted `#`.

    Quote-aware so `#` inside a quoted command survives. Bash's unquoted
    `${x#y}` can hide behind this and under-scan; that corner costs less than
    a language-perfect parser, and the common case — a trailing comment
    citing history beside live code — is the one that matters (review 1331,
    finding 6).
    """
    in_single = in_double = False
    for index, char in enumerate(line):
        if char == "'" and not in_double:
            in_single = not in_single
        elif char == '"' and not in_single:
            in_double = not in_double
        elif char == "#" and not in_single and not in_double:
            return line[:index]
    return line


def _spec_violations(
    line: str, where: str, pin: str, *, versionless_npm_is_pin_key: bool = False
) -> list[str]:
    """The unpinned-spec problems one line carries, each with its fix.

    `versionless_npm_is_pin_key` marks MISE_CONFIG, where a versionless
    `npm:` spelling *is* the pin declaration; anywhere else it selects the
    registry's default dist-tag and fails.
    """
    problems: list[str] = []
    for match in _SPEC.finditer(line):
        if match.group(1):  # `npm:` — the mise backend spelling
            version = match.group(2)
            if version is None:
                if not versionless_npm_is_pin_key:
                    problems.append(
                        f"{where} uses npm:@sentry/dotagents with no version "
                        "— that requests the registry default, not the pin "
                        f"({pin}); name the pin's version or the pinned "
                        "binary (DOT-486)"
                    )
            elif version != pin:
                problems.append(
                    f"{where} installs @sentry/dotagents@"
                    f"{version} through mise — only the pin ({pin}) may be "
                    "invoked (DOT-486)"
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
            if _is_excluded(path.relative_to(REPO).parts):
                continue
            if path.suffix == ".md" or path.name.startswith("CHANGELOG"):
                continue  # prose and changelogs name the package; they run nothing
            if path.suffix in _SCAN_SUFFIXES or path.name.startswith("executable_"):
                yield path


def test_no_surface_picks_an_unpinned_package_spec() -> None:
    """Every `@sentry/dotagents` spelling in an executable file is either the
    mise pin declaration (`npm:`-prefixed, in the mise config only) or carries
    the exact pin.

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
                _spec_violations(
                    _strip_trailing_comment(line),
                    f"{path.relative_to(REPO)}:{lineno}",
                    pin,
                    versionless_npm_is_pin_key=path == MISE_CONFIG,
                )
            )
    assert not problems, "\n".join(problems)


def test_sourced_and_templated_files_are_scanned() -> None:
    """Discovery covers more than the executable_ convention: sourced shell
    (claude.zsh), templates, and bash live in the same trees, and a caller
    there is as live as any other (roborev review 1331, finding 2).
    """
    scanned = {str(p) for p in _scanned_files()}
    assert any(p.endswith(".zsh") for p in scanned), (
        "sourced shell files are not scanned — a caller can hide in claude.zsh"
    )
    assert any(p.endswith(".tmpl") for p in scanned), (
        "chezmoi templates are not scanned"
    )


def test_exclusions_judge_repo_relative_parts() -> None:
    """A checkout under an ancestor named docs/tests still scans its callers.

    Only directories *inside* the repo may exclude (roborev review 1331,
    finding 3).
    """
    assert _is_excluded(("tests", "topics", "x.py")), "tests/ must be excluded"
    assert _is_excluded(("docs", "x.sh")), "docs/ must be excluded"
    assert not _is_excluded(("home", "bin", "executable_x")), (
        "a caller under home/ must still be scanned"
    )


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


def test_versionless_npm_spelling_is_the_pin_key_only_in_mise_config() -> None:
    """`mise use -g npm:@sentry/dotagents` with no version requests latest —
    mise's own help says so — so a versionless `npm:` spelling is the pin
    declaration only inside the mise config (roborev review 1331, finding 1).
    """
    pin = _pin()
    assert (
        _spec_violations(
            '"npm:@sentry/dotagents" = "3.4.0"',
            "mise-config:73",
            pin,
            versionless_npm_is_pin_key=True,
        )
        == []
    ), "the pin declaration line must pass in the mise config"
    assert _spec_violations("mise use -g npm:@sentry/dotagents", "caller:1", pin), (
        "a versionless mise use must fail"
    )
    assert _spec_violations('"npm:@sentry/dotagents" = "3.4.0"', "other-file:1", pin), (
        "the pin-key shape outside the mise config must fail"
    )


def test_sibling_packages_are_not_matched() -> None:
    """`@sentry/dotagents-lib` is a different package: no boundary meant the
    scan reported it as a versionless dotagents spec (review 1331, finding 5).
    """
    pin = _pin()
    assert _spec_violations('PACKAGE = "@sentry/dotagents-lib"', "t:1", pin) == [], (
        "a sibling package name must not match"
    )


def test_trailing_comment_is_not_an_invocation() -> None:
    """A comment beside live code cites history; only the code part is a
    command (roborev review 1331, finding 6).
    """
    pin = _pin()
    annotated = (
        '_INVENTORY_CMD_DEFAULT = "dotagents --user list --json"  '
        "# replaces npx @sentry/dotagents@latest"
    )
    assert _spec_violations(_strip_trailing_comment(annotated), "t:1", pin) == []
    assert _spec_violations(annotated, "t:1", pin), (
        "without comment stripping the same line must be flagged"
    )
    assert _spec_violations(
        "npx -y @sentry/dotagents --user list # why this exists", "t:1", pin
    ), "a real invocation with a trailing comment must still fail"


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
