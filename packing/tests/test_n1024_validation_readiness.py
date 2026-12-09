"""Readiness tests for n = 1..1024 validation parameterization, strides, and deep gate."""

from __future__ import annotations

import json
import os
import shlex
from pathlib import Path
from typing import Any

import pytest

from devtools import assemble_n1024_lower_bounds as lower_bounds
from devtools import default_drawings as defaults
from sqpack.cli import validate
from sqpack.known_best import (
    ATLAS_SAMPLE_STRIDE,
    DEFAULT_DRAWINGS_SAMPLE_STRIDE,
    GRID_SAMPLE_STRIDE,
    KNOWN_BEST_CORPUS,
    N324_SAMPLE_STRIDES,
    N1024_SAMPLE_STRIDES,
    SCREEN_SAMPLE_STRIDE,
    CorpusRange,
    SampleStrides,
    sample_strides_for_corpus,
    sampled_numbers,
)
from sqpack.yamlio import safe_load

PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPOSITORY_ROOT = PROJECT_ROOT.parent
WORKFLOWS_DIR = REPOSITORY_ROOT / ".github" / "workflows"


def test_sample_strides_preserve_exact_legacy_values_up_to_324() -> None:
    """``n = 1..324`` keeps its exact measured legacy strides and live corpus horizon."""
    assert (KNOWN_BEST_CORPUS.first_n, KNOWN_BEST_CORPUS.last_n) == (1, 324)
    for last_n in (100, 200, 324):
        strides = sample_strides_for_corpus(CorpusRange(1, last_n))
        assert strides == N324_SAMPLE_STRIDES
        assert strides == SampleStrides(
            atlas=9,
            screen=27,
            grid=9,
            default_drawings=1,
        )
    assert ATLAS_SAMPLE_STRIDE == 9
    assert SCREEN_SAMPLE_STRIDE == 27
    assert GRID_SAMPLE_STRIDE == 9
    assert DEFAULT_DRAWINGS_SAMPLE_STRIDE == 1


def test_sample_strides_at_1024_bound_pr_work_for_or14_and_or17() -> None:
    """``n = 1..1024`` strides keep PR sample work comparable to the measured 324 baseline."""
    c324 = CorpusRange(1, 324)
    c1024 = CorpusRange(1, 1024)
    s324 = sample_strides_for_corpus(c324)
    s1024 = sample_strides_for_corpus(c1024)
    assert s1024 == N1024_SAMPLE_STRIDES

    atlas_324 = sampled_numbers(c324, s324.atlas)
    atlas_1024 = sampled_numbers(c1024, s1024.atlas)
    assert len(atlas_324) == 36
    assert sum(atlas_324) == 5_706
    assert len(atlas_1024) == 11
    assert sum(atlas_1024) == 5_511
    assert sum(atlas_1024) <= sum(atlas_324)
    assert any(n >= 1000 for n in atlas_1024)

    screen_324 = sampled_numbers(c324, s324.screen)
    screen_1024 = sampled_numbers(c1024, s1024.screen)
    assert len(screen_324) == 12
    assert sum(screen_324) == 1_794
    assert len(screen_1024) == 4
    assert screen_1024 == (1, 257, 513, 769)
    assert sum(screen_1024) == 1_540
    assert sum(screen_1024) <= sum(screen_324)
    # Keep the largest O(n^2) screened record below 800 so two-worker wall stays inside OR-14.
    assert max(screen_1024) < 800

    grid_1024_worst_case = sampled_numbers(c1024, s1024.grid)
    assert len(grid_1024_worst_case) == 12
    assert sum(grid_1024_worst_case) == 5_952

    dd_1024 = defaults.sampled_counts(list(c1024.numbers), s1024.default_drawings)
    assert dd_1024[0] == 1
    assert dd_1024[-1] == 1024
    assert len(dd_1024) == 65
    assert sum(dd_1024) == 33_344
    assert sum(dd_1024) <= c324.square_count

    # Larger hypothetical ranges stay monotonically non-decreasing.
    s2048 = sample_strides_for_corpus(CorpusRange(1, 2048))
    assert s2048.atlas >= s1024.atlas
    assert s2048.screen >= s1024.screen
    assert s2048.grid >= s1024.grid
    assert s2048.default_drawings >= s1024.default_drawings


@pytest.mark.parametrize("bad", [0, -1, True, False])
def test_sample_strides_rejects_non_positive_or_boolean_values(bad: Any) -> None:
    with pytest.raises(ValueError, match="positive integer"):
        SampleStrides(atlas=bad, screen=27, grid=9, default_drawings=1)


