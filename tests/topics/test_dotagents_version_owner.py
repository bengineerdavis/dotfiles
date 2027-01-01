r"""One dotagents version owns the state: the pin, and only the pin, picks it.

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

DOT-493 replaced the hand-rolled per-line comment/quote/escape parsing with
per-family real parsers (`tests/topics/dotagents_scan.py`): tomllib walks
TOML by table path, PyYAML compose_all walks YAML with line marks,
json/json5 walk JSON/JSONC values, ast walks Python string constants minus
docstrings, the shfmt-py binary separates shell comments from words, and
template actions are stripped before the inner language parses. The
`_SPEC` regex below is the domain invariant (siblings, sentence
punctuation, version capture) applied to classified strings, not raw lines;
`_spec_violations` is unchanged from the review rounds and stays proven by
the invariant tests.

Deliberate deviation from docs/PYTHON.md's skip-not-error dependency
convention (DOT-493 AC #4): json5 is imported at module level in the scan
module and the shfmt binary is resolved there at import, so a missing
dependency is an import error, not a skip. A skip would be a silent pass
on a family.

Run:
    uv run --frozen pytest tests/topics/test_dotagents_version_owner.py -q

Edge-case register coverage (rows from
`.worktrees/dot-410-semantic-closeout-retro/.scratch/research-dot486-edge-cases.md`):

| Row | Covered by |
| --- | --- |
| A1 quoted spec = pin | test_quoted_pinned_spec_is_accepted |
| A2 trailing comment | test_trailing_comment_is_not_an_invocation |
| A3 `\#` keeps code live | test_escaped_characters_do_not_end_the_code |
| A4 escaped quotes | test_escaped_characters_do_not_end_the_code |
| A5 TOML short-form task | test_versionless_npm_spelling_… |
| A6 `[ tools ]` spellings | test_toml_values_classify_structurally |
| A7 literal-quoted key | test_literal_quoted_pin_declaration_is_exempt |
| A8 sentence punctuation | test_sentence_period_is_a_versionless_spec |
| A9 sibling packages | test_sibling_packages_are_not_matched |
| A10 JSONC comments | test_json_and_jsonc_values_classify_structurally |
| A11 JSON command strings | test_json_and_jsonc_values_classify_structurally |
| A12 Python `\'` | test_escaped_characters_do_not_end_the_code |
| A13 shell mid-word `#` | test_shell_words_survive_comment_shaped_text |
| A14 `${x#y}` | test_shell_words_survive_comment_shaped_text |
| A15 discovery surfaces | test_sourced_and_templated_files_are_scanned |
| A16 dead 1-tuple assert | fixed: the assert below can fail again |
| B1 prose mentions | comment exclusion per family (A2 tests) |
| B2 parsed not raw | the whole mechanism; injected_fact.py precedent |
| B4 Jinja command values | test_yaml_values_classify_structurally |
| B6 pinned-binary wrapper | no spec in it; test_surfaces_call_the_pinned_binary |
| B7 shellcheck shell hint | dotagents_scan._shell_dialect (claude.zsh) |
| B11 docstring prose | test_python_scope_is_constants_minus_docstrings |
| B12 vacuous-pass guard | test_scan_is_not_vacuous |
| B13 sibling npx tasks | test_no_surface_picks_an_unpinned_package_spec |
| B14 default-surface scope | test_python_scope_is_constants_minus_docstrings |
| T1/T6/T15/T16 | structurally + test_family_parsers_fail_loud_on_invalid_input |

Recorded limitations (threat-model reasons in
`dotagents_scan.RAW_FILES`/`RAW_INNER_SUFFIXES`, pinned by
test_raw_surfaces_match_the_recorded_ledger): plist/ini/tsv/js/gitconfig
template inner languages and the six one-off files are scanned raw — zero
false negatives, a documented false-positive window.
"""

from __future__ import annotations

import json
import pathlib
import re

import pytest
import tomllib
import yaml

# pyrefly: ignore [missing-import]
import dotagents_scan

# pyrefly: ignore [missing-import]
from dotagents_scan import (
    RAW_FILES,
    RAW_INNER_SUFFIXES,
    ScanResult,
    dispatch,
)

# pyrefly: ignore [missing-import]
from payload_seam import PAYLOAD_ROOT

REPO = PAYLOAD_ROOT.parent
MISE_CONFIG = PAYLOAD_ROOT / "dotfiles" / "apps" / "mise" / "files" / "config.toml"
GUARD_DEFAULTS = (
    PAYLOAD_ROOT / "dotfiles" / "roles" / "guards" / "defaults" / "main.yaml"
)
UPDATE_SH = PAYLOAD_ROOT / "dotfiles" / "executable_update.sh"

# Surfaces that run dotagents as part of provisioning. Each must invoke the
# pinned binary by name; none may pick a version of its own.
VERSION_CALLING_SURFACES = (MISE_CONFIG, GUARD_DEFAULTS, UPDATE_SH)

