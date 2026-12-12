"""The grid-slack prototype on fixtures whose best drawing is known by hand.

Four unit squares scattered in a side-11/5 box can at best form a 2 x 2 block in a
corner, and the lower-left corner is the one nearest the start in L1: the view must put
them on exact halves there, at exactly the witness's side, decided on both exact routes,
with no house or stage total falling and every square paired one to one. A square turned
by `2 arctan(1/500)` (about 0.229 degrees) beside an axis square is straightened and
slid flush. A run directory under `witnesses/` is refused before anything is written.
When both ways of closing the tight set fail, the re-solve holds the unchanged squares at
their exact centres and tries again, and a literal past Python's integer-text limit moves
on to the next way rather than refusing the count. A rational `U` below the witness's side
is tried first, and one above it only after the witness's own side; the layer's generator
block keeps the defaults whatever threshold a run used.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import os
import signal
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest

from devtools import census_drawing_regularity as census
from devtools import regularize_axis_components as axis
from devtools import regularize_evand as driver
from devtools import regularize_grid_slack as slack
from devtools import render_regularized_atlas as render
from devtools.regularize_evand import Decision, view_geometry
from sqpack.yamlio import load_yaml

HALF = Fraction(1, 2)


REAL_RATIONAL_BOUND = slack.rational_bound


@pytest.fixture(autouse=True)
def _no_record_bound(monkeypatch: pytest.MonkeyPatch) -> None:
    """The synthetic fixtures borrow real counts (2, 4) whose case records' bounds would
    otherwise be tried first; a test that wants a record's bound restores it."""
    monkeypatch.setattr(slack, "rational_bound", lambda _n: None)


def _basis_witness(
    rows: list[tuple[Fraction, Fraction, Fraction, Fraction]], side: str = "11/5"
) -> dict[str, Any]:
    """A rational centre-basis witness, in a side-11/5 box unless `side` says otherwise."""

    def text(value: Fraction) -> str:
        return str(value.numerator) if value.denominator == 1 else str(value)

    return {
        "id": "W-fixture",
        "n": len(rows),
        "side": side,
        "square_size": "1",
        "representation": "center-basis",
        "scalar": {"kind": "rational"},
        "coordinates": {
            "origin": "lower-left",
            "axes": "x-right-y-up",
            "angle_unit": "not-applicable",
        },
        "squares": [
            {"id": index, "center": [text(x), text(y)], "basis": [text(c), text(s)]}
            for index, (x, y, c, s) in enumerate(rows, start=1)
        ],
        "claim": {
            "coordinate_provenance": "verified",
            "method": "exact-algebraic",
            "limitations": "synthetic fixture",
        },
        "source": {"path": "tests/synthetic"},
    }


def scattered() -> dict[str, Any]:
    """Four axis squares, each a few hundredths to a seventh off a 2 x 2 corner block."""
    one, zero = Fraction(1), Fraction(0)
    return _basis_witness(
        [
            (HALF + Fraction(1, 20), HALF + Fraction(1, 20), one, zero),
            (Fraction(16, 10), HALF, one, zero),
            (HALF, Fraction(16, 10), one, zero),
            (Fraction(165, 100), Fraction(165, 100), one, zero),
        ]
    )


def tilted() -> dict[str, Any]:
    """An axis square on the floor and a square turned about 0.229 degrees beside it."""
    t = Fraction(1, 500)
    c, s = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
    one, zero = Fraction(1), Fraction(0)
    return _basis_witness([(HALF, HALF, one, zero), (Fraction(16, 10), Fraction(6, 10), c, s)])


def _centres(view: dict[str, Any]) -> list[tuple[Fraction, Fraction]]:
    _side, placements, _corners = view_geometry(view)
    return [(x, y) for x, y, _c, _s in placements]


def test_scattered_squares_close_into_the_nearest_corner_block() -> None:
    view, report = slack.regularize(scattered(), slack.Settings())
    assert view is not None
    assert report["relation"] == "same"
    (first,) = report["attempts"]
    assert first["placement"]["status"] == "placed"
    assert Fraction(view["side"]) == Fraction(11, 5)
    assert _centres(view) == [
        (HALF, HALF),
        (Fraction(3, 2), HALF),
        (HALF, Fraction(3, 2)),
        (Fraction(3, 2), Fraction(3, 2)),
    ]
    verdicts = first["exact"]["verdicts"]
    assert verdicts["exact_verify"]["passed"]
    assert verdicts["independent"]["passed"]
    drawn = census.regularity(view)
    assert drawn["axis_sides"] == [0, 0, 1, 2, 1]
    assert drawn["uneven_axis"] == 3
    measured = slack.measure(4, scattered(), view, [])
    assert measured["identity"]["one_to_one"] is True
    assert measured["totals_fall"] is False
    assert view["certificate"]["kind"] == "regularized-view"
    assert view["certificate"]["side_relation"] == "same"


def test_a_near_axis_square_is_straightened_and_slid_flush() -> None:
    view, report = slack.regularize(tilted(), slack.Settings())
    assert view is not None
    assert [row["square"] for row in report["straightened"]] == [2]
    assert report["straightened"][0]["degrees"] == pytest.approx(0.229183, abs=1e-6)
    assert view["squares"][1]["basis"] == ["1", "0"]
    assert _centres(view) == [(HALF, HALF), (Fraction(3, 2), HALF)]
    assert view["certificate"]["straightened"] == [2]
    drawn = census.regularity(view)
    assert drawn["near_axis"] == 0
    assert drawn["axis"] == 2
    measured = slack.measure(2, tilted(), view, [2])
    assert measured["identity"]["unnamed_turns"] == []


def test_nothing_is_straightened_past_the_threshold() -> None:
    view, report = slack.regularize(tilted(), slack.Settings(near_axis_degrees=0.1))
    assert view is not None
    assert report["straightened"] == []
    assert view["squares"][1]["basis"] != ["1", "0"]


def test_a_run_directory_in_the_record_is_refused() -> None:
    with pytest.raises(slack.GridSlackError):
        slack.run_one(1, slack.ROOT / "witnesses" / "scratch", slack.Settings())
    assert not (slack.ROOT / "witnesses" / "scratch").exists()


def test_a_run_writes_its_view_report_and_drawing(tmp_path: Path) -> None:
    report = slack.run_one(1, tmp_path, slack.Settings())
    directory = tmp_path / "n-001"
    assert (directory / "report.json").is_file()
    assert report["n"] == 1
    assert "measured" in report
    assert (directory / "view.yaml.gz").is_file()
    assert (directory / "drawing.svg").read_text(encoding="utf-8").startswith("<?xml")


