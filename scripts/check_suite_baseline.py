"""Fail a test run whose outcome differs from the known-failure baseline.

`AGENTS.md` § Known failures names the tests that fail on a clean checkout for
reasons outside the code, and states the rule this script enforces: *a change is
green when the failure LIST matches, not when the count does.*

The baseline is a list of exact node IDs, not a list of directories. An earlier
version matched whole suites, which meant a brand-new regression inside a
known-failing suite passed silently — the same silent-pass shape the script
exists to prevent. A regression is a new node ID wherever it lives.

Four outcomes are treated as failures, because all look green in a CI log:

- **Unexpected failures or errors.** Not in the baseline, so the change broke
  something.
- **Unexpected skips.** A skipped testcase is coverage that disappeared; the
  JUnit XML identities are compared with `EXPECTED_SKIPS`, and the count must
  match the final summary line.
- **No results at all.** A run that collected nothing, or a pytest that died
  before printing a summary, produces zero failures. Requiring the summary line
  is what stops that reading as success.
- **A stale baseline.** Expected node IDs that did not fail (or skipped) mean
  the list describes a suite that no longer exists. It is reported so the list
  gets corrected, but it does not fail the build: a baseline that is too
  generous is a lesser fault than a gate nobody can run.
"""

from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

# pytest prints one line per abnormal outcome, then a summary:
#   FAILED tests/x.py::test_y - AssertionError: ...
#   ERROR tests/x.py::test_y - RuntimeError: ...
# Errors are collection and fixture failures. They are not failures in the
# summary's "N failed" count, so they must be parsed separately or they vanish.
#
# The node ID cannot be matched as `\S+`: a parametrised test's ID carries the
# parameter text, which may contain spaces —
#   FAILED tests/docs/test_x.py::test_y[requires_map undefined skips removal]
# `\S+` stops at the first space and yields a node ID that matches nothing in
# EXPECTED_FAILURES, so a baselined failure is reported as unexpected forever.
# pytest separates the ID from its message with " - ", and an ID with no message
# ends the line, so split there instead of on whitespace.
OUTCOME_LINE = re.compile(
    r"^(?P<kind>FAILED|ERROR) (?P<nodeid>.+?)(?: - .*)?$", re.MULTILINE
)
SUMMARY_LINE = re.compile(
    r"^=*\s*(?:\d+ (?:failed|passed|error)|no tests ran)",
    re.MULTILINE,
)
# The final summary line is the last one shaped like "N failed, ... in Xs";
# skip counts come from that line, not from arbitrary earlier output.
FINAL_SUMMARY_LINE = re.compile(
    r"^=*\s*(?:\d+ (?:failed|passed|error)[^\n]*|no tests ran[^\n]*)$",
    re.MULTILINE,
)
SKIPPED_IN_SUMMARY = re.compile(r"(?P<count>\d+) skipped\b")

# Suites that fail on a clean checkout, by exact node ID. Keep in step with
# `AGENTS.md` § Known failures — that table is the readable copy, this is the
# enforced one. A node ID here that stops failing is reported as stale.
EXPECTED_FAILURES = frozenset(
    {
        "tests/clipped/test_clipped_cli.py::test_paste_outputs_clipboard[paste]",
        "tests/clipped/test_clipped_cli.py::test_paste_outputs_clipboard[p]",
        "tests/clipped/test_clipped_cli.py::test_copy_reads_stdin[copy]",
        "tests/clipped/test_clipped_cli.py::test_copy_reads_stdin[c]",
        "tests/clipped/test_clipped_cli.py::test_copy_single_file[copy]",
        "tests/clipped/test_clipped_cli.py::test_copy_single_file[c]",
        "tests/clipped/test_clipped_cli.py::test_copy_multiple_files_concatenates",
        "tests/clipped/test_clipped_cli.py::test_auto_mode_with_piped_stdin_copies",
        "tests/clipped/test_clipped_cli.py::test_auto_mode_with_tty_pastes",
        "tests/clipped/test_clipped_cli.py::test_copy_handles_non_utf8_bytes",
        "tests/restart_stale/test_role.py::test_a_missing_kind_fails_before_anything_runs",
        "tests/restart_stale/test_role.py::test_the_defaults_leave_the_role_inert",
        # Known content loss in .lore.md, tracked by DOT-305. The guard is
        # working: both rules are genuinely absent from the file as committed,
        # and both still describe live behaviour (remove.yaml gates uninstall on
        # `requires_map is defined`; work repos stay out of the committed
        # catalogue). They are baselined rather than hand-edited back because
        # .lore.md is a managed projection — an edit races the next rewrite and
        # each heal has minted new defects. Remove these entries when Lore
        # restores the rules; the baseline reports them as stale until then.
        "tests/docs/test_lore_md_rules_survive.py::test_rule_survives_redistillation"
        "[requires_map undefined skips removal]",
        "tests/docs/test_lore_md_rules_survive.py::test_rule_survives_redistillation"
        "[work repos never committed]",
    }
)


