"""Each result's derived standing agrees with the bounds its own words state.

`render_recent_results.standing` derives whether an entry holds a bound from evidence ids
and compares no number for it. `devtools.check_standing` reads the bounds an entry states
and holds them against the case records, so an entry that is no longer the best is
superseded and one that still stands is not (think-nr0y); for an entry that holds no
bound, `standing` asks it whether a bound the entry states is better than its case
record's, and calls that entry pending adoption rather than superseded (think-h0d1).
These hold the register to that, the reader to the headlines it must read, and the check
to refusing each kind of mismatch.
"""

from __future__ import annotations

import dataclasses
import math
from collections.abc import Mapping
from decimal import Decimal
from fractions import Fraction
from typing import Any

import pytest

from devtools import check_standing, exact_sides
from devtools import render_recent_results as view
from devtools.check_results import BOUND_KINDS, SECOND_PROOF_KINDS, is_asymptotic
from devtools.check_standing import BEATEN, EQUAL, EXCEEDS, LOWER, UPPER, Stated

EXACT = Fraction(0)


@pytest.fixture(scope="module")
def records() -> view.Records:
    return view.load_records()


def test_every_standing_in_the_register_agrees_with_the_bounds_its_entry_states(
    records: view.Records, capsys: pytest.CaptureFixture[str]
) -> None:
    """No entry is superseded while a bound it states still stands, and none stands
    while every bound it states is beaten. The command says the same."""
    for record in records.register.results:
        standing = view.standing(record, records)
        assert check_standing.problems(record, standing, records) == [], record["id"]
    assert check_standing.main([]) == 0
    quiet = capsys.readouterr().out
    assert quiet.startswith(f"OK: {len(records.register.results)} results")
    assert len(quiet.splitlines()) == 1
    assert check_standing.main(["--list"]) == 0
    listed = capsys.readouterr().out.splitlines()
    assert len(listed) == len(records.register.results) + 1
    assert all(line.startswith("T-") for line in listed[:-1])


def test_the_check_reads_the_bound_of_nearly_every_entry_that_claims_one(
    records: view.Records,
) -> None:
    """The comparison is of numbers, so it is only as wide as the headlines it reads.
    Every entry with no standing states none; of the entries that are superseded, at
    most a fifth state a bound in a form this does not read, and those are held to the
    structural rule instead."""
    unread = []
    superseded = []
    for record in records.register.results:
        standing = view.standing(record, records)
        stated = check_standing.stated_bounds(record)
        if standing == view.NO_STANDING:
            assert record["kind"] not in BOUND_KINDS or is_asymptotic(record["scope"]), record[
                "id"
            ]
            assert not stated, record["id"]
        if standing == view.SUPERSEDED:
            superseded.append(record["id"])
            if not stated:
                unread.append(record["id"])
    assert superseded
    assert len(unread) * 5 <= len(superseded), unread


