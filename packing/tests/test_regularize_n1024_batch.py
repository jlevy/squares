"""Tests for the strict large-n regularization and flip-regularization batch driver."""

from __future__ import annotations

import gzip
import json
import math
import shutil
from fractions import Fraction
from pathlib import Path
from typing import Any

import jsonschema
import pytest

from devtools import regularize_n1024_batch as batch
from sqpack.witness import validate_witness_document, witness_document
from sqpack.yamlio import load_yaml

HALF = Fraction(1, 2)
FLIP_SCHEMA_PATH = batch.ROOT / "atlas/known-best/flip-regularization.schema.yaml"
KNOWN_BEST = batch.ROOT / "witnesses/known-best"


def _literal(value: Fraction) -> str:
    return (
        str(value.numerator)
        if value.denominator == 1
        else f"{value.numerator}/{value.denominator}"
    )


def _write_witness(path: Path, witness: dict[str, Any]) -> None:
    text = witness_document(witness)
    path.write_text(text, encoding="utf-8")


def _make_grid_witness(n: int) -> dict[str, Any]:
    """Build a canonical lower-left row-major exact integer grid witness for `n`."""
    k = math.isqrt(n - 1) + 1
    squares: list[dict[str, Any]] = []
    idx = 0
    for j in range(k):
        for i in range(k):
            if idx >= n:
                break
            idx += 1
            squares.append(
                {
                    "id": idx,
                    "center": [_literal(HALF + i), _literal(HALF + j)],
                    "basis": ["1", "0"],
                }
            )
    return {
        "id": f"W-test-grid-n{n:04d}",
        "n": n,
        "side": str(k),
        "square_size": "1",
        "representation": "center-basis",
        "scalar": {"kind": "rational"},
        "coordinates": {
            "origin": "lower-left",
            "axes": "x-right-y-up",
            "angle_unit": "not-applicable",
        },
        "squares": squares,
        "claim": {
            "coordinate_provenance": "verified",
            "method": "exact-algebraic",
            "limitations": "synthetic canonical grid fixture",
        },
        "source": {"path": "tests/synthetic-grid"},
        "certificate": {"replay": "uv run --frozen packing-witness verify <this file>"},
    }


def _make_perturbed_rational_witness(
    *, n_id: int = 330, side: Fraction = Fraction(11, 5)
) -> dict[str, Any]:
    """Build a 4-square exact rational witness with both grid slack and a near-axis tilt.

    Square 1 sits slightly off the lower-left corner, square 2 carries a small exact
    Pythagorean tilt (`t = 1/500`, ~0.229 deg), and squares 3-4 sit with deliberate slack.
    """
    t = Fraction(1, 500)
    c = (1 - t * t) / (1 + t * t)
    s = 2 * t / (1 + t * t)
    one, zero = Fraction(1), Fraction(0)
    rows = [
        (HALF + Fraction(1, 25), HALF + Fraction(1, 25), one, zero),
        (Fraction(16, 10), Fraction(55, 100), c, s),
        (HALF, Fraction(16, 10), one, zero),
        (Fraction(165, 100), Fraction(165, 100), one, zero),
    ]
    return {
        "id": f"W-test-perturbed-n{n_id:04d}",
        "n": len(rows),
        "side": _literal(side),
        "square_size": "1",
        "representation": "center-basis",
        "scalar": {"kind": "rational"},
        "coordinates": {
            "origin": "lower-left",
            "axes": "x-right-y-up",
            "angle_unit": "not-applicable",
        },
        "squares": [
            {
                "id": index,
                "center": [_literal(x), _literal(y)],
                "basis": [_literal(bx), _literal(by)],
            }
            for index, (x, y, bx, by) in enumerate(rows, start=1)
        ],
        "claim": {
            "coordinate_provenance": "verified",
            "method": "exact-algebraic",
            "limitations": "synthetic perturbed rational fixture",
        },
        "source": {"path": "tests/synthetic-perturbed"},
        "certificate": {"replay": "uv run --frozen packing-witness verify <this file>"},
    }


