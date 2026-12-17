"""Fail a test run whose outcome differs from the known-failure baseline.

`AGENTS.md` § Known failures names the tests that fail on a clean checkout for
reasons outside the code, and states the rule this script enforces: *a change is
green when the failure LIST matches, not when the count does.*

The baseline is a list of exact node IDs, not a list of directories. An earlier
version matched whole suites, which meant a brand-new regression inside a
known-failing suite passed silently — the same silent-pass shape the script
exists to prevent. A regression is a new node ID wherever it lives.

Three outcomes are treated as failures, because all three look green in a CI log:

- **Unexpected failures or errors.** Not in the baseline, so the change broke
  something.
- **No results at all.** A run that collected nothing, or a pytest that died
  before printing a summary, produces zero failures. Requiring the summary line
  is what stops that reading as success.
- **A stale baseline.** Expected node IDs that did not fail mean the list
  describes a suite that no longer exists. It is reported so the list gets
  corrected, but it does not fail the build: a baseline that is too generous is
  a lesser fault than a gate nobody can run.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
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
# With -rs, pytest prints one short-summary line per skipped location:
#   SKIPPED [1] tests/zsh/test_sudo_guard.py:26: zsh is not installed
# A skip is lost coverage. The count is kept per file, so a line move does not
# churn the baseline while a new skip (or a new file) is caught.
SKIP_LINE = re.compile(
    r"^SKIPPED \[(?P<count>\d+)\] (?P<path>[^:\n]+):\d+: (?P<reason>.*)$",
    re.MULTILINE,
)
SKIPPED_COUNT = re.compile(r"(?P<count>\d+) skipped")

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


# Skipped test counts per file on the clean runner. A new skip is lost
# coverage (for example the sudo-guard tests skipping when zsh was removed
# from CI); a missing skip is a stale entry reported like a stale failure.
# Measured on the reference Linux host and CI 2026-12-17.
EXPECTED_SKIPS: dict[str, int] = {
    "tests/loreai/test_opencode_setup_parity.py": 1,  # lore binary absent
    "tests/ollama_evals/test_harness_property.py": 1,  # KeyboardInterrupt
    "tests/policy/test_logging_guards.py": 5,  # llm extras not installed
    "tests/policy/test_policy_shipped_layers.py": 1,  # company layer local
    "tests/restart_stale/test_role.py": 13,  # launchd is macOS-only
    "tests/topics/test_services_role.py": 4,  # launchctl is macOS-only
}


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


def parse_skips(report: str) -> Counter[str]:
    """Skipped counts per test file, from pytest's -rs short summary."""
    counts: Counter[str] = Counter()
    for match in SKIP_LINE.finditer(report):
        counts[match.group("path")] += int(match.group("count"))
    return counts


def judge_skips(report: str) -> tuple[Counter[str], Counter[str]]:
    """Return (unexpected, expected_but_absent) skip counts per file."""
    actual = parse_skips(report)
    expected = Counter(EXPECTED_SKIPS)
    return actual - expected, expected - actual


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "report",
        type=Path,
        help="File holding the captured pytest output.",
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

    reported_skips = SKIPPED_COUNT.search(report)
    reported_skip_count = int(reported_skips.group("count")) if reported_skips else 0
    parsed_skips = parse_skips(report)
    if sum(parsed_skips.values()) != reported_skip_count:
        print(
            f"error: pytest reported {reported_skip_count} skipped test(s) but "
            f"the log carries {sum(parsed_skips.values())} SKIPPED line(s). Run "
            "pytest with -rs so the skip baseline can be judged.",
            file=sys.stderr,
        )
        return 2

    unexpected_skips, absent_skips = judge_skips(report)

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
            "note: expected skips disappeared or shrank; update EXPECTED_SKIPS:",
            file=sys.stderr,
        )
        for path, count in sorted(absent_skips.items()):
            print(f"  {path} (-{count})", file=sys.stderr)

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
            f"{sum(unexpected_skips.values())} skipped test(s) beyond the "
            "known-skip baseline:",
            file=sys.stderr,
        )
        for path, count in sorted(unexpected_skips.items()):
            print(f"  {path} (+{count})", file=sys.stderr)
        print(
            "\nA skipped test is coverage that disappeared. Fix the skip's "
            "cause, or add its file and count to EXPECTED_SKIPS here.",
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
