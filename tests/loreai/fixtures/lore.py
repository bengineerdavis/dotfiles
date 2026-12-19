#!/usr/bin/env python3
"""Fake `lore` executable: log the invocation and succeed."""

from __future__ import annotations

import os
import sys
from pathlib import Path

log = Path(os.environ["TEST_COMMAND_LOG"])
with log.open("a", encoding="utf-8") as handle:
    handle.write(f"lore {' '.join(sys.argv[1:])}\n")
sys.exit(0)