# The version capture stops at quotes, whitespace, and shell metacharacters:
# a quoted invocation (`npx -y "@sentry/dotagents@3.4.0" --user init`) must
# read as the exact pin, not as `3.4.0"` (roborev review 1281); a captured
# version loses sentence-final punctuation (review 1335, finding 4). The
# lookaheads keep sibling packages (`@sentry/dotagents-lib`) and dotted
# siblings out while still matching sentence-final punctuation, which is a
# versionless spec in a message (roborev review 1333, finding 4).
_SPEC = re.compile(r"(npm:)?@sentry/dotagents(?![\w-])(?!\.[\w-])(?:@([\w.+-]+))?")

# ── DOT-486: discovery, not a hardcoded list ─────────────────────────────────
# A caller list that only names known files cannot catch a newly discovered
# caller. The scan below walks every executable file in the trees where
# dotagents can be invoked and rules on each package-spec spelling it finds.

SCAN_TREES = (PAYLOAD_ROOT, REPO / "tools", REPO / "scripts")
# __pycache__ holds bytecode caches (uv compiles bin/ scripts on first run):
# derived artifacts whose source is scanned, in names that change per
# interpreter — recording them per file would churn the ledger forever.
_SKIP_PARTS = {"tests", "docs", "changelog.d", ".git", "node_modules", "__pycache__"}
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

_RESULTS: dict[pathlib.Path, ScanResult] = {}


def _pin() -> str:
    config = tomllib.loads(MISE_CONFIG.read_text())
    pin = config["tools"]["npm:@sentry/dotagents"]
    assert isinstance(pin, str), (
        f"mise pin for @sentry/dotagents is not a string: {pin!r}"
    )
    return pin


def _is_excluded(relative_parts) -> bool:
    """Exclusions judge paths *inside* the repo. Judging absolute parts would
    silence the whole scan on a checkout whose ancestors contain e.g. `docs`
    (roborev review 1331, finding 3).
    """
    return bool(set(relative_parts) & _SKIP_PARTS)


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
                yield path
                continue
            # Extensionless executables carry a shebang; without it the only
            # extensionless files scanned are the chezmoi-named ones above.
            head = path.open("rb").read(2)
            if head == b"#!":
                yield path


def _result(path: pathlib.Path) -> ScanResult:
    """The file's classification, cached: dispatch is pure per file."""
    cached = _RESULTS.get(path)
    if cached is None:
        cached = dispatch(path)
        _RESULTS[path] = cached
    return cached


def _strip_version_punctuation(version: str | None) -> str | None:
    """A captured version loses sentence-final periods: `@3.4.0.` in a
    message selects 3.4.0 exactly (review 1335, finding 4). Dotted
    continuations (3.4.0.1) keep their interior dots and stay flagged.
    """
    return version.rstrip(".") if version is not None else None


def _spec_violations(
    text: str, where: str, pin: str, *, versionless_npm_is_pin_key: bool = False
) -> list[str]:
    """The unpinned-spec problems one classified string carries, each with
    its fix.

    `versionless_npm_is_pin_key` marks the mise pin declaration: the
    `[tools]` key whose value `_pin()` validates. Anywhere else a
    versionless `npm:` spelling selects the registry's default dist-tag
    and fails. Unchanged through the review rounds (1281-1337); the
    invariant tests below keep it that way.
    """
    problems: list[str] = []
    for match in _SPEC.finditer(text):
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


def _is_pin_key(occurrence, is_mise_config: bool) -> bool:
    """Whether an occurrence *is* the mise pin declaration.

    The shape the old scanner matched line-by-line (`_is_pin_declaration`
    plus a tracked section) is structural now: tomllib decodes all three
    quoted spellings of the key to one string, and the table path is the
    section — so the exemption is a dict-path check, not a line-shape
    heuristic (reviews 1333-1, 1335-1, 1335-5). Task lines of the same
    shape in other tables (the short-form task under `[tasks]`) and the
    same declaration outside the mise config do not exempt.
    """
    return (
        is_mise_config
        and occurrence.kind == "key"
        and occurrence.table_path == ("tools",)
        and occurrence.text == "npm:@sentry/dotagents"
    )


def _violations_for(
    path: pathlib.Path,
    pin: str,
    *,
    is_mise_config: bool | None = None,
) -> list[str]:
    """Every unpinned-spec problem one scanned file carries."""
    if is_mise_config is None:
        is_mise_config = path == MISE_CONFIG
    problems: list[str] = []
    for occurrence in _result(path).occurrences:
        problems.extend(
            _spec_violations(
                occurrence.text,
                occurrence.where,
                pin,
                versionless_npm_is_pin_key=_is_pin_key(occurrence, is_mise_config),
            )
        )
    return problems


# ── the pin, and the DOT-410 surfaces ─────────────────────────────────────────


def test_pin_is_declared() -> None:
    """The pin exists and is a concrete version, not latest."""
    assert re.fullmatch(r"\d+\.\d+\.\d+", _pin()), (
        "the dotagents pin must be a concrete semver — 'latest' cannot own a version"
    )


