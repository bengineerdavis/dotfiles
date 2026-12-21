#!/usr/bin/env python3
"""Run the python matrix and judge it by the known-failure baseline.

`tox` exits nonzero whenever any test fails, including the failures this repo
already knows about (tests/docs/test_lore_md_rules_survive.py, DOT-305). A
pre-push hook on the raw exit code therefore blocks every push, which is the
shape that gets bypassed by habit within a week.

So the matrix runs, and `check_suite_baseline.py` makes the judgement — the
same gate CI uses, so the two cannot disagree about what "green" means.

The gate reads JUnit XML plus a completion marker for the run, not the text log
(see scripts/check_suite_baseline.py for why). tox.toml writes one report and
one marker per interpreter into .tox/junit/; this script merges them into one
report and one marker and hands those to the gate. Each interpreter must have
produced both files: a matrix that skipped an interpreter is not a matrix that
passed.
"""

from __future__ import annotations

import pathlib
import shutil
import subprocess
import sys
import tempfile
import tomllib
import xml.etree.ElementTree as ET

REPO = pathlib.Path(__file__).resolve().parents[1]
GATE = REPO / "scripts" / "check_suite_baseline.py"
JUNIT_DIR = REPO / ".tox" / "junit"


def expected_envs() -> list[str]:
    """The interpreters tox is configured to run."""
    with (REPO / "tox.toml").open("rb") as handle:
        return list(tomllib.load(handle)["env_list"])


def merge_reports(envs: list[str], destination: pathlib.Path) -> None:
    """Combine each interpreter's JUnit XML into one report for the gate."""
    combined = ET.Element("testsuites")
    for env in envs:
        root = ET.parse(JUNIT_DIR / f"{env}.xml").getroot()
        suites = list(root.iter("testsuite"))
        if not suites:
            raise ValueError(f"{env}: report holds no testsuite")
        for suite in suites:
            combined.append(suite)
    ET.ElementTree(combined).write(destination, encoding="utf-8", xml_declaration=True)


def merge_markers(envs: list[str], destination: pathlib.Path) -> None:
    """Sum each interpreter's collected/reported counts into one marker."""
    collected = 0
    reported = 0
    status = 0
    for env in envs:
        values: dict[str, int] = {}
        path = JUNIT_DIR / f"{env}.complete"
        for line in path.read_text(encoding="utf-8").splitlines():
            key, _, raw = line.partition("=")
            if key and raw.strip().lstrip("-").isdigit():
                values[key.strip()] = int(raw.strip())
        if "collected" not in values or "reported" not in values:
            raise ValueError(f"{env}: completion marker has no counts: {path}")
        collected += values["collected"]
        reported += values["reported"]
        status = max(status, values.get("exitstatus", 0))
    destination.write_text(
        f"collected={collected}\nreported={reported}\nexitstatus={status}\n",
        encoding="utf-8",
    )


def main() -> int:
    if JUNIT_DIR.exists():
        shutil.rmtree(JUNIT_DIR)
    JUNIT_DIR.mkdir(parents=True, exist_ok=True)

    envs = expected_envs()

    run = subprocess.run(
        [
            "uv",
            "tool",
            "run",
            "--from",
            "tox",
            "--with",
            "tox-uv",
            "tox",
            "p",
        ],
        cwd=REPO,
        capture_output=True,
        text=True,
    )

    missing = [
        env
        for env in envs
        if not (JUNIT_DIR / f"{env}.xml").is_file()
        or not (JUNIT_DIR / f"{env}.complete").is_file()
    ]
    if missing:
        print(
            "python matrix did not produce a JUnit report and completion marker "
            f"for: {', '.join(missing)}.\n"
            "A matrix that did not run every interpreter is not a matrix that "
            "passed.\n" + run.stdout + run.stderr,
            file=sys.stderr,
        )
        return 1

    combined_xml = pathlib.Path(
        tempfile.mkstemp(prefix="python-matrix-", suffix=".xml")[1]
    )
    combined_marker = pathlib.Path(
        tempfile.mkstemp(prefix="python-matrix-", suffix=".complete")[1]
    )
    try:
        merge_reports(envs, combined_xml)
        merge_markers(envs, combined_marker)

        gate = subprocess.run(
            [
                sys.executable,
                str(GATE),
                str(combined_xml),
                "--pytest-exit-code",
                "1",
                "--completion-marker",
                str(combined_marker),
            ],
            cwd=REPO,
        )
        return gate.returncode
    finally:
        combined_xml.unlink(missing_ok=True)
        combined_marker.unlink(missing_ok=True)


if __name__ == "__main__":
    sys.exit(main())
