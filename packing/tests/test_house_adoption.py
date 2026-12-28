# ruff: noqa: RUF001 -- these tests read case prose, whose typography uses curly apostrophes.
"""The house adoption of 11 October 2026 and its later passes: derivation, drawing custody,
the case records, the coverage register and each pass's prior state."""

from __future__ import annotations

import dataclasses
import gzip
import hashlib
import json
import re
from datetime import date
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from typing import Any, cast

import pytest
import yaml

from devtools import adopt_houses as adopt
from devtools import apply_closed_form as closed_form
from devtools import default_drawings as defaults
from devtools import exact_sides
from devtools import run_negative_controls as controls
from devtools import select_houses as select
from devtools import upper_bound_houses as houses
from sqpack.field import FieldPreconditionError
from sqpack.yamlio import safe_load


@pytest.fixture(scope="module")
def selections() -> dict[int, select.Selection]:
    return select.select()


@pytest.fixture(scope="module")
def prior() -> dict[int, str]:
    """Each moved record as it stood before the adoption first moved it."""
    return adopt.read_history()


@pytest.fixture(scope="module")
def latest() -> dict[int, str]:
    """Each adopted record as it stood before the pass that last moved it."""
    return adopt.before_last_pass()


@pytest.fixture(scope="module")
def recorded() -> dict[int, select.Selection]:
    """The selection each record was written under (`adopt_houses.recorded_days`)."""
    return select.select(recorded=adopt.recorded_days())


@pytest.fixture(scope="module")
def replayed() -> list[adopt.Move]:
    """Each count's last pass planned again from the record as that pass read it, under the
    rule that pass ran under, so it plans the house it adopted."""
    return adopt.replay_plan()


def test_every_smaller_validated_packing_is_the_house_or_staged(
    selections: dict[int, select.Selection],
) -> None:
    """The house rule: wherever a validated packing is below its case, the count is staged
    for the bead that adopts it, and nowhere else does the derivation move anything; a
    staged count the selection no longer moves fails (`select_houses.check`)."""
    moving = {n: s.house.result for n, s in selections.items() if s.house is not None}
    assert moving == {n: pending.house for n, pending in select.PENDING_ADOPTION.items()}
    assert select.check(selections) == []
    assert all(
        not selection.held and not selection.algebraic for selection in selections.values()
    )


def test_n183_original_certificate_is_read_exactly_and_adopted_with_its_runs(
    latest: dict[int, str],
) -> None:
    """The adoption of 19 October 2026 (think-jh4w) moved 183 from the trivial grid to
    Evan Daniel's original certificate (T-220), took it off the staging list, and ran
    both strong generators on its witness in the same pull request, deferring nothing."""
    entry = next(row for row in select.load_results() if row["id"] == "T-220")
    unread: list[str] = []
    selected = select.select([entry], select.load_evidence(), unread=unread)
    assert unread == []
    assert set(selected) == {183}
    selection = selected[183]
    side = Fraction(13999580178736252502081470897571, 10**30)
    assert selection.house is None
    assert selection.case.verified == side < 14
    assert [c.result for c in selection.candidates] == ["T-220"]
    assert houses.ADOPTED[183] == "T-220"
    assert houses.adopted_on(183) == "2026-10-19"
    assert houses.side(183) == side
    assert 183 not in select.PENDING_ADOPTION
    assert 183 not in defaults.PENDING_ALLOWED
    assert adopt.plan(selected) == []
    # The record the adoption read is the grid's, and replaying the writer from it
    # plans exactly this house.
    before = _front(latest[183])
    assert before["reported_upper_bound"]["exact_form"] == "14"
    assert before["verified_upper_bound"]["exact_form"] == "14"
    replayed = select.select(
        [entry],
        select.load_evidence(),
        cases={183: select.parse_case(183, latest[183])},
        recorded={183: "2026-10-19"},
    )
    house = replayed[183].house
    assert house is not None
    assert house.result == "T-220"
    assert house.side == side
    assert house.report_evidence == ("E-evand-680-n183-report",)
    assert house.confirming_evidence == ("E-evand-680-n183-primary-exact-feasibility",)
    # The credit stays Evan Daniel's, after Francisco Couzo's n = 182 packing.
    packing = _front(select.case_path(183).read_text(encoding="utf-8"))
    assert packing["reported_upper_bound"]["found_by"] == ["Evan Daniel"]
    assert packing["reported_upper_bound"]["improved_by"] == []
    assert packing["conjectured_optimum"] is None


def test_every_adopted_case_holds_the_house_its_record_was_written_for(
    selections: dict[int, select.Selection], recorded: dict[int, select.Selection]
) -> None:
    """Every adopted count holds the house its last pass derived; where the house rule
    moves it since, the move is staged, and the record keeps that pass's house, the
    smallest candidate the rule of 15 October left in, until its adoption."""
    for n, result in houses.ADOPTED.items():
        selection = recorded[n]
        best = next(
            c
            for c in selection.candidates
            if houses.adopted_on(n) >= select.RULE_PASSES_FROM or c.result not in select.LIFTED
        )
        assert best.result == result
        assert selection.case.verified == best.side == houses.side(n)
        assert all(c.side < best.side for c in selection.held)
        if n not in select.PENDING_ADOPTION:
            assert selections[n].candidates[0].result == result


#: The counts where a held certificate (T-174's) was the smallest and the next candidate
#: took the house on 15 October 2026, once a hold skipped only the held entry (reviews A
#: and B of PR 614), each with the house it moved from. The pass of 16 October 2026 moved
#: seven of the ten again (`MOVED_AGAIN`), to certificates below T-174's.
NEXT_CANDIDATES = {
    105: ("T-170", "T-130"),
    261: ("T-169", "T-150"),
    272: ("T-171", "T-151"),
}
#: The next candidates a later pass moved after T-174 took them on 17 October 2026: the
#: adoption of 23 October 2026 took 105 to Mykhailo Polkovskyi's re-solve of T-174's
#: packing (T-229, issue 719), 5.18e-12 below it, the pass of 18 November 2026 took
#: 272 to Mykhailo Polkovskyi's issue-1009 certificate (T-322), a new arrangement 8.53e-5
#: below it, and the pass of 7 December 2026 took 261 to Evan Daniel's issue-1135
#: certificate (T-351), a new arrangement 7.75e-3 below it, and took 105 and 272 to
#: Joost de Winter's issue-1063 rational enclosures (T-369).
NEXT_MOVED_LATER = {
    105: ("T-369", "2026-12-07"),
    261: ("T-400", "2026-12-14"),
    272: ("T-369", "2026-12-07"),
}

#: The counts of the 15 October next candidates that the 16 October review's adoption
#: moved again, each with its house since then and the next candidate it replaced: T-186
#: (Mykhailo Polkovskyi) and T-187 (Evan Daniel) are below T-174 there, so the hold no
#: longer decides them.
MOVED_AGAIN = {
    129: ("T-186", "T-162"),
    146: ("T-187", "T-168"),
    176: ("T-186", "T-165"),
}
#: The counts of the seven that a later pass moved once more: the adoption of 19 October
#: 2026 took 271 from T-186 to Evan Daniel's issue-664 certificate (T-219), and that of 20
#: October 2026 took 204 from T-186 to Francisco Couzo's issue-678 certificate (T-223),
#: which that of 22 October 2026 moved to Evan Daniel's view of its packing (T-225), that
#: of 23 October 2026 to Mykhailo Polkovskyi's re-solve of #678's packing (T-229), and that
#: of 24 October 2026 to the release's lower 204 file, the same packing at its solved side
#: (T-231), that of 31 October 2026 to Evan Daniel's issue-845 certificate (T-257),
#: that of 4 November 2026 to Doğa Özden's further arrangement of it (T-264), and that of
#: 5 November 2026 to Evan Daniel's issue-914 certificate (T-268), and the pass of 16
#: November 2026 to JoeGun's issue-1001 certificate (T-306); the pass of 23 October
#: took 303 from T-186 to Evan Daniel's issue-728 certificate (T-230), which that of 24
#: October 2026 moved to Amund Kristiansen's issue-755 certificate (T-239), that of 25
#: October 2026 to Francisco Couzo's issue-763 certificate (T-240), that of 5 November
#: 2026 to Evan Daniel's issue-914 certificate (T-272) and that of 9 November 2026 to Doğa
#: Özden's further arrangement of it (T-278). The adoption of 11 November 2026 took 156 from
#: T-186 to Doğa Özden's issue-943 certificate (T-287), a new arrangement, and the pass of 18
#: November 2026 to Mykhailo Polkovskyi's re-solve of it (T-315).
MOVED_LATER = {
    271: ("T-432", "2026-12-19"),
    204: ("T-370", "2026-12-07"),
    303: ("T-401", "2026-12-14"),
    156: ("T-369", "2026-12-07"),
}

#: The counts a pass staged for its next pull request, with the result each moved to and
#: the day it moved: the pass of 25 October 2026 validated Evan Daniel's 268 (T-242) below
#: T-240's, which the same pass adopted there, and one day's archive holds one prior state a
#: count, so 268 was staged under think-3anz and moved on 26 October 2026. For the same
#: reason the adoption of issue 914 moved 260, which T-265 took on 5 November 2026, on to
#: T-269 the next day, 6 November 2026, in the same pull request (think-lrj4).
ADOPTED_NEXT_DAY = {268: ("T-242", "2026-10-26"), 260: ("T-269", "2026-11-06")}
#: The counts of `ADOPTED_NEXT_DAY` a later pass moved again, with the result and the day:
#: the adoption of 5 November 2026 took 268 to Evan Daniel's issue-914 certificate (T-270),
#: and that of 9 November 2026 to Doğa Özden's further arrangement of it (T-276), and that of
#: 11 November 2026 to his issue-945 certificate, a new arrangement (T-289), and the pass of
#: 18 November 2026 to Mykhailo Polkovskyi's further arrangement of it (T-320), and that of
#: 20 November 2026 to Joost de Winter's issue-1021 certificate, a new arrangement (T-331);
#: the pass of 18 November took 260 from T-269 to his further arrangement of that packing
#: (T-318).
MOVED_AFTER_NEXT_DAY = {268: ("T-331", "2026-11-20"), 260: ("T-369", "2026-12-07")}

#: Issue 639's exact algebraic sides (T-193), the smallest at all sixteen of its counts
#: since its stage 4 exit (#658), each staged for the writer: below T-174's held sides at
#: twelve, which think-3mry held before, and below the T-186 houses #657 adopted at four.
T193_COUNTS = (88, 102, 123, 126, 175, 199, 204, 232, 258, 259, 266, 267, 292, 295, 301, 302)
T193_BELOW_T186 = (175, 204, 232, 302)
#: The staged counts a smaller validated packing took off T-193's staged adoption, with
#: the result that took each: the adoption of 20 October 2026 took 204 to Francisco Couzo's
#: issue 678 (T-223), 2.04e-5 below T-193's side there, that of 22 October 2026 to Evan
#: Daniel's view of that packing (T-225), 1.39e-9 lower still, that of 23 October 2026 to
#: Mykhailo Polkovskyi's re-solve of #678's packing (T-229), 1.01e-8 lower again, and that
#: of 24 October 2026 to the release's lower 204 file (T-231), 1.48e-11 below T-229, and
#: that of 31 October 2026 to Evan Daniel's issue-845 certificate (T-257), that of 4
#: November 2026 to Doğa Özden's further arrangement of it (T-264), and that of 5 November
#: 2026 to Evan Daniel's issue-914 certificate (T-268), and that of 16 November 2026 to
#: JoeGun's issue-1001 certificate (T-306). The pass of 31 October took 232 to Francisco
#: Couzo's issue-844 certificate (T-256), below T-193's side there, which that of 9
#: November 2026 moved to Doğa Özden's further arrangement of it (T-275), and that of 16
#: November 2026 to JoeGun's issue-1001 certificate (T-307), and that of
#: 5 November 2026 took 175 to Evan Daniel's issue-914 certificate (T-267), below T-193's
#: side there, and the last pass of 9 November 2026 took 199 to Doğa Özden's issue-938
#: certificate (T-284), T-282's packing with one L step, 2.88e-3 below T-193's side there.
#: The pass of 18 November 2026 took 292, one of the nine waiting for think-8ido's
#: correction, to Mykhailo Polkovskyi's issue-1009 certificate (T-323), 1.36e-3 below
#: T-146 and below T-193's side there, and the pass of 21 November took 199 on to Joost de
#: Winter's re-solve of T-284's core (T-285), a new result under option D (think-b0w5).
#: The 22 November pass adopted de Winter's rational certificate as T-340 at 232.
OVERTAKEN = {175: "T-267", 199: "T-399", 204: "T-370", 232: "T-431", 292: "T-407"}
#: The algebraic houses the pass of 23 October 2026 adopted once the writer wrote an
#: algebraic side (think-ot5c): PR #574's at 70, 153 and 207 (T-174), and issue 639's exact
#: forms at the six counts whose forms the packet retains and that owe no correction
#: (T-193). T-193's other eight wait for think-8ido, and 267 for its pinned-only form.
#: The pass of 18 November 2026 moved 295 to Mykhailo Polkovskyi's issue-1009 certificate
#: (T-324), a rational side below T-193's (`ALGEBRAIC_MOVED`).
ALGEBRAIC_ADOPTED = {
    70: "T-174", 153: "T-174", 207: "T-174",
    102: "T-193", 123: "T-193", 258: "T-193", 302: "T-193",
}  # fmt: skip
CURRENT_ALGEBRAIC_ADOPTED = {**ALGEBRAIC_ADOPTED, 179: "T-339", 295: "T-574"}
#: The algebraic houses a later pass moved to a rational one, with the house and the day:
#: 295's T-193, 22(1 + sqrt 2)/3, adopted on 23 October 2026, which the pass of 18 November
#: 2026 replaced with T-324, 6.12e-3 below it, then T-370 on 7 December 2026, and then
#: T-574 on 28 December 2026 (exact Q(sqrt 2), (17 + 13 sqrt 2)/2). T-193's derived
#: number-field fact stays in the packet (`upper_bound_houses.FIELD_COUNTS`), so the
#: earlier pass still replays. T-193's n259 form likewise remains as history after T-337
#: took the house.
ALGEBRAIC_MOVED = {259: ("T-337", "2026-11-21"), 295: ("T-574", "2026-12-28")}


def test_the_records_of_the_lifted_hold_keep_their_next_candidates_until_adopted(
    selections: dict[int, select.Selection],
) -> None:
    """Where T-174 is smallest, the 15 October pass adopted the next confirmed, reviewed
    candidate while the owner held T-174. The 17 October archive keeps those records,
    and that pass adopted T-174 at all three counts."""
    previous = adopt.read_pass("2026-10-17")
    cases = {
        n: select.parse_case(n, previous[n]) if n in previous else selection.case
        for n, selection in selections.items()
    }
    recorded = select.select(cases=cases, recorded=dict.fromkeys(cases, "2026-10-15"))
    for n, (result, before) in NEXT_CANDIDATES.items():
        assert (houses.ADOPTED[n], houses.adopted_on(n)) == NEXT_MOVED_LATER.get(
            n, ("T-174", "2026-10-17")
        )
        assert n in houses.LATER_PASSES["2026-10-17"]
        # A later house below T-174's side leaves the hold deciding nothing there.
        assert [c.result for c in recorded[n].held] == (
            [] if n in NEXT_MOVED_LATER else ["T-174"]
        )
        assert selections[n].house is None
        assert n not in select.PENDING_ADOPTION
        packing = _front(previous[n])
        assert adopt._holder(packing).endswith(f"({result})")  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
        assert Fraction(packing["verified_upper_bound"]["exact_form"]) > houses.side(n)
        if before is not None:
            earlier = _front(adopt.read_pass("2026-10-15")[n])
            assert adopt._holder(earlier).endswith(f"({before})")  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
    held_counts = {n for n, s in recorded.items() if s.held}
    assert set(NEXT_CANDIDATES) - set(NEXT_MOVED_LATER) < held_counts
    # 50 until the adoption of 19 October 2026 moved 155 and 236 to Evan Daniel's
    # certificates (T-197, T-218), below T-174's, so the hold decides neither; 47 since
    # the adoption of 20 October 2026 moved 308 to his issue-689 certificate (T-221), and
    # 46 since the adoption of 21 October 2026 moved 270 to his issue-703 one (T-224), and
    # 45 since the adoption of 23 October 2026 moved 105 to issue 719's re-solve (T-229);
    # 40 since the same pass moved 102, 123, 258, 259 and 295 to issue 639's exact forms
    # (T-193), below T-174's sides there, once the writer wrote an algebraic side; 39
    # since the adoption of 25 October 2026 moved 268 to Francisco Couzo's issue-763
    # certificate (T-240), below T-174's side there; 38 since the same pass moved 182 to
    # Evan Daniel's issue-806 certificate (T-243), below T-174's side there. The adoption of
    # 26 October 2026 moved 268 on to his descent of Vladislav Lavrentev's packing (T-242).
    # 35 since the adoption of 31 October 2026 moved 130 to T-259, 172 to T-257 and 307 to
    # T-256, below T-174's sides there. The adoption of 9 November 2026 moved 268 and 307
    # on to Doğa Özden's further arrangements (T-276, T-279), and its later pass 172 and
    # 270 (T-282, T-283). 34 since its last pass moved 199, staged for T-193, to Özden's
    # issue-938 certificate (T-284), below T-174's and T-193's sides there. 32 since the
    # adoption of 11 November 2026 moved 180 and 269 to his issue-944 and issue-947
    # certificates (T-288, T-290), below T-174's sides there. 31 since the same day's lane
    # L100 moved 179 to his issue-954 certificate (T-291), below T-174's side there. 30
    # since lane L104 moved 132 to Joost de Winter's issue-958 certificate (T-292). Lane
    # L107 moved 179 on to his issue-959 certificate (T-294), which leaves the count. Lane
    # L120 of 12 November moved 269 on from T-290 to Özden's issue-962 certificate (T-296),
    # and lane L132 on to his issue-967 certificate (T-297) in the pass of 13 November. 29
    # since lane L154 moved 297 to Joost de Winter's issue-977 certificate (T-299) in the
    # pass of 14 November. 28 since lane L160 moved 228 to Doğa Özden's issue-983
    # certificate (T-300) in the same pass, and lane L164 on to Roberto Ono's issue-984
    # certificate (T-301) in the pass of 15 November. 26 since lane L187 moved 127 and 305 to
    # JoeGun's issue-1001 certificates (T-305, T-309) in the pass of 16 November, below
    # T-174's sides there. 23 since the pass of 18 November moved 210 and 272 to Mykhailo
    # Polkovskyi's issue-1009 certificates (T-317, T-322), below T-174's sides there, and
    # 292, staged for T-193, to his T-323 (`OVERTAKEN`). The pass of 21 November moved 172
    # on from T-282 to Joost de Winter's re-solve of it (T-286), which leaves the count
    # unchanged, as does lane i1038's move of 228 to Doğa Özden's issue-1038 certificate
    # (T-334) in the same pass. 19 since the pass of 7 December 2026 moved 209, 240, 261 and
    # 273 to Evan Daniel's issue-1135 certificates (T-347, T-350, T-351, T-353), below
    # T-174's sides there.
    # 17 since the pass of 15 December 2026 moved 206 and 306 to Evan Daniel's issue-1243
    # certificates (T-405, T-408), below T-174's sides there. 16 since the pass of 23
    # December 2026 moved 110 to Joost de Winter's issue-1372 certificate (T-460).
    assert len(held_counts) == 16
    previous_t174 = {n for n in previous if houses.ADOPTED[n] == "T-174"}
    # T-193's adopted counts below T-174's held sides left the hold with their adoption.
    t193 = {n for n, house in ALGEBRAIC_ADOPTED.items() if house == "T-193"}
    # 268, which T-240 took from the hold, was staged again and adopted for T-242
    # (`ADOPTED_NEXT_DAY`), so it is on neither side. A staged count a smaller house took
    # (`OVERTAKEN`) leaves the hold too.
    # T-335's n109 intake is outside the historical lifted-hold adoption cohort.
    assert 109 not in previous
    assert 109 not in held_counts
    # T-336 replaces T-309 after n305 left the hold; the historic cohort stays.
    assert 305 in previous
    assert 305 not in held_counts
    assert (houses.ADOPTED[305], houses.adopted_on(305)) == ("T-342", "2026-11-23")
    # The archived 17 October case still holds T-174 at 263; T-344 superseded it
    # only on 22 November, after the historical hold was lifted.
    assert 263 in held_counts
    assert houses.ADOPTED[263] == "T-344"
    assert held_counts | {70, 153, 207} | set(T193_BELOW_T186) | t193 | set(OVERTAKEN) == (
        (set(select.PENDING_ADOPTION) - {72, 106, 127, 152, 177, 308})
        | previous_t174
        | set(OVERTAKEN)
        | set(ALGEBRAIC_ADOPTED)
        | {263}
    )
    assert {n: houses.ADOPTED[n] for n in OVERTAKEN} == OVERTAKEN
    assert {n: houses.ADOPTED[n] for n in previous if n not in previous_t174} == {
        29: "T-195",
        105: "T-369",
        110: "T-460",
        127: "T-430",
        130: "T-369",
        132: "T-292",
        155: "T-404",
        172: "T-286",
        179: "T-339",
        180: "T-369",
        182: "T-369",
        206: "T-405",
        209: "T-347",
        210: "T-398",
        240: "T-350",
        261: "T-400",
        263: "T-344",
        268: "T-331",
        269: "T-297",
        228: "T-368",
        270: "T-369",
        272: "T-369",
        273: "T-353",
        297: "T-370",
        305: "T-342",
        306: "T-433",
        307: "T-369",
        308: "T-434",
    }


def test_a_house_below_the_held_entry_leaves_the_hold_deciding_nothing(
    selections: dict[int, select.Selection], latest: dict[int, str]
) -> None:
    """The 16 October adoption moved seven of the 15 October next candidates to
    certificates below T-174's, so no hold is named there and the earlier pass's house is
    the record's holder before this pass."""
    for n, (result, before) in MOVED_AGAIN.items():
        assert houses.ADOPTED[n] == result
        assert houses.adopted_on(n) == "2026-10-16"
        assert not selections[n].held
        held = [c for c in selections[n].candidates if c.result == "T-174"]
        assert all(c.side > houses.side(n) for c in held)
        assert adopt._holder(_front(latest[n])).endswith(f"({before})")  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
    for n, (result, day) in MOVED_LATER.items():
        assert houses.ADOPTED[n] == result
        assert houses.adopted_on(n) == day
        assert not selections[n].held


def test_regularizations_leave_the_packing_with_its_finder(
    selections: dict[int, select.Selection],
) -> None:
    houses_at = {
        n: next(c for c in selections[n].candidates if c.result == houses.ADOPTED[n])
        for n in (70, 103, 211, 241, 292)
    }
    # T-188's 211 is another arrangement of Ostashev's design, no refinement (RT-1 of the
    # 16 October review), so it regularizes nothing.
    # T-174's algebraic certificate at 70, adopted on 23 October 2026, tightens T-146's
    # regularization of Ryan Xu's packing, which itself regularized T-125's. 292's house
    # was T-146, Evan Daniel's regularization of Nate Chaoweeraprasit's SQUISH packing
    # (T-136), until the pass of 18 November 2026 moved it to T-323, a further arrangement
    # of Joost de Winter's T-311 that regularizes nothing, credited to de Winter and
    # improved by Mykhailo Polkovskyi by the owner's answer of 17 November (think-bx2a).
    assert {n: house.regularizes for n, house in houses_at.items()} == {
        70: "T-146",
        103: "T-146",
        211: None,
        241: "T-181",
        292: None,
    }
    # T-407 (15 December 2026, #1243) replaced T-323 at 292 with Evan Daniel's new
    # arrangement, which also regularizes nothing.
    assert adopt.CREDITS[292].found_by == (adopt.DANIEL,)
    assert adopt.CREDITS[292].improved_by == ()
    assert adopt.CREDITS[70].found_by == (adopt.XU,)
    assert adopt.CREDITS[103].improved_by == ("Mishapolk", adopt.DANIEL, "PingYou Ltd")


def _candidate(result: str, side: Fraction, published: str) -> select.Candidate:
    return select.Candidate(
        result=result,
        n=7,
        side=side,
        source_key=f"[{result}]",
        published=published,
        report_evidence=(),
        confirming_evidence=(f"E-{result.lower()}",),
        regularizes=None,
    )


def test_ties_go_to_the_earlier_finder_then_the_earlier_entry() -> None:
    later = _candidate("T-200", Fraction(5, 2), "2026-10-10")
    earlier = _candidate("T-300", Fraction(5, 2), "2026-10-09")
    smaller = _candidate("T-400", Fraction(9, 4), "2026-10-11")
    assert min([later, earlier], key=select.precedence) is earlier
    assert min([later, earlier, smaller], key=select.precedence) is smaller
    first = _candidate("T-100", Fraction(5, 2), "2026-10-10")
    assert min([later, first], key=select.precedence) is first


def _confirmed_entry() -> tuple[dict[str, Any], dict[str, Any]]:
    """A synthetic V3/C3 upper bound at n = 7 with an accepted review and a passing replay."""
    entry: dict[str, Any] = {
        "id": "T-900",
        "kind": "upper-bound",
        "verification": "V3",
        "confirmation": "C3",
        "scope": {"n_values": [7]},
        "attribution": {"source_keys": ["[test]"], "published": "2026-10-10"},
        "evidence": ["E-test-replay"],
        "reviews": [{"verdict": "accepted", "covers": ["T-900"]}],
    }
    evidence = {
        "E-test-replay": {
            "claim": "upper-bound",
            "assurance": "verified",
            "origin": "replayed-here",
            "performed_by": "repository",
            "replay_status": "passed",
        }
    }
    return entry, evidence


def test_only_a_run_beyond_the_producer_confirms_a_house() -> None:
    entry, evidence = _confirmed_entry()
    assert select.confirming(entry, evidence, 7) == ("E-test-replay",)
    producer = {**evidence["E-test-replay"], "performed_by": "source-author"}
    assert select.confirming(entry, {"E-test-replay": producer}, 7) == ()


