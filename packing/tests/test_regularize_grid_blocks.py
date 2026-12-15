"""Tests for the Cohesive Gravity 1D-lattice regularizer (`regularize_grid_blocks/2`)."""

from __future__ import annotations

import json
import math
import random
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from devtools import flip_regularization as flip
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
    assert gb.ALGORITHM == "regularize_grid_blocks/2"
    assert gb.CREDIT == "Regularized by the Squares Project (regularize_grid_blocks/2)"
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


@pytest.mark.parametrize("filename", ["n-068.yaml", "n-105.yaml", "n-131.yaml"])
def test_known_best_rational_witnesses(filename: str) -> None:
    """Real rational known-best witnesses regularize cleanly with two-route exact proof."""
    witness = load_witness(KNOWN_BEST / filename, fallback_schema=gb.WITNESS_SCHEMA)
    view, report = gb.regularize(witness)
    assert view is not None
    ev = _assert_admitted_two_route(witness, view, report)
    assert ev.measures["uneven_axis"] < report["before"]["measures"]["uneven_axis"]
    assert ev.measures["house_total"] > report["before"]["measures"]["house_total"]


@pytest.mark.parametrize("filename", ["n-102.yaml", "n-123.yaml"])
def test_known_best_algebraic_number_field_witnesses(filename: str) -> None:
    """Real `algebraic-number-field` witnesses (`n = 102`, `n = 123`) regularize cleanly."""
    witness = load_witness(KNOWN_BEST / filename, fallback_schema=gb.WITNESS_SCHEMA)
    assert witness["scalar"]["kind"] == "algebraic-number-field"

    view, report = gb.regularize(witness)
    assert view is not None
    assert view["scalar"]["kind"] == "algebraic-number-field"
    ev = _assert_admitted_two_route(witness, view, report)
    assert ev.measures["near_axis"] == 0
    assert ev.measures["uneven_axis"] < report["before"]["measures"]["uneven_axis"]
    assert ev.measures["house_total"] > report["before"]["measures"]["house_total"]
    if filename == "n-123.yaml":
        assert ev.measures["light_axis"] == 0
        assert ev.measures["uneven_axis"] == 0
        assert ev.measures["house_total"] == 338
        assert report["improvement"]["admitted_seam_relocations"] > 0


def test_pristine_symmetric_n226_has_zero_movement() -> None:
    """Pristine symmetric `n = 226` moves zero squares and reports `no-change`."""
    witness = load_witness(KNOWN_BEST / "n-226.yaml", fallback_schema=gb.WITNESS_SCHEMA)
    view, report = gb.regularize(witness)
    assert view is None
    assert report["status"] == "no-change"


def _make_staircase_677_style_witness(*, equalized: bool = False) -> dict[str, Any]:
    """Build a synthetic `n = 677`-style jagged multi-row staircase with `0.52` row slack.

    Side `s = 7.92`: five bottom rows of 6 unit squares (`30` axis squares) sitting left of
    a frozen tilted column at `x = 7.22` (left reach `6.52`, leaving `0.52` horizontal slack
    per row between the left wall and the tilted column while keeping the left half strictly
    heavier so `flip_regularization` picks one fixed D4 pose across starting offsets).
    When `equalized=False`, row 0 sits against the tilted column (leaving a `0.52` left wall
    slit) and rows 1..4 split at staggered columns `1+5, 2+4, 3+3, 4+2`; when `equalized=True`,
    every row spreads its `0.52` slack evenly across gaps.
    """
    side = Fraction(792, 100)
    slack = Fraction(52, 100)
    one, zero = Fraction(1), Fraction(0)
    tilt_c, tilt_s = _pythagorean_rotation(Fraction(1, 3))  # 36.87 deg, support along x = 0.7
    rows: list[tuple[Fraction, Fraction, Fraction, Fraction]] = []
    splits = (0, 1, 2, 3, 4)
    for row_idx, split_col in enumerate(splits):
        y = HALF + row_idx
        for col in range(6):
            if equalized:
                x = HALF + col + slack * Fraction(col + 1, 7)
            else:
                x = HALF + col + (slack if col >= split_col else Fraction(0))
            rows.append((x, y, one, zero))
    # Frozen tilted column along the right wall (`x = 7.22`, left reach `7.22 - 0.70 = 6.52`).
    rows.extend(
        (Fraction(722, 100), ty, tilt_c, tilt_s)
        for ty in (Fraction(7, 10), Fraction(21, 10), Fraction(35, 10), Fraction(49, 10))
    )
    return _make_rational_witness("W-test-staircase-677-style", side, rows)


