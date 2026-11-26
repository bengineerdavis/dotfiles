"""Untracked files: refuse scratch at the repo root, advise on the rest.

Two different jobs, deliberately separated.

**Refuse.** The repository root holds governing documents. An untracked
non-document sitting there is one `git add -A` away from being committed,
and one `git status` away from being mistaken for a deliberate file.
Measured 2026-11-24: thirty-five such files had accumulated — `.a1`,
`.b4`, `.z4.raw`, `.d1`, `.bundled.desktop` — from sessions that
redirected shell output into the cwd and left it.

Failing is safe because of what "untracked" means at commit time: anything
the author intends to commit is staged by then, and so is no longer
untracked. The only untracked files left are ones nobody chose.

**Advise.** Everywhere else, an untracked file is usually real work about
to be added — a new test, a new doc, a new module. Failing on those would
punish the normal case. So they are reported with the decision they need,
and the exit status is unaffected.

The distinction between the two is the location, not the name: the same
file is scratch at the root and legitimate under `tests/`.

Why not `.gitignore` alone: an ignore rule silences the file. The point
here is to make somebody decide, and then keep the decision. A
`.gitignore` entry is one of the answers; deleting the file is the other.

Usage:
    python3 scripts/check_untracked.py              # gate (refuses
                                                    # root scratch)
    python3 scripts/check_untracked.py --advisory   # report only
    python3 scripts/check_untracked.py --root DIR   # classify elsewhere
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys

# Documents may appear at the root: the governing files live there, and a
# new one arriving untracked is ordinary work, not debris.
DOCUMENT_SUFFIXES = (".md", ".mdx")


def untracked(root: str) -> list[str]:
    """Paths git reports as untracked and not ignored, relative to root.

    `--exclude-standard` is what makes this the *unaddressed* set:
    anything a `.gitignore` already covers never appears, so a rule that
    fires here is firing on something nobody has decided about.
    """
    result = subprocess.run(
        ["git", "-C", root, "ls-files", "--others", "--exclude-standard"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        # Not a git repository, or git is unavailable: nothing to check,
        # and failing here would blame the caller for their environment.
        return []
    return [p for p in result.stdout.splitlines() if p.strip()]


def at_root(path: str) -> bool:
    """True when the path sits directly at the top of the repository."""
    return "/" not in path


def is_document(path: str) -> bool:
    """True for the prose suffixes the repository root is allowed to hold."""
    return path.lower().endswith(DOCUMENT_SUFFIXES)


def looks_like_scratch(path: str) -> bool:
    """A leading-dot short stem, the shape a throwaway redirect takes."""
    name = os.path.basename(path)
    if not name.startswith("."):
        return False
    stem = name.split(".")[1] if name.count(".") >= 1 else ""
    return bool(stem) and len(stem) <= 2 and stem.isalnum()


def guidance(path: str, root: bool) -> str:
    """The decision this file needs, in the terms of where it sits.

    Naming the two acceptable answers matters more than the refusal: a
    gate that says only "no" gets worked around, and the workaround is
    usually `git add -A`.
    """
    ignore = f"echo '{path}' >> .gitignore"
    if root:
        if looks_like_scratch(path):
            return (
                f"delete it (looks like a shell redirect):  rm {path}\n"
                f"       or, if it is a real local artefact:    {ignore}"
            )
        return (
            f"this is scratch at the repo root — decide:\n"
            f"       delete it:                              rm {path}\n"
            f"       or keep it locally:                     {ignore}\n"
            f"       or it is intended — stage it:           git add {path}"
        )
    if looks_like_scratch(path):
        return f"looks like scratch: rm {path}  (or ignore it)"
    return f"decide: git add {path} (intended) or rm {path}"


def main(argv: list[str]) -> int:
    """Run the gate. Returns 1 only for root scratch, unless advisory."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--advisory",
        action="store_true",
        help="report every untracked file, never fail",
    )
    parser.add_argument(
        "--root",
        default=".",
        help="repository to inspect (default: the current directory)",
    )
    args = parser.parse_args(argv[1:])

    paths = untracked(args.root)
    root_scratch = [p for p in paths if at_root(p) and not is_document(p)]
    elsewhere = [p for p in paths if not at_root(p)]

    if root_scratch:
        print(
            f"Refusing {len(root_scratch)} untracked non-document "
            f"file(s) at the repository root:",
            file=sys.stderr,
        )
        for p in sorted(root_scratch):
            print(f"  {p} — {guidance(p, root=True)}", file=sys.stderr)

    if elsewhere and (args.advisory or not root_scratch):
        # Advisory only, and only when it will not be buried under the
        # refusal above: the two messages answer different questions and
        # mixing them makes the failure hard to read.
        print(
            f"{len(elsewhere)} untracked file(s) outside the root — "
            f"each needs a decision, none blocks:",
            file=sys.stderr,
        )
        for p in sorted(elsewhere):
            print(f"  {p} — {guidance(p, root=False)}", file=sys.stderr)

    if args.advisory:
        return 0
    return 1 if root_scratch else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
