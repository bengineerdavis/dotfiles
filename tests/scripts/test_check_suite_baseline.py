"""The baseline gate reads JUnit XML, and its decisions are the ones we want.

Every test here runs real pytest on a small fixture module and judges the XML it
writes. That matters: an earlier version of this suite fed hand-written text to a
regex, so it stayed green while the parser's assumptions about pytest's output
format were wrong in four ways (roborev job 853). Generating the report with
pytest itself makes the fixtures honest — and when pytest changes its output,
these tests notice.

The gate has two directions to prove: it must DECLINE a run it cannot trust, and
it must PROCEED on one it can. A guard that fails closed and a guard that never
runs are indistinguishable, so both are tested at the process level via main().
"""

from __future__ import annotations

import importlib.util
import os
import pathlib
import subprocess
import sys
import textwrap

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]

_spec = importlib.util.spec_from_file_location(
    "check_suite_baseline", REPO / "scripts" / "check_suite_baseline.py"
)
assert _spec is not None and _spec.loader is not None
check = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check)

KNOWN = sorted(check.EXPECTED_FAILURES)


def _pyproject(tmp_path: pathlib.Path) -> None:
    """Let pytest resolve the fixture's node IDs from the temp directory.

    rootdir determines how `file` is written, so the fixture needs its own
    rootdir; without it the id carries a `../..` prefix.
    """
    (tmp_path / "pyproject.toml").write_text("")


def _run_pytest(tmp_path: pathlib.Path, source: str) -> pathlib.Path:
    """Run real pytest on `source` and return the XML report it wrote."""
    _pyproject(tmp_path)
    (tmp_path / "test_fixture.py").write_text(textwrap.dedent(source))
    report = tmp_path / "report.xml"
    subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            str(tmp_path / "test_fixture.py"),
            "-q",
            "--junitxml",
            str(report),
            "-o",
            "junit_family=xunit1",
        ],
        cwd=tmp_path,
        capture_output=True,
        check=False,
    )
    assert report.is_file(), "pytest did not write a report"
    return report


def _gate(report, exit_code: int = 1) -> int:
    """Call main() the way CI does: exit status plus completion marker.

    The marker is required, so every call must have one. Tests that exercise
    the marker itself pass their own via `_gate_with_marker`.
    """
    marker = pathlib.Path(str(report) + ".complete")
    if not marker.exists():
        marker.write_text("collected=1\nreported=1\nexitstatus=0\n")
    return check.main(
        [
            str(report),
            "--pytest-exit-code",
            str(exit_code),
            "--completion-marker",
            str(marker),
        ]
    )


def _id_of(tmp_path: pathlib.Path, test_name: str) -> str:
    """The node ID pytest itself reports for a fixture test."""
    report = _run_pytest(
        tmp_path,
        """
        def test_placeholder():
            assert False
        """,
    )
    root = check.load_report(report)
    ids = check.failed_ids(root)
    assert len(ids) == 1
    return ids.pop().replace("test_placeholder", test_name)


def _report_with(tmp_path: pathlib.Path, body: str) -> pathlib.Path:
    return _run_pytest(tmp_path, body)


# ── It proceeds when it may ────────────────────────────────────────────────


def test_a_failure_in_the_baseline_is_accepted(tmp_path, monkeypatch, capsys):
    """A known failure is green, and the gate says what it read."""
    known = KNOWN[0]
    monkeypatch.setattr(check, "EXPECTED_FAILURES", frozenset({known}))
    report = tmp_path / "r.xml"
    report.write_text(
        f"""<?xml version="1.0"?>
<testsuites><testsuite name="pytest" tests="2" failures="1" errors="0">
  <testcase file="{known.split("::")[0]}" name="{known.split("::")[1]}"
            classname="{known.split("::")[0].removesuffix(".py").replace("/", ".")}">
    <failure message="boom" />
  </testcase>
  <testcase file="tests/other/test_x.py" name="test_ok"
            classname="tests.other.test_x" />
</testsuite></testsuites>
"""
    )
    assert _gate(report) == 0
    assert "baseline already knows about" in capsys.readouterr().out


