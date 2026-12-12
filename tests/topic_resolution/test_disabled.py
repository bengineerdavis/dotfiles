"""Disabled topics leave the run; removal still reaches their remnants.

The state itself is tested in tests/topic_state. Here the role receives the
disabled list as an input, exactly as the parent playbook passes it, and the
suite pins the three consequences from docs/TOPICS.md § Per-machine topic
enablement: exclusion from `topics_in_run`, exclusion from `provides_map_run`,
and inclusion under a deliberate `--tags remove`.
"""

from __future__ import annotations

# pyrefly: ignore [missing-import]
from test_ordering import _order

# pyrefly: ignore [missing-import]
from test_states import topic

# pyrefly: ignore [missing-import]
from topic_resolution_harness import ORDER_HARNESS, said


def test_disabled_topic_is_excluded_and_reported(run_role):
    result = run_role(
        harness=ORDER_HARNESS,
        resolution_os_family="Darwin",
        resolution_topic_metadata=[
            topic("alpha", ["Darwin"]),
            topic("beta", ["Darwin"]),
        ],
        resolution_disabled_topics=["beta"],
    )
    assert result.returncode == 0, result.stdout
    assert _order(result) == ["alpha"]
    # Ansible renders debug messages as a quoted repr, so assert on text
    # without the topic's own quotes.
    assert said(result, "is disabled on this machine; skipped")
    assert said(result, "Re-enable with: run-role.sh")


def test_no_state_file_leaves_every_topic_in_the_run(run_role):
    result = run_role(
        harness=ORDER_HARNESS,
        resolution_os_family="Darwin",
        resolution_topic_metadata=[
            topic("alpha", ["Darwin"]),
            topic("beta", ["Darwin"]),
        ],
    )
    assert result.returncode == 0, result.stdout
    assert _order(result) == ["alpha", "beta"]
    assert not said(result, "[topic-state]")


def test_remove_still_runs_a_disabled_topic(run_role):
    result = run_role(
        harness=ORDER_HARNESS,
        resolution_os_family="Darwin",
        resolution_topic_metadata=[
            topic("alpha", ["Darwin"]),
            topic("beta", ["Darwin"]),
        ],
        resolution_disabled_topics=["beta"],
        resolution_run_remove=True,
    )
    assert result.returncode == 0, result.stdout
    assert _order(result) == ["alpha", "beta"]
    assert not said(result, "is disabled on this machine; skipped")


def test_disabled_provider_is_not_in_the_run_map(run_role):
    result = run_role(
        resolution_os_family="Darwin",
        resolution_topic_metadata=[
            topic("provider", ["Darwin"], provides=["thing"]),
            topic("consumer", ["Darwin"], requires=["thing"]),
        ],
        resolution_disabled_topics=["provider"],
    )
    assert result.returncode != 0, (
        "a consumer of a disabled provider's dep must fail: the dep is not "
        "installed and no topic in the run provides it"
    )
    assert said(result, "TOPIC_NOT_RUN")


def test_stale_disabled_name_is_reported(run_role):
    result = run_role(
        harness=ORDER_HARNESS,
        resolution_os_family="Darwin",
        resolution_topic_metadata=[topic("alpha", ["Darwin"])],
        resolution_disabled_topics=["ghost"],
    )
    assert result.returncode == 0, result.stdout
    assert said(result, "[topic-state]")
    assert said(result, "no apps/ghost/topic.yml exists")


def test_os_excluded_disabled_topic_is_not_reported_as_skipped(run_role):
    result = run_role(
        harness=ORDER_HARNESS,
        resolution_os_family="Darwin",
        resolution_topic_metadata=[
            topic("alpha", ["Darwin"]),
            topic("linux-only", ["Linux"]),
        ],
        resolution_disabled_topics=["linux-only"],
    )
    assert result.returncode == 0, result.stdout
    assert _order(result) == ["alpha"]
    assert not said(result, "is disabled on this machine; skipped")
