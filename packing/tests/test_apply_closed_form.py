"""The closed form's reported lanes are what `devtools.apply_closed_form` writes."""

from __future__ import annotations

import dataclasses
from decimal import Decimal, localcontext
from fractions import Fraction
from pathlib import Path

import pytest

from devtools import apply_closed_form as tool
from sqpack.yamlio import safe_load


def _case(n: int) -> dict:
    text = (tool.FRONTIER / f"n-{n:03d}.md").read_text(encoding="utf-8")
    return safe_load(text.split("---\n")[1])["packing"]


def test_every_record_is_written() -> None:
    assert tool.stale() == []


def test_the_lanes_it_raises_and_the_ones_it_leaves() -> None:
    raised = {plan.n for plan in tool.plans()}
    # 2026-11-14: Khalili and Gharabaghi's reported s(k^2 - 5) = k (T-298) holds a
    # stronger reported lane at n = 116, 139, 164, 191, 220, 251, 284 and 319.
    # 2026-11-18: de Winter's reported s(109) >= s(108) >= 10.6300379408297... (T-327)
    # of #1018 holds a stronger reported lane at 109.
    # 2026-12-07: de Winter's replayed #1134 cut-and-insert bounds (T-362) hold stronger
    # reported and verified lanes at 132 and 133; Jiahao He's derived lower bounds
    # (#1116, T-365) hold a stronger reported and verified lane at 110 (while 111, 112
    # and 126 keep T-180 on the reported lane above T-365's verified floor); de Winter's
    # replayed #1060 non-T-180 lower bounds (T-375) lift 44 counts cleanly above T-180
    # (104-107, 111-115, 128-131, 134-138, 160-163, 187-190, 216-219, 247-250, 279-283,
    # 314-318), bringing the remaining T-180 closed-form lanes from 141 to 97.
    # 2026-12-10: de Winter's reported #1060 V0-conditional bounds (T-388) lift the 60
    # T-180-dependent family_cut counts (152-159, 179-186, 207-215, 235-240, 242-246,
    # 267-272, 274-278, 301-313) above T-180 on the reported lane, bringing the remaining
    # T-180 closed-form lanes from 97 to 37.
    # 2026-12-13: Karakuş's half-integer family (#1228, T-395) lifts six more counts
    # (127, 151, 177, 178, 205, 206) above T-180 on both lanes, bringing the remaining
    # T-180 closed-form lanes from 37 to 31.
    # 2026-12-15: de Winter's issue-1246 lower-bound suite (T-403) lifts all 31 remaining
    # T-180 counts above T-180 on both lanes, leaving zero active T-180 lanes in 1..324.
    assert len(raised) == 0
    t375_lifted = {
        *range(104, 108),
        *range(111, 116),
        *range(128, 132),
        *range(134, 139),
        *range(160, 164),
        *range(187, 191),
        *range(216, 220),
        *range(247, 251),
        *range(279, 284),
        *range(314, 319),
    }
    t388_lifted = {
        *range(152, 160),
        *range(179, 187),
        *range(207, 216),
        *range(235, 241),
        *range(242, 247),
        *range(267, 273),
        *range(274, 279),
        *range(301, 314),
    }
    t395_lifted = {127, 151, 177, 178, 205, 206}
    assert not t375_lifted & raised
    assert not t395_lifted & raised
    assert not t388_lifted & raised
    assert not {110, 116, 132, 133, 139, 164, 191, 220, 251, 284, 319} & raised
    # The later fine-net adoption now holds a stronger lane at 108.
    assert 108 not in raised
    assert 109 not in raised
    assert 110 not in raised
    # A registered report pending adoption is stronger at 125 (T-144) and 148 (T-179).
    assert 125 not in raised
    assert 148 not in raised
    # The underlying evaluation still covers the historical T-180 targets such as 126 and 149.
    evaluated = {plan.n for plan in tool._evaluated_plans()}  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    assert {126, 149} <= evaluated


@pytest.mark.parametrize("delta", [Decimal(0), Decimal("0.01")])
def test_planning_leaves_a_current_reported_lane_at_least_as_strong(
    tmp_path: Path, delta: Decimal
) -> None:
    plan = _plan()
    with localcontext() as context:
        context.prec = 80
        text = _record(held=str(plan.a30 + delta))
    (tmp_path / "n-149.md").write_text(text)
    assert tool.plans(tmp_path) == []
    assert tool.stale(tmp_path) == []


def test_planning_still_refuses_a_divergent_weaker_lane(tmp_path: Path) -> None:
    (tmp_path / "n-149.md").write_text(_record(held="12.2250"))
    assert [plan.n for plan in tool.plans(tmp_path)] == [149]
    with pytest.raises(ValueError, match="not the"):
        tool.stale(tmp_path)


def test_historical_replay_keeps_a_later_stronger_lane() -> None:
    text = (tool.FRONTIER / "n-108.md").read_text()
    assert tool.replay(108, text) == text