def test_an_all_passing_run_is_green(tmp_path, monkeypatch, capsys):
    """With an empty baseline a clean run passes."""
    monkeypatch.setattr(check, "EXPECTED_FAILURES", frozenset())
    report = _report_with(
        tmp_path,
        """
        def test_a():
            assert True
        """,
    )
    assert _gate(report) == 0


# ── It declines when it must ───────────────────────────────────────────────


def test_a_regression_is_reported(tmp_path, monkeypatch, capsys):
    """A failure outside the baseline fails the gate and names itself."""
    monkeypatch.setattr(check, "EXPECTED_FAILURES", frozenset())
    report = _report_with(
        tmp_path,
        """
        def test_broken():
            assert False, "boom"
        """,
    )
    assert _gate(report) == 1
    err = capsys.readouterr().err
    assert "test_fixture.py::test_broken" in err


def test_an_empty_selection_is_not_green(tmp_path, monkeypatch, capsys):
    """Pytest on a selection that matches nothing writes a zero-test report.

    That report is well-formed XML and carries a summary-shaped `tests="0"`,
    which is why the text-parsing version passed it.
    """
    monkeypatch.setattr(check, "EXPECTED_FAILURES", frozenset())
    _pyproject(tmp_path)
    report = tmp_path / "empty.xml"
    subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "no_such_file.py",
            "--junitxml",
            str(report),
            "-o",
            "junit_family=xunit1",
        ],
        cwd=tmp_path,
        capture_output=True,
        check=False,
    )
    assert _gate(report) == 2
    assert "no test cases" in capsys.readouterr().err


def test_a_missing_report_is_an_error(tmp_path, capsys):
    """No report means the run did not finish, which is not a pass."""
    assert _gate(tmp_path / "absent.xml") == 2
    assert "no test ever ran" in capsys.readouterr().err


def test_a_truncated_report_is_an_error(tmp_path, capsys):
    """Pytest writes the file as it finishes; a half-written one is unknown."""
    report = tmp_path / "partial.xml"
    report.write_text("<testsuites><testsuite tests='4'")
    assert _gate(report) == 2
    assert "not valid XML" in capsys.readouterr().err


def test_a_report_without_file_attributes_is_an_error(tmp_path, capsys):
    """xunit2 has no `file`, and guessing a path from dots is not allowed."""
    report = tmp_path / "v2.xml"
    report.write_text(
        """<?xml version="1.0"?>
<testsuites><testsuite name="pytest" tests="1" failures="1" errors="0">
  <testcase classname="tests.thing" name="test_x"><failure message="b" /></testcase>
</testsuite></testsuites>
"""
    )
    assert _gate(report) == 2
    assert "junit_family=xunit1" in capsys.readouterr().err


# ── The four defects roborev job 853 found, each pinned ────────────────────


def test_a_node_id_containing_the_explanation_separator_is_exact(tmp_path):
    """Finding 1: " - " inside a parametrize id must not split the id.

    The text parser truncated at that sequence, so a NEW test whose id shared
    the prefix inherited the baseline entry and passed unseen.
    """
    report = _report_with(
        tmp_path,
        """
        import pytest

        @pytest.mark.parametrize("x", ["plain", "with - separator"])
        def test_ids(x):
            assert False, "boom"
        """,
    )
    ids = check.failed_ids(check.load_report(report))
    assert ids == {
        "test_fixture.py::test_ids[plain]",
        "test_fixture.py::test_ids[with - separator]",
    }


