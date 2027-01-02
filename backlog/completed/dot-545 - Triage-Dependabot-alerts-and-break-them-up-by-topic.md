---
id: DOT-545
title: Triage Dependabot alerts and break them up by topic
status: Done
created_date: 2027-01-01 17:25
updated_date: 2027-01-01
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->

GitHub reported 47 Dependabot vulnerabilities on the default branch (5 critical, 24 high, 17 moderate, 1 low) when branch backlog-DOT-529 pushed 2027-01-01; no record shows the alerts triaged, and the flagged dependencies span several owners.

Ship:

- a triage of every open Dependabot alert: dependency, severity, entry path (payload, CI workflow, Python tooling), and whether the vulnerable code is reachable in this repo's use
- a per-topic breakdown mapping every flagged dependency to its owning topic per docs/TOPICS.md, with none left unassigned
- a disposition per alert (fix now / upgrade-wait / wontfix with reason), with fix-now work queued as tasks and wontfix choices recorded as decisions

Constraints:

- fixes land in the owning topic per docs/TOPICS.md CRUD ownership; no ad hoc edits outside topic trees
- the triage and breakdown are durable in the repo (the task record or a doc), not only in the GitHub UI
- counts come from the live alerts API at triage time, not from the 2027-01-01 push banner

Directed by the author 2027-01-01: this task evaluates and breaks down by topic; fixes land as follow-up tasks.

<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria

<!-- AC:BEGIN -->

- [x] #1 Every open Dependabot alert has a triage row naming the dependency, severity, entry path, and reachability.
- [x] #2 The triage row count equals the live open-alert count: gh api 'repos/bengineerdavis/dotfiles/dependabot/alerts?state=open' --paginate --jq 'length'.
- [x] #3 Every flagged dependency maps to exactly one owning topic per docs/TOPICS.md, and the breakdown lists zero unassigned dependencies.
- [x] #4 Every alert carries a disposition; every fix-now disposition has a queued backlog task (not merely a recorded decision), and every wontfix disposition has its recorded decision in backlog/decisions/.

<!-- AC:END -->

## Implementation Notes

<!-- SECTION:IMPLEMENTATION_NOTES:BEGIN -->

## Triage evidence — 2027-01-01

Live count measured with the AC's own command: `gh api "repos/bengineerdavis/dotfiles/dependabot/alerts?state=open" --paginate --jq 'length'` → **47** (re-verified mid-triage while composing the table: 47 again). Severity rollup: 5 critical, 24 high, 17 moderate, 1 low — matching the banner DOT-529 reported. Entry path for every alert is `uv.lock` → **Python tooling** (no payload or CI-workflow manifests carry vulnerable pins; the repo's GitHub workflows contain no dependency installs of these packages).

## Alert-by-alert triage (47 rows = 47 live alerts)