def test_a_case_keeps_its_own_house_where_nothing_is_below(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    entry, evidence = _confirmed_entry()
    monkeypatch.setitem(select.reports.HOUSES, "[test]", lambda _n: Fraction(3))
    monkeypatch.setattr(select, "_side", lambda _key, _n: Fraction(3))
    case = select.Case(
        n=7, verified=Fraction(3), reported=Fraction(3), source_key="", evidence=()
    )
    held = select.select([entry], evidence, cases={7: case})[7]
    assert held.house is None
    assert not held.moves
    lower = select.Case(
        n=7, verified=Fraction(4), reported=Fraction(4), source_key="", evidence=()
    )
    moved = select.select([entry], evidence, cases={7: lower})[7]
    assert moved.house is not None
    assert moved.margin == 1
    unreviewed = {**entry, "reviews": [{"verdict": "defect-open", "covers": ["T-900"]}]}
    assert select.select([unreviewed], evidence, cases={7: lower}) == {}


def test_a_candidate_is_ordered_against_a_closed_form_ceiling_exactly(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A closed-form ceiling is held as the root of its minimal polynomial, so a side just
    either side of it is ordered exactly, never left to a person; only a form no reader
    holds is unordered, which `--check` fails on as a defect of the code."""
    ceiling = select.load_case(51).verified  # (16 + 5 sqrt(2)) / 3
    assert isinstance(ceiling, select.exact_sides.Algebraic)
    assert select.load_case(51).exact
    assert select.ceiling(ceiling) == "7.6903559372884918"
    entry, evidence = _confirmed_entry()
    case = select.Case(n=7, verified=ceiling, reported=Fraction(7), source_key="", evidence=())
    display = Fraction(Decimal("7.6903559372884918"))
    # The form is 7.69035593728849174800..., which its print rounds up at sixteen places.
    below, above = display - Fraction(6, 10**17), display - Fraction(4, 10**17)
    sides = {"just below": below, "just above": above}
    assert sides["just below"] < ceiling < sides["just above"]
    side = sides["just below"]
    monkeypatch.setitem(select.reports.HOUSES, "[test]", lambda _n: side)
    monkeypatch.setattr(select, "_side", lambda _key, _n: side)
    moved = select.select([entry], evidence, cases={7: case})[7]
    assert moved.house is not None
    assert Fraction(0) < moved.margin < Fraction(5, 10**17)
    side = sides["just above"]
    assert not select.select([entry], evidence, cases={7: case})[7].moves
    unread = dataclasses.replace(case, verified=display + Fraction(1, 10**16), unread="why")
    side = sides["just below"]
    unordered = select.select([entry], evidence, cases={7: unread})[7]
    assert unordered.unordered == "why"
    assert not unordered.moves
    assert "unordered: why" in select.table({7: unordered}, everything=False)
    monkeypatch.setattr(select, "PENDING_ADOPTION", {})
    assert select.check({7: unordered})[0].startswith("FAIL: a candidate is below the print")


def test_an_entry_over_two_sources_reads_each_count_where_its_replay_decided_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """T-181's replays decided 211 and 241 from issue 583's revision and 302 from issue
    586's, though both reports state all three; the replay names the source, whatever the
    order of the keys (review B of PR 614, B3)."""
    entry, evidence = _confirmed_entry()
    entry = {
        **entry,
        "scope": {"n_values": [7, 8]},
        "attribution": {"source_keys": ["[first]", "[second]"], "published": "2026-10-10"},
        "evidence": ["E-first", "E-second", "E-first-replay", "E-second-replay"],
    }
    replay = evidence["E-test-replay"]
    evidence = {
        **evidence,
        "E-first": {
            "assurance": "reported",
            "source_key": "[first]",
            "scope": {"n_values": [7, 8]},
        },
        "E-second": {
            "assurance": "reported",
            "source_key": "[second]",
            "scope": {"n_values": [7, 8]},
        },
        "E-first-replay": {**replay, "source_key": "[first]", "scope": {"n_values": [7]}},
        "E-second-replay": {**replay, "source_key": "[second]", "scope": {"n_values": [8]}},
    }
    sides = {("[first]", 7): Fraction(3), ("[second]", 8): Fraction(4)}
    monkeypatch.setitem(select.reports.HOUSES, "[first]", lambda _n: Fraction(3))
    monkeypatch.setitem(select.reports.HOUSES, "[second]", lambda _n: Fraction(4))
    monkeypatch.setattr(select, "_side", lambda key, n: sides[key, n])
    assert select.source_key_at(entry, evidence, 7) == "[first]"
    assert select.source_key_at(entry, evidence, 8) == "[second]"
    assert select.source_key_at(entry, evidence, 9) == ""
    unread: list[str] = []
    found = select.candidates([entry], evidence, unread=unread)
    assert [(c.source_key, c.side, c.report_evidence) for c in found[7]] == [
        ("[first]", Fraction(3), ("E-first",))
    ]
    assert [(c.source_key, c.side) for c in found[8]] == [("[second]", Fraction(4))]
    assert unread == []
    # The keys' order decides nothing: reversed, each count is read where it was before.
    reversed_keys = {
        **entry,
        "attribution": {**entry["attribution"], "source_keys": ["[second]", "[first]"]},
    }
    for n in (7, 8, 9):
        assert select.source_key_at(reversed_keys, evidence, n) == select.source_key_at(
            entry, evidence, n
        )
    # A count no replay of the entry decided is no candidate, and the entry is not named
    # unread either: there is nothing there for a reader to read.
    unstated = {**entry, "scope": {"n_values": [7, 9]}}
    select.candidates([unstated], evidence, unread=unread)
    assert unread == []
    # A count two replays decided from two sources is not read either.
    both = {
        **evidence,
        "E-second-replay": {**replay, "source_key": "[second]", "scope": {"n_values": [7, 8]}},
    }
    assert select.source_key_at(entry, both, 7) == ""


def test_t181_reads_the_same_sources_with_its_keys_reversed() -> None:
    """Both of T-181's reports state 211 and 241; reversed, the issue-583 replay still
    names issue 583's packet there, and 302 stays issue 586's (review B of PR 614, B3)."""
    results = select.load_results()
    evidence = select.load_evidence()
    entry = next(e for e in results if e["id"] == "T-181")
    keys = list(entry["attribution"]["source_keys"])
    flipped = {**entry, "attribution": {**entry["attribution"], "source_keys": keys[::-1]}}
    for n in (211, 241, 302):
        assert select.source_key_at(flipped, evidence, n) == select.source_key_at(
            entry, evidence, n
        )
    assert (
        select.source_key_at(entry, evidence, 211)
        == "[Couzo issue-583 certificates 2026-10-13]"
    )
    assert select.source_key_at(entry, evidence, 302) == "[Couzo certificates 2026-10-13]"
    found = select.candidates([flipped], evidence)
    sides = {n: c.side for n, cs in found.items() for c in cs}
    assert sides == {
        n: c.side for n, cs in select.candidates([entry], evidence).items() for c in cs
    }


def test_the_two_couzo_entries_from_one_packet_each_keep_their_house_source() -> None:
    """T-181 and T-182 both read issue 586's packet; keyed by result, neither is lost."""
    by_result = houses.sources()
    assert all(result == source.result for result, source in by_result.items())
    keys = [source.key for source in by_result.values()]
    for n in houses.NUMBERS:
        assert houses.source_for(n).result == houses.ADOPTED[n]
    shared = {key for key in keys if keys.count(key) > 1}
    assert all(
        len({s.result for s in by_result.values() if s.key == key}) > 1 for key in shared
    )


def test_an_algebraic_certificate_is_a_candidate_ordered_exactly(
    recorded: dict[int, select.Selection],
) -> None:
    """PR #574's sides at 70, 153, 207 and 302 are roots of integer polynomials, decided on
    one exact route, which is what stage 4 asks. Each is a candidate, held by its minimal
    polynomial and ordered exactly: the house at 70, 153 and 207, adopted on 23 October
    2026, and above issue 639's exact form (T-193) at 302. The records of 15 October left
    them out (RP-3), and the rule of 15 October replays them so from those records."""
    key = "[PingYou PR 574 certificates 2026-10-13]"
    counts = select.algebraic_counts(key)
    assert {70, 153, 207, 302} <= counts
    assert not {68, 105, 211, 304} & counts
    assert select.algebraic_counts("[Couzo certificates 2026-10-13]") == frozenset()
    found = select.candidates(select.load_results(), select.load_evidence())
    archive = adopt.read_pass("2026-10-23")
    counts = (70, 153, 207, 302)
    replayed = select.select(
        cases={m: s.case for m, s in recorded.items()}
        | {n: select.parse_case(n, archive[n]) for n in counts},
        recorded=dict.fromkeys(counts, "2026-10-15"),
    )
    for n, degree in ((70, 5), (153, 7), (207, 5), (302, 3)):
        (t174,) = [c for c in found[n] if c.result == "T-174"]
        assert t174.algebraic
        assert isinstance(t174.side, select.exact_sides.Algebraic)
        assert t174.side.degree == degree
        assert (houses.ADOPTED[n] == "T-174") == (n != 302), n
        assert (houses.side(n) == t174.side) == (n != 302), n
        assert t174.side >= select.load_case(n).verified, n
        # The record each was adopted from, as the rule of 15 October wrote it.
        assert replayed[n].algebraic == (("T-174", key),), n
        assert all(not c.algebraic for c in replayed[n].candidates), n
        assert recorded[n].algebraic == (), n


def test_a_staged_count_passes_the_check_and_a_stale_or_unstaged_one_fails(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A validated smaller packing is the house, or staged for the bead that adopts it:
    `--check` passes a staged count, fails an unstaged one, one staged for another house,
    and a staged count where nothing moves."""
    entry, evidence = _confirmed_entry()
    other = {
        **entry,
        "id": "T-901",
        "attribution": {"source_keys": ["[other]"], "published": "2026-10-09"},
        "reviews": [{"verdict": "accepted", "covers": ["T-901"]}],
    }
    sides = {"[test]": Fraction(3), "[other]": Fraction(7, 2)}
    monkeypatch.setitem(select.reports.HOUSES, "[test]", lambda _n: Fraction(3))
    monkeypatch.setitem(select.reports.HOUSES, "[other]", lambda _n: Fraction(7, 2))
    monkeypatch.setattr(select, "_side", lambda key, _n: sides[key])
    case = select.Case(
        n=7, verified=Fraction(4), reported=Fraction(4), source_key="", evidence=()
    )
    selected = select.select([entry, other], evidence, cases={7: case})
    house = selected[7].house
    assert house is not None
    assert house.result == "T-900"
    assert [c.result for c in selected[7].candidates] == ["T-900", "T-901"]
    staged = {7: select.Pending(house="T-900", bead="think-test", why=select.NEXT_PULL_REQUEST)}
    monkeypatch.setattr(select, "PENDING_ADOPTION", staged)
    # Both synthetic packets provide a writer; next-PR staging requires that
    # capability independently of their already mocked exact-side readers.
    monkeypatch.setattr(
        select, "writable", lambda candidate: candidate.result in {"T-900", "T-901"}
    )
    # A synthetic register owes no correction (`CORRECTIONS_OWED`, review B1 of #658).
    monkeypatch.setattr(select, "CORRECTIONS_OWED", {})
    assert select.check(selected) == []
    assert select.row(selected[7])["staged"] == "think-test"
    assert "staged (next pull request): think-test" in select.table(selected, everything=False)
    assert select.deferrals() == [("select_houses.PENDING_ADOPTION n=7 (T-900)", "think-test")]
    real = select.select
    monkeypatch.setattr(select, "select", lambda **_arguments: selected)
    monkeypatch.setattr(select, "unread_pending", lambda _unread: {})
    assert select.main(["--check"]) == 0
    shown = capsys.readouterr().out
    assert "staged adoption, T-900 under think-test (next pull request): n = [7]" in shown
    monkeypatch.setattr(
        select, "PENDING_ADOPTION", {7: dataclasses.replace(staged[7], house="T-901")}
    )
    assert "the house is T-900; stage that, or adopt it" in select.check(selected)[0]
    monkeypatch.setattr(select, "PENDING_ADOPTION", {})
    assert select.check(selected)[0].startswith("FAIL: a validated smaller packing")
    assert select.main(["--check"]) == 1
    above = dataclasses.replace(case, verified=Fraction(3), reported=Fraction(3))
    still = real([entry, other], evidence, cases={7: above})
    monkeypatch.setattr(select, "PENDING_ADOPTION", staged)
    assert "take it off PENDING_ADOPTION" in select.check(still)[0]
    # The records as written: before the house rule a lifted hold kept T-900 out, and the
    # next candidate below the case took the house; the staged house is left out after.
    monkeypatch.setitem(
        select.LIFTED, "T-900", select.Hold(whose="T-900's", why="w", since="d")
    )
    old = real([entry, other], evidence, cases={7: case}, recorded={7: "2026-10-15"})
    assert old[7].house is not None
    assert old[7].house.result == "T-901"
    assert [c.result for c in old[7].held] == ["T-900"]
    new = real([entry, other], evidence, cases={7: case}, recorded={7: "2026-10-17"})
    assert new[7].house is not None
    assert new[7].house.result == "T-901"
    assert new[7].held == ()


def test_no_result_is_held_and_the_lifted_hold_keeps_its_words() -> None:
    """The house rule holds no result: `HELD` is gone, the hold it lifted keeps only the
    words of the records written under it, and each staged count names an open bead's id."""
    assert not hasattr(select, "HELD")
    assert set(select.LIFTED) == {"T-174"}
    for hold in select.LIFTED.values():
        assert hold.why.strip()
        assert hold.reason.startswith(f"{hold.whose} houses were held for the owner, since ")
        assert adopt.words(hold.since)
        assert hold.until == select.RULE_SET_ON
    assert all(
        re.fullmatch(r"think-[a-z0-9]+", pending.bead)
        for pending in select.PENDING_ADOPTION.values()
    )


def test_every_record_names_a_smaller_held_or_algebraic_certificate(
    recorded: dict[int, select.Selection],
) -> None:
    """Under the rule of 15 October, a held certificate below a case was named in its
    record with why it waited: in the certificate section where a pass houses the count,
    in a dated note under the title elsewhere; an algebraic one below the house, which
    that rule left to the owner, in the section (reviews A and B of PR 614, A1, B2 and
    B7). The records say so until their counts are adopted, and since the house rule they
    say the waits ended, naming the bead each staged adoption waits under, and never that
    the owner decides (review A2 of #660)."""
    reason = select.LIFTED["T-174"].reason.replace("'", "’")
    for n, selection in recorded.items():
        if not selection.held:
            continue
        text = _flat(select.case_path(n).read_text(encoding="utf-8"))
        assert _flat(reason) in text, n
        assert (
            "E-pingyou-574-exact-feasibility"
            in _front(select.case_path(n).read_text())["evidence"]
        ), n
        assert "until the owner decides" not in text, n
        assert "if the owner adopts" not in text, n
        assert f"staged under {select.PENDING_ADOPTION[n].bead}," in text, n
        if n in houses.ADOPTED:
            assert adopt.HELD_OPENING not in text, n
        else:
            assert f"{adopt.HELD_OPENING}15 October 2026; lifted 16 October 2026.**" in text, n
    assert adopt.held_counts() == sorted(
        n for n, s in recorded.items() if s.held and n not in houses.ADOPTED
    )
    for n in (70, 153, 207):
        text = _flat(select.case_path(n).read_text(encoding="utf-8"))
        assert "T-174’s algebraic certificate at this count" in text, n
        assert "RP-3 of the [review of 14 October 2026]" in text, n
        assert "owner’s decision" not in text.split("algebraic certificate at this count")[1]
        assert f"staged under {select.WRITER_BEAD}," in text, n
    # At 302 T-174's algebraic side is above the house, and nothing is said of it.
    assert "algebraic certificate at this count" not in select.case_path(302).read_text()


def test_sizes_measure_a_staged_witness_as_git_stores_it(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Review C9 of #660: OR-18's stored-size unit and its measured case rested on scratch
    code, so no adoption could measure its witnesses by command before committing them.
    `upper_bound_houses sizes` builds each staged count's witness as the module builds a
    house and counts its blob, the object Git names, as zlib packs it. The adoption of 17
    October 2026 took 68 off the list, so it is staged here again: the witness it builds is
    the committed one, byte for byte."""
    import subprocess  # noqa: PLC0415
    import zlib  # noqa: PLC0415

    monkeypatch.setitem(
        select.PENDING_ADOPTION,
        68,
        select.Pending(house="T-174", bead="think-test", why=select.NEXT_PULL_REQUEST),
    )
    data = (houses.WITNESSES / "n-068.yaml").read_bytes()
    blob = b"blob %d\x00" % len(data) + data
    named = subprocess.run(
        ["git", "hash-object", "--stdin"],
        input=data,
        capture_output=True,
        check=True,
    ).stdout.decode()
    assert hashlib.sha1(blob).hexdigest() == named.strip()
    assert houses.stored_size(data) == len(zlib.compress(blob))
    (row,), skipped = houses.staged_sizes([68])
    assert skipped == []
    assert (row.n, row.house) == (68, "T-174")
    assert 0 < row.stored < row.checkout
    assert row.now_checkout == len(data) == row.checkout
    assert row.now_stored == houses.stored_size(data)
    assert houses.staged_sizes([267]) == (
        [],
        [
            (
                "n=267: T-193's side is algebraic, and no derived number-field fact and "
                "receipt hold it here, so no writer takes it yet"
            )
        ],
    )
    with pytest.raises(houses.HouseError, match="only counts staged"):
        houses.staged_sizes([5])
    # Review D3 of #660: history keeps the new blobs whole, the replaced ones staying in it,
    # so the stored figure is their sum, and the difference is only the tree's.
    assert houses.print_sizes([68]) == 0
    (total,) = [line for line in capsys.readouterr().out.splitlines() if "1 witness:" in line]
    stored = houses.stored_size(data)
    assert f"{row.stored / 1e6:.2f} MB as Git stores them, which history keeps" in total
    assert f"the tree's blobs by {(row.stored - stored) / 1e6:.2f} MB" in total


def test_a_refresh_brings_a_lane_to_the_writers_text_of_the_same_side() -> None:
    """Review A14 of #756: the writer writes a side of degree two in its closed form, so
    n = 295's lanes, written as the root of `9s^2-132s-484` on 23 October 2026, took
    `(22+22*sqrt(2))/3` by `--refresh --n 295`, until the pass of 18 November 2026 moved
    295 to T-324's rational side. The refresh replaces a lane's exact form only where the
    lane states the same side and differs in nothing else, so the committed record is what
    it writes, and a record with another form of the side is brought to the writer's: 295's
    rational side written unreduced here, and T-193's root and closed forms there."""
    (move,) = [move for move in adopt.replay_plan() if move.n == 295]
    path = select.case_path(295)
    committed = path.read_text(encoding="utf-8")
    side = houses.side(295)
    assert isinstance(side, select.exact_sides.Algebraic)
    assert side.degree == 2
    literal = adopt.exact_form(side)
    assert literal == "(17+13*sqrt(2))/2"
    assert committed.count(f"exact_form: {literal}\n") == 2
    adopted = adopt.replayed_text(move)
    assert adopt.refreshed(move, adopted) == adopted
    root_form = (
        "root(4s^2-68s-49, 17.6923881554251178172109767073630375107028, "
        "17.6923881554251178172109767073630375107029)"
    )
    assert adopt.form_side(root_form) == side
    restated = adopted.replace(f"exact_form: {literal}\n", f"exact_form: {root_form}\n")
    assert adopt.refreshed(move, restated) == adopted
    # A lane that differs in more than its form is not this refresh's to rewrite.
    moved = restated.replace("    - E-de-winter-1449-n295-report\n", "    - E-elsewhere\n", 1)
    assert f"exact_form: {root_form}" in adopt.refreshed(move, moved)
    # T-193's side at 295, of degree two, reads the same in its root and closed forms.
    t193 = select.evand_exact_side(295)
    assert isinstance(t193, select.exact_sides.Algebraic)
    assert t193.degree == 2
    assert select.exact_sides.form(t193) == "(22+22*sqrt(2))/3"
    assert adopt.form_side("(22+22*sqrt(2))/3") == t193
    assert (
        adopt.form_side(
            "root(9s^2-132s-484, 17.7042327907360303578790506442044525761775, "
            "17.7042327907360303578790506442044525761776)"
        )
        == t193
    )
    assert side < t193


def test_an_algebraic_house_is_written_exactly_in_both_lanes_and_read_back_as_its_side(
    selections: dict[int, select.Selection],
) -> None:
    """think-ot5c (review A1 of #660): the writer states an algebraic house in both lanes as
    the one root of its minimal polynomial in an interval, or a side of degree two in its
    closed form (`exact_sides.form`), with its
    degree and polynomial in the reported lane as the register writes them, and the value
    the side rounded up. `select_houses.parse_case` and the layer's `verified_bound` read
    each record back as the house's own side, so the selection moves nothing there and
    `adopt_houses --check` holds the lanes to the side the witness rebuilds."""
    for n, result in CURRENT_ALGEBRAIC_ADOPTED.items():
        side = houses.side(n)
        assert isinstance(side, select.exact_sides.Algebraic), n
        packing = _front(select.case_path(n).read_text(encoding="utf-8"))
        reported, verified = packing["reported_upper_bound"], packing["verified_upper_bound"]
        assert reported["exact_form"] == verified["exact_form"] == adopt.exact_form(side), n
        # A side of degree two is written in its closed form, as n = 51's is (review A14
        # of #756): 295's is 22(1 + sqrt 2)/3. Every other is its root form.
        if side.degree == 2:
            assert reported["exact_form"] == select.exact_sides.quadratic_text(side), n
        else:
            assert reported["exact_form"].startswith("root("), n
        assert reported["algebraic_degree"] == side.degree, n
        assert reported["minimal_polynomial"] == (
            select.exact_sides.polynomial_text(side.polynomial) + "=0"
        ), n
        assert adopt.form_side(verified["exact_form"]) == side, n
        assert adopt.printed_at(verified["value"], side), n
        assert Fraction(verified["value"]) > side, n
        case = select.load_case(n)
        assert case.exact, n
        assert case.verified == side, n
        from devtools import regularize_evand  # noqa: PLC0415 -- the layer's driver

        held = regularize_evand.verified_bound(
            {"verified_upper_bound": verified["value"], "exact_form": verified["exact_form"]}
        )
        assert held is not None, n
        assert held.unread is None, n
        assert select.exact_sides.of_bound(held) == side, n
        assert selections[n].house is None, n
        assert reported["source_key"] == houses.source_for(n).key, n
        assert houses.ADOPTED[n] == result, n
    assert all(not problem.startswith(f"n={n}:") for problem in adopt.check()
               for n in CURRENT_ALGEBRAIC_ADOPTED)  # fmt: skip


def test_an_algebraic_house_is_its_number_field_fact_with_its_jobs_over_the_field() -> None:
    """Each algebraic house's witness is its packet's derived number-field fact under the
    house's id, with the native result of its positive job over the field as an
    `exact-number-field-sat` certificate, as n = 51's is; the jobs' receipt is held to the
    fact, and a late change to either is refused (`upper_bound_houses.worker_custody`).
    Issue 639's facts are what `algebraic_witness_reports derive-forms` writes from the
    retained forms, whose squares' bases it computes in the field."""
    from devtools import algebraic_witness_reports as fields  # noqa: PLC0415

    for n in CURRENT_ALGEBRAIC_ADOPTED:
        witness = houses.expected_house(n)
        assert witness["scalar"]["kind"] == "algebraic-number-field", n
        assert witness["certificate"]["kind"] == "exact-number-field-sat", n
        assert witness["certificate"]["result"]["verification_passed"] is True, n
        assert witness["certificate"]["result"]["id"] == f"W-known-best-n{n:03d}", n
        assert witness["claim"]["coordinate_provenance"] == "verified", n
        assert select.exact_sides.of_field_element(fields.side_of(witness)) == houses.side(n)
    houses.check_houses(sorted(CURRENT_ALGEBRAIC_ADOPTED))
    packet = houses.sources()["T-193"].packet
    rows = fields.derive_forms(packet, check=True)
    assert [row.stored for row in rows] == [
        f"facts/alg-n-{n:03d}.yaml.gz" for n in houses.FIELD_COUNTS["T-193"]
    ]
    # 295's fact stays derived after the pass of 18 November 2026 moved it to T-324.
    assert set(houses.FIELD_COUNTS["T-193"]) == {
        n for n, result in ALGEBRAIC_ADOPTED.items() if result == "T-193"
    } | set(ALGEBRAIC_MOVED)
    assert all(houses.ADOPTED[n] == result for n, (result, _day) in ALGEBRAIC_MOVED.items())
    assert all(houses.adopted_on(n) == day for n, (_result, day) in ALGEBRAIC_MOVED.items())
    assert set(houses.FIELD_COUNTS["T-174"]) == {
        n for n, result in ALGEBRAIC_ADOPTED.items() if result == "T-174"
    }
    inputs = set(houses.private_input_paths())
    assert set(controls.COPY_SEPARATELY) >= inputs
    for n in CURRENT_ALGEBRAIC_ADOPTED:
        source = houses.source_for(n)
        assert source.stored(n) in inputs, n
        assert source.receipt(n) in inputs, n


@pytest.mark.parametrize(
    ("decided", "retained"),
    [
        ({"rows": (1, 2)}, {"rows": [1, 2]}),  # a tuple the round trip made a list
        ({"side": Fraction(1, 2)}, {"side": "1/2"}),  # a value `default=str` stringified
        ({1: "a"}, {"1": "a"}),  # an integer key the round trip made a string
    ],
)
def test_a_house_is_held_to_its_native_result_exactly(
    monkeypatch: pytest.MonkeyPatch, decided: dict[Any, Any], retained: dict[str, Any]
) -> None:
    """Review A9 of #756: `build_witness` compared the verifier's result with the retained
    one through `json.dumps(default=str)`, which makes a tuple a list, a fraction its text
    and an integer key a string, for every house. It compares them as they are: each of
    these differs from its retained result and is refused. Every algebraic house rebuilds
    under the exact comparison (`upper_bound_houses.build_witness` at the nine counts)."""
    witness = {"certificate": {"result": retained}}
    verified = type("Verified", (), {"valid": True})()
    monkeypatch.setattr(houses, "expected_house", lambda _n: witness)

    def replay_decided(
        _witness: dict[str, Any], *, rational_backend: str
    ) -> tuple[dict[Any, Any], Any]:
        assert rational_backend == "fraction"
        return decided, verified

    monkeypatch.setattr(houses.legacy, "exact_verify", replay_decided)
    with pytest.raises(houses.HouseError, match="differs from its retained native job"):
        houses.build_witness(70)

    def replay_retained(
        _witness: dict[str, Any], *, rational_backend: str
    ) -> tuple[dict[str, Any], Any]:
        assert rational_backend == "fraction"
        return retained, verified

    monkeypatch.setattr(houses.legacy, "exact_verify", replay_retained)
    assert houses.build_witness(70) is witness


def test_a_form_of_another_count_field_or_roster_is_refused() -> None:
    """The form reader refuses a form of another count, of another field degree, with a
    field coefficient that is a fraction rather than cut to an integer (review A8 of
    #756), or with a square too few, and reads the retained one, whose custody the
    acquisition check holds."""
    from devtools import algebraic_witness_reports as fields  # noqa: PLC0415

    packet = houses.sources()["T-193"].packet
    declaration = fields.load_declaration(packet)
    row = next(row for row in declaration["witnesses"] if row["n"] == 102)
    raw = fields._retained_form(fields.reports.acquisition(packet), row)  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
    geometry = fields.evand_minpoly_geometry(raw, row)
    assert len(geometry["squares"]) == 102
    data = json.loads(gzip.decompress(raw))
    for mutate, message in (
        (lambda form: form.update(n=103), "not this count's"),
        (lambda form: form["field"]["f"].append(1), "not of degree"),
        (lambda form: form["field"]["f"].__setitem__(0, "1/2"), "'1/2' is not an integer"),
        (lambda form: form["squares"].pop(), "lists 101 squares"),
    ):
        changed = json.loads(json.dumps(data))
        mutate(changed)
        with pytest.raises(fields.ReportError, match=message):
            fields.evand_minpoly_geometry(gzip.compress(json.dumps(changed).encode()), row)
    assert hashlib.sha256(raw).hexdigest() == fields._pinned_digest(packet, row["path"])  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]


#: Words the records wrote while an adoption waited for the owner, and the 15 October
#: hold's size, which counted a checkout's bytes as Git's (reviews A2, C4 and C7 of #660).
OWNER_WAITS = (
    "until the owner decides, and moves",
    "if the owner adopts",
    "the owner decides their adoption",
    "adoption is the owner's decision",
    "adoption is the owner's (rp-3)",
    "18.5 mb to git",
)


def test_no_record_leaves_an_adoption_to_the_owner() -> None:
    """Review C4 of #660: the register's evidence still said the owner decides T-174's
    algebraic adoption after every case record had stopped saying it, since the A2 tests
    read case records only. Every record that can carry such words is read here, the case
    records, the register, its evidence, the coverage and requests records and the
    citation deferrals; and none counts the hold's 18.5 MB "to Git" (C7)."""
    paths = [
        *sorted(select.FRONTIER.glob("n-*.md")),
        select.RESULTS,
        select.EVIDENCE,
        select.FRONTIER / "source-coverage.yaml",
        select.ROOT / "campaign/result-requests.yaml",
        select.ROOT / "devtools/certificate-citation-deferrals.yaml",
    ]
    for path in paths:
        words = _flat(path.read_text(encoding="utf-8")).replace("\u2019", "'").lower()
        for phrase in OWNER_WAITS:
            assert phrase not in words, (path.name, phrase)


def test_the_statements_that_672_was_not_retained_become_history() -> None:
    """Review B2 of #718: the pass of 22 October 2026 retained and registered Couzo's #672
    (T-227), so the 229 record's two sentences saying it was neither retained nor verified
    here are put in the past tense, wrapped at any space, and the case body says so, which
    `adopt_houses.check` cannot see: it reads the front matter only."""
    intake = (
        "Couzo’s intervening claim remains Stage 1 under `think-2vjc`, with no packet or "
        "verification adopted here."
    )
    step = (
        "it carries de Winter’s four tilt bands but does not pair with his packing, and #672 "
        "is not yet retained, so that step is the source’s (T-199)."
    )
    intake_history = (
        "Couzo’s intervening claim remained Stage 1 under `think-2vjc`, with no packet or "
        "verification here, until 22 October 2026, when it was retained and registered as "
        "T-227."
    )
    step_history = (
        "it carries de Winter’s four tilt bands but does not pair with his packing, and "
        "#672 was not retained until 22 October 2026, so that step is the source’s (T-199); "
        "measured since (T-227), #672’s packing pairs with T-199’s under no symmetry."
    )
    for text, history in ((intake, intake_history), (step, step_history)):
        wrapped = text.replace(" under ", "\nunder ").replace(" yet ", "\nyet ")
        assert _flat(adopt._retained_672(wrapped)) == history  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
        assert _flat(adopt._retained_672(history)) == history  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
    body = _flat(select.case_path(229).read_text(encoding="utf-8"))
    assert "remains Stage 1 under `think-2vjc`" not in body
    assert "#672 is not yet retained" not in body
    assert "until 22 October 2026, when it was retained and registered as T-227." in body
    assert "#672 was not retained until 22 October 2026, so that step is the source’s" in body
    assert adopt.RETAINED_672_FROM == "2026-10-22"
    assert houses.adopted_on(229) >= adopt.RETAINED_672_FROM


def test_a_moved_house_keeps_its_lifted_hold_as_history() -> None:
    """Review C7 of #660, and the merge of #657, which moved ten counts below T-174 on the
    day the house rule lifted the hold: a section whose house a later pass moved keeps
    when the hold held and why, and drops the clause that the case keeps the house, as
    each writer wrote it. The held sentence of a staged count puts the dates first."""
    lead = (
        "T-174 at $1$, `1e-19` below this house, is confirmed here and accepted by the "
        "[review of 14 October 2026](../../r.md)"
    )
    history = f"{lead}. {adopt.lifted_sentence('T-174')}"
    assert adopt.lifted_sentence("T-174") == (
        "From 15 October 2026 until the owner’s house rule of 16 October 2026 lifted the "
        "hold, PR #574’s houses were held for the owner, since their witnesses would add "
        "about 18.5 MB to a checkout and their custody inputs about 5.8 MB to every "
        "worker’s snapshot."
    )
    written = (
        (
            f"{lead}, but PR #574’s houses are held for the owner: their witnesses would add "
            "about 18.5 MB to Git (OR-18) and their custody inputs about 5.8 MB to every "
            "worker’s snapshot; the case keeps this house until the owner decides, and moves "
            "to T-174’s side if the owner adopts them."
        ),
        (
            f"{lead}. PR #574’s houses were held for the owner, since their witnesses would "
            "add about 18.5 MB to Git (OR-18) and their custody inputs about 5.8 MB to every "
            "worker’s snapshot, from 15 October 2026 until the owner’s house rule of 16 "
            "October 2026 lifted the hold: the case keeps this house until T-174’s adoption, "
            "staged under think-3mry, moves it to T-174’s side."
        ),
        (
            f"{history} The case keeps this house until T-174’s adoption, staged under "
            "think-3mry, moves it to T-174’s side."
        ),
    )
    for text in written:
        # The records are wrapped, so a sentence may break at any space.
        wrapped = text.replace(" until ", "\nuntil ").replace(" the hold", "\nthe hold")
        assert _flat(adopt.held_history(wrapped)) == history, text[:60]
    # The ten counts #657 moved below T-174 keep it so, and a staged count waits; three of
    # them (175, 204 and 232) waited for T-193, below #657's houses there (#658), until the
    # adoption of 20 October 2026 took 204 to issue 678's smaller certificate (T-223).
    for n in (129, 146, 156, 175, 176, 204, 232, 264, 271, 303):
        text = _flat(select.case_path(n).read_text(encoding="utf-8"))
        assert _flat(adopt.lifted_sentence("T-174")) in text, n
        assert "until T-174’s adoption" not in text, n
        staged = select.PENDING_ADOPTION.get(n)
        assert (staged is None) == (n not in T193_BELOW_T186 or n in OVERTAKEN), n
        assert staged is None or staged.house == "T-193", n
    # The 37 counts adopted on 17 October 2026 keep the hold's note as history, without
    # the clause that the case keeps its house.
    text = _flat(select.case_path(68).read_text(encoding="utf-8"))
    assert _flat(adopt.lifted_sentence("T-174")) in text
    assert "until T-174’s adoption" not in text
    assert "**House adoption, 17 October 2026.**" in text


#: The sentence a certificate section ends with, listing what its house was chosen over.
NOT_SELECTED = re.compile(
    r"The\s+other\s+certificates\s+confirmed\s+here\s+at\s+this\s+count,\s+(.*?),\s+stay"
    r"\s+verified\s+and\s+are\s+not\s+selected\.",
    re.DOTALL,
)


def _not_selected(text: str) -> set[str]:
    """Every result a record's sections list as confirmed there and not selected."""
    return {
        result
        for match in NOT_SELECTED.finditer(text)
        for result in re.findall(r"\bT-\d+\b", match.group(1))
    }


def test_no_section_lists_its_current_house_or_a_held_certificate_as_not_selected(
    recorded: dict[int, select.Selection],
) -> None:
    """A section's not-selected list names what its house was chosen over, so no record
    lists the count's current house there, and none lists a held certificate, which is
    no candidate. Each pass's prior state is held to the same: one that lists the house
    its own pass adopts is a record already rewritten, not the record as the pass read
    it (reviews A10 and B8 of PR 614: the 15 October archive took round 1's branch text
    at nine counts, and their earlier sections named the new house and T-174)."""
    found = []
    for n, selection in recorded.items():
        listed = _not_selected(select.case_path(n).read_text(encoding="utf-8"))
        named = listed & {houses.ADOPTED.get(n), *(c.result for c in selection.held)}
        if named:
            found.append((n, sorted(named)))
    assert found == []
    for day in adopt.passes():
        for n, text in adopt.read_pass(day).items():
            assert houses.ADOPTED[n] not in _not_selected(text), (day, n)
    # The sentence is what the writer writes, so the pattern reads it where it stands.
    assert {"T-127", "T-115", "T-113"} <= _not_selected(
        select.case_path(129).read_text(encoding="utf-8")
    )


def test_a_held_note_is_written_kept_and_dropped_by_the_held_results() -> None:
    """The note is the writer's: idempotent on the committed record, rebuilt from a record
    without it, and dropped where no held result is below the case."""
    n = adopt.held_counts()[0]
    committed = select.case_path(n).read_text(encoding="utf-8")
    assert adopt.held_note(n, committed) == committed
    assert adopt.carries_held_note(committed)
    title, parts = adopt._paragraphs(committed.split("---\n", 2)[2])  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
    bare = committed.replace(
        next(part for part in parts if part.startswith(adopt.HELD_OPENING)) + "\n\n", ""
    )
    assert not adopt.carries_held_note(bare)
    assert _flat(adopt.held_note(n, bare).split("---\n", 2)[2]) == _flat(
        committed.split("---\n", 2)[2]
    )
    del title
    adopted = next(iter(houses.ADOPTED))
    text = select.case_path(adopted).read_text(encoding="utf-8")
    assert adopt.held_note(adopted, text) == text


def _register_check() -> tuple[list[str], dict[str, list[int]], dict[str, list[int]]]:
    """What `--check` fails on beside the selection, on the real register: the sides no
    reader holds, the unread entries below their cases, and the unread prints that only
    overlap their ceilings."""
    unread: list[str] = []
    unheld: list[str] = []
    select.candidates(
        select.load_results(), select.load_evidence(), unread=unread, unheld=unheld
    )
    return unheld, select.unread_pending(unread), select.unread_unordered(unread)


def test_no_unread_eligible_entry_is_pending_adoption() -> None:
    """An eligible entry with no exact reader is never a candidate, so `--check` reads its
    standing instead: one that states a side below its case would be an adoption the
    selector cannot see. Review C1 of #660: the two other failures `--check` added, a side
    no reader holds (B3) and an unread print that only overlaps its ceiling (A10), ran on
    no real register in CI; they are held empty here too."""
    assert _register_check() == ([], {}, {})


def test_every_unread_entry_reaches_the_check() -> None:
    """Review D6 of #660: the C10 guard holds `unread_pending` to every entry it is given,
    but an exemption that keeps an entry out of `unread`, in `eligible` or in `candidates`
    before the entry is listed, never reaches it. The confirmed, reviewed upper bounds
    whose one source no reader takes are found here without either, and every one is in
    `unread`, so a skip there fails this."""
    from devtools import upper_bound_reports as reports  # noqa: PLC0415

    def rank(rung: object) -> int:
        text = str(rung or "")
        return int(text[1:]) if len(text) == 2 and text[1:].isdigit() else -1

    expected = set()
    for entry in select.load_results():
        reviewed = any(
            review.get("verdict") == "accepted" and entry["id"] in (review.get("covers") or ())
            for review in entry.get("reviews") or ()
        )
        keys = list((entry.get("attribution") or {}).get("source_keys") or ())
        if (
            entry.get("kind") == "upper-bound"
            and rank(entry.get("verification")) >= 3
            and rank(entry.get("confirmation")) >= 3
            and reviewed
            and len(keys) == 1
            and keys[0] not in reports.HOUSES
            and keys[0] not in select.ALGEBRAIC_READERS
        ):
            expected.add(str(entry["id"]))
    unread: list[str] = []
    select.candidates(select.load_results(), select.load_evidence(), unread=unread)
    assert expected
    assert expected <= set(unread)


def test_a_side_the_register_cannot_hold_turns_the_register_check_red(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Review C1 of #660: forcing T-174's algebraic side at 302 to fail its reader left
    every test green while `select_houses --check` exited 1. The register check sees it."""
    real = select.exact_side

    def failing(key: str, n: int) -> select.exact_sides.Side:
        if n == 302 and n in select.algebraic_counts(key):
            raise select.exact_sides.ExactSideError("a test: the reader cannot isolate it")
        return real(key, n)

    monkeypatch.setattr(select, "exact_side", failing)
    unheld, _pending, _unordered = _register_check()
    assert unheld == ["T-174 at n = 302: a test: the reader cannot isolate it"]


def test_unread_pending_reports_every_improvement_whatever_would_defer_it(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Review C10 of #660: the A6 guard caught #658's exemption because it patched the
    deferral reader that exemption used, so one built on another reading would pass it.
    Here every eligible entry states a side below its case, and `unread_pending` reports
    each one: an exemption of any kind, on any record, drops one and fails this."""
    from devtools import check_standing as standing  # noqa: PLC0415

    def improving(_record: Any, _records: Any) -> list[standing.Finding]:
        stated = standing.Stated(Fraction(1), Fraction(0))
        return [standing.Finding(69, standing.UPPER, stated, standing.EXCEEDS, None)]

    from devtools import check_certificate_citations as citations  # noqa: PLC0415

    monkeypatch.setattr(standing, "improvements", improving)
    identifiers = [
        str(entry["id"]) for entry in select.load_results() if select.eligible(entry)
    ]
    # The real deferral file named T-174's algebraic evidence until the adoption of 23
    # October 2026 cited it (think-ot5c), and names no eligible entry now. So a deferral
    # naming one, T-193 as #658's exemption would have, is added to the file as read,
    # and every eligible entry is reported all the same (review A11 of #756).
    real = citations.load_deferrals()
    assert "T-193" in identifiers
    named = {
        "evidence": "E-evand-639-verify-exact-replay",
        "results": ["T-193"],
        "bead": "think-ot5c",
        "blocked_on": "think-8ido",
        "recorded": "2026-10-23",
        "reason": "a deferral naming an eligible entry, for this test",
    }
    written = tmp_path / citations.DEFERRALS.name
    written.write_text(yaml.safe_dump({"deferrals": [*real, named]}), encoding="utf-8")
    monkeypatch.setattr(citations, "DEFERRALS", written)
    monkeypatch.setattr(citations, "load_deferrals", lambda *_args, **_kw: [*real, named])
    deferred = {
        str(result)
        for deferral in citations.load_deferrals()
        for result in cast("list[object]", deferral["results"])
    }
    assert "T-193" in deferred & set(identifiers)
    assert select.unread_pending(identifiers) == {
        identifier: [69] for identifier in identifiers
    }


def test_check_lists_the_unread_and_fails_on_one_pending_adoption(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def selecting(
        *, since: str | None, unread: list[str], unheld: list[str]
    ) -> dict[int, select.Selection]:
        assert since is None
        assert unheld == []
        unread.append("T-901")
        return {}

    monkeypatch.setattr(select, "select", selecting)
    monkeypatch.setattr(select, "PENDING_ADOPTION", {})
    monkeypatch.setattr(select, "CORRECTIONS_OWED", {})
    monkeypatch.setattr(select, "unread_pending", lambda _unread: {})
    monkeypatch.setattr(select, "unread_unordered", lambda _unread: {})
    assert select.main(["--check"]) == 0
    assert "unread, eligible but with no exact reader: T-901" in capsys.readouterr().out
    monkeypatch.setattr(select, "unread_pending", lambda unread: {unread[0]: [7]})
    assert select.main(["--check"]) == 1
    assert "T-901 has no exact reader and states a side below its case at n = [7]" in (
        capsys.readouterr().out
    )


def test_a_citation_deferral_never_hides_a_validated_smaller_side(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Review A6 of #660: an exemption keyed on `certificate-citation-deferrals.yaml`, as
    #658 first wrote one for T-193, turned the gate green while sixteen validated smaller
    packings waited on the owner's RP-3, a wait the house rule ended. An eligible entry
    with no exact reader that states a side below its case fails `--check` whatever a
    deferral says of it, and a merged exemption turns this test red."""
    from devtools import check_certificate_citations as citations  # noqa: PLC0415
    from devtools import check_standing as standing  # noqa: PLC0415

    real = standing.improvements

    def improving(record: Any, records: Any) -> list[standing.Finding]:
        if str(record["id"]) == "T-088":
            stated = standing.Stated(Fraction(1), Fraction(0))
            return [standing.Finding(69, standing.UPPER, stated, standing.EXCEEDS, None)]
        return real(record, records)

    monkeypatch.setattr(standing, "improvements", improving)
    deferral = {
        "evidence": "E-test",
        "results": ["T-088"],
        "bead": "think-test",
        "blocked_on": "the owner's decision RP-3",
        "reason": "a test of a wait the house rule ended",
    }
    monkeypatch.setattr(citations, "load_deferrals", lambda *_path: [deferral])
    monkeypatch.setattr(select, "ALGEBRAIC_READERS", {})
    assert select.unread_pending(["T-088"]) == {"T-088": [69]}
    assert select.main(["--check"]) == 1
    assert "FAIL: T-088 has no exact reader and states a side below its case at n = [69]" in (
        capsys.readouterr().out
    )


def _below(ceiling: select.exact_sides.Side) -> select.exact_sides.Side:
    """An algebraic side a little below `ceiling`: r + sqrt(2) / 10**9 at r = ceiling less
    10**-6, the root of x^2 - 2 r x + r^2 - 2 / 10**18."""
    low, _high = select.exact_sides.enclosure(ceiling, Fraction(1, 10**12))
    r = low - Fraction(1, 10**6)
    return select.exact_sides.algebraic(
        [1, -2 * r, r * r - Fraction(2, 10**18)], (r, r + Fraction(2, 10**9))
    )


def test_t193_is_read_exactly_and_staged_as_the_house_at_all_sixteen_counts(
    selections: dict[int, select.Selection],
) -> None:
    """Review A of #658 (A2 to A5): T-193 was kept off the gate by a citation deferral,
    which the house rule allows no more. Its source now has a reader, so T-193 is a
    candidate, read exactly at each count to the 40 places its claim prints, the smallest
    at all sixteen until issue 678's certificate (T-223), validated on 20 October 2026, took
    204 below it. The pass of 23 October 2026 adopted it at the six counts whose forms the
    packet derives as number-field facts, once the writer wrote an algebraic side, and the
    other nine stay staged for the writer, which has no fact of them to write. The pass of
    18 November 2026 moved 295, one of the six, and 292, one of the nine, to Mykhailo
    Polkovskyi's smaller issue-1009 certificates (T-324, T-323)."""
    key = "[Daniel exact current records 2026-10-16]"
    assert select.ALGEBRAIC_READERS[key] is select.evand_exact_side
    entry = next(entry for entry in select.load_results() if entry["id"] == "T-193")
    assert tuple(sorted(entry["scope"]["n_values"])) == T193_COUNTS
    printed = dict(
        re.findall(r"s\((\d+)\) <= (?:[^,]*? = )?(\d+\.\d{40})…", _flat(entry["claim"]))
    )
    assert sorted(int(n) for n in printed) == list(T193_COUNTS)
    unread: list[str] = []
    select.select(unread=unread)
    assert "T-193" not in unread
    for n in T193_COUNTS:
        side = select.evand_exact_side(n)
        assert isinstance(side, select.exact_sides.Algebraic), n
        cut = Fraction(printed[str(n)])
        assert cut < side < cut + Fraction(1, 10**40), n
        if n in OVERTAKEN or n in ALGEBRAIC_MOVED:
            # Adopted, so the case's ceiling is the smaller side, and nothing moves there.
            assert selections[n].house is None, n
            moved = OVERTAKEN[n] if n in OVERTAKEN else ALGEBRAIC_MOVED[n][0]
            assert houses.ADOPTED[n] == moved, n
            assert houses.side(n) < side, n
            assert n not in select.PENDING_ADOPTION, n
            continue
        if n in ALGEBRAIC_ADOPTED:
            assert selections[n].house is None, n
            assert (houses.ADOPTED[n], houses.adopted_on(n)) == ("T-193", "2026-10-23"), n
            assert houses.algebraic(n), n
            assert houses.side(n) == side, n
            assert n not in select.PENDING_ADOPTION, n
            continue
        house = selections[n].house
        assert house is not None, n
        assert house.result == "T-193", n
        assert house.side == side, n
        assert select.PENDING_ADOPTION[n] == select.Pending(
            house="T-193", bead=select.WRITER_BEAD, why=select.NO_WRITER
        ), n


def test_the_t193_reader_refuses_a_count_it_does_not_state_or_an_interval_off_the_source(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The reader holds each tabulated interval inside the source's own and refuses a count
    the table does not state, as a reader defect `--check` names, never a side."""
    with pytest.raises(select.exact_sides.ExactSideError, match="no exact side"):
        select.evand_exact_side(5)
    row = dict(select._evand_exact_rows()[126])  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
    low, high = (Fraction(end) for end in row["source_interval"])
    row["interval"] = [str(low - 1), str(high)]
    monkeypatch.setattr(select, "_evand_exact_rows", lambda: {9126: row})
    with pytest.raises(select.exact_sides.ExactSideError, match="not within the source's"):
        select.evand_exact_side(9126)


def test_a_held_count_restaged_for_a_smaller_house_names_it_and_becomes_history() -> None:
    """At the twelve counts where T-193 is below T-174's held side, the held sentence names
    the staged house, its bead and the side it passes, and a later pass's move turns it into
    history like every other held sentence (`adopt_houses.held_history`)."""
    sentence = (
        "The case keeps its house until T-193’s adoption, staged under think-ot5c, moves it "
        "to T-193’s side, below T-174’s, once the writer takes an algebraic side."
    )
    assert adopt._keeps_until(88, "T-174", "its house") == sentence  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
    # A count no adoption is staged at names its held house's own adoption: 70, since the
    # pass of 23 October 2026 adopted T-174's algebraic side there.
    assert adopt._keeps_until(70, "T-174", "its house") == (  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
        "The case keeps its house until T-174’s adoption moves it to T-174’s side."
    )
    tail = sentence.split(" until ", 1)[1]
    staged = (
        set(T193_COUNTS)
        - set(T193_BELOW_T186)
        - set(ALGEBRAIC_ADOPTED)
        - set(ALGEBRAIC_MOVED)
        - set(OVERTAKEN)
    )
    for n in sorted(staged):
        assert tail in _flat(select.case_path(n).read_text(encoding="utf-8")), n
    # Where the pass of 23 October 2026 adopted T-193, the sentence is history, and so it
    # stays where a later pass moved the count on (295) or a smaller house took it (292).
    for n in sorted(set(T193_COUNTS) & (set(ALGEBRAIC_ADOPTED) | set(ALGEBRAIC_MOVED))):
        assert tail not in _flat(select.case_path(n).read_text(encoding="utf-8")), n
    lead = "T-174 at $1$, `1e-19` below this house, is confirmed here"
    history = f"{lead}. {adopt.lifted_sentence('T-174')}"
    wrapped = f"{history} {sentence.replace('its house', 'this house')}".replace(
        " until ", "\nuntil "
    )
    assert _flat(adopt.held_history(wrapped)) == history


def test_every_staged_count_names_its_house_and_bead_in_its_record(
    selections: dict[int, select.Selection],
) -> None:
    """Every count staged for adoption says so in its record, with the house and the bead
    it waits under, and, where it waits for the writer, that it moves the case once the
    writer takes an algebraic side: the held and algebraic sentences of #660, and the
    sentences for a smaller house validated after the pass that wrote the record
    (`adopt_houses.staged_sentences`, #658). At all sixteen of T-193's counts the record
    also says what T-193 is and which review accepted it (review B3 of #658)."""
    for n, pending in select.PENDING_ADOPTION.items():
        text = _flat(select.case_path(n).read_text(encoding="utf-8"))
        assert f"staged under {pending.bead}," in text, n
        assert f"moves it to {pending.house}’s side" in text, n
        if pending.why == select.NO_WRITER:
            house = selections[n].house
            assert house is not None
            clause = (
                "once the writer takes an algebraic side."
                if house.algebraic
                else "once a supported writer can adopt this rational certificate."
            )
            assert clause in text, n
    review = "../../docs/project/reviews/review-2026-10-16-evand-exact-sides-639.md"
    for n in T193_COUNTS:
        text = _flat(select.case_path(n).read_text(encoding="utf-8"))
        if n in ALGEBRAIC_ADOPTED:
            # Adopted: the section of the house says what T-193 is and who accepted it.
            assert "## Evan Daniel’s certificate (T-193)" in text, n
            assert "at an exact algebraic side, the one root of a degree-" in text, n
            assert f"The [review of 16 October 2026]({review}) accepted" in text, n
            continue
        assert "T-193’s exact algebraic side at this count, a root of a degree-" in text, n
        assert f"accepted by the [review of 16 October 2026]({review})" in text, n


def test_an_algebraic_sentence_at_a_count_restaged_for_a_smaller_house_names_it(
    recorded: dict[int, select.Selection], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Review B3 of #658: `algebraic_sentences` closed with its own result's adoption even
    where a smaller house is staged in its place. No count reaches that today; with 70
    staged for another house, the sentence names that house's adoption and its bead."""
    staged = select.Pending(house="T-900", bead="think-test", why=select.NO_WRITER)
    monkeypatch.setitem(select.PENDING_ADOPTION, 70, staged)
    # 70's record as the rule of 15 October wrote it, before the pass of 23 October 2026
    # adopted T-174's algebraic side there.
    before = select.parse_case(70, adopt.read_pass("2026-10-23")[70])
    cases = {n: s.case for n, s in recorded.items()} | {70: before}
    replayed = select.select(cases=cases, recorded={70: "2026-10-15"})
    assert isinstance(before.verified, Fraction)
    (sentence,) = adopt.algebraic_sentences(replayed[70], before.verified)
    assert sentence.startswith("T-174’s algebraic certificate at this count")
    assert "house rule of 16 October 2026 ended that wait." in sentence
    assert sentence.endswith(
        "The case keeps this house until T-900’s adoption, staged under think-test, moves "
        "it to T-900’s side, below T-174’s, once the writer takes an algebraic side."
    )


def test_t193s_adoption_waits_for_re1s_correction_at_nine_counts(
    selections: dict[int, select.Selection],
) -> None:
    """Review B1 of #658: at nine counts T-193's regularization item names T-174 or T-186
    as the packing the form solves, which RE-1 of its stage 4 review measured to be the
    case's own house. Each is recorded as a correction owed, under think-8ido, which
    `bead tree` holds open while it stands, and it holds the register as it is: the item
    still names the refuted `of` and the house is still T-193. At 204 the entry went on 20
    October 2026, when issue 678's smaller certificate (T-223) took the count, so eight
    stood, and at 175 on 5 November 2026, when Evan Daniel's issue-914 certificate (T-267)
    took it, and at 199 on 9 November 2026, when Doğa Özden's issue-938 certificate (T-284)
    took it, and at 292 on 18 November 2026, when Mykhailo Polkovskyi's issue-1009
    certificate (T-323) took it; the items there stay think-8ido's to correct."""
    measured = {
        88: "T-127", 126: "T-139",
        266: "T-119", 301: "T-098",
    }  # fmt: skip
    assert {n: owed.measured for n, owed in select.CORRECTIONS_OWED.items()} == measured
    for n, owed in select.CORRECTIONS_OWED.items():
        house = selections[n].house
        assert house is not None, n
        assert (house.result, house.regularizes) == ("T-193", owed.named), n
        assert owed.named in {"T-174", "T-186"}, n
        assert (owed.bead, owed.measured_in) == ("think-8ido", select.REVIEW_639), n
        assert select.owed_correction(n, house) == owed, n
        assert (f"select_houses.CORRECTIONS_OWED n={n} (T-193 of {owed.named})", owed.bead) in (
            select.deferrals()
        ), n
    assert select.correction_problems(selections) == []


def test_the_writer_never_writes_the_uncorrected_of(
    selections: dict[int, select.Selection], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Review B1 of #658: the writer takes a house's credit from its regularization item,
    so it must refuse T-193 where the item names the refuted `of`, even once the pull
    request that adopts T-193 has taken its counts off `PENDING_ADOPTION`. This fails if
    the writer would write the uncorrected `of` at any of the nine counts; where no
    correction is owed (267) the writer's only refusal is that no number-field fact holds
    the house, and once the item is corrected the correction no longer refuses and
    `--check` asks for its removal."""
    monkeypatch.setattr(
        select,
        "PENDING_ADOPTION",
        {n: p for n, p in select.PENDING_ADOPTION.items() if p.house != "T-193"},
    )
    for n, owed in select.CORRECTIONS_OWED.items():
        with pytest.raises(adopt.AdoptionError, match=f"names {owed.named} .*think-8ido"):
            adopt.plan({n: selections[n]})
    with pytest.raises(adopt.AdoptionError, match="no derived number-field fact"):
        adopt.plan({267: selections[267]})
    house = selections[88].house
    assert house is not None
    corrected = dataclasses.replace(
        selections[88], house=dataclasses.replace(house, regularizes="T-127")
    )
    assert select.owed_correction(88, corrected.house) is None  # pyright: ignore[reportArgumentType]
    with pytest.raises(adopt.AdoptionError, match="algebraic side"):
        adopt.plan({88: corrected})
    problems = select.correction_problems({**selections, 88: corrected})
    assert problems == [
        (
            "FAIL: n=88: T-193's regularization item names T-127, not T-174, so the "
            "correction think-8ido owed has landed; take it off CORRECTIONS_OWED"
        )
    ]


def test_t193s_exact_sides_table_is_the_retained_packets() -> None:
    """Review B2 of #658: T-193's reader takes its sides from the intake's table, which no
    gate held to the packet. Every T-193 row is the packet's own: at the fourteen counts
    the packet retains, the file's digest, polynomial and isolating interval; at the two it
    pins by digest only (204 and 267), the manifest's digest."""
    packet = select.ROOT / "resources/web/evand-exact-cur-2026-10-16"
    manifest = {
        path.removeprefix("./"): digest
        for digest, path in (
            line.split(maxsplit=1)
            for line in (packet / "acquisition/upstream-subtree.sha256")
            .read_text(encoding="utf-8")
            .splitlines()
            if line.strip()
        )
    }
    rows = json.loads(select.EVAND_EXACT_SIDES.read_text(encoding="utf-8"))["rows"]
    retained = []
    for row in (row for row in rows if row["n"] in T193_COUNTS):
        name = f"search/exact/cur/data/n-{row['n']}.minpoly.json.gz"
        assert row["sha256"] == manifest[name], row["n"]
        path = packet / "source" / name
        if not path.is_file():
            assert row["n"] in (204, 267), row["n"]
            continue
        retained.append(row["n"])
        data = path.read_bytes()
        assert hashlib.sha256(data).hexdigest() == row["sha256"], row["n"]
        side = json.loads(gzip.decompress(data))["S"]
        assert [int(c) for c in side["poly"]] == [
            int(c) for c in row["polynomial_low_to_high"]
        ], row["n"]
        assert [Fraction(end) for end in side["interval"]] == [
            Fraction(end) for end in row["source_interval"]
        ], row["n"]
        assert row["degree"] == len(side["poly"]) - 1, row["n"]
    assert len(retained) == 14


def test_a_reader_makes_an_unread_source_a_candidate_and_the_writer_waits_for_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Review A8 of #660: the route this branch gives #658, a reader in
    `ALGEBRAIC_READERS`, and the writer's refusal of an algebraic house, were untested.
    A registered reader makes the unread entry a candidate; its algebraic side below the
    case moves the house, which `--check` requires to be staged as the writer's, and
    `plan` refuses it unstaged, skips it staged, and never writes it as a fraction."""
    key = "[Ellsworth n69 2026-09-24]"
    results = [entry for entry in select.load_results() if entry["id"] == "T-088"]
    case = select.load_case(69)
    side = _below(case.verified)
    monkeypatch.setitem(select.ALGEBRAIC_READERS, key, lambda _n: side)
    unread: list[str] = []
    selected = select.select(results, select.load_evidence(), cases={69: case}, unread=unread)
    assert unread == []
    house = selected[69].house
    assert house is not None
    assert (house.result, house.algebraic, house.side) == ("T-088", True, side)
    monkeypatch.setattr(select, "PENDING_ADOPTION", {})
    assert select.check(selected)[0].startswith("FAIL: a validated smaller packing")
    with pytest.raises(adopt.AdoptionError, match="algebraic side"):
        adopt.plan(selected)
    staged = select.Pending(house="T-088", bead="think-test", why=select.NEXT_PULL_REQUEST)
    monkeypatch.setattr(select, "PENDING_ADOPTION", {69: staged})
    assert "stage it as 'no writer'" in select.check(selected)[0]
    staged = dataclasses.replace(staged, why=select.NO_WRITER)
    monkeypatch.setattr(select, "PENDING_ADOPTION", {69: staged})
    assert select.check(selected) == []
    assert adopt.plan(selected) == []
    with pytest.raises(adopt.AdoptionError, match="quoted rational sides"):
        adopt.rational(side)
    assert adopt.rational(Fraction(5, 2)) == Fraction(5, 2)
    shown = adopt.display(side)
    assert shown == select.ceiling(side)
    assert Fraction(shown) > side
    with pytest.raises(ValueError, match="staged for one of"):
        select.Pending(house="T-088", bead="think-test", why="until the owner decides")


def test_a_supported_rational_house_staged_for_the_writer_fails_the_check(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A real writer source forbids no-writer staging, for rational houses too."""
    monkeypatch.setattr(houses, "writable_source", lambda *_args, **_kwargs: object())
    entry, evidence = _confirmed_entry()
    monkeypatch.setitem(select.reports.HOUSES, "[test]", lambda _n: Fraction(3))
    monkeypatch.setattr(select, "_side", lambda _key, _n: Fraction(3))
    case = select.Case(
        n=7, verified=Fraction(4), reported=Fraction(4), source_key="", evidence=()
    )
    selected = select.select([entry], evidence, cases={7: case})
    staged = select.Pending(house="T-900", bead="think-test", why=select.NO_WRITER)
    monkeypatch.setattr(select, "PENDING_ADOPTION", {7: staged})
    (problem,) = select.check(selected)
    assert "the writer writes it, so stage it for the next pull request" in problem


def test_the_staged_adoptions_name_their_beads_and_reasons() -> None:
    """Review A1 of #660: the staged adoption sat under the policy lane's own bead, with no
    reason. T-174's rational houses wait for the adoption's bead and the next pull request,
    and its algebraic ones, and T-193's (#658), for the writer's bead and the writer.
    The adoption of 17 October 2026 (think-3mry) took 37 rational counts off; twelve
    others are staged for T-193, the adoption of 19 October 2026 took 236 to issue 659's
    certificate and 155 to issue 669's, the adoption of 20 October 2026 took 308 to issue
    689's, the adoption of 21 October 2026 took 270 to issue 703's, the adoption of 23
    October 2026 took 105 to issue 719's, and the adoption of 25 October 2026 took 268 to
    issue 763's. The same pass validated Evan Daniel's 268 (T-242) and staged it for its next
    pull request, and the adoption of 26 October 2026 (think-3anz) took it off
    (`ADOPTED_NEXT_DAY`). The adoption of 27 December 2026 moved 72 to T-532, and the
    project's regularization of it, T-533, registered the same day, is staged for the
    adoption of 28 December 2026 under its own bead (think-vaoh)."""
    for n, (result, day) in ADOPTED_NEXT_DAY.items():
        assert n in houses.LATER_PASSES[day]
        assert (houses.ADOPTED[n], houses.adopted_on(n)) == MOVED_AFTER_NEXT_DAY.get(
            n, (result, day)
        )
        assert n not in select.PENDING_ADOPTION
        assert n not in defaults.PENDING_ALLOWED
    for n, pending in select.PENDING_ADOPTION.items():
        assert pending.why in select.STAGING_REASONS, n
        algebraic = pending.house in {"T-193", "T-121", "T-122", "T-123"}
        expected = (
            (select.WRITER_BEAD, select.NO_WRITER)
            if algebraic
            else ("think-3iqa", select.NEXT_PULL_REQUEST)
            if pending.house == "T-369"
            else (select.DECEMBER_28_BEAD, select.NEXT_PULL_REQUEST)
            if pending.house == "T-533"
            else (select.ADOPTION_BEAD, select.NEXT_PULL_REQUEST)
        )
        assert (pending.bead, pending.why) == expected, n
    assert "think-sa5r" not in {pending.bead for pending in select.PENDING_ADOPTION.values()}
    adopted = set(houses.numbers_of("T-174")) - set(ALGEBRAIC_ADOPTED)
    assert adopted == {
        n for n in houses.LATER_PASSES["2026-10-17"] if houses.ADOPTED[n] == "T-174"
    }
    # 31 since the adoption of 25 October 2026 moved 182 to Evan Daniel's issue-806
    # certificate (T-243); 28 since the adoption of 31 October 2026 moved 130, 172 and 307;
    # 26 since the adoption of 11 November 2026 moved 180 and 269 (T-288, T-290); 25 since
    # the same day's lane L100 moved 179 (T-291); 24 since lane L104 moved 132 (T-292); 23
    # since lane L154 moved 297 to Joost de Winter's issue-977 certificate (T-299) in the
    # pass of 14 November 2026; 22 since lane L160 moved 228 to Doğa Özden's issue-983
    # certificate (T-300) in the same pass; 20 since lane L187 moved 127 and 305 to JoeGun's
    # issue-1001 certificates (T-305, T-309) in the pass of 16 November 2026; 18 since the
    # pass of 18 November 2026 moved 210 and 272 to Mykhailo Polkovskyi's issue-1009
    # certificates (T-317, T-322); 17 since the pass of 22 November moved 263 to
    # GeiserX's quadratic certificate (T-344); 13 since the pass of 7 December 2026 moved
    # 209, 240, 261 and 273 to Evan Daniel's issue-1135 certificates (T-347, T-350, T-351,
    # T-353); 11 since the pass of 15 December 2026 moved 206 and 306 to Evan Daniel's
    # issue-1243 certificates (T-405, T-408); 10 since the pass of 23 December 2026 moved
    # 110 to Joost de Winter's issue-1372 certificate (T-460).
    assert len(adopted) == 10
    assert not adopted & set(select.PENDING_ADOPTION)
    # The pass of 23 October 2026 took the writer's twelve off once it wrote an algebraic
    # side, at the nine counts a derived number-field fact holds (think-ot5c); the pass of
    # 18 November 2026 moved one of them, 295, to a rational house (`ALGEBRAIC_MOVED`).
    assert {n: houses.ADOPTED[n] for n in ALGEBRAIC_ADOPTED} == ALGEBRAIC_ADOPTED
    assert all(houses.algebraic(n) for n in ALGEBRAIC_ADOPTED)
    assert set(ALGEBRAIC_ADOPTED) <= houses.LATER_PASSES["2026-10-23"]
    assert not set(ALGEBRAIC_ADOPTED) & set(select.PENDING_ADOPTION)
    # The adoption of 31 October 2026 took 232 off: T-256 is below T-193's side there,
    # that of 5 November 2026 took 175 off: T-267 is below it there, and the last pass of 9
    # November 2026 took 199 off: T-284 is below it there, and the pass of 18 November
    # 2026 took 292 off: T-323 is below it there (`OVERTAKEN`).
    # On 23 December 2026 Wave 5B promoted T-121 (n = 106), T-122 (n = 152), and T-123
    # (n = 177) to V3/C3 (#1361); like T-193's remaining counts, they wait for think-ot5c's
    # algebraic-side writer (`NO_WRITER`). On 27 December 2026 the stage 4 review accepted
    # Ender Bailey's 72 (T-532), staged for the pass's next pull request under think-307l
    # once its reader landed (think-l4w2), and the adoption of the same day under
    # think-307l took it off. The project's regularization of T-532, registered the same
    # day as T-533 (think-vaoh), is smaller, and 72 is staged again for it, for the
    # adoption of 28 December 2026, since one day's archive holds one prior state a count.
    assert sorted(select.PENDING_ADOPTION) == [72, 88, 106, 126, 152, 177, 266, 267, 301]
    assert select.PENDING_ADOPTION[72] == select.Pending(
        house="T-533", bead="think-vaoh", why=select.NEXT_PULL_REQUEST
    )
    assert (houses.ADOPTED[72], houses.adopted_on(72)) == ("T-532", "2026-12-27")
    assert 72 in houses.LATER_PASSES["2026-12-27"]


def test_the_retained_integration_diagnostic_keeps_its_executed_bytes() -> None:
    """The archived reviewer program is parsed, never imported or rerun as assurance."""
    packet = houses.ROOT / "resources/web/t174-adoption-integration-diagnostic-2026-10-19"
    receipt = json.loads((packet / "retention.json").read_text())
    assert receipt["format"] == "retained-integration-diagnostic-v1"
    assert receipt["cited_by"] == []
    assert receipt["rerun_on_retention"] is False
    assert {row["path"] for row in receipt["files"]} == {
        "665-prospective-audit.py",
        "665-prospective-audit.json",
        "665-prospective-audit-README.md",
        "665-prospective-final-review.md",
    }
    for row in receipt["files"]:
        raw = (packet / row["path"]).read_bytes()
        assert len(raw) == row["bytes"]
        assert hashlib.sha256(raw).hexdigest() == row["sha256"]
    source = packet / "665-prospective-audit.py"
    compile(source.read_bytes(), str(source), "exec", dont_inherit=True)
    assert json.loads((packet / "665-prospective-audit.json").read_text())["failures"] == []
    for register in ("evidence.yaml", "verifiers.yaml"):
        assert (
            packet.relative_to(houses.REPO).as_posix()
            not in (houses.ROOT / "frontier" / register).read_text()
        )


def test_the_historical_custody_receipt_is_retained_separately_from_the_union() -> None:
    packet = houses.ROOT / "resources/web/t174-adoption-integration-diagnostic-2026-10-19"
    retention = json.loads((packet / "historical-65-house-custody-retention.json").read_text())
    assert retention["format"] == "historical-house-custody-retention-v1"
    assert retention["source_ref"] == "34903e701bb8a73d6a65f419525c354743bd94b7"
    assert retention["source_path"] == "packing/devtools/house-custody-2026-10-11.json"
    raw = (packet / retention["path"]).read_bytes()
    assert len(raw) == retention["bytes"] == 31822
    assert (
        hashlib.sha256(raw).hexdigest()
        == retention["sha256"]
        == ("e2366300564a93226ffd479d78883ec688e9c11fc8b3a88d8ae24191f08eb39e")
    )
    historical = json.loads(raw)
    assert historical["format"] == houses.CUSTODY_FORMAT
    assert historical["outcome"] == "PASS"
    assert len(historical["houses"]) == 65
    assert "29" not in historical["houses"]
    # The houses as the 17 October passes left them: the adoption of 19 October 2026 moved
    # 155, 236 and 271 to Evan Daniel's certificates and first adopted 229 and 183 (T-220,
    # think-jh4w), the adoption of 20 October 2026 moved 154 and 308 to his issue-694 and
    # issue-689 certificates (T-222, T-221) and 204 to Francisco Couzo's issue 678
    # certificate (T-223), and first adopted 227 and 260 (T-196), and the adoption of 21
    # October 2026 moved 270 to Daniel's issue-703 certificate (T-224) and 260 to Couzo's
    # (T-223), the adoption of 22 October 2026 moved 204, 227, 229 and 260 to Daniel's
    # regularized views (T-225), and the adoption of 23 October 2026 moved 105 and 204 to
    # Mykhailo Polkovskyi's issue-719 re-solves (T-229), 303 to Evan Daniel's issue-728
    # certificate (T-230) and the nine algebraic houses to T-174 and T-193
    # (`ALGEBRAIC_ADOPTED`, think-ot5c), and the adoption of 24 October 2026 moved 204 to
    # the release's lower 204 file (T-231) and 303 again, to Amund Kristiansen's issue-755
    # certificate (T-239), and the adoption of 25 October 2026 moved 268 and 303 to
    # Francisco Couzo's issue-763 certificates (T-240), 304 to Evan Daniel's exact descent
    # of the packing T-241 certifies (T-242) and 182 to his issue-806 certificate (T-243),
    # and the adoption of 26 October 2026 moved 268 again, to his exact descent of Vladislav
    # Lavrentev's packing (T-242), after this receipt was retained. The adoption of 4
    # November 2026 moved 204 to Doğa Özden's further arrangement of T-257's packing
    # (T-264), and that of 5 November 2026 moved 260 to Kaelan Yim's (T-265). The
    # adoption of issue 914 moved 175, 204, 268, 293, 303 and 304 to Evan Daniel's
    # certificates the same day and 260 the next (T-267 to T-273), and that of 9 November
    # 2026 moved 232, 268, 299, 303 and 307 to Doğa Özden's further arrangements (T-275 to
    # T-279), and its later pass 172 and 270 (T-282, T-283). The adoption of 11 November 2026
    # moved 156, 180, 268 and 269 to his certificates of issues 943 to 947 (T-287 to T-290),
    # and the same day's lane L100 179 to his certificate of issue 954 (T-291), and lane L104
    # 132 and 157 to Joost de Winter's certificates of issue 958 (T-292, T-293). Lane L107
    # moved 179 on to Özden's certificate of issue 959 (T-294) on 12 November, lane L110
    # 237 to his certificate of issue 960 (T-295) and lane L120 269 on from T-290 to his
    # certificate of issue 962 (T-296), the same day. Lane L132 moved 269 on to his
    # certificate of issue 967 (T-297) in the pass of 13 November, and lane L154 297 to Joost
    # de Winter's certificate of issue 977 (T-299) in the pass of 14 November, and lane L160
    # 228 to Özden's certificate of issue 983 (T-300) in the same pass. Lane L164 moved 228 on
    # to Roberto Ono's certificate of issue 984 (T-301) in the pass of 15 November, and lane
    # L170 90 from the grid to jazivxt's certificate of issue 989 (T-303) in the same pass.
    # Lane L181 moved 90 on to Joost de Winter's certificate of issue 997 (T-304), T-303's
    # packing improved, in the pass of 16 November, and lane L187 127 and 305 from T-174,
    # 204 from T-268, 232 from T-275 and 264 from T-186 to JoeGun's certificates of issue
    # 1001 (T-305 to T-309) in the same pass. Lane w3-pass-1117r moved 147, 156, 180, 210,
    # 260, 268, 270, 272, 292, 295, 299 and 307 to Mykhailo Polkovskyi's certificates of
    # issue 1009 and first adopted 262 (T-314 to T-326) in the pass of 18 November, and lane
    # c1-127 127 on from T-305 to Joost de Winter's certificate of issue 1020 (T-330) in the
    # pass of 20 November. Lane c2-imports moved 268, 270 and 299 on to his certificates of
    # issues 1021, 1022 and 1031 (T-331 to T-333) in the same pass. The pass of 21 November
    # moved 172 and 199 to Joost de Winter's re-solves of issues 946 and 939 (T-286, T-285),
    # and lane i1038 moved 228 to Doğa Özden's certificate of issue 1038 (T-334).
    # The 22 November issue-1062 adoption moved 232 to de Winter's rational certificate
    # of the Kodaj-JoeGun packing (T-340). The 23 November pass moved 127 and 305 to
    # the project's first-party certificates T-341 and T-342, and 264 from JoeGun's
    # T-308 to Doğa Özden's refinement (T-343). The 7 December pass moved 264 to
    # Kaelan Yim's compaction (T-346) and then to Joost de Winter's refinement (T-355),
    # moved 209, 229, 234, 240, 261, 271, 273 and 308 to Evan Daniel's issue 1135
    # certificates (T-347 to T-354), moved 228 to Joost de Winter's degree-seven
    # follow-up (T-368), and moved 204, 210, 295 and 297 to Joost de Winter's
    # issue-1037 exact rational certificates (T-370).
    later = {
        **ALGEBRAIC_ADOPTED,
        202: "T-344",
        263: "T-344",
        109: "T-335",
        105: "T-369",
        175: "T-267",
        182: "T-369",
        268: "T-331",
        293: "T-271",
        303: "T-401",
        304: "T-575",
        155: "T-404",
        183: "T-220",
        206: "T-405",
        229: "T-348",
        236: "T-218",
        271: "T-432",
        154: "T-222",
        204: "T-370",
        260: "T-369",
        306: "T-433",
        308: "T-434",
        227: "T-225",
        270: "T-369",
        130: "T-369",
        172: "T-286",
        199: "T-399",
        232: "T-431",
        307: "T-369",
        156: "T-369",
        180: "T-369",
        269: "T-297",
        179: "T-339",
        132: "T-292",
        157: "T-293",
        237: "T-295",
        297: "T-370",
        228: "T-368",
        90: "T-338",
        127: "T-430",
        264: "T-390",
        305: "T-342",
        210: "T-398",
        272: "T-369",
        292: "T-407",
        295: "T-574",
        209: "T-347",
        234: "T-349",
        240: "T-350",
        261: "T-400",
        273: "T-353",
        298: "T-390",
        211: "T-435",
        110: "T-460",
        72: "T-532",
    }
    before = {
        **houses.ADOPTED,
        263: "T-174",
        105: "T-174",
        154: "T-186",
        155: "T-174",
        175: "T-186",
        182: "T-174",
        204: "T-186",
        236: "T-146",
        268: "T-174",
        271: "T-186",
        303: "T-186",
        304: "T-186",
        308: "T-174",
        270: "T-174",
        70: "T-146",
        102: "T-146",
        123: "T-146",
        153: "T-173",
        207: "T-173",
        258: "T-146",
        259: "T-136",
        295: "T-146",
        302: "T-186",
        130: "T-174",
        172: "T-174",
        232: "T-186",
        307: "T-174",
        156: "T-186",
        180: "T-174",
        269: "T-174",
        179: "T-174",
        132: "T-174",
        237: "T-190",
        297: "T-174",
        228: "T-174",
        127: "T-174",
        264: "T-186",
        305: "T-174",
        210: "T-174",
        272: "T-174",
        292: "T-146",
        209: "T-174",
        240: "T-174",
        261: "T-174",
        273: "T-174",
        206: "T-174",
        306: "T-174",
        211: "T-188",
        110: "T-174",
    }
    # 199 was first adopted on 9 November 2026 (T-284), 157 on 11 November 2026 (T-293) and
    # 147 and 90 on 15 November 2026 (T-302, T-303) and 262 on 18 November 2026 (T-319),
    # after this receipt was retained, as was 109 on 21 November 2026 (T-335),
    # 202 on 22 November 2026 (T-344), 234 on 7 December 2026 (T-349), 298 on
    # 11 December 2026 (T-390), and 72 on 27 December 2026 (T-532).
    for n in (72, 90, 109, 147, 157, 183, 199, 202, 227, 229, 234, 260, 262, 293, 298, 299):
        del before[n]
    assert "183" not in historical["houses"]
    assert "260" not in historical["houses"]
    assert {n: houses.ADOPTED[n] for n in later} == later
    assert historical["houses"] == {str(n): result for n, result in before.items() if n != 29}
    assert {int(n) for n, result in historical["houses"].items() if result == "T-174"} == (
        set(houses.numbers_of("T-174")) - {70, 153, 207}
        | {
            105,
            110,
            127,
            130,
            132,
            155,
            172,
            179,
            180,
            182,
            206,
            209,
            210,
            228,
            240,
            261,
            268,
            269,
            270,
            272,
            273,
            297,
            305,
            306,
        }
        | {263, 307, 308}
    )


def test_check_judges_the_whole_register_and_refuses_since() -> None:
    """Review A9 of #660: narrowed to entries registered since a day, `--check` judged the
    staged counts without the entries they were staged for and advised unstaging all 63."""
    with pytest.raises(SystemExit) as refused:
        select.main(["--since", "2026-10-16", "--check"])
    assert refused.value.code == 2


def test_an_unread_print_that_only_overlaps_its_ceiling_is_unordered(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Review A10 of #660: an unread entry was compared by its print, and two spans that
    overlap read as equal, which orders nothing. `--check` fails on such an entry until a
    reader holds its side; a print that is the ceiling exactly is a tie and passes."""
    from devtools import check_standing as standing  # noqa: PLC0415
    from devtools import render_recent_results as view  # noqa: PLC0415

    assert select.unread_unordered(["T-088", "T-089", "T-114"]) == {}
    ceiling = view.load_records().cases[69]["verified_upper_bound"]
    floor, _top = view.span(ceiling)

    def meeting(slack: Fraction, value: Fraction) -> Any:
        def found(record: Any, _records: Any) -> list[standing.Finding]:
            if str(record["id"]) != "T-088":
                return []
            stated = standing.Stated(value, slack)
            return [standing.Finding(69, standing.UPPER, stated, standing.EQUAL, None)]

        return found

    monkeypatch.setattr(standing, "findings", meeting(Fraction(1, 10**4), floor))
    assert select.unread_unordered(["T-088"]) == {"T-088": [69]}
    monkeypatch.setattr(standing, "findings", meeting(Fraction(0), floor))
    exact = floor == _top
    assert select.unread_unordered(["T-088"]) == ({} if exact else {"T-088": [69]})


def test_a_side_no_route_here_holds_is_unordered_never_a_traceback(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Review B3 of #660: a closed form whose minimal polynomial `sqpack.field` cannot
    decide irreducible, and a reader that cannot hold a side, crashed the selection. The
    form makes its count unordered, and the side is named for `--check` to fail on."""
    value, form = select.closed_form("5.3823323", "sqrt(2) + sqrt(3) + sqrt(5)")
    assert value is None
    assert form is not None
    assert form.startswith("the form's polynomial is not held exactly")
    entry, evidence = _confirmed_entry()

    case = select.Case(
        n=7, verified=Fraction(4), reported=Fraction(4), source_key="", evidence=()
    )
    # Review C2 of #660: a reader that builds its field from a packet, as T-193's will,
    # raises `FieldPreconditionError` where `sqpack.field` cannot certify the field.
    for error in (
        select.exact_sides.ExactSideError("a reader's side it cannot isolate"),
        FieldPreconditionError("a field sqpack.field cannot certify"),
    ):

        def unheld_side(_n: int, error: Exception = error) -> select.exact_sides.Side:
            raise error

        monkeypatch.setitem(select.ALGEBRAIC_READERS, "[test]", unheld_side)
        unheld: list[str] = []
        assert select.select([entry], evidence, cases={7: case}, unheld=unheld) == {}
        assert unheld == [f"T-900 at n = 7: {error}"]


def test_the_ceiling_rounds_up_and_the_display_ends_where_the_side_does() -> None:
    assert select.ceiling(Fraction(1, 3), 4) == "0.3334"
    assert select.ceiling(Fraction(18)) == "18.0000000000000000"
    assert adopt.display(Fraction(11986956226066, 10**12)) == "11.986956226066"
    assert adopt.display(Fraction(1, 3)) == "0.3333333333333334"


def test_every_adopted_house_rebuilds_from_its_private_inputs() -> None:
    houses.check_houses()


def test_the_house_inputs_are_ordinary_private_copies_of_every_worker() -> None:
    from devtools import run_negative_controls as controls  # noqa: PLC0415

    inputs = houses.private_input_paths()
    assert set(inputs) <= set(controls.COPY_SEPARATELY)
    assert all(path.is_file() and not path.is_symlink() for path in inputs)
    leaves = {path.relative_to(controls.ROOT) for path in houses.snapshot_house_links()}
    assert leaves <= controls.HOUSE_LINK_LEAVES


def test_a_late_verdict_in_a_receipt_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    # T-146's last house since the adoption of 23 October 2026 moved 70 to T-174, until
    # the pass of 18 November 2026 moved it to T-323, and the pass of 15 December 2026
    # moved it to T-407, read from issue 1243's packet.
    n = 292
    receipt_format = houses._declaration(houses.source_for(n).packet)["receipt_format"]  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
    assert receipt_format == "evand-1243-exact-replay-v1"
    rows = houses.receipt_cases(houses.receipt_of(n), receipt_format)
    forged = [
        {**row, "exact_verify": {**row["exact_verify"], "verification_passed": True}}
        if row["n"] == n and row["control"] == houses.kernel.JOBS[2]
        else row
        for row in rows
    ]
    assert forged != list(rows)
    monkeypatch.setattr(houses, "receipt_cases", lambda _path, _form: tuple(forged))
    with pytest.raises(houses.kernel.ReportError):
        houses.expected_house(n)


def test_the_adopted_case_records_and_coverage_are_at_their_houses(
    selections: dict[int, select.Selection],
) -> None:
    assert adopt.check() == []
    assert adopt.plan(selections) == []


def test_the_receipt_of_the_custody_run_names_every_input_and_house() -> None:

    receipt = safe_load(houses.CUSTODY_RECEIPT.read_text(encoding="utf-8"))
    assert receipt["format"] == houses.CUSTODY_FORMAT
    assert receipt["outcome"] == "PASS"
    assert receipt["houses"] == {str(n): result for n, result in houses.ADOPTED.items()}
    recorded = {row["path"] for row in receipt["inputs"]}
    assert recorded == {
        path.relative_to(houses.REPO).as_posix() for path in houses.private_input_paths()
    }
    # Each input is still the file custody read: a changed one fails until custody runs
    # again (`python -m devtools.upper_bound_houses custody`).
    for row in receipt["inputs"]:
        raw = (houses.REPO / row["path"]).read_bytes()
        assert (row["bytes"], row["sha256"]) == (len(raw), hashlib.sha256(raw).hexdigest())
    assert len(receipt["mutations_refused_and_restored"]) == 2 * len(houses.sources())
    assert set(receipt["mutations_refused_and_restored"]) == {
        f"{result} n={min(houses.numbers_of(result))}: {kind}"
        for result in houses.sources()
        for kind in ("outside-control verdict", "certificate bytes")
    }
    assert receipt["fresh_geometric_deciders"] is False
    assert receipt["original_inputs_byte_equal"] is True
    assert receipt["restored_worker_inputs_byte_equal"] is True
    assert receipt["child_timeout_seconds"] == houses.CUSTODY_TIMEOUT == 120
    # Capacity is assessed against the current allowance. The retained operation's
    # recorded 216 MiB limit and its over-limit measurement stay raw: raising the
    # allowance does not turn them into a claim that the old run met its old limit.
    # All source inputs and every mutation/refusal above must still match this tree.
    assert receipt["snapshot_cap_bytes"] <= controls.SNAPSHOT_MAX_BYTES
    assert receipt["snapshot_source_bytes"] <= controls.SNAPSHOT_MAX_BYTES


def test_the_prior_state_keeps_every_moved_record_as_it_stood_before(
    prior: dict[int, str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Each record was retained before the move: at another source, above its house."""
    assert sorted(prior) == list(houses.NUMBERS)
    for n, text in prior.items():
        packing = safe_load(text.split("---\n", 2)[1])["packing"]
        assert packing["n"] == n
        assert packing["reported_upper_bound"]["source_key"] != houses.source_for(n).key
        assert Fraction(packing["verified_upper_bound"]["exact_form"]) > houses.side(n)
    # Retaining again keeps the first text and writes only a count not yet retained; the
    # archive is never written here.
    first = houses.ADOPTED_ON
    saved: list[Any] = []
    monkeypatch.setattr(houses.kernel, "save_xz", lambda _path, value: saved.append(value))
    adopt.retain_history(first, {70: "a later text is not the prior state"})
    assert saved == []
    adopt.retain_history(first, {70: "a later text", 999: "a count not yet retained"})
    (record,) = saved
    assert record["adopted_on"] == first
    rows = {row["n"]: row["frontier"] for row in record["cases"]}
    assert rows == {**adopt.read_pass(first), 999: "a count not yet retained"}


def test_each_pass_keeps_the_records_it_moved_as_that_pass_read_them(
    prior: dict[int, str], latest: dict[int, str]
) -> None:
    """One archive per pass: a count moved twice is in both, as each pass found it.

    The earlier archive keeps the record before the adoption first moved it, and the
    later one the record as the earlier pass left it, at that pass's house and dated by
    it; the writer is replayed from the later one and the history readers read the first.
    """
    assert adopt.passes()[0] == houses.ADOPTED_ON
    archives = {day: adopt.read_pass(day) for day in adopt.passes()}
    for day, counts in houses.LATER_PASSES.items():
        assert set(archives[day]) == counts
    first = archives[houses.ADOPTED_ON]
    assert {n for n in houses.ADOPTED if houses.adopted_on(n) == houses.ADOPTED_ON} <= set(
        first
    )
    again: set[int] = set()
    for index, day in enumerate(adopt.passes()):
        for n in sorted(archives[day]):
            earlier = [d for d in adopt.passes()[:index] if n in archives[d]]
            if not earlier:
                assert prior[n] == archives[day][n]
                continue
            again.add(n)
            # As the earlier pass left it: at that pass's house, dated that day, or later
            # where an intermediate writer moved the date on: `apply_closed_form` (14
            # October 2026) or Wave 2A's lower adoption on 13 December 2026 (`n = 303`,
            # between T-278 on 9 November and T-401 on 14 December).
            packing = _front(archives[day][n])
            allowed_sr = {earlier[-1], max(earlier[-1], closed_form.INTAKE)}
            if (day, n) == ("2026-12-14", 303):
                allowed_sr.add("2026-12-13")
            if day == "2026-12-15" and n in {155, 206, 271, 292, 306, 308}:
                allowed_sr.add("2026-12-15")
            if day == "2026-12-19" and n in {127, 211, 232}:
                allowed_sr.add("2026-12-15")
            if day == "2026-12-23" and n == 110:
                allowed_sr.add("2026-12-19")
            if day == "2026-12-28" and n in {295, 304}:
                allowed_sr.add("2026-12-19")
            assert packing["source_reviewed"] in allowed_sr
            assert f"**House adoption, {adopt.words(earlier[-1])}.**" in archives[day][n]
            assert prior[n] == archives[earlier[0]][n] != archives[day][n]
    assert again, "no count has been adopted twice"
    assert {n for n in houses.ADOPTED if prior[n] != latest[n]} == again


#: The front-matter keys `adopt_houses.front_matter` writes; every other key is the draft's
#: or another tool's.
OWNED = (
    "source_reviewed",
    "reported_upper_bound",
    "verified_upper_bound",
    "conjectured_optimum",
    "priority_notes",
    "evidence",
    "resources",
    "blockers",
)


def _front(text: str) -> dict[str, Any]:
    return dict(safe_load(text.split("---\n", 2)[1])["packing"])


def _flat(text: str) -> str:
    return " ".join(text.split())


#: Record-wide edits made after a pass, which its replay cannot know: on 13 October 2026
#: every credit to wand125 became Hosono, Hiroaki Hosono at a record's first mention
#: (`attribution.md`, Hiroaki Hosono / wand125), and on 14 October every credit to ry-xu
#: became Xu, Ryan Xu in finder lists and at first mention (Ryan Xu / ry-xu). Both sides
#: are read in the compact credit.
LATER_RENAMES = (
    ("wand125’s", "Hosono’s"),
    ("Hiroaki Hosono", "Hosono"),
    ("ry-xu reports", "Xu reports"),
    ("Ryan Xu reports", "Xu reports"),
    ("The ry-xu construction", "The Xu construction"),
    (
        (
            "Because coverage away from the modified corners depends on T-180 "
            "(about 5,000 CPU-hours, not replayed under compute policy), this bound is "
            "recorded on the reported lane only (`V0/C1`), and the verified lower bound "
            "is unchanged."
        ),
        (
            "Because coverage away from the modified corners depends on T-180 (which was "
            "then un-replayed) and the `T-388` corner-cut certificate has not been replayed "
            "here, `T-388` stays on the reported lane only (`V0/C1`), and the verified "
            "lower bound is unchanged."
        ),
    ),
)
#: The finder lists those renames changed, which the writer carries from the prior state.
LATER_FINDERS = (("\n    - ry-xu\n", "\n    - Ryan Xu\n"),)


def _body(text: str) -> str:
    """The writer-owned history, with later contributor renames read alike."""
    body = adopt.history_words(text.split("---\n", 2)[2])
    for old, new in LATER_RENAMES:
        body = body.replace(old, new)
    return body


def test_n29_numerical_and_schadt_ceiling_claims_replay_as_idempotent_history(
    replayed: list[adopt.Move],
) -> None:
    move = next(move for move in replayed if move.n == 29)
    current = select.case_path(29).read_text(encoding="utf-8")
    heading = "\n## Six Numerically Checked Orientation Classes"
    stale = (
        move.text[
            move.text.index("**This does not move any bound.**") : move.text.index(heading)
        ].strip()
        + "\n\nThis proves the formal upper bound shown above."
    )
    expected = (
        current[
            current.index("**This solve did not move a bound.**") : current.index(heading)
        ].strip()
        + "\n\nThis proved the earlier Schadt rational ceiling."
    )
    other = next(move for move in replayed if move.n != 29)
    for original in (stale, "\n".join(stale.split())):
        written = adopt.historical(move, original)
        assert _flat(written) == _flat(expected)
        assert adopt.historical(move, written) == written
        assert adopt.historical(other, original) == original


N108_LOWER_INTRO = r"""**Fine-net lower bound, 18 October 2026.** The certificate
`mixed_n108_L1062`, published by Hosono on 16 October, raises both lower lanes to
$s(108) \ge 531/50 = 10.62$. Its exact nonnegative rectangle measure has total mass
$10799999/100000 < 108$. The retained maintained `sqverify-fast` census verifies capture
at every centre in all 201 declared-net directions, and its whole-net control receipt
refuses the scaled mutants. The two accepted mathematical reviews check the
certificate’s implication and premises; the separate exact audits check saved points.
No native verifier was rerun during those reviews or this adoption. The producer’s
checker and the maintained replay share `sqverify_fast` components, so this is shared
component confirmation. It establishes neither independent full confirmation nor
optimality. The upper lanes remain unchanged."""

N108_CURRENT_LOWER = r"""The current verified lower bound is
$s(108) \ge 1700799526134255846599/159999384348528500000 = 10.6300379408297\ldots$, from
Joost de Winter’s dilation of Hosono’s fine-net measure, its enlargement and the census
replay described above, reproduced with the producer’s code. Before it, Hosono’s
$531/50 = 10.62$ held both lanes from 18 October, by a replay that shares the producer’s
verifier components."""


#: The second later lower layer at 108: de Winter's #1018 (T-327) moves both
#: lower lanes past T-216's 531/50 on 18 November 2026, once its census replay and stage 4
#: review are accepted, with its evidence, resource and dated paragraph.
N108_DE_WINTER_LOWER = r"""**External intake, 2026-11-18.** Joost de Winter’s
[lower bound](../resources/web/de-winter-s108-lower-bound-2026-11-17/README.md), which
his issue #1018 reports, raises both lower lanes to
$s(108) \ge 1700799526134255846599/159999384348528500000 = 10.6300379408297\ldots$
(T-327): Hosono’s density of T-216, every rectangle dilated by $1063/1062$ and the
masses unchanged, at core side $12487/12500$ on a net the certificate declares of 401
half-angles of step $83/80000$, which proves $s(108) \ge 10.63$, and a one-page rational
enlargement past that side by scaling a packing of the claimed side into the measure’s
square. The source decides the certificate with this repository’s `sqverify-fast` at
every direction. Here its premises, the dilation, the file’s regeneration from T-216’s
and the enlargement’s arithmetic were recomputed exactly, and the author’s runs audited.
It is above T-216’s $531/50$ by $0.0100$. The complete census replay of all 401
directions and its whole-net controls ran here and passed, and the blind
[stage 4 review](../../docs/project/reviews/review-2026-11-18-de-winter-1018.md) of 18
November accepts the argument, the enlargement included, with every finding a note.
The bound is confirmed, reproduced with the producer’s code: the source ran the same
verifier. The review’s own clean-room programs decided all 401 directions too, which
sets no rung until a soundness review accepts their decider."""
N108_DE_WINTER_EXACT = "1700799526134255846599/159999384348528500000"
N108_DE_WINTER_RESOURCE = {
    "key": "[de Winter s108 lower bound 2026-11-17]",
    "role": "lower-bound-proof",
    "local": "web/de-winter-s108-lower-bound-2026-11-17/source",
    "url": (
        "https://github.com/JoostdeWinter/square-packing/tree/"
        "cc20a26845789c2502950041c26709eda8a71081/lower_n108"
    ),
    "retrieved": True,
}


def _n108_later_lower_projection(held: dict[str, Any], wrote: dict[str, Any], body: str) -> str:
    """Check the exact later n108 lower adoptions, then compare the earlier house layer: T-216's
    fine-net bound of 18 October, then de Winter's #1018 of 18 November, reported and
    verified."""
    assert held["source_reviewed"] == "2026-11-18"
    assert held["reported_lower_bound"]["exact_form"] == N108_DE_WINTER_EXACT
    assert held["verified_lower_bound"] == {
        "value": "10.630037940829",
        "exact_form": N108_DE_WINTER_EXACT,
        "evidence": ["E-de-winter-1018-n108-sqverify-fast-replay"],
    }
    assert held["evidence"] == [
        *wrote["evidence"],
        "E-wand125-fine-net-n108-1062-report",
        "E-wand125-fine-net-n108-1062-sqverify-fast-replay",
        "E-n108-review-max-premises",
        "E-n108-review-max-captures",
        "E-de-winter-1018-n108-report",
        "E-de-winter-1018-n108-sqverify-fast-replay",
        "E-de-winter-1018-n108-review-decision",
    ]
    assert held["resources"] == [
        *wrote["resources"],
        {
            "key": "[wand125 fine-net lower bounds 2026-10-16]",
            "role": "lower-bound-proof",
            "local": "packing/resources/web/wand125-fine-net-lower-bounds-2026-10-16",
            "url": (
                "https://github.com/wand125/square-packing/tree/"
                "6af3c00991c937d40ac0fe867fe049b8e9f3bf2d/problems/"
                "square-lower-bounds/certificates/mixed_n108_L1062"
            ),
            "retrieved": True,
        },
        N108_DE_WINTER_RESOURCE,
    ]
    for key in ("source_reviewed", "evidence", "resources"):
        held[key] = wrote[key]
    for addition in (N108_DE_WINTER_LOWER, N108_LOWER_INTRO, N108_CURRENT_LOWER):
        words = _flat(addition)
        for old, new in LATER_RENAMES:
            words = words.replace(old, new)
        assert body.count(words) == 1
        body = body.replace(words, "", 1)
    # Only these explicit historical adjustments accompany the lower adoption.
    for current, prior in (
        ("so the reported lower bound here was", "so the reported lower bound here is now"),
        (
            "no record of it has been replayed here; it remains a historical reported bound.",
            "no record of it has been replayed here, so the verified lower bound is unchanged.",
        ),
        (
            "Karakuş’s general bound supplied the earlier verified lower bound. It applies",
            (
                "The strongest lower bound independently verified in this record is "
                "Karakuş’s general bound, which applies"
            ),
        ),
        (
            (
                "which stood above that earlier Karakuş bound and was recorded "
                "as a reported bound."
            ),
            "which is stronger at this $n$ and is now recorded as a reported bound.",
        ),
    ):
        assert body.count(current) == 1
        body = body.replace(current, prior, 1)
    return _flat(body)


#: The fine-net lower validations of 19 October 2026 at two T-174 houses: each count's
#: result, candidate, lower bound, its review, the bound it replaced, and the one phrase
#: of the earlier house paragraph the validation moved into the past tense.
FINE_NET_LOWER_19_OCTOBER: dict[int, tuple[str, str, str, str, str, str, str]] = {
    68: (
        "T-205",
        "mixed_n68_L853",
        "853/100",
        "8.53",
        "n68-fine-net-mathematics",
        "851/100",
        "the strongest verified lower bound",
    ),
    84: (
        "T-206",
        "mixed_n84_L94225",
        "3769/400",
        "9.4225",
        "n84-n85-fine-net-mathematics",
        "9411/1000",
        "and the verified lower bound",
    ),
}


def _fine_net_lower_projection(
    n: int, held: dict[str, Any], wrote: dict[str, Any], body: str
) -> str:
    """Check a 19 October fine-net lower validation, then compare the house layer below it.

    T-205 and T-206 raised both lower lanes at 68 and 84 after the T-174 adoption of 17
    October wrote those records, as n108's fine-net bound did on 18 October; the writer
    owns neither lane, so the validation is checked exactly and projected out.
    """
    result, candidate, exact, value, review, earlier, phrase = FINE_NET_LOWER_19_OCTOBER[n]
    tag = candidate.removeprefix("mixed_").replace("_L", "-").lower()
    assert held["source_reviewed"] == "2026-10-19"
    assert held["reported_lower_bound"]["exact_form"] == exact
    assert held["verified_lower_bound"] == {
        "value": value,
        "exact_form": exact,
        "evidence": [f"E-wand125-fine-net-{tag}-sqverify-fast-replay"],
    }
    assert held["evidence"] == [
        f"E-wand125-fine-net-{tag}-report",
        f"E-wand125-fine-net-{tag}-sqverify-fast-replay",
        f"E-n{n:03d}-fine-net-review-premises",
        f"E-n{n:03d}-fine-net-review-captures",
        *wrote["evidence"],
    ]
    assert held["resources"] == [
        {
            "key": "[wand125 fine-net lower bounds 2026-10-16]",
            "role": "lower-bound-proof",
            "local": "web/wand125-fine-net-lower-bounds-2026-10-16",
            "url": "https://github.com/wand125/square-packing",
            "retrieved": True,
        },
        *wrote["resources"],
    ]
    for key in ("source_reviewed", "evidence", "resources"):
        held[key] = wrote[key]
    intro = (
        f"**Fine-net validation, 19 October 2026 ({result}).** The retained candidate "
        f"`{candidate}` raises both lower lanes from ${earlier}$ to ${exact}$. The complete "
        "201-direction maintained native replay and [mathematical "
        f"review](../../docs/project/reviews/review-2026-10-19-{review}.md) confirm it by a "
        "re-implementation sharing components with the producer’s checker, Hosono’s "
        "adaptation of this repository’s `sqverify_fast` crate, apart from the declared-net "
        "readers. The exact audits check premises and saved poses only. The original 18 source "
        "reports and historical native receipts remain retained."
    )
    words = _flat(intro)
    assert body.count(words) == 1, f"n={n}: fine-net introduction"
    body = body.replace(words, "", 1)
    # The one historical adjustment that accompanies each validation.
    current, prior = f"{phrase} then was", f"{phrase} is"
    assert body.count(current) == 1, f"n={n}: {current}"
    return _flat(body.replace(current, prior, 1))


#: Registrations pending adoption entered at an adopted count after its last pass, keyed by
#: the count and the result that pass adopted: the evidence ids, the resource key and the
#: heading of the paragraph each adds. A registration writes none of the adoption writer's
#: lanes, so it is checked exactly and projected out; once a later pass adopts at the count,
#: the key no longer matches and that pass's replay reads the three as prior state. T-223's
#: two, at 204 after T-186's pass (#701, review A6) and at 260 after T-196's of 20 October
#: 2026 (#704), retired when T-223 was adopted at 204 on 20 October and at 260 on 21
#: October 2026 (#706). A registration that states no bound is entered the same way and
#: stays until a later pass at its count: T-246, Evan Daniel's degree-7213 minimal
#: polynomial of the s(29) record side, an exact side, at 29 after T-195's pass.
LATER_PENDING_REPORTS: dict[tuple[int, str], tuple[tuple[tuple[str, ...], str, str], ...]] = {
    (29, "T-195"): (
        (
            ("E-n029-evand-minpoly-7213-report",),
            "[Daniel exact and local reports 2026-10-12]",
            "**Exact side, 25 October 2026.**",
        ),
    ),
    (84, "T-174"): (
        (
            (
                "E-n084-de-winter-1128-exact-side-report",
                "E-n083-n084-n086-de-winter-1128-review-components",
                "E-n084-de-winter-1128-flint-replay",
            ),
            "[de Winter n83 n84 n86 exact sides 2026-12-02]",
            "Since 7 December 2026 the register also holds [`T-360`]",
        ),
        (
            (
                "E-de-winter-1127-exact11-report",
                "E-de-winter-1127-exact11-review-replay",
            ),
            "[de Winter exact sides 11 2026-12-02]",
            "Since 7 December 2026 the register also holds [`T-363`]",
        ),
    ),
    (86, "T-174"): (
        (
            (
                "E-n086-de-winter-1128-exact-side-report",
                "E-n083-n084-n086-de-winter-1128-review-components",
                "E-n086-de-winter-1128-flint-replay",
            ),
            "[de Winter n83 n84 n86 exact sides 2026-12-02]",
            "Since 7 December 2026 the register also holds [`T-361`]",
        ),
        (
            (
                "E-de-winter-1127-exact11-report",
                "E-de-winter-1127-exact11-review-replay",
            ),
            "[de Winter exact sides 11 2026-12-02]",
            "Since 7 December 2026 the register also holds [`T-363`]",
        ),
    ),
    (109, "T-335"): (
        (
            (
                "E-de-winter-1061-exact-report",
                "E-de-winter-1061-review-replay",
            ),
            "[de Winter exact constructions 1061 2026-11-21]",
            "## Exact Algebraic Side",
        ),
    ),
    (129, "T-186"): (
        (
            (
                "E-de-winter-1061-exact-report",
                "E-de-winter-1061-review-replay",
            ),
            "[de Winter exact constructions 1061 2026-11-21]",
            "## Exact Algebraic Side",
        ),
    ),
    (146, "T-187"): (
        (
            (
                "E-n146-de-winter-1163-exact-side-report",
                "E-n146-de-winter-1163-review-exact-side",
            ),
            "[de Winter n146 n293 exact sides 2026-12-08]",
            "Since 8 December 2026 the register also holds [`T-376`]",
        ),
    ),
    (157, "T-293"): (
        (
            (
                "E-n157-de-winter-1129-exact-side-report",
                "E-n157-de-winter-1129-review-exact-side",
            ),
            "[de Winter n157 exact side 2026-12-02]",
            "Since 7 December 2026 the register also holds [`T-357`]",
        ),
    ),
    (172, "T-286"): (
        (
            (
                "E-de-winter-1061-exact-report",
                "E-de-winter-1061-review-replay",
            ),
            "[de Winter exact constructions 1061 2026-11-21]",
            "## Exact Algebraic Side",
        ),
    ),
    (175, "T-267"): (
        (
            (
                "E-de-winter-1061-exact-report",
                "E-de-winter-1061-review-replay",
            ),
            "[de Winter exact constructions 1061 2026-11-21]",
            "## Exact Algebraic Side",
        ),
    ),
    (199, "T-285"): (
        (
            (
                "E-de-winter-1061-exact-report",
                "E-de-winter-1061-review-replay",
            ),
            "[de Winter exact constructions 1061 2026-11-21]",
            "## Exact Algebraic Side",
        ),
    ),
    (206, "T-174"): (
        (
            (
                "E-de-winter-1127-exact11-report",
                "E-de-winter-1127-exact11-review-replay",
            ),
            "[de Winter exact sides 11 2026-12-02]",
            "Since 7 December 2026 the register also holds [`T-363`]",
        ),
    ),
    (209, "T-347"): (
        (
            (
                "E-n209-evand-1194-exact-report",
                "E-n209-evand-1194-review-exact-replay",
            ),
            "[Daniel n209 exact side 2026-12-11]",
            "## Exact Algebraic Side (T-389)",
        ),
    ),
    (227, "T-225"): (
        (
            (
                "E-de-winter-1127-exact11-report",
                "E-de-winter-1127-exact11-review-replay",
            ),
            "[de Winter exact sides 11 2026-12-02]",
            "Since 7 December 2026 the register also holds [`T-363`]",
        ),
        (
            (
                "E-n227-de-winter-1127-exact-poly-report",
                "E-n227-de-winter-1127-review-exact-poly",
            ),
            "[de Winter n227 exact poly 2026-12-08]",
            "Since 8 December 2026 the register also holds [`T-378`]",
        ),
    ),
    (234, "T-349"): (
        (
            (
                "E-de-winter-1127-exact11-report",
                "E-de-winter-1127-exact11-review-replay",
            ),
            "[de Winter exact sides 11 2026-12-02]",
            "## Exact Algebraic Side (T-363)",
        ),
    ),
    (236, "T-218"): (
        (
            (
                "E-de-winter-1127-exact11-report",
                "E-de-winter-1127-exact11-review-replay",
            ),
            "[de Winter exact sides 11 2026-12-02]",
            "Since 7 December 2026 the register also holds [`T-363`]",
        ),
    ),
    (237, "T-295"): (
        (
            (
                "E-de-winter-1061-exact-report",
                "E-de-winter-1061-review-replay",
            ),
            "[de Winter exact constructions 1061 2026-11-21]",
            "## Exact Algebraic Side",
        ),
    ),
    (261, "T-351"): (
        (
            (
                "E-de-winter-1127-exact11-report",
                "E-de-winter-1127-exact11-review-replay",
                "E-n261-de-winter-1127-local-opt-report",
                "E-n261-de-winter-1127-local-opt-review-replay",
            ),
            "[de Winter exact sides 11 2026-12-02]",
            "## Exact Algebraic Side and Local Optimality (T-363, T-364)",
        ),
    ),
    (262, "T-319"): (
        (
            (
                "E-de-winter-1061-exact-report",
                "E-de-winter-1061-review-replay",
            ),
            "[de Winter exact constructions 1061 2026-11-21]",
            "## Exact Algebraic Side",
        ),
    ),
    (268, "T-331"): (
        (
            (
                "E-de-winter-1061-exact-report",
                "E-de-winter-1061-review-replay",
            ),
            "[de Winter exact constructions 1061 2026-11-21]",
            "## Exact Algebraic Side",
        ),
    ),
    (269, "T-297"): (
        (
            (
                "E-de-winter-1061-exact-report",
                "E-de-winter-1061-review-replay",
            ),
            "[de Winter exact constructions 1061 2026-11-21]",
            "## Exact Algebraic Side",
        ),
    ),
    (292, "T-323"): (
        (
            (
                "E-de-winter-1061-exact-report",
                "E-de-winter-1061-review-replay",
            ),
            "[de Winter exact constructions 1061 2026-11-21]",
            "## Exact Algebraic Side",
        ),
    ),
    (293, "T-271"): (
        (
            (
                "E-n293-de-winter-1163-exact-side-report",
                "E-n293-de-winter-1163-review-exact-side",
            ),
            "[de Winter n146 n293 exact sides 2026-12-08]",
            "Since 8 December 2026 the register also holds [`T-377`]",
        ),
    ),
    (295, "T-370"): (
        (
            (
                "E-de-winter-1061-exact-report",
                "E-de-winter-1061-review-replay",
            ),
            "[de Winter exact constructions 1061 2026-11-21]",
            "## Exact Algebraic Side",
        ),
    ),
    (305, "T-309"): (
        (
            (
                "E-de-winter-1052-certificate-report",
                "E-de-winter-1052-exact-feasibility",
                "E-de-winter-1052-review-exact-feasibility",
            ),
            "[de Winter n305 certificate 2026-11-20]",
            "**Pending house adoption, 21 November 2026.**",
        ),
    ),
    (206, "T-405"): (
        (
            (
                "E-de-winter-1247-n206-exact-side-report",
                "E-de-winter-1247-n206-n292-replay",
                "E-de-winter-1247-review-components",
            ),
            "[de Winter issue 1247 exact polys 2026-12-14]",
            "Since 15 December 2026 the register also holds [`T-410`]",
        ),
    ),
    (240, "T-350"): (
        (
            (
                "E-de-winter-1247-n240-exact-side-report",
                "E-de-winter-1247-review-components",
            ),
            "[de Winter issue 1247 exact polys 2026-12-14]",
            "Since 15 December 2026 the register also holds [`T-411`]",
        ),
    ),
    (273, "T-353"): (
        (
            (
                "E-de-winter-1248-n273-exact-side-report",
                "E-de-winter-1248-review-components",
            ),
            "[de Winter issue 1248 exact polys 2026-12-14]",
            "Since 15 December 2026 the register also holds [`T-414`]",
        ),
    ),
    (292, "T-407"): (
        (
            (
                "E-de-winter-1247-n292-exact-side-report",
                "E-de-winter-1247-n206-n292-replay",
                "E-de-winter-1247-review-components",
            ),
            "[de Winter issue 1247 exact polys 2026-12-14]",
            "Since 15 December 2026 the register also holds [`T-412`]",
        ),
    ),
    (304, "T-369"): (
        (
            (
                "E-de-winter-1248-n304-exact-side-report",
                "E-de-winter-1248-review-components",
            ),
            "[de Winter issue 1248 exact polys 2026-12-14]",
            "Since 15 December 2026 the register also holds [`T-415`]",
        ),
    ),
    (308, "T-409"): (
        (
            (
                "E-de-winter-1248-n308-exact-side-report",
                "E-de-winter-1248-review-components",
            ),
            "[de Winter issue 1248 exact polys 2026-12-14]",
            "Since 15 December 2026 the register also holds [`T-416`]",
        ),
    ),
    # T-533, the project's regularization of T-532, registered the day 72 moved to T-532
    # and staged for the adoption of 28 December 2026 (think-vaoh).
    (72, "T-532"): (
        (
            (
                "E-squares-project-regularized-n72-report",
                "E-squares-project-regularized-n72-exact-feasibility",
                "E-squares-project-regularized-n72-review-exact-feasibility",
            ),
            "[squares project regularized n72 2026-12-27]",
            "**Pending house adoption, 27 December 2026.**",
        ),
    ),
}

#: History a registration after an adopted count's last pass rewrote in the record's body,
#: keyed like the two beside it: the first and last words of the committed passage and the
#: words the pass left in its place, compared as words. T-246 replaced n = 29's "no minimal
#: polynomial anywhere" with the polynomial it registers (25 October 2026). Joost de
#: Winter's credit request #1008 (17 November 2026, think-dp8t) rewrote n = 211's packing
#: paragraph, which had said T-057's source "says nothing about AI assistance", with the
#: AI collaborator and the unpublished sources his issue names; think-a88h (18 November
#: 2026) rewrote it again with the sources and assistance his README's revision names.
LATER_HISTORY_REWRITES: dict[tuple[int, str], tuple[str, str, str]] = {
    (29, "T-195"): (
        "**The minimal polynomial (T-246).**",
        "It did not follow that nothing exact was known.",
        (
            "This case has no minimal polynomial anywhere — in the literature or here — which "
            "is why `exact_form`, `algebraic_degree` and `minimal_polynomial` are all null. It "
            "does not follow that nothing exact is known."
        ),
    ),
    (211, "T-188"): (
        (
            "It reports an outward interval check at 80 digits but publishes no boxes or "
            "checker. Its README, since the revision"
        ),
        "had been developed with Claude Opus and previous GPT models.",
        (
            "It reports an outward interval check at 80 digits but publishes no boxes or "
            "checker, and it says nothing about AI assistance."
        ),
    ),
    (295, "T-370"): (
        " ### The $0.388^\\circ$ blue row and regularization",
        "(`uneven_axis` 53 → 42, adding 14 house contacts).",
        "",
    ),
}


def _later_rewrite_projection(key: tuple[int, str], body: str) -> str:
    """Check a later rewrite's passage appears once in the history, then restore it."""
    first, last, prior = LATER_HISTORY_REWRITES[key]
    assert body.count(first) == 1, f"n={key[0]}: one rewritten passage"
    start = body.index(first)
    end = body.index(last, start) + len(last)
    return body[:start] + prior + body[end:]


#: Evidence a change after an adopted count's last pass cites in its case record, keyed by
#: the count and the result that pass adopted. A citation writes none of the adoption
#: writer's lanes, so it is checked present once and projected out, and once a later pass
#: adopts at the count the key no longer matches and that replay reads it as prior state.
#: Review A of pull request 781 (think-ist2) cites the replay of Kevin Fang's 18 pieces
#: (E-fang-excess-pieces-exact-replay) at 241 and 273, beside the sibling replay of his
#: inventory that those records already cite, so that a case record cites it. T-046's
#: census entries of 26 October (think-buaj) are cited at each count they cover, four of
#: them adopted houses.
LATER_CITATIONS: dict[tuple[int, str], tuple[str, ...]] = {
    (29, "T-195"): ("E-n029-wand125-rect-579-sqverify-fast-replay",),
    (68, "T-174"): ("E-n068-wand125-rect-8495-sqverify-fast-replay",),
    (70, "T-174"): ("E-n070-wand125-rect-862-sqverify-fast-replay",),
    (72, "T-532"): (
        "E-bailey-1467-n72-lean-report",
        "E-bailey-1467-n72-lean-replay",
    ),
    (86, "T-174"): ("E-n086-wand125-rect-9355-sqverify-fast-replay",),
    (241, "T-182"): ("E-fang-excess-pieces-exact-replay",),
    (273, "T-174"): ("E-fang-excess-pieces-exact-replay",),
}


def _later_citation_projection(key: tuple[int, str], held: dict[str, Any]) -> None:
    """Check each later citation appears once in the record's evidence, then drop it."""
    for evidence in LATER_CITATIONS[key]:
        assert held["evidence"].count(evidence) == 1, f"n={key[0]}: {evidence} cited once"
        held["evidence"].remove(evidence)


def _later_pending_projection(
    key: tuple[int, str], held: dict[str, Any], committed: str
) -> str:
    """Check one or more later pending registrations' three additions, then project them out.

    Each addition's evidence ids and resource close their lists in registration order,
    and its prose is one paragraph (or a `## ` heading plus one paragraph) of the body;
    the record is returned without those additions and `held` without those evidence and
    resource entries.
    """
    _, front, body = committed.split("---\n", 2)
    for evidence, resource, heading in reversed(LATER_PENDING_REPORTS[key]):
        assert tuple(held["evidence"][-len(evidence) :]) == evidence, (
            f"n={key[0]}: evidence tail"
        )
        for entry in evidence:
            assert held["evidence"].count(entry) == 1, f"n={key[0]}: {entry} cited once"
        held["evidence"] = held["evidence"][: -len(evidence)]
        assert held["resources"][-1]["key"] == resource, f"n={key[0]}: {resource} closes them"
        held["resources"] = held["resources"][:-1]
        assert body.count(heading) == 1, f"n={key[0]}: one pending paragraph"
        start = body.index(heading)
        end = body.index("\n\n", start) + 2
        if heading.startswith("## "):
            end = body.index("\n\n", end) + 2
        body = f"{body[:start]}{body[end:]}"
    return f"---\n{front}---\n{body}"


#: The 14 October review as the case records link it.
REVIEW_14_OCTOBER_LINK = (
    "[mathematical review of 14 October](../../docs/project/reviews/"
    "review-2026-10-14-wand125-fine-net-and-linear-lower-bounds.md)"
)
#: T-179's linear lower adoption of 4 November 2026 at n = 146, whose house is that of 16
#: October: the two paragraphs it adds, and the history it moved into the past tense, as
#: the committed record has it and as the house pass left it.
T179_LOWER_146_ADDED = (
    """**Linear-measure validation, 4 November 2026 (T-179).** Hosono’s
[linear source](../resources/web/wand125-linear-n145-2026-10-13/README.md) of 13 October
gives $s(145) \\ge 306/25 = 12.24$ by the certificate `mixed_n145_L1224`: a measure of
594 point, 1,541 segment and 9 rectangle orbits under D4, of total mass
$14499999/100000 < 145$, on T-080’s net of 201 half-angles at core side $9977/10000$,
checked by T-080’s checker. Its mass is below 146, so the bound holds here as well. Its
complete replay here, from 2 November 2026 to 4 November 2026, returned the
certificate’s own record at all 201 angles, the route’s control refused two mutated
measures, and the
"""
    + REVIEW_14_OCTOBER_LINK
    + """
accepted the argument: it raises both lower lanes here, the verified from Karakuş’s
$12.086630$ and the reported from Green’s $12.21386694779$, which DS7 reports and which
has no recovered proof. It is confirmed by reproduction with the producer’s code; no
second implementation stands beside it. Hosono’s README says parts of the work were
produced with AI assistance under human direction.""",
    """The verified field rests on the complete replay here of Hosono’s linear certificate for
[145 squares](n-145.md) ([`E-wand125-linear-n145-1224-source-replay`](evidence.yaml),
`V3/C3`): all 201 directions, from 2 November 2026 to 4 November 2026, each returning
the certificate’s own record. Its mass, $14499999/100000$, is below 146, so a packing of
146 at a side below $306/25$ would capture at least 146 from it.""",
)
T179_LOWER_146_HISTORY = (
    (
        "and the strongest lower bound then independently verified here was $12.086630$",
        "and the strongest lower bound independently verified here is $12.086630$",
    ),
    (
        (
            "Until 4 November 2026 the verified lower bound was Karakuş’s general bound, which "
            "applies"
        ),
        (
            "The strongest lower bound independently verified in this record is Karakuş’s "
            "general bound, which applies"
        ),
    ),
    (
        (
            "it was the reported lower bound here until 4 November 2026, when T-179’s replayed "
            "$306/25$, above it, took both lower lanes."
        ),
        "it does not replace the verified bound above.",
    ),
)
T179_RESOURCE = {
    "key": "[wand125 linear n145 2026-10-13]",
    "role": "lower-bound-proof",
    "local": "web/wand125-linear-n145-2026-10-13",
    "url": (
        "https://github.com/wand125/square-packing/tree/"
        "22f06b31a9295c8185be5d30a1a7b19982b16847/problems/"
        "square-lower-bounds/certificates/mixed_n145_L1224"
    ),
    "retrieved": True,
}


def _t179_lower_projection(held: dict[str, Any], wrote: dict[str, Any], body: str) -> str:
    """Check T-179's lower adoption at 146, then compare the house layer below it.

    T-179's replayed linear certificate raised both lower lanes at 146 on 4 November
    2026, after the house pass of 16 October wrote the record; the writer owns neither
    lane, so the adoption is checked exactly and projected out.
    """
    replay = "E-wand125-linear-n145-1224-source-replay"
    assert held["source_reviewed"] == "2026-11-04"
    assert held["reported_lower_bound"]["exact_form"] == "306/25"
    assert held["verified_lower_bound"] == {
        "value": "12.24",
        "exact_form": "306/25",
        "evidence": [replay],
    }
    added = ["E-wand125-linear-n145-1224-report", replay]
    assert [e for e in held["evidence"] if e not in added] == wrote["evidence"]
    assert all(held["evidence"].count(e) == 1 for e in added)
    assert held["resources"] == [T179_RESOURCE, *wrote["resources"]]
    for key in ("source_reviewed", "evidence", "resources"):
        held[key] = wrote[key]
    for addition in T179_LOWER_146_ADDED:
        words = _flat(addition)
        assert body.count(words) == 1, f"n=146: {words[:60]}"
        body = body.replace(words, "", 1)
    for current, prior in T179_LOWER_146_HISTORY:
        assert body.count(current) == 1, f"n=146: {current}"
        body = body.replace(current, prior, 1)
    return _flat(body)


REVIEW_4_NOVEMBER_N29_LINK = (
    "[mathematical review of 4 November](../../docs/project/reviews/"
    "review-2026-11-04-wand125-fine-net-n29.md)"
)
T132_LOWER_29_ADDED = (
    """**Fine-net validation, 4 November 2026 (T-132).** Hosono’s
[fine-net source](../resources/web/wand125-fine-net-n29-2026-10-10/README.md) of 10
October gives a direct $291/50 = 5.82$ certificate for this case, `mixed_n29_L582`, his
follow-up on #446, which supersedes the issue’s $1163/200$: a density of 650 rectangles
of total mass $2899999/100000 < 29$, on a net the certificate declares, core side
$4999/5000$ and 2,073 half-angle tangents of step $1/5002$. It raises both lower lanes
from $581/100$ (T-108) by $1/100$ in the pass of 17 November. The complete
2,073-direction maintained native replay of 4 November, its whole-net controls and the
"""
    + REVIEW_4_NOVEMBER_N29_LINK
    + """
confirm it by a re-implementation sharing components with the producer’s checker,
Hosono’s adaptation of this repository’s `sqverify_fast` crate, apart from the
declared-net readers.
The review also decided direction 0 and nine oblique directions over their whole per-bin
domains by code that shares nothing with the crate.
Hosono’s README says parts of the work were produced with AI assistance under human
direction.""",
    """The verified field rests on a complete replay here
([`E-wand125-fine-net-n29-582-followup-sqverify-fast-replay`](evidence.yaml), `V3/C3`)
of Hosono’s fine-net certificate: `sqverify-fast`, this repository’s maintained measure
verifier, built from reviewed source, decided all 2,073 directions of the net the
candidate declares on 4 November 2026, with the source’s node count and least certified
bound at every direction, and its whole-net controls refused the 99/100 mutant at every
direction. The source’s checker is an adaptation of the same crate, so the replay shares
its components apart from the declared-net readers; it is not a second method.""",
    """Until then the verified field rested on the complete replay
([`E-n029-wand125-mixed-581-sqverify-fast-replay`](evidence.yaml), `V3/C3`) of Hosono’s
check2 certificate of $581/100$ by the same verifier, at all 416 directions of its net
on 6 October 2026.""",
)
T132_LOWER_29_HISTORY = (
    ("(T-108), since superseded (T-132), from a density of", "(T-108), from a density of"),
    (
        (
            "so it was also the verified lower bound until T-132’s adoption in the pass of "
            "17 November."
        ),
        "so it is also the verified lower bound.",
    ),
    (
        (
            "while Hosono’s fine-net certificate on a declared net proves "
            "$s(29) \\ge 291/50 = 5.82$ (`T-132`, 2026-11-04, `V3/C3`), which superseded his "
            "check2 certificate of 6 October at $581/100 = 5.81$ (`T-108`), that one his "
            "rectangle-density certificate"
        ),
        (
            "while Hosono’s mixed certificate on a declared net proves "
            "$s(29) \\ge 581/100 = 5.81$ (`T-108`, 2026-10-06, `V3/C3`), which superseded its "
            "rectangle-density certificate"
        ),
    ),
    (
        "The verified interval has width about $0.1138$.",
        "The verified interval has width about $0.1238$.",
    ),
)
#: The two blockers T-132's adoption removed at 29: the issue's 1163/200 report and its own.
T132_LOWER_29_BLOCKERS = (
    ["E-wand125-fine-net-lower-bounds-446-report"],
    ["E-wand125-fine-net-n29-582-followup-report"],
)


def _t132_lower_projection(held: dict[str, Any], wrote: dict[str, Any], body: str) -> str:
    """Check T-132's lower adoption at 29, then compare the house layer below it.

    T-132's fine-net census replay of 4 November 2026 raised both lower lanes at 29 from
    T-108's 581/100 in the pass of 17 November, after T-195's house pass of 17 October
    wrote the record, and its two blockers left; the case also cites its stage 4 review's
    sample. The writer owns neither lane, so the adoption is checked exactly and
    projected out.
    """
    replay = "E-wand125-fine-net-n29-582-followup-sqverify-fast-replay"
    assert held["source_reviewed"] == "2026-11-04"
    assert held["reported_lower_bound"]["exact_form"] == "291/50"
    assert held["verified_lower_bound"] == {
        "value": "5.82",
        "exact_form": "291/50",
        "evidence": [replay],
    }
    added = [replay, "E-wand125-fine-net-n29-582-review-sample"]
    assert [e for e in held["evidence"] if e not in added] == wrote["evidence"]
    assert all(held["evidence"].count(e) == 1 for e in added)
    assert held["blockers"] == []
    assert tuple(blocker["evidence"] for blocker in wrote["blockers"]) == T132_LOWER_29_BLOCKERS
    for key in ("source_reviewed", "evidence", "blockers"):
        held[key] = wrote[key]
    for addition in T132_LOWER_29_ADDED:
        words = _flat(addition)
        assert body.count(words) == 1, f"n=29: {words[:60]}"
        body = body.replace(words, "", 1)
    for current, prior in T132_LOWER_29_HISTORY:
        assert body.count(current) == 1, f"n=29: {current}"
        body = body.replace(current, prior, 1)
    return _flat(body)


T362_SOURCE_LINK = (
    "[cut-and-insert lower bound]("
    "../resources/web/de-winter-n53-n133-cut-lower-bounds-2026-12-05/README.md)"
)
REVIEW_6_DECEMBER_1134_LINK = (
    "[Stage 4 review](../../docs/project/reviews/"
    "review-2026-12-06-de-winter-1134-eight-lower.md)"
)
#: T-362's cut-and-insert lower adoption of 7 December 2026 at n = 132, whose house is
#: that of 11 November (T-292): the two paragraphs it adds, and the history it moved into
#: the past tense, as the committed record has it and as the house pass left it.
T362_LOWER_132_ADDED = (
    """**External intake, 2026-12-07.** Joost de Winter’s
"""
    + T362_SOURCE_LINK
    + """
(issue #1134, `T-362`, `V3/C3`, `S4`) raises both lower lanes to
$s(132) > 116518905809/10000000000 = 11.6518905809$, lifting this count cleanly past
both Karakuş’s verified strip bound ($11.5113577727$, gain $+0.1405$) and Hosono’s
unverified closed form `T-180` ($11.6$, gain $+0.0519$) with zero dependency on `T-180`.
Both earlier bounds remain retained as history.
The certificate replays an enclosed standalone full-board `octagon-gram` base measure
from scratch, extends its boundary, and applies a symmetric cut-and-insert empty-strip
reduction. Full end-to-end replay here passed on all eight counts ($472.4$ CPU-s at
$n = 132$) with 4/4 $n = 58$ negative controls refused, and the blind
"""
    + REVIEW_6_DECEMBER_1134_LINK
    + """
accepted the theorem, code audit, 100% exact premises, and a 40/40 independent interval
sample: confirmed, reproduced with the producer’s code.
Issue #1134 discloses GPT-6.2 Astra and OpenAI Codex for search, certificates, and the
checker, and Claude (Anthropic) for second-machine replay, under Joost de Winter’s
direction.""",
    """The verified field rests on a complete end-to-end replay here
([`E-de-winter-1134-cut-lower-replay`](evidence.yaml), `V3/C3`, `T-362`) of Joost de
Winter’s standalone cut-and-insert certificate ($s(132) > 116518905809/10000000000 =
11.6518905809$), reproduced with the producer’s audited octagon-Gram verifier
(`gram.cpp`, `kernel.py`) and backed by the Stage 4 review’s exact-rational premise
audit and 40/40 independent interval sample
([`E-de-winter-1134-review-sample`](evidence.yaml)), with zero dependency on `T-180`.""",
)
T362_LOWER_132_HISTORY = (
    (
        (
            "so the reported lower bound here was $s(132) \\ge 11.600000000000$, rounded down, "
            "above Nagamochi’s closed form, $11.53565375285$, until `T-362` superseded it on "
            "7 December 2026. The source replayed its certificate with its own checker; no "
            "record of it has been replayed here, and it remains a historical reported bound."
        ),
        (
            "so the reported lower bound here is now $s(132) \\ge 11.600000000000$, rounded "
            "down, above Nagamochi’s closed form, $11.53565375285$. The source replayed its "
            "certificate with its own checker; no record of it has been replayed here, so the "
            "verified lower bound is unchanged."
        ),
    ),
    (
        (
            "Open. The current house packing (Joost de Winter, `T-292`) gives "
            "$s(132) \\le 11.9760483836034076$, and the verified lower bound is "
            "$s(132) > 116518905809/10000000000 = 11.6518905809$ (`T-362`, replayed here on "
            "2026-12-07), leaving a gap of about $0.3242$. Previously, Francisco Couzo’s "
            "packing at Evan Daniel’s exact optimum (`T-098`) gave "
            "$11.9913278876915014117\\ldots$ and the verified lower bound was "
            "$11.5113577727$ from Karakuş’s general theorem, "
            "$s(N) \\ge 1/2 + \\sqrt{N - \\lfloor\\sqrt{N}\\rfloor + 1/4}$."
        ),
        (
            "Open. Previously, the best known published packing, Francisco Couzo’s at Evan "
            "Daniel’s exact optimum (T-098), gives "
            "$s(132) \\le 11.9913278876915014117\\ldots$, "
            "and the strongest lower bound independently verified here is $11.511357$ from "
            "Karakuş’s general theorem, leaving a gap of $0.48$. General bound: s(N) >= 1/2 + "
            "sqrt(N - floor(sqrt(N)) + 1/4)."
        ),
    ),
    (
        (
            "Until `T-362` (7 December 2026), the strongest lower bound independently verified "
            "in this record was Karakuş’s general bound"
        ),
        (
            "The strongest lower bound independently verified in this record is Karakuş’s "
            "general bound"
        ),
    ),
)
T362_RESOURCE = {
    "key": "[de Winter cut lower bounds 2026-12-05]",
    "role": "lower-bound-proof",
    "local": "web/de-winter-n53-n133-cut-lower-bounds-2026-12-05",
    "url": (
        "https://github.com/JoostdeWinter/square-packing/tree/"
        "8f472738aecd880d0e93445145a970d343331477/attachments"
    ),
    "retrieved": True,
}


def _t362_lower_projection(held: dict[str, Any], wrote: dict[str, Any], body: str) -> str:
    """Check T-362's lower adoption at 132, then compare the house layer below it.

    T-362's cut-and-insert replay raised both lower lanes at 132 on 7 December 2026,
    after T-292's house pass of 11 November wrote the record; the writer owns neither
    lane, so the adoption is checked exactly and projected out.
    """
    replay = "E-de-winter-1134-cut-lower-replay"
    assert held["source_reviewed"] == "2026-12-07"
    assert held["reported_lower_bound"]["exact_form"] == "116518905809/10000000000"
    assert held["verified_lower_bound"] == {
        "value": "11.6518905809",
        "exact_form": "116518905809/10000000000",
        "evidence": [replay],
    }
    added = [
        "E-de-winter-1134-cut-lower-report",
        replay,
        "E-de-winter-1134-review-sample",
    ]
    assert [e for e in held["evidence"] if e not in added] == wrote["evidence"]
    assert all(held["evidence"].count(e) == 1 for e in added)
    assert held["resources"] == [*wrote["resources"], T362_RESOURCE]
    for key in ("source_reviewed", "evidence", "resources"):
        held[key] = wrote[key]
    for addition in T362_LOWER_132_ADDED:
        words = _flat(addition)
        assert body.count(words) == 1, f"n=132: {words[:60]}"
        body = body.replace(words, "", 1)
    for current, prior in T362_LOWER_132_HISTORY:
        assert body.count(current) == 1, f"n=132: {current}"
        body = body.replace(current, prior, 1)
    return _flat(body)


T365_RESOURCE = {
    "key": "[He derived lower bounds 2026-11-28]",
    "role": "lower-bound-proof",
    "local": "web/grotex-1116-derived-lower-2026-11-28",
    "url": "https://github.com/jlevy/squares/issues/1116",
    "retrieved": True,
}
REVIEW_7_DECEMBER_1116_LINK = (
    "[Stage 4 mathematical review](../../docs/project/reviews/"
    "review-2026-12-07-grotex-1116-derived-lower.md)"
)
T365_LOWER_BY_N: dict[
    int, tuple[dict[str, Any], str | None, tuple[str, ...], tuple[tuple[str, str], ...]]
] = {
    # 110 was re-adopted on 23 December 2026 (T-460), so T-365 is already in its 2026-12-23
    # prior archive.
    123: (
        {
            "value": "11.24",
            "exact_form": "281/25",
            "evidence": ["E-grotex-1116-derived-lower-exact-verify"],
        },
        "281/25",
        (
            """**Derived lower bound, 7 December 2026 (T-365).** Jiahao He (`Grotex`,
[issue #1116](https://github.com/jlevy/squares/issues/1116), 28 November 2026) derives
$s(123) \\ge 281/25 = 11.24$ by monotonicity from $s(122) \\ge 281/25$ (and equivalently
directly by the unconditional one-layer L-extension contrapositive from Hosono’s `T-179`
bound at $n + 23 = 146$, `E-wand125-linear-n145-1224-source-replay`,
`V3/C3`). This raises both lower lanes here — above Karakuş’s verified strip bound
($11.094810$) by $+0.1452$ and above Green’s unrecovered DS7 Theorem 9 report
($11.22928087555$) by $+0.0107$. The blind
"""
            + REVIEW_7_DECEMBER_1116_LINK
            + """
verified the derivation and exact algebraic comparisons (`verify_1116.py`, $6/6$
negative controls refused); `T-365` stands at `V3/C3`, confirmed, reproduced with the
producer’s code via `T-179`.""",
            """The verified lower bound is $s(123) \\ge 281/25 = 11.24$
([`E-grotex-1116-derived-lower-exact-verify`](evidence.yaml), `V3/C3`, `T-365`),
derived by monotonicity from $n = 122$ and equivalently by the unconditional one-layer
L-extension contrapositive from `T-179` ($s(146) \\ge 306/25$), confirmed, reproduced
with the producer’s code via `T-179`.""",
        ),
        (
            (
                (
                    "Open. The current house packing (`T-193`) gives"
                    " $s(123) \\le 11.59137814549769816$, and the verified lower bound"
                    " is $s(123) \\ge 281/25 = 11.24$ (`T-365`, from `T-179` by the"
                    " L-extension contrapositive and monotonicity), leaving a gap of"
                    " about $0.3514$. Previously, the strongest lower bound verified here"
                    " was $11.094810$ from Karakuş’s general theorem,"
                    " $s(N) \\ge 1/2 + \\sqrt{N - \\lfloor\\sqrt{N}\\rfloor + 1/4}$."
                ),
                (
                    "Open. Previously, the earlier verified packing, Francisco Couzo’s"
                    " at Evan Daniel’s exact optimum (T-098), gives"
                    " $s(123) \\le 11.6013846583759755644\\ldots$, and the strongest"
                    " lower bound independently verified here is $11.094810$ from"
                    " Karakuş’s general theorem, leaving a gap of $0.5066$. General"
                    " bound: s(N) >= 1/2 + sqrt(N - floor(sqrt(N)) + 1/4)."
                ),
            ),
            (
                (
                    "Until 7 December 2026, the strongest lower bound independently"
                    " verified in this record was Karakuş’s general bound, which applies"
                    " to every nonsquare $N \\ge 8$:"
                ),
                (
                    "The strongest lower bound independently verified in this record is"
                    " Karakuş’s general bound, which applies to every nonsquare"
                    " $N \\ge 8$:"
                ),
            ),
            (
                "The earlier reported lower-bound expression for $s(123)$ was",
                "The reported lower-bound expression for $s(123)$ is",
            ),
            (
                (
                    "Inherited at n=123 by monotonicity, it held the reported lower lane"
                    " until 7 December 2026, when `T-365`’s verified $281/25 = 11.24$"
                    " took both lower lanes."
                ),
                (
                    "Inherited at n=123 by monotonicity. This is a source-reported lower"
                    " bound; it does not replace the verified bound above."
                ),
            ),
        ),
    ),
    126: (
        {
            "value": "11.24",
            "exact_form": "281/25",
            "evidence": ["E-grotex-1116-derived-lower-exact-verify"],
        },
        None,
        (
            """**Derived lower bound, 7 December 2026 (T-365).** Jiahao He (`Grotex`,
[issue #1116](https://github.com/jlevy/squares/issues/1116), 28 November 2026) derives
$s(126) \\ge 281/25 = 11.24$ by monotonicity from $s(122) \\ge 281/25$ (and equivalently
directly by the unconditional one-layer L-extension contrapositive from Hosono’s `T-179`
bound at $n + 23 = 149$, `E-wand125-linear-n145-1224-source-replay`,
`V3/C3`), raising the verified lower bound above Karakuş’s strip bound
($11.2354552767$) by $+0.0045$. Hosono’s unverified closed form ($11.313323850997$,
`T-180`) remains higher on the reported lower lane. The blind
"""
            + REVIEW_7_DECEMBER_1116_LINK
            + """
verified the derivation and exact algebraic comparisons (`verify_1116.py`, $6/6$
negative controls refused); `T-365` stands at `V3/C3`, confirmed, reproduced with the
producer’s code via `T-179`.""",
            """The verified lower bound is $s(126) \\ge 281/25 = 11.24$
([`E-grotex-1116-derived-lower-exact-verify`](evidence.yaml), `V3/C3`, `T-365`),
derived by monotonicity from $n = 122$ and equivalently by the unconditional one-layer
L-extension contrapositive from `T-179` ($s(149) \\ge 306/25$), confirmed, reproduced
with the producer’s code via `T-179`.""",
        ),
        (
            (
                (
                    "Until 7 December 2026, the strongest lower bound independently"
                    " verified in this record was Karakuş’s general bound, which applies"
                    " to every nonsquare $N \\ge 8$:"
                ),
                (
                    "The strongest lower bound independently verified in this record is"
                    " Karakuş’s general bound, which applies to every nonsquare"
                    " $N \\ge 8$:"
                ),
            ),
        ),
    ),
}


def _t365_lower_projection(
    n: int, held: dict[str, Any], wrote: dict[str, Any], body: str
) -> str:
    """Check T-365's derived lower adoption at 110, 123, or 126, then compare the house
    layer below it."""
    verified_expected, reported_exact, added_paragraphs, history = T365_LOWER_BY_N[n]
    assert held["source_reviewed"] == "2026-12-07"
    assert held["verified_lower_bound"] == verified_expected
    if reported_exact is not None:
        assert held["reported_lower_bound"]["exact_form"] == reported_exact
    added = [
        "E-grotex-1116-derived-lower-report",
        "E-grotex-1116-derived-lower-exact-verify",
    ]
    assert [e for e in held["evidence"] if e not in added] == wrote["evidence"]
    assert all(held["evidence"].count(e) == 1 for e in added)
    assert held["resources"] == [*wrote["resources"], T365_RESOURCE]
    for key in ("source_reviewed", "evidence", "resources"):
        held[key] = wrote[key]
    for addition in added_paragraphs:
        words = _flat(addition)
        assert body.count(words) == 1, f"n={n}: {words[:60]}"
        body = body.replace(words, "", 1)
    for current, prior in history:
        assert body.count(current) == 1, f"n={n}: {current[:60]}"
        body = body.replace(current, prior, 1)
    return _flat(body)


T375_RESOURCE = {
    "key": "[de Winter issue 1060 lower bounds 2026-11-21]",
    "role": "lower-bound-proof",
    "local": "web/de-winter-1060-1063-2026-11-21",
    "url": "https://github.com/jlevy/squares/issues/1060",
    "retrieved": True,
}
T375_EVIDENCE = (
    "E-de-winter-1060-lower-report",
    "E-de-winter-1060-lower-replay",
    "E-de-winter-1060-review-premises",
)
#: Each adopted count raised by T-375 on 7 December 2026: value, exact form, prior review
#: date, prior verified lower bound, prior reported exact form, and history prose pairs.
T375_LOWER_BY_N: dict[
    int,
    tuple[
        str,
        str,
        str,
        dict[str, Any],
        str,
        tuple[tuple[str, str], ...],
    ],
] = {
    29: (
        "5.82065",
        "116413/20000",
        "2026-11-04",
        {
            "value": "5.82",
            "exact_form": "291/50",
            "evidence": ["E-wand125-fine-net-n29-582-followup-sqverify-fast-replay"],
        },
        "291/50",
        (),
    ),
    68: (
        "8.545746",
        "4272873/500000",
        "2026-10-19",
        {
            "value": "8.53",
            "exact_form": "853/100",
            "evidence": ["E-wand125-fine-net-n68-853-sqverify-fast-replay"],
        },
        "853/100",
        (),
    ),
    70: (
        "8.676378",
        "4338189/500000",
        "2026-10-23",
        {
            "value": "8.6575",
            "exact_form": "3463/400",
            "evidence": ["E-n070-wand125-mixed-86575-sqverify-fast-replay"],
        },
        "3463/400",
        (
            (
                "the verified lower bound was previously $s(70) \\ge 3463/400 = 8.",
                "the verified lower bound is $s(70) \\ge 3463/400 = 8.",
            ),
        ),
    ),
    84: (
        "9.4381",
        "94381/10000",
        "2026-10-19",
        {
            "value": "9.4225",
            "exact_form": "3769/400",
            "evidence": ["E-wand125-fine-net-n84-94225-sqverify-fast-replay"],
        },
        "3769/400",
        (),
    ),
    86: (
        "9.541668",
        "2385417/250000",
        "2026-10-17",
        {
            "value": "9.503",
            "exact_form": "9503/1000",
            "evidence": ["E-n086-wand125-mixed-9503-sqverify-fast-replay"],
        },
        "9503/1000",
        (
            (
                "the verified lower bound was previously $s(86) \\ge 9503/1000 = 9",
                "the verified lower bound is $s(86) \\ge 9503/1000 = 9",
            ),
        ),
    ),
    90: (
        "9.793158",
        "4896579/500000",
        "2026-11-21",
        {
            "value": "9.73",
            "exact_form": "973/100",
            "evidence": ["E-n090-wand125-mixed-973-sqverify-fast-replay"],
        },
        "973/100",
        (
            (
                "the verified lower bound was previously $s(90) \\ge 973/100 = 9.7",
                "the verified lower bound is $s(90) \\ge 973/100 = 9.7",
            ),
        ),
    ),
    102: (
        "10.30255",
        "206051/20000",
        "2026-10-23",
        {
            "value": "10.28",
            "exact_form": "257/25",
            "evidence": ["E-n101-wand125-linear-1028-source-replay"],
        },
        "257/25",
        (
            (
                "the verified lower bound was previously $s(102) \\ge 257/25 = 10.",
                "the verified lower bound is $s(102) \\ge 257/25 = 10.",
            ),
        ),
    ),
    103: (
        "10.315649",
        "10315649/1000000",
        "2026-10-17",
        {
            "value": "10.28",
            "exact_form": "257/25",
            "evidence": ["E-n101-wand125-linear-1028-source-replay"],
        },
        "257/25",
        (
            (
                "the verified lower bound was previously $s(103) \\ge 257/25 = 10.",
                "the verified lower bound is $s(103) \\ge 257/25 = 10.",
            ),
        ),
    ),
    105: (
        "10.504172",
        "2626043/250000",
        "2026-12-07",
        {
            "value": "10.28",
            "exact_form": "257/25",
            "evidence": ["E-n101-wand125-linear-1028-source-replay"],
        },
        "10354760059211635897156128812338/1000000000000000000000000000000",
        (
            (
                "reported lower bound here was previously $s(105) \\ge 10.354760059",
                "reported lower bound here is now $s(105) \\ge 10.354760059",
            ),
            (
                "the verified lower bound was then unchanged. The source st",
                "the verified lower bound is unchanged. The source st",
            ),
            (
                "the verified lower bound was previously $s(105) \\ge 257/25 = 10.",
                "the verified lower bound is $s(105) \\ge 257/25 = 10.",
            ),
        ),
    ),
    108: (
        "10.640731",
        "10640731/1000000",
        "2026-11-18",
        {
            "value": "10.630037940829",
            "exact_form": N108_DE_WINTER_EXACT,
            "evidence": ["E-de-winter-1018-n108-sqverify-fast-replay"],
        },
        N108_DE_WINTER_EXACT,
        (
            (
                "his issue #1018 reports, previously raised both lower lanes to $s(1",
                "his issue #1018 reports, raises both lower lanes to $s(1",
            ),
            (
                "step $83/80000$, which previously proved $s(108) \\ge 10.63$, and ",
                "step $83/80000$, which proves $s(108) \\ge 10.63$, and ",
            ),
            (
                "ent verified lower bound was previously $s(108) \\ge 170079952613",
                "ent verified lower bound is $s(108) \\ge 170079952613",
            ),
        ),
    ),
    109: (
        "10.705571",
        "10705571/1000000",
        "2026-11-21",
        {
            "value": "10.630037940829",
            "exact_form": N108_DE_WINTER_EXACT,
            "evidence": ["E-de-winter-1018-n108-sqverify-fast-replay"],
        },
        N108_DE_WINTER_EXACT,
        (
            (
                "his issue #1018 reports, previously bounded 109 too, since a packing",
                "his issue #1018 reports, bounds 109 too, since a packing",
            ),
            (
                "bound by $0.1676$, so it was then the reported and the ver",
                "bound by $0.1676$, so it is the reported and the ver",
            ),
        ),
    ),
    # 110 was re-adopted on 23 December 2026 (T-460), so T-375 is already in its 2026-12-23
    # prior archive.
    123: (
        "11.28455",
        "225691/20000",
        "2026-12-07",
        {
            "value": "11.24",
            "exact_form": "281/25",
            "evidence": ["E-grotex-1116-derived-lower-exact-verify"],
        },
        "281/25",
        (
            (
                "1116), 28 November 2026) previously derived $s(123) \\ge 281/25 = 11.",
                "1116), 28 November 2026) derives $s(123) \\ge 281/25 = 11.",
            ),
            (
                "the verified lower bound was previously $s(123) \\ge 281/25 = 11.",
                "the verified lower bound is $s(123) \\ge 281/25 = 11.",
            ),
            (
                "The verified lower bound was previously $s(123) \\ge 281/25 = 11.",
                "The verified lower bound is $s(123) \\ge 281/25 = 11.",
            ),
        ),
    ),
    129: (
        "11.49685",
        "229937/20000",
        "2026-10-16",
        {
            "value": "11.3742815854",
            "exact_form": "1/2 + sqrt(129 - floor(sqrt(129)) + 1/4)",
            "evidence": ["E-karakus-strip-lower", "E-karakus-strip-measure-interval"],
        },
        "11442206611833467509308480874205/1000000000000000000000000000000",
        (
            (
                "reported lower bound here was previously $s(129) \\ge 11.442206611",
                "reported lower bound here is now $s(129) \\ge 11.442206611",
            ),
            (
                "the verified lower bound was then unchanged. The source st",
                "the verified lower bound is unchanged. The source st",
            ),
        ),
    ),
    130: (
        "11.500721",
        "11500721/1000000",
        "2026-12-07",
        {
            "value": "11.4201648339",
            "exact_form": "1/2 + sqrt(130 - floor(sqrt(130)) + 1/4)",
            "evidence": ["E-karakus-strip-lower", "E-karakus-strip-measure-interval"],
        },
        "11485540560656512573001434419806/1000000000000000000000000000000",
        (
            (
                "reported lower bound here was previously $s(130) \\ge 11.485540560",
                "reported lower bound here is now $s(130) \\ge 11.485540560",
            ),
            (
                "the verified lower bound was then unchanged. The source st",
                "the verified lower bound is unchanged. The source st",
            ),
        ),
    ),
    131: (
        "11.564984",
        "1445623/125000",
        "2026-10-17",
        {
            "value": "11.4658560997",
            "exact_form": "1/2 + sqrt(131 - floor(sqrt(131)) + 1/4)",
            "evidence": ["E-karakus-strip-lower", "E-karakus-strip-measure-interval"],
        },
        "11545544735188575285759371528017/1000000000000000000000000000000",
        (
            (
                "reported lower bound here was previously $s(131) \\ge 11.545544735",
                "reported lower bound here is now $s(131) \\ge 11.545544735",
            ),
            (
                "the verified lower bound was then unchanged. The source st",
                "the verified lower bound is unchanged. The source st",
            ),
            (
                "ependently verified here was previously $11.465856$ from Karakuş",
                "ependently verified here is $11.465856$ from Karakuş",
            ),
        ),
    ),
    146: (
        "12.26668",
        "306667/25000",
        "2026-11-04",
        {
            "value": "12.24",
            "exact_form": "306/25",
            "evidence": ["E-wand125-linear-n145-1224-source-replay"],
        },
        "306/25",
        (),
    ),
    147: (
        "12.26682",
        "613341/50000",
        "2026-11-18",
        {
            "value": "12.24",
            "exact_form": "306/25",
            "evidence": ["E-wand125-linear-n145-1224-source-replay"],
        },
        "306/25",
        (
            (
                "the verified lower bound was previously $s(147) \\ge 306/25 = 12.",
                "the verified lower bound is $s(147) \\ge 306/25 = 12.",
            ),
        ),
    ),
}
T375_PARAGRAPH_RE = re.compile(
    r"\*\*External intake, 2026-12-07 \(T-375\)\.\*\*.*?"
    r"Earlier lower bounds remain retained as history\."
)


def _t375_lower_front_projection(n: int, held: dict[str, Any]) -> None:
    """Check T-375's front-matter lower adoption on 7 December 2026 and project it out."""
    value, exact, prior_sr, prior_vlb, prior_rlb_exact, _history = T375_LOWER_BY_N[n]
    assert held["source_reviewed"] == "2026-12-07"
    assert held["reported_lower_bound"]["exact_form"] == exact
    assert held["verified_lower_bound"] == {
        "value": value,
        "exact_form": exact,
        "evidence": ["E-de-winter-1060-lower-replay"],
    }
    assert all(held["evidence"].count(e) == 1 for e in T375_EVIDENCE)
    assert held["resources"].count(T375_RESOURCE) == 1
    held["source_reviewed"] = prior_sr
    held["verified_lower_bound"] = prior_vlb
    held["reported_lower_bound"] = {
        **held["reported_lower_bound"],
        "exact_form": prior_rlb_exact,
    }
    held["evidence"] = [e for e in held["evidence"] if e not in T375_EVIDENCE]
    held["resources"] = [r for r in held["resources"] if r != T375_RESOURCE]


def _t375_lower_body_projection(n: int, body: str) -> str:
    """Strip T-375's added paragraph and historical tense rewrites from the body."""
    _value, _exact, _prior_sr, _prior_vlb, _prior_rlb_exact, history = T375_LOWER_BY_N[n]
    matches = list(T375_PARAGRAPH_RE.finditer(body))
    assert len(matches) == 1, f"n={n}: expected 1 T-375 paragraph, got {len(matches)}"
    body = T375_PARAGRAPH_RE.sub("", body, count=1)
    for current, prior in history:
        assert body.count(current) == 1, f"n={n}: {current[:60]}"
        body = body.replace(current, prior, 1)
    return _flat(body)


def _t375_lower_projection(
    n: int, held: dict[str, Any], _wrote: dict[str, Any], body: str
) -> str:
    """Check T-375's lower adoption on 7 December 2026, then project back to the prior state."""
    _t375_lower_front_projection(n, held)
    return _t375_lower_body_projection(n, body)


T387_RESOURCE = {
    "key": "[de Winter issue 1042 public replay 2026-11-20]",
    "role": "lower-bound-proof",
    "local": "web/de-winter-1042-public-replay-2026-11-20",
    "url": "https://github.com/jlevy/squares/issues/1042",
    "retrieved": True,
}
T388_EVIDENCE = (
    "E-de-winter-1042-t180-conditional-report",
    "E-de-winter-1060-v0-conditional-report",
)
# Counts whose T-388 (10 Dec 2026) lower-bound registration occurred AFTER their latest
# upper-house adoption pass (so it is projected out during historical replay; 210 and 303
# were re-adopted on 14 Dec 2026 and already carry T-388 in their 2026-12-14 prior archive).
T388_LOWER_ADOPTED: frozenset[int] = frozenset(
    {
        *range(153, 158),
        *range(179, 184),
        *range(207, 212),
        *range(236, 241),
        *range(267, 273),
        *range(302, 309),
    }
    - {155, 210, 211, 271, 303, 304, 306, 308}
)
T388_PARAGRAPH_RE = re.compile(
    r"\*\*Joost de Winter’s `#1060` conditional lower bound, 10 December 2026\.\*\*.*?"
    r"and the verified lower bound is unchanged\."
)


def _t388_lower_front_projection(n: int, held: dict[str, Any], wrote: dict[str, Any]) -> None:
    """Check T-388's V0/C1 reported-lane adoption on 10 December 2026 and project it out."""
    assert held["reported_lower_bound"]["source_key"] == T375_RESOURCE["key"]
    assert held["reported_lower_bound"]["evidence"] == [
        "E-de-winter-1060-v0-conditional-report"
    ]
    assert all(held["evidence"].count(e) == 1 for e in T388_EVIDENCE), n
    assert held["resources"].count(T387_RESOURCE) == 1, n
    assert held["resources"].count(T375_RESOURCE) == 1, n
    held["reported_lower_bound"] = wrote["reported_lower_bound"]
    held["evidence"] = [e for e in held["evidence"] if e not in T388_EVIDENCE]
    held["resources"] = [
        r for r in held["resources"] if r not in (T387_RESOURCE, T375_RESOURCE)
    ]


def _t388_lower_body_projection(n: int, body: str) -> str:
    """Strip T-388's added paragraph and historical T-180 tense rewrite from the body."""
    matches = list(T388_PARAGRAPH_RE.finditer(body))
    assert len(matches) == 1, f"n={n}: expected 1 T-388 paragraph, got {len(matches)}"
    body = T388_PARAGRAPH_RE.sub("", body, count=1)
    body, cnt1 = re.subn(
        r"so the reported lower bound here was previously \$([0-9.]+)\$",
        rf"so the reported lower bound here is now $s({n}) \\ge \1$",
        body,
        count=1,
    )
    assert cnt1 == 1, f"n={n}: expected historical T-180 reported-lane rewrite"
    body, cnt2 = re.subn(
        r"no record of it has been replayed here, "
        r"so the verified lower bound was then unchanged\.",
        "no record of it has been replayed here, so the verified lower bound is unchanged.",
        body,
        count=1,
    )
    assert cnt2 == 1, f"n={n}: expected historical T-180 verified-lane rewrite"
    return _flat(body)


T395_RESOURCE = {
    "key": "[Karakuş half-integer lower 2026-12-12]",
    "local": "web/karakus-1228-review-2026-12-13",
    "url": "https://github.com/Hakkush-07/square-packing/tree/f87a04859c27c63857464c8253254f3d59316ed0",
    "role": "lower-bound-proof",
    "retrieved": True,
}
T396_RESOURCE = {
    "key": "[de Winter derived lower 2026-12-12]",
    "local": "web/de-winter-1222-review-2026-12-13",
    "url": "https://github.com/jlevy/squares/issues/1222",
    "role": "lower-bound-proof",
    "retrieved": True,
}
WAVE2A_T395_FINITE = frozenset({84, 127})
# Pre-Wave-2A (origin/main) source_reviewed for the 21 adopted houses updated by T-395 / T-396.
WAVE2A_PRIOR_SR: dict[int, str] = {
    84: "2026-12-07",
    126: "2026-12-07",
    # 127 was re-adopted on 19 December 2026 (T-430), so Wave 2A is already in its prior
    # archive.
    129: "2026-12-07",
    153: "2026-10-23",
    154: "2026-10-20",
    179: "2026-11-21",
    180: "2026-12-07",
    # 206 was re-adopted on 15 December 2026 (T-405), so Wave 2A is already in
    # its prior archive.
    207: "2026-10-23",
    208: "2026-10-17",
    236: "2026-10-19",
    237: "2026-11-12",
    238: "2026-10-17",
    267: "2026-10-14",
    268: "2026-11-20",
    269: "2026-11-13",
    270: "2026-12-07",
    302: "2026-10-23",
    # 303 was re-adopted on 14 December 2026 (T-401), so Wave 2A is already in
    # its prior archive; 304 was re-adopted on 28 December 2026 (T-575).
}
WAVE2A_T395_PARAGRAPH_RE = re.compile(
    r"\*\*External intake and Stage 4 review, 13 December 2026 "
    r"\(T-395, `V3/C3`, `S4`\)\.\*\*.*?"
    r"under Hakan Karakuş’s direction\."
)
WAVE2A_T396_PARAGRAPH_RE = re.compile(
    r"\*\*External intake and Stage 4 review, 13 December 2026 \(T-396, `V3/C3`\)\.\*\*.*?"
    r"under Joost de Winter’s direction\."
)


def _wave2a_lower_front_projection(n: int, held: dict[str, Any], wrote: dict[str, Any]) -> None:
    """Check Wave 2A's (13 Dec 2026, T-395 / T-396) lower adoption and project it back."""
    assert held["source_reviewed"] == "2026-12-13", n
    held["source_reviewed"] = WAVE2A_PRIOR_SR[n]
    if n == 126:
        assert held["verified_lower_bound"]["evidence"] == ["E-de-winter-1222-derived-verify"]
        held["verified_lower_bound"] = {
            "value": "11.24",
            "exact_form": "281/25",
            "evidence": ["E-grotex-1116-derived-lower-exact-verify"],
        }
        held["evidence"] = [
            e
            for e in held["evidence"]
            if e not in ("E-de-winter-1222-derived-report", "E-de-winter-1222-derived-verify")
        ]
        held["resources"] = [r for r in held["resources"] if r != T396_RESOURCE]
        return
    # T-395 updated both lower lanes on the remaining 20 adopted counts.
    expected_ev = (
        "E-karakus-1228-finite-r1185-replay"
        if n in WAVE2A_T395_FINITE
        else "E-karakus-1228-half-integer-replay"
    )
    assert held["verified_lower_bound"]["evidence"] == [expected_ev], n
    assert held["reported_lower_bound"]["source_key"] == T395_RESOURCE["key"], n
    assert held["reported_lower_bound"]["evidence"] == ["E-karakus-1228-half-integer-report"], n
    t395_evs = (
        "E-karakus-1228-half-integer-report",
        "E-karakus-1228-finite-r1185-replay",
        "E-karakus-1228-half-integer-replay",
    )
    held["evidence"] = [e for e in held["evidence"] if e not in t395_evs]
    held["resources"] = [r for r in held["resources"] if r != T395_RESOURCE]
    if n in T375_LOWER_BY_N:
        value, exact, _prior_sr, _prior_vlb, _prior_rlb_exact, _history = T375_LOWER_BY_N[n]
        held["verified_lower_bound"] = {
            "value": value,
            "exact_form": exact,
            "evidence": ["E-de-winter-1060-lower-replay"],
        }
        held["reported_lower_bound"] = {
            **held["reported_lower_bound"],
            "exact_form": exact,
            "source_key": T375_RESOURCE["key"],
            "evidence": ["E-de-winter-1060-lower-report"],
        }
    elif n in T388_LOWER_ADOPTED:
        held["verified_lower_bound"] = wrote["verified_lower_bound"]
        held["reported_lower_bound"] = {
            **held["reported_lower_bound"],
            "source_key": T375_RESOURCE["key"],
            "evidence": ["E-de-winter-1060-v0-conditional-report"],
        }
    else:
        # n = 127, 206: previously on Karakuş strip (verified) and T-180 (reported).
        held["verified_lower_bound"] = wrote["verified_lower_bound"]
        held["reported_lower_bound"] = wrote["reported_lower_bound"]


def _wave2a_lower_body_projection(n: int, body: str) -> str:
    """Strip Wave 2A's added paragraph and historical tense rewrites from the body."""
    if n == 126:
        assert len(WAVE2A_T396_PARAGRAPH_RE.findall(body)) == 1, n
        body = WAVE2A_T396_PARAGRAPH_RE.sub("", body, count=1)
        body = body.replace(
            "which previously raised the reported lower bound here to $s(126)",
            "so the reported lower bound here is now $s(126)",
        )
        body = body.replace(
            "28 November 2026) previously derived $s(126)",
            "28 November 2026) derives $s(126)",
        )
        body = body.replace(
            "The verified lower bound was previously $s(126) \\ge 281/25 = 11.24$",
            "The verified lower bound is $s(126) \\ge 281/25 = 11.24$",
        )
        return _flat(body)
    assert len(WAVE2A_T395_PARAGRAPH_RE.findall(body)) == 1, n
    body = WAVE2A_T395_PARAGRAPH_RE.sub("", body, count=1)
    body = body.replace(
        "previously reported $s(84) \\ge 9411/1000 = 9.411$",
        "reports $s(84) \\ge 9411/1000 = 9.411$",
    )
    body = body.replace(
        "(issue #1060, `T-375`, `V3/C3`, `S4`) previously raised both lower lanes to",
        "(issue #1060, `T-375`, `V3/C3`, `S4`) raises both lower lanes to",
    )
    body = body.replace(
        f"which previously raised the reported lower bound here to $s({n})",
        f"so the reported lower bound here is now $s({n})",
    )
    body = body.replace(
        "independently verified here was previously $",
        "independently verified here is $",
    )
    return _flat(body)


T403_RESOURCE = {
    "key": "[de Winter 220 lower bounds 2026-12-14]",
    "local": "web/de-winter-1246-review-2026-12-14",
    "url": (
        "https://github.com/JoostdeWinter/square-packing/tree/"
        "284c9ff0e939c6b0ef180048f1b8eb0e6d02d604"
    ),
    "role": "lower-bound-proof",
    "retrieved": True,
}
T403_PRIOR_SR: dict[int, str] = {
    29: "2026-12-07",
    68: "2026-12-07",
    70: "2026-12-07",
    84: "2026-12-13",
    86: "2026-12-07",
    90: "2026-12-07",
    102: "2026-12-07",
    103: "2026-12-07",
    105: "2026-12-07",
    108: "2026-12-07",
    109: "2026-12-07",
    # 110 was re-adopted on 23 December 2026 (T-460), so T-403 is already in its 2026-12-23
    # prior archive.
    123: "2026-12-07",
    126: "2026-12-13",
    # 127, 211, 232 were re-adopted on 19 December 2026 (T-430, T-435, T-431), so T-403
    # is already in their 2026-12-19 prior archive.
    129: "2026-12-13",
    130: "2026-12-07",
    131: "2026-12-07",
    132: "2026-12-07",
    146: "2026-12-07",
    147: "2026-12-07",
    153: "2026-12-13",
    154: "2026-12-13",
    # 155, 206, 271, 292, 306, 308 were re-adopted on 15 December 2026 (T-404..T-409),
    # so T-403 is already in their 2026-12-15 prior archive.
    156: "2026-12-07",
    157: "2026-11-11",
    172: "2026-11-21",
    175: "2026-11-05",
    176: "2026-10-16",
    179: "2026-12-13",
    180: "2026-12-13",
    181: "2026-10-17",
    182: "2026-12-07",
    183: "2026-10-19",
    199: "2026-12-14",
    202: "2026-11-22",
    204: "2026-12-07",
    207: "2026-12-13",
    208: "2026-12-13",
    209: "2026-12-07",
    210: "2026-12-14",
    227: "2026-10-22",
    228: "2026-12-07",
    229: "2026-12-07",
    234: "2026-12-07",
    236: "2026-12-13",
    237: "2026-12-13",
    238: "2026-12-13",
    239: "2026-10-17",
    240: "2026-12-07",
    241: "2026-10-15",
    258: "2026-10-23",
    259: "2026-11-21",
    260: "2026-12-07",
    261: "2026-12-14",
    262: "2026-11-18",
    263: "2026-11-22",
    264: "2026-12-11",
    267: "2026-12-13",
    268: "2026-12-13",
    269: "2026-12-13",
    270: "2026-12-13",
    272: "2026-12-07",
    273: "2026-12-07",
    293: "2026-11-05",
    # 295 was re-adopted on 28 December 2026 (T-574), so T-403 is already in its prior archive.
    297: "2026-12-07",
    298: "2026-12-11",
    299: "2026-12-07",
    302: "2026-12-13",
    303: "2026-12-14",
    # 304 was re-adopted on 28 December 2026 (T-575), so T-403 is already in its prior archive.
    305: "2026-11-23",
    307: "2026-12-07",
}
T403_PARAGRAPH_RE = re.compile(
    r"\*\*External intake and Stage 4 review, 15 December 2026 \(T-403, `V3/C3`\)\.\*\*.*?"
    r"Hakan Karakuş, and David Park\."
)


WAVE2B_RESOURCE = {
    "key": "[de Winter k2m7 15-18 and lower bounds 2026-12-18]",
    "role": "lower-bound-proof",
    "local": "web/de-winter-1325-review-2026-12-18",
    "url": "https://github.com/JoostdeWinter/square-packing/tree/294c1eb0da3b7df7a60ff53f1901b71c7c57aeb5/lower_bounds_dec18",
    "retrieved": True,
}
WAVE2A_RE_ADOPTED_DEC19 = frozenset({127, 211, 232, 271, 306, 308})
#: The counts whose last pass came after Wave 2B's lower adoption of 19 December 2026, so
#: that T-440 is already in the prior archive the writer is replayed from: 110, re-adopted
#: on 23 December 2026 (T-460), 72, first adopted on 27 December 2026 (T-532), and 295
#: (T-574) and 304 (T-575), re-adopted on 28 December 2026.
ADOPTED_AFTER_WAVE2B = frozenset({72, 110, 295, 304})
WAVE2B_PARAGRAPH_RE = re.compile(
    r"\*\*Lower bound raised, 19 December 2026 \(T-440, #1325\)\.\*\*.*?"
    r"review-2026-12-19-de-winter-1325-k2-minus-7-15-to-18-and-lower-bounds\.md\)\."
    r"(?:\s*Issue 1325 states that [^\n]+?trailer\.)?"
)


WAVE5A_N29_RESOURCE = {
    "key": "[de Winter n29 mark cover 2026-12-21]",
    "role": "lower-bound-proof",
    "local": "web/lower-bounds-1363-1373-review-2026-12-23",
    "url": "https://github.com/jlevy/squares/issues/1363",
    "retrieved": True,
}
WAVE5A_N29_PARAGRAPH_RE = re.compile(
    r"\*\*Lower bound raised, 23 December 2026 \(T-461, #1363\)\.\*\*.*?"
    r"trailer \(finding F4\)\."
)


WAVE5B_N29_RESOURCE: dict[str, Any] = {
    "key": "[Yubin Kim n29 n41 n42 lower 2026-12-23]",
    "role": "lower-bound-proof",
    "local": "web/lower-bounds-1363-1373-review-2026-12-23",
    "url": "https://github.com/ybkim95/squares-lower-bounds/tree/229359883bbc4fd1e2a89a4e670a36993d85f17f",
    "retrieved": True,
}
WAVE5B_T463_COUNTS: frozenset[int] = frozenset(
    {
        68,
        90,
        103,
        105,
        108,
        110,
        127,
        131,
        132,
        155,
        156,
        176,
        180,
        181,
        182,
        204,
        208,
        211,
        229,
        232,
        234,
        238,
        239,
        264,
        271,
        272,
        299,
        305,
        306,
        308,
    }
)
WAVE5B_T463_RESOURCE: dict[str, Any] = {
    "key": "[de Winter exact sides 30 counts 2026-12-23]",
    "role": "formal-certificate",
    "local": "web/de-winter-1385-review-2026-12-23",
    "url": "https://github.com/JoostdeWinter/square-packing/tree/f6ec49eba0703723670319d6638c524e2d33e554",
    "retrieved": True,
}


WAVE6_PR1_N90_PARAGRAPH_RE = re.compile(
    r"\*\*Lower bound raised, 27 December 2026 \(T-534, #1454\)\.\*\*.*?"
    r"review-2026-12-27-de-winter-1454-eight-lower-bounds\.md\)\."
)


def _wave6_pr1_n90_lower_front_projection(held: dict[str, Any]) -> None:
    """Check Wave 6 PR 1's (27 Dec 2026, T-534, #1454) n = 90 lower adoption."""
    assert held["source_reviewed"] == "2026-12-27", "n=90"
    held["source_reviewed"] = "2026-12-19"
    assert held["verified_lower_bound"]["evidence"] == ["E-de-winter-1454-lower-replay"], "n=90"
    assert (
        held["reported_lower_bound"]["source_key"]
        == "[de Winter eight lower bounds 2026-12-25]"
    ), "n=90"
    assert held["reported_lower_bound"]["evidence"] == ["E-de-winter-1454-lower-report"], "n=90"
    wave6_evs = ("E-de-winter-1454-lower-report", "E-de-winter-1454-lower-replay")
    held["evidence"] = [e for e in held["evidence"] if e not in wave6_evs]
    held["verified_lower_bound"] = {
        **held["verified_lower_bound"],
        "evidence": ["E-de-winter-1325-lower-replay"],
    }
    held["reported_lower_bound"] = {
        **held["reported_lower_bound"],
        "source_key": WAVE2B_RESOURCE["key"],
        "evidence": ["E-de-winter-1325-lower-report"],
    }


def _wave6_pr1_n90_lower_body_projection(body: str) -> str:
    """Strip Wave 6 PR 1's T-534 paragraph from n-090's body."""
    assert len(WAVE6_PR1_N90_PARAGRAPH_RE.findall(body)) == 1, "n=90"
    return _flat(WAVE6_PR1_N90_PARAGRAPH_RE.sub("", body, count=1))


def _wave6_pr2_n29_reported_front_projection(held: dict[str, Any]) -> None:
    """Check Wave 6 PR 2's (27 Dec 2026, T-552, #1463) n = 29 reported-lane registration."""
    assert held["source_reviewed"] == "2026-12-27", "n=29"
    held["source_reviewed"] = "2026-12-23"
    assert held["reported_status"] == "proved", "n=29"
    held["reported_status"] = "open"
    assert held["reported_lower_bound"]["source_key"] == "[FFMeat s29 exact Lean 2026-12-26]", (
        "n=29"
    )
    assert held["reported_lower_bound"]["evidence"] == ["E-ffmeat-1463-s29-lean-report"], "n=29"
    held["evidence"] = [e for e in held["evidence"] if e != "E-ffmeat-1463-s29-lean-report"]
    held["reported_lower_bound"] = {
        **held["reported_lower_bound"],
        "source_key": WAVE5B_N29_RESOURCE["key"],
        "evidence": ["E-yubin-kim-1373-lower-report"],
    }


def _wave5b_n29_lower_front_projection(held: dict[str, Any]) -> None:
    """Check Wave 5B's (23 Dec 2026, T-468) n = 29 reported lower-bound registration."""
    assert held["reported_lower_bound"]["source_key"] == WAVE5B_N29_RESOURCE["key"], "n=29"
    assert held["reported_lower_bound"]["evidence"] == ["E-yubin-kim-1373-lower-report"], "n=29"
    wave5b_evs = ("E-yubin-kim-1373-lower-report", "E-yubin-kim-1373-review-audit")
    held["evidence"] = [e for e in held["evidence"] if e not in wave5b_evs]
    held["resources"] = [r for r in held["resources"] if r != WAVE5B_N29_RESOURCE]
    held["reported_lower_bound"] = {
        **held["reported_lower_bound"],
        "source_key": WAVE5A_N29_RESOURCE["key"],
        "evidence": ["E-de-winter-1363-n29-report"],
    }


def _wave5b_t463_exact_front_projection(n: int, held: dict[str, Any]) -> None:
    """Check Wave 5B's (23 Dec 2026, T-463, #1385) exact-side evidence citations."""
    t463_evs = (
        "E-de-winter-1385-exact-sides-30-report",
        "E-de-winter-1385-exact-sides-30-replay",
    )
    for ev in t463_evs:
        assert held["evidence"].count(ev) == 1, f"n={n}: {ev} cited once"
    held["evidence"] = [e for e in held["evidence"] if e not in t463_evs]
    assert held["resources"].count(WAVE5B_T463_RESOURCE) == 1, (
        f"n={n}: T-463 resource cited once"
    )
    held["resources"] = [r for r in held["resources"] if r != WAVE5B_T463_RESOURCE]


def _wave5a_n29_lower_front_projection(held: dict[str, Any]) -> None:
    """Check Wave 5A's (23 Dec 2026, T-461) n = 29 lower adoption and project it back."""
    assert held["source_reviewed"] == "2026-12-23", "n=29"
    held["source_reviewed"] = "2026-12-19"
    assert held["verified_lower_bound"]["evidence"] == ["E-de-winter-1363-n29-replay"], "n=29"
    assert held["reported_lower_bound"]["source_key"] == WAVE5A_N29_RESOURCE["key"], "n=29"
    assert held["reported_lower_bound"]["evidence"] == ["E-de-winter-1363-n29-report"], "n=29"
    wave5a_evs = ("E-de-winter-1363-n29-report", "E-de-winter-1363-n29-replay")
    held["evidence"] = [e for e in held["evidence"] if e not in wave5a_evs]
    held["resources"] = [r for r in held["resources"] if r != WAVE5A_N29_RESOURCE]
    held["verified_lower_bound"] = {
        **held["verified_lower_bound"],
        "evidence": ["E-de-winter-1325-lower-replay"],
    }
    held["reported_lower_bound"] = {
        **held["reported_lower_bound"],
        "source_key": WAVE2B_RESOURCE["key"],
        "evidence": ["E-de-winter-1325-lower-report"],
    }


def _wave5a_n29_lower_body_projection(body: str) -> str:
    """Strip Wave 5A's T-461 paragraph from n-029's body."""
    assert len(WAVE5A_N29_PARAGRAPH_RE.findall(body)) == 1, "n=29"
    return _flat(WAVE5A_N29_PARAGRAPH_RE.sub("", body, count=1))


def _wave2b_lower_front_projection(n: int, held: dict[str, Any], wrote: dict[str, Any]) -> None:
    """Check Wave 2B's (19 Dec 2026, T-440) lower adoption and project it back."""
    assert held["source_reviewed"] == "2026-12-19", n
    held["source_reviewed"] = "2026-12-19" if n in WAVE2A_RE_ADOPTED_DEC19 else "2026-12-15"
    assert held["verified_lower_bound"]["evidence"] == ["E-de-winter-1325-lower-replay"], n
    assert held["reported_lower_bound"]["source_key"] == WAVE2B_RESOURCE["key"], n
    assert held["reported_lower_bound"]["evidence"] == ["E-de-winter-1325-lower-report"], n
    wave2b_evs = ("E-de-winter-1325-lower-report", "E-de-winter-1325-lower-replay")
    held["evidence"] = [e for e in held["evidence"] if e not in wave2b_evs]
    held["resources"] = [r for r in held["resources"] if r != WAVE2B_RESOURCE]
    if n in T403_PRIOR_SR:
        held["verified_lower_bound"] = {
            **held["verified_lower_bound"],
            "evidence": ["E-de-winter-1246-220-lower-replay"],
        }
        held["reported_lower_bound"] = {
            **held["reported_lower_bound"],
            "source_key": T403_RESOURCE["key"],
            "evidence": ["E-de-winter-1246-220-lower-report"],
        }
    else:
        held["verified_lower_bound"] = wrote["verified_lower_bound"]
        held["reported_lower_bound"] = wrote["reported_lower_bound"]


def _wave2b_lower_body_projection(n: int, body: str) -> str:
    """Strip Wave 2B's T-440 paragraph from the body."""
    assert len(WAVE2B_PARAGRAPH_RE.findall(body)) == 1, n
    return _flat(WAVE2B_PARAGRAPH_RE.sub("", body, count=1))


def _t403_lower_front_projection(n: int, held: dict[str, Any], wrote: dict[str, Any]) -> None:
    """Check Wave 3B's (15 Dec 2026, T-403) lower adoption and project it back."""
    assert held["source_reviewed"] == "2026-12-15", n
    held["source_reviewed"] = T403_PRIOR_SR[n]
    assert held["verified_lower_bound"]["evidence"] == ["E-de-winter-1246-220-lower-replay"], n
    assert held["reported_lower_bound"]["source_key"] == T403_RESOURCE["key"], n
    assert held["reported_lower_bound"]["evidence"] == ["E-de-winter-1246-220-lower-report"], n
    t403_evs = (
        "E-de-winter-1246-220-lower-report",
        "E-de-winter-1246-220-lower-replay",
        "E-de-winter-1246-220-review-independent",
    )
    held["evidence"] = [e for e in held["evidence"] if e not in t403_evs]
    held["resources"] = [r for r in held["resources"] if r != T403_RESOURCE]
    if n in WAVE2A_PRIOR_SR:
        if n == 126:
            held["verified_lower_bound"] = {
                "value": "11.24",
                "exact_form": "281/25",
                "evidence": ["E-de-winter-1222-derived-verify"],
            }
        else:
            ev = (
                "E-karakus-1228-finite-r1185-replay"
                if n in WAVE2A_T395_FINITE
                else "E-karakus-1228-half-integer-replay"
            )
            held["verified_lower_bound"] = {
                **held["verified_lower_bound"],
                "evidence": [ev],
            }
            held["reported_lower_bound"] = {
                **held["reported_lower_bound"],
                "source_key": T395_RESOURCE["key"],
                "evidence": ["E-karakus-1228-half-integer-report"],
            }
    elif n in T375_LOWER_BY_N:
        value, exact, _prior_sr, _prior_vlb, _prior_rlb_exact, _history = T375_LOWER_BY_N[n]
        held["verified_lower_bound"] = {
            "value": value,
            "exact_form": exact,
            "evidence": ["E-de-winter-1060-lower-replay"],
        }
        held["reported_lower_bound"] = {
            **held["reported_lower_bound"],
            "value": value,
            "exact_form": exact,
            "source_key": T375_RESOURCE["key"],
            "evidence": ["E-de-winter-1060-lower-report"],
        }
    elif n in T388_LOWER_ADOPTED:
        held["verified_lower_bound"] = wrote["verified_lower_bound"]
        held["reported_lower_bound"] = {
            **held["reported_lower_bound"],
            "source_key": T375_RESOURCE["key"],
            "evidence": ["E-de-winter-1060-v0-conditional-report"],
        }
    elif n == 132:
        held["verified_lower_bound"] = {
            "value": "11.6518905809",
            "exact_form": "116518905809/10000000000",
            "evidence": ["E-de-winter-1134-cut-lower-replay"],
        }
        held["reported_lower_bound"] = {
            **held["reported_lower_bound"],
            "value": "11.6518905809",
            "exact_form": "116518905809/10000000000",
            "evidence": ["E-de-winter-1134-cut-lower-report"],
        }
    else:
        held["verified_lower_bound"] = wrote["verified_lower_bound"]
        held["reported_lower_bound"] = wrote["reported_lower_bound"]


def _t403_lower_body_projection(n: int, body: str) -> str:
    """Strip Wave 3B's T-403 paragraph and historical tense rewrites from the body."""
    assert len(T403_PARAGRAPH_RE.findall(body)) == 1, n
    body = T403_PARAGRAPH_RE.sub("", body, count=1)
    if n not in WAVE2A_PRIOR_SR:
        body = body.replace(
            "(issue #1060, `T-375`, `V3/C3`, `S4`) previously raised both lower lanes to",
            "(issue #1060, `T-375`, `V3/C3`, `S4`) raises both lower lanes to",
        )
    if n not in T375_LOWER_BY_N and n not in T388_LOWER_ADOPTED:
        body = body.replace(
            f"lower bound here was previously $s({n})",
            f"lower bound here is now $s({n})",
        )
    t403_unchanged_rewrite = frozenset({29, 68, 70, 86, 109, 126, 127, 206})
    if n in t403_unchanged_rewrite or (
        n not in T375_LOWER_BY_N
        and n not in T388_LOWER_ADOPTED
        and n not in WAVE2A_PRIOR_SR
        and n not in (210, 303)
    ):
        body = body.replace(
            "verified lower bound was then unchanged.",
            "verified lower bound is unchanged.",
        )
    if n not in WAVE2A_PRIOR_SR and n not in T375_LOWER_BY_N:
        body = body.replace(
            "independently verified here was previously $",
            "independently verified here is $",
        )
    body = body.replace("\\- floor(sqrt(N))", "- floor(sqrt(N))")
    body = body.replace("\\+ 1/4).", "+ 1/4).")
    return _flat(body)


def test_the_writer_rebuilds_every_adopted_record_from_its_prior_state(
    replayed: list[adopt.Move],
) -> None:
    """Replaying `rewrite` on each record as its last pass read it gives the committed one.

    What the writer owns is compared: its front-matter keys, its opening paragraph and
    certificate section, and the rest of the body, which it marks as history, with
    whitespace collapsed, since flowmark rewraps it. The verifier table and the rigidity
    scope are refreshed by their own tools. A count adopted twice is replayed from the
    record the earlier pass left (`adopt_houses.before_last_pass`). A writer that ran
    after the adoption is replayed after it: `apply_closed_form`, of 14 October 2026,
    raises the reported lower lane, adds its evidence, resource and paragraph, and moves
    `source_reviewed` no earlier. The later lower adoptions, n108's fine-net bound of 18
    October, n68's and n84's of 19 October, n146's linear bound (T-179) of 4 November,
    n29's fine-net bound (T-132) of the pass of 17 November and n132's cut-and-insert
    bound (T-362) of 7 December, are checked explicitly and projected out before this
    historical upper-layer comparison, as is a registration pending adoption entered
    after the count's last pass (`LATER_PENDING_REPORTS`) and a citation added after it
    (`LATER_CITATIONS`).
    """
    assert [move.n for move in replayed] == sorted(houses.ADOPTED)
    body_mismatches = []
    for move in replayed:
        assert move.house.result == houses.ADOPTED[move.n]
        committed = select.case_path(move.n).read_text(encoding="utf-8")
        # The closed-form paragraph precedes the house-adoption paragraphs; n108's
        # later fine-net introduction precedes it. Its historical replay follows each
        # pass, including 15 October, which read records it had already raised.
        written = closed_form.replay(move.n, adopt.rewrite(move))
        for old, new in LATER_FINDERS:
            written = written.replace(old, new)
        held, wrote = _front(committed), _front(written)
        if move.n in WAVE5B_T463_COUNTS:
            _wave5b_t463_exact_front_projection(move.n, held)
        if move.n == 90:
            _wave6_pr1_n90_lower_front_projection(held)
        if move.n == 29:
            _wave6_pr2_n29_reported_front_projection(held)
            _wave5b_n29_lower_front_projection(held)
            _wave5a_n29_lower_front_projection(held)
        if move.n not in ADOPTED_AFTER_WAVE2B:
            _wave2b_lower_front_projection(move.n, held, wrote)
        if move.n in T403_PRIOR_SR:
            _t403_lower_front_projection(move.n, held, wrote)
        if move.n in WAVE2A_PRIOR_SR:
            _wave2a_lower_front_projection(move.n, held, wrote)
        if move.n in T375_LOWER_BY_N:
            _t375_lower_front_projection(move.n, held)
        if move.n in T388_LOWER_ADOPTED:
            _t388_lower_front_projection(move.n, held, wrote)
        if (move.n, move.house.result) in LATER_PENDING_REPORTS:
            committed = _later_pending_projection((move.n, move.house.result), held, committed)
        if (move.n, move.house.result) in LATER_CITATIONS:
            _later_citation_projection((move.n, move.house.result), held)
        historical_body = _body(committed)
        if move.n == 90:
            historical_body = _wave6_pr1_n90_lower_body_projection(historical_body)
        if move.n == 29:
            historical_body = _wave5a_n29_lower_body_projection(historical_body)
        if move.n not in ADOPTED_AFTER_WAVE2B:
            historical_body = _wave2b_lower_body_projection(move.n, historical_body)
        if move.n in T403_PRIOR_SR:
            historical_body = _t403_lower_body_projection(move.n, historical_body)
        if move.n in WAVE2A_PRIOR_SR:
            historical_body = _wave2a_lower_body_projection(move.n, historical_body)
        if (move.n, move.house.result) in LATER_HISTORY_REWRITES:
            historical_body = _later_rewrite_projection(
                (move.n, move.house.result), historical_body
            )
        if move.n in T375_LOWER_BY_N:
            historical_body = _t375_lower_body_projection(move.n, historical_body)
        if move.n in T388_LOWER_ADOPTED:
            historical_body = _t388_lower_body_projection(move.n, historical_body)
        if move.n == 108:
            historical_body = _n108_later_lower_projection(held, wrote, historical_body)
        elif move.n in FINE_NET_LOWER_19_OCTOBER:
            historical_body = _fine_net_lower_projection(move.n, held, wrote, historical_body)
        elif move.n == 146:
            historical_body = _t179_lower_projection(held, wrote, historical_body)
        elif move.n == 29:
            historical_body = _t132_lower_projection(held, wrote, historical_body)
        elif move.n == 132:
            historical_body = _t362_lower_projection(held, wrote, historical_body)
        elif move.n in T365_LOWER_BY_N:
            historical_body = _t365_lower_projection(move.n, held, wrote, historical_body)
        for key in OWNED:
            assert held.get(key) == wrote.get(key), f"n={move.n}: packing.{key}"
        body = _flat(committed.split("---\n", 2)[2])
        assert _flat(adopt.opening(move)) in body, f"n={move.n}: opening paragraph"
        assert _flat(adopt.section(move)) in body, f"n={move.n}: certificate section"
        if move.n not in adopt.HAND_MARKED and historical_body != _body(written):
            body_mismatches.append(move.n)
    assert not body_mismatches, f"the body as history differs at n={body_mismatches}"


#: A synthetic later pass, its review and its source: n = 84 adopted again after T-174.
LATER_DAY, REVIEWED, PUBLISHED = "2026-11-03", "2026-11-02", "2025-12-31"


def _readopted(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, replayed: list[adopt.Move]
) -> tuple[adopt.Move, str, adopt.Move]:
    """n = 84 as its latest pass wrote it, and a move to T-900 on a later day.

    T-900 sits a millionth below T-174 with a source of its own in a copy of the coverage
    register; the later day is a pass of its own in `upper_bound_houses.LATER_PASSES`.
    """
    first = next(move for move in replayed if move.n == 84)
    written = adopt.rewrite(first)
    monkeypatch.setitem(houses.LATER_PASSES, LATER_DAY, frozenset({84}))
    house = select.Candidate(
        result="T-900",
        n=84,
        side=adopt.rational(first.side) - Fraction(1, 10**6),
        source_key="[new]",
        published=PUBLISHED,
        report_evidence=("E-new",),
        confirming_evidence=("E-new-replay",),
        regularizes=None,
    )
    monkeypatch.setitem(
        adopt.RESULTS,
        "T-900",
        adopt.Prose(author="A. Finder", reported="on no issue", producer_route=False, ai=""),
    )
    review = {"path": "docs/review-t900.md", "verdict": "accepted", "date": REVIEWED}
    entry = {
        "id": "T-900",
        "scope": {"n_values": [84]},
        "evidence": ["E-new", "E-new-replay"],
        "reviews": [review],
    }
    register = (*adopt._register(), entry)  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
    monkeypatch.setattr(adopt, "_register", lambda: register)
    bibliography = {**adopt._bibliography(), "[new]": {"dated": PUBLISHED}}  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
    monkeypatch.setattr(adopt, "_bibliography", lambda: bibliography)
    source = "- id: new\n  source_key: '[new]'\n  url: https://example.invalid/new\n"
    text = adopt.COVERAGE.read_text(encoding="utf-8").replace(
        "\nsources:\n", f"\nsources:\n{source}  scope:\n    n_values: [84]\n", 1
    )
    monkeypatch.setattr(adopt, "COVERAGE", tmp_path / "source-coverage.yaml")
    adopt.COVERAGE.write_text(text, encoding="utf-8")
    case = select.parse_case(84, written)
    selection = select.Selection(
        n=84, case=case, house=house, candidates=(house, *first.selection.candidates)
    )
    packing = _front(written)
    return first, written, adopt.Move(selection, house, packing, written)


def test_a_count_adopted_again_on_a_later_day_has_one_current_house(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, replayed: list[adopt.Move]
) -> None:
    """A third adoption of a count reads as one current house and dated history.

    The earlier pass's paragraph, section and verified statement say until when they
    held; its house becomes a note from its day until this one; the review's date, the
    found year and `source_reviewed` come from the record; and the prose check passes.
    """
    from devtools import check_case_prose  # noqa: PLC0415

    first, written, again = _readopted(tmp_path, monkeypatch, replayed)
    before = _front(written)["reported_upper_bound"]
    record = adopt.rewrite(again)
    body = _flat(record.split("---\n", 2)[2])
    assert body.count("is now this case’s house") == 1
    assert body.count("**House adoption, ") == 3
    title = body.index("— open")
    assert body.index("**House adoption, 3 November 2026.**") == title + len("— open ")
    assert (
        "**House adoption, 11 October 2026.** Francisco Couzo’s refinement of Ryan Xu’s "
        "packing (T-130) was this case’s house until 17 October 2026:"
    ) in body
    assert "packing (T-174) was this case’s house until 3 November 2026:" in body
    assert "the verified upper bound until 3 November 2026: confirmed," in body
    assert "[review of 2 November 2026](../../docs/review-t900.md)" in body
    packing = _front(record)
    assert packing["source_reviewed"] == LATER_DAY
    assert packing["reported_upper_bound"]["found_year"] == 2025
    notes = [note["claim"] for note in packing["priority_notes"]]
    assert notes[:-1] == [note["claim"] for note in _front(written)["priority_notes"]]
    assert notes[-2].endswith(
        "the case’s ceiling from 11 October 2026 until 17 October 2026; its certificate "
        "and replay remain retained."
    )
    assert notes[-1] == (
        f"Earlier house {before['value']} from {before['source_key']}, the case’s ceiling "
        "from 17 October 2026 until 3 November 2026; its certificate and replay remain "
        "retained."
    )
    path = tmp_path / "n-084.md"
    path.write_text(record, encoding="utf-8")
    assert check_case_prose.check_case_file(path) == []
    assert adopt.adopted(dataclasses.replace(again, packing=packing))
    assert not adopt.adopted(dataclasses.replace(first, packing=packing))


def test_a_house_of_an_earlier_finders_packing_keeps_the_finders_year(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, replayed: list[adopt.Move]
) -> None:
    """The reported lane's year is the packing's: the house's own year unless its credit
    names an earlier one, as at 29, where PingYou Ltd's certificate of 2026 is of Thomas
    Schadt's packing of 2025 (review A's A7 of #661). The synthetic later house at 84
    takes its own year, published in 2025, unless its credit says otherwise (review C10)."""
    assert all(c.found_year is None for n, c in adopt.CREDITS.items() if n != 29)
    _, _, again = _readopted(tmp_path, monkeypatch, replayed)
    assert adopt.reported_bound(again)["found_year"] == date.fromisoformat(PUBLISHED).year
    earlier = dataclasses.replace(adopt.CREDITS[84], found_year=2019)
    monkeypatch.setitem(adopt.CREDITS, 84, earlier)
    assert adopt.reported_bound(again)["found_year"] == 2019
    at29 = next(move for move in replayed if move.n == 29)
    assert date.fromisoformat(at29.house.published).year == 2026
    assert adopt.reported_bound(at29)["found_year"] == 2025 == adopt.CREDITS[29].found_year
    lane = _front(select.case_path(29).read_text(encoding="utf-8"))["reported_upper_bound"]
    assert lane["found_by"] == list(adopt.CREDITS[29].found_by)
    assert lane["found_year"] == 2025


def test_a_house_that_is_the_replaced_packing_keeps_what_the_record_knew_of_it(
    replayed: list[adopt.Move],
) -> None:
    """At 29 the house is the catalogue's packing measured pose for pose, no square turned
    beyond 1e-9 degrees (T-195's regularization of T-009), so the reported lane keeps the
    packing's facts: analytically optimized, found by simulated annealing, its six tilt
    angles, which the certificate reach reads for its cap. No other credit says so, and a
    house of another packing knows none of them (review C6 of #661)."""
    assert [n for n, c in adopt.CREDITS.items() if c.same_packing] == [29]
    at29 = next(move for move in replayed if move.n == 29)
    replaced = at29.packing["reported_upper_bound"]
    written = adopt.reported_bound(at29)
    for field in adopt.PACKING_FACTS:
        assert written[field] == replaced[field], field
    assert written["construction_method"] == "simulated-annealing"
    assert len(written["tilt_angles_deg"]) == 6
    (t195,) = (entry for entry in adopt._register() if entry["id"] == "T-195")  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
    (item,) = t195["regularizations"]
    assert item["of"] == "T-009"
    assert item["identity"]["basis"] == "measured"
    assert float(item["identity"]["max_turn_deg"]) < 1e-9
    other = next(move for move in replayed if move.n == 84)
    assert adopt.reported_bound(other)["construction_method"] == "unknown"


def test_a_credits_stated_construction_is_the_schemas_and_reaches_the_case() -> None:
    """A credit that states how its house's packing was built names a value the case
    schema's `construction_method` enum admits, and the case record carries it. (T-284/T-285
    held `extension` at 199 until T-399 replaced it with a new arrangement on 14 December
    2026.)"""
    schema = safe_load((select.FRONTIER / "square-packing-case.schema.yaml").read_text())
    stated = {n: c.construction for n, c in adopt.CREDITS.items() if c.construction is not None}
    assert stated == {}
    assert set(stated.values()) <= set(_enum(schema, "construction_method"))
    for n, method in stated.items():
        lane = _front(select.case_path(n).read_text(encoding="utf-8"))["reported_upper_bound"]
        assert lane["construction_method"] == method


def _enum(schema: object, field: str) -> list[str]:
    """The `enum` of the first property named `field` anywhere in a schema."""
    if isinstance(schema, dict):
        node = cast("dict[str, Any]", schema)
        found = node.get(field)
        if isinstance(found, dict) and "enum" in found:
            return list(cast("dict[str, list[str]]", found)["enum"])
        for value in node.values():
            if values := _enum(value, field):
                return values
    if isinstance(schema, list):
        for value in cast("list[object]", schema):
            if values := _enum(value, field):
                return values
    return []


@pytest.mark.parametrize(
    ("n", "printed", "prior_exact", "expected_margin"),
    [
        (
            84,
            "9.6979347990149214",
            Fraction(9697934799014921307163820128651, 10**30),
            "9.70e-20",
        ),
    ],
)
def test_equal_prior_displays_keep_the_exact_margin_separate_from_the_display_gap(
    replayed: list[adopt.Move],
    n: int,
    printed: str,
    prior_exact: Fraction,
    expected_margin: str,
) -> None:
    """Equal reported/verified prints still round away from the old exact certificate.

    At 84 the display gap is much larger than the genuine improvement (C1 of #665), so
    neither the new outward display nor the old print is its exact endpoint. 105, its
    first case, left when the adoption of 23 October 2026 moved it to T-229, 5.18e-12
    below T-174's side, and 272, its second, when the pass of 18 November 2026 moved it to
    T-322, 8.53e-5 below T-174's side, so the passes they replay now are no padding.
    """
    move = next(move for move in replayed if move.n == n)
    reported = move.packing["reported_upper_bound"]
    verified = move.packing["verified_upper_bound"]
    assert reported["value"] == verified["value"] == printed
    assert Fraction(str(reported["exact_form"])) == prior_exact
    assert Fraction(str(verified["exact_form"])) == prior_exact
    assert Fraction(printed) != prior_exact
    margin = prior_exact - adopt.rational(move.side)
    assert margin == move.selection.margin > 0
    rounded = Decimal(expected_margin)
    last_place = Fraction(Decimal(1).scaleb(int(rounded.as_tuple().exponent)))
    assert abs(Fraction(rounded) - margin) <= last_place / 2
    assert abs(Fraction(printed) - adopt.rational(move.side) - Fraction(rounded)) > last_place
    assert Fraction(str(adopt.reported_bound(move)["value"])) >= move.side
    opening = _flat(adopt.opening(move))
    assert "upper bound, rounded outward from its exact side." in opening
    assert (
        "The exact certificate side improves the previous verified exact side "
        f"by about `{expected_margin}`."
    ) in opening
    assert f"The earlier ceiling, displayed outward as ${printed}$ from" in opening
    assert f"`{expected_margin}` below the ceiling" not in opening


def test_an_opening_only_refresh_keeps_later_lower_bound_evidence_and_prose(
    replayed: list[adopt.Move], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The T216 lower adoption at 108 survives an upper-layer wording correction."""
    move = next(move for move in replayed if move.n == 108)
    committed = select.case_path(108).read_text(encoding="utf-8")
    marker = f"**House adoption, {adopt.day_words(108)}.**"
    old_before, old_after = committed.split(marker, 1)
    path = tmp_path / "n-108.md"
    path.write_text(old_before + marker + " Stale opening.\n\n" + old_after.split("\n\n", 1)[1])
    monkeypatch.setattr(adopt, "replay_plan", lambda: [move])
    monkeypatch.setattr(select, "case_path", lambda _n: path)
    monkeypatch.setattr(adopt, "COVERAGE", _coverage_copy(tmp_path))
    assert adopt.main(["--refresh-openings"]) == 0
    refreshed = path.read_text()
    assert _front(refreshed) == _front(committed)
    new_before, new_after = refreshed.split(marker, 1)
    assert new_before == old_before
    assert new_after.split("\n\n", 1)[1] == old_after.split("\n\n", 1)[1]
    assert _flat(marker + new_after.split("\n\n", 1)[0]) == _flat(adopt.opening(move))
    refreshed_front = _front(refreshed)
    replayed_front = _front(adopt.replayed_text(move))
    _wave5b_t463_exact_front_projection(108, refreshed_front)
    _wave2b_lower_front_projection(108, refreshed_front, replayed_front)
    _t403_lower_front_projection(108, refreshed_front, replayed_front)
    refreshed_body = _wave2b_lower_body_projection(108, _body(refreshed))
    refreshed_body = _t403_lower_body_projection(108, refreshed_body)
    refreshed_body = _t375_lower_projection(
        108, refreshed_front, replayed_front, refreshed_body
    )
    _n108_later_lower_projection(refreshed_front, replayed_front, refreshed_body)
    assert adopt.refreshed_opening(move, refreshed) == refreshed


def test_a_full_refresh_refuses_a_later_lower_layer_before_writing_any_record(
    replayed: list[adopt.Move], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An earlier pending opening cannot publish before n108's ownership check fails."""
    moves = [move for move in replayed if move.n in (29, 108)]
    assert [move.n for move in moves] == [29, 108]
    originals = {}
    for move in moves:
        text = select.case_path(move.n).read_text(encoding="utf-8")
        if move.n == 29:
            marker = f"**House adoption, {adopt.day_words(29)}.**"
            before, after = text.split(marker, 1)
            text = before + marker + " Stale opening.\n\n" + after.split("\n\n", 1)[1]
        path = tmp_path / f"n-{move.n:03d}.md"
        path.write_text(text)
        originals[path] = path.read_bytes()
    monkeypatch.setattr(adopt, "replay_plan", lambda: moves)
    monkeypatch.setattr(select, "case_path", lambda n: tmp_path / f"n-{n:03d}.md")
    assert adopt.main(["--refresh"]) == 1
    assert {path: path.read_bytes() for path in originals} == originals


def test_a_refresh_limited_to_named_counts_leaves_the_others_unread(
    replayed: list[adopt.Move], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`--refresh --n` writes the named records and does not replay n108's later layer,
    which the full refresh refuses (review A1 of #692). The named record is n = 175's:
    n = 153's was until T-388 raised its reported lower lane on 10 December 2026 (as
    n = 70's was until T-375 raised its lower lanes on 7 December 2026 and n = 29's was
    until T-132 raised its lower lanes in the pass of 17 November 2026), and its full
    refresh now refuses that later layer as n108's does."""
    moves = [move for move in replayed if move.n in (108, 175)]
    marker = f"**House adoption, {adopt.day_words(175)}.**"
    paths = {}
    for move in moves:
        # Since 15 December 2026, T-403 (#1246) added a later lower-bound layer to every
        # adopted house; give n = 175 its pre-T-403 adopted text while n = 108 keeps its
        # live committed text with later lower-bound layers.
        text = (
            adopt.replayed_text(move)
            if move.n == 175
            else select.case_path(move.n).read_text(encoding="utf-8")
        )
        if move.n == 175:
            before, after = text.split(marker, 1)
            text = before + marker + " Stale opening.\n\n" + after.split("\n\n", 1)[1]
        paths[move.n] = tmp_path / f"n-{move.n:03d}.md"
        paths[move.n].write_text(text)
    untouched = paths[108].read_bytes()
    monkeypatch.setattr(adopt, "replay_plan", lambda: moves)
    monkeypatch.setattr(adopt, "held_counts", lambda: [108])
    monkeypatch.setattr(select, "case_path", lambda n: tmp_path / f"n-{n:03d}.md")
    monkeypatch.setattr(adopt, "COVERAGE", _coverage_copy(tmp_path))
    assert adopt.main(["--refresh", "--n", "175"]) == 0
    assert "Stale opening." not in paths[175].read_text()
    assert _flat(adopt.opening(moves[1])) in _flat(paths[175].read_text())
    assert paths[108].read_bytes() == untouched
    with pytest.raises(SystemExit):
        adopt.main(["--check", "--n", "175"])


def _coverage_copy(directory: Path) -> Path:
    """A copy of the coverage register, so that a refresh under test writes no real file."""
    path = directory / "source-coverage.yaml"
    path.write_bytes(adopt.COVERAGE.read_bytes())
    return path


def test_a_refresh_brings_each_override_reason_to_the_writers_and_check_holds_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An adopted count's selected override says the smallest validated side, since T-223
    at V0/C0 lies below the house best packing at 260 (review B1 of #704). A reason in the
    earlier wording fails `--check`, and a refresh rewrites it with the writer's dump."""
    committed = adopt.COVERAGE.read_text(encoding="utf-8")
    reason = adopt.override_reason(260, houses.ADOPTED[260])
    assert reason.startswith("The smallest validated exact side the register holds")
    (entry,) = [e for e in safe_load(committed)["selected_overrides"] if e["n"] == 260]
    assert entry["reason"] == reason
    earlier = ("smallest validated exact", "smallest exact")
    head, tail = committed.split("\n- n: 260\n", 1)
    stale = head + "\n- n: 260\n" + tail.replace(*earlier, 1)
    (entry,) = [e for e in safe_load(stale)["selected_overrides"] if e["n"] == 260]
    assert entry["reason"] == reason.replace(*earlier)
    path = _coverage_copy(tmp_path)
    path.write_text(stale, encoding="utf-8")
    monkeypatch.setattr(adopt, "COVERAGE", path)
    assert [problem for problem in adopt.check() if "reason" in problem] == [
        (
            "n=260: the selected override's reason is not what the writer writes "
            "(`--refresh-openings` rewrites it)"
        )
    ]
    assert adopt.reworded(stale, counts=[227]) == (stale, [])
    assert adopt.reworded(stale) == (committed, [260])
    monkeypatch.setattr(adopt, "replay_plan", list)
    monkeypatch.setattr(adopt, "held_counts", list)
    assert adopt.main(["--refresh-openings"]) == 0
    assert path.read_text(encoding="utf-8") == committed
    assert adopt.check() == []


def test_an_adoption_marks_a_registration_pending_adoption_as_history() -> None:
    """The intake of 18 October 2026 wrote a fixed-form "pending adoption" paragraph for
    each report it registered at V0/C0; the adoption that moves the house marks it, and a
    sentence after it naming a report pending adoption, as history (review A1 of #692).
    155 is marked by hand (`HAND_MARKED`); 229 is the writer's, and so are 227 and 260,
    which the pass of 20 October 2026 adopted (T-196); the dated sentences after de Winter's
    paragraph there, on the replay and Couzo's later reports, are in the past tense. At 260
    the pass of 21 October 2026 adopted issue 678's certificate (T-223) and marked Couzo's
    paragraph, written in #704's form that names the house best packing in parentheses
    (review A1 of #706). At 204 the pass of 20 October 2026 marked #701's paragraph, whose
    last sentence ends at the drawing."""
    stale = (
        "Reported certificate pending adoption",
        "This V0/C0 registration leaves both case upper lanes",
        "Rigidity and arrangement notes below describe that retained house.",
    )
    history = (
        "Its V0/C0 registration left both case upper lanes, the house witness and its "
        "drawing unchanged until the house adoption of 19 October 2026, and until then the "
        "rigidity and arrangement notes below described that retained house."
    )
    for n, reported in ((155, "2026-10-17"), (229, "2026-10-18")):
        body = _flat(select.case_path(n).read_text(encoding="utf-8").split("---\n", 2)[2])
        assert not [words for words in stale if words in body], n
        opening = f"**Reported certificate, {reported}.** Evan Daniel reported a {n}-square"
        assert opening in body, n
        assert history in body, n
    body229 = _flat(select.case_path(229).read_text(encoding="utf-8"))
    assert "the latest registered report, pending adoption until 19 October 2026." in body229
    # The T-155 view's dated paragraph off T-101's side is history from the same pass.
    assert (
        "the verified upper bound until 19 October 2026 (T-155), which the record printed as "
        "$15.65685424949239$." in body229
    )
    assert "which the record still prints" not in body229
    for n in (227, 260):
        body = _flat(select.case_path(n).read_text(encoding="utf-8").split("---\n", 2)[2])
        assert not [words for words in stale if words in body], n
        opening = f"**Reported certificate, 2026-10-17.** Joost de Winter reported a {n}-square"
        assert opening in body, n
        assert history.replace("19 October", "20 October") in body, n
        assert "which raised T-196 to V3/C3" in body, n
    body260 = _flat(select.case_path(260).read_text(encoding="utf-8").split("---\n", 2)[2])
    assert "Francisco Couzo reported a 260-square certificate" in body260
    assert "Before its review, the exact rational side was registered at V0/C0" in body260
    assert (
        "Until the adoption of 21 October 2026, both case upper lanes, the house best packing "
        "(Joost de Winter’s T-196) and its drawing stayed as they were, and the rigidity and "
        "arrangement notes below described that packing." in body260
    )
    assert "Until separate Stage 4 review and adoption" not in body260
    assert "stay as they were" not in body260
    # 204's paragraph (#701's A6) ends its last sentence at the drawing, with no rigidity or
    # arrangement note to describe; the adoption of 20 October 2026 marks it the same way.
    body204 = _flat(select.case_path(204).read_text(encoding="utf-8").split("---\n", 2)[2])
    assert not [words for words in stale if words in body204]
    assert "Francisco Couzo reported a 204-square certificate" in body204
    assert "Before its review, the exact rational side was registered at V0/C0" in body204
    assert (
        "Until the adoption of 20 October 2026, both case upper lanes, the house best packing "
        "and its drawing stayed as they were." in body204
    )
    assert "Until separate Stage 4 review and adoption" not in body204
    body109 = _flat(select.case_path(109).read_text(encoding="utf-8"))
    assert "**Earlier staging, 21 November 2026.**" in body109
    assert (
        "The case kept its previous house until T-335’s adoption on 21 November 2026" in body109
    )
    assert "The case keeps its house until the adoption" not in body109
    body305 = _flat(select.case_path(305).read_text(encoding="utf-8"))
    assert "**Earlier staging, 21 November 2026.**" in body305
    assert "The case moved to T-336’s side on 21 November 2026" in body305
    assert "**Pending house adoption, 21 November 2026.**" not in body305
    assert "Both required strong drawing runs remain part" not in body305


def test_each_count_of_one_result_states_its_own_lineage() -> None:
    """T-223's two counts have different seeds and measurements, so each record states its
    own (`Prose.lineage_at`, review A4 of #706): 204 the review's measurement against
    T-186's packing, 260 the 20 October review's against de Winter's seed."""
    assert set(adopt.RESULTS["T-223"].lineage_at or {}) == {204, 260}
    body204 = _flat(select.case_path(204).read_text(encoding="utf-8"))
    body260 = _flat(select.case_path(260).read_text(encoding="utf-8"))
    assert "credits Mykhailo Polkovskyi’s construction as the seed at 204." in body204
    assert "87 of the 204 squares lie within 10⁻⁴" in body204
    assert "162 of the 260 squares" not in body204
    assert "credits Joost de Winter’s #668 packing as the seed at 260" in body260
    assert "162 of the 260 squares lie within 10⁻⁴" in body260
    assert "seed at 204" not in body260


def test_the_pending_paragraph_of_the_house_best_packing_form_becomes_history() -> None:
    """The intake of 20 October 2026 (#701) wrote its pending paragraph with the house best
    packing in a sentence of its own and the rung it registered at; `pending_history` reads
    that form too, wrapped at any space, and leaves the older form's words alone."""
    written = (
        "**Reported certificate pending adoption, 2026-10-18.** Francisco Couzo reports a\n"
        "260-square certificate at container side $16.645753250545$, in issue #678.\n"
        "The exact rational side is registered at V0/C0 in [the result register](RESULTS.md).\n"
        "Until separate Stage 4 review and adoption, both case upper lanes, the house best\n"
        "packing and its drawing stay as they were, and the rigidity and arrangement notes "
        "below\ndescribe that packing.\n\n## Next"
    )
    marked = _flat(adopt.pending_history(written, "3 November 2026"))
    assert marked.startswith(
        "**Reported certificate, 2026-10-18.** Francisco Couzo reported a 260-square "
        "certificate"
    )
    assert "Before its review, the exact rational side was registered at V0/C0 in" in marked
    assert (
        "Until the adoption of 3 November 2026, both case upper lanes, the house best packing "
        "and its drawing stayed as they were, and the rigidity and arrangement notes below "
        "described that packing." in marked
    )
    assert "stay as they were" not in marked
    assert "house witness" not in marked
    # The form with no rigidity or arrangement note (#701's A6 at 204) ends at the drawing.
    short = written.replace(
        ", and the rigidity and arrangement notes below\ndescribe that packing.", "."
    )
    assert short != written
    marked = _flat(adopt.pending_history(short, "3 November 2026"))
    assert (
        "Until the adoption of 3 November 2026, both case upper lanes, the house best packing "
        "and its drawing stayed as they were. ## Next" in marked
    )
    assert "stay as they were" not in marked
    # #704's intake names the house best packing in parentheses, as it wrote T-223's
    # paragraph at 260 at d11fb67f2, wrapped as written there (review A1 of #706).
    named = (
        "**Reported certificate pending adoption, 2026-10-18.** Francisco Couzo reports a\n"
        "260-square certificate at container side $16.645753250545$, rounded upward from the\n"
        "[retained exact certificate](../resources/web/couzo-issue678-2026-10-18/README.md), "
        "in\n"
        "issue #678. It reached this repository after Joost de Winter’s certificate, which "
        "the\n"
        "source credits for the construction, and its side is $2.56 \\times 10^{-5}$ below "
        "his.\n"
        "The exact rational side is registered at V0/C0 in [the result register](RESULTS.md).\n"
        "Until separate Stage 4 review and adoption, both case upper lanes, the house best\n"
        "packing (Joost de Winter’s T-196) and its drawing stay as they were, and the "
        "rigidity\n"
        "and arrangement notes below describe that packing.\n\n"
        "**House adoption, 20 October 2026.** Joost de Winter’s packing (T-196) is now "
        "this\n"
    )
    marked = _flat(adopt.pending_history(named, "22 October 2026"))
    assert marked.startswith(
        "**Reported certificate, 2026-10-18.** Francisco Couzo reported a 260-square "
        "certificate"
    )
    assert "Before its review, the exact rational side was registered at V0/C0 in" in marked
    assert (
        "Until the adoption of 22 October 2026, both case upper lanes, the house best packing "
        "(Joost de Winter’s T-196) and its drawing stayed as they were, and the rigidity and "
        "arrangement notes below described that packing. **House adoption, 20 October 2026.**"
        in marked
    )
    assert "Until separate Stage 4" not in marked
    assert "stay as they were" not in marked


def test_an_opening_refresh_keeps_the_following_old_bound_explicitly_historical(
    replayed: list[adopt.Move], tmp_path: Path
) -> None:
    """The earlier SQUISH upper at 258 remains history under the current house."""
    from devtools.check_case_prose import check_case_file  # noqa: PLC0415

    move = next(move for move in replayed if move.n == 258)
    committed = select.case_path(258).read_text(encoding="utf-8")
    path = tmp_path / "n-258.md"
    path.write_text(adopt.refreshed_opening(move, committed))
    assert "applied until this adoption and stays retained as history" in _flat(
        path.read_text()
    )
    assert check_case_file(path) == []


def test_where_the_replaced_lanes_differ_the_margin_is_read_from_the_verified_ceiling(
    replayed: list[adopt.Move],
) -> None:
    """Where the replaced displays differ, the opening, section and history note use
    the exact verified baseline (reviews C3 and D1 of #661; M2/M3 of
    #665). At 29 the catalogue print orders nothing; at 132 the reported exact side agrees
    with the verified side, but its display differs from the verified display. 308's did too
    when T-174 replaced T-141 on 17 October 2026, and 260's when T-196 replaced the
    catalogue's packing on 20 October; the passes of 20 and 21 October 2026 replay them from
    T-174's and T-196's records, whose two lanes agree. 227's and 229's did too, when T-196
    and T-199 first replaced the catalogue's packings there on 20 and 19 October; the pass
    of 22 October 2026 replays them from T-196's and T-199's records, whose two lanes agree,
    so 29 and 132 remain. The pass of 31 October 2026 replaced the catalogue's packings at
    293 and 299, whose reported prints and T-101's verified ceilings differ; the pass of 4
    November 2026 replays 299 from T-258's record, and that of 5 November 2026 293 from
    T-257's, whose two lanes agree, so 29 and 132 remained. Lane L104's pass of 11 November
    2026 replays 132 from T-174's record, whose two lanes agree, so 29 remains. The pass of
    15 November 2026 replaced the catalogue's packing at 147, whose reported print of
    7 + 4*sqrt(2) and T-155's verified ceiling differ, with T-302, so 147 joined it. The pass
    of 18 November 2026 replays 147 from T-302's record, whose two lanes agree, and replaced
    the catalogue's packing at 262, whose reported print of 16 + sqrt(2)/2 and the verified
    ceiling of T-101 and T-155 differ, with T-319, so 262 joins 29. The same distinction
    applies at 109, where T-335 moved the house on 21 November 2026, and at 202,
    where T-344 moved it to an algebraic side on 22 November 2026."""
    differing = {
        29: (
            Fraction(
                "296691673133846459484473030817600957/50000000000000000000000000000000000"
            ),
            "5.93383346267692",
            "5.93383346267692918974379895098",
            "T-155",
            "[Kingbird]",
            (
                "is a print `9.19e-15` below the new side, within one unit of its last place, "
                "so it does not order them"
            ),
        ),
        109: (
            Fraction("5474873734152916335457704004709/500000000000000000000000000000"),
            "10.94974746830583",
            "10.94974746830584",
            "T-101, T-155",
            "[Kingbird]",
            "lies `4.58e-04` above the new side",
        ),
        202: (
            Fraction("14727922061357855439362477738501/1000000000000000000000000000000"),
            "14.72792206135785",
            "14.72792206135786",
            "T-101, T-155",
            "[Kingbird]",
            "lies `3.55e-03` above the new side",
        ),
        234: (
            Fraction("126583005244258362363272293067/8000000000000000000000000000"),
            "15.82287565553229",
            "15.82287565553230",
            "T-101, T-155",
            "[Kingbird]",
            "lies `1.83e-02` above the new side",
        ),
        262: (
            Fraction("16707106781186547524567915429917/1000000000000000000000000000000"),
            "16.70710678118654",
            "16.70710678118655",
            "T-101, T-155",
            "[Kingbird]",
            "lies `8.99e-03` above the new side",
        ),
        298: (
            Fraction("4444543648263005692146767432271/250000000000000000000000000000"),
            "17.77817459305202",
            "17.77817459305203",
            "T-101, T-155",
            "[Kingbird]",
            "lies `1.29e-03` above the new side",
        ),
    }
    for n, (expected, printed, verified_display, result, source, relation) in differing.items():
        move = next(move for move in replayed if move.n == n)
        bound = move.packing["verified_upper_bound"]
        reported = move.packing["reported_upper_bound"]
        verified = Fraction(str(bound["exact_form"]))
        assert verified == expected
        assert reported["value"] == printed
        assert bound["value"] == verified_display
        assert adopt._lanes_differ(move.packing)  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
        if n == 132:
            assert Fraction(str(reported["exact_form"])) == expected
        assert Fraction(str(bound["value"])) != verified
        low, high = exact_sides.enclosure(move.side, Fraction(1, 10**65))
        margin_low, margin_high = verified - high, verified - low
        assert margin_low > 0
        if isinstance(move.side, Fraction):
            assert margin_low == move.selection.margin == margin_high
        else:
            # The selector reports a lower bound within 2e-60 of the exact gap.
            assert margin_low - Fraction(2, 10**60) <= move.selection.margin <= margin_high
        opening = _flat(adopt.opening(move))
        baseline = re.search(r"The earlier exact ceiling, \$([^$]+)\$ from", opening)
        assert baseline is not None
        assert Fraction(baseline.group(1)) == verified
        stated_margin = re.search(
            r"exact certificate side improves the previous verified exact side "
            r"by about `([^`]+)`",
            opening,
        )
        assert stated_margin is not None
        rounded_margin = Decimal(stated_margin.group(1))
        last_place = Decimal(1).scaleb(int(rounded_margin.as_tuple().exponent))
        assert margin_high - Fraction(rounded_margin) <= Fraction(last_place) / 2
        assert Fraction(rounded_margin) - margin_low <= Fraction(last_place) / 2
        assert f"The earlier exact ceiling, ${printed}$ from" not in opening
        assert (
            f"the reported upper bound it replaces, ${printed}$ from {source}, {relation}"
        ) in opening
        assert f"The house it replaces, ${verified}$ from" in _flat(adopt.section(move))
        note = adopt.history_note(move)["claim"]
        assert note.startswith(
            f"Earlier house {verified} from {result} (reported as {printed} from"
        )
        written = adopt.replayed_text(move)
        fence, front, body = adopt._split(written)  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
        normalized = (
            fence
            + adopt._replace(front, "priority_notes", _front(written)["priority_notes"])  # pyright: ignore[reportPrivateUsage]
            + body
        )
        assert _front(normalized) == _front(written)
        assert _flat(_body(normalized)) == _flat(_body(written))
        # Corrupt only the current writer-owned spans; n308's hand-marked historical
        # certificate must retain its original exact side and is not this refresh's input.
        stale_notes = _front(normalized)["priority_notes"]
        stale_notes[-1]["claim"] = stale_notes[-1]["claim"].replace(
            str(verified), str(bound["value"])
        )
        stale = fence + adopt._replace(front, "priority_notes", stale_notes) + body  # pyright: ignore[reportPrivateUsage]
        for start, end in (
            (f"\n**House adoption, {adopt.day_words(move.n)}.**", "\n\n"),
            (f"\n## {adopt._title(move)}\n", adopt.FOOTER),  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
        ):
            a, b = adopt._span(stale, start, end)  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
            stale = (
                stale[:a] + stale[a:b].replace(str(verified), str(bound["value"])) + stale[b:]
            )
        assert adopt.refreshed(move, stale) == normalized
    # Numeric agreement keeps the shared print; the margin still uses exact sides.
    for move in replayed:
        reported_number = Decimal(str(move.packing["reported_upper_bound"]["value"]))
        verified_number = Decimal(str(move.packing["verified_upper_bound"]["value"]))
        if reported_number == verified_number:
            assert not adopt._lanes_differ(move.packing), move.n  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
        else:
            assert move.n in differing


def test_the_coverage_of_a_count_adopted_again_names_the_new_house_throughout(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, replayed: list[adopt.Move]
) -> None:
    """Every row at the count is re-pointed, every reason that names the house names it,
    and the house it displaced is a row of its own, dated from its adoption."""
    from devtools import check_source_coverage  # noqa: PLC0415

    _first, _written, again = _readopted(tmp_path, monkeypatch, replayed)
    text = adopt.COVERAGE.read_text(encoding="utf-8")
    held = {int(e["n"]): e for e in safe_load(text)["selected_overrides"]}[84]
    data = safe_load(adopt.coverage([again], text))
    (override,) = [entry for entry in data["selected_overrides"] if entry["n"] == 84]
    assert override["source_id"] == "new"
    assert override["reason"].endswith(f"adopted on {LATER_DAY} (T-900).")
    rows = [row for row in data["superseded_reports"] if row["n"] == 84]
    assert {row["superseded_by"] for row in rows} == {"new"}
    (displaced,) = [row for row in rows if row["source_id"] == held["source_id"]]
    assert displaced["value"] == held["value"]
    assert displaced["reason"] == (
        f"The house from 2026-10-17 until {LATER_DAY}; its certificate stays "
        "retained and verified, and T-900's exact side is smaller."
    )
    assert all("T-130's exact side" not in str(row.get("reason")) for row in rows)
    results = [
        *select.load_results(),
        {"id": "T-900", "attribution": {"source_keys": ["[new]"]}},
    ]
    evidence = select.load_evidence()
    assert check_source_coverage.house_reason_errors(data, results, evidence) == []


def test_a_conjecture_stands_unless_the_house_is_below_every_number_its_print_may_be(
    selections: dict[int, select.Selection],
) -> None:
    """A house below the catalogue's conjectured optimum, wherever its print rounds,
    withdraws it; any other house leaves it standing, and the adoption goes ahead either
    way: nothing here is decided by hand (result-import.md, "The House Rule")."""
    # The first pass withdrew the catalogue's conjecture at 232, so the record its later
    # pass read (12 October, T-158) has none; the move is planned from the record the
    # first pass read, under the rule that pass ran under.
    first = adopt.read_pass(houses.ADOPTED_ON)[232]
    cases = {n: selection.case for n, selection in selections.items()}
    cases[232] = select.parse_case(232, first)
    selected = select.select(cases=cases, recorded={232: houses.ADOPTED_ON})
    planned = adopt.plan(selected, texts={232: first})
    move = next(move for move in planned if move.n == 232)
    conjecture = adopt.conjectured(move.packing)
    assert conjecture is not None
    assert conjecture == Fraction(Decimal("15.77817459305202")) > move.side
    assert "  conjectured_optimum: null\n" in adopt.rewrite(move)
    unit = Fraction(1, 10**14)
    for side, stands in (
        (conjecture, True),
        (conjecture + unit, True),
        (conjecture - unit / 2, True),
        # At the print less a unit, the house is below every number the print may be
        # (review B6 of #660).
        (conjecture - unit, False),
        (conjecture - 2 * unit, False),
    ):
        assert adopt.conjecture_stands(move.packing, side) is stands, side
        moved = dataclasses.replace(move, house=dataclasses.replace(move.house, side=side))
        withdrawn = "  conjectured_optimum: null\n" in adopt.rewrite(moved)
        assert withdrawn is not stands
    assert adopt.conjecture_stands({"conjectured_optimum": None}, Fraction(1))
    grid = {"conjectured_optimum": "integer", "reported_upper_bound": {"value": "18"}}
    assert adopt.conjectured(grid) == 18
    assert adopt.conjecture_stands(grid, Fraction(18))
    assert not adopt.conjecture_stands(grid, Fraction(18) - Fraction(1, 10**30))
    assert adopt.conjectured({"conjectured_optimum": None}) is None


# ------------------------------------------------------------------- the coverage register


def _claims(directory: Path, name: str, sides: dict[int, str]) -> str:
    path = directory / f"{name}.json"
    rows = [{"n": n, "offered_side": side} for n, side in sides.items()]
    path.write_text(json.dumps({"results": rows}), encoding="utf-8")
    return path.as_posix()


def _register(directory: Path) -> str:
    """A coverage register at n = 7 before T-900 moves its house to 13/4."""
    claims = {
        "old": {7: "3.5"},
        "printed": {7: "3.3", 8: "9"},
        "below": {7: "3.2"},
        "equal": {7: "3.2500001"},
        "above": {7: "3.5000001"},
    }
    sources: list[dict[str, Any]] = [{"id": "new", "source_key": "[new]"}]
    sources += [
        {
            "id": name,
            "source_key": f"[{name}]",
            "claims_record": _claims(directory, name, sides),
        }
        for name, sides in claims.items()
    ]
    data = {
        "sources": sources,
        "selected_overrides": [
            {"n": 7, "source_id": "old", "value": "3.5", "evidence": "E-old", "reason": "Old."}
        ],
        "superseded_reports": [
            {
                "n": 7,
                "source_id": "older",
                "value": "3.75",
                "reason": (
                    "The house until 2026-10-01; its certificate stays retained and verified, "
                    "and T-800's exact side is smaller."
                ),
                "superseded_by": "old",
            },
            {
                "n": 7,
                "source_id": "grid",
                "value": "4",
                "reason": "Grid.",
                "superseded_by": "old",
            },
        ],
        "beyond_horizon_claims": [],
    }
    return yaml.safe_dump(data, sort_keys=False, width=adopt.WIDTH)


def _move(n: int = 7, side: Fraction = Fraction(13, 4)) -> adopt.Move:
    house = select.Candidate(
        result="T-900",
        n=n,
        side=side,
        source_key="[new]",
        published="2026-10-10",
        report_evidence=("E-new",),
        confirming_evidence=("E-new-replay",),
        regularizes=None,
    )
    earlier = Fraction(7, 2)
    case = select.Case(n=n, verified=earlier, reported=earlier, source_key="[old]", evidence=())
    selection = select.Selection(n=n, case=case, house=house, candidates=(house,))
    return adopt.Move(selection, house, {}, "")


def test_coverage_selects_the_new_house_and_points_every_row_at_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    text = _register(tmp_path)
    monkeypatch.setattr(adopt, "COVERAGE", tmp_path / "source-coverage.yaml")
    adopt.COVERAGE.write_text(text, encoding="utf-8")
    monkeypatch.setitem(select.reports.HOUSES, "[equal]", lambda _n: Fraction(13, 4))
    monkeypatch.setitem(select.reports.HOUSES, "[above]", lambda _n: Fraction(7, 2))
    # The writer dates each count by the pass that adopted it (`houses.adopted_on`), which
    # reads the adoption's table; the synthetic count is adopted by the first pass.
    monkeypatch.setitem(houses.ADOPTED, 7, "T-900")
    once = adopt.coverage([_move()], text)
    data = safe_load(once)
    (override,) = data["selected_overrides"]
    assert override["source_id"] == "new"
    assert override["value"] == "3.2500000000000000"
    assert override["evidence"] == "E-new"
    assert "adopted on 2026-10-11 (T-900)" in override["reason"]
    rows = {row["source_id"]: row for row in data["superseded_reports"]}
    assert {row["superseded_by"] for row in rows.values()} == {"new"}
    # A row an earlier adoption wrote for the house it displaced now names this house, and
    # keeps its own day; another row keeps its reason.
    assert rows["older"]["reason"] == (
        "The house until 2026-10-01; its certificate stays retained and verified, and "
        "T-900's exact side is smaller."
    )
    assert rows["grid"]["reason"] == "Grid."
    assert rows["old"]["value"] == "3.5"
    assert rows["old"]["reason"].startswith("The house until 2026-10-11;")
    assert rows["old"]["reason"].endswith("and T-900's exact side is smaller.")
    # The release's other claims at the count: compared exactly where a reader rebuilds
    # them, by the print otherwise, and a print below the house is left for
    # `check_source_coverage` to refuse.
    assert "the side it prints is above the house" in rows["printed"]["reason"]
    assert "its exact side equals the house" in rows["equal"]["reason"]
    assert "T-900's registered certificate holds" in rows["equal"]["reason"]
    assert "its exact side is above the house" in rows["above"]["reason"]
    assert "below" not in rows
    assert [row["n"] for row in data["superseded_reports"]] == [7] * 6
    assert adopt.coverage([_move()], once) == once


def test_deferrals_drop_exactly_the_entries_a_case_record_cites() -> None:
    head = "# Deferred adoptions, each with its reason.\n"
    text = (
        head + "deferrals:\n"
        "  - evidence: E-a\n    results: [T-1]\n    bead: think-a\n"
        "  - evidence: E-b\n    results: [T-2]\n    bead: think-b\n"
    )
    assert adopt.deferrals(text, set()) == text
    kept = adopt.deferrals(text, {"E-a", "E-unrelated"})
    assert kept.startswith(head + "deferrals:\n  - evidence: E-b\n")
    assert safe_load(kept)["deferrals"] == [
        {"evidence": "E-b", "results": ["T-2"], "bead": "think-b"}
    ]
    assert adopt.deferrals(text, {"E-a", "E-b"}) == head + "deferrals: []\n"


# ------------------------------------------------------------------- an interrupted write


def _unadopted(text: str, counts: set[int]) -> str:
    """The coverage register with the adoption's selection at `counts` taken back."""
    data = safe_load(text)
    rows = data["superseded_reports"]
    for n in counts:
        displaced = next(
            row for row in rows if row["n"] == n and row["reason"].startswith("The house until")
        )
        rows.remove(displaced)
        override = next(row for row in data["selected_overrides"] if row["n"] == n)
        override.update(source_id=displaced["source_id"], value=displaced["value"])
    for key in ("selected_overrides", "superseded_reports"):
        start, end = adopt._section_span(text, key)  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
        dumped = yaml.safe_dump({key: data[key]}, sort_keys=False, width=adopt.WIDTH)
        text = text[:start] + dumped + text[end:]
    return text


def test_an_interrupted_write_is_finished_by_running_it_again(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    selections: dict[int, select.Selection],
    prior: dict[int, str],
) -> None:
    """A write stopped before its last record leaves what a rerun finishes, to the byte.

    The two counts are ones no staged adoption moves: 154, first adopted on 12 October
    2026, and 241, first adopted on 15 October.
    """
    moved = {154, 241}
    frontier = tmp_path / "frontier"
    frontier.mkdir()
    staged = {
        frontier / f"n-{n:03d}.md": prior[n]
        if n in moved
        else select.case_path(n).read_text(encoding="utf-8")
        for n in selections
    }
    staged[tmp_path / "source-coverage.yaml"] = _unadopted(
        adopt.COVERAGE.read_text(encoding="utf-8"), moved
    )
    staged[tmp_path / "deferrals.yaml"] = adopt.DEFERRALS.read_text(encoding="utf-8")
    monkeypatch.setattr(select, "FRONTIER", frontier)
    monkeypatch.setattr(adopt, "FRONTIER", frontier)
    monkeypatch.setattr(adopt, "COVERAGE", tmp_path / "source-coverage.yaml")
    monkeypatch.setattr(adopt, "DEFERRALS", tmp_path / "deferrals.yaml")
    retained: dict[int, str] = {}
    monkeypatch.setattr(adopt, "retain_history", lambda _day, texts: retained.update(texts))

    def stage() -> None:
        for path, text in staged.items():
            path.write_text(text, encoding="utf-8")

    def written() -> dict[Path, str]:
        return {path: path.read_text(encoding="utf-8") for path in staged}

    stage()
    moves = adopt.plan()
    assert [move.n for move in moves] == sorted(moved)
    assert adopt.write(moves) == sorted(moved)
    whole = written()
    assert retained == {n: prior[n] for n in moved}

    stage()
    real = adopt._write  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
    calls: list[Path] = []

    def interrupted(path: Path, text: str) -> bool:
        calls.append(path)
        if len(calls) == 4:  # the coverage register, the deferrals, n = 154, then n = 241
            raise OSError("interrupted")
        return real(path, text)

    monkeypatch.setattr(adopt, "_write", interrupted)
    with pytest.raises(OSError, match="interrupted"):
        adopt.write(moves)
    monkeypatch.setattr(adopt, "_write", real)
    rest = adopt.plan()
    assert [move.n for move in rest] == [241]
    assert adopt.write(rest) == [241]
    assert written() == whole


def test_a_redraft_keeps_the_house_and_takes_the_drafted_lower_lanes() -> None:
    """The generator's redraft of an adopted case changes only what the draft owns."""
    record = select.case_path(70).read_text(encoding="utf-8")
    assert adopt.holds(70, record)
    assert adopt.adopt_case(70, record, record) == record
    lower = {"value": "1", "exact_form": "1", "evidence": ["E-area-lower"]}
    drafted = adopt.with_lane(record, "verified_lower_bound", lower)
    redrafted = adopt.adopt_case(70, record, drafted)
    packing = safe_load(redrafted.split("---\n", 2)[1])["packing"]
    assert packing["verified_lower_bound"] == lower
    assert redrafted == drafted
    # A record whose upper lane left the house is refused, and one at another source is
    # the draft's entirely.
    forged = adopt.with_lane(
        record,
        "verified_upper_bound",
        {"value": "9", "exact_form": "9", "evidence": ["E-basic-grid-upper"]},
    )
    with pytest.raises(adopt.AdoptionError, match="exact side"):
        adopt.adopt_case(70, forged, record)
    earlier = adopt.read_history()[70]
    assert not adopt.holds(70, earlier)
    assert adopt.adopt_case(70, earlier, record) == record


def _rehoused(tmp_path: Path) -> tuple[Path, int, int, int]:
    """The layer's index with one axis-tool record given an earlier lapse: a count a strong
    view draws, one whose strong view lapsed with an earlier house, and one only the axis
    tool has drawn."""
    document = json.loads(defaults.INDEX.read_text(encoding="utf-8"))
    entries = {int(entry["n"]): entry for entry in document["entries"]}
    strong = min(
        n for n, entry in entries.items() if entry["generator"] in defaults.STRONG_GENERATORS
    )
    lapsed, plain = sorted(
        n
        for n, entry in entries.items()
        if entry["generator"] not in defaults.STRONG_GENERATORS and defaults.LAPSED not in entry
    )[:2]
    entries[lapsed][defaults.LAPSED] = {
        "generator": "regularize_grid_slack/1",
        "run": "a-run",
        "witness_sha256": "0" * 64,
    }
    index = tmp_path / "index.json"
    index.write_text(json.dumps(document), encoding="utf-8")
    return index, strong, lapsed, plain


def test_an_adoption_names_what_each_re_housed_count_owes_the_regularized_layer(
    tmp_path: Path,
) -> None:
    """A new house is a new witness, and the count's regularized view lapses with it. The
    adoptions of #553, #598 and #614 refreshed only the axis tool's views and left twenty
    counts without a strong generator's decision, n = 176 drawn raw (think-sfas). So a
    write names every count it re-houses, one count a line for those a lapsing view or the
    allowlist makes pending for certain (review B6 of #641), the settled decision the new
    witness bears on, and the commands of the guide's "When a Witness Changes" with their
    cost, which ranges from the certain counts to all of them (review A3 of #641), and
    what the adoption's pull request owes: each count's drawing before and after (reviews
    A1 and A2 of #641; think-g3q7) and its runs, which the house rule never defers."""
    index, strong, lapsed, plain = _rehoused(tmp_path)
    regular = next(
        n
        for n, entry in sorted(defaults.index_entries(index).items())
        if n not in (strong, lapsed, plain)
        and entry["generator"] not in defaults.STRONG_GENERATORS
        and defaults.LAPSED not in entry
    )
    counts = sorted([strong, lapsed, plain, regular])
    spaced = " ".join(map(str, counts))
    why = {
        strong: f"its {defaults.index_entries(index)[strong]['generator']} view lapses",
        lapsed: "a regularize_grid_slack/1 view lapsed earlier",
        plain: (
            "PENDING_ALLOWED holds it for think-aaaa's runs, whatever the new house reads: "
            "they run here, on the new witness, and the entry comes off"
        ),
    }
    lines = adopt.regularization_owed(
        counts,
        index=index,
        allowed={plain: "think-aaaa: a test"},
        settled={lapsed: None},
        day="2026-10-16",
    )
    certain = [f"    {n}: {why[n]}" for n in counts if n in why]
    assert lines[: 2 + len(certain) + 2] == [
        f"regularization owed: 4 re-housed counts, {spaced} ({adopt.WITNESS_CHANGES})",
        "  pending until the strong generators decide the new witness:",
        *certain,
        (
            "  pending unless the new house drawing has no uneven and no near-axis square: "
            f"{regular}"
        ),
        (
            f"  n={lapsed}: SETTLED was decided on the earlier witness; decide the new one and "
            "settle it again, or take it off"
        ),
    ]
    low, high = adopt.REGULARIZE_CPU_MINUTES
    (cost,) = [line for line in lines if line.startswith("  cost: ")]
    assert cost.startswith(
        f"  cost: {low} to {high} CPU-minutes a count for both strong generators and the "
        f"selection, {3 * low} to {3 * high} for the 3 certain to be pending, up to "
        f"{4 * low} to {4 * high} for all 4; one validation item under the pass's compute cap"
    )
    assert "    RUNS=/tmp/regularize WORKERS=2" in lines
    commands = [
        line.strip().removeprefix("python -m devtools.")
        for line in lines
        if line.startswith("    python -m ")
    ]
    label = f"adopt-2026-10-16-n{counts[0]}-{counts[-1]}"
    grid = f"regularize_grid_slack --n {spaced} --run-dir $RUNS/{label}-grid"
    assert commands[:7] == [
        "build_known_best_atlas --update",
        f"regularize_axis_components --update-atlas --n {spaced}",
        "default_drawings --update",
        f"{grid}-0.5 --escalate",
        f"{grid}-1 --near-axis-degrees 1 --escalate",
        f"{grid}-5 --near-axis-degrees 5 --escalate",
        f"regularize_evand run --run-dir $RUNS/{label}-evand --n {spaced} --workers $WORKERS",
    ]
    assert commands[7].startswith(
        f"regularize_select --evand-run $RUNS/{label}-evand --grid-run"
    )
    assert len(commands) == 8
    # The pull request shows each count's drawings before and after (reviews A1 and A2 of
    # #641), and owes every count's runs: none is deferred, and an adoption whose runs do
    # not fit under the compute cap stages the counts they do not cover (the house rule).
    assert "then the guide's step 5 (render and record)" in lines[-3]
    listing, owed = lines[-2:]
    assert listing.startswith("  List each re-housed count's drawing before and after")
    assert "`default_drawings --compare` with the base branch's record" in listing
    assert adopt.BASE_RECORD in listing
    assert listing.endswith(f": {defaults.RUNS_OWED}.")
    assert owed.startswith(f"  A re-housed count is {adopt.NEVER_DEFERRED}: ")
    assert "select_houses.PENDING_ADOPTION with the open bead that adopts them" in owed
    assert "--check-state` fails until the runs decide every re-housed count" in owed
    assert "while the list defers the runs of a witness whose house has moved since" in owed
    assert not [line for line in lines if "add each pending count" in line]
    # Nothing re-housed, nothing owed: a second run of the idempotent write prints nothing.
    assert adopt.regularization_owed([], index=index) == []


def _printed_runs(lines: list[str]) -> list[tuple[str, str]]:
    """Each strong run the printout starts, as (generator prefix of its id, directory)."""
    found = []
    for line in lines:
        words = line.split()
        if "--run-dir" not in words:
            continue
        directory = Path(words[words.index("--run-dir") + 1]).name
        prefix = (
            "grid-slack" if "devtools.regularize_grid_slack" in words else "evand-regularize"
        )
        found.append((prefix, directory))
    return found


def test_the_printed_runs_take_ids_no_run_in_the_index_has(tmp_path: Path) -> None:
    """Review B2 of #641: the layer records a run by its directory's name, and admitting a
    run whose id the index holds replaces that run's block, so every adoption that ran in
    `$RUNS/evand` would overwrite the last one's cost and decisions. The printed
    directories are named for the adoption's day, and move on where a run took the name."""
    lines = adopt.regularization_owed([176], day="2026-10-16")
    taken = {
        str(run["id"]) for run in json.loads(defaults.INDEX.read_text(encoding="utf-8"))["runs"]
    }
    ids = [f"{prefix}-{directory}" for prefix, directory in _printed_runs(lines)]
    assert ids == list(adopt.run_ids("adopt-2026-10-16-n176").values())
    assert len(set(ids)) == 4
    assert not taken & set(ids)

    document = json.loads(defaults.INDEX.read_text(encoding="utf-8"))
    document["runs"].append({"id": "grid-slack-adopt-2026-10-16-n176-grid-1"})
    index = tmp_path / "index.json"
    index.write_text(json.dumps(document), encoding="utf-8")
    assert adopt.run_label("2026-10-16", [176], index) == "adopt-2026-10-16-n176-b"
    moved = adopt.regularization_owed([176], index=index, day="2026-10-16")
    assert [directory for _prefix, directory in _printed_runs(moved)] == [
        "adopt-2026-10-16-n176-b-grid-0.5",
        "adopt-2026-10-16-n176-b-grid-1",
        "adopt-2026-10-16-n176-b-grid-5",
        "adopt-2026-10-16-n176-b-evand",
    ]


def test_two_adoptions_of_one_day_print_different_runs() -> None:
    """Review C3 of #641: the index holds only the runs merged into the branch, so two
    adoptions opened from one base on one day both read it bare, and a label of the day
    alone gave both the same ids; the second to admit its run would replace the first's
    block. The label names the re-housed counts, lowest and highest, so adoptions of other
    counts print other ids; two that re-house one count conflict on its case record."""
    first = adopt.regularization_owed([176], day="2026-10-16")
    second = adopt.regularization_owed([105, 129, 304], day="2026-10-16")
    ids = {
        tuple(f"{prefix}-{directory}" for prefix, directory in _printed_runs(lines))
        for lines in (first, second)
    }
    assert ids == {
        tuple(adopt.run_ids("adopt-2026-10-16-n176").values()),
        tuple(adopt.run_ids("adopt-2026-10-16-n105-304").values()),
    }
    with pytest.raises(ValueError, match="names the counts it re-houses"):
        adopt.run_label("2026-10-16", [])


def test_the_runbook_guide_and_printout_owe_every_re_housed_counts_runs_alike() -> None:
    """Review C4 of #641: the runbook's deferral waited "for the owner's word or for its
    runs", the guide's and the printout's only for the owner's word, and neither document
    said how to give `--compare` the base branch's record. Review D1: all three, and the
    comparison's own summary, name a lost strong view in one wording. Review D2: the
    documents name the pull request's base, which is not main for a stacked adoption, and
    the printout gives main as the example and says so. Review E1 and the house rule (16
    October 2026): the owner's rule is to adopt the smallest packing and then regularize
    it, so no adoption waits for the owner's word. Review F1: the runbook and the guide
    still deferred each pending count while the mark said a lost view's runs were not
    deferred. All three now owe every re-housed count's runs in the adoption's pull
    request, never deferred, and the documents quote the mark that says so."""
    lines = adopt.regularization_owed([176], day="2026-10-16")
    (listing,) = [line for line in lines if "drawing before and after" in line]
    command = f"--compare <(git show origin/$BASE:{defaults.RECORD_PATH})"
    assert adopt.BASE_RECORD.strip("`") == command.removeprefix("--compare ").replace(
        "$BASE", "main"
    )
    for path in (adopt.WITNESS_CHANGES, adopt.INTAKE_STEP):
        text = (houses.REPO / path.split(", ", 1)[0]).read_text(encoding="utf-8")
        words = " ".join(text.replace("\u2019", "'").split())
        assert command in words, path
        assert "`BASE` being `main` unless the pull request is stacked" in words, path
        assert defaults.STRONG_VIEW_LOST in words.lower(), path
        assert f"\u201c{defaults.RUNS_OWED}\u201d" in words, path
        assert adopt.NEVER_DEFERRED in words.replace("`", ""), path
        assert "the adoption waits for the owner's word or for its runs" not in words, path
        assert "unless the owner holds it" not in words, path
        assert "irregular house drawing" not in words, path
        assert "its runs are not deferred" not in words, path
        assert "adds each pending count to" not in words, path
    assert f"{adopt.BASE_RECORD}, {adopt.STACKED_BASE})" in listing
    assert f"where {defaults.STRONG_VIEW_LOST}, it names those goals" in listing
    assert listing.endswith(f": {defaults.RUNS_OWED}.")
    assert any(adopt.NEVER_DEFERRED in line for line in lines)
    # Review A14 of #660: the policy's gates section and the sweep's step point to the
    # house rule rather than restate it, so they cannot drift from it.
    policy = (houses.REPO / "docs/project/policies/regularization-policy.md").read_text(
        encoding="utf-8"
    )
    gates = " ".join(policy.partition("## 8. Gates")[2].partition("\n## ")[0].split())
    assert "result-import.md#the-house-rule" in gates
    assert "defers the count with its bead" not in gates
    # Review C6 of #660: each instruction for deferring a corrected witness names
    # `CORRECTED`, which `--check-state` holds every entry to.
    runbook = _flat((houses.REPO / "packing/campaign/result-import.md").read_text("utf-8"))
    step, prompt = runbook.split("3. **Import**", 1)[1], runbook.split("```text", 1)[1]
    for text in (step.split("4. **Validate**")[0], prompt.split("5. From packing/")[0]):
        assert "CORRECTED" in text
    # The sweep's step is held in test_intake_sweep.


def test_every_printed_command_parses_with_its_tools_own_parser(tmp_path: Path) -> None:
    """Review B5 of #641: each printed command, with the shell variables its first line
    sets, is one its tool's own `parser()` accepts, so a renamed flag fails here rather
    than in the next adoption's shell. As first printed, `--workers K` was refused (B3)."""
    import importlib  # noqa: PLC0415
    import shlex  # noqa: PLC0415

    lines = adopt.regularization_owed([18, 176], day="2026-10-16")
    (shell,) = [line.split() for line in lines if line.startswith("    RUNS=")]
    values = dict(word.split("=", 1) for word in shell)
    assert set(values) == {"RUNS", "WORKERS"}
    values["RUNS"] = str(tmp_path)
    commands = [line.strip() for line in lines if line.startswith("    python -m devtools.")]
    assert len(commands) == 8
    for printed in commands:
        command = printed
        for name, value in values.items():
            command = command.replace(f"${name}", value)
        assert "$" not in command, printed
        _python, _m, module, *arguments = shlex.split(command)
        parsed = importlib.import_module(module).parser().parse_args(arguments)
        assert parsed is not None, printed


@pytest.mark.parametrize("named", [adopt.WITNESS_CHANGES, adopt.INTAKE_STEP])
def test_the_printout_names_headings_that_exist(named: str) -> None:
    """Review A11 of #641: the two places the printout sends a reader are headings of the
    files it names, so renaming one fails here."""
    path, heading = named.split(", ", 1)
    text = (houses.REPO / path).read_text(encoding="utf-8")
    assert re.search(rf"^#+ {re.escape(heading.strip(chr(34)))}$", text, re.MULTILINE), named


def test_a_write_and_a_dry_run_print_what_the_moves_owe(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    move = _move(176)
    monkeypatch.setattr(adopt, "plan", lambda: [move])
    monkeypatch.setattr(adopt, "adopted", lambda _move: False)
    monkeypatch.setattr(adopt, "write", lambda moves: [moved.n for moved in moves])
    owed = adopt.regularization_owed([176])
    # One count is a count, not "1 re-housed counts" (review A8 of #641).
    assert owed[0].startswith("regularization owed: 1 re-housed count, 176 ")
    # Its runs are named for the day 176's house was adopted, not the day this test runs.
    assert f"adopt-{houses.adopted_on(176)}-n176-evand" in "\n".join(owed)
    assert adopt.main([]) == 0
    assert capsys.readouterr().out.splitlines() == ["adopted 1 houses: 176", *owed]
    assert adopt.main(["--dry-run"]) == 0
    assert capsys.readouterr().out.splitlines()[1:] == owed
    # A count already at its house is no move, and owes nothing.
    monkeypatch.setattr(adopt, "adopted", lambda _move: True)
    assert adopt.main(["--dry-run"]) == 0
    assert len(capsys.readouterr().out.splitlines()) == 1


def test_issue_678s_reader_still_builds_t223s_source_at_both_counts() -> None:
    """`couzo_678_source` houses no count since T-225 took 204 and 260 on 22 October 2026.
    It stays for a pass that houses issue 678 again, so it is held to its packet here
    (review A6 of #718): each count's certificate, rebuilt from its pinned bytes, sits above
    the house's side, which was T-231's at 204 from 24 October 2026 and T-225's at 260 until
    the adoption of 31 October 2026 moved both to Evan Daniel's #845 (T-257), 1.02e-3 and
    1.18e-2 below it, and that of 4 November 2026 moved 204 on to Doğa Özden's further
    arrangement of it (T-264), 1.02e-3 below it still, and the adoption of issue 914 moved
    204 and 260 to Evan Daniel's new packings (T-268, T-269), 4.28e-3 and 1.22e-2 below
    them, and the pass of 16 November 2026 moved 204 on to JoeGun's T-306, 6.00e-3 below
    it, and its three jobs, origin, receipt and inputs all read."""
    source = houses.couzo_678_source()
    assert source.result == "T-223"
    assert "T-223" not in set(houses.ADOPTED.values())
    margins = {
        204: Fraction(6206800519893000, 10**18),
        260: Fraction(12232299656422440, 10**18),
    }
    for n, margin in margins.items():
        certificate = source.certificate(n)
        assert certificate.n == n
        above = Fraction(certificate.side) - adopt.rational(houses.side(n))
        assert abs(above - margin) < margin / 10**6, n
        assert set(source.jobs(n, certificate)) == {
            "positive",
            "duplicate-square-overlap",
            "square-translated-outside-container",
        }
        assert source.origin(n).path == source.stored(n)
        assert source.receipt(n).is_file()
        assert all(path.is_file() for path in source.inputs([n]))


def test_an_overtaken_staged_adoption_reads_as_history() -> None:
    """At 204 T-186's section said the case kept that packing until T-193's staged adoption
    moved it; on 20 October 2026 issue 678's smaller certificate (T-223) moved it instead,
    and `staged_history` says so. Where a pass adopts the staged house itself, the sentence
    says that adoption moved it. Wrapped at any space, as records are."""
    staged = (
        "The owner’s house rule of 16 October 2026 adopts it: the case keeps this house\n"
        "until its adoption, staged under think-ot5c, moves it to T-193’s side, once the\n"
        "writer takes an algebraic side."
    )
    assert _flat(adopt.staged_history(staged, "3 November 2026", "T-900")) == (
        "The owner’s house rule of 16 October 2026 adopted it, staged under think-ot5c for "
        "the writer to take an algebraic side; on 3 November 2026 the case moved instead to "
        "T-900, a smaller validated packing below T-193’s side."
    )
    assert _flat(adopt.staged_history(staged, "3 November 2026", "T-193")) == (
        "The owner’s house rule of 16 October 2026 adopted it: the case kept this house "
        "until its adoption, staged under think-ot5c, moved it to T-193’s side on 3 November "
        "2026."
    )
    body = _flat(select.case_path(204).read_text(encoding="utf-8"))
    assert "staged under think-ot5c, moves it to T-193’s side" not in body
    assert (
        "on 20 October 2026 the case moved instead to T-223, a smaller validated packing "
        "below T-193’s side." in body
    )
    assert 204 not in select.PENDING_ADOPTION
    assert 204 not in select.CORRECTIONS_OWED
    # On 22 October 2026 Evan Daniel's view of T-223's packing (T-225) moved both again,
    # on 23 October 2026 Mykhailo Polkovskyi's re-solve of #678's packing (T-229) took 204,
    # and on 24 October 2026 the release's lower 204 file (T-231) took it from T-229.
    # On 31 October 2026 Evan Daniel's #845 (T-257) took both, on 4 November 2026 Doğa
    # Özden's further arrangement of it (T-264) took 204, and on 5 November 2026 Kaelan
    # Yim's further arrangement of it (T-265) took 260. On 5 November 2026 Evan Daniel's
    # issue-914 certificates took 204 (T-268) and, the next day, 260 (T-269). On 16
    # November 2026 JoeGun's issue-1001 certificate (T-306) took 204, and on 18 November
    # 2026 Mykhailo Polkovskyi's further arrangement of T-269's packing (T-318) took 260.
    # On 7 December 2026 Joost de Winter's issue-1037 certificate (T-370) took 204 and his
    # issue-1063 rational enclosure (T-369) took 260.
    assert houses.ADOPTED[260] == "T-369"
    assert houses.ADOPTED[204] == "T-370"


def test_a_rational_side_reader_stages_without_fabricating_a_writer(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    entry, evidence = _confirmed_entry()
    monkeypatch.setitem(select.reports.HOUSES, "[test]", lambda _n: Fraction(3))
    monkeypatch.setattr(select, "_side", lambda _key, _n: Fraction(3))
    monkeypatch.setattr(houses, "writable_source", lambda *_args, **_kwargs: None)
    case = select.Case(
        n=7, verified=Fraction(4), reported=Fraction(4), source_key="", evidence=()
    )
    selected = select.select([entry], evidence, cases={7: case})
    monkeypatch.setattr(select, "PENDING_ADOPTION", {})
    with pytest.raises(adopt.AdoptionError, match="no supported house writer"):
        adopt.plan(selected)
    staged = select.Pending(house="T-900", bead="think-test", why=select.NO_WRITER)
    monkeypatch.setattr(select, "PENDING_ADOPTION", {7: staged})
    assert select.check(selected) == []
    assert adopt.plan(selected) == []
    monkeypatch.setattr(adopt, "_staged_house", lambda _n: (staged, selected[7].house))
    monkeypatch.setattr(adopt, "_review", lambda _: ("docs/review.md", "21 November 2026"))
    monkeypatch.setattr(adopt, "_confirmed_how", lambda _: "independently re-implemented")
    sentence = adopt.staged_sentences(
        7, Fraction(4), named=set(), below="this house", keeps="this house"
    )
    assert "rational certificate" in sentence[0]
    assert "is confirmed here, independently re-implemented, and accepted" in sentence[0]
    monkeypatch.setattr(
        select,
        "PENDING_ADOPTION",
        {7: dataclasses.replace(staged, why=select.NEXT_PULL_REQUEST)},
    )
    assert "stage it as 'no writer'" in select.check(selected)[0]


def test_issue1062_side_reader_reads_the_original_fact() -> None:
    value = json.loads(
        gzip.decompress(
            (
                select.reports.WEB / "de-winter-1060-1063-2026-11-21/n232/candidate.json.gz"
            ).read_bytes()
        )
    )
    key = "[de Winter n232 rational certificate 2026-11-21]"
    assert select.reports.house_side(key, 232) == Fraction(value["side"])
    assert select.reports.import_packet(key) is None
    with pytest.raises(select.reports.ReportError, match="only n=232"):
        select.reports.house_side(key, 231)