def test_an_error_after_a_passed_count_is_seen(tmp_path):
    """Finding 2: `1 failed, 10 passed, 1 error` reports two abnormal outcomes.

    The text parser attached `error` only when it followed `failed` directly, so
    a real error vanished from the count.
    """
    report = _report_with(
        tmp_path,
        """
        import pytest

        @pytest.fixture
        def broken():
            yield
            raise RuntimeError("teardown blew up")

        def test_passes():
            assert True

        def test_errors_in_teardown(broken):
            assert True
        """,
    )
    root = check.load_report(report)
    ids = check.failed_ids(root)
    assert ids == {"test_fixture.py::test_errors_in_teardown"}
    suite = next(root.iter("testsuite"))
    assert int(suite.get("errors") or 0) == 1


def test_a_test_failing_and_erroring_is_counted_twice(tmp_path, monkeypatch, capsys):
    """Finding 3: call failure plus teardown error is a VALID log, not a broken one.

    The text-parsing gate compared a set of ids against an event count, so this
    legitimate pair looked like missing evidence and was rejected. Here both
    events are named in the baseline and the run must pass.
    """
    report = _report_with(
        tmp_path,
        """
        import pytest

        @pytest.fixture
        def broken():
            yield
            raise RuntimeError("teardown blew up")

        def test_fails_then_errors(broken):
            assert False, "call failed"
        """,
    )
    root = check.load_report(report)
    case_id = "test_fixture.py::test_fails_then_errors"
    monkeypatch.setattr(check, "EXPECTED_FAILURES", frozenset({case_id}))
    assert _gate(report) == 0
    assert "baseline already knows about" in capsys.readouterr().out


def test_captured_output_is_not_mistaken_for_results(tmp_path, monkeypatch, capsys):
    """Finding 4: a test printing summary-like text cannot change the verdict.

    The text parser took the first summary-shaped line anywhere in the log, so
    a test echoing `=== 999 failed` claimed 999 outcomes.
    """
    monkeypatch.setattr(check, "EXPECTED_FAILURES", frozenset())
    report = _report_with(
        tmp_path,
        """
        def test_noisy():
            print("=== 999 failed, 0 passed in 0.01s")
            assert True
        """,
    )
    assert _gate(report) == 0


def test_ids_are_built_from_the_file_attribute(tmp_path):
    """The id is assembled from `file`, never inferred from a dotted classname."""
    report = _report_with(
        tmp_path,
        """
        def test_x():
            assert False
        """,
    )
    root = check.load_report(report)
    case = next(c for c in root.iter("testcase") if c.find("failure") is not None)
    assert case.get("file") == "test_fixture.py"
    assert check.node_id(case) == "test_fixture.py::test_x"


def test_a_stale_baseline_entry_is_reported_but_not_fatal(
    tmp_path, monkeypatch, capsys
):
    """A known failure that now passes is a note, not a red gate."""
    monkeypatch.setattr(check, "EXPECTED_FAILURES", frozenset({"gone.py::test_gone"}))
    report = _report_with(
        tmp_path,
        """
        def test_ok():
            assert True
        """,
    )
    assert _gate(report) == 0
    assert "gone.py::test_gone" in capsys.readouterr().err


@pytest.mark.parametrize("known", KNOWN[:1])
def test_the_real_baseline_entries_are_shaped_like_pytest_ids(known):
    """Guard against a baseline entry that pytest could never emit."""
    assert "::" in known
    assert not known.endswith(".py")


def test_a_class_method_is_not_confused_with_a_module_level_test(tmp_path):
    """Finding from job 856: the class is part of the node ID.

    pytest reports `file.py::TestClass::test_method`. Dropping the class
    collapsed a module-level `test_same` together with `TestOne.test_same` and
    `TestTwo.test_same` into one id, so a class-based regression could alias a
    module-level baseline entry and pass unseen.
    """
    report = _report_with(
        tmp_path,
        """
        class TestOne:
            def test_same(self):
                assert False, "boom"

        class TestTwo:
            def test_same(self):
                assert False, "boom"

        def test_same():
            assert False, "boom"
        """,
    )
    ids = check.failed_ids(check.load_report(report))
    assert ids == {
        "test_fixture.py::TestOne::test_same",
        "test_fixture.py::TestTwo::test_same",
        "test_fixture.py::test_same",
    }