# Skipped testcases on a clean runner, as JUnit `classname::name` identities.
# Identity matters, not just a per-file count: a newly skipped test must fail
# even when another skip in the same file disappears. Measured on the reference
# Linux host and CI 2026-12-17.
EXPECTED_SKIPS = frozenset(
    {
        "tests.loreai.test_opencode_setup_parity::test_fragment_matches_lore_setup_opencode",
        "tests.ollama_evals.test_harness_property::test_run_check_converts_"
        "authoring_errors_into_failures[raise KeyboardInterrupt]",
        "tests.policy.test_logging_guards::test_guard_denies_when_policy_denies[llm-ctx]",
        "tests.policy.test_logging_guards::test_guard_denies_when_policy_is_unknown[llm-ctx]",
        "tests.policy.test_logging_guards::test_guard_denies_when_the_resolver_is_missing[llm-ctx]",
        "tests.policy.test_logging_guards::test_guard_relents_when_policy_permits[llm-ctx]",
        "tests.policy.test_logging_guards::test_llm_ctx_translates_the_guard_into_an_actual_flag",
        "tests.policy.test_policy_shipped_layers::test_company_layer_grants_nothing_when_present",
        "tests.restart_stale.test_role::test_an_exit_probe_error_cannot_authorize_reopening[1]",
        "tests.restart_stale.test_role::test_an_exit_probe_error_cannot_authorize_reopening[2]",
        "tests.restart_stale.test_role::test_an_unreadable_process_table_is_not_a_stopped_app",
        "tests.restart_stale.test_role::test_app_check_mode_quits_nothing",
        "tests.restart_stale.test_role::test_app_fresh_is_left_alone_even_with_an_old_helper",
        "tests.restart_stale.test_role::test_app_stale_is_quit_gracefully_then_reopened",
        "tests.restart_stale.test_role::test_app_that_will_not_quit_is_left_running",
        "tests.restart_stale.test_role::test_app_whose_quit_is_refused_is_left_running",
        "tests.restart_stale.test_role::test_ctime_is_read_through_the_symlink",
        "tests.restart_stale.test_role::test_launchd_agent_not_running_is_left_alone",
        "tests.restart_stale.test_role::test_launchd_check_mode_restarts_nothing",
        "tests.restart_stale.test_role::test_launchd_fresh_agent_is_left_alone",
        "tests.restart_stale.test_role::test_launchd_stale_agent_is_kickstarted",
        "tests.topics.test_services_role::test_converges_from_a_disabled_label",
        "tests.topics.test_services_role::test_converges_from_a_loaded_and_disabled_label",
        "tests.topics.test_services_role::test_converges_from_absent",
        "tests.topics.test_services_role::test_two_runs_in_a_row_stay_converged",
    }
)


def parse_outcomes(report: str) -> set[str]:
    """Every node ID pytest reported as FAILED or ERROR."""
    return {match.group("nodeid") for match in OUTCOME_LINE.finditer(report)}


def judge(report: str) -> tuple[set[str], frozenset[str], bool]:
    """Return (unexpected, expected_but_absent, saw_a_summary)."""
    if not SUMMARY_LINE.search(report):
        return set(), frozenset(), False
    outcomes = parse_outcomes(report)
    unexpected = outcomes - EXPECTED_FAILURES
    absent = EXPECTED_FAILURES - outcomes
    return unexpected, absent, True