def _view_centers_float(view: dict[str, Any]) -> np.ndarray:
    return np.array(
        [
            [float(Fraction(sq["center"][0])), float(Fraction(sq["center"][1]))]
            for sq in view["squares"]
        ],
        dtype=float,
    )


def test_staircase_677_style_consolidates_and_is_deterministic() -> None:
    """Cohesive Gravity consolidates a jagged 0.52-slack staircase deterministically under
    index permutation, alternate equalized start pose, and D4 symmetry."""
    base_w = _make_staircase_677_style_witness(equalized=False)
    view_base, rep_base = gb.regularize(base_w)
    assert view_base is not None
    ev_base = _assert_admitted_two_route(base_w, view_base, rep_base)
    assert ev_base.measures["house_total"] > rep_base["before"]["measures"]["house_total"]
    assert ev_base.measures["uneven_axis"] < rep_base["before"]["measures"]["uneven_axis"]
    assert rep_base["improvement"]["per_square_regressions"] == 0
    xy_base = _view_centers_float(view_base)

    # 1. Exact index-permutation invariance (0.0 diff after unpermuting).
    rng = random.Random(20261215)
    perm = list(range(len(base_w["squares"])))
    rng.shuffle(perm)
    perm_w = {
        **base_w,
        "id": "W-test-staircase-perm",
        "squares": [
            {**base_w["squares"][orig_i], "id": new_i + 1} for new_i, orig_i in enumerate(perm)
        ],
    }
    view_perm, rep_perm = gb.regularize(perm_w)
    assert view_perm is not None
    _assert_admitted_two_route(perm_w, view_perm, rep_perm)
    xy_perm = _view_centers_float(view_perm)
    inv_perm = [0] * len(perm)
    for new_i, orig_i in enumerate(perm):
        inv_perm[orig_i] = new_i
    perm_diff = float(np.max(np.linalg.norm(xy_perm[inv_perm] - xy_base, axis=1)))
    assert perm_diff == 0.0

    # 2. Alternate equalized starting pose converges to the identical canonical packing.
    alt_w = _make_staircase_677_style_witness(equalized=True)
    view_alt, rep_alt = gb.regularize(alt_w)
    assert view_alt is not None
    ev_alt = _assert_admitted_two_route(alt_w, view_alt, rep_alt)
    assert ev_alt.measures == ev_base.measures
    xy_alt = _view_centers_float(view_alt)
    alt_diff = float(np.max(np.linalg.norm(xy_alt - xy_base, axis=1)))
    assert alt_diff < 1e-8

    # 3. D4 invariance: turning the witness by Pose(90, True) yields the identical packing.
    turn = flip.Pose(rotate=90, flip=True)
    side_q = Fraction(base_w["side"])
    turned_squares = []
    for sq in base_w["squares"]:
        x0, y0 = Fraction(sq["center"][0]), Fraction(sq["center"][1])
        c0, s0 = Fraction(sq["basis"][0]), Fraction(sq["basis"][1])
        tx, ty = turn.point(x0, y0, side_q)
        # Rotate 90 CCW: (-s, c), then flip across falling diagonal: (-c, s), canonicalize.
        tc, ts = (c0, -s0) if s0 < 0 else ((s0, c0) if s0 > 0 else (Fraction(1), Fraction(0)))
        turned_squares.append(
            {
                "id": sq["id"],
                "center": [_literal(tx), _literal(ty)],
                "basis": [_literal(tc), _literal(ts)],
            }
        )
    turned_w = {**base_w, "id": "W-test-staircase-d4", "squares": turned_squares}
    view_d4, rep_d4 = gb.regularize(turned_w)
    assert view_d4 is not None
    ev_d4 = _assert_admitted_two_route(turned_w, view_d4, rep_d4)
    assert ev_d4.measures == ev_base.measures
    inv_turn = turn.inverse()
    xy_d4_back = np.array(
        [
            [
                float(
                    inv_turn.point(
                        Fraction(sq["center"][0]), Fraction(sq["center"][1]), side_q
                    )[0]
                ),
                float(
                    inv_turn.point(
                        Fraction(sq["center"][0]), Fraction(sq["center"][1]), side_q
                    )[1]
                ),
            ]
            for sq in view_d4["squares"]
        ],
        dtype=float,
    )
    d4_diff = float(np.max(np.linalg.norm(xy_d4_back - xy_base, axis=1)))
    assert d4_diff < 1e-8