@pytest.mark.parametrize(
    ("text", "scope", "expected"),
    [
        (
            "`s(17) ≥ 4426213/1000000 = 4.426213`, from a sixteen-point unavoidable set",
            [17],
            {(17, LOWER): Stated(Fraction(4426213, 1000000), EXACT)},
        ),
        ("`s(11) > 31/8 = 3.875`", [11], {(11, LOWER): Stated(Fraction(31, 8), EXACT)}),
        (
            "`s(13) = 4`",
            [13],
            {(13, LOWER): Stated(Fraction(4), EXACT), (13, UPPER): Stated(Fraction(4), EXACT)},
        ),
        # Cut decimals stand for every number that starts so.
        (
            "`s(29) ≤ 5.933833…`, by a Krawczyk interval certificate",
            [29],
            {(29, UPPER): Stated(Fraction("5.933833"), Fraction(1, 10**6))},
        ),
        # A closed form is read by the decimals after it.
        (
            "`s(11) ≥ 38100√(8100042893309449)/899996306539 = 3.8100257…`",
            [11],
            {(11, LOWER): Stated(Fraction("3.8100257"), Fraction(1, 10**7))},
        ),
        # A closed form with no decimals is not read as its first number.
        ("`s(11) ≥ 2 + 4/√5`, by a repair of Stromquist 2003's Figure 14", [11], {}),
        ("s(11) >= 2 + 4/sqrt(5), by a source-distinct repair", [11], {}),
        ("`s(n) ≥ min(⌈√n⌉, √(n - 2⌊√n⌋ + 1) + 1)` for `4 ≤ n ≤ 100`", [4, 5], {}),
        # `s(n)` is for the cases named after it, or for the whole scope.
        (
            "`s(n) ≥ 24/5 = 4.80` for `n = 19, 20, 21`",
            [19, 20, 21, 22],
            {(n, LOWER): Stated(Fraction(24, 5), EXACT) for n in (19, 20, 21)},
        ),
        (
            (
                "`s(11) ≥ 381/100`; `s(n) ≥ 1377/250` for `n = 26…28`; "
                "`s(n) ≥ 571/100` for `n = 29…31`"
            ),
            [11, 26, 27, 28, 29, 30, 31],
            {
                (11, LOWER): Stated(Fraction(381, 100), EXACT),
                **{(n, LOWER): Stated(Fraction(1377, 250), EXACT) for n in (26, 27, 28)},
                **{(n, LOWER): Stated(Fraction(571, 100), EXACT) for n in (29, 30, 31)},
            },
        ),
        (
            "`s(n) ≥ 22529/5000`, by monotonicity",
            [18, 19],
            {(n, LOWER): Stated(Fraction(22529, 5000), EXACT) for n in (18, 19)},
        ),
        (
            "`s(27), s(28) ≥ 28/5`, `s(31) ≥ 148/25` and `s(32) ≥ 119/20`",
            [27, 28, 31, 32],
            {
                (27, LOWER): Stated(Fraction(28, 5), EXACT),
                (28, LOWER): Stated(Fraction(28, 5), EXACT),
                (31, LOWER): Stated(Fraction(148, 25), EXACT),
                (32, LOWER): Stated(Fraction(119, 20), EXACT),
            },
        ),
        # The strongest of two statements about one case, and a claim's plain relations,
        # a value at the end of a sentence among them.
        (
            "`s(17) ≥ 461300/99999 = 4.61304613…`, and beneath it Mira's `s(17) ≥ 4613/1000`",
            [17],
            {(17, LOWER): Stated(Fraction(461300, 99999), EXACT)},
        ),
        (
            "prove s(26) >= 109/20, s(29) >= 557/100 and s(72) >= 861/100. Four more",
            [26, 29, 72],
            {
                (26, LOWER): Stated(Fraction(109, 20), EXACT),
                (29, LOWER): Stated(Fraction(557, 100), EXACT),
                (72, LOWER): Stated(Fraction(861, 100), EXACT),
            },
        ),
        (
            "`s(211) ≤ 14.99796070496771500150 < 15`, the first packing below the grid",
            [211],
            {(211, UPPER): Stated(Fraction("14.99796070496771500150"), EXACT)},
        ),
        # A case outside the entry's scope is another entry's bound, quoted.
        (
            "`s(18) ≥ 467/100`, above `s(17) ≥ 459/100`",
            [18],
            {(18, LOWER): Stated(Fraction(467, 100), EXACT)},
        ),
        ("Goebel's `n = 5` packing is second-order rigid at fixed side", [5], {}),
    ],
)
def test_the_bounds_a_headline_states_are_read(
    text: str, scope: list[int], expected: dict[tuple[int, str], Stated]
) -> None:
    assert check_standing.statements(text, scope) == expected


def test_the_claim_is_read_only_where_the_headline_states_no_bound() -> None:
    record = {
        "headline": "`s(17) ≥ 4613/1000`",
        "claim": "s(17) >= 4613/1000, below Bidwell's s(17) <= 4.6756.",
        "scope": {"n_values": [17]},
    }
    assert check_standing.stated_bounds(record) == {
        (17, LOWER): Stated(Fraction(4613, 1000), EXACT)
    }
    record["headline"] = "Weighted point lower bounds for one count"
    assert set(check_standing.stated_bounds(record)) == {(17, LOWER), (17, UPPER)}


@pytest.mark.parametrize(
    ("stated", "current", "direction", "expected"),
    [
        (Stated(Fraction(459, 100), EXACT), "4.66044", LOWER, BEATEN),
        (Stated(Fraction(116511, 25000), EXACT), "4.66044", LOWER, EQUAL),
        (Stated(Fraction(37, 5), EXACT), "7.1", LOWER, EXCEEDS),
        (Stated(Fraction(6), EXACT), "5.9", UPPER, BEATEN),
        (Stated(Fraction(6), EXACT), "6", UPPER, EQUAL),
        (Stated(Fraction("5.9"), EXACT), "6", UPPER, EXCEEDS),
        # Cut decimals equal a bound that starts with them, and no other.
        (Stated(Fraction("5.933833"), Fraction(1, 10**6)), "5.93383346267692", UPPER, EQUAL),
        (Stated(Fraction("3.8100257"), Fraction(1, 10**7)), "3.8100258", LOWER, BEATEN),
        (Stated(Fraction("5.933833"), Fraction(1, 10**6)), "5.933834", UPPER, EXCEEDS),
        (Stated(Fraction("5.933833"), Fraction(1, 10**6)), "5.9338", UPPER, BEATEN),
        (Stated(Fraction("3.8100257"), Fraction(1, 10**7)), "3.81002575", LOWER, EQUAL),
        (Stated(Fraction("3.8100257"), Fraction(1, 10**7)), "3.81", LOWER, EXCEEDS),
    ],
)
def test_a_stated_bound_is_beaten_by_equal_to_or_more_than_the_record(
    stated: Stated, current: str, direction: str, expected: str
) -> None:
    bound = {"value": current, "exact_form": None}
    assert check_standing.relation(stated, bound, direction) == expected
    assert check_standing.relation(stated, None, direction) is None


