"""Per-family parsers behind the dotagents version-owner scan (DOT-493).

The scan's requirement (DOT-486; edge-case register in
`.worktrees/dot-410-semantic-closeout-retro/.scratch/research-dot486-edge-cases.md`):
classify every `@sentry/dotagents` package-spec occurrence in the task
surfaces as the mise pin or a violation, separating code from comments and
strings for every language family in use. Hand-rolled comment/quote/escape
parsing lost that separation in review-proven corners (reviews 1281-1337),
so each family here is parsed by an established parser and this module owns
no comment state machine:

- TOML -> ``tomllib`` walk; section context is the table path; failure
  messages use key paths; invalid TOML raises ``TOMLDecodeError``.
- YAML -> PyYAML ``compose_all``; node marks give line numbers; comments
  never become nodes; multi-document files are walked whole.
- JSON/JSONC -> ``json`` / ``json5`` value walks with JSON-path positions.
- Python -> ``ast`` walk over ``ast.Constant`` string nodes, excluding
  docstrings (the bandit mechanism: a string whose bare expression is the
  first statement of a module/class/function). ``ast.Str`` is not used —
  it is removed in Python 3.14. ``SyntaxError`` propagates.
- Shell (bash/zsh) -> the ``shfmt`` binary (bundled by the ``shfmt-py``
  test dependency, mvdan/sh v3.15.0) via ``--to-json``; comment text lives
  in separate ``Comments`` nodes, so walking ``Lit`` values never sees it.
  The binary is resolved at import: nothing about shfmt-py is importable
  (the package ships the binary), so its absence is a ``RuntimeError``
  naming the fix.
- Templates -> actions are stripped BEFORE the inner language parses
  (measured: parsing raw templates mangles ``{% for %}`` into shell
  words). ``.j2`` is lexed by jinja2 (data tokens carry the source line,
  the ansible-lint approach); ``.tmpl`` is scanned for Go ``{{ ... }}``
  actions (one ``{{ '{{' }}`` nesting level). An action becomes the atom
  ``0`` inline and a whole-action line becomes the inner language's
  comment placeholder, so both statement-position actions
  (``{{ $email := ... }}``) and value-position actions (``key = {{ ... }}``)
  yield a parseable skeleton in which skeleton line N is source line N.
  Jinja content the lexer cannot read (``${#arr[@]}``'s brace-``#``
  adjacency) raises ``TemplateSyntaxError`` loudly — correct behavior,
  recorded in the register.

Failures are loud by design. The walkers raise the family parser's own
error; ``dispatch`` downgrades a file whose family parse fails to a
conservative raw scan — every line is a candidate, so no spec occurrence
can hide — and the downgraded set is pinned by the test module, so a new
failure or a stale entry both fail the suite. No parser family exists yet
for the plist, ini, tsv, js, or gitconfig inner languages of some
templates; those are scanned raw by policy (``RAW_INNER_SUFFIXES``) — zero
false negatives, with the false-positive window and the follow-up (stdlib
``xml``/``configparser`` families) recorded for the maintainer.

This module is deliberately not ``conftest.py``: pytest imports every
conftest as the flat top-level module ``conftest``, so a second one would
silently replace the first (see ``tests/guards/guard_harness.py``).

Deliberate deviation from docs/PYTHON.md's skip-not-error dependency
convention (DOT-493 AC #4): ``json5`` is imported at module level and the
``shfmt`` binary is resolved at import, so a missing dependency is an
import error, not a skip. A skip here would be a silent pass on a family.
"""

from __future__ import annotations

import ast
import json
import pathlib
import re
import shutil
import subprocess
import tomllib
from dataclasses import dataclass

import json5
import jinja2
import yaml

_SHFMT = shutil.which("shfmt")
if _SHFMT is None:
    raise RuntimeError(
        "the dotagents scan needs the shfmt binary (mvdan/sh) for the shell "
        "and template families; install the shfmt-py test dependency "
        "(`uv add --group test shfmt-py`, then `uv sync`) — the suite fails "
        "loud, not skip, without it (DOT-493 AC #4)"
    )

