"""Session-completion evidence for the suite gate.

The gate judges a JUnit XML report, but a report cannot say whether the session
FINISHED. `pytest.exit(returncode=0)` after one passing test writes an XML file
structurally identical to a clean run of that one test: same shape, zero
failures, every later test absent. Measured 2026-11-26 (roborev job 889) — the
gate passed a run where two of three tests never executed.

`pytest_sessionfinish` alone is not enough: it fires on `pytest.exit()` too and
records exitstatus=0, indistinguishable from success. What separates the two is
the counted-versus-reported comparison this file writes. The gate requires the
file and the comparison.

This lives at the repository root because CI runs `pytest tests tools`, and a
conftest under tests/ never loads for tools/ (measured: a tools-only run wrote
no marker at all).
"""

from __future__ import annotations

import os
import pathlib

import pytest

COMPLETION_ENV = "PYTEST_COMPLETION_MARKER"

_collected = 0
_reported = 0


@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(items):
    """Record how many items will run.

    trylast matters: pytest's own `-m` deselection hook is tryfirst, so without
    it this counts items that are about to be filtered out (measured: 1693
    collected against 1684 reported on a run with 9 deselected).
    """
    global _collected
    _collected = len(items)


def pytest_runtest_logreport(report):
    """Record one outcome per executed test.

    A test counts at its call phase. When setup fails or skips there is no call
    phase, so that report counts instead. Counting every phase would
    double-count call plus teardown.
    """
    global _reported
    if report.when == "call" or (report.when == "setup" and not report.passed):
        _reported += 1


def pytest_sessionfinish(session, exitstatus):
    """Write the completion marker, if the workflow asked for one."""
    marker = os.environ.get(COMPLETION_ENV)
    if not marker:
        return
    pathlib.Path(marker).write_text(
        f"collected={_collected}\nreported={_reported}\nexitstatus={exitstatus}\n"
    )
