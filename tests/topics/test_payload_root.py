"""Every topic must live under the chezmoi payload root.

`.chezmoiroot` names the directory chezmoi treats as its source state. A topic
written outside it still parses, still lists in git, and passes an Ansible
syntax check — it simply deploys nothing. Measured 2026-11-24: a branch cut
before the payload moved carried all 13 files of `apps/agentsview` under a
top-level `dotfiles/` root that `.chezmoiroot` does not reach. Nothing caught
it; the topic was moved by hand after reading `.chezmoiroot`.

The scan reads tracked paths rather than globbing the filesystem. Worktrees
under `.worktrees/` hold checkouts of other branches, so a filesystem walk
would duplicate every topic and report another branch's layout as this one's —
the exact confusion the guard exists to prevent.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
TOPIC_FILE = "topic.yml"


def payload_root() -> str:
    """The directory `.chezmoiroot` names, relative to the repository root.

    Read from the file every time. Hardcoding `home` would turn a deliberate
    relocation into a repository-wide false alarm, and the file is the only
    thing chezmoi itself consults.
    """
    text = (REPO / ".chezmoiroot").read_text(encoding="utf-8").strip()
    assert text, ".chezmoiroot is empty — chezmoi would use the repository root"
    return text.splitlines()[0].strip().strip("/")


def tracked_topic_files() -> list[str]:
    """Repository-relative paths of every tracked `topic.yml`."""
    out = subprocess.run(
        ["git", "-C", str(REPO), "ls-files", "-z"],
        capture_output=True,
        text=True,
        check=True,
    )
    return sorted(
        p
        for p in out.stdout.split("\0")
        if p == TOPIC_FILE or p.endswith(f"/{TOPIC_FILE}")
    )


def offenders(topics: list[str], root: str) -> list[str]:
    """Topics that sit outside `root`, and so would deploy nothing."""
    prefix = f"{root}/"
    return [p for p in topics if not p.startswith(prefix)]


# ── the rule, both directions ────────────────────────────────────────────────


def test_a_topic_outside_the_root_is_flagged():
    root = "home"
    assert offenders(["dotfiles/apps/demo/topic.yml"], root) == [
        "dotfiles/apps/demo/topic.yml"
    ]


def test_a_topic_under_the_root_is_accepted():
    """The relenting direction. A guard that flagged everything would be as
    useless as one that flagged nothing, and much noisier.
    """
    root = "home"
    assert offenders(["home/dotfiles/apps/demo/topic.yml"], root) == []


def test_a_root_level_topic_is_flagged():
    assert offenders([TOPIC_FILE], "home") == [TOPIC_FILE]


# ── the repository itself ────────────────────────────────────────────────────


def test_the_payload_root_resolves_to_a_directory():
    root = payload_root()
    assert (REPO / root).is_dir(), (
        f".chezmoiroot names {root!r}, which is not a directory"
    )


def test_every_tracked_topic_lives_under_the_payload_root():
    root = payload_root()
    topics = tracked_topic_files()
    # Without this, a broken git invocation reads exactly like a clean tree.
    assert topics, "no tracked topic.yml files found — the scan is broken, not the tree"
    outside = offenders(topics, root)
    assert not outside, (
        f"{len(outside)} topic(s) sit outside the chezmoi payload root {root!r} "
        "and would deploy nothing:\n  " + "\n  ".join(outside)
    )