# Files the dispatch maps to no parser family are scanned raw: every line is
# a candidate, so a spec occurrence cannot hide (zero false negatives), while
# comment text in those languages would be flagged too — the recorded
# false-positive window. Suffix-level recording keeps the ledger stable when
# another template of the same kind appears; file-level recording forces a
# decision for each one-off.
RAW_INNER_SUFFIXES = frozenset(
    {
        ".conf",  # clamav ini-ish templates; a configparser family is the follow-up
        ".js",  # one opencode loader template; // comments would false-positive
        ".plist",  # launchd XML; ProgramArguments is a real execution surface
        ".service",  # systemd units; ini-ish
        ".timer",  # systemd timers; ini-ish
        ".tsv",  # tab-separated data
    }
)

# Files whose suffix or shebang maps to a family the content cannot satisfy,
# or that have no language at all. Each entry names its reason; a fixed file
# makes the ledger test fail until the entry is removed, so the set cannot
# go stale in either direction.
RAW_FILES: dict[str, str] = {
    "home/bin/executable_cd": (
        "broken bash: the `if` at line 10 has no `fi` (bash -n rc=2; shfmt: "
        "`}` can only be used to close a block); the repair needs the author"
    ),
    "home/bin/executable_upgrade-all.sh": (
        "broken bash: missing `fi`s, a spliced subshell and dead code "
        "(bash -n rc=2); the intent needs the author, not a guess"
    ),
    "home/dotfiles/bootstrap/tasks-hold.yaml": (
        "the .yaml suffix lies: the content is shell/prose for a parked "
        "topic (PyYAML ParserError)"
    ),
    "home/dot_config/opencode/opencode.jsonc.tmpl": (
        "branchy Go template: the static skeleton spans both arms of "
        "if/else blocks, so it is not valid JSONC; a rendered-shape scan "
        "would depend on machine state"
    ),
    "home/dot_gitconfig.tmpl": (
        "gitconfig inner language; no parser family (a configparser-based "
        "one is the recorded follow-up)"
    ),
    "home/dot_gitignore_global": "a gitignore, not a program; no parser family",
    "home/dot_commit-message-template": "prose template; no parser family",
}

# The two zsh startup files chezmoi deploys with no suffix and no shebang;
# zsh sources them by their deployed names (dot_zshenv always, dot_zshrc
# for interactive shells), which is the only family signal they carry.
ZSH_STARTUP_NAMES = frozenset({"dot_zshenv", "dot_zshrc"})


@dataclass(frozen=True)
class Occurrence:
    """One classified string from a scanned file, with its position.

    ``where`` is the display position for failure messages: ``path:lineno``
    for line-based families, ``path:table.path`` for TOML (tomllib carries
    no value positions — key-path reporting is the community norm), and
    ``path:$.json.path`` for JSON/JSONC. ``where_path`` is passed by the
    caller so the display stays repo-relative.
    """

    where: str
    text: str
    kind: str  # "key" | "value" | "word" | "raw"
    table_path: tuple[str, ...] | None = None


@dataclass(frozen=True)
class ScanResult:
    """The dispatch outcome for one file."""

    path: pathlib.Path
    family: str  # the dispatch tag, e.g. "toml", "j2->bash", "raw:.bk"
    occurrences: tuple[Occurrence, ...]
    scanned_raw: bool = False  # planned or downgraded raw treatment
    error: str | None = None  # the parser's error, or the no-family reason


class FamilyParseError(Exception):
    """A family parser rejected a file (the dispatcher downgrades these)."""


class ShellParseError(FamilyParseError):
    """shfmt could not parse a shell file under its dialect."""


_PLACEHOLDER = "\x00"  # marker for a template action in the skeleton