def test_a_report_names_the_witness_it_read_and_the_view_it_wrote(tmp_path: Path) -> None:
    """Review B of #530, B3: the source witness by digest and exact side, and the view's
    bytes by their Git blob id. The digest and the blob id are provenance only, checked
    here for being the right values and compared by nothing (OR-18). The admitting layer
    (#548) decides instead, holding `s_W_exact` to today's witness and measuring identity
    again."""
    import hashlib  # noqa: PLC0415

    from devtools.retained_data import git_blob  # noqa: PLC0415

    report = slack.run_one(1, tmp_path, slack.Settings())
    path = slack.KNOWN_BEST / "n-001.yaml"
    source = report["source"]
    assert source["path"] == "packing/witnesses/known-best/n-001.yaml"
    assert source["witness_sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()
    assert source["id"] == slack.load_source(1)["id"]
    assert Fraction(source["s_W_exact"]) == 1
    view = tmp_path / "n-001" / report["view"]["path"]
    assert report["view"]["git_blob"] == git_blob(view.read_bytes())


def test_a_rerun_without_a_view_leaves_no_earlier_view_or_drawing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Review B of #530, B4: a re-run that finds no view removes the run before's view,
    drawing and report before it writes its own."""
    slack.run_one(1, tmp_path, slack.Settings())
    directory = tmp_path / "n-001"
    assert (directory / "view.yaml.gz").is_file()

    def no_view(*_arguments: object) -> tuple[None, dict[str, Any]]:
        return None, {"attempts": [], "refusal": "no view this time", "seconds": 0}

    monkeypatch.setattr(slack, "regularize", no_view)
    report = slack.run_one(1, tmp_path, slack.Settings())
    assert "measured" not in report
    assert "view" not in report
    assert not (directory / "view.yaml.gz").exists()
    assert not (directory / "drawing.svg").exists()


def test_timeout_keeps_completed_attempt_and_current_exact_variant(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    settle = slack.settle_variant
    calls = 0

    def interrupted(rows: str, **kwargs: Any) -> Any:
        nonlocal calls
        calls += 1
        if calls == 6:
            signal.raise_signal(signal.SIGALRM)
        variant = settle(rows, **kwargs)
        variant.refusal = variant.record["refusal"] = "forced refusal"
        return variant

    monkeypatch.setattr(slack, "settle_variant", interrupted)
    report = slack.run_one(1, tmp_path, slack.Settings(), wall_timeout=60)
    assert report["refusal"] == "wall-clock timeout; generator incomplete"
    assert report["last_phase"] == {"name": "settle-variant", "rows": "all-tight"}
    finished, partial = report["attempts"]
    assert finished["frozen_tilted"] is False
    assert finished["refusal"]
    assert len(finished["exact"]["settled"]) == 4
    assert partial["frozen_tilted"] is True
    assert partial["placement"]["status"] == "placed"
    assert [v["rows"] for v in partial["exact"]["settled"]] == ["witness-contacts"]
    assert "verdicts" not in partial["exact"]
    assert json.loads((tmp_path / "n-001/report.json").read_text()) == report
    assert slack.decided(report, slack.load_source(1)).row == 1


def test_timeout_while_drawing_leaves_only_a_no_view_report(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    directory = tmp_path / "n-001"

    def interrupt(*_args: Any) -> str:
        assert (directory / "view.yaml.gz").is_file()
        signal.raise_signal(signal.SIGALRM)
        pytest.fail("the wall timer did not interrupt the drawing")

    monkeypatch.setattr(slack, "drawing", interrupt)
    report = slack.run_one(1, tmp_path, slack.Settings(), wall_timeout=60)
    assert report["last_phase"] == {"name": "drawing"}
    assert report["attempts"][-1]["exact"]["verdicts"]["independent"]["passed"]
    assert "measured" not in report
    assert "view" not in report
    assert [path.name for path in directory.iterdir()] == ["report.json"]
    assert slack.decided(report, slack.load_source(1)).row == 1


def test_negative_row_gaps_keep_pair_and_wall_identity_and_bound_unprintable_magnitudes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    tiny = Fraction(1, 10**5000)
    large = 1 / tiny
    normal = {"of": 2, "face": 0, "sign": 1}
    pair = slack.same.Row("pair", {}, tiny, 1, {"squares": [1, 2], "normal": normal})
    high = slack.same.Row("wall", {}, -large, -1, {"square": 2, "axis": "x", "wall": "high"})
    clear = slack.same.Row("wall", {}, -tiny, 1)
    tangent = slack.same.Row("wall", {}, Fraction(0), 1)
    monkeypatch.setattr(slack, "NEGATIVE_ROW_SAMPLE_LIMIT", 2)
    rows = [clear, pair, tangent, high, pair]
    records = slack.negative_row_gaps(slack.same.Solution({}, [], [], rows, []))
    assert records["total"] == 3
    first, second = records["sample"]
    assert first["squares"] == [1, 2]
    assert first["normal"] == normal
    assert (second["square"], second["axis"], second["wall"]) == (2, "x", "high")
    for value, record in ((tiny, first), (large, second)):
        assert record["sign"] == -1
        assert Fraction(2) ** record["abs_lower_pow2"] < value
        assert value < Fraction(2) ** record["abs_upper_pow2"]
    assert len(json.dumps(records)) < 512


def test_exact_variant_attaches_only_negative_gaps_to_its_refusal() -> None:
    short = Fraction(1, 10**14)
    witness = _basis_witness([(HALF, HALF, Fraction(1), Fraction(0))], side=str(1 - short))
    frame = slack.same.exact_frame(witness)
    poses = slack.view_poses(frame, [])
    matched = slack.same.match_rotations(frame, poses, own=True)
    variant = slack.settle_variant(
        "all-tight",
        frame=frame,
        poses=poses,
        matched=matched,
        tight=slack.same.tight_rows(frame, poses, matched),
        watched=[],
        changed=set(),
    )
    assert variant.refusal == "penetrated: 2 selected separation rows violated at this side"
    assert variant.record["max_displacement_square"] == 1
    sample = variant.record["negative_row_gaps"]["sample"]
    assert {r["axis"] for r in sample} == {"x", "y"}
    for r in sample:
        assert r["kind"] == "wall"
        assert r["square"] == 1
        assert r["wall"] in {"low", "high"}
        assert Fraction(2) ** r["abs_lower_pow2"] < short < Fraction(2) ** r["abs_upper_pow2"]


def test_negative_row_gaps_cover_a_number_field_enclosure() -> None:
    frame = slack.same.exact_frame(slack.load_source(51), number_field=True)
    # The field side is (16 + 5 sqrt(2))/3, strictly below eight.
    row = slack.same.Row("wall", {}, 8 - frame.side, 1)
    gaps = slack.negative_row_gaps(slack.same.Solution({}, [], [], [row], []))
    (record,) = gaps["sample"]
    assert record["sign"] == -1
    magnitude = 8 - frame.side
    assert Fraction(2) ** record["abs_lower_pow2"] < magnitude
    assert magnitude < Fraction(2) ** record["abs_upper_pow2"]


def _row(coefficients: dict[int, int], rhs: Fraction, priority: tuple[int, ...]) -> Any:
    return slack.same.Row(
        "pair" if len(coefficients) > 1 else "wall",
        {column: Fraction(value) for column, value in coefficients.items()},
        rhs,
        1,
        {},
        priority,
    )


def test_only_the_witness_contacts_of_unchanged_squares_are_closed() -> None:
    frame = slack.same.exact_frame(scattered())
    # Squares 1 and 2 (columns 0 and 2) are 0.05 apart along x in the witness: a near
    # contact, not a contact. Square 2 sits on the floor (column 3): a contact.
    apart = _row({0: -1, 2: 1}, Fraction(1), (0, 0, 1))
    floor = _row({3: 1}, HALF, (1, 1, 1))
    kept, left = slack.closable([apart, floor], frame, changed=set())
    assert kept == [floor]
    assert left == [apart]
    kept, left = slack.closable([apart, floor], frame, changed={1})
    assert left == []


def test_a_left_open_row_the_solve_penetrates_is_closed_after_all() -> None:
    # x0 = 1/2 on the wall, x1 = x0 + 1 closed, x2 left open at 2.4 although x2 >= x1 + 1.
    wall = _row({0: 1}, HALF, (1, 0, 0))
    pair = _row({0: -1, 2: 1}, Fraction(1), (0, 0, 1))
    later = _row({2: -1, 4: 1}, Fraction(1), (0, 1, 2))
    generator = [(HALF, HALF), (Fraction(3, 2), HALF), (Fraction(12, 5), HALF)]
    solution, _promoted, _rounds, reopened = slack.settle_reopening(
        [pair, wall], [later], generator
    )
    assert reopened == 1
    assert solution.values[4] == Fraction(5, 2)


def test_a_witness_above_the_bound_is_solved_at_the_bound_first(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Owner, 13 October 2026: a valid view has "equal or smaller side". The fixture's
    four squares sit in a box of 11/5, above n = 4's verified upper bound 2, so the box
    of side 2 is tried first and closes them into the 2 x 2 block, at the bound."""
    monkeypatch.setattr(slack, "rational_bound", REAL_RATIONAL_BOUND)
    assert slack.rational_bound(4) == 2
    assert slack.attempts_for(scattered()) == slack.BOUND_FIRST
    frame = slack.frame_for(scattered(), "bound")
    assert frame is not None
    assert frame.side == 2
    same_frame = slack.frame_for(scattered(), "same")
    assert same_frame is not None
    assert same_frame.side == Fraction(11, 5)
    view, report = slack.regularize(scattered(), slack.Settings())
    assert view is not None
    assert report["relation"] == "bound"
    assert Fraction(view["side"]) == 2
    assert sorted(_centres(view)) == [
        (HALF, HALF),
        (HALF, Fraction(3, 2)),
        (Fraction(3, 2), HALF),
        (Fraction(3, 2), Fraction(3, 2)),
    ]


def test_a_bound_above_the_witness_is_tried_after_its_own_side(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Where `U` is above `s_W` (n = 171 and 198 in the record), a view at the witness's
    own side is already at most `U`, so the same side is tried first and the bound only
    after no view there could be found (#580 review A6)."""
    for n in (171, 198):
        witness = slack.load_source(n)
        upper = REAL_RATIONAL_BOUND(n)
        assert upper is not None
        assert upper > slack.same.exact_frame(witness).side
        monkeypatch.setattr(slack, "rational_bound", REAL_RATIONAL_BOUND)
        assert slack.attempts_for(witness) == slack.ATTEMPTS

    above = Fraction(12, 5)
    monkeypatch.setattr(slack, "rational_bound", lambda _n: above)
    assert slack.attempts_for(scattered()) == slack.ATTEMPTS
    real = slack.attempt
    tried: list[tuple[str, bool, Fraction]] = []

    def same_side_refused(
        witness: dict[str, Any],
        frame: Any,
        relation: str,
        settings: slack.Settings,
        *,
        freeze: bool,
    ) -> Any:
        tried.append((relation, freeze, frame.side))
        if relation == "same":
            refused = {"relation": relation, "frozen_tilted": freeze, "refusal": "by the test"}
            return None, refused, []
        return real(witness, frame, relation, settings, freeze=freeze)

    monkeypatch.setattr(slack, "attempt", same_side_refused)
    view, report = slack.regularize(scattered(), slack.Settings())
    assert tried == [
        ("same", False, Fraction(11, 5)),
        ("same", True, Fraction(11, 5)),
        ("bound", False, above),
    ]
    assert view is not None
    assert report["relation"] == "bound"
    assert Fraction(view["side"]) == above


def test_admitted_views_describe_the_generator_by_its_defaults(tmp_path: Path) -> None:
    """A run at 5 degrees keeps its threshold in its own parameters, and the generator
    block the layer's index shares is the defaults, so runs at 0.5, 1 and 5 degrees are
    admitted side by side (owner, 13 October 2026; #580 review A6)."""
    run = tmp_path / "grid-5"
    report = slack.run_one(1, run, slack.Settings(near_axis_degrees=5.0))
    assert report["settings"]["near_axis_degrees"] == 5.0
    views, run_block, generator = slack.admitted_views(run, [])
    assert views == []
    assert run_block["parameters"]["near_axis_degrees"] == 5.0
    assert generator["settings"] == slack.DEFAULT_SETTINGS
    assert generator["settings"]["near_axis_degrees"] == slack.NEAR_AXIS_DEGREES


def test_a_closed_form_bound_is_never_a_frame(monkeypatch: pytest.MonkeyPatch) -> None:
    """n = 5's bound is 2 + (1/2)sqrt(2): its 60-digit value is not the bound."""
    monkeypatch.setattr(slack, "rational_bound", REAL_RATIONAL_BOUND)
    assert slack.rational_bound(5) is None
    assert slack.rational_bound(301) is not None


def test_no_bound_attempt_at_a_closed_form_bound(monkeypatch: pytest.MonkeyPatch) -> None:
    """Review B of #530, B1: n = 5's bound is 2 + (1/2)sqrt(2). Its 60-digit value is
    1.3e-61 above it, and a view solved in a box of that side was exactly verified above
    `U` and labelled `bound`; a closed form is no frame, so n = 5 tries `s_W` alone. The
    case records' bounds are read here, as the generator reads them."""
    monkeypatch.setattr(slack, "rational_bound", REAL_RATIONAL_BOUND)
    witness = slack.load_source(5)
    assert slack.rational_bound(5) is None
    assert slack.frame_for(witness, "bound") is None
    view, report = slack.regularize(witness, slack.Settings())
    assert [row["relation"] for row in report["attempts"]] == ["same", "same"]
    assert view is None
    # A rational `U` above `s_W` is still a frame (n = 171's printed side truncates it).
    upper = slack.rational_bound(171)
    assert upper is not None
    bound = slack.frame_for(slack.load_source(171), "bound")
    assert bound is not None
    assert bound.side == upper


def beside_a_tilted_square() -> dict[str, Any]:
    """Two axis squares on the floor a tenth apart, and a square turned by
    `arctan(3/4)` (about 36.9 degrees) wedged into the opposite corner of a side-3 box:
    the placement slides the second axis square flush and leaves the tilted one alone."""
    one, zero = Fraction(1), Fraction(0)
    return _basis_witness(
        [
            (HALF, HALF, one, zero),
            (Fraction(16, 10), HALF, one, zero),
            (Fraction(23, 10), Fraction(23, 10), Fraction(4, 5), Fraction(3, 5)),
        ],
        side="3",
    )


def test_anchoring_substitutes_held_columns_and_keeps_every_gap() -> None:
    row = _row({0: -1, 2: 1}, Fraction(1), (0, 0, 1))
    values = {0: HALF, 2: Fraction(8, 5)}
    (held,) = slack.anchor([row], {0: HALF})
    assert held.coefficients == {2: Fraction(1)}
    assert held.gap({2: Fraction(8, 5)}) == row.gap(values) == Fraction(1, 10)
    (constant,) = slack.anchor([row], values)
    assert constant.coefficients == {}
    assert constant.gap({}) == Fraction(1, 10)
    generator = [(HALF, HALF), (Fraction(8, 5), HALF)]
    solution, _promoted, _rounds, _reopened = slack.settle_reopening(
        [row], [], generator, {0: HALF, 1: HALF}
    )
    assert solution.values[0] == HALF
    assert solution.values[2] == Fraction(3, 2)
    assert 0 not in solution.free_columns
    assert 1 not in solution.free_columns


def test_an_anchored_way_holds_the_unchanged_tilted_square_exactly(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    real = slack.settle_variant

    def refusing(rows: str, **kwargs: Any) -> Any:
        settled = real(rows, **kwargs)
        if rows not in slack.ANCHORED:
            settled.refusal = settled.record["refusal"] = "penetrated: forced by the test"
        return settled

    monkeypatch.setattr(slack, "settle_variant", refusing)
    witness = beside_a_tilted_square()
    view, report = slack.regularize(witness, slack.Settings())
    assert view is not None
    settled = report["attempts"][0]["exact"]["settled"]
    assert [variant["rows"] for variant in settled] == [
        "witness-contacts",
        "all-tight",
        "anchored-tilted",
    ]
    assert settled[-1]["anchored"] == 1
    assert view["certificate"]["resolve"]["rows"] == "anchored-tilted"
    assert view["certificate"]["resolve"]["anchored_squares"] == 1
    assert _centres(view) == [
        (HALF, HALF),
        (Fraction(3, 2), HALF),
        (Fraction(23, 10), Fraction(23, 10)),
    ]
    verdicts = report["attempts"][0]["exact"]["verdicts"]
    assert verdicts["exact_verify"]["passed"]
    assert verdicts["independent"]["passed"]


def test_a_literal_past_the_digit_limit_tries_the_next_way(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    real = slack.same.same_side_witness
    calls: list[int] = []

    def too_long_once(*args: Any, **kwargs: Any) -> Any:
        calls.append(1)
        if len(calls) == 1:
            raise ValueError("Exceeds the limit (4300 digits) for integer string conversion")
        return real(*args, **kwargs)

    monkeypatch.setattr(slack.same, "same_side_witness", too_long_once)
    view, report = slack.regularize(scattered(), slack.Settings())
    assert view is not None
    settled = report["attempts"][0]["exact"]["settled"]
    assert settled[0]["refusal"].startswith("literal-too-long")
    assert settled[1]["refusal"] is None
    assert view["certificate"]["resolve"]["rows"] == settled[1]["rows"]


def test_the_own_pairing_names_turns_square_for_square() -> None:
    one, zero = Fraction(1), Fraction(0)
    t = Fraction(1, 500)
    c, s = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
    source = [(HALF, HALF, one, zero), (Fraction(16, 10), Fraction(6, 10), c, s)]
    view = [(HALF, HALF, one, zero), (Fraction(3, 2), HALF, one, zero)]
    paired = slack.own_pairing(view, source, [1])
    assert paired["turned"] == [1]
    assert paired["unnamed_turns"] == []
    assert float(paired["max_move"]) == pytest.approx(0.1 * 2**0.5, rel=1e-6)
    assert slack.own_pairing(view, source, [])["unnamed_turns"] == [1]
    view, _report = slack.regularize(tilted(), slack.Settings())
    assert view is not None
    measured = slack.measure(2, tilted(), view, [2])
    assert measured["identity"]["own_pairing"]["unnamed_turns"] == []


def test_the_layer_contract_names_this_version() -> None:
    """A view this version makes can enter the layer: the contract's generators, the
    index schema, the method mark the checker looks for and the drawing's sentence all
    name it, beside the version whose views the layer already draws."""
    schema = load_yaml(
        (axis.ATLAS_DIR.parent / "regularized-atlas-index.schema.yaml").read_text()
    )
    named = schema["$defs"]["generator_id"]["enum"]
    assert set(named) == set(axis.GENERATORS)
    assert {slack.GENERATOR, axis.GRID_GENERATOR} <= set(axis.GRID_GENERATORS)
    assert axis.METHOD_MARKS[slack.GENERATOR] in slack.METHOD
    assert slack.GENERATOR in render.MADE_BY
    assert slack.GENERATOR in schema["properties"]["generators"]["properties"]


def test_the_decision_reads_a_given_bound_in_place_of_the_records() -> None:
    """`decided` takes `U` from the case record unless the caller gives one, as the
    registration of a row-3 view asks how the view is decided once its side is the bound
    (`register_regularized_bounds`, T-156): below the given bound the view is a row-3
    register-result candidate; at it, its side the witness's own, it is not."""
    side = Fraction(11, 5)
    report = {
        "n": 4,
        "attempts": [
            {
                "exact": {
                    "side": "11/5",
                    "verdicts": {
                        "exact_verify": {"passed": True},
                        "independent": {"passed": True},
                    },
                }
            }
        ],
        "measured": {
            "identity": {"one_to_one": True, "max_move": "0"},
            "shades": {"regressions": []},
            "visible_change": False,
            "totals_fall": False,
        },
    }
    held = slack.decided(report, scattered(), upper=side + Fraction(1, 10**15))
    assert (held.row, held.decision) == (3, "no-change")
    registered = slack.decided(report, scattered(), upper=side)
    assert registered.row != 3
    assert registered.decision == "no-change"


def test_admission_holds_the_view_to_this_checkouts_witness(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """#548 review B4: admission holds a grid view to the witness this checkout holds, by
    the run's exact side and by measuring the view again against it; the run's witness
    digest and view blob are provenance, compared with nothing (OR-18)."""
    # T-174's n = 105 retains a selected grid-slack view after the 17 October adoption.
    n = 105
    index = json.loads(axis.ATLAS.index.read_text(encoding="utf-8"))
    (entry,) = (record for record in index["entries"] if record["n"] == n)
    assert entry["generator"] in axis.GRID_GENERATORS
    directory = tmp_path / f"n-{n:03d}"
    directory.mkdir()
    stored = (axis.REPO / entry["view"]["path"]).read_bytes()
    (directory / "view.yaml.gz").write_bytes(stored)
    contacts = entry["measured"]["contacts"]
    recorded = {
        "identity": {**entry["regularization"]["identity"], "symmetry": 0},
        "shades": {
            **{rule: dict(contacts[rule]) for rule in ("house", "stage")},
            "regressions": [],
            "against_current": {"regressions": []},
        },
    }
    measured_on: list[str] = []

    def measure(_n: int, witness: Any, _view: Any, _straightened: Any) -> dict[str, Any]:
        measured_on.append(str(witness["id"]))
        return json.loads(json.dumps(recorded))

    admit = Decision(10, "admit", None, None, "every admission condition holds")
    monkeypatch.setattr(slack, "measure", measure)
    monkeypatch.setattr(slack, "decided", lambda _report, _witness, _routes: admit)

    # The view is the drawn one; deciding it on both exact routes takes about 80 s at a
    # count this size (it did at 241), and is the next test's subject, on a count that
    # decides in well under a second.
    def view_decided(_n: int, _report: Any, path: Path, _witness: Any) -> Any:
        view = load_yaml(gzip.decompress(path.read_bytes()).decode())["witness"]
        return view, dict.fromkeys(VERDICTS, True)

    monkeypatch.setattr(slack, "view_decided", view_decided)
    witness = slack.load_source(n)
    own = slack.same.literal(slack.same.exact_frame(witness).side)
    held = hashlib.sha256((axis.REPO / entry["source"]["witness"]).read_bytes()).hexdigest()

    def admitted(source: Any, **extra: Any) -> Any:
        report = {
            "n": n,
            "generator": slack.GENERATOR,
            "source": source,
            "attempts": [
                {"exact": {"verdicts": {name: {"passed": True} for name in VERDICTS}}}
            ],
            "measured": {"identity": {"one_to_one": True}},
            **extra,
        }
        (directory / "report.json").write_text(json.dumps(report))
        return slack.admitted(directory, "grid-slack-fixture")

    # A report from before the run recorded the witness's side: measured here, and said.
    older = admitted(f"packing/witnesses/known-best/n-{n:03d}.yaml")
    assert measured_on == [witness["id"]]
    assert older.source["sha256"] == held
    assert older.measured["source_note"] == slack.UNRECORDED_SIDE
    # The run's digests are provenance: a different digest or blob decides nothing.
    source = {"witness": "x", "witness_sha256": "0" * 64, "s_W_exact": own}
    later = admitted(source, view={"path": "view.yaml.gz", "git_blob": "0" * 40})
    assert later.source["sha256"] == held
    assert "source_note" not in later.measured
    assert later.regularization["identity"]["moved"] == recorded["identity"]["moved"]
    # A run on a witness at another side is refused, and so is a view that no longer
    # pairs one to one with this checkout's witness.
    with pytest.raises(slack.GridSlackError, match="run the count again on this witness"):
        admitted({**source, "s_W_exact": "1"})
    recorded["identity"]["one_to_one"] = False
    with pytest.raises(slack.GridSlackError, match="does not pair one to one"):
        admitted(source)


VERDICTS = ("exact_verify", "independent")


def test_a_view_is_decided_against_a_closed_form_bound_exactly() -> None:
    """`regularize_evand.upper_bound` gives `U` only where it is rational, so `decided`
    holds the side to the bound the driver holds exactly: below n = 5's closed form
    2 + (1/2)sqrt(2) a view is a register candidate (row 3), above it a dilated side (row
    4), and neither is read as against an unknown `U`."""
    witness = slack.load_source(5)

    def decided(side: str) -> Decision:
        report = {
            "n": 5,
            "attempts": [
                {
                    "exact": {
                        "verdicts": {name: {"passed": True} for name in VERDICTS},
                        "side": side,
                    }
                }
            ],
            "measured": {
                "identity": {"one_to_one": True},
                "shades": {"regressions": [], "against_current": {}},
                "visible_change": True,
                "totals_fall": False,
            },
        }
        return slack.decided(report, witness)

    below, above = decided("2707/1000"), decided("2708/1000")
    assert (below.row, below.decision) == (3, "held")
    assert "below the verified upper bound" in below.reason
    assert (above.row, above.decision) == (4, "held")
    assert "above the verified upper bound" in above.reason


def test_a_number_field_house_is_drawn_at_its_own_side_in_its_own_field() -> None:
    """think-mbdw: an algebraic house has its own frame over its number field. n = 51's
    house, in `Q(sqrt 2)`, is regular as published, so the view changes no square; it is
    written in the witness's field at exactly `s_W`, decided on both exact routes (the
    second the number-field checker), and held to the closed-form `U` exactly: `same`, row
    10 or no change, never row 3 or 4."""
    witness = slack.load_source(51)
    frame = slack.same.exact_frame(witness, number_field=True)
    assert frame.kind == "algebraic-number-field"
    assert slack.scalars.text(frame.side) == "['16/3', '5/3']"
    with pytest.raises(slack.same.SameSideError, match="no rational frame"):
        slack.same.exact_frame(witness)
    view, report = slack.regularize(witness, slack.Settings(0.5, slack.TRUST, slack.TIME_LIMIT))
    assert view is not None, report.get("refusal")
    assert report["relation"] == "same"
    assert view["scalar"] == witness["scalar"]
    assert view["side"] == ["16/3", "5/3"]
    exact = report["attempts"][-1]["exact"]
    assert {name: exact["verdicts"][name]["passed"] for name in VERDICTS} == dict.fromkeys(
        VERDICTS, True
    )
    assert exact["verdicts"]["independent"]["pairs_tested"] > 0
    side, _placements, _corners = view_geometry(view)
    bound = driver.verified_bound(driver.case_facts(51))
    assert bound is not None
    assert bound.compare(side) == 0
    report["n"] = 51
    report["measured"] = slack.measure(51, witness, view, [])
    decision = slack.decided(report, witness)
    assert decision.row in (5, 10)
    assert decision.decision in ("no-change", "admit")


def test_a_grid_run_is_dated_by_its_reports_and_not_by_its_files_time(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """#548 review C, C2: Git keeps no modification times, so a copied or restored grid
    run directory would be dated the day it was copied. The run is dated by the latest
    time its reports record; a run none of whose reports records one is dated by the
    index, as the driver's undated receipts are, and refused where the index has none."""
    run_dir = tmp_path / "all"
    run_id = f"grid-slack-{run_dir.name}"
    admit = Decision(10, "admit", None, None, "every admission condition holds")
    monkeypatch.setattr(slack, "decided", lambda _report, _witness: admit)

    def report(n: int, **extra: Any) -> Path:
        directory = run_dir / f"n-{n:03d}"
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / "report.json"
        body = {"n": n, "generator": slack.GENERATOR, "seconds": 1.5, "settings": {}}
        path.write_text(json.dumps({**body, **extra}))
        os.utime(path, (0, 0))
        return path

    report(4)  # from before reports recorded the time: written before the others
    report(5, finished="2026-10-13T01:00:00Z")
    report(6, finished="2026-10-12T05:00:00Z")
    block, _settings = slack.run_block(run_dir, run_id)
    assert (block["finished"], block["counts"]) == ("2026-10-13", 3)

    for n in (5, 6):
        report(n)
    block, _settings = slack.run_block(run_dir, run_id)
    assert block["finished"] is None
    held = [{"id": run_id, "finished": "2026-10-12"}]
    assert driver.dated_runs([block], held)[0]["finished"] == "2026-10-12"
    with pytest.raises(driver.EvandRunError, match="records no finish time"):
        driver.dated_runs([block], [])


def test_admission_decides_the_view_file_it_admits(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """#548 review C, C1: admission decides the view file as it is now, on both exact
    routes, with its exact side and id held to its report's, before anything is measured
    on it; the table decides on those routes and the entry records them, not the report's
    verdicts. A square moved 1e-15 into its neighbour, beside a report whose verdicts say
    both routes passed, is refused, as the reviewer's mutant at 241 is; so are another
    side, another id, routes the run recorded otherwise and a file that does not read."""
    n = 4
    witness = slack.load_source(n)
    directory = tmp_path / f"n-{n:03d}"
    directory.mkdir()
    pristine = {**json.loads(json.dumps(witness)), "id": slack.regularized_id(witness)}
    side = slack.same.literal(slack.same.exact_frame(witness).side)
    shades = {"before": [0] * n, "after": [0] * n}
    measured: list[str] = []
    routed: list[Any] = []

    def measure(_n: int, _witness: Any, view: Any, _straightened: Any) -> dict[str, Any]:
        measured.append(str(view["id"]))
        return {
            "identity": {
                "one_to_one": True,
                "moved": 0,
                "max_move": 0.0,
                "max_turn_deg": 0.0,
                "symmetry": 0,
            },
            "shades": {
                "house": dict(shades),
                "stage": dict(shades),
                "regressions": [],
                "against_current": {"regressions": []},
            },
        }

    def decided(_report: Any, _witness: Any, routes: Any) -> Decision:
        routed.append(routes)
        return Decision(10, "admit", None, None, "every admission condition holds")

    monkeypatch.setattr(slack, "measure", measure)
    monkeypatch.setattr(slack, "decided", decided)

    def admitted(view: dict[str, Any], *, said: str = side, passed: bool = True) -> Any:
        text = slack.witness_document(view)
        (directory / "view.yaml.gz").write_bytes(gzip.compress(text.encode(), mtime=0))
        verdicts = {"exact_verify": {"passed": True}, "independent": {"passed": passed}}
        report = {
            "n": n,
            "generator": slack.GENERATOR,
            "source": {"s_W_exact": side},
            "attempts": [{"exact": {"side": said, "verdicts": verdicts}}],
            "measured": {"identity": {"one_to_one": True}},
        }
        (directory / "report.json").write_text(json.dumps(report))
        return slack.admitted(directory, "grid-slack-fixture")

    entry = admitted(pristine)
    assert routed == [dict.fromkeys(VERDICTS, True)]
    assert entry.routes == {"repository_verifier": True, "independent_checker": True}
    assert measured == [pristine["id"]]
    # Square 2 moved 1e-15 left, into square 1: both routes refuse the file, whatever the
    # report says, and it is refused before anything is measured on it.
    moved = json.loads(json.dumps(pristine))
    moved["squares"][1]["corners"] = [
        [slack.same.literal(Fraction(x) - Fraction(1, 10**15)), y]
        for x, y in moved["squares"][1]["corners"]
    ]
    with pytest.raises(slack.GridSlackError, match="fails exact_verify and independent"):
        admitted(moved)
    assert measured == [pristine["id"]]
    with pytest.raises(slack.GridSlackError, match="side is 2, not the 3 its report"):
        admitted(pristine, said="3")
    edited = {**pristine, "id": "W-known-best-n004-edited"}
    with pytest.raises(slack.GridSlackError, match="id is W-known-best-n004-edited"):
        admitted(edited)
    with pytest.raises(slack.GridSlackError, match="decided otherwise by independent"):
        admitted(pristine, passed=False)
    (directory / "view.yaml.gz").write_bytes(gzip.compress(b"witness: [", mtime=0))
    with pytest.raises(slack.GridSlackError, match="does not read as a rational view"):
        slack.admitted(directory, "grid-slack-fixture")
    (directory / "view.yaml.gz").unlink()
    with pytest.raises(slack.GridSlackError, match=r"no view\.yaml\.gz beside the report"):
        slack.admitted(directory, "grid-slack-fixture")
    assert measured == [pristine["id"]]


def test_feasibility_holds_the_move_bound_and_a_zero_trust_is_refused() -> None:
    """Review B of #530, B5: `feasible` holds the rows `place` holds, the L1 move bound
    among them, so a straightening it accepts can be placed; `--trust 0` would divide the
    tie-break's weight by zero and is refused."""
    one, zero = Fraction(1), Fraction(0)
    witness = _basis_witness([(Fraction(6, 10), Fraction(6, 10), one, zero)])
    frame = slack.frame_for(witness, "same")
    assert frame is not None
    g = slack.geometry(frame, [])

    def pushed(step: float) -> slack.Rows:
        """Rows asking the square to move `step` right and `step` up: within the trust
        region per coordinate, and `2 * step` in L1."""
        rows = slack.Rows()
        rows.add({0: 1.0}, float(g.x0[0]) + step, float("inf"), "test")
        rows.add({1: 1.0}, float(g.y0[0]) + step, float("inf"), "test")
        return rows

    assert slack.feasible(g, pushed(0.2), slack.TRUST)
    assert not slack.feasible(g, pushed(0.3), slack.TRUST)
    with pytest.raises(slack.GridSlackError, match="positive"):
        slack.Settings(trust=0.0)
    with pytest.raises(SystemExit):
        slack.parser().parse_args(["--n", "5", "--run-dir", "scratch", "--trust", "0"])


def test_choose_snaps_straightens_sub_float64_underflow_tilt() -> None:
    """A near-axis rational rotation tilted by `1e-30` from 90 degrees underflows binary64
    `tilt_degrees()` to `0.0`, yet `canonical(rotation) != AXIS`; `choose_snaps` must still
    straighten it rather than freezing it as a tilted square."""
    t = Fraction(1, 10**30)
    # Unit vector (c, s) rotated by ~2e-30 rad from (0, 1): float64 degrees_of == 90.0.
    c = -2 * t / (1 + t * t)
    s = (1 - t * t) / (1 + t * t)
    assert c * c + s * s == 1
    assert slack.tilt_degrees((c, s)) == 0.0
    assert slack.canonical((c, s)) != slack.same.AXIS
    witness = _basis_witness([(Fraction(6, 10), Fraction(6, 10), c, s)], side="2")
    frame = slack.same.exact_frame(witness)
    snapped, refused, _tilts = slack.choose_snaps(witness, frame, slack.Settings(), freeze=True)
    assert snapped == [0]
    assert refused == []


def test_anchored_settle_variant_skips_both_anchored_pair_rows() -> None:
    """In `anchored-tilted` / `anchored`, unchanged held squares already satisfy exact
    witness separation; a pair row between two held squares is omitted rather than turned
    into a constant relaxed row."""
    witness = beside_a_tilted_square()
    frame = slack.same.exact_frame(witness)
    poses = slack.view_poses(frame, [])
    matched = slack.same.match_rotations(frame, poses, own=True)
    # Inject a synthetic negative-gap pair row between two unchanged squares (0 and 2).
    bad_pair = slack.same.Row(
        "pair",
        {0: Fraction(-1), 4: Fraction(1)},
        Fraction(100),
        1,
        {"squares": [1, 3]},
        (0, 0, 2),
    )
    variant = slack.settle_variant(
        "anchored",
        frame=frame,
        poses=poses,
        matched=matched,
        tight=[bad_pair],
        watched=[],
        changed=set(),
    )
    assert variant.refusal is None
    assert variant.record["anchored"] == 3


def test_per_square_contact_mode_relaxes_accidental_stage_contact_when_counts_hold() -> None:
    """Bug 3: `kept_contacts` (`pair` mode) hard-locks an accidental `0.008` stage contact
    even when both squares can trade it for flush contacts without losing per-square counts.
    In `per-square` mode, the accidental stage pair relaxes while Policy Row 7 holds."""
    one, zero = Fraction(1), Fraction(0)
    # Side 3.05 box:
    # sq1 at (0.5, 0.508), sq2 at (1.5, 0.5) -> accidental 0.008 stage contact (not house).
    # sq3 at (0.5, 1.56) -> sq1 can slide up +0.052 to touch sq3 flush (keeping wall-left)
    # while sq2 slides right to wall-right (2.55, 0.5) to touch bottom + right walls (2 >= 2)!
    # Under `pair` mode, sq1 and sq2 are locked within 0.0099 in x/y so sq1 cannot slide +0.052
    # to touch sq3 unless sq2 leaves the bottom wall.
    witness = _basis_witness(
        [
            (HALF, Fraction(508, 1000), one, zero),
            (Fraction(3, 2), HALF, one, zero),
            (HALF, Fraction(156, 100), one, zero),
            (Fraction(255, 100), Fraction(156, 100), one, zero),
        ],
        side="61/20",
    )
    pair_view, _ = slack.regularize(
        witness, slack.Settings(contact_mode=slack.CONTACT_MODE_PAIR)
    )
    ps_view, ps_report = slack.regularize(
        witness, slack.Settings(contact_mode=slack.CONTACT_MODE_PER_SQUARE)
    )
    assert pair_view is not None
    assert ps_view is not None
    assert ps_report["settings"]["contact_mode"] == slack.CONTACT_MODE_PER_SQUARE
    ps_shades = driver.contact_shades(4, witness, ps_view, "witness")
    pair_shades = driver.contact_shades(4, witness, pair_view, "witness")
    assert ps_shades["regressions"] == []
    ps_house = sum(k * c for k, c in enumerate(ps_shades["house"]["after"]))
    pair_house = sum(k * c for k, c in enumerate(pair_shades["house"]["after"]))
    assert ps_house >= pair_house


def test_disjunctive_corners_unblocks_corner_adjacent_slide() -> None:
    """When two axis squares sit diagonally adjacent with `dx > dy >= 1`, `best_normal`
    locks the x-axis separating row and blocks an x-slide even though `dy >= 1` already
    separates them; `disjunctive_corners=True` allows switching to the y-axis separator."""
    one, zero = Fraction(1), Fraction(0)
    # Side 2.05 box: sq1 at (0.5, 0.55) and sq2 at (1.505, 1.55) sit diagonally adjacent
    # with dx = 1.005 > dy = 1.000, so `best_normal` picks the x-axis separator even though
    # dy >= 1 already separates them; sq3 at (1.55, 0.55) sits on the right wall.
    witness = _basis_witness(
        [
            (HALF, Fraction(55, 100), one, zero),
            (Fraction(1505, 1000), Fraction(155, 100), one, zero),
            (Fraction(155, 100), Fraction(55, 100), one, zero),
            (HALF, Fraction(155, 100), one, zero),
        ],
        side="41/20",
    )
    frame = slack.same.exact_frame(witness)
    g = slack.geometry(frame, [])
    # Verify best_normal picks x-axis on diagonal pair (sq1, sq2)
    normal, _reach, _gap = slack.best_normal(g, 0, 1)
    assert abs(normal[0]) == pytest.approx(1.0)
    view, report = slack.regularize(witness, slack.Settings(disjunctive_corners=True))
    assert view is not None
    assert report["settings"]["disjunctive_corners"] is True
    assert report["attempts"][-1]["placement"]["disjunctive_pairs"] >= 1
    assert report["attempts"][-1]["exact"]["verdicts"]["exact_verify"]["passed"]
    assert report["attempts"][-1]["exact"]["verdicts"]["independent"]["passed"]


def test_move_bound_scales_with_trust_and_settings_validate() -> None:
    """`move_bound_for` equals `MOVE_BOUND` at default trust and scales above it so a
    larger `--trust` is not silently capped at 0.5; unknown contact modes are refused."""
    assert slack.move_bound_for(slack.TRUST) == pytest.approx(slack.MOVE_BOUND)
    assert slack.move_bound_for(0.9) == pytest.approx(1.0)
    one, zero = Fraction(1), Fraction(0)
    # Single square at (0.98, 0.98) in a side-2 box: needs 0.48 move per axis (0.96 L1)
    # to seat in the (0.5, 0.5) corner.
    witness = _basis_witness([(Fraction(98, 100), Fraction(98, 100), one, zero)], side="2")
    v_default, _ = slack.regularize(witness, slack.Settings(trust=slack.TRUST))
    v_wide, rep_wide = slack.regularize(witness, slack.Settings(trust=0.9))
    assert v_default is not None
    assert v_wide is not None
    assert _centres(v_default) == [(Fraction(98, 100), Fraction(98, 100))]
    assert _centres(v_wide) == [(HALF, HALF)]
    assert rep_wide["settings"]["trust"] == 0.9
    with pytest.raises(slack.GridSlackError, match="unknown contact mode"):
        slack.Settings(contact_mode="invalid")
    with pytest.raises(slack.GridSlackError, match="time limit"):
        slack.Settings(time_limit=0.0)
    with pytest.raises(slack.GridSlackError, match="MIP relative gap"):
        slack.Settings(mip_rel_gap=-0.01)
    with pytest.raises(slack.GridSlackError, match="retry budget"):
        slack.Settings(retry_budget=0.0)


def test_milp_retry_budget_caps_retries_and_place_falls_back_to_lp(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """HiGHS retries share one wall-clock budget instead of multiplying `time_limit` by 5,
    a feasible incumbent at timeout (`x is not None`) is kept immediately, and an empty
    MILP timeout falls back cleanly to an LP-only placement."""
    from scipy.optimize import OptimizeResult  # noqa: PLC0415

    witness = scattered()
    frame = slack.same.exact_frame(witness)
    g = slack.geometry(frame, [])
    kept = slack.kept_contacts(witness, g).rows

    # 1. Shared retry budget stops after the first call exhausts `retry_budget`.
    calls: list[dict[str, Any]] = []
    clock = [0.0]

    def fake_clock() -> float:
        return clock[0]

    def slow_timeout(*_args: Any, **kwargs: Any) -> OptimizeResult:
        calls.append(dict(kwargs.get("options") or {}))
        clock[0] += 5.0
        return OptimizeResult(status=1, x=None, fun=None, message="Time limit reached.")

    monkeypatch.setattr(slack.time, "perf_counter", fake_clock)
    monkeypatch.setattr(slack, "milp", slow_timeout)
    settings = slack.Settings(time_limit=10.0, mip_rel_gap=1e-3, retry_budget=4.0)
    placed = slack.place(g, kept, settings)
    assert len(calls) == 1
    assert calls[0]["mip_rel_gap"] == pytest.approx(1e-3)
    assert calls[0]["time_limit"] == pytest.approx(4.0)
    assert placed.status == "placed"
    assert placed.detail["milp_fallback"] == "lp-only"
    assert placed.x is not None
    assert placed.y is not None

    # 2. A feasible incumbent at timeout (`status=1, x is not None`) is accepted without retry.
    incumbent_calls = 0
    real_milp = slack.milp

    def timeout_with_incumbent(*args: Any, **kwargs: Any) -> OptimizeResult:
        nonlocal incumbent_calls
        incumbent_calls += 1
        solved = real_milp(*args, **kwargs)
        return OptimizeResult(
            status=1,
            x=solved.x,
            fun=solved.fun,
            mip_dual_bound=getattr(solved, "mip_dual_bound", None),
            message="Time limit reached.",
        )

    monkeypatch.undo()
    monkeypatch.setattr(slack, "rational_bound", lambda _n: None)
    monkeypatch.setattr(slack, "milp", timeout_with_incumbent)
    view, report = slack.regularize(witness, settings)
    assert view is not None
    assert incumbent_calls >= 1
    assert report["settings"]["mip_rel_gap"] == pytest.approx(1e-3)
    assert report["settings"]["retry_budget"] == pytest.approx(4.0)
    _, default_report = slack.regularize(witness, slack.Settings())
    assert "mip_rel_gap" not in default_report["settings"]
    assert "retry_budget" not in default_report["settings"]


def test_feasible_keeps_sub_1e9_rotation_entries_without_false_infeasibility() -> None:
    """Two tightly packed squares rotated by ~9.99e-10 rad produce matrix coefficients just
    below HiGHS's default `1e-9` `small_matrix_value` cutoff; `feasible` must pass
    `small_matrix_value = 1e-12` so HiGHS does not drop them and report false infeasibility."""
    t = Fraction(49, 10**11)
    c, s = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
    assert 0 < float(s) < 1e-9
    # Place square 2 exactly tangent along square 1's rotated y-axis normal `(-s, c)`,
    # shifted along x by 1 so the dropped `s * dx` term creates a ~1e-9 phantom violation.
    x1, y1 = Fraction(6, 10), Fraction(6, 10)
    x2 = x1 + c - s
    y2 = y1 + s + c
    witness = _basis_witness([(x1, y1, c, s), (x2, y2, c, s)], side="3")
    frame = slack.same.exact_frame(witness)
    g = slack.geometry(frame, [], freeze=True)
    kept = slack.kept_contacts(witness, g).rows
    assert slack.feasible(g, kept, slack.TRUST) is True


def test_choose_snaps_bisects_large_near_axis_sets_with_fewer_lp_calls(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """When more than `SNAP_BISECT_THRESHOLD` near-axis squares are present and one
    cannot straighten, `choose_snaps` finds the feasible subset by ordered bisection in
    `O(log k)` LP calls rather than testing every square sequentially."""
    # 11 tiny-tilt squares (0.01 deg) in a wide row plus 1 square tilted 0.4 deg wedged
    # tight in a narrow corner slot where straightening violates containment.
    t_small = Fraction(1, 12000)
    cs, ss = (
        (1 - t_small * t_small) / (1 + t_small * t_small),
        2 * t_small / (1 + t_small * t_small),
    )
    t_big = Fraction(1, 300)
    cb, sb = (1 - t_big * t_big) / (1 + t_big * t_big), 2 * t_big / (1 + t_big * t_big)
    rows: list[tuple[Fraction, Fraction, Fraction, Fraction]] = [
        (Fraction(2 * k + 1, 2) + Fraction(1, 10), Fraction(6, 10), cs, ss) for k in range(11)
    ]
    # Add a 12th square tilted at ~0.38 deg sitting tightly against an anchored 45-ish tilted
    # barrier so turning only square 12 makes it infeasible when tilted squares are frozen.
    t_bar = Fraction(1, 3)
    cbar, sbar = (1 - t_bar * t_bar) / (1 + t_bar * t_bar), 2 * t_bar / (1 + t_bar * t_bar)
    # Place square 12 at (1/2 + 1/1000, 3) with a barrier square right beside it on x.
    y_hi = Fraction(3)
    x12 = (cb + sb) / 2
    gap_reach = slack.same.support((cb, sb), (cb, sb)) + slack.same.support(
        (cbar, sbar), (cb, sb)
    )
    # Put barrier directly along x so when square 12 rotates to (1, 0), its reach changes.
    rows.append((x12, y_hi, cb, sb))
    rows.append((x12 + gap_reach, y_hi, cbar, sbar))
    witness = _basis_witness(rows, side="15")
    frame = slack.same.exact_frame(witness)

    lp_calls = 0
    real_feasible = slack.feasible

    def counting_feasible(*args: Any, **kwargs: Any) -> bool:
        nonlocal lp_calls
        lp_calls += 1
        return real_feasible(*args, **kwargs)

    monkeypatch.setattr(slack, "feasible", counting_feasible)
    snapped, refused, _tilts = slack.choose_snaps(
        witness, frame, slack.Settings(near_axis_degrees=0.5), freeze=True
    )
    assert set(snapped) >= set(range(11))
    assert len(snapped) + len(refused) == 12
    assert lp_calls <= 10


def test_settle_variant_repairs_penetrated_anchored_rows_by_deferring_and_unanchoring() -> None:
    """When closing all tight rows simultaneously penetrates a separation row,
    `settle_variant` repairs it exactly: first by deferring anchored-touching rows to `left`
    (`defer-anchored`), and if an anchored square still pinches a straightened square by a
    tiny tolerance overlap, by un-anchoring the conflicting square (`unanchor-conflict`)."""
    one, zero = Fraction(1), Fraction(0)
    t = Fraction(1, 5)
    c, s = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
    ext = (c + s) / 2

    # --- Case 1: `defer-anchored` ---
    # Axis square 1 on left+bottom walls `(1/2, 1/2)` with two nearly-parallel anchored-
    # touching rows whose tiny positive gaps (`4e-9`, `6e-9`) satisfy all walls at `(1/2, 1/2)`
    # yet intersect ~`2e-6` away (`> BLOWUP`) when closed ahead of the walls. Deferring
    # anchored-touching rows to `left` settles cleanly at `(1/2, 1/2)` with 0 blowup.
    t1, t2 = Fraction(1, 2000), Fraction(1, 1000)
    c1, s1 = (1 - t1 * t1) / (1 + t1 * t1), 2 * t1 / (1 + t1 * t1)
    c2, s2 = (1 - t2 * t2) / (1 + t2 * t2), 2 * t2 / (1 + t2 * t2)
    witness_defer = _basis_witness(
        [
            (HALF, HALF, one, zero),
            (Fraction(3), Fraction(3), c1, s1),
            (Fraction(5), Fraction(3), c2, s2),
        ],
        side="8",
    )
    frame_d = slack.same.exact_frame(witness_defer)
    poses_d = slack.view_poses(frame_d, [])
    matched_d = slack.same.match_rotations(frame_d, poses_d, own=True)
    # Pair rows between sq1 (moved) and anchored sq2, sq3 + walls.
    tight_d = [
        slack.same.Row(
            "pair",
            {0: -c1, 1: -s1, 2: c1, 3: s1},
            c1 * (Fraction(3) - HALF) + s1 * (Fraction(3) - HALF) - Fraction(4, 10**9),
            1,
            {"squares": [1, 2]},
            (0, 0, 1),
        ),
        slack.same.Row(
            "pair",
            {0: -c2, 1: -s2, 4: c2, 5: s2},
            c2 * (Fraction(5) - HALF) + s2 * (Fraction(3) - HALF) - Fraction(6, 10**9),
            1,
            {"squares": [1, 3]},
            (0, 0, 2),
        ),
        slack.same.Row(
            "wall",
            {0: Fraction(1)},
            HALF,
            1,
            {"square": 1, "axis": "x", "wall": "low"},
            (1, 0, 0),
        ),
        slack.same.Row(
            "wall",
            {1: Fraction(1)},
            HALF,
            1,
            {"square": 1, "axis": "y", "wall": "low"},
            (1, 0, 1),
        ),
    ]
    variant_d = slack.settle_variant(
        "anchored-tilted",
        frame=frame_d,
        poses=poses_d,
        matched=matched_d,
        tight=tight_d,
        watched=[],
        changed={0},
    )
    assert variant_d.refusal is None
    assert variant_d.record.get("repair") == "defer-anchored"
    assert variant_d.centers[0] == (HALF, HALF)
    doc_d = slack.same.same_side_witness(
        witness_defer, frame_d, variant_d.centers, matched_d, view_id="W-defer-test"
    )
    verdicts_d = slack.same.verify_both(doc_d, variant_d.centers, matched_d, frame_d.side)
    assert verdicts_d["exact_verify"]["passed"]
    assert verdicts_d["independent"]["passed"]

    # --- Case 2: `unanchor-conflict` ---
    # Axis square 1 at x = 1/2 sits on the left wall; anchored tilted square 2 sits 1e-12
    # INSIDE the minimum horizontal reach (`HALF + HALF + ext - 1e-12`), simulating a tiny
    # LP-tolerance pinch (like n = 964's 6.02e-13 pinch). Un-anchoring square 2 shifts it
    # right by 1e-12 so both exact routes pass with zero overlap!
    pinch = Fraction(1, 10**12)
    x2_pinch = HALF + HALF + ext - pinch
    witness_pinch = _basis_witness(
        [(HALF, HALF, one, zero), (x2_pinch, HALF + Fraction(1, 5), c, s)], side="4"
    )
    frame_p = slack.same.exact_frame(witness_pinch)
    poses_p = slack.view_poses(frame_p, [])
    matched_p = slack.same.match_rotations(frame_p, poses_p, own=True)
    tight_p = slack.same.tight_rows(frame_p, poses_p, matched_p)
    variant_p = slack.settle_variant(
        "anchored-tilted",
        frame=frame_p,
        poses=poses_p,
        matched=matched_p,
        tight=tight_p,
        watched=[],
        changed={0},
    )
    assert variant_p.refusal is None
    assert variant_p.record.get("repair") == "unanchor-conflict"
    assert variant_p.record.get("unanchored") == 1
    doc_p = slack.same.same_side_witness(
        witness_pinch, frame_p, variant_p.centers, matched_p, view_id="W-unanchor-test"
    )
    verdicts_p = slack.same.verify_both(doc_p, variant_p.centers, matched_p, frame_p.side)
    assert verdicts_p["exact_verify"]["passed"]
    assert verdicts_p["independent"]["passed"]


def test_replace_flush_separation_margin_widens_only_non_flush_pairs() -> None:
    """`replace_flush(..., separation_margin=1e-8)` keeps chosen flush coincidences exact
    while pushing non-flush neighbours at least `1e-8` apart."""
    one, zero = Fraction(1), Fraction(0)
    # Three axis squares in a side-4 box: sq1 & sq2 chosen flush; sq3 sits near sq2.
    witness = _basis_witness(
        [
            (HALF, HALF, one, zero),
            (Fraction(15000001, 10000000), HALF, one, zero),
            (Fraction(25000001, 10000000), HALF, one, zero),
        ],
        side="4",
    )
    frame = slack.same.exact_frame(witness)
    g = slack.geometry(frame, [])
    flush_12 = [slack.Candidate("pair", 0, 1, (1.0, 0.0), (0.0, 1.0))]
    placed = slack.replace_flush(
        g, slack.Rows(), flush_12, slack.Settings(), separation_margin=1e-8
    )
    assert placed.status == "placed"
    assert placed.x is not None
    assert placed.y is not None
    assert float(placed.x[1] - placed.x[0]) == pytest.approx(1.0, abs=1e-9)
    assert float(placed.x[2] - placed.x[1]) >= 1.0 + 1e-8 - 1e-10


def test_high_precision_rational_checks_centres_and_rotations() -> None:
    """`high_precision_rational` triggers on large rotation or centre literals even when
    `side` itself fits under 256 bits, and `large_center_literals` anchors unchanged
    centres first to prevent elimination fill-in."""
    one, zero = Fraction(1), Fraction(0)
    small = slack.same.exact_frame(_basis_witness([(HALF, HALF, one, zero)], side="2"))
    assert not slack.high_precision_rational(small)
    assert not slack.large_center_literals(small)

    big_den = 2**260
    big_x = Fraction(big_den // 2 + 1, big_den)
    big_center = slack.same.exact_frame(_basis_witness([(big_x, HALF, one, zero)], side="2"))
    assert slack.high_precision_rational(big_center)
    assert slack.large_center_literals(big_center)

    # Small side and small centres, but a >200-bit Pythagorean rotation (like n=261).
    t = Fraction(1, 2**110 + 1)
    c = (1 - t * t) / (1 + t * t)
    s = 2 * t / (1 + t * t)
    big_rot = slack.same.exact_frame(
        _basis_witness([(HALF + Fraction(1, 10), HALF + Fraction(1, 10), c, s)], side="2")
    )
    assert slack.high_precision_rational(big_rot)
    assert not slack.large_center_literals(big_rot)


def test_per_square_contacts_respects_reference_floor() -> None:
    """When `reference` has higher per-square house counts than `source`, `place` with
    `per-square` enforces the maximum over both so neither witness nor current view drops."""
    one, zero = Fraction(1), Fraction(0)
    # `source` has square 1 floating at (0.6, 0.6) (0 wall contacts); `reference` has square 1
    # flush in the lower-left corner (0.5, 0.5) (2 wall contacts).
    source = _basis_witness([(Fraction(6, 10), Fraction(6, 10), one, zero)], side="2")
    reference = _basis_witness([(HALF, HALF, one, zero)], side="2")
    frame = slack.same.exact_frame(source)
    g = slack.geometry(frame, [])
    placement = slack.place(
        g,
        slack.Rows(),
        slack.Settings(contact_mode=slack.CONTACT_MODE_PER_SQUARE),
        source=source,
        reference=reference,
    )
    assert placement.status == "placed"
    assert placement.x is not None
    assert placement.y is not None
    assert float(placement.x[0]) == pytest.approx(0.5, abs=1e-9)
    assert float(placement.y[0]) == pytest.approx(0.5, abs=1e-9)


def test_contact_mode_none_and_escalate_wide_trust(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`--contact-mode none` solves unconstrained flush placements for review diagnostics, and
    `--escalate` automatically climbs to `WIDE_TRUST` when `TRUST = 0.45` leaves a free square
    short of its wall."""
    one, zero = Fraction(1), Fraction(0)
    # Single square at (0.98, 0.50) in side-2 box: needs 0.48 in x (> 0.45, < 0.65).
    witness = _basis_witness([(Fraction(98, 100), HALF, one, zero)], side="2")
    unconstrained, rep_none = slack.regularize(
        witness, slack.Settings(trust=0.65, contact_mode=slack.CONTACT_MODE_NONE)
    )
    assert unconstrained is not None
    assert rep_none["settings"]["contact_mode"] == slack.CONTACT_MODE_NONE
    assert _centres(unconstrained) == [(HALF, HALF)]

    # Test `run_one(..., escalate=True)` via monkeypatched witness file.
    witness_dir = tmp_path / "witnesses"
    witness_dir.mkdir()
    doc = slack.witness_document(witness)
    (witness_dir / "n-001.yaml").write_text(doc, encoding="utf-8")
    monkeypatch.setattr(slack, "KNOWN_BEST", witness_dir)
    monkeypatch.setattr(driver, "current_view", lambda _n: None)
    monkeypatch.setattr(
        driver,
        "case_facts",
        lambda _n: {"verified_upper_bound": "2", "exact_form": "2"},
    )
    run_dir = tmp_path / "run"
    report = slack.run_one(1, run_dir, slack.Settings(escalate=True))
    assert report["settings"]["escalate"] is True
    assert report["escalation"]["winner"] == "per-square-wide-trust"
    view = load_yaml(gzip.decompress((run_dir / "n-001/view.yaml.gz").read_bytes()).decode())[
        "witness"
    ]
    assert _centres(view) == [(HALF, HALF)]
    assert "residual_soft" not in slack.summary(report)