| #   | Dependency | Severity | Advisory (range → fixed)                                              | Entry path                                                          | Reachable here?                                                                                                                              | Owning topic            | Disposition                                     |
| --- | ---------- | -------- | --------------------------------------------------------------------- | ------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------- | ----------------------------------------------- |
| 1   | pillow     | high     | GHSA-58r4-6rv3-gfh8 / CVE-2026-112397; `<= 12.3.0` → 13.0.0           | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 2   | pillow     | critical | GHSA-8g5g-8vmr-9782 / CVE-2026-112403; `<= 12.3.0` → 13.0.0           | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 3   | pillow     | high     | GHSA-pchr-8j38-3x4p / CVE-2026-112896; `<= 12.3.0` → 13.0.0           | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 4   | pillow     | high     | GHSA-65qm-jvmh-6pqg / CVE-2026-112400; `>= 9.2.0, < 13.0.0` → 13.0.0  | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 5   | pillow     | medium   | GHSA-462x-pgg6-55fp / CVE-2026-112395; `>= 8.2.0, < 13.0.0` → 13.0.0  | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 6   | pillow     | high     | GHSA-c6hw-5grf-ff96 / CVE-2026-112404; `>= 8.1.0, < 13.0.0` → 13.0.0  | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 7   | pillow     | high     | GHSA-p4wg-p73j-c528 / CVE-2026-112895; `>= 5.1.0, < 13.0.0` → 13.0.0  | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 8   | pillow     | high     | GHSA-q45j-58j2-45rg / CVE-2026-112897; `>= 5.3.0, < 13.0.0` → 13.0.0  | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 9   | pillow     | medium   | GHSA-vx6w-vv9f-6gvg / CVE-2026-112899; `>= 2.3.0, <= 12.3.0` → 13.0.0 | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 10  | pillow     | critical | GHSA-w889-685w-c8fh / CVE-2026-112900; `>= 2.6.0, < 13.0.0` → 13.0.0  | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 11  | pillow     | medium   | GHSA-4558-3h8r-v8xp / CVE-2026-112394; `<= 12.3.0` → 13.0.0           | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 12  | pillow     | high     | GHSA-7mwm-ghpf-9vrm / CVE-2026-112402; `<= 12.3.0` → 13.0.0           | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 13  | pillow     | high     | GHSA-j4m9-6w36-pw47 / CVE-2026-112893; `>= 10.0.0, < 13.0.0` → 13.0.0 | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 14  | pillow     | high     | GHSA-cp9v-662q-vvx9 / CVE-2026-112405; `>= 12.0.0, < 13.0.0` → 13.0.0 | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 15  | pillow     | high     | GHSA-27h8-gf7j-v5hc / CVE-2026-112392; `<= 12.3.0` → 13.0.0           | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 16  | pillow     | medium   | GHSA-fc9g-5qg7-mf45 / CVE-2026-112891; `>= 9.2.0, < 13.0.0` → 13.0.0  | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 17  | pillow     | high     | GHSA-22hg-r758-rrw9 / CVE-2026-112390; `>= 7.2.0, < 13.0.0` → 13.0.0  | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 18  | pillow     | medium   | GHSA-74r2-7ff9-mjj2 / CVE-2026-112401; `>= 5.4.0, < 13.0.0` → 13.0.0  | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 19  | pillow     | medium   | GHSA-rfgq-q3w2-pmv2 / CVE-2026-112898; `>= 9.1.0, < 13.0.0` → 13.0.0  | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 20  | pillow     | medium   | GHSA-xgh8-jp6q-p5x8 / CVE-2026-112901; `<= 12.3.0` → 13.0.0           | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 21  | pillow     | medium   | GHSA-254f-3936-288h / CVE-2026-112391; `>= 5.1.0, < 13.0.0` → 13.0.0  | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 22  | pillow     | high     | GHSA-jg86-v3jv-hrpm / CVE-2026-112894; `>= 5.1.0, < 13.0.0` → 13.0.0  | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 23  | pillow     | high     | GHSA-gg2r-wvfm-q9rx / CVE-2026-112892; `>= 4.1.0, < 13.0.0` → 13.0.0  | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 24  | pillow     | high     | GHSA-5xm2-6676-qcp9 / CVE-2026-112399; `>= 8.1.0, < 13.0.0` → 13.0.0  | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 25  | pillow     | high     | GHSA-f2g6-542v-9j58 / CVE-2026-112406; `>= 5.1.0, < 13.0.0` → 13.0.0  | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 26  | pillow     | medium   | GHSA-4rr5-89j8-mwwm / CVE-2026-112396; `>= 11.3.0, < 13.0.0` → 13.0.0 | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 27  | pillow     | critical | GHSA-332p-7hrc-92wf / CVE-2026-112393; `>= 2.0.0, < 13.0.0` → 13.0.0  | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 29  | pillow     | medium   | GHSA-p8hx-v2p6-rp84 / CVE-2026-96636; `< 13.0.0` → 13.0.0             | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 30  | pillow     | high     | GHSA-g842-9rc4-69pw / CVE-2026-96637; `< 13.0.0` → 13.0.0             | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 31  | pillow     | medium   | GHSA-24rc-8hj2-v98c / CVE-2026-96638; `>= 9.1.0, < 13.0.0` → 13.0.0   | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 32  | pillow     | critical | GHSA-v9pv-5gc8-w2m6 / CVE-2026-96639; `>= 11.0.0, < 13.0.0` → 13.0.0  | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 33  | pillow     | high     | GHSA-mrfp-p49p-3hf2 / CVE-2026-96640; `>= 5.1.0, < 13.0.0` → 13.0.0   | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 34  | pillow     | medium   | GHSA-4rm8-3hmm-39fg / CVE-2026-96641; `< 13.0.0` → 13.0.0             | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 35  | pillow     | high     | GHSA-3j72-p6qg-6xp7 / CVE-2026-96642; `< 13.0.0` → 13.0.0             | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 36  | pillow     | high     | GHSA-g4qv-2jxx-769h / CVE-2026-96643; `>= 11.0.0, < 13.0.0` → 13.0.0  | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 37  | pillow     | high     | GHSA-9v9v-9qvf-h2hj / CVE-2026-96644; `< 13.0.0` → 13.0.0             | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 38  | pillow     | high     | GHSA-g7cr-3p24-7wf7 / CVE-2026-96778; `>= 9.4.0, < 13.0.0` → 13.0.0   | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 39  | pillow     | high     | GHSA-78g4-xqwv-q3g8; `>= 11.1.0, < 13.0.0` → 13.0.0                   | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 40  | setuptools | low      | GHSA-xmj3-9gf7-h52w; `>= 38.2.2, < 84.1.0` → 84.1.0                   | Python tooling (`uv.lock`; transitive of llm, `test-llm` group)     | reachable via llm entry-point/plugin load; dev-only, opt-in group                                                                            | Python toolchain (`uv`) | fix-now → DOT-550                               |
| 41  | pillow     | medium   | GHSA-654x-cwwv-5j9c / CVE-2026-114501; `>= 11.2.1, < 13.0.0` → 13.0.0 | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 42  | pillow     | critical | GHSA-5x8w-8jj5-q52h / CVE-2026-112398; `<= 12.3.0` → 13.0.0           | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 43  | pillow     | high     | GHSA-xvh5-g6gv-559v / CVE-2026-112902; `>= 5.4.0, <= 12.3.0` → 13.0.0 | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 44  | pillow     | high     | GHSA-xcvg-w56q-r89m / CVE-2026-128067; `<= 12.3.0` → 13.0.0           | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 45  | pillow     | medium   | GHSA-wqgw-9xfh-qf2g / CVE-2026-128066; `<= 12.3.0` → 13.0.0           | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | reachable — PIL imported at module level by the eval harness (tests/ollama_evals, ollama-evals renderer); dev-only, locally generated images | Python toolchain (`uv`) | fix-now → DOT-548                               |
| 46  | wcmatch    | medium   | GHSA-53pm-wgxf-c6qf / CVE-2026-132276; `<= 11.1` → 11.2               | Python tooling (`uv.lock`; transitive of molecule, `test-vm` group) | reachable only inside molecule VM runs (glob handling of locally authored config); dev-only                                                  | Python toolchain (`uv`) | fix-now → DOT-549                               |
| 47  | pillow     | medium   | GHSA-rr9w-vmjp-9cg9 / CVE-2026-137940; `<= 13.0.0` → -                | Python tooling (`uv.lock`; direct dep, `pyproject.toml` test group) | not exercised — the advisory's affected API is PIL.ImageMath, which has zero uses in this repo (grep across home/dotfiles, home/bin, tests, tools: no matches); the eval harness only creates, draws, and saves PIL images | Python toolchain (`uv`) | upgrade-wait → decision-13 (no patched release) |
| 48  | wcmatch    | medium   | GHSA-5fhc-4v76-7q52 / CVE-2026-141598; `<= 12.0.4` → 13.0.0           | Python tooling (`uv.lock`; transitive of molecule, `test-vm` group) | reachable only inside molecule VM runs (glob handling of locally authored config); dev-only                                                  | Python toolchain (`uv`) | fix-now → DOT-549                               |