def test_surfaces_do_not_pick_a_version() -> None:
    """No provisioning surface invokes dotagents with a version of its own.

    Roborev review 1337, finding 5, recorded that this test could never
    fail: the assert's condition had a trailing comma, so it asserted a
    truthy 1-tuple. The assert below is a real one, and it runs the shared
    scan, so the three DOT-410 surfaces are judged by the same parsers
    every other surface is.
    """
    pin = _pin()
    for surface in VERSION_CALLING_SURFACES:
        problems = _violations_for(surface, pin)
        assert not problems, "\n".join(problems)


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

    Shares `_spec_violations` with the discovery scan — one classifier over
    classified strings, so the quote handling proven there holds here too
    (roborev review 1331, finding 4).
    """
    pin = _pin()
    problems: list[str] = []
    for surface in VERSION_CALLING_SURFACES:
        problems.extend(_violations_for(surface, pin))
    assert not problems, "\n".join(problems)


def _guard_list_cmd() -> str:
    import yaml  # placed here: only this test needs the guard default parsed

    defaults = yaml.safe_load(GUARD_DEFAULTS.read_text())
    cmd = defaults["guard_dotagents_list_cmd"]
    assert isinstance(cmd, str)
    return cmd


# ── the discovery scan ────────────────────────────────────────────────────────


def test_no_surface_picks_an_unpinned_package_spec() -> None:
    """Every `@sentry/dotagents` spelling in a scanned file is either the
    mise pin declaration (the `[tools]` key) or carries the exact pin.

    An unversioned spelling selects the registry's default dist-tag and an
    explicit `@latest` follows it — both install a version the pin does
    not own, so both fail. Comments, changelogs, and markdown prose are
    not scanned: they name the package without running it.
    """
    pin = _pin()
    problems: list[str] = []
    for path in _scanned_files():
        problems.extend(_violations_for(path, pin))
    assert not problems, "\n".join(problems)


def test_scan_is_not_vacuous() -> None:
    """The scan's one real find is the pin declaration, seen structurally.

    A scanner that matches nothing is indistinguishable from a scanner
    that was never wired (the vacuous-pass rule in test_guard_wiring.py):
    the corpus's only spec occurrence is the mise pin key, and it must
    arrive as a key occurrence at the structural table path — which the
    exemption then clears. Break the TOML walk and this fails.
    """
    pin = _pin()
    pin_keys = [
        o
        for o in _result(MISE_CONFIG).occurrences
        if o.kind == "key" and o.text == "npm:@sentry/dotagents"
    ]
    assert len(pin_keys) == 1, f"the pin key occurrence went missing: {pin_keys}"
    assert pin_keys[0].table_path == ("tools",), (
        f"the pin key lost its table context: {pin_keys[0]}"
    )
    assert _violations_for(MISE_CONFIG, pin) == [], (
        "the pin declaration itself must not be flagged"
    )


def test_sourced_and_templated_files_are_scanned() -> None:
    """Discovery covers more than the executable_ convention: sourced shell
    (claude.zsh, dot_zshenv), shebang scripts without extensions
    (ollama-update-check), rendered-script templates (daily_scan.sh.j2),
    JSON command surfaces (dot_claude-direct settings), and the JSONC
    template (raw-downgraded but still scanned — a caller cannot hide in
    it) are all live surfaces (roborev reviews 1331, 1333, 1335, 1337).
    """
    scanned = {str(p) for p in _scanned_files()}
    for tail in (
        "files/zsh/claude.zsh",
        "dot_zshenv",
        "apps/ollama/files/ollama-update-check",
        "apps/clamav/templates/daily_scan.sh.j2",
        "dot_claude-direct/settings.json",
        "dot_config/opencode/opencode.jsonc.tmpl",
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


# ── the raw ledger: nothing unparseable passes silently ──────────────────────


def test_raw_surfaces_match_the_recorded_ledger() -> None:
    """Every file scanned raw is a recorded entry, and every entry is live.

    The dispatch scans a file raw when it has no parser family or when
    its family parse failed. Both are honest treatments (every line is a
    candidate, so zero false negatives) but neither may pass silently:
    the set is pinned here in both directions. A new raw file fails until
    it is recorded or given a family; a fixed file fails until its entry
    is removed; a retired suffix fails until the suffix ledger shrinks.
    Threat-model reasons live in `dotagents_scan.RAW_FILES`.
    """
    no_family: dict[str, str] = {}
    parse_failed: dict[str, str] = {}
    seen_suffixes: set[str] = set()
    for path in _scanned_files():
        result = _result(path)
        relative = str(path.relative_to(REPO))
        if not result.scanned_raw:
            continue
        if (result.error or "").startswith("no parser family"):
            no_family[relative] = result.error or ""
            match = re.search(r"inner language '([^']+)'", result.error or "")
            if match and match.group(1).startswith("."):
                seen_suffixes.add(match.group(1))
        else:
            parse_failed[relative] = result.error or ""

    for relative, error in no_family.items():
        inner = _inner_suffix_of(relative)
        assert inner in RAW_INNER_SUFFIXES or relative in RAW_FILES, (
            f"{relative} is scanned raw but recorded nowhere — give it a "
            f"parser family or add it to RAW_FILES with its reason ({error})"
        )
    for relative, error in parse_failed.items():
        assert relative in RAW_FILES, (
            f"{relative} failed its family parse and is not recorded — fix "
            f"the file or record it in RAW_FILES with its reason ({error})"
        )
    stale = sorted(
        set(RAW_FILES) - {str(p.relative_to(REPO)) for p in _scanned_files()}
    )
    assert not stale, f"stale RAW_FILES entries (no longer scanned): {stale}"
    stale_suffixes = sorted(RAW_INNER_SUFFIXES - seen_suffixes)
    assert not stale_suffixes, (
        f"RAW_INNER_SUFFIXES members no longer in the corpus: {stale_suffixes}"
    )


def _inner_suffix_of(relative: str) -> str:
    """The inner suffix of a template path, or the bare suffix."""
    for template in (".j2", ".tmpl"):
        if relative.endswith(template):
            return pathlib.Path(relative[: -len(template)]).suffix
    return pathlib.Path(relative).suffix


# ── family classification: the register's rows, through the real parsers ─────


def test_quoted_pinned_spec_is_accepted(tmp_path) -> None:
    """A package spec inside quoting still reads as its version.

    Quoting is syntax, not part of the spec: `npx -y
    "@sentry/dotagents@3.4.0"` selects the pin exactly as the unquoted
    spelling does (roborev review 1281). The claim is proven through the
    real parsers now — shell quotes are stripped by shfmt's tokenizer,
    TOML and YAML decode their quoted scalars — and every
    quoting-mark-adjacent rejection case must keep failing.
    """
    pin = _pin()

    shell = tmp_path / "quoted.sh"
    shell.write_text(f'npx -y "@sentry/dotagents@{pin}" --user init\n')
    assert _violations_for(shell, pin) == [], "a double-quoted pin is the pin"

    shell = tmp_path / "quoted.zsh"
    shell.write_text(f"npx -y '@sentry/dotagents@{pin}' --user list\n")
    assert _violations_for(shell, pin) == [], "a single-quoted pin is the pin"

    for line in (
        'npx -y "@sentry/dotagents@latest" --user init',
        "npx -y '@sentry/dotagents' --user init",
        'npx -y "@sentry/dotagents@9.9.9" --user init',
    ):
        shell = tmp_path / "offender.sh"
        shell.write_text(line + "\n")
        assert _violations_for(shell, pin), f"must stay flagged: {line}"

    toml = tmp_path / "quoted.toml"
    toml.write_text(f'cmd = "@sentry/dotagents@{pin}"\n')
    assert _violations_for(toml, pin) == [], "a TOML-quoted pin is the pin"

    yaml_file = tmp_path / "quoted.yaml"
    yaml_file.write_text(f'cmd: "@sentry/dotagents@{pin}"\n')
    assert _violations_for(yaml_file, pin) == [], "a YAML-quoted pin is the pin"


def test_versionless_npm_spelling_is_the_pin_key_only_in_mise_config(
    tmp_path,
) -> None:
    """`mise use -g npm:@sentry/dotagents` with no version requests latest —
    mise's own help says so — so a versionless `npm:` spelling is exempt
    only as the `[tools]` pin-declaration key, not file-wide and not
    section-agnostic: the same key shape under `[tasks]` and the same
    declaration outside the mise config must still fail (roborev reviews
    1333 and 1335, finding 1).

    The table path is structural now, so the cases drive real tomllib
    parses instead of line shapes.
    """
    pin = _pin()
    declaration = '"npm:@sentry/dotagents" = "3.4.0"'
    short_task = '"npm:@sentry/dotagents" = "mise use -g npm:@sentry/dotagents"'
    mise_like = tmp_path / "mise.toml"
    mise_like.write_text(
        f"[tools]\n{declaration}\n\n[tasks]\n{short_task}\n"
        'run = "mise use -g npm:@sentry/dotagents"\n'
    )
    other = tmp_path / "other.toml"
    other.write_text(f"[tools]\n{declaration}\n")

    assert _violations_for(mise_like, pin, is_mise_config=True) != [], (
        "the short-form task and the run value must be flagged even in "
        "the mise config shape"
    )
    assert _violations_for(other, pin, is_mise_config=False) != [], (
        "the pin-key shape outside the mise config must fail"
    )
    # The `[tools]` declaration itself is the only exempt occurrence.
    config_only = tmp_path / "tools-only.toml"
    config_only.write_text(f"[tools]\n{declaration}\n")
    assert _violations_for(config_only, pin, is_mise_config=True) == [], (
        "the [tools] declaration must pass in a mise-config-like file"
    )
    assert _violations_for(config_only, pin, is_mise_config=False) != [], (
        "outside the mise config nothing is exempt"
    )
    sectionless = tmp_path / "sectionless.toml"
    sectionless.write_text("mise use -g npm:@sentry/dotagents\n")
    assert _violations_for(sectionless, pin, is_mise_config=True) != [], (
        "a versionless spelling with no table at all must fail"
    )


def test_literal_quoted_pin_declaration_is_exempt(tmp_path) -> None:
    """TOML literal-quoted keys are the same declaration: tomllib resolves
    'npm:@sentry/dotagents' to the same key string as the basic-quoted
    spelling, so the three-spelling loop of the old scanner is gone
    (review 1335, finding 5). A bare spelling is not a third shape — bare
    keys allow only letters, digits, dash and underscore, so it cannot
    exist in valid TOML at all.
    """
    pin = _pin()
    basic = tmp_path / "basic.toml"
    basic.write_text('[tools]\n"npm:@sentry/dotagents" = "3.4.0"\n')
    literal = tmp_path / "literal.toml"
    literal.write_text("[tools]\n'npm:@sentry/dotagents' = \"3.4.0\"\n")

    shapes = [
        [
            (o.kind, o.table_path, o.text)
            for o in _result(path).occurrences
            if o.kind == "key"
        ]
        for path in (basic, literal)
    ]
    assert shapes[0] == shapes[1], (
        f"the quoted spellings must decode to one key: {shapes}"
    )
    for path in (basic, literal):
        assert _violations_for(path, pin, is_mise_config=True) == [], (
            f"{path.name}: the declaration must pass as the [tools] key"
        )


def test_toml_values_classify_structurally(tmp_path) -> None:
    r"""TOML classification runs on decoded values and table paths.

    The shapes the hand-rolled scanner measurably lost: a spec after the
    interior `#` of a basic string (the T1 false negative — one `\"` and
    the old quote tracker inverted, cutting the line mid-string), header
    whitespace and quoted headers that are one table per the spec (A6),
    and sentence punctuation inside a value (A8). tomllib separates all
    of them by construction.
    """
    pin = _pin()

    # T1: interior `#` inside a basic string, live code after it.
    escaped = tmp_path / "escaped.toml"
    escaped.write_text(
        f'cmd = "echo \\"# pin check\\"; npx -y @sentry/dotagents@{pin}"\n'
    )
    occurrences = [o.text for o in _result(escaped).occurrences if o.kind == "value"]
    assert any(f"npx -y @sentry/dotagents@{pin}" in t for t in occurrences), (
        f"the decoded value must carry the spec past the interior #: {occurrences}"
    )
    assert _violations_for(escaped, pin) == [], "the quoted pin must pass"

    # ...and an unpinned spelling behind the same `#` must still be flagged.
    escaped_bad = tmp_path / "escaped-bad.toml"
    escaped_bad.write_text(
        'cmd = "echo \\"# pin check\\"; npx -y @sentry/dotagents@latest"\n'
    )
    assert _violations_for(escaped_bad, pin), "an @latest behind a `#` must fail"

    # A6: header whitespace and quoted headers are the same table.
    for header in ("[ tools ]", '[ "tools" ]', "[tools]"):
        config = tmp_path / "header.toml"
        config.write_text(f'{header}\n"npm:@sentry/dotagents" = "{pin}"\n')
        assert _violations_for(config, pin, is_mise_config=True) == [], (
            f"{header} must normalize to the tools table"
        )

    # A8 through TOML: sentence punctuation inside a value.
    sentence = tmp_path / "sentence.toml"
    sentence.write_text('msg = "install with npx -y @sentry/dotagents."\n')
    assert _violations_for(sentence, pin), "a versionless spec in a msg must fail"


def test_yaml_values_classify_structurally(tmp_path) -> None:
    r"""YAML classification runs on composed scalars with line marks.

    The shapes the hand-rolled scanner measurably lost: a double-quoted
    value whose interior `\"` inverted the old quote tracker (the T6
    false negative), a command value with Jinja fragments (B4 — the
    fragment text is command data, the maintainer's message ruling puts
    cmd/shell/msg all in scope), and Jinja comments (`{# ... #}`) inside
    a value, which the injected_fact.py precedent treats as
    non-rendering text.
    """
    pin = _pin()

    # T6: escaped quote inside the value, spec after the interior `#`.
    escaped = tmp_path / "escaped.yaml"
    escaped.write_text(
        f'cmd: "echo \\"# pin check\\"; npx -y @sentry/dotagents@{pin}"\n'
    )
    assert _violations_for(escaped, pin) == [], "the quoted pin must pass"
    values = [o.text for o in _result(escaped).occurrences]
    assert any(f"npx -y @sentry/dotagents@{pin}" in t for t in values), (
        f"the composed value must carry the spec past the interior #: {values}"
    )
    escaped_bad = tmp_path / "escaped-bad.yaml"
    escaped_bad.write_text(
        'cmd: "echo \\"# pin check\\"; npx -y @sentry/dotagents@latest"\n'
    )
    assert _violations_for(escaped_bad, pin), "an @latest there must fail"

    # B4: the Jinja fragment is command data; the value stays in scope.
    fragment = tmp_path / "fragment.yaml"
    fragment.write_text(
        "- name: Check that dotagents installed the tree\n"
        "  ansible.builtin.command: dotagents --user add {{ item.source }}\n"
    )
    assert _violations_for(fragment, pin) == [], (
        "a command value whose fragments carry no spec must pass; the "
        "task name's prose must not be flagged either (B1)"
    )
    flagged = tmp_path / "flagged.yaml"
    flagged.write_text(
        "  ansible.builtin.shell: npx -y @sentry/dotagents@latest {{ flags }}\n"
    )
    assert _violations_for(flagged, pin), "the spec outside the braces is code"

    # A Jinja comment inside a value is not rendered; a spec in it is not
    # an invocation (the injected_fact.py precedent).
    commented = tmp_path / "commented.yaml"
    commented.write_text('msg: "see {# npx -y @sentry/dotagents@latest #} docs"\n')
    assert _violations_for(commented, pin) == [], (
        "a spec inside a Jinja comment is not command text"
    )


def test_json_and_jsonc_values_classify_structurally(tmp_path) -> None:
    """JSON and JSONC values classify with their JSON paths.

    A JSON string embedding a shell command is an ordinary value (A11);
    a `.jsonc` surface's `//` and `/* */` comments are not code (A10 —
    the false positive the old scanner carried on the 93-comment-line
    opencode.jsonc surface, review 1337-4), and stdlib json fails loud on
    the same file, which is why `.jsonc` routes to json5.
    """
    pin = _pin()

    hooks = tmp_path / "hooks.json"
    hooks.write_text(
        "{\n"
        '  "hooks": {\n'
        '    "Stop": [\n'
        "      {\n"
        '        "hooks": [\n'
        "          {\n"
        '            "command": "npx -y @sentry/dotagents@latest '
        '--user init"\n'
        "          }\n"
        "        ]\n"
        "      }\n"
        "    ]\n"
        "  }\n"
        "}\n"
    )
    problems = _violations_for(hooks, pin)
    assert problems, "a hook command installing @latest must fail"
    assert "$.hooks.Stop[0].hooks[0].command" in problems[0], (
        f"the JSON path must name the offending value: {problems[0]}"
    )

    pinned = tmp_path / "pinned.json"
    pinned.write_text(f'{{"command": "npx -y @sentry/dotagents@{pin} --user list"}}\n')
    assert _violations_for(pinned, pin) == [], "a hook at the exact pin passes"

    commented = tmp_path / "commented.jsonc"
    commented.write_text(
        f"{{\n"
        f"  // operators run: npx -y @sentry/dotagents@latest\n"
        f"  /* block: npx -y @sentry/dotagents@latest */\n"
        f'  "command": "npx -y @sentry/dotagents@{pin}"\n'
        f"}}\n"
    )
    values = [o.text for o in _result(commented).occurrences]
    assert values == ["command", f"npx -y @sentry/dotagents@{pin}"], (
        f"the comment must be gone; the key and value are walked: {values}"
    )
    assert _violations_for(commented, pin) == [], "the commented pin passes"


def test_python_scope_is_constants_minus_docstrings(tmp_path) -> None:
    r"""Python scope: all string constants, docstrings excluded.

    Docstring prose mentioning dotagents is not code (B11 — molecule's
    test_verify.py), while module-level command defaults are exactly the
    founding shape of this guard (cli.py's `_INVENTORY_CMD_DEFAULT`,
    B14). Python's `\'` escape must not close a string early (A12), and
    f-string literal parts are constants (T12).
    """
    pin = _pin()

    module = tmp_path / "cli.py"
    module.write_text(
        '"""Check that dotagents installed the tree.\n\n'
        "Mentions @sentry/dotagents@latest in prose only.\n"
        '"""\n'
        "import subprocess\n"
        "\n"
        f'_INVENTORY_CMD_DEFAULT = "npx -y @sentry/dotagents@{pin} '
        '--user list"\n'
        "\n"
        "def run(cmd=_INVENTORY_CMD_DEFAULT):\n"
        '    """Run the inventory; defaults to the pin."""\n'
        "    return subprocess.run(cmd, shell=True)\n"
    )
    assert _violations_for(module, pin) == [], (
        "docstrings must be excluded; a module-level default at the pin must pass"
    )

    default_latest = tmp_path / "latest.py"
    default_latest.write_text(
        f'_INVENTORY_CMD_DEFAULT = "npx -y @sentry/dotagents@latest --user list"\n'
    )
    problems = _violations_for(default_latest, pin)
    assert problems, "a module-level @latest default must fail"
    assert ":1" in problems[0], f"the line must be named: {problems[0]}"

    escaped = tmp_path / "escaped.py"
    escaped.write_text(
        r"subprocess.run('printf \'# literal\'; "
        r"npx @sentry/dotagents@latest --user init', shell=True)" + "\n"
    )
    assert _violations_for(escaped, pin), (
        "the spec after Python's escaped quote must still be flagged"
    )

    fstring = tmp_path / "fstring.py"
    fstring.write_text(f'msg = f"run npx -y @sentry/dotagents@{pin} now"\n')
    assert _violations_for(fstring, pin) == [], (
        "the f-string literal part is a constant and reads as the pin"
    )