def _entry(records: view.Records, entry: str, **changed: Any) -> Mapping[str, Any]:
    return {**records.results[entry], **changed}


def test_a_superseded_entry_whose_bound_still_stands_is_refused(records: view.Records) -> None:
    """The mismatch one way: marked superseded, and still the best on record. T-438
    holds verified lower bounds including n = 93 (T-422 at n = 28 stood here until
    2026-12-19, when T-440 superseded it), and T-382 holds the verified bound at n = 31
    (T-379 at n = 31 stood here until 2026-12-20, when T-382 superseded it).
    The reported lane is held too: n = 11's record reports the proved value as the source
    rounds it, below the verified one."""
    assert view.standing(records.results["T-438"], records) == view.HOLDS
    for entry, n in (("T-438", 93), ("T-382", 31)):
        (verified,) = check_standing.problems(records.results[entry], view.SUPERSEDED, records)
        assert f"{entry} is superseded, yet at n = {n}" in verified
        assert "no worse than the verified one" in verified
    rounded = _entry(records, "T-018", headline="`s(11) ≥ 3.87708359002281`")
    (reported,) = check_standing.problems(rounded, view.SUPERSEDED, records)
    assert "T-018 is superseded, yet at n = 11" in reported
    assert "no worse than the reported one" in reported
    # A tie is not superseded either: the same value under another entry's citation.
    tied = _entry(records, "T-001", headline="`s(93) ≥ 399/40`", scope={"n_values": [93]})
    assert check_standing.problems(tied, view.SUPERSEDED, records)


def test_a_superseded_report_is_held_to_the_reported_lane_alone(records: view.Records) -> None:
    """T-046 reported Hosono's rectangle certificates at V0/C0 until its census entries
    raised it to V3/C3 on 26 October; it is held here as it stood then. Its replays
    (T-045, T-070) held verified bounds equal to some of its values, the last at n = 52
    until T-082's certificate was decided there on 6 October, and every one is beaten in
    the reported lane, so it is superseded without a problem. The rule is held on the same
    entry stating n = 12's verified 9929/2500 (T-274), below the reported 4 there: superseded
    as a report, and refused at a replayed rung. (Until 2 November 2026 it was held at
    n = 96's 997/100, below the reported 10, until T-191's cover proved s(96) = 10, and
    until 8 November at n = 12's 7943/2000, T-095's.)"""
    record = {**records.results["T-046"], "verification": "V0", "confirmation": "C0"}
    assert record["confirmation"] in check_standing.UNREPLAYED
    assert view.standing(record, records) == view.SUPERSEDED
    assert check_standing.problems(record, view.SUPERSEDED, records) == []
    assert "beaten at n = 18" in check_standing.summary(record, view.SUPERSEDED, records)
    tied = {**record, "headline": "`s(12) ≥ 9929/2500`", "scope": {"n_values": [12]}}
    assert check_standing.problems(tied, view.SUPERSEDED, records) == []
    assert "equals the verified bound at n = 12" in check_standing.summary(
        tied, view.SUPERSEDED, records
    )
    replayed = {**tied, "confirmation": "C3"}
    (problem,) = check_standing.problems(replayed, view.SUPERSEDED, records)
    assert "no worse than the verified one" in problem


def test_a_standing_entry_whose_every_bound_is_beaten_is_refused(records: view.Records) -> None:
    """The mismatch the other way: not marked superseded, and no longer the best at any
    case. T-001's 4.426213 is below the verified and the reported bound at n = 17."""
    assert view.standing(records.results["T-001"], records) == view.SUPERSEDED
    for standing in (view.HOLDS, view.HOLDS_REPORTED):
        (problem,) = check_standing.problems(records.results["T-001"], standing, records)
        assert "reads as superseded" in problem
    (second,) = check_standing.problems(
        records.results["T-001"], view.SECOND_CERTIFICATE, records
    )
    assert "does not state the verified value" in second
    assert "or a reported one" not in second
    (reported,) = check_standing.problems(
        records.results["T-001"], view.SECOND_CERTIFICATE_REPORTED, records
    )
    assert reported.endswith(
        "does not state the verified value, or a reported one the verified bound does not beat"
    )


