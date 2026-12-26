# DOT-486 scan redesign — edge-case register

Sources: this repo's backlog, git history, and guard tests. Rows feed the
coverage matrix (rows = cases; columns = candidate tools/mechanisms).
Cited per row. Written 2026-12-24.

## The requirement (ranking anchor)

Classify every `@sentry/dotagents` package-spec occurrence in this repo's
task surfaces as either the mise pin (a specific version) or a violation,
with near-zero false positives AND false negatives on the file shapes that
actually appear here (Ansible YAML, TOML, shell, Python, JSON/JSONC,
templates). Disqualifying: cannot separate code from comments/strings for a
language family in use. Accuracy over performance (maintainer, 2026-12-24).

## A. Cases that bit during this task (review rounds 1281→1337)

| # | Case | Source |
|---|------|--------|
| A1 | Quoted spec `"@sentry/dotagents@3.4.0"` must read as the pin | review 1281; fixed 98bd40a8 |
| A2 | Trailing comment citing `@latest` beside live code is not an invocation | review 1331-6 |
| A3 | Bash escaped hash `\#` keeps following code live | review 1333-3 |
| A4 | Escaped quotes flip quote state (odd-count case is the discriminator) | reviews 1333-3, 1335-6 |
| A5 | TOML short-form task shares the pin key's shape; only the section distinguishes | reviews 1333-1, 1335-1 |
| A6 | `[ tools ]` / `[ "tools" ]` whitespace and quoted headers are the same table | review 1337-6 |
| A7 | TOML literal-quoted key `'npm:@sentry/dotagents'` is the same declaration | review 1335-5 |
| A8 | Sentence-final punctuation: `@sentry/dotagents.` is versionless; `@3.4.0.` is the pin | reviews 1333-4, 1335-4 |
| A9 | Sibling packages `@sentry/dotagents-lib`, `@sentry/dotagents.lib` must not match | reviews 1331-5, 1335-7 |
| A10 | JSONC `//` and `/* */` comments (created by adding .jsonc in round 3; the reviewer offered removal as the bound) | review 1337-4 |
| A11 | JSON string values embedding shell commands | reviews 1337-1, 1337-3 |
| A12 | Python `\'` escapes must not close a string | reviews 1335-2, 1337-2 |
| A13 | Bash word-boundary: `foo#bar; npx …` executes the npx | review 1337-3 |
| A14 | `${x#y}` parameter expansion (documented limitation so far) | review 1331-6 |
| A15 | Discovery: sourced shell (.zsh/.bash), extensionless shebang scripts, .j2/.tmpl templates, dot_ sources | reviews 1331-2, 1333-2 |
| A16 | Dead 1-tuple assertion bug in the current test (real defect) | review 1337-5 |

## B. Cases from this repo's history and backlog

| # | Case | Source |
|---|------|--------|
| B1 | Prose *mentioning* dotagents is not an invocation — a task named "Check that dotagents installed the tree" and failure messages must not count | 237d7be85, measured 2026-11-19 |
| B2 | Raw-text vs parsed-structure, measured: a `matchtask`-style scan found 10 of 37 fact-var references; scanning parsed YAML + Jinja blocks found all without flagging prose | `.ansible-lint-rules/injected_fact.py` docstring, measured 2026-11-09 |
| B3 | A rule can load, appear in `--list-rules`, and still never run (`profile: basic` without `enable_list`) — wiring must be asserted, silent pass is the enemy | test_ansible_lint_gate.py:247-262, measured 2026-11-24 |
| B4 | Ansible command values embed Jinja `{{ }}` fragments (`cmd: dotagents --user add {{ item.source }}`) — the scan must classify templated fragments | apps/dotagents/tasks/install.yaml:73-75,148,184 (worktree) |
| B5 | Version drift happens outside task surfaces: a mise run auto-bumped a pin in the working tree (fabric 1.4.478→479) — the guard reads committed files; working-tree drift is a different surface (reverted; pin deliberate) | AGENTS.md § Cross-session hazards, 2026-09-22 |
| B6 | The runtime pre-flight is deliberately degraded (update.sh `if dotagents` wrapper, silent-skip) — the invocation itself is the pinned binary and must NOT be flagged; the fail-fast restore is a separate owner (dot-410-preflight, author ruling 2026-12-18/21) | shepherd handoff, `.scratch/HANDOFF-2026-12-21-to-shepherd-from-ses_e8740494.md` |
| B7 | `# shellcheck shell=bash` directive as an in-file language hint (claude.zsh); files/zsh fragments are bash-syntax per the bash-not-zsh rule | claude.zsh:1; DOT-248 |
| B8 | Shared-manager versioning vs topic state is the spec-level question; this research uses the same review-best-practices method that task mandates | DOT-414 (created 2026-12-12) |
| B9 | The "mention vs use" family is proven by tests in the ansible-lint gate: prose naming a fact var, magic vars, quoted hash | test_ansible_lint_gate.py:140-243 |
| B10 | update.sh builds PATH from mise shims (lines 33-35) — the runtime reason a bare `dotagents` binary IS the pin | executable_update.sh (worktree) |
| B11 | Python docstrings mentioning dotagents in prose (molecule test_verify.py) — an ast-walk over ALL string constants would false-positive; the community pattern (bandit) inspects constants passed to shell-executing calls | molecule/default/tests/test_verify.py:146; codebase evidence 2026-12-24 |
| B12 | A scanner that matches nothing must fail a "has something to check" test — vacuous-pass guard is a repo pattern | test_guard_wiring.py:272-277 |
| B13 | Sibling `npx -y @sentry/skillet@latest` tasks in the same mise config are REAL, not hypothetical — sibling non-match is load-bearing | mise config lines 240-254; codebase evidence |
| B14 | A Python file's spec-bearing constant may be the argparse default for a flag whose caller overrides it (`--inventory-cmd`) — classification is about the DEFAULT surface, and CI does not invoke the tool at all | cli.py:43,850-853; verified no CI usage 2026-12-21 |

## Use-mode and licensing dimension (maintainer, 2026-12-24)

Licensing is assessed per use-mode, not per tool name:

- **Library import** — the tool's license binds our code; strongest bar.
- **CLI/subprocess at dev/CI time** — a separate work invoked privately; the
  repo's own ansible-lint gate runs this way deliberately ("the contract
  under test is that the repo's `.ansible-lint` actually wires the rule in").
- **Vendored/copied code** — strictest; treat as out of scope unless trivially
  permissive (MIT/BSD).

Constraint: must remain usable on personal AND work machines.

## Where the register lives in tasking

This register is the context that exceeded the task file (PROCESS.md §
subtask escalation). The DOT-486 task record points here; the decision memo
cross-feeds DOT-414 (same method mandated there). Research files from the
three legs sit beside this one in the authoring worktree's gitignored `.scratch/`; the durable copies are `backlog/docs/dot486-decision-memo.md` and this register, both committed 2026-12-25.
