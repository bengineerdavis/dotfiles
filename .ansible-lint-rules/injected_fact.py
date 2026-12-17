"""Catch bare top-level fact vars: the INJECT_FACTS_AS_VARS deprecation.

ansible-core 2.24 stops injecting facts as top-level vars, so
`ansible_env`, `ansible_hostname`, `ansible_date_time` and
`ansible_user_dir` stop resolving there. ansible-lint's own
`deprecations` rules do not cover this class: measured 2026-11-09, a
play reading `{{ ansible_env.HOME }}` passed clean at the `production`
profile.

Scans expression positions, not raw file text. Measured 2026-11-09: a
`matchtask` version found 10 of this tree's 37 references; scanning the
parsed YAML and its Jinja blocks finds all of them without flagging
prose
that merely names a fact var.
"""

from __future__ import annotations

import re
from typing import Any

from ansiblelint.rules import AnsibleLintRule

# `ansible_*` names that are NOT facts, so they survive 2.24 unchanged.
# Magic variables from the Ansible special-variables reference plus the
# connection/become/ssh variables; facts are anything else prefixed.
MAGIC = frozenset(
    {
        "ansible_check_mode",
        "ansible_collection_name",
        "ansible_config_file",
        "ansible_dependent_role_names",
        "ansible_diff_mode",
        "ansible_failed_result",
        "ansible_failed_task",
        "ansible_forks",
        "ansible_index_var",
        "ansible_inventory_sources",
        "ansible_limit",
        "ansible_loop",
        "ansible_loop_var",
        "ansible_managed",
        "ansible_play_batch",
        "ansible_play_hosts",
        "ansible_play_hosts_all",
        "ansible_play_name",
        "ansible_play_role_names",
        "ansible_playbook_python",
        "ansible_role_name",
        "ansible_role_names",
        "ansible_run_tags",
        "ansible_search_path",
        "ansible_skip_tags",
        "ansible_verbosity",
        "ansible_version",
        # connection / become / shell variables (not facts)
        "ansible_become",
        "ansible_become_exe",
        "ansible_become_flags",
        "ansible_become_method",
        "ansible_become_password",
        "ansible_become_user",
        "ansible_connection",
        "ansible_delegated_host",
        "ansible_delegated_vars",
        "ansible_host",
        "ansible_module",
        "ansible_network_os",
        "ansible_password",
        "ansible_playbook_pid",
        "ansible_port",
        "ansible_python_interpreter",
        "ansible_search_path",
        "ansible_shell_executable",
        "ansible_shell_type",
        "ansible_syslog_facility",
        "ansible_user",
        "ansible_async_watchdog_pid",
        "ansible_job_id",
    }
)

# Plugin-defined connection variables (`ansible_ssh_port`,
# `ansible_winrm_transport`, ...). Prefixes, not an exhaustive list: the
# docs
# say every connection plugin adds its own. None of these prefixes is a
# fact.
MAGIC_PREFIXES = (
    "ansible_become_",
    "ansible_docker_",
    "ansible_network_",
    "ansible_ssh_",
    "ansible_sudo_",
    "ansible_winrm_",
)

# The supported form is not a fact var. The rule's first version
# reported it, which is why a negative test case exists.
ALLOWED = MAGIC | {"ansible_facts"}

# Fields whose value is an Ansible expression even without `{{ }}`
# braces.
EXPRESSION_FIELDS = frozenset(
    {"when", "changed_when", "failed_when", "loop", "until", "that"}
)

# A bare reference: preceded by neither a word character nor a dot,
# so `ansible_facts['env']` and `not_ansible_env` do not match.
PATTERN = re.compile(r"(?<![\w.])ansible_[a-z][a-z0-9_]*")

# `{{ ... }}` and `{% ... %}` spans, possibly across lines.
JINJA_BLOCK = re.compile(r"\{\{.*?\}\}|\{%.*?%\}", re.S)


def _is_allowed(name: str) -> bool:
    return name in ALLOWED or name.startswith(MAGIC_PREFIXES)


def _bad_names(text: str) -> set[str]:
    return {m.group(0) for m in PATTERN.finditer(text) if not _is_allowed(m.group(0))}


def _scan_raw(node: Any, found: set[str]) -> None:
    """Scan an expression field: code with or without braces."""
    if isinstance(node, str):
        found.update(_bad_names(node))
    elif isinstance(node, list):
        for item in node:
            _scan_raw(item, found)
    elif isinstance(node, dict):
        for value in node.values():
            _scan_raw(value, found)


def _scan_jinja(text: str, found: set[str]) -> None:
    for block in JINJA_BLOCK.findall(text):
        found.update(_bad_names(block))


def _scan_value(node: Any, found: set[str]) -> None:
    if isinstance(node, dict):
        for key, value in node.items():
            if key in EXPRESSION_FIELDS:
                _scan_raw(value, found)
            else:
                _scan_value(value, found)
            if isinstance(key, str):
                _scan_jinja(key, found)
    elif isinstance(node, list):
        for item in node:
            _scan_value(item, found)
    elif isinstance(node, str):
        _scan_jinja(node, found)


def _strip_comment(line: str) -> str:
    """Drop a YAML `#` comment, ignoring quoted strings."""
    out: list[str] = []
    quote: str | None = None
    i = 0
    while i < len(line):
        ch = line[i]
        if quote:
            out.append(ch)
            if ch == "\\" and i + 1 < len(line):
                out.append(line[i + 1])
                i += 2
                continue
            if ch == quote:
                quote = None
        elif ch in ("'", '"'):
            quote = ch
            out.append(ch)
        elif ch == "#":
            break
        else:
            out.append(ch)
        i += 1
    return "".join(out)


def _line_of(content: str, name: str) -> int:
    for lineno, line in enumerate(content.splitlines(), 1):
        if name in _strip_comment(line):
            return lineno
    return 1


class InjectedFactRule(AnsibleLintRule):
    """Bare top-level fact vars are deprecated in ansible-core 2.24."""

    id = "injected-fact-vars"
    description = (
        "Use ansible_facts[...] instead of a bare top-level fact var; "
        "injecting facts as top-level vars is removed in ansible-core 2.24"
    )
    severity = "HIGH"
    tags = ["deprecations"]
    version_changed = "0.0.1"

    def matchyaml(self, file: Any) -> list:
        content = getattr(file, "content", None)
        if content is None:
            return []

        found: set[str] = set()
        data = getattr(file, "data", None)
        if data is not None:
            _scan_value(data, found)
        else:
            # Templates and other non-YAML files: only Jinja blocks are
            # code.
            _scan_jinja(content, found)

        if not found:
            return []

        # One finding per deprecated name, pointed at its first code
        # line.
        return [
            self.create_matcherror(
                message=(
                    f"bare top-level fact var `{name}`; use ansible_facts[...] instead"
                ),
                lineno=_line_of(content, name),
                filename=file,
                tag=f"deprecations[{self.id}]",
            )
            for name in sorted(found)
        ]
