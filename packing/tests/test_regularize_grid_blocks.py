"""Tests for the rigid-block 1D X/Y-lattice grid regularizer (`regularize_grid_blocks`)."""

from __future__ import annotations

import json
import math
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest

from devtools import regularize_grid_blocks as gb
from devtools import regularize_n1024_batch as batch
from sqpack.witness import load_witness, validate_witness_document, witness_document
from sqpack.yamlio import load_yaml

HALF = Fraction(1, 2)
KNOWN_BEST = gb.ROOT / "witnesses/known-best"


def _literal(value: Fraction) -> str:
    return (
        str(value.numerator)
        if value.denominator == 1
        else f"{value.numerator}/{value.denominator}"
    )


def _pythagorean_rotation(t: Fraction) -> tuple[Fraction, Fraction]:
    """Exact rational unit vector `(c, s)` from tangent half-angle `t`."""
    denom = 1 + t * t
    return (1 - t * t) / denom, (2 * t) / denom


def _make_rational_witness(
    witness_id: str,
    side: Fraction,
    rows: list[tuple[Fraction, Fraction, Fraction, Fraction]],
) -> dict[str, Any]:
    return {
        "id": witness_id,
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
            "limitations": "synthetic rational test fixture",
        },
        "source": {"path": "tests/synthetic-grid-blocks"},
        "certificate": {"replay": "uv run --frozen packing-witness verify <this file>"},
    }


def _make_canonical_grid(n: int) -> dict[str, Any]:
    k = math.isqrt(n - 1) + 1
    one, zero = Fraction(1), Fraction(0)
    rows: list[tuple[Fraction, Fraction, Fraction, Fraction]] = []
    for j in range(k):
        for i in range(k):
            if len(rows) >= n:
                break
            rows.append((HALF + i, HALF + j, one, zero))
    return _make_rational_witness(f"W-test-grid-n{n:04d}", Fraction(k), rows)


def _assert_admitted_two_route(
    witness: dict[str, Any], view: dict[str, Any], report: dict[str, Any]
) -> batch.CandidateEvaluation:
    """Assert schema validity, both exact routes passing, and strict admission."""
    assert report["status"] == "regularized"
    assert report["refusal"] is None
    assert report["routes"]["exact_verify"]["passed"] is True
    assert report["routes"]["independent"]["passed"] is True

    text = witness_document(view)
    parsed_doc = load_yaml(text)
    validate_witness_document(
        parsed_doc,
        path=Path(f"n-{int(witness['n']):04d}-regularized.yaml"),
        fallback_schema=gb.WITNESS_SCHEMA,
    )

    house_metrics = batch.measure_drawing(witness)
    evaluation = batch.evaluate_candidate(
        witness,
        house_metrics,
        view,
        generator=gb.ALGORITHM,
        preverified_routes=report["routes"],
    )
    assert evaluation.admitted is True, evaluation.reason
    assert evaluation.per_square_regressions == 0
    assert evaluation.side_relation == "same"
    assert evaluation.routes["exact_verify"]["passed"] is True
    assert evaluation.routes["independent"]["passed"] is True
    return evaluation


def test_algorithm_and_parameter_validation() -> None:
    """Public metadata matches contract and invalid parameters raise `GridBlocksError`."""
    assert gb.ALGORITHM == "regularize_grid_blocks/1"
    assert gb.CREDIT == "Regularized by the Squares Project (regularize_grid_blocks/1)"
    witness = _make_canonical_grid(4)
    with pytest.raises(gb.GridBlocksError):
        gb.regularize(witness, near_axis_degrees=0.0)
    with pytest.raises(gb.GridBlocksError):
        gb.regularize(witness, trust=-0.1)
    with pytest.raises(gb.GridBlocksError):
        gb.regularize(witness, time_limit=0.0)


def test_canonical_grid_returns_no_change() -> None:
    """An already canonical integer grid reports `no-change` and emits no view."""
    witness = _make_canonical_grid(9)
    view, report = gb.regularize(witness)
    assert view is None
    assert report["status"] == "no-change"


def test_unsupported_frames_refused_cleanly() -> None:
    """Non-unit squares and unsupported scalar kinds refuse cleanly without raising."""
    witness = _make_canonical_grid(4)
    witness["square_size"] = "2"
    view, report = gb.regularize(witness)
    assert view is None
    assert report["status"] == "refused"
    assert "no-exact-frame" in str(report["refusal"])

    enc_witness = _make_canonical_grid(4)
    enc_witness["scalar"] = {"kind": "interval-enclosure"}
    view2, report2 = gb.regularize(enc_witness)
    assert view2 is None
    assert report2["status"] == "refused"
    assert "no-exact-frame" in str(report2["refusal"])