def _placeholderize(lines: list[str], comment: str) -> list[str]:
    """Whole-action lines become comments; every other marker becomes ``0``.

    A skeleton line that is only markers and whitespace came entirely from
    template actions, so the inner language sees a comment (``# 0``) rather
    than a bare ``0`` token, which is invalid in statement position
    (measured: ``{{ $email := ... }}`` as TOML). Inline markers become the
    atom ``0``, which is a valid value, TOML bare key, and shell word.
    """
    marker_only = re.compile(rf"[\s{re.escape(_PLACEHOLDER)}]*\Z")
    out = []
    for line in lines:
        if marker_only.fullmatch(line):
            indent = line[: len(line) - len(line.lstrip())]
            newline = "\n" if line.endswith("\n") else ""
            out.append(f"{indent}{comment} 0{newline}")
        else:
            out.append(line.replace(_PLACEHOLDER, "0"))
    return out


def _aligned(pieces: list[tuple[int, str]]) -> str:
    """Join (lineno, text) pieces, padding with newlines so line N holds."""
    out: list[str] = []
    at = 1
    for lineno, text in pieces:
        if lineno > at:
            out.append("\n" * (lineno - at))
            at = lineno
        out.append(text)
        at += text.count("\n")
    return "".join(out)


def strip_jinja(source: str, comment: str = "#") -> str:
    """Remove Jinja actions from a ``.j2`` template, keeping line numbers.

    jinja2's lexer yields ``(lineno, type, value)``; ``data`` tokens are
    the literal text between actions (where a spec would live) and keep
    their source line, which is how ansible-lint's own rules read
    templates. Data text is kept verbatim; each action becomes a
    placeholder the post-pass resolves. A ``TemplateSyntaxError`` (the
    ``${#arr[@]}`` brace-``#`` shape) propagates: the template cannot
    render, and a scanner must not silently scan what it cannot read.
    """
    pieces: list[tuple[int, str]] = []
    for lineno, ttype, value in jinja2.Environment().lex(source):
        if ttype == "data":
            pieces.append((lineno, value))
        else:
            pieces.append((lineno, _PLACEHOLDER))
            pieces.append((lineno, "\n" * value.count("\n")))
    skeleton = _aligned(pieces)
    return "".join(_placeholderize(skeleton.splitlines(keepends=True), comment))


def strip_go_template(source: str, comment: str = "#") -> str:
    """Remove Go ``{{ ... }}`` actions from a ``.tmpl`` template.

    chezmoi templates are Go ``text/template`` (plus sprig). The scanner
    walks the source for ``{{ ... }}`` spans, allowing one level of the
    ``{{ '{{' }}`` literal-brace trick (the shape ansible-lint's test
    suite covers), re-emits the action's newlines so skeleton line N
    stays source line N, and replaces each action with the placeholder
    the post-pass resolves. An unterminated action raises: the file
    cannot render. Go strings inside an action are not tokenized — a
    ``"}}`` inside one ends the action early and the leftovers surface as
    a loud parse error of the inner language.
    """
    pieces: list[tuple[int, str]] = []
    index, size, lineno = 0, len(source), 1
    while index < size:
        start = source.find("{{", index)
        if start == -1:
            tail = source[index:]
            if tail:
                pieces.append((lineno, tail))
                lineno += tail.count("\n")
            break
        head = source[index:start]
        if head:
            pieces.append((lineno, head))
            lineno += head.count("\n")
        cursor, depth, end = start + 2, 0, -1
        while cursor < size:
            if source.startswith("{{", cursor):
                depth += 1
                cursor += 2
                continue
            if source.startswith("}}", cursor):
                if depth == 0:
                    end = cursor
                    break
                depth -= 1
                cursor += 2
                continue
            cursor += 1
        if end == -1:
            raise FamilyParseError(
                f"unterminated Go-template action at source line {lineno}"
            )
        action = source[start : end + 2]
        pieces.append((lineno, _PLACEHOLDER))
        pieces.append((lineno, "\n" * action.count("\n")))
        lineno += action.count("\n")
        index = end + 2
    skeleton = _aligned(pieces)
    return "".join(_placeholderize(skeleton.splitlines(keepends=True), comment))


