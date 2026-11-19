# tox + tox-uv for a Python-version matrix

Research for proving the dotfiles Python payload works across stable Python
versions, and for pre-proving an interpreter upgrade before adopting it.

Decision taken by the author (2026-11-17): use **tox with tox-uv**. This file
records the facts needed to implement that well, plus what was rejected.

## Versions verified on this machine

Measured, not recalled:

```
$ uv tool run --from tox --with tox-uv tox --version
4.67.13
registered plugins:
    tox-uv-bare-1.37.7 ... with uv==0.13.9
```

- **tox 4.67.13** (docs read at 4.38.0; the settings cited below are unchanged
  or newer, and each was checked against `tox config` where it mattered).
- **tox-uv 1.37.7**, PyPI release 2026-11-07, MIT, requires Python >=3.11
  (<https://pypi.org/project/tox-uv/>).
- `tox-uv` ships as two packages: `tox-uv` (bundles a `uv` binary) and
  `tox-uv-bare` (plugin only, uses `uv` from `PATH`). The resolved install here
  pulled **bare**, using the system `uv 0.13.9`. On this machine that is the
  right one: `uv` is deliberately not mise-managed (`docs/PYTHON.md`), so a
  second bundled copy would be a duplicate.

## The requirement, stated once

> Prove that the Python this repo ships actually **runs** on every Python
> version it claims, and prove a future interpreter bump is safe **before** the
> bump lands — not merely that the files parse.

The disqualifying gap: `tests/test_python_floors.py` already parses every file at
its declared floor, but **parsing is not running**. Proven below.

## The gap, measured

`tests/test_python_floors.py` uses `ast.parse(feature_version=floor)`. It cannot
see a missing stdlib module, a removed attribute, or a behaviour change.

```
$ uv run --python 3.10 --no-project python -c "import tomllib"
ModuleNotFoundError: No module named 'tomllib'
```

That file parses fine at a 3.10 floor and dies at import. The two payload scripts
that import `tomllib` (`home/bin/executable_binned`,
`home/bin/executable_model-bench`) both correctly declare `>=3.11`, so there is
**no live bug today** — but nothing enforces that declaration. A future edit that
adds `import tomllib` to a `>=3.10` script would pass the floors test and fail on
Debian 12's `/usr/bin/python3` (3.10.12).

The same class bit this machine on 2026-11-17: `ansible-playbook` broke with
`AttributeError: module 'dataclasses' has no attribute '_is_type'` — a 3.15
removal that no parse test can see.

## The constraint that shapes the config

`pyproject.toml` declares `requires-python = ">=3.14"`.

**This means a naive full-suite matrix cannot work.** tox creates an environment
per interpreter and installs the project into it; on 3.10 or 3.11 the *install*
fails before a single test runs, because the project itself refuses those
versions. A matrix written as "run `pytest` on 3.10, 3.11, 3.14, 3.15" produces
four env-creation failures and teaches nothing.

The matrix therefore has to test **two different things**:

| Layer         | What runs                              | Interpreters | Why                                                                               |
| ------------- | -------------------------------------- | ------------ | --------------------------------------------------------------------------------- |
| Project suite | `pytest tests tools`                   | 3.14, 3.15   | The project's own `requires-python` floor is 3.14; 3.15 is the pending bump       |
| Payload smoke | import + `--help` each deployed script | 3.10, 3.11   | The declared script floors; these run under the host interpreter, not the project |

This split is not a compromise — it reflects reality. The repo contains two
populations of Python with two different floors, and only a matrix that models
both proves anything.

Both halves were run on this machine rather than reasoned about:

```
# project env on 3.14 — works
3.14: uv-sync> uv sync --locked --python-preference system --no-default-groups --group test
RAN ON 3.14.10
  3.14: OK (1.60=setup[1.57]+cmd[0.03] seconds)

# payload env on 3.10 — works, and installs no project
payload-3.10: OK (0.59=setup[0.57]+cmd[0.02] seconds)
PAYLOAD RAN ON 3.10.22

# naive project env on 3.10 — fails at sync, before any test
error: The requested interpreter resolved to Python 3.10.22, which is
incompatible with the project's Python requirement: `>=3.14`
  3.10: FAIL code 2
```

Note the `--locked` in the 3.14 sync: the committed lock is authoritative, so a
stale `uv.lock` fails loudly instead of silently re-resolving against this
machine's employer PyPI mirror.

## Interpreter provisioning

tox-uv uses `uv venv`, so **uv provisions interpreters on demand** — the same
machinery as `uv python install`. Verified on this machine: `uv run --python 3.10` fetched and ran CPython 3.10.22 with no prior install.

Consequence: `skip_missing_interpreters` matters less than expected, because uv
can fetch what is absent. But it still should be set, for two reasons:

1. A machine with no network cannot provision, and a hard failure there is noise.
1. `skip_missing_interpreters = true` returns **success** when envs are missing.
   That is exactly the "silently reduce coverage" failure the repo forbids
   elsewhere (`docs/TOPIC-RECIPES.md`, the Molecule matrix rule).

**Recommended: leave it at the default (`config`, i.e. unset) so a missing
interpreter fails loudly**, and let uv's download fill the gap. If a genuinely
offline machine needs a pass, pass `--skip-missing-interpreters` explicitly on
that invocation — an explicit choice, not a silent default.

Docs: <https://tox.wiki/en/4.38.0/reference/config.html#skip_missing_interpreters>

## PEP 735 dependency groups — the setting this repo needs

The repo uses `[dependency-groups]` (`test`, `test-llm`, `test-vm`, `lint`,
`tools`), **not** `[project.optional-dependencies]` extras. So `extras` is the
wrong setting.

tox 4.22 added **`dependency_groups`** (PEP 735). Verified in the reference:

> A list of names of dependency groups (as defined by PEP 735) to install into
> this Python environment. The installation will happen before installing the
> package or any of its dependencies.
> — <https://tox.wiki/en/4.38.0/reference/config.html#dependency_groups>

And tox-uv documents the same name mapping to `uv sync --group`:

> `dependency_groups` — Specify PEP 735 Dependency Groups to install **in
> addition to** the project and its dependencies (maps to `uv sync --group`).
> — <https://pypi.org/project/tox-uv/>

There is also `only_groups` (maps to `uv sync --only-group`) which excludes the
project entirely. Not wanted here: the suite imports repo modules.

## uv.lock is respected

tox-uv adds `uv-venv-lock-runner`, which runs `uv sync` instead of `uv pip install`. Relevant details from the tox-uv docs:

- By default it passes **`--locked`**, so a stale `uv.lock` fails rather than
  silently re-resolving. That is the behaviour this repo wants — `uv.lock` is
  committed and `--frozen` is a standing rule.
- `UV_FROZEN=1` makes tox-uv pass `--frozen` instead, skipping
  platform-metadata validation. Useful in CI where the lock was made on macOS
  and runs on Linux.
- `uv_sync_flags` accepts extra flags; if `--frozen` appears there, tox-uv
  suppresses the implicit `--locked` automatically (they are mutually
  exclusive).

**Gotcha for this repo**: `uv run` without `--frozen` re-locks `uv.lock` against
the machine's configured index, which on this Mac is the employer's private PyPI
mirror. A tox run that re-locks would leak employer URLs into a committed file.
The `uv-venv-lock-runner` default of `--locked` prevents this; do not switch to
a runner that resolves.

## Proposed configuration

`tox.toml` (TOML is the documented recommendation for new projects;
<https://tox.wiki/en/4.38.0/reference/config.html#discovery-and-file-types>).
Placed at repo root.

```toml
# tox.toml — prove the Python payload runs on every version it claims.
#
# Two populations, two floors:
#   - the project declares requires-python >=3.14, so only 3.14+ can install it
#   - deployed payload scripts declare their own floors down to 3.10
# A single "run pytest everywhere" matrix would fail at env creation on 3.10.

requires = ["tox>=4.22", "tox-uv>=1.37"]

env_list = ["3.14", "3.15", "payload-3.10", "payload-3.11"]

[env_run_base]
runner = "uv-venv-lock-runner"
dependency_groups = ["test"]
commands = [["pytest", "tests", "tools", "-q"]]

# The pending interpreter bump: same suite, newer interpreter.
[env."3.15"]

# Payload smoke tests: the deployed scripts run under whatever interpreter the
# host provides, not under the project venv, so they are tested with --no-project.
[env."payload-3.10"]
runner = "uv-venv-runner"
skip_install = true
dependency_groups = []
commands = [
  ["python", "{tox_root}/scripts/check_payload_imports.py", "--floor", "3.10"],
]

[env."payload-3.11"]
runner = "uv-venv-runner"
skip_install = true
dependency_groups = []
commands = [
  ["python", "{tox_root}/scripts/check_payload_imports.py", "--floor", "3.11"],
]
```

Notes on each choice:

- `env_list` names use the dotted form (`3.14`), which the docs prefer over
  `py314` — clearer for versions >= 3.10.
- `runner = "uv-venv-lock-runner"` is what makes `uv.lock` authoritative.
- `dependency_groups = ["test"]` mirrors CI's `uv sync --group test`.
- `skip_install = true` on the payload envs is essential: the project cannot be
  installed on 3.10.
- The payload command is a small script (not yet written) that imports each
  deployed script at the given floor and checks it does not blow up. That script
  is the actual deliverable; the tox config is the harness around it.

### What the payload script must do

For each file under `home/bin/` and `scripts/` whose declared floor is `<=` the
target, run `python -c "import runpy; runpy.run_path(...)"` **or** at minimum
`ast.parse` + a targeted import check of its stdlib dependencies. The measured
gap is `import tomllib` on 3.10; a check that only parses would miss exactly
that, so the script must import the module's stdlib dependencies, not just parse
it.

## CI integration

The tox docs give the GitHub Actions shape:

```yaml
- uses: astral-sh/setup-uv@v5
- run: uv tool install tox --with tox-uv
- run: tox run -e ${{ matrix.python-version }}
```

— <https://tox.wiki/en/4.38.0/how-to/usage.html#use-tox-in-ci-cd-pipelines>

Two adjustments for this repo:

1. **Do not use `actions/setup-python`** as the docs' example does. tox-uv gets
   interpreters from uv, so `setup-python` is a redundant second provisioner —
   the exact "two installation channels" the repo's one-canonical-artifact rule
   forbids.
1. **`UV_FROZEN=1`** in the job env, so the lock made on macOS validates on
   `ubuntu-latest` without platform-metadata complaints.
1. Keep the existing baseline gate. tox's exit code is the suite's exit code, and
   the repo's known-failures gate reads a pytest log — so either tox writes the
   log (`commands = [["pytest", "tests", "tools", "-q", "--junitxml=..."]]` plus
   a tee) or the gate is adapted. **This is the one piece that needs a decision
   during implementation**, because the current gate parses `FAILED <nodeid>`
   lines from a pytest log file.

## Cost

The full suite is ~1548 tests, ~6 min. A 2-interpreter project matrix is
therefore ~12 min, plus two fast payload envs. That is acceptable for CI and too
slow for a commit hook; run `tox run -e 3.14` locally for the fast loop.

## Rejected alternatives

**uv-native matrix, no tox.** `for v in 3.10 3.11 3.14 3.15; do uv run --python $v pytest; done`, or a Makefile pattern rule with `UV_PROJECT_ENVIRONMENT=.venv-$*`.
This is genuinely sufficient for "same deps, same command, different
interpreter" — which is most of what this repo needs
(<https://pydevtools.com/handbook/explanation/do-you-still-need-tox-or-nox-if-you-use-uv/>).
Rejected by author decision in favour of tox+tox-uv for a single unified
configuration, per-environment reporting, and `tox -e` ergonomics. The cost is a
second toolchain; the benefit is that the matrix is declarative rather than a
shell loop that drifts.

**nox.** Python-configured sessions. Its advantage is conditional logic; this
matrix is static, so that advantage buys nothing, and INI/TOML keeps the config
in the same file family as `pyproject.toml`. Rejected.

**Extending `test_python_floors.py` into a runtime probe only, no tox.** Cheaper
and it would close the `tomllib` gap. Rejected because it hand-rolls interpreter
provisioning and drift-detection that tox+tox-uv already provides, and the author
asked for the matrix.

**`skip_missing_interpreters = true`.** Rejected: it converts "this machine
cannot test 3.10" into a green run. The repo forbids silently reduced coverage
in the Molecule matrix for the same reason.

**`extras` instead of `dependency_groups`.** Rejected: the repo has no
`[project.optional-dependencies]`; its groups are PEP 735. Using `extras` would
install nothing.

## Open items for implementation

1. **The baseline-gate interaction** (above) — the only real design question.
1. Write `scripts/check_payload_imports.py`; it is the actual proof, and the tox
   config is only the harness.
1. Decide whether `3.13`/`3.12` are worth adding. See the support-policy section
   below: they are now affordable (>=3.12 resolves), but indistinguishable from
   3.14 for this codebase. Recommendation: skip until a boundary appears.
1. The global mise config pins `python = "3.15"` while the repo runs 3.14.8. The
   author has stated this was a mistake — interpreter version belongs in the
   repo's ansible/dotfiles config, not global mise. The tox matrix is the
   mechanism that pre-proves the 3.15 move; fixing the global pin is separate
   work.

## Support policy: what the community actually does

Question asked: should versions still receiving **security** fixes count as
supported, or only versions receiving **bugfix** fixes? The answer split the
research in an unexpected way — the codified standard says one thing, and
practitioners argue for both.

### The authoritative status table

<https://devguide.python.org/versions/> (read 2026-11-17):

| Branch | Status          | First release | End of life |
| ------ | --------------- | ------------- | ----------- |
| 3.16   | feature (dev)   | *2027-10-06*  | *2032-10*   |
| 3.15   | bugfix          | 2026-10-09    | *2031-10*   |
| 3.14   | bugfix          | 2025-10-07    | *2030-10*   |
| 3.13   | security        | 2024-10-07    | *2029-10*   |
| 3.12   | security        | 2023-10-02    | *2028-10*   |
| 3.11   | security        | 2022-10-24    | *2027-10*   |
| 3.10   | **end-of-life** | 2021-10-04    | 2026-10-01  |

The phase definitions matter for this decision:

- **bugfix** — "bug fixes and security fixes are accepted. New binaries are
  built and released roughly every two months."
- **security** — "only security fixes are accepted and **no more binaries are
  released**. New source-only versions can be released as needed."
- **end-of-life** — five years after release, support ends, cycle frozen.

So `3.10` is EOL as of 2026-10-01 — 47 days before this research. Anything
claiming a 3.10 floor is claiming support for a version upstream stopped fixing.

### SPEC 0 — the codified community standard

<https://scientific-python.org/specs/spec-0000/> (read 2026-11-17). Endorsed by
numpy, scipy, matplotlib, pandas, scikit-learn, scikit-image, networkx, xarray,
IPython. The rule:

> 1. Support for Python versions be dropped **3 years** after their initial
>    release.
> 1. Support for core package dependencies be dropped 2 years after their
>    initial release.

The deliberately narrower window matters: CPython gives five years, SPEC 0 gives
three. NEP 29 (the predecessor) names and **rejects** the wider policy:

> **All CPython supported versions.** Supporting these is a very clear and
> conservative approach. However, it means that there exists a four year lag
> between when a new feature is introduced into the language and when a project
> is able to use it.
> — <https://numpy.org/neps/nep-0029-deprecation_policy.html>

and SPEC 0's own motivation: *"Combinations of packages need to be tested, which
impacts also on continuous integration times and infrastructure upkeep."*

Under `release + 3 years`, from 2026-11-17: 3.12 (2023-10-02) is **due for
removal**, 3.13 (2024-10-07) is due 2027-10, 3.14 due 2028-10, 3.15 due 2029-10.

### Practitioner positions — both sides are argued in public

**For tracking upstream security support** (the position under examination),
stated most directly in a documented ADR:

> CPython keeps publishing source-only security releases for a version well past
> SPEC 0's window, and a version still receiving them is one people are
> reasonably still running — so dropping a version upstream is still fixing
> strands users for our convenience. SPEC 0's window is a floor beneath the
> upstream one, not a schedule to follow to the letter.
>
> A Python version is supported for as long as CPython ships security fixes for
> it.
> — <https://docs.remotestore.dev/latest/explanation/design/adrs/0039-support-tracks-upstream-security-fixes/>

That ADR also records the honest cost: *"it commits CI to the full interpreter
matrix for longer than SPEC 0 would have… in `ci.yml` the oldest legs are never
the critical path, so it is job-minutes and almost no wall-clock."*

**astropy** argues the same direction in its own tracker, with a downstream
argument rather than a maintenance one:

> we do have users on older Python versions and every time an upstream package
> that we rely on for consistency of numerical results (astropy, numpy, scipy)
> deprecates a Python version, we have the following choice: (1) deprecate that
> Python as well and force users to install a new Python (which means users on
> older Pythons will just stop getting updates and won't know why unless they
> read the changelogs) or (2) keep supporting the previous version…
> — <https://github.com/astropy/astropy/issues/20184>

**Against — SPEC 0 as written.** The same astropy thread contains the counter-
argument from `neutrinoceros`: *"I tend to be against bumping minimal
requirements prematurely… compliance (not violating the SPEC) is much more
valuable than (potentially pointless) pro-active enforcement."* Also in that
thread, `taldcroft` states the maintenance cost concretely: *"I spent a good 4
hours (at a cost of US$600 to astropy) making it work with python 3.11."*

**And the "minimum" reading.** `jorisvandenbossche` (pandas) states the reading
that resolves much of the dispute:

> SPEC0 does not require you to drop a version immediately when allowed
> according to their schedule, only that it is fine to drop it from that point
> — <https://github.com/pandas-dev/pandas/issues/60059>

**A middle path exists but is unmerged.** `scientific-python/specs` PR #389
"Add LTS to SPEC 0" proposes an optional extra year for projects that want it:
*"Certain projects (e.g., projects that have more resources) may wish to provide
long-term support (LTS) of an additional year."* It is still a **draft** as of
this research, with reviewers objecting that it contradicts SPEC 0's opening
claim that all projects should adopt one common policy
(<https://github.com/scientific-python/specs/pull/389>). So "support longer than
SPEC 0" has a named, in-flight form in the standard body — it is not an
idiosyncratic position.

### The argument that actually decides this repo

Konstin (uv maintainer), on `requires-python`:

> there are two and a half things users want to declare: One is the minimum
> required python version: the required syntax features and std api version. The
> other(s) are the python versions and interpreters that you want to lock for,
> and you want to run tests and other tasks on. These **may or may not be the
> same** … this is the part [that] is outside the PEP/`requires-python`'s scope
> and imho well-suited for tool specific configuration.
> — <https://discuss.python.org/t/requires-python-and-pre-release-python-versions/62959/16>

Henry Schreiner makes the same distinction between *guaranteed* and *tested*
compatibility, and warns against encoding "not yet tested" as a hard constraint:

> I think un-editable metadata like requires-python and dependencies should only
> record known failures, not "hasn't been tested on this yet" limits.
> — <https://discuss.python.org/t/requires-python-upper-limits/12663>

This is the separation that lets the two populations in this repo be treated
differently without contradiction: **`requires-python` is a compatibility
statement; the tox `env_list` is a testing statement.** Widening the matrix does
not require widening `requires-python`, and vice versa — they answer different
questions.

### Measured: the floor is bounded by dependencies, not by opinion

Attempting to lower `requires-python` and resolve:

```
# requires-python = ">=3.11"
error: No solution found when resolving dependencies for split
       (markers: python_full_version == '3.11.*' and sys_platform == 'darwin')
  cause: ansible-core==2.21.5 depends on Python>=3.12 …
  hint: Consider using a more restrictive `requires-python` value (like >=3.12).

# requires-python = ">=3.12"  → Resolved 77 packages in 8ms
# requires-python = ">=3.13"  → Resolved 77 packages in 8ms
```

**3.11 is unreachable** — `ansible-core==2.21.5` (in the `test-vm` group)
requires `>=3.12`. 3.12 and 3.13 both resolve cleanly.

And the code itself is not the obstacle: every file under `tests/` and
`scripts/` parses at 3.11, 3.12 and 3.13 (`ast.parse` at 3.11/3.12/3.13: **0
failures**). `tools/skill-trust/skill_trust/cli.py` uses PEP 758 bare `except`
syntax, which is 3.14-only — but that is a separate project with its own
`requires-python`, not part of this repo's floor.

### What this changes

The current `requires-python = ">=3.14"` is a **choice**, not a constraint:
3.12 would resolve. Its inline comment says as much — *"what both machines
run"* — which is a statement about the author's machines, not about the code.

Three coherent positions, in preference order:

1. **Matrix = 3.14, 3.15, dev. `requires-python` stays `>=3.14`.** Smallest
   change; matches SPEC 0's shape minus 3.12. Misses any latent 3.12/3.13
   incompatibility, which the parse test says is unlikely to exist but does not
   prove.
1. **Matrix = 3.12, 3.13, 3.14, 3.15, dev; `requires-python` lowered to
   `>=3.12`.** Matches the "security fixes count as supported" position this
   research set out to test, is affordable (measured: resolves), and costs
   ~12 min more CI. Note this makes 3.12 a supported floor while SPEC 0 says it
   is due for removal — defensible under the ADR position above, contradicted by
   the SPEC 0 letter.
1. **Matrix = 3.14, 3.15, dev now; add 3.12/3.13 as their own task.** Defers the
   `requires-python` question without blocking the matrix work.

### Decided (2026-11-19)

**Option 2, with 3.12 as the absolute floor.** The author chose to treat
versions still receiving upstream security fixes as supported, so the matrix is
3.12, 3.13, 3.14, 3.15 plus `dev` on demand, and `requires-python` is `>=3.12`.

This contradicts SPEC 0's letter (which would drop 3.12 now) and follows the
ADR position recorded above. Three things made it affordable rather than
aspirational:

- 3.12 and 3.13 both resolve in 8ms — only 3.11 is unreachable, because
  `ansible-core` needs 3.12.
- Every file under `tests/` and `scripts/` already parses at 3.12.
- Four environments in parallel cost 8m17s against 7m22s for one, so the whole
  matrix fits in a pre-push hook instead of being a CI-only concern.

Two real defects surfaced the moment 3.12 actually ran, which is the argument
for the matrix in one sentence:

1. `tools/skill-trust` used PEP 758 syntax while its own floor said 3.14, and
   the root suite collects `tools/` — so a 3.12 run could not import it. Floor
   and formatter target both came down to 3.12.
1. The floors guard probed with a 3.14-only construct, so on 3.12 it failed for
   a reason unrelated to what it guards. `feature_version` can make the running
   parser stricter but cannot teach a 3.12 parser 3.14 grammar; the probe is now
   PEP 695, which behaves identically on both interpreters.

3.10 and 3.11 are disregarded entirely: 3.10 is end-of-life, and 3.11 cannot
resolve against this dependency set.

### What this research did not establish

- **No primary source was found** stating a policy of "test every version
  receiving security fixes" as an ecosystem norm. The ADR above is one project's
  documented choice, the astropy thread is one project's argument, and SPEC 0's
  LTS amendment is unmerged. Do not cite this as community consensus.
- **Nothing verifies what the second machine's `/usr/bin/python3` actually is.**
  `docs/CROSS-PLATFORM.md` says Debian 12's is 3.10.12; Debian 12 (bookworm)
  ships Python **3.11.2**, and 3.10.12 is Ubuntu 22.04 / Pop!\_OS 22.04. The
  payload floor argument rests on this and it is unverified — one command on
  that host settles it.
