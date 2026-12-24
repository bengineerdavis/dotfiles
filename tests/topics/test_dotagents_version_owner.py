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
            assert (
                "@sentry/dotagents@latest"
                not in _strip_trailing_comment(line, _comment_family(surface, False)),
            ), (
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
        for lineno, code, versionless_npm_is_pin_key in _scan_file_lines(
            surface, False
        ):
            problems.extend(
                _spec_violations(
                    code,
                    f"{surface.relative_to(REPO)}:{lineno}",
                    pin,
                    versionless_npm_is_pin_key=versionless_npm_is_pin_key,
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
_SCAN_SUFFIXES = {
    ".sh",
    ".py",
    ".toml",
    ".yaml",
    ".yml",
    ".zsh",
    ".bash",
    ".tmpl",
    ".j2",
    ".json",
    ".jsonc",
}
_SCAN_NAME_PREFIXES = ("executable_", "dot_")
# The version capture stops at quotes, whitespace, and shell metacharacters:
# a quoted invocation (`npx -y "@sentry/dotagents@3.4.0" --user init`) must
# read as the exact pin, not as `3.4.0"` (roborev review 1281); a captured
# version loses sentence-final punctuation (review 1335, finding 4). The
# lookaheads keep sibling packages (`@sentry/dotagents-lib`) and dotted
# siblings out while still matching sentence-final punctuation, which is a
# versionless spec in a message (roborev review 1333, finding 4). A
# versionless `npm:` spelling is the pin declaration only as the `[tools]`
# key line — a `mise use` task in any other section, even the short-form
# `"npm:@sentry/dotagents" = "mise use …"` inside the same file, must still
# fail (reviews 1331/1333/1335, finding 1).
_SPEC = re.compile(r"(npm:)?@sentry/dotagents(?![\w-])(?!\.[\w-])(?:@([\w.+-]+))?")


def _strip_version_punctuation(version: str | None) -> str | None:
    """A captured version loses sentence-final periods: `@3.4.0.` in a
    message selects 3.4.0 exactly (review 1335, finding 4). Dotted
    continuations (3.4.0.1) keep their interior dots and stay flagged.
    """
    return version.rstrip(".") if version is not None else None


def _is_pin_declaration(code: str) -> bool:
    """Whether a line of code *declares* the mise pin: the `[tools]` key
    assignment whose value `_pin()` validates, in TOML basic-quoted,
    literal-quoted, or bare form (review 1335, finding 5). Task lines in the
    same file (`run = "mise use -g npm:@sentry/dotagents"`, or the short-form
    task `"npm:@sentry/dotagents" = "mise use …"`) are not declarations
    (reviews 1333/1335, finding 1).
    """
    stripped = code.strip()
    for key in (
        "npm:@sentry/dotagents",
        '"npm:@sentry/dotagents"',
        "'npm:@sentry/dotagents'",
    ):
        if stripped.startswith(key):
            return stripped[len(key) :].lstrip().startswith("=")
    return False


def _versionless_npm_exempt(
    code: str, section: str | None, is_mise_config: bool
) -> bool:
    """The scan's one exemption for a versionless `npm:` spelling: the actual
    pin key, in the `[tools]` section of the mise config. The section check
    is what separates the declaration from a short-form task of the same
    shape (`"npm:@sentry/dotagents" = "mise use …"` under `[tasks]`) — the
    key shape alone cannot (review 1335, finding 1).
    """
    return is_mise_config and section == "tools" and _is_pin_declaration(code)


def _is_excluded(relative_parts) -> bool:
    """Exclusions judge paths *inside* the repo. Judging absolute parts would
    silence the whole scan on a checkout whose ancestors contain e.g. `docs`
    (roborev review 1331, finding 3).
    """
    return bool(set(relative_parts) & _SKIP_PARTS)


def _strip_trailing_comment(line: str, family: str) -> str:
    r"""The code part of a line, per the file's language family.

    - shell (.sh/.zsh/.bash/executable_/shebang): `#` outside quotes is a
      comment; backslash escapes the next character outside single quotes.
    - python (.py): backslash escapes inside BOTH quote types — a Python
      `\'` must not close its quote the way bash's literal-backslash rule
      would (review 1335, finding 2).
    - toml/yaml/json and unknown families: `#` outside quotes, no escapes
      (TOML literal strings carry backslashes literally; JSON has no
      comments, so nothing is stripped there in practice).

    Bash's unquoted `${x#y}` still under-scans; that corner costs less than
    a language-perfect parser (review 1331, finding 6).
    """
    escapes_active = family in ("shell", "python")
    in_single = in_double = False
    index = 0
    while index < len(line):
        char = line[index]
        if (
            char == "\\"
            and escapes_active
            and not (in_single and family != "python")
            and index + 1 < len(line)
        ):
            index += 2  # the next character is escaped, not a delimiter
            continue
        if char == "'" and not in_double:
            in_single = not in_single
        elif char == '"' and not in_single:
            in_double = not in_double
        elif char == "#" and not in_single and not in_double:
            return line[:index]
        index += 1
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
        version = _strip_version_punctuation(match.group(2))
        if match.group(1):  # `npm:` — the mise backend spelling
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
        elif version != pin:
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
            if path.suffix in _SCAN_SUFFIXES or path.name.startswith(
                _SCAN_NAME_PREFIXES
            ):
                yield path, False
                continue
            # Extensionless executables carry a shebang; without it the only
            # extensionless files scanned are the chezmoi-named ones above.
            head = path.open("rb").read(2)
            if head == b"#!":
                yield path, True


_TOML_SECTION = re.compile(r"^\s*\[+([^\]]+)\]+")
_COMMENT_FAMILY = {
    ".py": "python",
    ".sh": "shell",
    ".zsh": "shell",
    ".bash": "shell",
}


def _comment_family(path: pathlib.Path, is_shebang: bool) -> str:
    """Which comment rules govern a file: bash rules for shell suffixes and
    for shebang scripts whose suffix names no language; Python rules for
    .py; the plain `#` rule elsewhere (review 1335, finding 2).
    """
    family = _COMMENT_FAMILY.get(path.suffix)
    if family:
        return family
    return "shell" if is_shebang else "plain"


def _scan_file_lines(path: pathlib.Path, is_shebang: bool):
    """Yield (lineno, code, versionless-npm-is-declaration) per line.

    TOML section context is tracked so the pin-key exemption applies only in
    `[tools]` (review 1335, finding 1).
    """
    family = _comment_family(path, is_shebang)
    section = None
    for lineno, line in enumerate(
        path.read_text(errors="replace").splitlines(), start=1
    ):
        stripped = line.strip()
        if stripped.startswith("#"):
            continue
        section_match = _TOML_SECTION.match(line)
        if section_match:
            section = section_match.group(1).strip("\"'")
        code = _strip_trailing_comment(line, family)
        versionless_npm_is_pin_key = _versionless_npm_exempt(
            code, section, path == MISE_CONFIG
        )
        yield lineno, code, versionless_npm_is_pin_key


def test_no_surface_picks_an_unpinned_package_spec() -> None:
    """Every `@sentry/dotagents` spelling in an executable file is either the
    mise pin declaration (the `[tools]` key line) or carries the exact pin.

    An unversioned spelling selects the registry's default dist-tag and an
    explicit `@latest` follows it — both install a version the pin does not
    own, so both fail. Comments, changelogs, and markdown prose are not
    scanned: they name the package without running it.
    """
    pin = _pin()
    problems: list[str] = []
    for path, is_shebang in _scanned_files():
        for lineno, code, versionless_npm_is_pin_key in _scan_file_lines(
            path, is_shebang
        ):
            problems.extend(
                _spec_violations(
                    code,
                    f"{path.relative_to(REPO)}:{lineno}",
                    pin,
                    versionless_npm_is_pin_key=versionless_npm_is_pin_key,
                )
            )
    assert not problems, "\n".join(problems)


def test_sourced_and_templated_files_are_scanned() -> None:
    """Discovery covers more than the executable_ convention: sourced shell
    (claude.zsh, dot_zshenv), shebang scripts without extensions
    (ollama-update-check), rendered-script templates (daily_scan.sh.j2), and
    JSON command surfaces (dot_claude-direct settings) are all live surfaces
    (roborev reviews 1331, 1333, 1335).
    """
    scanned = {str(p) for p, _ in _scanned_files()}
    for tail in (
        "files/zsh/claude.zsh",
        "dot_zshenv",
        "apps/ollama/files/ollama-update-check",
        "apps/clamav/templates/daily_scan.sh.j2",
        "dot_claude-direct/settings.json",
    ):
        assert any(p.endswith(tail) for p in scanned), (
            f"{tail} is not scanned — a caller can hide there"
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
    mise's own help says so — so a versionless `npm:` spelling is exempt only
    as the `[tools]` pin-declaration line, not file-wide and not
    section-agnostic: a short-form task named after the package inside the
    same file must still fail (roborev reviews 1333 and 1335, finding 1).
    """
    pin = _pin()
    declaration = '"npm:@sentry/dotagents" = "3.4.0"'
    short_task = '"npm:@sentry/dotagents" = "mise use -g npm:@sentry/dotagents"'
    for section, line, should_exempt in (
        ("tools", declaration, True),
        ("tasks", short_task, False),
        ("tasks", 'run = "mise use -g npm:@sentry/dotagents"', False),
        ("tools", 'run = "mise use -g npm:@sentry/dotagents"', False),
        (None, "mise use -g npm:@sentry/dotagents", False),
    ):
        assert _versionless_npm_exempt(line, section, True) is should_exempt, (
            f"section [{section}] exemption wrong for: {line}"
        )
        assert _versionless_npm_exempt(line, section, False) is False, (
            f"outside the mise config nothing is exempt: {line}"
        )
        if not should_exempt:
            assert _spec_violations(line, "mise-config:1", pin), (
                f"a non-exempt line must be flagged: {line}"
            )
    assert _spec_violations(declaration, "other-file:1", pin), (
        "the pin-key shape outside the mise config must fail"
    )


def test_literal_quoted_pin_declaration_is_exempt() -> None:
    """TOML literal-quoted keys are the same declaration: tomllib resolves
    'npm:@sentry/dotagents' = "3.4.0" to the same pin (review 1335,
    finding 5).
    """
    pin = _pin()
    declaration = "'npm:@sentry/dotagents' = \"3.4.0\""
    assert _is_pin_declaration(declaration), "the literal-quoted key is a declaration"
    assert (
        _spec_violations(
            declaration,
            "mise-config:73",
            pin,
            versionless_npm_is_pin_key=_is_pin_declaration(declaration),
        )
        == []
    ), "the literal-quoted declaration must pass"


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
    assert (
        _spec_violations(_strip_trailing_comment(annotated, "toml"), "t:1", pin) == []
    )
    assert _spec_violations(annotated, "t:1", pin), (
        "without comment stripping the same line must be flagged"
    )
    assert _spec_violations(
        "npx -y @sentry/dotagents --user list # why this exists", "t:1", pin
    ), "a real invocation with a trailing comment must still fail"


def test_escaped_characters_do_not_end_the_code() -> None:
    """An escaped hash is a literal, with live code after it; an escaped
    quote must not flip quote state before a comment; Python's escapes work
    inside both quote types (reviews 1333 and 1335).
    """
    pin = _pin()
    escaped_hash = r"echo \#; npx @sentry/dotagents --user init"
    assert _spec_violations(
        _strip_trailing_comment(escaped_hash, "shell"), "t:1", pin
    ), "the npx command after an escaped hash must still be flagged"
    odd_escaped_quote = r"echo \" # npx @sentry/dotagents@latest"
    assert (
        _spec_violations(
            _strip_trailing_comment(odd_escaped_quote, "shell"), "t:1", pin
        )
        == []
    ), "a comment after an odd escaped quote must be stripped, not scanned"
    python_escaped = (
        r"subprocess.run('printf \'# literal\'; "
        r"npx @sentry/dotagents --user init', shell=True)"
    )
    assert _spec_violations(
        _strip_trailing_comment(python_escaped, "python"), "t:1", pin
    ), "python's escaped single quote must not discard live code after it"


def test_sentence_period_is_a_versionless_spec() -> None:
    """Terminal punctuation ends a sentence, not a package name: a message
    ending in `@sentry/dotagents.` selects the registry default and must be
    flagged, while dotted siblings stay out of the match (review 1333,
    finding 4).
    """
    pin = _pin()
    sentence = "msg: Install it with npx -y @sentry/dotagents."
    assert _spec_violations(sentence, "t:1", pin), (
        "sentence-final period must not hide the spec"
    )
    assert _spec_violations('PACKAGE = "@sentry/dotagents.lib"', "t:1", pin) == [], (
        "a dotted sibling package name must not match"
    )
    pinned_sentence = f"msg: Run npx -y @sentry/dotagents@{pin}."
    assert _spec_violations(pinned_sentence, "t:1", pin) == [], (
        "the exact pin with sentence-final punctuation must pass "
        "(review 1335, finding 4)"
    )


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
