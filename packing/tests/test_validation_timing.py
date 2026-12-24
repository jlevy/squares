"""Durable receipts survive a failed or interrupted benchmark command."""

# pyright: reportPrivateUsage=false
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

from benchmarks import validation_timing
from benchmarks.validation_timing import main, run_sample


def test_failed_sample_retains_output_and_start_end_receipts(tmp_path: Path) -> None:
    result = run_sample(
        [sys.executable, "-c", "import sys; print('observed failure'); sys.exit(7)"],
        root=tmp_path,
        output_dir=tmp_path,
        metadata={"label": "failure", "allocated_workers": 2},
        timeout=5,
    )
    assert result["status"] == "failed"
    assert result["returncode"] == 7
    assert "observed failure" in Path(str(result["stdout_path"])).read_text()
    events = [
        json.loads(line) for line in (tmp_path / "receipts.jsonl").read_text().splitlines()
    ]
    assert [event["event"] for event in events] == ["start", "end"]
    assert events[0]["run_id"] == events[1]["run_id"]
    assert result["allocated_worker_seconds"] == 2 * result["wall_seconds"]


def test_timeout_keeps_partial_output(tmp_path: Path) -> None:
    result = run_sample(
        [sys.executable, "-c", "import time; print('started', flush=True); time.sleep(60)"],
        root=tmp_path,
        output_dir=tmp_path,
        metadata={"label": "timeout", "allocated_workers": 1},
        timeout=0.2,
    )
    assert result["status"] == "timeout"
    assert "started" in Path(str(result["stdout_path"])).read_text()
    assert result["wall_seconds"] < 3