## Per-topic breakdown (owning topic per docs/TOPICS.md)

| Owning topic                                       | Flagged dependencies                                                      | Alerts | Unassigned |
| -------------------------------------------------- | ------------------------------------------------------------------------- | ------ | ---------- |
| `uv` — Python toolchain (`home/dotfiles/apps/uv/`) | uv.lock pins: pillow 12.3.0 (43), wcmatch 11.1 (2), setuptools 84.0.0 (1) | 47     | 0          |
- _Reachability method note (roborev 1720/1726): row reachability was dispositioned by package import; per-advisory code-path verification refined #47 in-row (PIL.ImageMath: zero uses in this repo — grep across home/dotfiles, home/bin, tests, tools). Rows #37 and #40 carry platform-scoped triggers (WMF/EMF rendering and setuptools legacy-wheel install, both Windows-only) with the upgrade dispositions unchanged; the full per-row advisory audit rides with each upgrade task._

Mapping rationale: docs/GLOSSARY.md's owning-topic concept binds *deployed* paths; these manifests are repo-level Python tooling. The `uv` topic is the one topic whose registered concern covers the pyproject.toml/uv.lock surface — its topic.yml opens "uv is the Python package/install tooling (pyproject.toml, uv.lock, uv run)" and docs/PYTHON.md assigns the toolchain to `apps/uv`. No other topic claims any of the three dependencies; zero unassigned.