def _validate_flip_schema(flip_doc: dict[str, Any]) -> None:
    schema = load_yaml(FLIP_SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.validate(instance=flip_doc, schema=schema)


def test_canonical_grid_classification_fast_path(tmp_path: Path) -> None:
    """Canonical integer grids settle immediately as regular-as-published with pose (0, F)."""
    witness_dir = tmp_path / "witnesses"
    output_dir = tmp_path / "out"
    witness_dir.mkdir()
    for n in (9, 325):
        _write_witness(witness_dir / f"n-{n:04d}.yaml", _make_grid_witness(n))

    config = batch.BatchConfig(workers=1, time_limit=10.0, wall_timeout=30.0)
    manifest, flip_doc = batch.run_batch(witness_dir, output_dir, config)

    assert manifest["totals"]["counts"] == 2
    assert manifest["totals"]["pending"] == 0
    assert manifest["totals"]["canonical_grids"] == 2
    assert manifest["totals"]["states"]["regular-as-published"] == 2
    assert manifest["totals"]["states"]["regularized"] == 0
    assert manifest["totals"]["states"]["decided-no-better"] == 0
    assert (
        not list((output_dir / "views").glob("*")) if (output_dir / "views").exists() else True
    )

    for n in (9, 325):
        receipt = json.loads((output_dir / "per_n" / f"n-{n:04d}.json").read_text("utf-8"))
        assert receipt["state"] == "regular-as-published"
        assert receipt["drawn"] == "house"
        assert receipt["canonical_grid"] is True
        assert receipt["view"] is None
        assert receipt["runs"]["grid_slack"] is None
        assert receipt["flip"]["rotate"] == 0
        assert receipt["flip"]["flip"] is False

    _validate_flip_schema(flip_doc)


def test_perturbed_non_grid_regularizes_verifies_flips_and_resumes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A perturbed rational witness straightens, verifies on both routes, and resumes."""
    witness_dir = tmp_path / "witnesses"
    output_dir = tmp_path / "out"
    witness_dir.mkdir()
    witness_file = witness_dir / "n-0004.yaml"
    _write_witness(witness_file, _make_perturbed_rational_witness(n_id=4))

    config = batch.BatchConfig(workers=1, time_limit=10.0, wall_timeout=30.0)
    manifest, flip_doc = batch.run_batch(witness_dir, output_dir, config)

    assert manifest["totals"]["counts"] == 1
    assert manifest["totals"]["pending"] == 0
    assert manifest["totals"]["states"]["regularized"] == 1
    assert manifest["totals"]["before"]["near_axis"] == 1
    assert manifest["totals"]["after"]["near_axis"] == 0
    assert (
        manifest["totals"]["after"]["house_total"] > manifest["totals"]["before"]["house_total"]
    )

    receipt_path = output_dir / "per_n" / "n-0004.json"
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    assert receipt["state"] == "regularized"
    assert receipt["drawn"] == "view"
    assert receipt["canonical_grid"] is False
    assert receipt["generator"] == "regularize_grid_slack/3"
    assert receipt["view"] == "views/n-0004-regularized.yaml.gz"
    assert receipt["improvement"]["side_relation"] == "same"
    assert receipt["improvement"]["worse"] == []
    assert receipt["improvement"]["per_square_regressions"] == 0
    assert receipt["improvement"]["routes"]["exact_verify"]["passed"] is True
    assert receipt["improvement"]["routes"]["independent"]["passed"] is True

    view_gz = output_dir / "views" / "n-0004-regularized.yaml.gz"
    assert view_gz.is_file()
    view_doc = load_yaml(gzip.decompress(view_gz.read_bytes()).decode("utf-8"))
    validate_witness_document(view_doc, path=view_gz, fallback_schema=batch.WITNESS_SCHEMA)
    view_witness = view_doc["witness"]
    assert Fraction(view_witness["side"]) <= Fraction(11, 5)
    assert view_witness["squares"][1]["basis"] == ["1", "0"]

    _validate_flip_schema(flip_doc)
    assert flip_doc["entries"][0]["drawn"] == "view"
    assert flip_doc["entries"][0]["n"] == 4

    # Verify --resume skips recomputation on settled counts.
    def _fail_if_called(*_args: Any, **_kwargs: Any) -> Any:
        raise AssertionError("resume must skip already-settled counts")

    monkeypatch.setattr(batch, "run_grid_slack_pass", _fail_if_called)
    resume_config = batch.BatchConfig(
        workers=1, time_limit=10.0, wall_timeout=30.0, resume=True
    )
    resumed_manifest, resumed_flip = batch.run_batch(witness_dir, output_dir, resume_config)
    assert resumed_manifest["totals"] == manifest["totals"]
    assert resumed_flip == flip_doc

    # Verify --resume invalidates and re-runs if the witness changes side (re-housing).
    monkeypatch.undo()
    _write_witness(
        witness_file, _make_perturbed_rational_witness(n_id=4, side=Fraction(23, 10))
    )
    re_manifest, _re_flip = batch.run_batch(witness_dir, output_dir, resume_config)
    assert re_manifest["totals"]["states"]["regularized"] == 1
    updated = json.loads(receipt_path.read_text(encoding="utf-8"))
    assert updated["witness"]["side"] == "23/10"


def test_decided_no_better_when_strong_passes_yield_no_view(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """If all passes yield no improving view on an uneven house, state is decided-no-better."""
    witness_dir = tmp_path / "witnesses"
    output_dir = tmp_path / "out"
    witness_dir.mkdir()
    _write_witness(witness_dir / "n-0004.yaml", _make_perturbed_rational_witness(n_id=4))

    monkeypatch.setattr(
        batch,
        "run_grid_slack_pass",
        lambda *_a, **_k: (None, {"generator": "regularize_grid_slack/3", "timed_out": False}),
    )
    monkeypatch.setattr(
        batch,
        "run_grid_blocks_pass",
        lambda *_a, **_k: (None, {"generator": "regularize_grid_blocks/2", "timed_out": False}),
    )
    monkeypatch.setattr(
        batch,
        "run_axis_components_pass",
        lambda *_a, **_k: (
            None,
            {"generator": "regularize_axis_components/2", "timed_out": False},
        ),
    )

    config = batch.BatchConfig(workers=1, time_limit=5.0, wall_timeout=15.0)
    manifest, flip_doc = batch.run_batch(witness_dir, output_dir, config)

    assert manifest["totals"]["pending"] == 0
    assert manifest["totals"]["states"]["decided-no-better"] == 1
    receipt = json.loads((output_dir / "per_n" / "n-0004.json").read_text(encoding="utf-8"))
    assert receipt["state"] == "decided-no-better"
    assert receipt["drawn"] == "house"
    assert receipt["view"] is None
    assert receipt["runs"]["grid_blocks"]["generator"] == "regularize_grid_blocks/2"
    _validate_flip_schema(flip_doc)


def test_grid_blocks_fallback_when_grid_slack_yields_no_view(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """When grid_slack yields no view, grid_blocks/2 regularizes and verifies on both routes."""
    witness_dir = tmp_path / "witnesses"
    output_dir = tmp_path / "out"
    witness_dir.mkdir()
    _write_witness(witness_dir / "n-0004.yaml", _make_perturbed_rational_witness(n_id=4))

    monkeypatch.setattr(
        batch,
        "run_grid_slack_pass",
        lambda *_a, **_k: (None, {"generator": "regularize_grid_slack/3", "timed_out": False}),
    )

    config = batch.BatchConfig(workers=1, time_limit=10.0, wall_timeout=30.0)
    manifest, flip_doc = batch.run_batch(witness_dir, output_dir, config)

    assert manifest["totals"]["pending"] == 0
    assert manifest["totals"]["states"]["regularized"] == 1
    assert manifest["totals"]["after"]["near_axis"] == 0
    assert manifest["totals"]["after"]["light_axis"] == 0
    receipt = json.loads((output_dir / "per_n" / "n-0004.json").read_text(encoding="utf-8"))
    assert receipt["state"] == "regularized"
    assert receipt["generator"] == "regularize_grid_blocks/2"
    assert receipt["improvement"]["per_square_regressions"] == 0
    assert receipt["improvement"]["routes"]["exact_verify"]["passed"] is True
    assert receipt["improvement"]["routes"]["independent"]["passed"] is True
    assert receipt["runs"]["axis_components"] is None
    _validate_flip_schema(flip_doc)


def test_prefer_candidate_picks_pareto_and_lower_light_axis() -> None:
    """prefer_candidate favors Pareto gains and breaks ties toward fewer light squares."""

    def _eval(
        generator: str, *, light: int, uneven: int, near: int, house: int, stage: int
    ) -> batch.CandidateEvaluation:
        return batch.CandidateEvaluation(
            generator=generator,
            admitted=True,
            reason="better",
            view={},
            view_text="",
            routes={},
            measures={
                "light_axis": light,
                "uneven_axis": uneven,
                "near_axis": near,
                "classes": 2,
                "hues": 2,
                "house_total": house,
                "stage_total": stage,
            },
            house_histogram=[0, 0, 0, 0, 0],
            stage_histogram=[0, 0, 0, 0, 0],
            better=["light_axis"],
            worse=[],
            per_square_regressions=0,
            side_relation="same",
        )

    weak_slack = _eval(
        "regularize_grid_slack/3", light=24, uneven=102, near=0, house=2200, stage=2350
    )
    strong_blocks = _eval(
        "regularize_grid_blocks/2", light=18, uneven=91, near=0, house=2300, stage=2360
    )
    assert batch.prefer_candidate(strong_blocks, weak_slack) is True
    assert batch.prefer_candidate(weak_slack, strong_blocks) is False

    # Trade-off where stage_total differs slightly: fewer light/uneven + higher house wins.
    tradeoff_blocks = _eval(
        "regularize_grid_blocks/2", light=6, uneven=41, near=0, house=2399, stage=2340
    )
    assert batch.prefer_candidate(tradeoff_blocks, weak_slack) is True
    assert batch.prefer_candidate(weak_slack, tradeoff_blocks) is False


def test_forbidden_output_dir_is_refused(tmp_path: Path) -> None:
    witness_dir = tmp_path / "witnesses"
    witness_dir.mkdir()
    _write_witness(witness_dir / "n-0004.yaml", _make_grid_witness(4))
    config = batch.BatchConfig(workers=1)
    with pytest.raises(batch.BatchError, match="refusing to write"):
        batch.run_batch(witness_dir, batch.ROOT / "witnesses" / "scratch-test", config)
    with pytest.raises(batch.BatchError, match="refusing to write"):
        batch.run_batch(witness_dir, batch.ROOT / "atlas" / "scratch-test", config)


def test_real_known_best_witnesses_n26_and_n29(tmp_path: Path) -> None:
    """End-to-end verification on real existing known-best witnesses n = 26 and n = 29."""
    witness_dir = tmp_path / "witnesses"
    output_dir = tmp_path / "out"
    witness_dir.mkdir()
    for n in (26, 29):
        shutil.copy(KNOWN_BEST / f"n-{n:03d}.yaml", witness_dir / f"n-{n:04d}.yaml")

    config = batch.BatchConfig(workers=1, time_limit=20.0, wall_timeout=60.0)
    manifest, flip_doc = batch.run_batch(witness_dir, output_dir, config)

    assert manifest["totals"]["counts"] == 2
    assert manifest["totals"]["pending"] == 0
    by_n = {entry["n"]: entry for entry in manifest["entries"]}

    # n = 26 has 3 uneven axis squares on the house witness and regularizes cleanly to 0.
    assert by_n[26]["state"] == "regularized"
    assert by_n[26]["before"]["uneven_axis"] == 3
    assert by_n[26]["after"]["uneven_axis"] == 0
    assert by_n[26]["after"]["house_total"] > by_n[26]["before"]["house_total"]
    assert by_n[26]["flip"]["rotate"] == 0
    assert by_n[26]["flip"]["flip"] is False
    assert (output_dir / "views" / "n-0026-regularized.yaml.gz").is_file()

    # n = 29 is rigid (2,399-digit rational side, uneven=0, near_axis=0): fast no-change path.
    assert by_n[29]["state"] == "regular-as-published"
    assert by_n[29]["before"]["uneven_axis"] == 0
    assert by_n[29]["before"]["near_axis"] == 0
    assert by_n[29]["flip"]["rotate"] == 270
    assert by_n[29]["flip"]["flip"] is False
    assert not (output_dir / "views" / "n-0029-regularized.yaml.gz").exists()

    _validate_flip_schema(flip_doc)
    assert (output_dir / batch.MANIFEST_FILENAME).is_file()
    assert (output_dir / batch.FLIP_FILENAME).is_file()


def test_refine_from_copies_untouched_and_refines_selected(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`--refine-from` copies settled non-target counts and refines target uneven counts."""
    witness_dir = tmp_path / "witnesses"
    prior_dir = tmp_path / "v2"
    output_dir = tmp_path / "v3"
    witness_dir.mkdir()
    _write_witness(witness_dir / "n-0004.yaml", _make_perturbed_rational_witness(n_id=4))
    _write_witness(witness_dir / "n-0009.yaml", _make_grid_witness(9))

    # Build a settled prior v2 directory where n=4 was left decided-no-better and n=9 is grid.
    monkeypatch.setattr(
        batch,
        "run_grid_slack_pass",
        lambda *_a, **_k: (None, {"generator": "regularize_grid_slack/3", "timed_out": False}),
    )
    monkeypatch.setattr(
        batch,
        "run_grid_blocks_pass",
        lambda *_a, **_k: (None, {"generator": "regularize_grid_blocks/2", "timed_out": False}),
    )
    monkeypatch.setattr(
        batch,
        "run_axis_components_pass",
        lambda *_a, **_k: (
            None,
            {"generator": "regularize_axis_components/2", "timed_out": False},
        ),
    )
    v2_manifest, _ = batch.run_batch(
        witness_dir, prior_dir, batch.BatchConfig(workers=1, time_limit=5.0, wall_timeout=15.0)
    )
    assert v2_manifest["totals"]["states"]["decided-no-better"] == 1
    assert v2_manifest["totals"]["states"]["regular-as-published"] == 1

    # Restore real grid_blocks/2 pass and refine from v2 into v3.
    monkeypatch.undo()
    v3_manifest, v3_flip = batch.run_batch(
        witness_dir,
        output_dir,
        batch.BatchConfig(workers=1, time_limit=10.0, wall_timeout=30.0),
        refine_from=prior_dir,
        refine_counts=[4],
    )
    by_n = {entry["n"]: entry for entry in v3_manifest["entries"]}
    assert by_n[4]["state"] == "regularized"
    assert by_n[4]["generator"] == "regularize_grid_blocks/2"
    assert by_n[4]["after"]["light_axis"] == 0
    assert by_n[9]["state"] == "regular-as-published"
    assert (output_dir / "views" / "n-0004-regularized.yaml.gz").is_file()
    _validate_flip_schema(v3_flip)