def parse_junit_skips(path: Path) -> set[str]:
    """Skipped testcase identities from pytest's JUnit XML report."""
    root = ET.parse(path).getroot()
    skipped: set[str] = set()
    for case in root.iter("testcase"):
        if case.find("skipped") is not None:
            skipped.add(f"{case.get('classname', '')}::{case.get('name', '')}")
    return skipped


def final_summary_line(report: str) -> str:
    """The last pytest summary line, or an empty string."""
    matches = list(FINAL_SUMMARY_LINE.finditer(report))
    return matches[-1].group(0) if matches else ""


def summary_skip_count(report: str) -> int:
    """Skipped count from the final pytest summary line alone."""
    match = SKIPPED_IN_SUMMARY.search(final_summary_line(report))
    return int(match.group("count")) if match else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "report",
        type=Path,
        help="File holding the captured pytest output.",
    )
    parser.add_argument(
        "--junit",
        type=Path,
        required=True,
        help="pytest JUnit XML report from the same run, for skip identities.",
    )
    args = parser.parse_args(argv)

    if not args.report.is_file():
        print(
            f"error: {args.report} does not exist, so no test ever ran.\n"
            "A gate that cannot read its input has not passed; it has not run.",
            file=sys.stderr,
        )
        return 2

    report = args.report.read_text(encoding="utf-8", errors="replace")
    unexpected, absent, saw_summary = judge(report)

    if not saw_summary:
        print(
            "error: the captured output has no pytest summary line. The suite\n"
            "did not complete, so its result is unknown rather than green.",
            file=sys.stderr,
        )
        return 2

    if not args.junit.is_file():
        print(
            f"error: {args.junit} does not exist; the skip identities need the "
            "JUnit XML written by the same pytest run (--junitxml).",
            file=sys.stderr,
        )
        return 2
    try:
        skipped = parse_junit_skips(args.junit)
    except (ET.ParseError, OSError) as exc:
        print(f"error: cannot read {args.junit}: {exc}", file=sys.stderr)
        return 2

    reported_skip_count = summary_skip_count(report)
    if len(skipped) != reported_skip_count:
        print(
            f"error: pytest's final summary reports {reported_skip_count} "
            f"skipped test(s) but the JUnit XML carries {len(skipped)}. Rerun "
            "with a matching --junitxml for this test run.",
            file=sys.stderr,
        )
        return 2

    unexpected_skips = skipped - EXPECTED_SKIPS
    absent_skips = EXPECTED_SKIPS - skipped

    if absent:
        # Not fatal: the change may have fixed a known failure, which is the
        # outcome everyone wants. Say so loudly enough that the list gets
        # corrected in the same commit.
        print(
            f"note: {len(absent)} baseline entr(ies) did not fail. If this change "
            "fixed them, remove them here and from AGENTS.md § Known failures:",
            file=sys.stderr,
        )
        for nodeid in sorted(absent):
            print(f"  {nodeid}", file=sys.stderr)

    if absent_skips:
        print(
            "note: expected skips disappeared; update EXPECTED_SKIPS:",
            file=sys.stderr,
        )
        for nodeid in sorted(absent_skips):
            print(f"  {nodeid}", file=sys.stderr)

    if unexpected:
        print(
            f"{len(unexpected)} outcome(s) outside the known-failure baseline:",
            file=sys.stderr,
        )
        for nodeid in sorted(unexpected):
            print(f"  {nodeid}", file=sys.stderr)
        print(
            "\nEither fix it, or add the exact node ID to EXPECTED_FAILURES here "
            "and to AGENTS.md § Known failures in the same commit.",
            file=sys.stderr,
        )

    if unexpected_skips:
        print(
            f"{len(unexpected_skips)} skipped test(s) outside the known-skip baseline:",
            file=sys.stderr,
        )
        for nodeid in sorted(unexpected_skips):
            print(f"  {nodeid}", file=sys.stderr)
        print(
            "\nA skipped test is coverage that disappeared. Fix the skip's "
            "cause, or add its identity to EXPECTED_SKIPS here.",
            file=sys.stderr,
        )

    if unexpected or unexpected_skips:
        return 1

    print(
        "Every failing, erroring, or skipped test is one the baseline already "
        "knows about."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