@pytest.mark.parametrize("kind", sorted(SECOND_PROOF_KINDS))
def test_a_second_proof_of_a_reported_value_is_a_reported_second_certificate(
    records: view.Records, kind: str
) -> None:
    """T-154, Fitzharding's Lean proof of s(17) = L, is a formalization at C1 of the value
    T-153 holds in n = 17's reported lane, and holds no bound itself; it was a
    simplification until the owner's decision of 13 October 2026 (think-8e0p), and both
    kinds of second proof read the same here. It restates the reported value, which the
    verified lane does not beat, so it is a reported second certificate, held to the
    reported lane, and not superseded. Given a bound's kind, the same words tie the
    reported lane under T-153's citation and derive superseded, which the check refuses: a
    tie is cited by the case record or recorded as a second proof."""
    assert records.results["T-154"]["kind"] == "formalization"
    # T-154 at n = 17 stood as the reported-only example until 2026-12-15, when T-417
    # closed n = 17's verified lane at the same exact value L. T-154 remains a reported
    # second certificate at C1, while a reported-only equality at n = 12 (where reported
    # s(12) = 4 exceeds verified 9929/2500) exercises the reported-only rejection path.
    record = _entry(
        records,
        "T-154",
        kind=kind,
        headline="`s(12) = 4` in Lean 4",
        scope={"n_values": [12]},
    )
    assert record["confirmation"] in check_standing.UNREPLAYED
    assert check_standing.restates(record, records)
    reported = view.SECOND_CERTIFICATE_REPORTED
    assert view.standing(record, records) == reported
    assert check_standing.problems(record, reported, records) == []
    line = check_standing.summary(record, reported, records)
    assert "equals the reported bound at n = 12" in line
    (verified,) = check_standing.problems(record, view.SECOND_CERTIFICATE, records)
    assert "does not state the verified value" in verified
    bound = {**record, "kind": "optimality"}
    assert view.standing(bound, records) == view.SUPERSEDED
    (refused,) = check_standing.problems(bound, view.SUPERSEDED, records)
    assert "T-154 is superseded, yet at n = 12" in refused
    assert "no worse than the reported one" in refused


@pytest.mark.parametrize("kind", sorted(SECOND_PROOF_KINDS))
def test_a_second_proof_keeps_a_standing_through_its_later_rungs(
    records: view.Records, kind: str
) -> None:
    """The claim of a simplification or a formalization states the relations of the
    result it proves again, so those relations stand in for a bound kind's directions.
    Replayed (C2 or C3) before the case records adopt it, T-154's `s(17) = …` states a
    lower bound strictly above a pre-closure verified bound at n = 17: it is pending
    adoption, not superseded, and the check agrees. Adopted, with n = 17's verified
    lower bound citing its evidence, it is the current best, and a second proof moves
    no bound by itself, so the check refuses it until its kind is revisited (review A4
    on #592); so too where the reported lane alone cites it. The owner decides the kind
    it then takes, and once the register records one outside the second proofs, the
    check is satisfied."""
    case_17 = records.cases[17]
    pre_closure = dataclasses.replace(
        records,
        cases={
            **records.cases,
            17: {
                **case_17,
                "status": "open",
                "verified_lower_bound": {
                    "value": "4.66044275",
                    "exact_form": "18641771/4000000",
                    "evidence": ["E-n017-guzhou-r071-source-replay"],
                },
            },
        },
    )
    record = _entry(pre_closure, "T-154", kind=kind)
    assert check_standing.directions(record, check_standing.findings(record, pre_closure)) == {
        LOWER,
        UPPER,
    }
    for rung in ("C2", "C3"):
        replayed = {**record, "confirmation": rung}
        assert not check_standing.restates(replayed, pre_closure)
        better = check_standing.improvements(replayed, pre_closure)
        assert [(finding.n, finding.direction) for finding in better] == [(17, LOWER)]
        assert view.standing(replayed, pre_closure) == view.PENDING_ADOPTION
        assert check_standing.problems(replayed, view.PENDING_ADOPTION, pre_closure) == []
        line = check_standing.summary(replayed, view.PENDING_ADOPTION, pre_closure)
        assert "better than the case record at n = 17" in line
        assert not view.superseded(replayed, view.PENDING_ADOPTION)
    lane = {**case_17["reported_lower_bound"], "evidence": ["E-n017-fitzharding-lean-report"]}
    adopted = dataclasses.replace(
        pre_closure,
        cases={
            **pre_closure.cases,
            17: {**case_17, "status": "proved", "verified_lower_bound": lane},
        },
    )
    replayed = {**record, "confirmation": "C3"}
    assert view.standing(replayed, adopted) == view.HOLDS
    (revisit,) = check_standing.problems(replayed, view.HOLDS, adopted)
    assert revisit.startswith(f"T-154 is a {kind}, yet a case bound rests on it (current best)")
    assert "its kind is revisited, as the owner decides" in revisit
    assert "packing/site-urls.yaml" in revisit
    reported = dataclasses.replace(
        pre_closure,
        cases={
            **pre_closure.cases,
            17: {**pre_closure.cases[17], "reported_lower_bound": lane},
        },
    )
    assert view.standing(record, reported) == view.HOLDS_REPORTED
    (alone,) = check_standing.problems(record, view.HOLDS_REPORTED, reported)
    assert "a case bound rests on it (current best, reported)" in alone
    # Whichever kind the owner decides; a bound's kind stands for any outside the two.
    decided = {**replayed, "kind": "optimality"}
    assert view.standing(decided, adopted) == view.HOLDS
    assert check_standing.problems(decided, view.HOLDS, adopted) == []


