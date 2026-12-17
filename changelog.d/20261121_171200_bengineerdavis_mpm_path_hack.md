**Fixed**

- Removed the mpm PATH hack from `.zshrc` — it prepended the python3 binary (not a directory) to PATH, so it never exposed mpm's bin dir, and mpm was never installed. `mise activate` already handles the PATH; python3 resolves through it.
