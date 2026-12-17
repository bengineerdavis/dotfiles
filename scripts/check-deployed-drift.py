#!/usr/bin/env python3
"""Report files in the deployed ~/dotfiles that chezmoi does not manage.

Why this exists: on 2026-12-17 a manual version of this comparison found 238
unmanaged files in the deployed tree, 80 of them stale pre-roles `main.yml`
files — 48 shadowing a source `main.yaml` for 16 topics because Ansible
resolves `main.yml` before `main.yaml`. No single command surfaced that; it
took a throwaway Python script. This is the command.

Read-only. Exit 0 even when unmanaged or shadowing files are found; it is a
report, not a gate (DOT-438 owns cleanup and any guard).

Usage: scripts/check-deployed-drift.py [--target PATH]
"""

from __future__ import annotations

import argparse
import pathlib
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
HOME = pathlib.Path.home()
# Per-run caches and ephemeral state are not drift.
IGNORED_DIR_NAMES = {
    ".ansible",
    ".cache",
    ".git",
    ".molecule",
    "__pycache__",
}


def managed_paths(target: pathlib.Path) -> set[str]:
    """Home-relative paths chezmoi manages under `target`."""
    out = subprocess.run(
        ["chezmoi", "managed", str(target)],
        capture_output=True,
        text=True,
        check=False,
    )
    if out.returncode != 0:
        raise SystemExit(f"chezmoi managed failed: {out.stderr.strip()}")
    return {line.strip() for line in out.stdout.splitlines() if line.strip()}


def deployed_files(target: pathlib.Path) -> list[pathlib.Path]:
    files = []
    for path in target.rglob("*"):
        if not path.is_file():
            continue
        if any(part in IGNORED_DIR_NAMES for part in path.relative_to(target).parts):
            continue
        files.append(path)
    return sorted(files)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--target",
        default=str(HOME / "dotfiles"),
        help="deployed directory to inspect (default: ~/dotfiles)",
    )
    args = parser.parse_args(argv)

    target = pathlib.Path(args.target).expanduser().resolve()
    if not target.is_dir():
        raise SystemExit(f"not a directory: {target}")

    managed = managed_paths(target)
    files = deployed_files(target)
    unmanaged = [p for p in files if str(p.relative_to(HOME)) not in managed]

    print(f"target: {target}")
    print(f"managed entries: {len(managed)}")
    print(f"deployed files: {len(files)}")
    print(f"unmanaged files: {len(unmanaged)}")

    by_area: dict[str, int] = {}
    for path in unmanaged:
        rel = path.relative_to(target).parts
        area = rel[0] if len(rel) > 1 else "(top level)"
        by_area[area] = by_area.get(area, 0) + 1
    print("\nunmanaged by area:")
    for area, count in sorted(by_area.items(), key=lambda kv: (-kv[1], kv[0])):
        print(f"  {count:4d}  {area}")

    # Ansible loads tasks/main.yml before tasks/main.yaml; a stale .yml beside
    # a source .yaml silently runs old code.
    shadows = []
    for path in unmanaged:
        if path.suffix != ".yml":
            continue
        rel_home = path.relative_to(HOME)
        source_yaml = REPO / "home" / rel_home.with_suffix(".yaml")
        if source_yaml.is_file():
            shadows.append((path.relative_to(target), source_yaml.relative_to(REPO)))
    print(f"\nunmanaged .yml shadowing a source .yaml: {len(shadows)}")
    for deployed_rel, source_rel in shadows:
        print(f"  {deployed_rel}  shadows  {source_rel}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