def test_default_drawings_sampled_counts_covers_stride_and_endpoints() -> None:
    counts_324 = list(range(1, 325))
    assert defaults.sampled_counts(counts_324, 1) == tuple(counts_324)
    assert defaults.sampled_counts(counts_324, 162) == (1, 163, 324)
    assert defaults.sampled_counts(counts_324, 1000) == (1, 324)
    assert defaults.sampled_counts([], 5) == ()
    assert defaults.sampled_counts([1], 5) == (1,)

    # Stride 11 divides 1023 exactly, so endpoint 1024 is included once without duplication.
    counts_1024 = list(range(1, 1025))
    s11 = defaults.sampled_counts(counts_1024, 11)
    assert s11[0] == 1
    assert s11[-1] == 1024
    assert len(s11) == 94
    assert len(set(s11)) == len(s11)


@pytest.mark.parametrize("bad", [0, -1, -25, True, False])
def test_default_drawings_sample_rejects_invalid_strides(bad: Any) -> None:
    with pytest.raises(ValueError, match="positive integer"):
        defaults.sampled_counts([1, 2, 3], bad)
    with pytest.raises(ValueError, match="positive integer"):
        defaults.sample_problems(bad)
    with pytest.raises(ValueError, match="positive integer"):
        defaults.check_sample(bad)


@pytest.mark.parametrize(
    "argv",
    [
        ["--check", "--sample", "0"],
        ["--check", "--sample", "-4"],
        ["--update", "--sample", "16"],
        ["--check-state", "--sample", "16"],
    ],
)
def test_default_drawings_cli_rejects_invalid_sample_usage(argv: list[str]) -> None:
    with pytest.raises(SystemExit) as error:
        defaults.main(argv)
    assert error.value.code == 2