def test_shell_words_survive_comment_shaped_text(tmp_path) -> None:
    """Shell classification runs on the parser's words, not on `#` cuts.

    The three shapes the hand-rolled stripper measurably lost: a mid-word
    `#` that is part of a word (A13 — the npx after it executes), a
    parameter expansion whose `#` is expansion syntax (A14), and a
    heredoc body whose lines are scanned like today's behavior. The zsh
    expansion-flag shape (`${(M)x:#*/path.zsh}`) parses under its
    dialect (register B7, leg B's measured corpus shape).
    """
    pin = _pin()

    midword = tmp_path / "midword.sh"
    midword.write_text(f"echo foo#bar; npx -y @sentry/dotagents@latest --user init\n")
    problems = _violations_for(midword, pin)
    assert problems, "the npx after a mid-word # must still be flagged"
    assert "latest" in problems[0], f"the word survived intact: {problems[0]}"

    paramexp = tmp_path / "paramexp.sh"
    paramexp.write_text(f"echo ${{x#y}}; npx -y @sentry/dotagents@latest --user init\n")
    assert _violations_for(paramexp, pin), "the npx after ${x#y} must be flagged"

    heredoc = tmp_path / "heredoc.sh"
    heredoc.write_text(
        f"cat <<'EOF'\nnpx -y @sentry/dotagents@{pin} --user init\nEOF\n"
    )
    assert _violations_for(heredoc, pin) == [], "a heredoc at the pin passes"
    heredoc_bad = tmp_path / "heredoc-bad.sh"
    heredoc_bad.write_text(
        "cat <<'EOF'\nnpx -y @sentry/dotagents@latest --user init\nEOF\n"
    )
    assert _violations_for(heredoc_bad, pin), (
        "a heredoc body is scanned like any command text"
    )

    zsh_flags = tmp_path / "flags.zsh"
    zsh_flags.write_text("for f in ${(M)config_files:#*/path.zsh}; do echo $f; done\n")
    assert _violations_for(zsh_flags, pin) == [], (
        "the zsh expansion flags must parse and match nothing"
    )


