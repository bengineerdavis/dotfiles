# Cross-platform traps

What has actually bitten when running on both macOS and Debian. The rules that
bind are in `AGENTS.md` § Cross-platform; this is the evidence behind them.

## Per-user services

**A per-user launchd agent maps to a systemd *user* timer, not a system one.**
Same ownership, no root. It only fires while the user has a session, so report
the `loginctl enable-linger` fix rather than silently changing login behaviour.

## Network tools

**`nc -U` needs `netcat-openbsd`.** Debian ships two providers and
`netcat-traditional` has no `-U`; probe the `nc` on `PATH`, because alternatives
can point at the wrong build.

## Command flags

**BSD and GNU flags differ** for `script`, `stat`, `sed -i` and `mktemp`. Prefer
non-flag equivalents where they exist. On machines where gnubin `stat` shadows
`/usr/bin/stat` (coreutils on PATH), `stat -f` fails with a misleading
"cannot read file system information" — use `stat -x` or GNU syntax there.
Python over a portability shim, or try both forms.

## Python floors

A deployed script runs on the interpreter the host provides, not the one you
prefer. `/usr/bin/python3` is 3.10.12 on this Debian 12 host and the apt topic
invokes it by absolute path under `become`, where a mise python on `PATH` is not
the system one. `tests/test_python_floors.py` enforces the floor per file.

## mise ignores a fake home

**`mise` resolves the home directory from the passwd entry, so `HOME` and the
`XDG_*` variables do not redirect it.** Measured 2026-12-09:

```bash
env -i HOME=/tmp/fakehome mise config ls
# still reads ~/.config/mise/config.toml — the real one
```

Setting `XDG_CONFIG_HOME` or `XDG_DATA_HOME` to a scratch path changes nothing.
`MISE_CONFIG_DIR` does not redirect it either, and neither do `MISE_DATA_DIR`
or `MISE_GLOBAL_CONFIG_FILE`.

The consequence is silent. A `mise use -g` probe run from a session that
believed it was sandboxed installed 179 MB into the real data directory. The
session saw no error and no warning; it saw its own success.

To isolate mise, use a scratch project directory with its own `mise.toml`, or a
container. A fake home is not one. `docs/PERMISSIONS.md` explains why real
containment needs a sandbox; this note is the narrower trap.

An `os = [...]` scope survives `mise use` rewriting its entry: running
`mise use age@1.3.2` left `age = { version = "1.3.2", os = ["linux"] }` in
place (measured 2026-12-09). That is how to probe a cross-OS entry without
faking the home directory.