def test_default_drawings_check_sample_and_cli_verify_committed_record(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Real end-to-end sampled check over a small stride-162 slice (n = 1, 163, 324)."""
    status = defaults.check_sample(162, workers=1)
    out = capsys.readouterr().out
    assert status == 0
    assert (
        "default drawings sample check passed: 3 of 324 counts measured "
        "(every 162th from n=1, endpoints n=1..324); retained record: "
    ) in out

    cli_status = defaults.main(["--check", "--sample", "324", "--workers", "1"])
    cli_out = capsys.readouterr().out
    assert cli_status == 0
    assert (
        "default drawings sample check passed: 2 of 324 counts measured "
        "(every 324th from n=1, endpoints n=1..324); retained record: "
    ) in cli_out


def test_default_drawings_check_sample_detects_structural_and_measured_drift(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Whole-record checks catch unsampled metadata drift; re-measurement catches pose drift."""
    baseline = json.loads(defaults.RECORD.read_text(encoding="utf-8"))

    # 1. Tamper totals -> caught without measuring every count.
    bad_totals = json.loads(json.dumps(baseline))
    bad_totals["totals"]["views"] += 1
    totals_path = tmp_path / "bad-totals.json"
    totals_path.write_text(defaults.text(bad_totals), encoding="utf-8")
    assert defaults.check_sample(324, workers=1, record=totals_path) == 1
    assert "totals do not match" in capsys.readouterr().out

    # 2. Tamper an unsampled view's path -> caught by whole-index consistency check.
    bad_unsampled = json.loads(json.dumps(baseline))
    unsampled_entry = next(row for row in bad_unsampled["entries"] if row["n"] not in {1, 324})
    unsampled_entry["view"] = "packing/atlas/known-best/regularized/n-9999-regularized.yaml.gz"
    unsampled_path = tmp_path / "bad-unsampled.json"
    unsampled_path.write_text(defaults.text(bad_unsampled), encoding="utf-8")
    assert defaults.check_sample(324, workers=1, record=unsampled_path) == 1
    assert (
        f"n={unsampled_entry['n']}: retained view path disagrees with index"
        in capsys.readouterr().out
    )

    # 3. Tamper a sampled count's measured state -> caught by re-measurement.
    bad_measured = json.loads(json.dumps(baseline))
    state_1 = next(row for row in bad_measured["states"] if row["n"] == 1)
    state_1["measures"]["house_total"] += 1
    measured_path = tmp_path / "bad-measured.json"
    measured_path.write_text(defaults.text(bad_measured), encoding="utf-8")
    assert defaults.check_sample(324, workers=1, record=measured_path) == 1
    assert (
        "n=1: regularization state is not what a re-measurement produces"
        in capsys.readouterr().out
    )


def test_atlas_rebuild_step_name_is_corpus_independent_across_validate_and_workflows() -> None:
    """``known-best atlas rebuild`` matches every ``--only``/``--skip`` reference in CI."""
    expected_name = "known-best atlas rebuild"
    step_names = [step.name for step in validate.STEPS]
    assert expected_name in step_names
    assert "known-best n=1..324 atlas rebuild" not in step_names
    rebuild_step = next(step for step in validate.STEPS if step.name == expected_name)
    assert not rebuild_step.fast

    matched_refs = 0
    for workflow_path in sorted(WORKFLOWS_DIR.glob("*.yml")):
        raw = workflow_path.read_text(encoding="utf-8")
        assert "known-best n=1..324 atlas rebuild" not in raw, workflow_path.name
        document = safe_load(raw)
        assert isinstance(document, dict)
        for job_name, job in (document.get("jobs") or {}).items():
            for step in job.get("steps") or []:
                command = str(step.get("run", ""))
                if "packing-validate" not in command:
                    continue
                tokens = shlex.split(command)
                arguments = tokens[tokens.index("packing-validate") + 1 :]
                namespace = validate._parser().parse_args(arguments)  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
                for flag_list in (namespace.only or [], namespace.skip or []):
                    for pattern in flag_list:
                        if "atlas rebuild" in pattern:
                            assert pattern == expected_name, (
                                workflow_path.name,
                                job_name,
                                pattern,
                            )
                            selected = validate._select_steps(only=[pattern], fast=False)  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
                            assert [s.name for s in selected] == [expected_name]
                            matched_refs += 1
    # packing-validation.yml (--skip on validate, --only on deferred-atlas-grid) +
    # deep-gate.yml (--only on deferred-atlas-grid).
    assert matched_refs == 3


def test_validate_default_drawings_switches_to_sample_above_324(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """``_default_drawings`` uses ``--check`` at 324 and ``--check --sample 16`` at 1024."""
    calls: list[tuple[str, ...]] = []

    def capture(_context: validate.Context, module: str, *args: str) -> str:
        calls.append((module, *args))
        return (
            "default drawings sample check passed: ok"
            if "--sample" in args
            else "default drawings check passed: ok"
        )

    monkeypatch.setattr(validate, "_module", capture)
    context = validate.Context(
        deep=False, strict=False, jobs=1, inner_jobs=1, environment=os.environ.copy()
    )
    step = validate._default_drawings  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]

    step(context)
    assert calls[-1] == ("devtools.default_drawings", "--check")

    monkeypatch.setattr(validate, "KNOWN_BEST_CORPUS", CorpusRange(1, 1024))
    step(context)
    assert calls[-1] == (
        "devtools.default_drawings",
        "--check",
        "--sample",
        str(N1024_SAMPLE_STRIDES.default_drawings),
    )


def test_frontier_counts_and_screen_excluded_ready_for_n1024() -> None:
    """``FRONTIER_COUNTS['n=1..1024']`` equals 1..324 plus ``assemble_n1024_lower_bounds``."""
    t180 = lower_bounds.audit.load_t180_intervals()
    entries_325_1024 = [
        lower_bounds.assemble_lower_bound_entry(n, t180) for n in range(325, 1025)
    ]
    verified_open_325_1024 = sum(1 for entry in entries_325_1024 if entry["status"] == "open")
    reported_open_325_1024 = sum(
        1 for entry in entries_325_1024 if entry["reported_status"] == "open"
    )
    nagamochi_325_1024 = sum(
        1
        for entry in entries_325_1024
        if "E-nagamochi-lower" in entry["verified_lower_bound"]["evidence"]
    )
    assert (verified_open_325_1024, reported_open_325_1024, nagamochi_325_1024) == (644, 616, 0)

    c324 = validate.FRONTIER_COUNTS["n=1..324"]
    assert c324 == (242, 224, 0)
    expected_1024 = (
        c324[0] + verified_open_325_1024,
        c324[1] + reported_open_325_1024,
        c324[2] + nagamochi_325_1024,
    )
    assert expected_1024 == (886, 840, 0)
    assert validate.FRONTIER_COUNTS["n=1..1024"] == expected_1024
    assert validate.SCREEN_EXCLUDED["n=1..1024"] == ()