def test_comments_are_not_code_in_any_family(tmp_path) -> None:
    """A comment beside live code cites history; only code is scanned.

    Restates test_trailing_comment_is_not_an_invocation on the real
    parsers (A2): each family's walker must drop comment text (shell
    comment nodes, ast dropping comments, tomllib/compose ignoring
    comments) while the live code beside it stays flagged.
    """
    pin = _pin()
    code = f"npx -y @sentry/dotagents@{pin} --user list"

    shell = tmp_path / "commented.sh"
    shell.write_text(f"{code} # replaces npx @sentry/dotagents@latest\n")
    assert _violations_for(shell, pin) == [], "the trailing comment must not scan"

    python = tmp_path / "commented.py"
    python.write_text(f'X = "{code}"  # replaces npx @sentry/dotagents@latest\n')
    assert _violations_for(python, pin) == [], "the python comment must not scan"

    toml = tmp_path / "commented.toml"
    toml.write_text(f'cmd = "{code}" # replaces npx @sentry/dotagents@latest\n')
    assert _violations_for(toml, pin) == [], "the toml comment must not scan"

    yaml_file = tmp_path / "commented.yaml"
    yaml_file.write_text(f"cmd: {code} # replaces npx @sentry/dotagents@latest\n")
    assert _violations_for(yaml_file, pin) == [], "the yaml comment must not scan"

    # A real invocation with a trailing comment must still fail.
    real = tmp_path / "real.sh"
    real.write_text("npx -y @sentry/dotagents --user list # why this exists\n")
    assert _violations_for(real, pin), "the live invocation must still be flagged"