def test_analytic_center_tiebreak_centers_wall_free_floating_group() -> None:
    """A wall-free floating axis square trapped between frozen tilted barriers is placed at
    its unique analytic center independent of initial offset."""
    one, zero = Fraction(1), Fraction(0)
    tilt_c, tilt_s = _pythagorean_rotation(
        Fraction(1, 3)
    )  # (4/5, 3/5), support along x/y = 0.7
    side = Fraction(8)

    def _build(float_x: Fraction) -> dict[str, Any]:
        # Lower-left slack 2x2 grid (provides strict house_total gain) + a floating axis
        # square trapped between four frozen tilted barriers around (5, 5) with 0.4 horizontal
        # corridor `[4.8, 5.2]` and 0.4 vertical corridor `[4.8, 5.2]`.
        rows = [
            (HALF + Fraction(1, 20), HALF + Fraction(1, 20), one, zero),
            (Fraction(16, 10), HALF + Fraction(1, 20), one, zero),
            (HALF + Fraction(1, 20), Fraction(16, 10), one, zero),
            (Fraction(162, 100), Fraction(162, 100), one, zero),
            # Floating wall-free axis square (index 4)
            (float_x, Fraction(5), one, zero),
            # Four frozen tilted barriers around (5, 5) with axis support 0.7 + 0.5 = 1.2:
            # left barrier at x=3.6 -> x >= 4.8; right barrier at x=6.4 -> x <= 5.2;
            # bottom barrier at y=3.6 -> y >= 4.8; top barrier at y=6.4 -> y <= 5.2.
            (Fraction(36, 10), Fraction(5), tilt_c, tilt_s),
            (Fraction(64, 10), Fraction(5), tilt_c, tilt_s),
            (Fraction(5), Fraction(36, 10), tilt_c, tilt_s),
            (Fraction(5), Fraction(64, 10), tilt_c, tilt_s),
        ]
        return _make_rational_witness("W-test-floating-ac", side, rows)

    w_left = _build(Fraction(485, 100))
    w_right = _build(Fraction(515, 100))
    v_left, r_left = gb.regularize(w_left)
    v_right, r_right = gb.regularize(w_right)
    assert v_left is not None
    assert v_right is not None
    _assert_admitted_two_route(w_left, v_left, r_left)
    _assert_admitted_two_route(w_right, v_right, r_right)
    assert r_left["blocks"]["analytic_center_tiebreak"] is True
    assert r_right["blocks"]["analytic_center_tiebreak"] is True
    x_l = float(Fraction(v_left["squares"][4]["center"][0]))
    x_r = float(Fraction(v_right["squares"][4]["center"][0]))
    # Unique strictly convex analytic center inside [4.8, 5.2] (including container walls
    # [0.5, 7.5], which shift the log-barrier optimum by ~-0.0035 from 5.0): identical
    # regardless of whether the floating square starts near the left or right barrier.
    assert 4.95 < x_l < 5.05
    assert 4.95 < x_r < 5.05
    assert abs(x_l - x_r) < 1e-8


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