@pytest.mark.parametrize("kind", sorted(SECOND_PROOF_KINDS))
def test_a_second_proof_of_a_value_no_lane_holds_is_refused(
    records: view.Records, kind: str
) -> None:
    """A simplification or a formalization proves again a value the record holds. Given
    the words `s(17) = 4.68`, above n = 17's reported lower bound, T-154 states a value
    no lane holds: it derives pending adoption at C1 and at C3, and the check refuses it
    at both, since by the first rule of Result Kinds it takes that value's kind (review A3
    on #592). T-154 as written, replayed, beats the verified lane alone and is refused
    nothing (`test_a_second_proof_keeps_a_standing_through_its_later_rungs`)."""
    probe = _entry(records, "T-154", kind=kind, headline="`s(17) = 4.68` in Lean 4")
    for rung in ("C1", "C3"):
        beyond = {**probe, "confirmation": rung}
        (finding,) = [
            f for f in check_standing.findings(beyond, records) if f.direction == LOWER
        ]
        assert finding.reported == EXCEEDS
        assert view.standing(beyond, records) == view.PENDING_ADOPTION
        (problem,) = check_standing.problems(beyond, view.PENDING_ADOPTION, records)
        assert problem.startswith(
            f"T-154 is a {kind}, yet at n = 17 it states a bound better than the reported one"
        )
    assert (
        check_standing.problems({**probe, "kind": "optimality"}, view.PENDING_ADOPTION, records)
        == []
    )


def test_a_reported_second_certificate_is_not_beaten_in_the_verified_lane(
    records: view.Records,
) -> None:
    """n = 11's reported lower bound is the source's display, 3.87708359002281, below the
    exact verified T. A simplification at C1 that restates the display ties the reported
    lane and is beaten in the verified one, so it restates nothing: it is superseded, and
    the check refuses it the word second certificate, reported."""
    probe = _entry(
        records, "T-154", headline="`s(11) ≥ 3.87708359002281`", scope={"n_values": [11]}
    )
    (finding,) = check_standing.findings(probe, records)
    assert (finding.verified, finding.reported) == (BEATEN, EQUAL)
    assert not check_standing.restates(probe, records)
    assert view.standing(probe, records) == view.SUPERSEDED
    (problem,) = check_standing.problems(probe, view.SECOND_CERTIFICATE_REPORTED, records)
    assert "T-154 is a second certificate, yet at n = 11" in problem
    assert "or a reported one the verified bound does not beat" in problem


def test_one_rung_partition_decides_the_lane_and_the_word(records: view.Records) -> None:
    """A replay has passed from C2 up (the status `confirmed`), so a second certificate at
    C2 is held to the verified lane and takes the word a replayed one does, and the summary
    reads the lane the label names. T-054 and T-055, replayed second proofs at C3, read the
    same at C2."""
    assert check_standing.UNREPLAYED == view.UNREPLAYED == frozenset({"C0", "C1"})
    for entry in ("T-054", "T-055"):
        record = {**records.results[entry], "confirmation": "C2"}
        assert check_standing.restates(record, records)
        assert view.standing(record, records) == view.SECOND_CERTIFICATE
        line = check_standing.summary(record, view.SECOND_CERTIFICATE, records)
        assert "equals the verified bound" in line
        reported = {**record, "confirmation": "C1"}
        assert view.standing(reported, records) == view.SECOND_CERTIFICATE_REPORTED


def test_an_entry_that_holds_one_case_of_several_stands(records: view.Records) -> None:
    """T-370 holds n = 204, 297 and is beaten at n = 210, 264, 295 (after T-574 took 295
    on 28 December 2026). It still holds a case bound, so it is not superseded, and the
    summary names both. The example was T-445 until 2026-12-20 (when T-383 closed n = 18),
    T-396 until 2026-12-19 (when T-445 superseded T-396 at n = 18), T-374 until
    2026-12-15, T-179 until 2026-12-13, and T-069 before 2026-12-07."""
    record = records.results["T-370"]
    assert view.standing(record, records) == view.HOLDS
    assert check_standing.problems(record, view.HOLDS, records) == []
    line = check_standing.summary(record, view.HOLDS, records)
    assert "equals the verified bound at n = 204, 297" in line
    assert "beaten at n = 210, 264, 295" in line
    assert check_standing.problems(record, view.SUPERSEDED, records)


def test_an_entry_may_not_state_more_than_its_case_record_carries(
    records: view.Records,
) -> None:
    over = _entry(records, "T-422", headline="`s(28) > 5.75`")
    (problem,) = check_standing.problems(over, view.HOLDS, records)
    assert "T-422 states more than the verified bound its case record carries" in problem