def test_escaped_characters_do_not_end_the_code(tmp_path) -> None:
    """An escaped hash is a literal, with live code after it; an escaped
    quote must not flip quote state before a comment; Python's escapes
    work inside both quote types (reviews 1333-3 and 1335-2).

    The old test proved this against the hand-rolled stripper; it now
    proves the real parsers get the same answers (A3, A4, A12).
    """
    pin = _pin()

    escaped_hash = tmp_path / "hash.sh"
    escaped_hash.write_text("echo \\#; npx @sentry/dotagents@latest --user init\n")
    assert _violations_for(escaped_hash, pin), (
        "the npx command after an escaped hash must still be flagged"
    )

    odd_escaped_quote = tmp_path / "odd.sh"
    odd_escaped_quote.write_text('echo \\" # npx @sentry/dotagents@latest\n')
    assert _violations_for(odd_escaped_quote, pin) == [], (
        "a comment after an escaped quote must be stripped, not scanned"
    )

    # The discriminator: the same escaped quote before live code (not a
    # comment) must keep the command visible.
    live_after = tmp_path / "live.sh"
    live_after.write_text('echo \\"; npx @sentry/dotagents@latest --user init\n')
    assert _violations_for(live_after, pin), (
        "an escaped quote must not swallow following live code"
    )