def test_rigid_block_straightens_near_axis_and_freezes_tilted() -> None:
    """A slack 2x2 block + near-axis square snaps flush while a tilted barrier stays frozen."""
    one, zero = Fraction(1), Fraction(0)
    near_c, near_s = _pythagorean_rotation(Fraction(1, 500))  # ~0.229 deg
    tilt_c, tilt_s = _pythagorean_rotation(Fraction(1, 3))  # ~36.87 deg
    tilted_center = (Fraction(31, 10), Fraction(31, 10))
    rows = [
        (HALF + Fraction(1, 20), HALF + Fraction(1, 25), one, zero),
        (Fraction(16, 10), HALF + Fraction(3, 50), near_c, near_s),
        (HALF + Fraction(1, 25), Fraction(16, 10), one, zero),
        (Fraction(162, 100), Fraction(163, 100), one, zero),
        (tilted_center[0], tilted_center[1], tilt_c, tilt_s),
    ]
    witness = _make_rational_witness("W-test-block-tilt", Fraction(4), rows)

    view, report = gb.regularize(witness)
    assert view is not None
    ev = _assert_admitted_two_route(witness, view, report)

    # Near-axis square is straightened and house_total strictly improves.
    assert ev.measures["near_axis"] == 0
    assert ev.measures["house_total"] > report["before"]["measures"]["house_total"]
    assert report["blocks"]["max_literal_digits"] <= 20
    # The tilted barrier (square 5) stayed frozen at its exact witness pose.
    tilted_after = view["squares"][4]
    assert tilted_after["center"] == [_literal(tilted_center[0]), _literal(tilted_center[1])]
    assert tilted_after["basis"] == [_literal(tilt_c), _literal(tilt_s)]


def test_staggered_brickwork_blocks_decouple_1d_lattices() -> None:
    """Two horizontally staggered blocks seat flush with exact zero vertical seam gap."""
    one, zero = Fraction(1), Fraction(0)
    # Bottom 2-square row near y=0.5, top 2-square row staggered by +0.4 in x with slack.
    rows = [
        (HALF + Fraction(1, 50), HALF + Fraction(1, 40), one, zero),
        (Fraction(155, 100), HALF + Fraction(3, 100), one, zero),
        (Fraction(95, 100), Fraction(158, 100), one, zero),
        (Fraction(198, 100), Fraction(161, 100), one, zero),
    ]
    witness = _make_rational_witness("W-test-staggered", Fraction(3), rows)

    view, report = gb.regularize(witness)
    assert view is not None
    ev = _assert_admitted_two_route(witness, view, report)
    assert ev.measures["house_total"] > report["before"]["measures"]["house_total"]
    assert ev.measures["light_axis"] == 0
    assert report["blocks"]["max_literal_digits"] <= 20


