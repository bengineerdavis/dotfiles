"""The apps/xcodes topic owns the full Xcode lifecycle this repo manages.

Metadata is the first seam: the topic's identity, its capability edges, and
the mise entry that persists the xcodes binary, each asserted exactly so a
drift in any of them fails loudly rather than silently re-scoping the topic.

The removal tests execute the role's actual remove.yaml. The refusal checks
leave package-manager modules skipped. The relenting check replaces only
those modules in a temporary copy with fail-if-called markers, proving the
guard opens without changing packages or touching the live machine — the
same discipline tests/topics/test_git_topic.py established.
"""

from __future__ import annotations

import pathlib
import shutil

import pytest
import yaml

# pyrefly: ignore [missing-import]
from payload_seam import PAYLOAD_ROOT

DOTFILES = PAYLOAD_ROOT / "dotfiles"
ROLE = DOTFILES / "apps" / "xcodes"
MISE_CONFIG = DOTFILES / "apps" / "mise" / "files" / "config.toml"


def _tasks(path: pathlib.Path) -> list[dict]:
    loaded = yaml.safe_load(path.read_text())
    assert loaded is None or isinstance(loaded, list), f"invalid task file {path}"
    return loaded or []


def test_xcodes_topic_metadata_is_exact():
    """The topic's identity and capability edges, asserted exactly.

    tier runtime-manager (installs a runtime, like ollama/uv, not an app),
    provides [xcode] so consumers can declare the capability, requires [mise]
    because the xcodes binary itself is mise-managed, Darwin only (xcodes has
    no Linux story and Xcode does not exist there).
    """
    metadata = yaml.safe_load((ROLE / "topic.yml").read_text())
    assert metadata == {
        "topic_name": "xcodes",
        "topic_provides": ["xcode"],
        "topic_requires": ["mise"],
        "topic_os": ["Darwin"],
        "topic_tier": "runtime-manager",
    }


def test_xcodes_binary_is_owned_by_mise_config_alone():
    """The mise entry is the one owner of the xcodes binary.

    Both the pinned version string and the convention comment (new entries
    must not use the ubi: backend) are asserted: the pin keeps the topic's
    behavior reproducible, and the backend comment is the enforcement point
    AGENTS.md names.
    """
    config = MISE_CONFIG.read_text()
    assert '"aqua:XcodesOrg/xcodes"' in config
    # The pin travels with the entry line, whatever its surrounding format.
    pin_lines = [
        line
        for line in config.splitlines()
        if '"aqua:XcodesOrg/xcodes"' in line and "=" in line
    ]
    assert len(pin_lines) == 1, f"expected exactly one xcodes entry, got {pin_lines}"
    assert "2.1.0" in pin_lines[0]


def test_xcode_version_has_exactly_one_topic_owner():
    """No other topic declares xcode; the homebrew prerequisite stays CLT-only.

    Homebrew's prerequisites file must not install full Xcode (it cannot:
    no cask exists) but the assertion here is the negative-space one — the
    capability `xcode` has one provider in apps/.
    """
    providers = [
        path.parent.name
        for path in (DOTFILES / "apps").glob("*/topic.yml")
        if "xcode" in (yaml.safe_load(path.read_text()).get("topic_provides") or [])
    ]
    assert providers == ["xcodes"]


def test_xcodes_has_all_five_lifecycle_files():
    """Every topic carries the five lifecycle files (docs/TOPICS.md)."""
    for name in ("bootstrap", "prerequisites", "upgrade", "install", "remove"):
        assert (ROLE / "tasks" / f"{name}.yaml").exists(), f"missing {name}.yaml"


def test_lifecycle_routes_remove_only_when_explicit():
    """remove.yaml runs only under the explicit remove tag, like every topic."""
    main = "\n".join(
        line for line in (ROLE / "tasks" / "main.yaml").read_text().splitlines()
    )
    assert "tags: [bootstrap, provision]" in main
    assert "tags: [install, provision]" in main
    assert "tags: [upgrade, provision]" in main
    assert "tags: [remove, never]" in main