def test_templates_are_stripped_before_the_inner_parse(tmp_path) -> None:
    """Template actions are removed before the inner language parses.

    Parsing raw templates mangles `{% for %}` into shell words (measured,
    leg B), so the strip is mandatory: `.j2` through jinja2's lexer, `.tmpl`
    through the Go-action scan. A whole-line action becomes the inner
    language's comment and an inline action the atom `0`, so both
    statement-position and value-position actions survive their family's
    parse (measured on `.chezmoi.toml.tmpl`), and skeleton line N stays
    source line N.
    """
    pin = _pin()

    jinja = tmp_path / "daily.sh.j2"
    jinja.write_text(
        "{% for path in scan_paths %}\n"
        "clamscan --scan-path={{ path }}\n"
        "{% endfor %}\n"
        f"npx -y @sentry/dotagents@{pin} --user init\n"
    )
    assert _violations_for(jinja, pin) == [], "the pinned invocation passes"
    values = [o.text for o in _result(jinja).occurrences]
    assert not any("{%" in v or "%}" in v or "{{" in v or "}}" in v for v in values), (
        f"jinja action text must not leak into shell words: {values}"
    )
    line_of = [o.where for o in _result(jinja).occurrences if "clamscan" in o.text]
    assert any(w.endswith(":2") for w in line_of), (
        f"skeleton lines must map back to source lines: {line_of}"
    )

    jinja_bad = tmp_path / "daily-bad.sh.j2"
    jinja_bad.write_text(
        "{% for path in scan_paths %}\n"
        "npx -y @sentry/dotagents@latest --user init\n"
        "{% endfor %}\n"
    )
    assert _violations_for(jinja_bad, pin), "the unpinned spelling must be flagged"

    go_template = tmp_path / "dot_zshrc_test.tmpl"
    go_template.write_text(
        "{{- if .keep }}\n"
        f'export ZSHrc_cmd="npx -y @sentry/dotagents@{pin}"\n'
        "{{- end }}\n"
    )
    assert _violations_for(go_template, pin) == [], (
        "the stripped zsh template at the pin passes"
    )
    go_bad = tmp_path / "dot_zshrc_test_bad.tmpl"
    go_bad.write_text("{{- if .keep }}\nnpx -y @sentry/dotagents@latest\n{{- end }}\n")
    assert _violations_for(go_bad, pin), "the unpinned template spelling fails"

    # Value-position actions: the skeleton must stay valid for the family.
    value_action = tmp_path / "config.toml.tmpl"
    value_action.write_text(
        '{{ $email := promptStringOnce . "email" "x" }}\n'
        "[data]\n"
        'email = "{{ $email }}"\n'
        'isMac = {{ eq .chezmoi.os "darwin" }}\n'
    )
    assert _violations_for(value_action, pin) == [], (
        "statement- and value-position actions must leave a parseable TOML skeleton"
    )