def test_a_raised_lane_rounds_down_and_cites_the_report() -> None:
    plan = _plan(149)
    field = tool.reported_field(plan)
    assert field["evidence"] == [tool.REPORT]
    assert field["source_key"] == tool.SOURCE_KEY
    value, exact = Decimal(field["value"]), Fraction(field["exact_form"])
    assert Fraction(value) <= exact <= Fraction(plan.a30)
    assert exact > Fraction(plan.a30) - Fraction(1, 10**30)


def test_a_stronger_pending_report_keeps_its_count() -> None:
    assert _case(125)["reported_lower_bound"]["source_key"] != tool.SOURCE_KEY
    assert _case(148)["reported_lower_bound"]["source_key"] != tool.SOURCE_KEY
    assert tool.stronger(148, Decimal("12.2277")) == "T-179"
    assert tool.stronger(149, Decimal("12.2804")) is None


#: A record the tool has not written, at 149: its reported bound, its verified upper
#: bound, one evidence id and one resource, and a body paragraph.
SYNTHETIC = """---
packing:
  n: 149
  source_reviewed: '2026-10-01'
  reported_lower_bound:
    value: '{held}'
    kind: nagamochi
  verified_upper_bound:
    value: '{upper}'
    exact_form: '{upper}'
  evidence:
  - E-nagamochi-lower
  resources:
  - key: '[Nagamochi 2005]'
    role: lower-bound-proof
---
# `s(149)` — open

A paragraph the case already has.
"""


def _plan(n: int = 149) -> tool.Plan:
    return next(
        plan
        for plan in tool._evaluated_plans()  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
        if plan.n == n
    )


def _record(held: str | None = None, upper: str = "12.71") -> str:
    return SYNTHETIC.format(held=held or _plan().held["value"], upper=upper)


def test_a_record_is_written_once_and_a_second_run_changes_nothing() -> None:
    plan = _plan()
    once = tool.apply_text(plan, _record())
    assert tool.apply_text(plan, once) == once
    packing = safe_load(once.split("---\n")[1])["packing"]
    assert packing["reported_lower_bound"]["source_key"] == tool.SOURCE_KEY
    assert packing["evidence"] == ["E-nagamochi-lower", tool.REPORT]
    assert [item["key"] for item in packing["resources"]] == [
        "[Nagamochi 2005]",
        tool.SOURCE_KEY,
    ]
    assert packing["source_reviewed"] == tool.INTAKE
    assert once.split("\n\n")[1].startswith(tool.OPENING)


def test_a_record_whose_reported_bound_has_moved_is_refused() -> None:
    with pytest.raises(ValueError, match="not the"):
        tool.apply_text(_plan(), _record(held="12.2250"))


def test_no_lane_is_raised_where_a_n_is_not_above_the_bound() -> None:
    plan = _plan()
    assert tool.raises(plan.a30, plan.held)
    assert not tool.raises(plan.a30, {"value": str(plan.a30)})
    above = dataclasses.replace(plan, held={**plan.held, "value": "12.29"})
    with pytest.raises(ValueError, match="not above"):
        tool.apply_text(above, _record(held="12.29"))


def test_a_record_whose_verified_upper_bound_is_not_above_a_n_is_refused() -> None:
    with pytest.raises(ValueError, match="verified upper bound"):
        tool.apply_text(_plan(), _record(upper="12.28"))


def test_a_proved_count_is_left_to_its_generator() -> None:
    """At the 33 counts m^2 - j the closed form meets the proved value; the records stay
    as the generator drafts them, and T-064, T-084 and T-086 name the route."""
    packing = _case(63)
    assert packing["reported_lower_bound"]["source_key"] != tool.SOURCE_KEY
    assert tool.REPORT not in packing["evidence"]


def test_the_generator_redrafts_a_raised_record_as_held_and_a_fresh_one_without_it() -> None:
    """`generate_frontier_case` replays the closed form where a record carries it, so a
    check or a refresh keeps the raised lane (review C2 of #602); a fresh draft, which
    knows nothing of it, leaves the lane to this tool."""
    from devtools import generate_frontier_case as generator  # noqa: PLC0415

    n = 173
    availability = generator.load_availability()
    catalogue = generator.load_drafting_catalogue([n], availability)
    on = "2026-09-30"
    fresh = generator.generate_record(
        n, availability=availability, catalogue=catalogue, review_date=on, retrieved_date=on
    )
    # Since 15 December 2026, T-403 (#1246) superseded T-180 on live n = 173, so construct
    # the T-180-raised record from the fresh draft to keep testing the redraft invariant.
    held = tool.apply_text(_plan(n), fresh)
    assert tool.carried(held)
    redrafted = generator.redraft(
        n,
        held,
        availability=availability,
        catalogue=catalogue,
        review_date=on,
        retrieved_date=on,
    )
    assert tool.carried(redrafted)
    assert redrafted.count(tool.OPENING) == 1
    assert not tool.carried(generator.adopt_upper_bound_packet(n, fresh))
