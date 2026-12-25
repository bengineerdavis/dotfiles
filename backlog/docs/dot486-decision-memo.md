# DOT-486 scan redesign — decision memo

Written 2026-12-24 from four research legs (A: scanners/null-option,
B: bash+templates, C: python+structured, plus the codebase-evidence agent)
and the edge-case register (30 cases, cited). Requirement, rejections, and
open calls below. Status corrected 2026-12-25 (roborev 1403): drafted 2026-12-24 as a checkpoint artifact, committed durably on 2026-12-25 at `backlog/docs/dot486-decision-memo.md` (this file) with the edge-case register beside it.

## Requirement (anchor)

Classify every `@sentry/dotagents` package-spec occurrence in this repo's
task surfaces as either the mise pin (a specific version) or a violation,
with near-zero false positives AND false negatives on the file shapes that
actually appear here (Ansible YAML, TOML, shell, Python, JSON/JSONC,
templates). Disqualifying: cannot separate code from comments/strings for a
language family in use. Accuracy over performance. **Maintainability
criterion (maintainer): an established tool that removes code we own wins;
the incumbent must justify itself.**

## Verdict per family

| Family | Chosen mechanism | Evidence | License / use-mode |
|---|---|---|---|
| TOML (mise config) | **tomllib walk** (stdlib); section context is structural (table paths); key-path failure reporting; invalid TOML fails loudly | Leg C: `[ tools ]`/`[ "tools" ]` normalize; short-form-task vs pin key distinguished by table path; redefinition invalid per spec | stdlib; CLI-mode n/a |
| YAML (tasks, guard defaults) | **PyYAML `compose_all`** (already a test dep) — node marks give exact line numbers; walk values (command/shell/msg per the widened scope); Jinja fragments per the ansible-lint custom-rule precedent (parsed YAML + Jinja blocks) | Leg C + codebase evidence: `_command_values()` precedent, `injected_fact.py` measured lesson | MIT, already pinned |
| JSON | **json** (stdlib) value-walk | Leg C; dot_claude-direct/settings.json is env-only today (defensive surface) | stdlib |
| JSONC | **json5** (recommended) or drop `.jsonc` | Leg C: stdlib gap; `opencode.jsonc.tmpl` is a live scanned surface with 93 `//` lines — dropping re-introduces a real blind spot; json5 is active (0.17.3). License corrected 2026-12-25: the Python package (dpranke/pyjson5) is **Apache-2.0**, not MIT — the MIT citation pointed at the JS implementation; maintainer confirmation requested (roborev 1392/1355) | Apache-2.0, NEW dep (the call below) |
| Python | **`ast` walk over `ast.Constant` strings, excluding docstrings; fail loud on SyntaxError** (the repo's relent rule) | Leg C: `ast.Str` removed in 3.14 (verified 3.12–3.15); bandit uses ast; docstring exclusion avoids the measured molecule-docstring false positive (register B11) while module-level command defaults stay covered | stdlib |
| Shell (bash/zsh: scripts, sourced files, shebang, template innards) | **shfmt-py (bundles mvdan/sh v3.15.0)** — AST with separate Comment nodes and spans; real zsh support; verified end-to-end on this machine | Leg B: bashlex crashes on our real surfaces (`$(( ))`, `[[ ]]`, arrays, nested `$( )`, heredocs), GPL-3, dormant; shlex reproduces the mid-word-`#` FN; shellcheck rule-shaped only; tree-sitter-bash shares our bug | wrapper MIT + binary BSD-3-Clause, NEW dep (the call below) |
| Templates (.j2/.tmpl) | Strip template actions, then inner-language parse: `.j2` via jinja2 `Environment().lex()` (in uv.lock; data tokens keep line numbers — ansible-lint's own approach); `.tmpl` via Go-template `{{ }}` action stripping; `chezmoi execute-template` as validity probe only. **Never parse raw templates** (measured: raw j2 makes shfmt mangle `{% for %}`) | Leg B, measured on `daily_scan.sh.j2` | BSD-3/MIT, already pinned (jinja2) |
| The invariant | **`_SPEC` domain regex stays** — siblings, sentence punctuation, version capture with rstrip; applied to classified strings/commands, not raw lines | Leg A: it is the invariant, not the parsing | — |

## Coverage matrix (condensed — full rows in the edge-case register)

| Edge case (register row) | tomllib | PyYAML | json(+json5) | ast | shfmt-py | template strip |
|---|---|---|---|---|---|---|
| A1 quoted spec = pin | ✔ (value) | ✔ | ✔ | ✔ | ✔ | ✔ |
| A2 trailing comment cites @latest | n/a | ✔ (comment not a value) | ✔ | ✔ | ✔ (Comment node) | ✔ |
| A3/A4 escapes (bash/odd quotes) | n/a | ✔ (double-quoted per YAML spec) | ✔ | ✔ | ✔ (parser) | ✔ after strip |
| A5/A6/A7 TOML section/quote shapes | ✔ structural | n/a | n/a | n/a | n/a | n/a |
| A8 sentence punctuation | ✔ via _SPEC | ✔ | ✔ | ✔ | ✔ | ✔ |
| A9 sibling/dotted packages | ✔ via _SPEC | ✔ | ✔ | ✔ | ✔ | ✔ |
| A10 JSONC comments | n/a | n/a | ✔ via json5 | n/a | n/a | n/a |
| A11 JSON strings with commands | n/a | n/a | ✔ value-walk | n/a | n/a | n/a |
| A12 Python `\'` | n/a | n/a | n/a | ✔ (parser) | n/a | n/a |
| A13 bash `foo#bar` word boundary | n/a | n/a | n/a | n/a | ✔ (mvdan/sh lexes per POSIX) | ✔ |
| A14 `${x#y}` | n/a | n/a | n/a | n/a | ✔ (parser) | ✔ |
| A15 discovery surfaces | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ |
| A16 dead-assertion bug | fixed in rewrite (assert becomes real) | | | | | |
| B4 Jinja in command values | n/a | ✔ (+ Jinja blocks per precedent) | n/a | n/a | ✔ (.j2 strip) | ✔ |
| B11 docstring prose | n/a | n/a | n/a | ✔ excluded | n/a | n/a |

## Rejections (recorded per review-best-practices)

- **semgrep** — LGPL-2.1; bash/YAML experimental, TOML unsupported; bash
  engine syntax-errors on `foo#bar`; `pattern-regex` matches inside
  comments; generic mode string-unaware. Verified against a purpose-built
  corpus, not docs.
- **bashlex** — GPL-3.0 (library import binds), dormant (2023-01 release),
  crashes whole-file on our real surfaces.
- **shlex** — reproduces the mid-word-`#` false negative in comments mode.
- **shellcheck** — no custom-rule injection; our pattern yields SC2148 only.
- **tree-sitter-bash** — shares our `foo#bar` bug.
- **detect-secrets** — hands plugins arbitrary lines; the parsing moves
  into a plugin, nothing gained.
- **yamllint** — no custom-rule API (open FRs #123/#172); internals GPL-3.
- **bandit** — Python-only; no package-spec semantics (5 findings, none
  relevant). Its ast approach is borrowed; the tool is not adopted.
- **gitleaks/trivy** — regex-over-text secret scanners; foreign domain.
- **libcst/parso** — duplicate ast's accuracy or add error recovery we do
  not want (fail-loud is the requirement).
- **tokenize-as-primary** — silently half-scans files with syntax errors
  (worse than ast's loud failure).
- **tomlkit** — probed: no line numbers for TOML values exist anywhere;
  key-path reporting is the community norm (jsonschema `json_path`,
  ansible-lint `yaml_path`, pre-commit `cfgv`).
- **The incumbent scanner** — measurably wrong on three of the review's own
  edge cases (TOML/YAML escaped-quote FN, JSONC comment FP on a live
  surface); its accuracy was the thing being reviewed.

## Dependency ledger (use-mode separated, per the maintainer)

- NEW: **shfmt-py 4.3.0** — licenses recorded separately (roborev 1403): the packaging wrapper is **MIT**, the bundled mvdan/sh v3.15.0 binary is **BSD-3-Clause**; the distribution as a whole declares `MIT AND BSD-3-Clause`. Annotated 2026-12-25 (roborev 1392/1355): the package ships the binary only, no importable API; the as-implemented integration is the `shfmt --to-json` **subprocess** at dev/CI time, the same CLI use-mode class as the repo's ansible-lint gate. Neither license binds anything for personal+work use; vendoring or redistribution must retain upstream copyright, license, and notice materials.
- NEW (recommended): **json5 0.17.3** (license corrected to **Apache-2.0** — the original MIT citation pointed at the JS implementation; maintainer confirmation requested) — library import.
- Everything else: stdlib (tomllib/json/ast) or already-pinned test deps
  (pyyaml, jinja2). The shfmt binary is the one CLI-mode dependency;
  `chezmoi execute-template` is an optional validity probe using an
  already-present tool.
- Both new deps land in the `test` group per docs/PYTHON.md
  (`uv add --group test`, suite skips without them — though for accuracy
  the suite should fail loud, not skip: skip would be a silent pass).
- The hazard note stands: shfmt-py joins mise/pyproject — claim flow, and
  it becomes itself a pinned tool under the version-owner discipline.

## Maintainability ledger (the criterion)

- Deleted: `_strip_trailing_comment`, `_comment_family`, `_TOML_SECTION`
  tracking, `_SCAN_SUFFIXES`+shebang sniffing-as-classification (~150 lines
  of bespoke parsing) and their per-corner patch stream (five review rounds
  of fixes).
- Added: per-family walkers (~150 lines) + two pinned deps + coverage tests
  that survive upgrades.
- Net lines ≈ neutral; net maintained *logic* drops sharply (stdlib parsers
  + one AST walk replace a bespoke multi-language lexer), and the failure
  modes become loud-and-diagnosable instead of silent.

## Open calls for the maintainer

1. **json5**: adopt (recommended — closes a real blind spot on a live
   surface) or drop `.jsonc` from discovery (the reviewer's offered bound;
   re-introduces the blind spot).
2. **shfmt-py**: adopt (recommended — the only accurate shell/zsh path) or
   keep the hand-rolled bash family with its documented limitations.
3. **Python scope**: `ast` walk over all non-docstring string constants
   (recommended) vs bandit's call-args-only (would miss module-level
   command defaults — the cli.py pattern that started DOT-486's review).
4. **Review 1337**: answer against the new mechanism after it lands (each
   round-4 finding either dissolves structurally or becomes a recorded
   limitation), then close.
