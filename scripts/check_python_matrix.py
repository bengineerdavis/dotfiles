#!/usr/bin/env python3
"""Run the python matrix and judge it by the known-failure baseline.

`tox` exits nonzero whenever any test fails, including the failures this repo
already knows about (tests/docs/test_lore_md_rules_survive.py, DOT-305). A
pre-push hook on the raw exit code therefore blocks every push, which is the
shape that gets bypassed by habit within a week.

So the matrix runs, its output goes to a log, and `check_suite_baseline.py`
makes the judgement — the same gate CI uses, so the two cannot disagree about
what "green" means.

Fail-closed on anything that is not a test failure: if tox dies during
environment creation, or prints no results at all, the log has no summary line
and the baseline gate fails the run. That is the intended behaviour — a matrix
that did not run is not a matrix that passed.
"""

from __future__ import annotations

import pathlib
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

REPO = pathlib.Path(__file__).resolve().parents[1]
GATE = REPO / "scripts" / "check_suite_baseline.py"


def _combine_junit(files: list[pathlib.Path], destination: pathlib.Path) -> None:
    merged = ET.Element("testsuites")
    for file in files:
        root = ET.parse(file).getroot()
        if root.tag == "testsuites":
            merged.extend(list(root))
        else:
            merged.append(root)
    ET.ElementTree(merged).write(destination, encoding="utf-8", xml_declaration=True)


def main() -> int:
    for stale in (REPO / ".tox").glob("*/tmp/junit.xml"):
        stale.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(prefix="python-matrix-") as directory:
        log = pathlib.Path(directory) / "run.log"
        junit = pathlib.Path(directory) / "junit.xml"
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
        log.write_text(run.stdout + run.stderr, encoding="utf-8")

        junit_files = sorted((REPO / ".tox").glob("*/tmp/junit.xml"))
        if not junit_files:
            print(
                "error: tox produced no JUnit XML; the baseline cannot judge skips.",
                file=sys.stderr,
            )
            return 2
        _combine_junit(junit_files, junit)

        gate = subprocess.run(
            [sys.executable, str(GATE), str(log), "--junit", str(junit)],
            cwd=REPO,
        )
        return gate.returncode


if __name__ == "__main__":
    sys.exit(main())
