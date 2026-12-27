"""Constants shared by the quarantine fixtures and tests.

Deliberately not conftest.py: every conftest is imported as a top-level
module named `conftest`, so `from conftest import ...` resolves to whichever
one pytest imported first. See tests/guards/guard_harness.py.
"""

from __future__ import annotations

import re

# pyrefly: ignore [missing-import]
from payload_seam import PAYLOAD_ROOT

SCRIPT = PAYLOAD_ROOT / "bin" / "executable_quarantine"

# Age prints two identity forms: the classic X25519 key
# (AGE-SECRET-KEY-1...) and, as of 1.4.0, a post-quantum hybrid
# ML-KEM-768 + X25519 key (AGE-SECRET-KEY-PQ-1...) which is the default.
# Measured 2026-12-27 from `quarantine init` and `age-keygen` under age
# v1.4.0. Kept minimal — widen further only when a new format is measured,
# not speculated.
SECRET_RE = re.compile(r"AGE-SECRET-KEY-(?:PQ-)?1[A-Z0-9]+")