def test_wedged_near_axis_square_is_pruned_while_grid_regularizes() -> None:
    """A genuinely wedged near-axis square is kept tilted while free axis squares snap flush."""
    one, zero = Fraction(1), Fraction(0)
    # Near-axis square at +0.382 deg (`t = 1/300`) has SMALLER support along a 36.87 deg
    # normal `(4/5, 3/5)` than an axis-aligned square (`0.699` vs `0.700`), so sandwiching
    # it tightly between two frozen 36.87 deg barriers makes straightening infeasible.
    wedged_c, wedged_s = _pythagorean_rotation(Fraction(1, 300))
    tilt_c, tilt_s = _pythagorean_rotation(Fraction(1, 3))  # (4/5, 3/5), ~36.87 deg
    # Exact support of wedged square along (tilt_c, tilt_s):
    h_wedged = (
        abs(tilt_c * wedged_c + tilt_s * wedged_s) + abs(-tilt_c * wedged_s + tilt_s * wedged_c)
    ) / 2
    # Center-to-center distance along (tilt_c, tilt_s) from wedged square to each barrier:
    # `0.5 + h_wedged + 1e-5` fits at +0.382 deg, but overlaps when straightened to 0 deg
    # (where support along (4/5, 3/5) is 7/10 = 0.7 > h_wedged + 1e-5).
    step = HALF + h_wedged + Fraction(1, 100000)
    wx, wy = Fraction(4), Fraction(4)
    b1x, b1y = wx + tilt_c * step, wy + tilt_s * step
    b2x, b2y = wx - tilt_c * step, wy - tilt_s * step
    # Also place two orthogonal 36.87 deg barriers along (-tilt_s, tilt_c) so the wedged
    # square cannot slide laterally out of the pocket!
    h_wedged_perp = (
        abs(-tilt_s * wedged_c + tilt_c * wedged_s) + abs(tilt_s * wedged_s + tilt_c * wedged_c)
    ) / 2
    step_p = HALF + h_wedged_perp + Fraction(1, 100000)
    b3x, b3y = wx - tilt_s * step_p, wy + tilt_c * step_p
    b4x, b4y = wx + tilt_s * step_p, wy - tilt_c * step_p

    side = Fraction(7)
    rows = [
        (HALF + Fraction(3, 100), HALF + Fraction(3, 100), one, zero),
        (Fraction(158, 100), HALF + Fraction(4, 100), one, zero),
        (HALF + Fraction(2, 100), Fraction(157, 100), one, zero),
        (Fraction(160, 100), Fraction(160, 100), one, zero),
        (wx, wy, wedged_c, wedged_s),
        (b1x, b1y, tilt_c, tilt_s),
        (b2x, b2y, tilt_c, tilt_s),
        (b3x, b3y, tilt_c, tilt_s),
        (b4x, b4y, tilt_c, tilt_s),
    ]
    witness = _make_rational_witness("W-test-wedged", side, rows)

    view, report = gb.regularize(witness)
    assert view is not None
    ev = _assert_admitted_two_route(witness, view, report)
    # The wedged square stayed near-axis while the 2x2 grid snapped flush.
    assert ev.measures["near_axis"] == 1
    assert ev.measures["house_total"] > report["before"]["measures"]["house_total"]


@pytest.mark.parametrize("filename", ["n-068.yaml", "n-105.yaml"])
def test_known_best_rational_witnesses(filename: str) -> None:
    """Real rational known-best witnesses regularize cleanly with two-route exact proof."""
    witness = load_witness(KNOWN_BEST / filename, fallback_schema=gb.WITNESS_SCHEMA)
    view, report = gb.regularize(witness)
    assert view is not None
    ev = _assert_admitted_two_route(witness, view, report)
    assert ev.measures["uneven_axis"] < report["before"]["measures"]["uneven_axis"]
    assert ev.measures["house_total"] > report["before"]["measures"]["house_total"]


def test_known_best_algebraic_number_field_witness() -> None:
    """A real `algebraic-number-field` witness (`n = 102`) regularizes cleanly over Q(alpha)."""
    witness = load_witness(KNOWN_BEST / "n-102.yaml", fallback_schema=gb.WITNESS_SCHEMA)
    assert witness["scalar"]["kind"] == "algebraic-number-field"

    view, report = gb.regularize(witness)
    assert view is not None
    assert view["scalar"]["kind"] == "algebraic-number-field"
    ev = _assert_admitted_two_route(witness, view, report)
    assert ev.measures["near_axis"] == 0
    assert ev.measures["uneven_axis"] < report["before"]["measures"]["uneven_axis"]
    assert ev.measures["house_total"] > report["before"]["measures"]["house_total"]


def test_cli_smoke_and_output_guard(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """CLI writes a schema-valid view to `--output` and refuses forbidden roots."""
    src = tmp_path / "src.yaml"
    out = tmp_path / "out.yaml"
    one, zero = Fraction(1), Fraction(0)
    witness = _make_rational_witness(
        "W-test-cli",
        Fraction(3),
        [
            (HALF + Fraction(1, 20), HALF + Fraction(1, 20), one, zero),
            (Fraction(16, 10), HALF + Fraction(1, 20), one, zero),
        ],
    )
    src.write_text(witness_document(witness), encoding="utf-8")

    code = gb.main([str(src), "--output", str(out), "--json"])
    assert code == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["status"] == "regularized"
    assert out.is_file()
    loaded = load_witness(out, fallback_schema=gb.WITNESS_SCHEMA)
    assert loaded["certificate"]["generator"] == gb.ALGORITHM
    assert loaded["certificate"]["credit"] == gb.CREDIT

    with pytest.raises(gb.GridBlocksError):
        gb.main([str(src), "--output", str(gb.WITNESSES / "forbidden.yaml")])
    with pytest.raises(gb.GridBlocksError):
        gb.main([str(src), "--output", str(gb.ROOT / "atlas/forbidden.yaml")])
