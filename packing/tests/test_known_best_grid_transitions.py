"""Grid thresholds follow retained source facts rather than a count formula."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from sqpack.known_best import (
    GridTransition,
    PackingSegment,
    display_bound_value,
    grid_transitions,
)


def test_compact_bound_labels_round_in_the_safe_direction_and_keep_integers() -> None:
    from decimal import Decimal, localcontext  # noqa: PLC0415

    value = "5.12310562562"
    with localcontext() as context:
        context.prec = 3
        lower = display_bound_value(value, decimal_places=5)
        upper = display_bound_value(value, decimal_places=5, direction="upper")
        exact = display_bound_value(value, decimal_places=5, direction="exact")
    assert (lower, upper, exact) == ("5.12310", "5.12311", "5.12311")
    assert Decimal(lower) <= Decimal(value) <= Decimal(upper)
    assert display_bound_value("4.67963795966", decimal_places=2) == "4.67"
    for direction in ("lower", "upper", "exact"):
        assert display_bound_value("10.000000", decimal_places=5, direction=direction) == "10"
    for value, places in (("NaN", 5), ("Infinity", 5), ("1.23", -1)):
        with pytest.raises(ValueError, match="finite values and nonnegative"):
            display_bound_value(value, decimal_places=places)


def _entries() -> list[dict[str, Any]]:
    return [
        {
            "n": n,
            "reported_side": str(1 if n == 1 else 2 if n <= 4 else 3),
            "source": {"kind": "packet-derived-facts" if n == 5 else "exact-grid"},
        }
        for n in range(1, 10)
    ]


def test_grid_transitions_read_the_actual_source_and_validate_its_suffix() -> None:
    entries = _entries()
    assert grid_transitions(entries) == (
        GridTransition(1, 1),
        GridTransition(2, 2),
        GridTransition(3, 6),
    )
    transition = grid_transitions(entries)[-1]
    assert (transition.first_n, transition.last_n, transition.has_irregular_prefix) == (
        5,
        9,
        True,
    )
    assert not grid_transitions(entries)[1].has_irregular_prefix
    assert grid_transitions([]) == ()
    entries[6]["source"]["kind"] = "packet-derived-facts"
    with pytest.raises(ValueError, match="non-grid n=7 follows first grid n=6"):
        grid_transitions(entries)


def test_grid_transitions_refuse_missing_partial_or_inconsistent_facts() -> None:
    with pytest.raises(ValueError, match="contiguous"):
        grid_transitions(_entries()[1:])
    with pytest.raises(ValueError, match="complete"):
        grid_transitions(_entries()[:-1])
    entries = _entries()
    entries[-1]["reported_side"] = "2.999"
    with pytest.raises(ValueError, match="reported side"):
        grid_transitions(entries)
    with pytest.raises(ValueError, match="inside"):
        GridTransition(3, 10)


def test_retained_thresholds_include_the_noninteger_n211_before_the_grid_suffix() -> None:
    manifest = Path(__file__).resolve().parents[1] / "atlas/known-best/manifest.json"
    entries = json.loads(manifest.read_text())["atlas"]["entries"]
    found = grid_transitions(entries)
    # The last threshold is 309 since the house adoption of 11 October 2026 (think-fvz4):
    # T-141's tilted n = 308 replaced the grid there, as de Winter's n = 211 did at 211.
    # Row 14's is 184 since the adoption of 19 October 2026 (think-jh4w): Evan Daniel's
    # tilted n = 183 (T-220) replaced the 14 x 14 grid there. Row 13's is 158 since lane
    # L104's adoption of 11 November 2026 (think-bcfs): Joost de Winter's tilted n = 157
    # (T-293) replaced the 13 x 13 grid there. Row 10's is 91 since lane L170's adoption of
    # 15 November 2026 (think-i8y9): jazivxt's tilted n = 90 (T-303) replaced the 10 x 10
    # grid there. Row 9's is 73 since the adoption of 27 December 2026 (think-307l): Ender
    # Bailey's tilted n = 72 (T-532) replaced the 9 x 9 grid there.
    assert [item.first_grid_n for item in found] == [
        1,
        2,
        6,
        12,
        20,
        30,
        42,
        56,
        73,
        91,
        111,
        133,
        158,
        184,
        212,
        242,
        274,
        309,
    ]
    assert entries[71]["source"]["kind"] == "packet-derived-facts"
    assert found[8] == GridTransition(9, 73)
    assert entries[89]["source"]["kind"] == "packet-derived-facts"
    assert found[9] == GridTransition(10, 91)
    assert entries[156]["source"]["kind"] == "packet-derived-facts"
    assert found[12] == GridTransition(13, 158)
    assert entries[182]["source"]["kind"] == "packet-derived-facts"
    assert found[13] == GridTransition(14, 184)
    assert entries[210]["source"]["kind"] == "packet-derived-facts"
    assert found[14] == GridTransition(15, 212)
    assert entries[307]["source"]["kind"] == "packet-derived-facts"
    assert found[17] == GridTransition(18, 309)


def test_grid_transitions_expose_explicit_complete_segments_including_empty_prefixes() -> None:
    rows = grid_transitions(_entries())
    assert rows[0].non_grid == PackingSegment(1, 1)
    assert rows[0].non_grid.empty
    assert rows[0].grid == PackingSegment(1, 2)
    assert rows[2].non_grid == PackingSegment(5, 6)
    assert rows[2].grid == PackingSegment(6, 10)
    for row in rows:
        assert [*row.non_grid.numbers, *row.grid.numbers] == list(
            range(row.first_n, row.last_n + 1)
        )
        assert row.non_grid.count + row.grid.count == 2 * row.row - 1
    with pytest.raises(ValueError, match="ordered positive"):
        PackingSegment(6, 5)