def test_a_class_failure_does_not_inherit_a_module_level_baseline_entry(
    tmp_path, monkeypatch, capsys
):
    """The alias itself: only the module-level test is known, so the class fails.

    Before the fix both ids rendered as `test_fixture.py::test_same`, the run
    looked known, and the gate passed.
    """
    monkeypatch.setattr(
        check, "EXPECTED_FAILURES", frozenset({"test_fixture.py::test_same"})
    )
    report = _report_with(
        tmp_path,
        """
        class TestOne:
            def test_same(self):
                assert False, "boom"

        def test_same():
            assert False, "boom"
        """,
    )
    assert _gate(report) == 1
    err = capsys.readouterr().err
    assert "test_fixture.py::TestOne::test_same" in err


def test_a_nested_class_id_uses_double_colons(tmp_path):
    """Finding from job 864: pytest nests classes with `::`, not dots.

    `classname` carries `TestOuter.TestInner`; emitting `TestOuter.TestInner`
    produced an id pytest never prints, so a CORRECT baseline entry failed to
    match and the run went red for the wrong reason.
    """
    report = _report_with(
        tmp_path,
        """
        class TestOuter:
            class TestInner:
                def test_method(self):
                    assert False, "boom"
        """,
    )
    ids = check.failed_ids(check.load_report(report))
    assert ids == {"test_fixture.py::TestOuter::TestInner::test_method"}


def test_a_nested_class_entry_in_the_baseline_is_accepted(
    tmp_path, monkeypatch, capsys
):
    """The nested-class id must match what a human would write in the baseline."""
    monkeypatch.setattr(
        check,
        "EXPECTED_FAILURES",
        frozenset({"test_fixture.py::TestOuter::TestInner::test_method"}),
    )
    report = _report_with(
        tmp_path,
        """
        class TestOuter:
            class TestInner:
                def test_method(self):
                    assert False, "boom"
        """,
    )
    assert _gate(report) == 0


def test_an_interrupted_run_is_not_green(tmp_path, capsys):
    """Finding from job 864: an interruption leaves a well-formed, partial report.

    `pytest.exit(returncode=2)` after one passing test writes `tests="1"` — a
    report that looks complete. Tests after it never ran, so a regression among
    them would pass CI unseen. pytest's exit status is what says so.
    """
    report = _report_with(
        tmp_path,
        """
        import pytest

        def test_one():
            assert True

        def test_two():
            pytest.exit("interrupted", returncode=2)

        def test_three():
            assert False, "never runs"
        """,
    )
    # The status is what distinguishes this from a complete run.
    assert _gate(report, 2) == 2
    assert "interrupted or" in capsys.readouterr().err


def test_the_exit_status_is_required_not_optional(tmp_path, capsys):
    """A gate safe only when the caller remembers a flag is not a gate.

    The earlier version defaulted `--pytest-exit-code` to None and accepted it,
    so running the script by hand on an interrupted run returned 0 (job 868).
    Omitting the flag must now be a hard error.
    """
    report = _report_with(
        tmp_path,
        """
        def test_ok():
            assert True
        """,
    )
    # argparse raises rather than returning, and it exits 2 — the same code the
    # gate uses for "cannot judge this run", which is what matters.
    with pytest.raises(SystemExit) as exit_info:
        check.main([str(report)])
    assert exit_info.value.code == 2
    assert "--pytest-exit-code" in capsys.readouterr().err