def test_an_entry_that_holds_some_counts_may_be_staged_at_others(
    records: view.Records, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Since the adoption of 23 October 2026 (think-ot5c), T-193 holds six counts, and its
    claim states exact sides below their case records at six more, whose adoption is
    staged (`select_houses.PENDING_ADOPTION`): 267's form waits for its price, and the
    others for think-8ido. The last pass of 9 November 2026 took a seventh, 199, to a
    smaller house (T-284), where T-193's side is now above the case record, and the pass of
    18 November 2026 took 292, staged, and 295, held, to Mykhailo Polkovskyi's smaller
    certificates (T-323, T-324), so T-193 holds five. T-174 was the
    example until the same adoption took its last three staged counts, 70, 153 and 207. A
    staged count is pending adoption and no excess; unstaged, the same statement is
    refused."""
    from devtools import select_houses  # noqa: PLC0415

    record = records.results["T-193"]
    assert view.standing(record, records) == view.HOLDS
    assert {88, 126, 266, 267, 301} <= check_standing.staged("T-193")
    assert 292 not in check_standing.staged("T-193")
    assert check_standing.problems(record, view.HOLDS, records) == []
    line = check_standing.summary(record, view.HOLDS, records)
    assert (
        "better than the case record at n = 88, 126, 266, 267, 301 (staged for adoption)"
    ) in line
    monkeypatch.setattr(
        select_houses,
        "PENDING_ADOPTION",
        {n: p for n, p in select_houses.PENDING_ADOPTION.items() if n != 267},
    )
    (problem,) = check_standing.problems(record, view.HOLDS, records)
    assert "T-193 states more than the verified bound" in problem
    assert problem.endswith("n = 267")


def test_an_entry_with_no_standing_states_no_bound(records: view.Records) -> None:
    """A rigidity, an exclusion or a method limit claims no bound, so no better bound
    supersedes it and it has no standing; one that stated a bound would be a bound."""
    record = records.results["T-014"]
    assert view.standing(record, records) == view.NO_STANDING
    assert check_standing.problems(record, view.NO_STANDING, records) == []
    stating = _entry(records, "T-014", headline="`s(5) ≥ 2`")
    (problem,) = check_standing.problems(stating, view.NO_STANDING, records)
    assert "T-014 has no standing, yet states a bound at n = 5" in problem


def test_a_superseded_entry_this_cannot_read_needs_another_holder(
    records: view.Records,
) -> None:
    """T-010's `2 + 4/√5` is a closed form with no decimals, so its supersession is
    held to the structure: T-060 holds the verified bound at n = 11. Were it the only
    entry at a case, as T-051 is at n = 32, nothing would have superseded it."""
    record = records.results["T-010"]
    assert check_standing.stated_bounds(record) == {}
    assert check_standing.problems(record, view.SUPERSEDED, records) == []
    alone = _entry(records, "T-010", id="T-051", scope={"n_values": [32]})
    (problem,) = check_standing.problems(alone, view.SUPERSEDED, records)
    assert "no other entry holds a verified bound" in problem


def test_the_command_fails_on_a_mismatch(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(view, "standing", lambda *_: view.SUPERSEDED)
    assert check_standing.main(["--cases"]) == 1
    printed = capsys.readouterr()
    assert "FAIL  T-438 is superseded, yet at n = 93" in printed.err
    # T-438's 399/40 is still the verified bound at n = 93, but T-577 (#1486, 29
    # December 2026) reports s(93) = 10, so the reported lane beats it.
    assert "n = 93 lower 399/40: verified equal, reported beaten" in printed.out
    assert "n = 17 lower 116511/25000: verified beaten, reported beaten" in printed.out


def test_a_bound_better_than_its_case_record_is_pending_adoption(
    records: view.Records,
) -> None:
    """T-122 states n = 152's exact side cut below the reported and the verified ceiling
    its case holds, and no case bound rests on it. Marked superseded, it is refused: as
    registered, a report at V0 held to the reported lane, and were a replay to raise it to
    C3, held to the verified lane, as T-128 was from its review of 10 October until the
    house adoption of 11 October 2026 took its sides in (think-fvz4). Pending adoption, it
    passes, and the summary names where it is better. An entry beaten everywhere is refused
    the word (think-h0d1)."""
    record = records.results["T-122"]
    assert view.standing(record, records) == view.PENDING_ADOPTION
    assert check_standing.problems(record, view.PENDING_ADOPTION, records) == []
    cases = "n = 152"
    (superseded,) = check_standing.problems(record, view.SUPERSEDED, records)
    assert f"T-122 is superseded, yet at {cases} its stated bound" in superseded
    assert "no worse than the verified one" in superseded
    reported = {**record, "verification": "V0", "confirmation": "C0"}
    assert view.standing(reported, records) == view.PENDING_ADOPTION
    (superseded,) = check_standing.problems(reported, view.SUPERSEDED, records)
    assert f"T-122 is superseded, yet at {cases} its stated bound" in superseded
    assert "no worse than the reported one" in superseded
    line = check_standing.summary(record, view.PENDING_ADOPTION, records)
    assert f"better than the case record at {cases}" in line
    (beaten,) = check_standing.problems(
        records.results["T-001"], view.PENDING_ADOPTION, records
    )
    assert "T-001 is pending adoption, yet no bound it states is better" in beaten


def test_a_confirmed_bound_better_at_several_cases_names_each_one(
    records: view.Records,
) -> None:
    """The shape T-128 had from its review of 10 October until the house adoption of 11
    October 2026 (think-fvz4): a confirmed entry better than its case records at several
    counts. No live entry has it now, so T-122 is given three counts, each side a
    thousandth below the verified ceiling its case holds."""
    sides = {
        n: Decimal(str(records.cases[n]["verified_upper_bound"]["value"])) - Decimal("0.001")
        for n in (152, 154, 157)
    }
    headline = ", ".join(f"`s({n}) ≤ {side}`" for n, side in sides.items())
    record = _entry(
        records,
        "T-122",
        verification="V3",
        confirmation="C3",
        scope={"n_values": list(sides)},
        headline=headline,
    )
    cases = "n = 152, 154, 157"
    assert view.standing(record, records) == view.PENDING_ADOPTION
    assert check_standing.problems(record, view.PENDING_ADOPTION, records) == []
    (superseded,) = check_standing.problems(record, view.SUPERSEDED, records)
    assert superseded == (
        f"T-122 is superseded, yet at {cases} its stated bound is no worse than the "
        "verified one"
    )
    line = check_standing.summary(record, view.PENDING_ADOPTION, records)
    assert f"better than the case record at {cases}" in line


def test_a_bound_no_case_record_cites_states_what_it_bounds(records: view.Records) -> None:
    """A source-only report, one whose evidence no case record cites, is related to the
    case records by nothing but the bounds its words state, so a bound of that kind states
    its sides, as T-128's claim does, and `standing` can tell a better report the case
    records have not taken in from one they have beaten (think-h0d1). The four exact-form
    reports of 7 October (T-120..T-123), sides that are roots of polynomials, state them
    cut where their root intervals' ends agree."""
    lanes = ("verified_lower_bound", "reported_lower_bound")
    lanes += ("verified_upper_bound", "reported_upper_bound")
    cited = set()
    for case in records.cases.values():
        cited.update(str(item) for item in case.get("evidence") or [])
        for lane in lanes:
            cited.update(str(item) for item in (case.get(lane) or {}).get("evidence") or [])
    unplaced = [
        str(record["id"])
        for record in records.register.results
        if record["kind"] in BOUND_KINDS
        and not is_asymptotic(record["scope"])
        and not (
            isinstance(record.get("attribution"), Mapping)
            and str((record.get("attribution") or {}).get("published") or "")
            < view.RECENT_SINCE.isoformat()
        )
        and not {str(item) for item in record["evidence"]} & cited
        and not check_standing.stated_bounds(record)
    ]
    assert unplaced == []


def test_a_closed_form_bound_is_a_display_a_unit_either_side(records: view.Records) -> None:
    """n = 5's verified ceiling is `2 + (1/2)sqrt(2)`, printed rounded up in its 32nd
    place. Read as an exact number, a statement of the optimum cut at that place lies
    below it and would read as an improvement, pending adoption; read as the display it
    is, a unit either side of its last place, the two tie, and the entry is superseded."""
    bound = records.cases[5]["verified_upper_bound"]
    assert bound["exact_form"] == "2 + (1/2)sqrt(2)"
    floor, ceiling = view.span(bound)
    assert ceiling - floor == Fraction(2, 10**32)
    assert ((floor - 2) * 2) ** 2 < 2 < ((ceiling - 2) * 2) ** 2
    cut = Stated(Fraction("2.70710678118654752440084436210484"), Fraction(1, 10**32))
    assert check_standing.relation(cut, bound, UPPER) == EQUAL
    printed = {"value": bound["value"], "exact_form": None}
    assert view.span(printed) == (Fraction(bound["value"]),) * 2
    assert check_standing.relation(cut, printed, UPPER) == EXCEEDS
    stating = _entry(
        records,
        "T-128",
        claim="Reported s(5) <= 2.70710678118654752440084436210484….",
        scope={"n_values": [5]},
        confirmation="C3",
    )
    assert check_standing.improvements(stating, records) == []
    assert view.standing(stating, records) == view.SUPERSEDED


def test_an_entry_improves_only_in_the_directions_its_kind_bounds(
    records: view.Records,
) -> None:
    """A lower bound's words may quote a ceiling, and an upper bound's a floor; neither is
    its claim. T-128's sides read as a lower bound's words improve on nothing, and the
    entry is superseded; read as an optimality's, both directions count."""
    record = records.results["T-122"]
    assert [finding.direction for finding in check_standing.improvements(record, records)] == [
        UPPER
    ]
    floor = _entry(records, "T-122", kind="lower-bound")
    assert check_standing.improvements(floor, records) == []
    assert view.standing(floor, records) == view.SUPERSEDED
    exact = _entry(records, "T-122", kind="optimality")
    assert len(check_standing.improvements(exact, records)) == 1
    other = _entry(records, "T-122", kind="method-limit")
    assert check_standing.improvements(other, records) == []


def test_an_entry_pending_adoption_is_cited_by_no_case_bound(records: view.Records) -> None:
    """Pending adoption is derived from the numbers, so the check also reads the case
    records apart from the holders `standing` credits: a case bound that cites the entry's
    own evidence has taken it in. Were n = 152's reported ceiling to cite T-122's report
    beside Evan Daniel's, T-122 would be refused the word there."""
    record = records.results["T-122"]
    assert check_standing.citing(record, records) == []
    case = records.cases[152]
    lane = case["reported_upper_bound"]
    cited = {**lane, "evidence": [*lane.get("evidence", []), "E-evand-exact-form-n152-report"]}
    adopted = dataclasses.replace(
        records, cases={**records.cases, 152: {**case, "reported_upper_bound": cited}}
    )
    assert check_standing.citing(record, adopted) == [152]
    (problem,) = check_standing.problems(record, view.PENDING_ADOPTION, adopted)
    assert (
        "T-122 is pending adoption, yet a case bound at n = 152 cites its evidence" in problem
    )


def test_a_stated_bound_is_held_to_an_algebraic_house_exactly(records: view.Records) -> None:
    """An algebraic house's side is the one root of its minimal polynomial in its written
    interval (`exact_sides.form`), and a stated bound is held to that root by sign tests,
    never by an enclosure of it (review A2 of #756). T-174's rational certificate at 102
    states a side 3.69e-88 above T-193's root there, the house: inside any enclosure of the
    root 1e-60 wide, and still strictly above it, so it is beaten and not equal. A rational
    1e-80 either side of the root is beaten or exceeds the house; cut decimals that start
    as the root does equal it, and cut decimals that start just above it are beaten."""
    from devtools import select_houses  # noqa: PLC0415

    bound = records.cases[102]["verified_upper_bound"]
    house = exact_sides.read_form(bound["exact_form"])
    assert isinstance(house, exact_sides.Algebraic)
    (key,) = records.results["T-174"]["attribution"]["source_keys"]
    rational = select_houses.exact_side(str(key), 102)
    assert isinstance(rational, Fraction)
    assert exact_sides.compare(rational, house) == 1
    gap = exact_sides.lower_gap(rational, house)
    assert Fraction(1, 10**89) < gap < Fraction(1, 10**87)
    low, high = exact_sides.enclosure(house, Fraction(1, 10**60))
    assert low < rational < high
    assert check_standing.relation(Stated(rational, EXACT), bound, UPPER) == BEATEN
    assert check_standing.relation(Stated(rational, EXACT), bound, LOWER) == EXCEEDS

    near_low, near_high = exact_sides.enclosure(house, Fraction(1, 10**100))
    above = near_high + Fraction(1, 10**80)
    below = near_low - Fraction(1, 10**80)
    assert check_standing.relation(Stated(above, EXACT), bound, UPPER) == BEATEN
    assert check_standing.relation(Stated(below, EXACT), bound, UPPER) == EXCEEDS
    assert check_standing.relation(Stated(below, EXACT), bound, LOWER) == BEATEN

    places = 30
    unit = Fraction(1, 10**places)
    start = Fraction(math.floor(near_low / unit)) * unit
    assert start < house < start + unit
    assert check_standing.relation(Stated(start, unit), bound, UPPER) == EQUAL
    assert check_standing.relation(Stated(start + unit, unit), bound, UPPER) == BEATEN
    assert check_standing.relation(Stated(start - unit, unit), bound, UPPER) == EXCEEDS


def test_asymptotic_bounds_have_no_standing_and_use_declared_supersession(
    records: view.Records,
) -> None:
    """Asymptotic-scoped theorems take `NO_STANDING` and derive supersession from their
    declared `superseded_by` links rather than finite-`n` case records."""
    erdos = records.results["T-491"]
    bui = records.results["T-499"]
    assert view.standing(erdos, records) == view.NO_STANDING
    assert view.superseded(erdos, view.NO_STANDING) is True
    marks = view.supersessions(erdos, view.NO_STANDING, records)
    assert len(marks) == 1
    assert marks[0].by == ("T-495", "T-496", "T-499")
    assert check_standing.problems(erdos, view.NO_STANDING, records) == []

    assert view.standing(bui, records) == view.NO_STANDING
    assert view.superseded(bui, view.NO_STANDING) is False
    assert check_standing.problems(bui, view.NO_STANDING, records) == []


def test_historical_upper_bound_tie_derives_second_certificate(
    records: view.Records,
) -> None:
    """A pre-project historical upper bound whose stated value equals the case record's
    re-certified bound derives `SECOND_CERTIFICATE_REPORTED` and passes standing checks."""
    bidwell = records.results["T-508"]
    held = view.standing(bidwell, records)
    assert held == view.SECOND_CERTIFICATE_REPORTED
    assert check_standing.problems(bidwell, held, records) == []