def _unwrap(name: str) -> tuple[str, str]:
    """``daily_scan.sh.j2`` -> (``daily_scan.sh``, ``.j2``)."""
    for suffix in (".j2", ".tmpl"):
        if name.endswith(suffix):
            return name[: -len(suffix)], suffix
    return name, ""


def _inner_family(stripped_name: str) -> tuple[str, str]:
    """(family tag, comment marker) for a template's inner language."""
    suffix = pathlib.Path(stripped_name).suffix
    if suffix in (".sh", ".bash"):
        return "bash", "#"
    if suffix == ".zsh":
        return "zsh", "#"
    if suffix in (".yaml", ".yml"):
        return "yaml", "#"
    if suffix == ".toml":
        return "toml", "#"
    if suffix == ".jsonc":
        return "json5", "//"
    if suffix == ".json":
        return "json", "//"  # strict json cannot carry comments; loud if used
    if stripped_name in ZSH_STARTUP_NAMES:
        return "zsh", "#"
    return f"raw{suffix or ':nosuffix'}", "#"


def _shell_dialect(effective_name: str, source: str) -> str:
    """Which mvdan/sh dialect parses this file, from its own hints.

    ``# shellcheck shell=<dialect>`` in the file head is the in-file
    language hint (the bash-not-zsh rule: files/zsh fragments are bash
    syntax — claude.zsh carries the directive); next the shebang; then
    the suffix; the zsh startup-file names last. The zsh dialect parses
    plain bash, while the bash dialect fails loudly on zsh-only
    constructs, so the fallback for an unknown shell file is zsh. For
    templates the *unwrapped* name is passed, because the stripped
    skeleton's first line says nothing about the inner language.
    """
    hint = re.search(r"^\s*#\s*shellcheck\s+shell=(\w+)", source[:512], re.MULTILINE)
    if hint:
        return {"sh": "posix"}.get(hint.group(1), hint.group(1))
    first = source.splitlines()[0] if source else ""
    if "zsh" in first:
        return "zsh"
    if pathlib.Path(effective_name).suffix == ".zsh":
        return "zsh"
    if effective_name in ZSH_STARTUP_NAMES:
        return "zsh"
    return "bash"


