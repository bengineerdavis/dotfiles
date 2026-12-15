"""Shared fake-xcodes harness for the apps/xcodes topic suites.

The fake is a stdlib script that records each invocation as a JSON line in
$XCODES_LOG and answers from $XCODES_FAKE_STATE (a JSON file the test
writes: installed versions, selected version, rc overrides). Installing it
on PATH lets the role's real task files run without touching the live
machine; assertions read what the fake was asked to do.
"""

from __future__ import annotations

import json
import os
import textwrap

import pytest

FAKE_XCODES = textwrap.dedent(
    """\
    #!/usr/bin/env python3
    import json, os, sys
    log = os.environ["XCODES_LOG"]
    state = json.load(open(os.environ["XCODES_FAKE_STATE"]))
    with open(log, "a") as fh:
        fh.write(json.dumps({"argv": sys.argv[1:]}) + "\\n")
    argv = sys.argv[1:]
    if argv[:1] == ["installed"]:
        versions = state.get("installed", [])
        selected = state.get("selected", "")
        for v in versions:
            # xcodes prints the full release triple, not the pin: 27.0
            # shows as 27.0.0+27A266a (measured live 2026-12-14). Under a
            # non-TTY there is NO (Selected) marker — selection is
            # answered by xcode-select -p, which the harness fakes below
            # (measured live 2026-12-15).
            line = f"{v}.0+27A266a (build) [Apple Silicon]"
            print(line + "\\t" + os.path.join(
                os.environ.get("XCODES_DIRECTORY", "/Fake/Applications"),
                f"Xcode-{v}.app"))
        sys.exit(0)
    if argv[:1] == ["download"]:
        version = argv[1]
        # Simulate the .xip landing in the archive dir.
        xip = os.path.join(
            os.environ["XCODES_ARCHIVE_DIR"], f"Xcode-{version}+fake.xip"
        )
        open(xip, "w").close()
        sys.exit(state.get("download_rc", 0))
    if argv[:1] == ["install"]:
        rc = state.get("install_rc", 0)
        if rc != 0:
            print(
                "Enter the 6 digit code from one of your trusted devices:",
                file=sys.stderr,
            )
        else:
            state.setdefault("installed", []).append(argv[1])
            json.dump(state, open(os.environ["XCODES_FAKE_STATE"], "w"))
        sys.exit(rc)
    if argv[:1] == ["select"]:
        state["selected"] = argv[1]
        json.dump(state, open(os.environ["XCODES_FAKE_STATE"], "w"))
        sys.exit(state.get("select_rc", 0))
    if argv[:1] == ["uninstall"]:
        sys.exit(state.get("uninstall_rc", 0))
    sys.exit(64)
    """
)


@pytest.fixture()
def fake_xcodes(tmp_path, monkeypatch):
    """A PATH-shimmed fake xcodes with a per-test state file and log."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    fake_apps = tmp_path / "Fake" / "Applications"
    fake_apps.mkdir(parents=True)
    shim = bin_dir / "xcodes"
    shim.write_text(FAKE_XCODES)
    shim.chmod(0o755)
    # Fake xcode-select too: the topic reads selection from
    # `xcode-select -p` (the (Selected) marker is absent under a
    # non-TTY), and the real one must never be touched by tests.
    fake_selected = bin_dir / "xcode-select"
    fake_selected.write_text(
        "#!/usr/bin/env python3\n"
        "import json, os, sys\n"
        "if sys.argv[1:2] != ['-p']:\n"
        "    sys.exit(64)\n"
        "state = json.load(open(os.environ['XCODES_FAKE_STATE']))\n"
        "sel = state.get('selected', '')\n"
        "if sel:\n"
        "    apps = os.environ.get('XCODES_DIRECTORY', '/Fake/Applications')\n"
        "    print(os.path.join(apps, f'Xcode-{sel}.0.app', 'Contents', 'Developer'))\n"
        "else:\n"
        "    print('/Fakedeveloper')\n"
    )
    fake_selected.chmod(0o755)
    state = tmp_path / "state.json"
    log = tmp_path / "calls.log"
    archive = tmp_path / "Archives" / "xcode"
    archive.mkdir(parents=True)
    state.write_text(json.dumps({"installed": [], "selected": ""}))
    monkeypatch.setenv("PATH", f"{bin_dir}:{os.environ['PATH']}")
    monkeypatch.setenv("XCODES_LOG", str(log))
    monkeypatch.setenv("XCODES_FAKE_STATE", str(state))
    monkeypatch.setenv("XCODES_ARCHIVE_DIR", str(archive))
    monkeypatch.setenv("XCODES_DIRECTORY", str(fake_apps))
    return {
        "state": state,
        "log": log,
        "archive": archive,
        "apps": fake_apps,
        "calls": lambda: (
            [
                json.loads(line)["argv"]
                for line in log.read_text().splitlines()
                if line.strip()
            ]
            if log.exists()
            else []
        ),
    }
