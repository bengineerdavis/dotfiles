#!/usr/bin/env python3
"""Fake opencode CLI for LoreAI teardown tests.

Models v2.2.5 behaviours: `plugin remove` edits only the legacy
opencode.json and leaves the cache; service status, plugin API, and
restart drive the stale-service check.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

args = sys.argv[1:]
log = Path(os.environ["TEST_COMMAND_LOG"])
with log.open("a", encoding="utf-8") as handle:
    handle.write(f"opencode {' '.join(args)}\n")


def flag(name: str) -> bool:
    return bool(os.environ.get(name))


if args[:2] == ["plugin", "remove"]:
    if flag("TEST_OPENCODE_FAIL"):
        print("plugin remove failed", file=sys.stderr)
        sys.exit(1)
    config = Path(os.environ["TEST_HOME"]) / ".config" / "opencode" / "opencode.json"
    if config.exists():
        data = json.loads(config.read_text(encoding="utf-8"))
        if isinstance(data.get("plugins"), list):
            data["plugins"] = [
                name for name in data["plugins"] if name != "@loreai/opencode"
            ]
        config.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
elif args[:2] == ["service", "status"]:
    print("http://127.0.0.1:51234" if flag("TEST_SERVICE_RUNNING") else "stopped")
elif args[:2] == ["api", "get"]:
    stale = os.environ.get("TEST_SERVICE_STALE_FLAG")
    if stale and Path(stale).exists():
        print(json.dumps({"data": [{"source": {"target": "@loreai/opencode"}}]}))
    else:
        print(json.dumps({"data": []}))
elif args[:2] == ["service", "restart"]:
    stale = os.environ.get("TEST_SERVICE_STALE_FLAG")
    if stale:
        Path(stale).unlink(missing_ok=True)
sys.exit(0)