def test_a_completed_run_passes_either_finishing_status(tmp_path, monkeypatch, capsys):
    """0 and 1 both mean the run finished; only the failure list decides."""
    monkeypatch.setattr(check, "EXPECTED_FAILURES", frozenset())
    report = _report_with(
        tmp_path,
        """
        def test_ok():
            assert True
        """,
    )
    assert _gate(report, 0) == 0
    capsys.readouterr()
    assert _gate(report, 1) == 0


def test_a_report_whose_tallies_exceed_its_detail_is_not_green(tmp_path, capsys):
    """A truncated report claims failures it does not list."""
    report = tmp_path / "short.xml"
    report.write_text(
        """<?xml version="1.0"?>
<testsuites><testsuite name="pytest" tests="3" failures="2" errors="0">
  <testcase file="t.py" name="test_a" classname="t">
    <failure message="boom" />
  </testcase>
</testsuite></testsuites>
"""
    )
    assert _gate(report) == 2
    assert "carries 1" in capsys.readouterr().err


# ── Completion marker (job 889) ───────────────────────────────────────────


def test_an_early_exit_with_status_zero_is_rejected_by_the_marker(
    tmp_path, monkeypatch, capsys
):
    """`pytest.exit(returncode=0)` writes a report that looks like success.

    The XML is structurally identical to a clean run of the one test that
    executed — same shape, zero failures, every later test absent. Only the
    counted-versus-reported comparison separates them.
    """
    monkeypatch.setattr(check, "EXPECTED_FAILURES", frozenset())
    report = _report_with(
        tmp_path,
        """
        import pytest

        def test_one():
            assert True

        def test_two():
            pytest.exit("deliberate stop", returncode=0)

        def test_three():
            assert False, "would fail if run"
        """,
    )
    marker = tmp_path / "completion.txt"
    marker.write_text("collected=3\nreported=1\nexitstatus=0\n")
    argv = [str(report), "--pytest-exit-code", "0", "--completion-marker", str(marker)]
    assert check.main(argv) == 2
    assert "stopped early" in capsys.readouterr().err


def test_a_complete_run_satisfies_its_marker(tmp_path, monkeypatch, capsys):
    """Collected == reported is what proves every item ran."""
    monkeypatch.setattr(check, "EXPECTED_FAILURES", frozenset())
    report = _report_with(
        tmp_path,
        """
        def test_ok():
            assert True
        """,
    )
    marker = tmp_path / "completion.txt"
    marker.write_text("collected=1\nreported=1\nexitstatus=0\n")
    argv = [str(report), "--pytest-exit-code", "0", "--completion-marker", str(marker)]
    assert check.main(argv) == 0


def test_a_missing_marker_is_rejected(tmp_path, monkeypatch, capsys):
    """A session that crashed wrote no marker, so nothing proves it finished."""
    monkeypatch.setattr(check, "EXPECTED_FAILURES", frozenset())
    report = _report_with(
        tmp_path,
        """
        def test_ok():
            assert True
        """,
    )
    argv = [
        str(report),
        "--pytest-exit-code",
        "0",
        "--completion-marker",
        str(tmp_path / "absent.txt"),
    ]
    assert check.main(argv) == 2
    assert "never finished" in capsys.readouterr().err


# ── Collection errors (job 889) ───────────────────────────────────────────


def test_a_collection_error_names_the_file_not_the_junit_family(tmp_path, capsys):
    """A syntax error is a testcase with an empty classname.

    Blaming `junit_family=xunit1` sent maintainers to the wrong cause when the
    workflow already used that family.
    """
    broken = tmp_path / "test_broken.py"
    broken.write_text("def broken(:\n    pass\n")
    report = tmp_path / "r.xml"
    # The REAL exit status: pytest exits 2 for a collection error, which is the
    # path CI takes. Passing a made-up status 1 hid that the generic
    # interrupted message overrode the file-specific one (job 1044).
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            str(broken),
            "--junitxml",
            str(report),
            "-o",
            "junit_family=xunit1",
        ],
        cwd=tmp_path,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 2, result.stdout.decode()
    marker = tmp_path / "m.txt"
    marker.write_text("collected=0\nreported=0\nexitstatus=2\n")
    assert (
        check.main(
            [
                str(report),
                "--pytest-exit-code",
                str(result.returncode),
                "--completion-marker",
                str(marker),
            ]
        )
        == 2
    )
    err = capsys.readouterr().err
    assert "could not be collected" in err
    assert "test_broken" in err


