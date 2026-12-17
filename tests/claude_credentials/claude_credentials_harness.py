"""The shell invocation seam for Claude profile tests."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
FRAGMENT = REPO / "home/dotfiles/apps/claude-code/files/zsh/claude.zsh"


def invoke(environment, wrapper, *args):
    """Source the fragment and run a wrapper through a real bash.

    The fragment is authored as bash: it declares ``shellcheck
    shell=bash`` and uses no zsh-only construct. It lives under
    ``files/zsh/`` because a zsh session sources it, not because
    it needs a zsh interpreter — bash and zsh both evaluate what
    it contains. Running it under bash keeps a zsh interpreter
    out of CI, where the runner does not ship one.
    """
    bash = shutil.which("bash", path=environment.get("PATH") or "")
    if bash is None:
        raise RuntimeError("bash is required for the real-shell profile tests")

    return subprocess.run(
        [
            bash,
            "--noprofile",
            "--norc",
            "-c",
            f'source "$1"; {wrapper} "${{@:2}}"',
            "claude-profile-test",
            str(FRAGMENT),
            *args,
        ],
        env=environment,
        capture_output=True,
        text=True,
        timeout=10,
    )