def test_jinja_comment_shaped_shell_content_fails_loud(tmp_path) -> None:
    """`echo ${#arr[@]}` in a .j2 raises: `{#` opens a Jinja comment.

    Recorded behavior, not a defect (leg B's measured lesson): a template
    the lexer cannot read cannot render, so the scan refuses loudly
    instead of silently scanning text it misunderstood. The repo's own
    daily_scan.sh.j2 documents the shape it avoids for exactly this
    reason.
    """
    template = tmp_path / "array.sh.j2"
    template.write_text("echo ${#arr[@]}\n")
    with pytest.raises(dotagents_scan.FamilyParseError) as raised:
        _result(template)
    assert "Missing end of comment tag" in str(raised.value) or (
        "TemplateSyntaxError" in str(raised.value)
    ), f"the jinja lexer's own error must surface: {raised.value}"


def test_family_parsers_fail_loud_on_invalid_input(tmp_path) -> None:
    """A file a family cannot parse raises the family's own error.

    Never half-scan (T15/T16): each walker's failure is loud and carries
    the parser's message. The dispatcher's recorded downgrade is pinned
    separately by test_raw_surfaces_match_the_recorded_ledger; this test
    pins the walkers themselves.
    """
    broken_py = tmp_path / "broken.py"
    broken_py.write_text("def broken(:\n")
    with pytest.raises(SyntaxError):
        dotagents_scan.python_occurrences(str(broken_py), broken_py.read_text())

    broken_toml = tmp_path / "broken.toml"
    broken_toml.write_text('key = "unterminated\n')
    with pytest.raises(tomllib.TOMLDecodeError):
        dotagents_scan.toml_occurrences(str(broken_toml), broken_toml.read_text())

    broken_json = tmp_path / "broken.json"
    broken_json.write_text('{"a": }')
    with pytest.raises(json.JSONDecodeError):
        dotagents_scan.structured_occurrences(
            str(broken_json), json.loads(broken_json.read_text())
        )

    broken_yaml = tmp_path / "broken.yaml"
    broken_yaml.write_text("a: b\n\tc: tab-indented\n")
    with pytest.raises(yaml.YAMLError):
        dotagents_scan.yaml_occurrences(str(broken_yaml), broken_yaml.read_text())

    zsh_in_bash = tmp_path / "zshflags.sh"
    zsh_flags = "for f in ${(M)x:#*/p}; do echo $f; done\n"
    with pytest.raises(dotagents_scan.ShellParseError):
        dotagents_scan.shell_occurrences(str(zsh_in_bash), zsh_flags, "bash")


# ── the invariant, unchanged through the review rounds ───────────────────────


def test_sibling_packages_are_not_matched() -> None:
    """`@sentry/dotagents-lib` is a different package: no boundary meant the
    scan reported it as a versionless dotagents spec (review 1331, finding 5).
    """
    pin = _pin()
    assert _spec_violations('PACKAGE = "@sentry/dotagents-lib"', "t:1", pin) == [], (
        "a sibling package name must not match"
    )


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