def shfmt_ast(source: str, dialect: str) -> dict:
    """The typed-JSON syntax tree shfmt prints for ``source``.

    ``--to-json`` reads stdin only (measured), so the text is piped. A
    nonzero exit is the parser's own error, reported verbatim — the wrong
    dialect for a file is diagnosable from it (``parameter expansion flags
    are a zsh feature; tried parsing as bash``).
    """
    proc = subprocess.run(
        [_SHFMT, "-ln", dialect, "--to-json"],
        input=source,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise ShellParseError(f"shfmt ({dialect}): {proc.stderr.strip()}")
    return json.loads(proc.stdout)


def _lit_values(node: object) -> list[tuple[int, str]]:
    """Every ``Lit`` word value in the tree, with its source line.

    Comments are separate ``Comments`` nodes in mvdan/sh's typed JSON, so
    walking ``Lit`` values excludes comment text structurally. The walk
    still skips ``Comments`` arrays explicitly, so a schema change that
    moved comment text into a ``Lit``-like ``Value`` could not leak it
    back in. Heredoc bodies are ``Lit`` parts under ``Redirect.Hdoc`` and
    are scanned, matching the pre-rewrite behavior and avoiding false
    negatives.
    """
    found: list[tuple[int, str]] = []
    stack = [node]
    while stack:
        current = stack.pop()
        if isinstance(current, dict):
            if current.get("Type") == "Lit" and isinstance(current.get("Value"), str):
                pos = current.get("ValuePos") or {}
                found.append((int(pos.get("Line", 1)), current["Value"]))
            for key, value in current.items():
                if key == "Comments":
                    continue
                stack.append(value)
        elif isinstance(current, list):
            stack.extend(current)
    return found


def shell_occurrences(where_path: str, source: str, dialect: str) -> list[Occurrence]:
    """Classified shell words: one occurrence per ``Lit`` value."""
    tree = shfmt_ast(source, dialect)
    return [
        Occurrence(f"{where_path}:{line}", value, "word")
        for line, value in sorted(_lit_values(tree))
    ]


def toml_occurrences(where_path: str, source: str) -> list[Occurrence]:
    """Classified TOML keys and values, with their table paths.

    The table path *is* the section context the old scanner tracked with a
    regex: ``tools/npm:@sentry/dotagents`` and ``tasks/npm:@sentry/dotagents``
    are the same key string in different tables, and tomllib separates
    them by construction (reviews 1333-1/1335-1). Quoted-key spellings
    (basic and literal) and header whitespace normalize per the TOML
    spec, so the three-spelling loops disappear. Escaped quotes and ``#``
    inside strings decode per spec — the interior ``#`` of a basic string
    cannot truncate a value (the measured false negative the hand-rolled
    stripper had). ``TOMLDecodeError`` propagates with its line/column.
    Parsed values carry no positions in tomllib, so occurrences report
    the table path.
    """

    def walk(node: object, parts: tuple[str, ...], out: list[Occurrence]) -> None:
        if isinstance(node, dict):
            for key, value in node.items():
                out.append(
                    Occurrence(
                        f"{where_path}{'/' + '/'.join((*parts, str(key)))}",
                        str(key),
                        "key",
                        parts,  # the table the key sits in, not the key itself
                    )
                )
                walk(value, (*parts, str(key)), out)
        elif isinstance(node, list):
            for i, item in enumerate(node):
                walk(item, (*parts, str(i)), out)
        elif isinstance(node, str):
            out.append(
                Occurrence(f"{where_path}{'/' + '/'.join(parts)}", node, "value", parts)
            )
        # Non-string values cannot spell the spec.

    data = tomllib.loads(source)
    out: list[Occurrence] = []
    walk(data, (), out)
    return out


def yaml_occurrences(where_path: str, source: str) -> list[Occurrence]:
    """Classified YAML scalar strings with their source lines.

    ``compose_all`` builds the node tree without constructing values, so
    multi-document files are walked whole, anchors resolve to the
    anchored node, and comments and unknown tags never become scalars (a
    trailing comment citing ``@latest`` is not a value — review 1331-6).
    Each scalar's ``start_mark`` gives its exact line. A walk-by-identity
    set keeps an aliased node from being reported twice. Jinja comment
    spans (``{# ... #}``) are removed from a scalar before it is
    classified — they are not rendered, which is how the
    injected_fact.py rule treats them; a span without its closing ``#}``
    is left alone, so a literal ``{#`` in command text survives.
    """

    def classified(value: str) -> str:
        return re.sub(r"\{#.*?#\}", " ", value, flags=re.DOTALL)

    def walk(node: object, out: list[Occurrence], seen: set[int]) -> None:
        if id(node) in seen:
            return
        seen.add(id(node))
        if isinstance(node, yaml.ScalarNode):
            if isinstance(node.value, str):
                out.append(
                    Occurrence(
                        f"{where_path}:{node.start_mark.line + 1}",
                        classified(node.value),
                        "value",
                    )
                )
        elif isinstance(node, yaml.MappingNode):
            for key_node, value_node in node.value:
                walk(key_node, out, seen)
                walk(value_node, out, seen)
        elif isinstance(node, yaml.SequenceNode):
            for item in node.value:
                walk(item, out, seen)

    out: list[Occurrence] = []
    seen: set[int] = set()
    for document in yaml.compose_all(source):
        walk(document, out, seen)
    return out


def _json_path(parts: tuple[object, ...]) -> str:
    """A ``$.a[0].b`` path; non-identifier keys use bracket form."""
    out = "$"
    for part in parts:
        if isinstance(part, int):
            out += f"[{part}]"
        elif isinstance(part, str) and part.isidentifier():
            out += f".{part}"
        else:
            out += f"[{json.dumps(part)}]"
    return out


def structured_occurrences(where_path: str, data: object) -> list[Occurrence]:
    """Classified JSON/JSONC string values (and keys) with JSON paths.

    One recursion walks every string in the document: hook commands, env
    values, and keys alike (a JSON string embedding a shell command is an
    ordinary value — register A11). The loader's own decode error
    propagates: stdlib json cannot read comments at all, which is why
    ``.jsonc`` routes to json5 (review 1337-4).
    """
    out: list[Occurrence] = []

    def walk(node: object, parts: tuple[object, ...]) -> None:
        if isinstance(node, str):
            out.append(Occurrence(f"{where_path}:{_json_path(parts)}", node, "value"))
        elif isinstance(node, dict):
            for key, value in node.items():
                walk(key, (*parts, key))
                walk(value, (*parts, key))
        elif isinstance(node, list):
            for i, item in enumerate(node):
                walk(item, (*parts, i))

    walk(data, ())
    return out


def _docstring_node_ids(tree: ast.Module) -> set[int]:
    """The string constants that are docstrings (bandit's mechanism).

    A string whose bare expression is the first statement of a module,
    class, or function is prose, not code — molecule's ``test_verify.py``
    mentions dotagents in docstrings and must not be flagged (register
    B11). Everything else is in scope, including module-level command
    defaults (the cli.py shape that started DOT-486's review) and f-string
    literal parts (``Constant`` inside ``JoinedStr``).
    """
    ids: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(
            node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
        ):
            body = node.body
            if (
                body
                and isinstance(body[0], ast.Expr)
                and isinstance(body[0].value, ast.Constant)
                and isinstance(body[0].value.value, str)
            ):
                ids.add(id(body[0].value))
    return ids


def python_occurrences(where_path: str, source: str) -> list[Occurrence]:
    """Classified Python string constants, docstrings excluded.

    ``SyntaxError`` propagates with the parser's message: a file the scan
    cannot read must fail loudly, never half-scan (register T15; bandit's
    recorded-skip is the lenient variant a merge gate must not take).
    """
    tree = ast.parse(source, filename=where_path)
    docstrings = _docstring_node_ids(tree)
    out: list[Occurrence] = []
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Constant)
            and isinstance(node.value, str)
            and id(node) not in docstrings
        ):
            out.append(Occurrence(f"{where_path}:{node.lineno}", node.value, "value"))
    return out