def test_the_completion_marker_is_required_not_optional(tmp_path, capsys):
    """Omitting the marker must fail, not read as 'probably fine' (job 1044).

    The early-exit hole is only closed when the marker is present; an optional
    flag lets a hand-run invocation approve a partially executed run.
    """
    report = _report_with(
        tmp_path,
        """
        def test_ok():
            assert True
        """,
    )
    with pytest.raises(SystemExit) as exit_info:
        check.main([str(report), "--pytest-exit-code", "0"])
    assert exit_info.value.code == 2
    assert "--completion-marker" in capsys.readouterr().err


# ── The root conftest marker, run for real (job 1044) ──────────────────────


@pytest.fixture
def repo_scratch():
    """A throwaway package under tests/ so the root conftest.py loads."""
    import shutil as _shutil
    import tempfile as _tempfile

    path = pathlib.Path(_tempfile.mkdtemp(prefix="completion-", dir=REPO / "tests"))
    yield path
    _shutil.rmtree(path, ignore_errors=True)


def _run_marker_case(repo_scratch, body, extra_args=()):
    """Run real pytest on a fixture inside the repo and return its marker."""
    (repo_scratch / "test_fixture.py").write_text(textwrap.dedent(body))
    marker = repo_scratch / "completion.txt"
    subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            str(repo_scratch / "test_fixture.py"),
            "-q",
            *extra_args,
        ],
        cwd=REPO,
        capture_output=True,
        check=False,
        env={**os.environ, "PYTEST_COMPLETION_MARKER": str(marker)},
    )
    assert marker.is_file(), "the root conftest wrote no marker"
    values = {
        key: int(value)
        for key, _, value in (
            line.partition("=") for line in marker.read_text().splitlines()
        )
    }
    return values


def test_conftest_marker_counts_a_complete_run(repo_scratch):
    """The marker's counts come from the real hooks, not a hand-written file."""
    values = _run_marker_case(
        repo_scratch,
        """
        def test_a():
            assert True

        def test_b():
            assert True
        """,
    )
    assert values["collected"] == 2
    assert values["reported"] == 2


def test_conftest_marker_sees_an_early_exit_with_status_zero(repo_scratch):
    """The defect the marker exists for, reproduced through the real hooks."""
    values = _run_marker_case(
        repo_scratch,
        """
        import pytest

        def test_one():
            assert True

        def test_two():
            pytest.exit("deliberate stop", returncode=0)

        def test_three():
            assert False, "would fail if run"
        """,
    )
    assert values["collected"] == 3
    assert values["reported"] == 1
    assert values["reported"] < values["collected"]


def test_conftest_marker_counts_setup_skips(repo_scratch):
    """A skipped test ran (and reported); it must not look unexecuted."""
    values = _run_marker_case(
        repo_scratch,
        """
        import pytest

        @pytest.mark.skip(reason="skipped on purpose")
        def test_skipped():
            assert False

        def test_runs():
            assert True
        """,
    )
    assert values["collected"] == 2
    assert values["reported"] == 2


def test_conftest_marker_ignores_deselected_tests(repo_scratch):
    """The collection hook is trylast, so -k filtering happens before counting."""
    values = _run_marker_case(
        repo_scratch,
        """
        def test_keep_one():
            assert True

        def test_keep_two():
            assert True

        def test_drop_me():
            assert True
        """,
        extra_args=("-k", "keep"),
    )
    assert values["collected"] == 2
    assert values["reported"] == 2