def test_interrupt_reaps_the_command_and_finishes_its_receipt(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    original_wait = subprocess.Popen.wait
    interrupted = False

    def wait(process: subprocess.Popen[bytes], timeout: float | None = None) -> int:
        nonlocal interrupted
        if not interrupted:
            interrupted = True
            raise KeyboardInterrupt
        return original_wait(process, timeout=timeout)

    monkeypatch.setattr(subprocess.Popen, "wait", wait)
    result = run_sample(
        [sys.executable, "-c", "import time; time.sleep(60)"],
        root=tmp_path,
        output_dir=tmp_path,
        metadata={"label": "interrupt", "allocated_workers": 1},
        timeout=5,
    )
    assert result["status"] == "interrupted"
    assert result["returncode"] is not None
    assert result["returncode"] != 0
    assert Path(str(result["stdout_path"])).is_file()
    events = [
        json.loads(line) for line in (tmp_path / "receipts.jsonl").read_text().splitlines()
    ]
    assert [event["event"] for event in events] == ["start", "end"]
    assert events[-1]["status"] == "interrupted"


def test_pytest_run_writes_junit_and_distinct_receipts(tmp_path: Path) -> None:
    source = tmp_path / "test_probe.py"
    source.write_text("def test_probe():\n    assert True\n")
    output = tmp_path / "results"
    assert (
        main(
            [
                "--root",
                str(tmp_path),
                "--label",
                "probe",
                "--output-dir",
                str(output),
                "--repeats",
                "2",
                str(source),
            ]
        )
        == 0
    )
    events = [json.loads(line) for line in (output / "receipts.jsonl").read_text().splitlines()]
    ends = [event for event in events if event["event"] == "end"]
    assert len(ends) == 2
    assert len({event["run_id"] for event in ends}) == 2
    for event in ends:
        assert event["status"] == "passed"
        assert Path(event["junit_path"]).is_file()
        assert "slowest durations" in Path(event["stdout_path"]).read_text()
        assert event["source_hashes"][str(source)]
        assert event["environment"]["PACK_JOBS"] == "1"


def test_receipts_hash_exact_diff_and_untracked_imports(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    source = tmp_path / "test_probe.py"
    source.write_text("def test_probe():\n    assert True\n")
    imported = tmp_path / "src/untracked module.py"
    imported.parent.mkdir()
    imported.write_bytes(b"untracked input\n")
    output = tmp_path / "receipts"
    output.mkdir()
    (output / "sample.log").write_bytes(b"not an input")
    raw = b" diff binary \xff\n\n"

    def git_result(command: list[str], **_kwargs: object) -> subprocess.CompletedProcess[bytes]:
        arguments = command[3:]
        if arguments == ["diff", "HEAD", "--binary"]:
            value = raw
        elif arguments == ["rev-parse", "--show-toplevel"]:
            value = str(tmp_path).encode() + b"\n"
        elif arguments == ["ls-files", "--others", "--exclude-standard", "-z"]:
            value = b"src/untracked module.py\0receipts/sample.log\0"
        else:
            value = b"fixture\n"
        return subprocess.CompletedProcess(command, 0, value, b"")

    monkeypatch.setattr(validation_timing.subprocess, "run", git_result)
    assert (
        main(
            [
                "--root",
                str(tmp_path),
                "--label",
                "provenance",
                "--output-dir",
                str(output),
                "--repeats",
                "1",
                str(source),
            ]
        )
        == 0
    )
    events = [json.loads(line) for line in (output / "receipts.jsonl").read_text().splitlines()]
    assert [event["event"] for event in events] == ["start", "end"]
    for event in events:
        assert event["dirty_diff_sha256"] == hashlib.sha256(raw).hexdigest()
        assert event["dirty_diff_hash_kind"] == "exact_git_diff_bytes"
        assert event["untracked_sha256"] == {
            "src/untracked module.py": hashlib.sha256(imported.read_bytes()).hexdigest()
        }


def test_configured_project_root_prefers_cwd_worktree_over_installed_source(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A linked worktree validates itself even when `.venv` points at the main checkout."""
    from sqpack import project  # noqa: PLC0415

    worktree = tmp_path / "linked-wt"
    packing = worktree / "packing"
    for marker in project.PROJECT_MARKERS:
        target = packing / marker
        if marker.endswith(".toml"):
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("[project]\nname = 'sqpack'\n", encoding="utf-8")
        else:
            target.mkdir(parents=True, exist_ok=True)

    monkeypatch.delenv(project.PROJECT_ROOT_ENV, raising=False)
    monkeypatch.chdir(worktree)
    assert project.configured_project_root() == packing.resolve()

    sub = packing / "devtools"
    monkeypatch.chdir(sub)
    assert project.configured_project_root() == packing.resolve()

    outside = tmp_path / "outside"
    outside.mkdir()
    monkeypatch.chdir(outside)
    assert project.configured_project_root() == Path(project.__file__).resolve().parents[2]


def test_worktree_environment_prepends_worktree_paths_only_when_roots_differ(
    tmp_path: Path,
) -> None:
    from sqpack.cli import validate  # noqa: PLC0415

    project_root = tmp_path / "wt" / "packing"
    workbench_root = tmp_path / "wt" / "packages" / "workbench"
    same = validate._worktree_environment(  # noqa: SLF001
        {"PATH": "/usr/bin"},
        project_root=project_root,
        workbench_root=workbench_root,
        source_root=project_root,
    )
    assert same == {"PATH": "/usr/bin"}

    different = validate._worktree_environment(  # noqa: SLF001
        {"PATH": "/usr/bin", "PYTHONPATH": "/existing"},
        project_root=project_root,
        workbench_root=workbench_root,
        source_root=tmp_path / "main" / "packing",
    )
    assert different["PACKING_PROJECT_ROOT"] == str(project_root.resolve())
    entries = different["PYTHONPATH"].split(validate.os.pathsep)
    assert entries[:3] == [
        str(project_root.resolve()),
        str((project_root / "src").resolve()),
        str((workbench_root / "tools").resolve()),
    ]
    assert entries[-1] == "/existing"


def test_pre_push_tier_is_registered_and_reports_all_failures_without_short_circuiting(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    from sqpack.cli import validate  # noqa: PLC0415

    assert "pre_push" in validate.TIER_FLAGS
    assert "pre_push" in validate.TIER_IDS
    namespace = validate._parser().parse_args(["--pre-push"])  # noqa: SLF001
    assert validate._tier_id(namespace) == "pre_push"  # noqa: SLF001

    selected = validate._select_steps(only=[], fast=False, pre_push=True)  # noqa: SLF001
    names = [step.name for step in selected]
    for expected in (
        "pre-push: ruff check",
        "pre-push: ruff format",
        "pre-push: type floor (basedpyright)",
        "pre-push: browser floor (biome)",
        "pre-push: browser floor (tsc)",
        "pre-push: site scripts",
        "pre-push: colour tokens",
        "pre-push: embedded JavaScript",
        "pre-push: suite file shards",
        "pre-push: documentation",
        "pre-push: release impact",
        "pre-push: page budgets (news.html, changelog.html)",
    ):
        assert expected in names

    executed: list[str] = []

    def fail_first(_context: validate.Context) -> str:
        executed.append("first")
        raise validate.StepFailureError("first boom")

    def pass_middle(_context: validate.Context) -> str:
        executed.append("middle")
        return "ok"

    def fail_last(_context: validate.Context) -> str:
        executed.append("last")
        raise validate.StepFailureError("last boom")

    synthetic = (
        validate.Step("pre-push: first", fail_first, fast=True),
        validate.Step("pre-push: middle", pass_middle, fast=True),
        validate.Step("pre-push: last", fail_last, fast=True),
    )
    monkeypatch.setattr(validate, "_pre_push_steps", lambda: synthetic)
    status = validate.main(["--pre-push", "--jobs", "1"])
    assert status == 1
    assert executed == ["first", "middle", "last"]
    captured = capsys.readouterr()
    assert "2 STEPS FAILED:" in captured.out
    assert "pre-push: first" in captured.out
    assert "pre-push: last" in captured.out
    assert "first boom" in captured.err
    assert "last boom" in captured.err


def test_warn_slow_test_durations_surfaces_calls_above_threshold() -> None:
    from sqpack.cli import validate  # noqa: PLC0415

    sample = (
        "============================= slowest durations =============================\n"
        "6.42s call     tests/test_slow.py::test_creeping\n"
        "5.00s call     tests/test_edge.py::test_exact_boundary\n"
        "1.12s setup    tests/test_setup.py::test_fixture\n"
        "0.42s call     tests/test_fast.py::test_quick\n"
    )
    warned = validate._warn_slow_test_durations(sample)  # noqa: SLF001
    assert "WARNING: 1 test(s) exceeded the 5s local slow-test threshold:" in warned
    assert "tests/test_slow.py::test_creeping" in warned
    assert "tests/test_fast.py::test_quick" not in warned.split("WARNING:", 1)[1]

    fast_only = (
        "============================= slowest durations =============================\n"
        "0.42s call     tests/test_fast.py::test_quick\n"
    )
    assert validate._warn_slow_test_durations(fast_only) == fast_only  # noqa: SLF001