def raw_occurrences(where_path: str, source: str) -> list[Occurrence]:
    """The conservative fallback: every line is a candidate, unmodified.

    Used for files with no parser family (``RAW_INNER_SUFFIXES``,
    ``RAW_FILES``) and for files whose family parse failed. There is no
    comment or quote handling — the classes the hand-rolled stripper got
    wrong cannot come back — so comment text in these files is flagged
    alongside code. Zero false negatives; the false-positive window is
    recorded per file in ``RAW_FILES``.
    """
    return [
        Occurrence(f"{where_path}:{lineno}", line, "raw")
        for lineno, line in enumerate(source.splitlines(), start=1)
        if line.strip()
    ]


_FAMILY_ERRORS: tuple[type[BaseException], ...] = (
    tomllib.TOMLDecodeError,
    json.JSONDecodeError,
    ValueError,  # json5 raises ValueError subclasses
    yaml.YAMLError,
    SyntaxError,
    ShellParseError,
)


def _parse_family(
    family: str, effective_name: str, where_path: str, source: str
) -> list[Occurrence]:
    """Run the family's walker; the exceptions it raises are listed above."""
    if family == "toml":
        return toml_occurrences(where_path, source)
    if family == "yaml":
        return yaml_occurrences(where_path, source)
    if family == "json":
        return structured_occurrences(where_path, json.loads(source))
    if family == "json5":
        return structured_occurrences(where_path, json5.loads(source))
    if family == "python":
        return python_occurrences(where_path, source)
    if family in ("bash", "zsh"):
        dialect = _shell_dialect(effective_name, source)
        return shell_occurrences(where_path, source, dialect)
    raise AssertionError(f"no walker for family {family!r}")