## Dispositions

- **fix-now (46 alerts)** → queued tasks, one per dependency:
  - DOT-548 — pillow → 13.0.0 (clears all 43 fix-now pillow rows)
  - DOT-549 — wcmatch → ≥13.0.0 (clears #46 at 11.2 and #48 at 13.0.0)
  - DOT-550 — setuptools → ≥84.1.0 (clears #40)
- **upgrade-wait (1 alert)** → decision-13 (backlog/decisions/): alert #47 (GHSA-rr9w-vmjp-9cg9, moderate) has vulnerable range `<= 13.0.0` with `first_patched_version: null` — no Pillow release fixes it; the newest release (13.0.0) is still in range. DOT-548 bumps as far as releases exist; #47 stays visible until upstream ships.
- No *wontfix* dispositions were taken, so no "won't fix" decision record exists — by design, not omission.

## Follow-ups queued by this triage

DOT-548, DOT-549, DOT-550 (each committed separately per queue carve-out), plus decision-13 for the upgrade-wait row.

<!-- SECTION:IMPLEMENTATION_NOTES:END -->
## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->

**Done 2027-01-01.** Triage record for all Dependabot alerts, closed in one session.

- **Verified alert count: 47 open** — `gh api "repos/bengineerdavis/dotfiles/dependabot/alerts?state=open" --paginate --jq 'length'` returned 47 at triage start and again at table composition (AC #2's evidence, live API, not the push banner).
- The table above carries **one row per alert (47 rows), each naming dependency, severity (5 critical / 24 high / 17 moderate / 1 low), GHSA+CVE advisory, vulnerable range → first patched version, entry path (all Python tooling via `uv.lock`; zero payload or CI-workflow entries), reachability in this repo's use, and owning topic**.
- **Topic mapping (AC #3): zero unassigned.** All 47 alerts sit in `uv.lock`; every flagged dependency maps to exactly one owning topic, `uv` (Python toolchain, `home/dotfiles/apps/uv/`), the topic whose registered concern covers pyproject.toml/uv.lock per its topic.yml and docs/PYTHON.md. No other topic claims any of them.
- **Dispositions (AC #4):** 46 fix-now → queued tasks **DOT-548** (pillow →13.0.0, 43 alerts), **DOT-549** (wcmatch →≥13.0.0, alerts #46/#48), **DOT-550** (setuptools →≥84.1.0, alert #40); 1 upgrade-wait → **decision-13** (alert #47, GHSA-rr9w-vmjp-9cg9: `first_patched_version` null, no Pillow release clears it). No wontfix dispositions were taken, so no wontfix decision exists.
- Each created record landed as its own commit per the queue carve-out; this closeout (ACs checked, summary, status) is one further commit.

## Definition of Done

<!-- SECTION:FINAL_SUMMARY:END -->
<!-- DOD:BEGIN -->

<!-- DOD:END -->
