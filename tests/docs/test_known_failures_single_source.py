"""AGENTS.md names the enforced baseline instead of keeping a second copy.

`AGENTS.md` § Known failures points at `scripts/check_suite_baseline.py`
EXPECTED_FAILURES. Two hand-maintained copies drifted when DOT-73 fixed the
clipped failures; this test pins the single source so the section cannot
quietly grow a suite table again.
"""

from __future__ import annotations

import pathlib
import re

REPO = pathlib.Path(__file__).resolve().parents[2]
AGENTS = REPO / "AGENTS.md"
TABLE_ROW = re.compile(r"^\|\s*`[^`]+`\s*\|\s*[~\d]+\s*\|", re.MULTILINE)


def known_failures_section() -> str:
    text = AGENTS.read_text()
    section = re.search(
        r"^### Known failures(.*?)(?=^### |^## |\Z)", text, re.MULTILINE | re.DOTALL
    )
    assert section, "AGENTS.md has no § Known failures section"
    return section.group(1)


def test_agents_names_the_enforced_baseline() -> None:
    section = known_failures_section()
    assert "scripts/check_suite_baseline.py" in section
    assert "EXPECTED_FAILURES" in section


def test_agents_keeps_no_second_copy_of_the_baseline_table() -> None:
    section = known_failures_section()
    assert not TABLE_ROW.search(section), (
        "AGENTS.md § Known failures holds a suite table again; EXPECTED_FAILURES "
        "in scripts/check_suite_baseline.py is the single source"
    )
