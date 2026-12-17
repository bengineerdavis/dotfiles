"""One dotagents version owns the state: the pin, and only the pin, picks it.

The mise pin owns the installed dotagents. Task surfaces — the approved-sources
guard, the mise tasks, and update.sh's pre-flight — must run that pinned binary
through the mise shims, never an unversioned `@latest`, because an inventory or
sync driven by a different version than the one that installed the state is an
audit judging a different world (measured 2026-12-09: the topic installed
3.4.0 while the guard audited through @latest with 3.5.0 published).

Run:
    uv run --frozen pytest tests/topics/test_dotagents_version_owner.py -q
"""

from __future__ import annotations

import pathlib
import re

import tomllib

from payload_seam import PAYLOAD_ROOT  # pyrefly: ignore [missing-import]

REPO = PAYLOAD_ROOT.parent
MISE_CONFIG = PAYLOAD_ROOT / "dotfiles" / "apps" / "mise" / "files" / "config.toml"
GUARD_DEFAULTS = (
    PAYLOAD_ROOT / "dotfiles" / "roles" / "guards" / "defaults" / "main.yaml"
)
UPDATE_SH = PAYLOAD_ROOT / "dotfiles" / "executable_update.sh"

# Surfaces that run dotagents as part of provisioning. Each must invoke the
# pinned binary by name; none may pick a version of its own.
VERSION_CALLING_SURFACES = (MISE_CONFIG, GUARD_DEFAULTS, UPDATE_SH)


def _pin() -> str:
    config = tomllib.loads(MISE_CONFIG.read_text())
    pin = config["tools"]["npm:@sentry/dotagents"]
    assert isinstance(pin, str), (
        f"mise pin for @sentry/dotagents is not a string: {pin!r}"
    )
    return pin


def test_pin_is_declared() -> None:
    """The pin exists and is a concrete version, not latest."""
    assert re.fullmatch(r"\d+\.\d+\.\d+", _pin()), (
        "the dotagents pin must be a concrete semver — 'latest' cannot own a version"
    )


def test_surfaces_do_not_pick_a_version() -> None:
    """No provisioning surface invokes dotagents with a version of its own."""
    for surface in VERSION_CALLING_SURFACES:
        for lineno, line in enumerate(surface.read_text().splitlines(), start=1):
            stripped = line.strip()
            if stripped.startswith("#") or stripped.startswith("//"):
                continue  # comments may cite the pin or history
            assert "@sentry/dotagents@latest" not in line, (
                f"{surface.relative_to(REPO)}:{lineno} invokes @latest — "
                "run the pinned binary by name; the pin owns the version (DOT-410)"
            )


def test_surfaces_call_the_pinned_binary() -> None:
    """Each surface still runs dotagents, by bare name, on the mise shims."""
    guard_cmd = _guard_list_cmd()
    assert guard_cmd.startswith("dotagents "), (
        f"guard_dotagents_list_cmd must run the pinned binary by name, "
        f"got: {guard_cmd!r}"
    )
    update_sh = UPDATE_SH.read_text()
    assert "dotagents --user list --json" in update_sh, (
        "update.sh's skill-trust pre-flight must run the pinned binary by name"
    )


def test_npx_fallback_if_any_uses_the_pin() -> None:
    """A bootstrap npx call may exist, but only at the pinned version."""
    pin = _pin()
    for surface in VERSION_CALLING_SURFACES:
        for lineno, line in enumerate(surface.read_text().splitlines(), start=1):
            if line.strip().startswith(("#", "//")):
                continue
            for match in re.finditer(r"@sentry/dotagents@(\S+)", line):
                assert match.group(1) == pin, (
                    f"{surface.relative_to(REPO)}:{lineno} calls "
                    f"@sentry/dotagents@{match.group(1)} — only the pin ({pin}) "
                    "may be invoked explicitly"
                )


def _guard_list_cmd() -> str:
    import yaml  # placed here: only this test needs the guard default parsed

    defaults = yaml.safe_load(GUARD_DEFAULTS.read_text())
    cmd = defaults["guard_dotagents_list_cmd"]
    assert isinstance(cmd, str)
    return cmd