def _classify(
    path: pathlib.Path,
    tag: str,
    family: str,
    source: str,
    effective_name: str | None = None,
) -> ScanResult:
    """Run one family's walker, downgrading to raw on the family's error."""
    where_path = _display(path)
    effective_name = effective_name or path.name
    if family.startswith("raw"):
        detail = family.removeprefix("raw") or "nosuffix"
        return ScanResult(
            path=path,
            family=tag,
            occurrences=tuple(raw_occurrences(where_path, source)),
            scanned_raw=True,
            error=(
                f"no parser family for the inner language {detail!r}; scanned "
                "raw by policy (RAW_INNER_SUFFIXES / RAW_FILES in this module)"
            ),
        )
    try:
        occurrences = _parse_family(family, effective_name, where_path, source)
    except _FAMILY_ERRORS as error:
        return ScanResult(
            path=path,
            family=tag,
            occurrences=tuple(raw_occurrences(where_path, source)),
            scanned_raw=True,
            error=f"{type(error).__name__}: {error}",
        )
    return ScanResult(path=path, family=tag, occurrences=tuple(occurrences))


def _display(path: pathlib.Path) -> str:
    """The repo-relative path used in failure messages."""
    try:
        return str(path.relative_to(_repo_root()))
    except ValueError:
        return str(path)


def dispatch(path: pathlib.Path) -> ScanResult:
    """Choose the parser family for a file and classify it.

    Templates are unwrapped first: the actions are stripped and the inner
    language decides the family, so ``daily_scan.sh.j2`` parses as bash
    and ``dot_zshrc.tmpl`` as zsh. A file whose family parse fails is
    downgraded to the raw scan with the parser's own error recorded —
    conservative, zero false negatives — and the downgraded set is pinned
    by the test module so neither a new failure nor a stale entry can
    pass silently. Strip failures are not downgrades: a template that
    cannot lex cannot render, and that is surfaced as an error.
    """
    source = path.read_text(errors="replace")
    name, template_suffix = _unwrap(path.name)
    if template_suffix:
        inner, comment = _inner_family(name)
        try:
            stripped = (
                strip_jinja(source, comment)
                if template_suffix == ".j2"
                else strip_go_template(source, comment)
            )
        except Exception as error:
            raise FamilyParseError(f"{path}: template strip failed: {error}") from error
        return _classify(path, f"{template_suffix}->{inner}", inner, stripped, name)
    family = _plain_family(path, source)
    return _classify(path, family, family, source, path.name)


def _plain_family(path: pathlib.Path, source: str) -> str:
    """The family for a non-template file, from suffix, shebang, and name."""
    suffix = path.suffix
    if suffix == ".py":
        return "python"
    if suffix == ".toml":
        return "toml"
    if suffix in (".yaml", ".yml"):
        return "yaml"
    if suffix == ".json":
        return "json"
    if suffix == ".jsonc":
        return "json5"
    if suffix in (".sh", ".bash"):
        return "bash"
    if suffix == ".zsh":
        return "zsh"
    first = source.splitlines()[0] if source else ""
    if "python" in first or "uv run" in first:
        return "python"
    if "zsh" in first:
        return "zsh"
    if first.startswith("#!"):
        return "bash"
    if path.name in ZSH_STARTUP_NAMES:
        return "zsh"
    return f"raw{suffix or ':nosuffix'}"


def _repo_root() -> pathlib.Path:
    """The checkout root; ``tests/topics/`` sits two levels below it."""
    return pathlib.Path(__file__).resolve().parents[2]
