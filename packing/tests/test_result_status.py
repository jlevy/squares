"""A result's status is derived from the record, one word a result, and never stored.

`devtools.result_status` reads the workflow step a result has reached from its
confirmation rung, and calls it incomplete where the record holds an open defect against
it (epistemics.md, Status). These tests hold each predicate to a synthetic record, the
live register to the vocabulary, and the one hand-recorded fact, an entry's `activity`,
to its fields, its link and its age.
"""

from __future__ import annotations

import dataclasses
from collections import Counter
from typing import Any

import pytest

from devtools import (
    check_results,
    check_standing,
    render_recent_results,
    render_results,
    result_status,
)
from devtools.result_status import (
    ACTIVITY_MAX_AGE,
    CONFIRMED,
    INCOMPLETE,
    RECORDED,
    REVIEWED,
    STATUSES,
    activity_label,
    activity_problems,
    latest_review,
    open_issues,
    status,
    status_line,
)
from sqpack.yamlio import safe_load

Record = dict[str, Any]


def record(confirmation: str, *evidence: str, **more: Any) -> Record:
    return {"id": "T-999", "confirmation": confirmation, "evidence": list(evidence), **more}


def review(verdict: str, dated: str) -> Record:
    return {"path": "docs/review.md", "verdict": verdict, "date": dated}


READ = {"external_review": {"state": "informally-verified", "date": "2026-09-28"}}
DEFECT = {"external_review": {"state": "defect-found", "date": "2026-09-29"}}
PASSED = {"replay_status": "passed", "origin": "replayed-here"}
FAILED = {"replay_status": "failed", "origin": "replayed-here"}
EVIDENCE = {
    "E-report": {},
    "E-read": READ,
    "E-defect": DEFECT,
    "E-replay": PASSED,
    "E-failed": FAILED,
}


@pytest.mark.parametrize(
    ("confirmation", "expected"),
    [
        ("C0", RECORDED),
        ("C1", REVIEWED),
        ("C2", CONFIRMED),
        ("C3", CONFIRMED),
        ("C4", CONFIRMED),
        ("C5", CONFIRMED),
    ],
)
def test_a_status_is_the_confirmation_rung_in_one_word(
    confirmation: str, expected: str
) -> None:
    assert status(record(confirmation, "E-report"), EVIDENCE) == expected
    assert open_issues(record(confirmation, "E-report"), EVIDENCE) == []


def test_a_defect_a_read_found_makes_a_result_incomplete_until_a_replay_passes() -> None:
    """A read that found a defect leaves the result incomplete while it stands below
    `C2`. Once a replay here has passed, that replay is the defect's disposition."""
    for confirmation in ("C0", "C1"):
        entry = record(confirmation, "E-defect")
        (reason,) = open_issues(entry, EVIDENCE)
        assert "E-defect" in reason
        assert "2026-09-29" in reason
        assert status(entry, EVIDENCE) == INCOMPLETE
    replayed = record("C3", "E-defect", "E-replay")
    assert open_issues(replayed, EVIDENCE) == []
    assert status(replayed, EVIDENCE) == CONFIRMED
    # A read that found nothing wrong is a review and no defect.
    assert status(record("C1", "E-read"), EVIDENCE) == REVIEWED


@pytest.mark.parametrize("verdict", ["defect-open", "refuted"])
def test_an_open_review_verdict_makes_a_result_incomplete_whatever_its_rung(
    verdict: str,
) -> None:
    """The latest review decides: an earlier defect that a later review resolved is
    closed, and an accepted result that a later review reopens is incomplete again."""
    reopened = record(
        "C3",
        "E-replay",
        reviews=[review("accepted", "2026-09-20"), review(verdict, "2026-09-30")],
    )
    (reason,) = open_issues(reopened, EVIDENCE)
    assert verdict in reason
    assert status(reopened, EVIDENCE) == INCOMPLETE
    resolved = record(
        "C3",
        "E-replay",
        reviews=[review(verdict, "2026-09-20"), review("defects-resolved", "2026-09-30")],
    )
    assert status(resolved, EVIDENCE) == CONFIRMED


def test_of_reviews_on_one_day_the_one_listed_last_decides() -> None:
    """A review and the check of its fixes can share a date, as T-098's did on
    2026-10-06; the list is in the order they were written, so the later one decides
    whichever way it goes."""
    same_day = "2026-10-06"
    resolved = record(
        "C3",
        "E-replay",
        reviews=[review("defect-open", same_day), review("defects-resolved", same_day)],
    )
    assert status(resolved, EVIDENCE) == CONFIRMED
    reopened = record(
        "C3",
        "E-replay",
        reviews=[review("accepted", same_day), review("defect-open", same_day)],
    )
    assert status(reopened, EVIDENCE) == INCOMPLETE
    assert latest_review([]) is None


def test_a_failed_replay_makes_a_result_incomplete() -> None:
    failed = record("C3", "E-replay", "E-failed")
    assert open_issues(failed, EVIDENCE) == ["the replay of E-failed failed"]
    assert status(failed, EVIDENCE) == INCOMPLETE


def test_incomplete_wins_and_every_reason_is_kept() -> None:
    entry = record("C1", "E-defect", "E-failed", reviews=[review("refuted", "2026-09-30")])
    assert len(open_issues(entry, EVIDENCE)) == 3
    assert status(entry, EVIDENCE) == INCOMPLETE


def test_every_registered_result_has_exactly_one_status_from_the_record() -> None:
    """The live register: each result's status is one of the four, the first three are
    exactly its confirmation rung, and an incomplete one names the fact that makes it
    so. `RESULTS.md` prints the same word, with the marks beside it."""
    records = render_recent_results.load_records()
    evidence = records.register.evidence
    held = Counter()
    rendered = render_results.render()
    for entry in records.register.results:
        word = status(entry, evidence)
        held[word] += 1
        assert word in STATUSES, entry["id"]
        rank = int(str(entry["confirmation"])[1])
        if word == INCOMPLETE:
            assert open_issues(entry, evidence), entry["id"]
        else:
            assert word == (CONFIRMED if rank >= 2 else REVIEWED if rank == 1 else RECORDED)
            assert open_issues(entry, evidence) == [], entry["id"]
        # A restated entry's row names what it restates first (`restated_position`).
        marks = render_results.restated_position(
            entry,
            render_recent_results.position_marks(
                entry, render_recent_results.standing(entry, records), records
            ),
        )
        line = status_line(
            entry, evidence, marks, how=render_results.confirmed_how(entry, evidence)
        )
        assert line.startswith(word), entry["id"]
        row = next(row for row in rendered.splitlines() if row.startswith(f"| {entry['id']} "))
        assert f"| {line} |" in row, entry["id"]
    assert sum(held.values()) == len(records.register.results)
    assert result_status.counts() == {name: held[name] for name in STATUSES}
    # Every project result is confirmed from the day it is registered.
    for entry in records.register.results:
        if not entry.get("attribution"):
            assert status(entry, evidence) == CONFIRMED, entry["id"]


def test_a_status_line_is_the_status_then_the_activity_then_the_place() -> None:
    entry = record(
        "C0",
        "E-report",
        activity={"state": "waiting", "party": "third-party"},
    )
    assert status_line(entry, EVIDENCE) == "recorded, waiting on third party"
    assert status_line(entry, EVIDENCE, ["superseded"]) == (
        "recorded, waiting on third party, superseded"
    )
    assert status_line(record("C3", "E-replay"), EVIDENCE, ["superseded"]) == (
        "confirmed, superseded"
    )
    assert activity_label({"state": "in-analysis"}) == "in analysis"
    assert activity_label({"state": "waiting", "party": "source"}) == "waiting on source"
    assert activity_label(None) == ""


def test_superseded_is_marked_on_a_bound_and_where_a_later_result_is_declared() -> None:
    """Of a standing a table draws one mark, `superseded`, on a result whose kind is a
    bound. That a bound is only reported is the status; a second proof of a held value
    is the kind simplification, or formalization where a proof assistant checked it; and
    a result that is no bound is not superseded by its standing, though it may cite a
    bound's evidence and so derive it. Such a result is marked only where its entry
    declares a later result that implies it (`superseded_by`): `superseded` for the whole
    of it, `superseded in part` for some, which keeps it current (think-nlo0). Every mark
    names what supersedes it."""
    view = render_recent_results
    bound = {"kind": "lower-bound"}
    for held in (view.HOLDS, view.HOLDS_REPORTED, view.NO_STANDING):
        assert not view.superseded(bound, held), held
    for held in (view.SECOND_CERTIFICATE, view.SECOND_CERTIFICATE_REPORTED):
        for second in check_results.SECOND_PROOF_KINDS:
            assert not view.superseded({"kind": second}, held), (second, held)
    for second in check_results.SECOND_PROOF_KINDS:
        assert not view.superseded({"kind": second}, view.PENDING_ADOPTION), second
    for kind in check_results.KINDS:
        marked = view.superseded({"kind": kind}, view.SUPERSEDED)
        assert marked is (kind in check_results.BOUND_KINDS), kind
    records = view.load_records()

    def declared(extent: str) -> Record:
        later = {"result": "T-060", "extent": extent, "what": "The bound."}
        return {"kind": "case-exclusion", "superseded_by": [later]}

    for held in (view.NO_STANDING, view.SUPERSEDED):
        assert view.superseded(declared("whole"), held), held
        assert not view.superseded(declared("part"), held), held
        assert view.position_marks(declared("whole"), held, records) == ["superseded by T-060"]
        assert view.position_marks(declared("part"), held, records) == [
            "superseded in part by T-060"
        ]
    # The live register: the limit of a method derives the standing and is not marked.
    limit = records.results["T-003"]
    assert limit["kind"] == "method-limit"
    assert view.standing(limit, records) == view.SUPERSEDED
    assert view.position_marks(limit, view.SUPERSEDED, records) == []
    marked = [
        str(entry["id"])
        for entry in records.register.results
        if view.superseded(entry, view.standing(entry, records))
    ]
    derived = [
        entry
        for entry in marked
        if records.results[entry]["kind"] in check_results.BOUND_KINDS
        and not check_results.is_asymptotic(records.results[entry]["scope"])
    ]
    # Thirty since 2026-10-02, when Hosono's replayed rectangle certificates (T-045,
    # T-070) superseded T-030 at n = 18, T-020 at n = 19, T-021 at n = 20 and T-047 at
    # n = 26 and 29, the last counts each of them held; thirty-one later that day, when
    # the 1 October replays (T-074) beat Hosono's point certificates (T-044) at the last
    # of their counts; thirty-two since 3 October, when squarepacker's rescaling (T-078)
    # superseded Daniel's s(12) >= 15680/3951 (T-049); thirty-three since the merge of the
    # same day, when the replays recorded in parallel (T-063, T-069) beat Bašić and
    # Slivková's piercing bound (T-087) at both of its counts; thirty-four since 5 October,
    # when R071's replay (T-093) superseded R068 (T-043) at n = 17; thirty-five later that
    # day, when Hosono's n = 84 certificate of 5 October (T-094), decided here by
    # sqverify-fast, superseded T-071 at the last count it held; thirty-seven with
    # Hosono's mixed certificate on a declared net (T-096), which took n = 18 from both
    # of its rectangle entries, the replay T-045 and the report T-046; thirty-eight when
    # squarepacker's v1.1 (T-095) took n = 12's reported lower bound from T-078, and
    # thirty-nine when its replays took the verified one from T-079 the same day; forty
    # on 6 October, when the evening certificates of 4 October (T-091), decided the same
    # way as T-094, superseded T-072 at n = 76, its one count; forty-two when Evan
    # Daniel's exact optima (T-098) took the last counts of Couzo's first certificates
    # (T-057) and his second (T-092), the first upper bounds here to be superseded;
    # forty-three when Hosono's certificate on a finer declared net (T-099) took n = 18,
    # the one count T-096 held; forty-five when Evan Daniel's exact certificates of the
    # catalogue's packings (T-101) took the verified ceilings at n = 69, 83 and 87 from the
    # certificates of their pictures (T-088, T-089); forty-six when Hosono's check2
    # certificate at n = 20 (T-104) took both of that count's lanes, the last T-077 held;
    # forty-eight when the check2 certificates of n = 18 and 19 (T-102, T-103) took both
    # lanes there from T-099 and T-100, the one count each held; forty-nine when Hosono's
    # mixed certificate of 3 October for n = 52 (T-082), decided here by sqverify-fast,
    # took the last count T-070 held; fifty when T-117's exact rational refinements
    # took n = 105 and 292, the last verified ceilings T-056 held; fifty-four when
    # Guzhou0806's continuous-pose kernel (T-145) took both of n = 40's lower-bound lanes
    # from his clipped-corner transfer (T-133) on the same density; fifty-five on 12
    # October, when the regularized exact certificates (T-155) took n = 29's verified
    # ceiling from its interval certificate (T-009), the one count that held. The same
    # day the same kernels on his new-supports density (T-157) took both of n = 40's
    # lanes from T-145.
    # T-120..T-123 report exact side forms for historical source configurations; no
    # current frontier lane relies on these unverified catalogue assertions. Each claim
    # states its side cut where its root interval's ends agree. T-120's lies above the
    # ceiling T-125 holds at n = 102, so it is superseded; T-121..T-123's lie below the
    # outward-rounded rationals of the same configurations that T-098 holds, by about
    # 1e-19, so they are pending adoption and not superseded (think-h0d1). The ceiling at
    # n = 102 was T-146's from the house adoption of 11 October 2026, and is T-193's since
    # that of 23 October 2026 (think-ot5c).
    assert "T-120" in derived
    for entry in ("T-121", "T-122", "T-123"):
        assert entry not in marked
        assert view.standing(records.results[entry], records) == view.PENDING_ADOPTION
    assert view.position_marks(records.results["T-120"], view.SUPERSEDED, records) == [
        "superseded by T-193"
    ]
    # Gupta's confirmed fourteen-case refinement supersedes T-114's final ceiling.
    expected = {
        "T-001",
        "T-002",
        "T-009",
        "T-010",
        "T-015",
        "T-016",
        "T-017",
        "T-018",
        "T-019",
        "T-020",
        "T-021",
        "T-022",
        "T-024",
        "T-025",
        "T-026",
        "T-027",
        "T-028",
        "T-029",
        "T-030",
        "T-032",
        "T-033",
        "T-034",
        "T-037",
        "T-038",
        "T-039",
        "T-040",
        "T-041",
        "T-042",
        "T-043",
        "T-044",
        "T-045",
        "T-046",
        "T-047",
        "T-049",
        "T-050",
        "T-056",
        "T-057",
        "T-061",
        "T-070",
        "T-071",
        "T-072",
        "T-077",
        "T-078",
        "T-079",
        "T-087",
        "T-088",
        "T-089",
        "T-092",
        # Superseded at n = 12 on 8 November 2026, when unnir's certificate (T-274) took
        # the verified lower bound it held.
        "T-095",
        "T-096",
        "T-099",
        "T-100",
        "T-113",
        "T-114",
        "T-115",
        "T-116",
        "T-117",
        "T-120",
        "T-125",
        "T-129",
        "T-131",
        "T-133",
        "T-135",
        "T-137",
        "T-138",
        "T-145",
        "T-147",
        "T-148",
        "T-150",
        "T-159",
        "T-160",
        "T-163",
        "T-164",
        "T-166",
        "T-167",
        "T-158",
        "T-161",
        "T-162",
        "T-165",
        "T-168",
        "T-172",
        "T-175",
        "T-181",
        "T-183",
        "T-185",
        "T-189",
        "T-118",
        "T-128",
        "T-130",
        "T-140",
        "T-141",
        "T-149",
        "T-151",
        "T-152",
        "T-169",
        "T-170",
        "T-171",
        "T-198",
        "T-196",
        "T-199",
        "T-223",
        "T-226",
        "T-227",
        "T-228",
        "T-136",
        "T-173",
        "T-230",
        "T-239",
        "T-241",
        # T-252's s(44) = 7 supersedes Hosono's reported 2799/400 at n = 44, its one count.
        "T-177",
        "T-231",
        "T-248",
        "T-254",
        "T-255",
        "T-258",
        # T-176's s(39) >= 533/80 supersedes Hosono's check2 133/20 (T-110) at n = 39,
        # its one count, in both lanes.
        "T-110",
        # T-233's fine-net bounds supersede Hosono's check2 bounds of 6 October at n = 19,
        # 20, 26 and 27 (T-103 to T-106), one count each, in both lanes.
        "T-103",
        "T-104",
        "T-105",
        "T-106",
        # T-266's s(94) >= 2493/250 supersedes Özden's 1993/200 (T-262) at n = 94, its
        # one count, in both lanes.
        "T-262",
        # The adoption of issue 914 on 5 and 6 November 2026 took the last houses of
        # Francisco Couzo's #763 certificate (T-240), Evan Daniel's Kaggle descents (T-242),
        # Doğa Özden's 204 (T-264) and Kaelan Yim's 260 (T-265).
        "T-240",
        "T-242",
        "T-264",
        "T-265",
        # The adoption of 9 November 2026 took the last houses of Francisco Couzo's #844
        # certificate (T-256, 232 and 307), Doğa Özden's 299 (T-263) and Evan Daniel's
        # issue-914 certificates at 268 and 303 (T-270, T-272) to Özden's further
        # arrangements of them (T-275 to T-279).
        "T-256",
        "T-263",
        "T-270",
        "T-272",
        # Its later pass took 172, the last house of Evan Daniel's #845 certificate (T-257),
        # and 270, his #703 packing's only house (T-224), to Özden's further arrangements
        # of them (T-282, T-283).
        "T-224",
        "T-257",
        # The adoption of 11 November 2026 took 268, the only house of Doğa Özden's further
        # arrangement of T-270's packing (T-276), to his issue-945 certificate (T-289);
        # T-174 and T-186 keep their other houses.
        "T-276",
        # The adoption of 12 November 2026 (lane L107) took 179, the only house of Özden's
        # issue-954 certificate (T-291), to his further arrangement of it (T-294).
        "T-291",
        # The same day's lane L110 took 237, the only house of Francisco Couzo's 15 October
        # certificate (T-190), to Doğa Özden's issue-960 certificate (T-295).
        "T-190",
        # Lane L120 of 12 November 2026 took 269, the only house of Doğa Özden's issue-947
        # certificate (T-290), to his issue-962 certificate (T-296).
        "T-290",
        # Lane L132 took 269, the only house of Özden's issue-962 certificate (T-296), to his
        # issue-967 certificate (T-297) in the pass of 13 November 2026.
        "T-296",
        # Hyukdong Kim's exact degree-21 side at 297 (T-247), 3.4e-90 below T-174's and never
        # the house, is superseded once lane L154 adopted Joost de Winter's issue-977
        # certificate (T-299) there in the pass of 14 November 2026, 9.62e-04 below it.
        "T-247",
        # Lane L164 took 228, the only house of Doğa Özden's issue-983 certificate (T-300), to
        # Roberto Ono's issue-984 certificate (T-301) in the pass of 15 November 2026.
        "T-300",
        # Lane L181 took 90, the only house of jazivxt's issue-989 certificate (T-303), to
        # Joost de Winter's issue-997 certificate (T-304) in the pass of 16 November 2026.
        "T-303",
        # T-338 replaces T-304 at its only count, 90, on 2026-11-21.
        "T-304",
        # T-339 replaces T-294 at its only count, 179.
        "T-294",
        # T-344 replaces T-244 at its only count, 263, on 2026-11-22.
        "T-244",
        # Lane L187 took 204 and 232, the only houses of Evan Daniel's issue-914 certificate
        # there (T-268) and of Doğa Özden's issue-927 certificate (T-275), to JoeGun's
        # issue-1001 certificates (T-306, T-307) in the same pass.
        "T-268",
        "T-275",
        # T-142's s(28) >= 2297/400 and T-143's s(30) >= 2357/400 supersede Hosono's check2
        # bounds of 6 October at n = 28 and 30 (T-107, T-109), one count each, in both
        # lanes, on their censuses of 4 November, adopted in the pass of 17 November 2026.
        "T-107",
        "T-109",
        # T-132's fine-net bound supersedes Hosono's check2 bound of 6 October at n = 29
        # (T-108), its one count, in both lanes, adopted in the pass of 17 November 2026.
        "T-108",
        # Joost de Winter's #1018 (T-327) supersedes Hosono's fine-net bound at
        # n = 108 (T-216), its one count, in both lanes, from the pass of 18 November 2026.
        "T-216",
        # The pass of 18 November 2026 (think-i38n) took the last houses of nine results to
        # Mykhailo Polkovskyi's issue-1009 certificates (T-314 to T-326): T-302 at 147,
        # T-287 at 156, T-288 at 180, T-269 at 260, T-289 at 268, T-283 at 270, T-146 at
        # 292, T-277 at 299 and T-279 at 307. Doğa Özden's and Joost de Winter's
        # certificates of issues 1005 to 1007 (T-310 to T-313), never houses, are
        # superseded by his smaller ones at 262, 292 and 295 (T-319, T-323, T-324).
        "T-302",
        "T-287",
        "T-288",
        "T-269",
        "T-289",
        "T-283",
        "T-146",
        "T-277",
        "T-279",
        "T-310",
        "T-311",
        "T-312",
        "T-313",
        # The pass of 20 November 2026 (think-zqot) took 127, the only house of JoeGun's
        # issue-1001 certificate there (T-305), to Joost de Winter's issue-1020 certificate
        # (T-330), which supersedes it and his own two earlier stages that evening, never
        # houses (T-328, T-329).
        "T-305",
        "T-328",
        "T-329",
        # The pass of 20 November 2026 (think-78aj) took the last houses of three of them to
        # Joost de Winter's certificates of issues 1021, 1022 and 1031 (T-331 to T-333):
        # T-320 at 268, T-321 at 270 and T-325 at 299.
        "T-320",
        "T-321",
        "T-325",
        # The pass of 21 November 2026 (think-8yyy) took 172 and 199, the last houses of
        # Doğa Özden's T-282 and T-284, to Joost de Winter's re-solves (T-286, T-285), new
        # results under the owner's option D of 17 November 2026 (think-b0w5). Lane
        # w7-optd-1118 recorded Polkovskyi's and Yim's re-certifications (T-253, T-260,
        # T-280, T-281) as restatements under the same ruling (`restatements`), which read
        # superseded.
        "T-282",
        "T-284",
        "T-253",
        "T-260",
        "T-280",
        "T-281",
        # Lane i1038 took 228, the only house of Roberto Ono's issue-984 certificate
        # (T-301), to Doğa Özden's issue-1038 certificate (T-334) in the pass of 21
        # November 2026 UTC.
        "T-301",
        # T-336 superseded T-309 as the verified house at its only count, 305.
        "T-309",
        # T-340 superseded T-307 at its only count, 232, on 22 November 2026.
        "T-307",
        # T-341 and T-342 superseded the earlier houses at 127 and 305 on 23 November.
        "T-330",
        "T-336",
        # T-343 superseded T-308 at its only count, 264, on 23 November 2026.
        "T-308",
        # T-346 superseded T-343 at its only count, 264, on 7 December 2026.
        "T-343",
        # T-352 superseded T-219 at its only count, 271, and T-354 superseded T-221 at its
        # only count, 308, on 7 December 2026 (issue 1135, think-kfx0).
        "T-219",
        "T-221",
        # T-355 superseded T-346 at its only count, 264, on 7 December 2026.
        "T-346",
        # T-368 superseded T-334 at its only count, 228, on 7 December 2026.
        "T-334",
        # T-369 superseded the single-house predecessors at 105, 130, 156, 180, 182, 260,
        # 270, 272, 299, 304 and 307 on 7 December 2026 (issue 1063, think-3iqa).
        "T-229",
        "T-243",
        "T-259",
        "T-273",
        "T-315",
        "T-316",
        "T-318",
        "T-322",
        "T-326",
        "T-332",
        "T-333",
        # T-370 superseded T-306 (204), T-317 (210), T-324 (295), and T-299 (297) at
        # their only counts on 7 December 2026 (issue 1037, think-36ui).
        "T-299",
        "T-306",
        "T-317",
        "T-324",
        # Wave B (T-372, T-374, T-375; issues #1039, #1041, #1042, #1060) raised 98
        # verified lower bounds on 7 December 2026, superseding 41 earlier lower-bound
        # entries and T-373 (superseded in report order by T-374 and T-375).
        "T-048", "T-068", "T-069", "T-073", "T-074", "T-075", "T-076", "T-080", "T-082",
        "T-091", "T-094", "T-097", "T-102", "T-111", "T-132", "T-143", "T-144", "T-157",
        "T-176", "T-178", "T-200", "T-201", "T-202", "T-203", "T-204", "T-205", "T-206",
        "T-207", "T-208", "T-209", "T-210", "T-211", "T-212", "T-213", "T-214", "T-215",
        "T-217", "T-232", "T-233", "T-266", "T-327", "T-373",
        # T-379 (s(31) > 11956481/2000000 = 5.9782405) supersedes T-366 (2989/500 = 5.978)
        # at its only count, n = 31, on 10 December 2026 (issue #1177, think-t6c0).
        "T-366",
        # T-388 (#1060 V0-conditional reported lower bounds, 10 December 2026) supersedes
        # T-192 (n = 28, 1149/200) on n = 28's reported lane and supersedes T-387 (#1042
        # T-180-conditional reported lower bounds) on 60 counts (with V3/C3 T-375 already
        # superseding T-387 at n = 279).
        "T-192",
        "T-387",
        # T-390 (11 December 2026, #1198, think-79k7) supersedes T-355 at its only count,
        # n = 264 (1.880e-3 below T-355).
        "T-355",
        # Wave 2A (13 December 2026): T-393 (#1224) supersedes T-380 at n = 161 and 188;
        # T-395 (#1228) supersedes T-090 at its last count (n = 42); T-396 (#1222)
        # supersedes T-179 at its last count (n = 149) and T-365 at its last count
        # (n = 126).
        "T-090",
        "T-179",
        "T-365",
        "T-380",
        # Wave 2B (14 December 2026): T-399 (#1218) supersedes T-285 at its only count
        # (n = 199); T-400 (#1223) supersedes T-351 at its only count (n = 261); T-401
        # (#1223) supersedes T-278 at its only count (n = 303). T-370 retains 204, 295
        # and 297 after T-398 takes 210.
        "T-278",
        "T-285",
        "T-351",
        # Wave 3B (15 December 2026): T-403 (#1246, 220 strict lower bounds below 325)
        # raises every remaining non-reported-proved open count below 325, superseding
        # the last remaining counts of ten earlier lower-bound entries.
        "T-142",
        "T-180",
        "T-362",
        "T-372",
        "T-375",
        "T-388",
        "T-392",
        "T-393",
        "T-394",
        "T-395",
        # Wave 3 Stage 5A (#1243, 15 December 2026, T-404..T-409) replaces the last houses
        # of T-197 (155), T-352 (271), T-323 (292), and T-354 (308); T-174 keeps its
        # remaining houses beyond 206 and 306.
        "T-197",
        "T-323",
        "T-352",
        "T-354",
        # Wave 4 Stage 5 (15 December 2026): T-417 (#1253) closes n = 17, superseding
        # T-093 (Guzhou0806 R071); T-397 promoted to V3/C3 (#1227) closes n = 20,
        # superseding T-374's last held count.
        "T-093",
        "T-374",
        # Wave 2A Stage 5 (19 December 2026, #1277 and #1326, T-430..T-435): replaces the
        # last houses of T-341 (127), T-340 (232), T-406 (271), T-408 (306), T-409 (308),
        # and T-188 (211).
        "T-188",
        "T-340",
        "T-341",
        "T-396",
        "T-403",
        "T-406",
        "T-408",
        "T-409",
        "T-422",
        "T-429",
        "T-445",
        "T-446",
        "T-449",
        # Wave 4 Stage 5 (20 December 2026): T-382 promoted to V3/C3 (#1132 / #1355)
        # closes n = 31 at s(31) = 6, superseding T-379.
        "T-379",
        # Wave 6 PR 2 (27 December 2026): T-552 (#1463) and T-553 (#1468) supersede
        # T-468 on all three of its reported counts (n = 29, 41, 42).
        "T-468",
        # The adoption of 28 December 2026 (think-vaoh) took 72, the only house of Ender
        # Bailey's T-532, to the project's regularization of it (T-533), which supersedes it.
        "T-532",
        # Historical literature backfill (24 December 2026, think-pz9e): superseded
        # pre-project finite-case lower and upper bounds.
        "T-483",
        "T-485",
        "T-487",
        "T-488",
        "T-489",
        "T-490",
        "T-501",
        "T-503",
        "T-504",
        "T-505",
        "T-506",
        "T-507",
        "T-509",
        "T-510",
        "T-511",
        "T-512",
        "T-513",
        "T-514",
        "T-515",
        "T-516",
        "T-517",
        "T-518",
        "T-519",
        "T-523",
        "T-529",
        # Karakuş's general lower bound B(n) (T-584, #1494, 29 December 2026) reads as
        # superseded from registration because the standing view reads only the corpus
        # counts of a scope that includes any, and at each of them, 37 to 324, the record
        # holds an equal or stronger lower bound. Its 30 strict improvements, 442 to 1013,
        # lie beyond the corpus, which the view does not read for such a scope; whether a
        # straddling scope should read as current best there is think-9shf.
        "T-584",
    }  # fmt: skip
    # The house adoption of 11 October 2026 moved 42 case records to the smallest
    # confirmed and reviewed side the register held (think-fvz4): SQUISH's earlier packets
    # (T-113, T-115, T-116), the Rehwaldt refinements (T-117) and Ryan Xu's rational
    # certificates (T-125) lost their last houses, and four confirmed reports smaller than
    # their cases were never adopted, since a smaller one was (T-131, T-135, T-137, T-138).
    # Couzo's eight-case report of 8 October (T-128) and five-case follow-up (T-130),
    # pending adoption until then, hold case lanes at five counts and three, and are
    # unmarked. Rio Calle's n = 102 certificate (T-159) is superseded from the day it was
    # registered: T-146, the house there, is smaller. Kevin Fang's theorem (T-163) states
    # finite bounds at 211, 241, 273 and 307 that the houses there already beat, so it is
    # superseded at every count it holds, as its claim says. The adoption of 15 October
    # 2026 took the last counts of seven more: PingYou Ltd's n = 153 and 207 certificates
    # (T-148, T-147) and their refinements (T-166, T-167) to Mykhailo Polkovskyi's exact
    # certificates (T-173); Evan Daniel's n = 154 packing (T-160) and Couzo's issue 570
    # refinement of it (T-172) to his issue 586 (T-182); and PingYou's n = 302 refinement
    # (T-164) to issue
    # 583's certificate (T-181). Once a hold skipped only the held entry, the same day,
    # Robert Barnett's refinements (T-150) lost 146 and 261 to PingYou Ltd's re-solves of
    # them (T-168, T-169). PR 574's algebraic sides (T-174), held for the owner,
    # supersede nothing.
    # Francisco Couzo's 175 (T-185), registered on 15 October at his request, is
    # superseded from registration by T-158, the house at 175 since 12 October.
    # The adoption of 16 October 2026 took the last houses of nine more: Mykhailo
    # Polkovskyi's KKT refinements (T-186) those of T-158, T-161, T-162, T-165, T-175 and
    # T-181, Evan Daniel's 146 (T-187) T-168's, Couzo's 237 (T-190) T-183's, and T-190 is
    # below Couzo's issue-607 certificate (T-189) at the one count it states in the corpus.
    # The adoption of 17 October 2026, the first under the house rule, took the last houses
    # of eleven more for PR 574's certificates (T-174): Seth Rehwaldt's 68 (T-118),
    # Francisco Couzo's eight-case report (T-128), follow-up (T-130) and 10 October
    # certificates (T-140), Evan Daniel's record hunt (T-141), Daniil Ostashev's records
    # (T-149), SQUISH's fourth request (T-151), Couzo's 11 October certificates (T-152) and
    # PingYou Ltd's own re-solves at 261, 105 and 272 (T-169 to T-171).
    # The adoption of 19 October 2026 took 229 to Evan Daniel's update (T-199), which
    # supersedes his opening certificate of the day before (T-198), its only count.
    # The adoption of 22 October 2026 took 204, 227, 229 and 260 to Evan Daniel's
    # regularized views (T-225), the last houses of Joost de Winter's T-196, Daniel's
    # T-199 and Francisco Couzo's T-223; Couzo's #670, #672 and #675 rows (T-226 to
    # T-228), registered the same day, are superseded from registration.
    # The adoption of 23 October 2026 took 105 and 204 to Mykhailo Polkovskyi's re-solves
    # (T-229); T-174 and T-225 keep their other houses, so it supersedes no more entries.
    # The same pass's adoption of the nine algebraic houses (think-ot5c) took 259 from
    # SQUISH's third request (T-136) and 153 and 207 from Mishapolk's exact certificates
    # (T-173), the last houses of both; T-146 keeps 292 and T-186 its other houses.
    # The adoption of 24 October 2026 took 303 to Amund Kristiansen's certificate (T-239),
    # the only house of Evan Daniel's #728 certificate (T-230), which it supersedes.
    # The adoption of 25 October 2026 took 303 to Francisco Couzo's #763 certificate
    # (T-240), the only house of T-239, which it supersedes, and 268 from T-174, which keeps
    # its other houses. The same pass took 304 from T-186, which keeps its other houses, to
    # Evan Daniel's descent (T-242) of the packing Francisco Couzo certified at 304 (T-241),
    # which held no house; T-242's smaller side at its only count supersedes T-241.
    # The adoption of 31 October 2026 took 204, the last house of Polkovskyi's lower 204
    # file (T-231), to Evan Daniel's #845 (T-257). The same pass's validated certificates
    # supersede three entries that held no house: Daniel's opening 299 (T-248) by his
    # update (T-258), Couzo's #843 (T-254) by Polkovskyi's re-solve of it (T-259), and
    # Couzo's certificates of 28 October (T-255) by his #844 and Daniel's #845.
    # The adoption of 4 November 2026 took 299, the only house of Evan Daniel's update
    # (T-258), to Doğa Özden's further arrangement of it (T-263), which supersedes it, and
    # 204 to Özden's of #845's (T-264); T-257 keeps 172, 260 and 293.
    # The adoption of issue 914 took 175, 204, 268, 293, 303 and 304 on 5 November 2026
    # and 260 on 6 November 2026 to Evan Daniel's certificates (T-267 to T-273): the last
    # houses of T-240 (303), T-242 (268 and 304), T-264 (204) and T-265 (260), which they
    # supersede; T-186 and T-257 keep their other houses.
    # The adoption of 9 November 2026 took 232, 268, 299, 303 and 307 to Doğa Özden's
    # further arrangements (T-275 to T-279): the last houses of T-256 (232 and 307),
    # T-263 (299), T-270 (268) and T-272 (303), which they supersede.
    # The adoption of 11 November 2026 took 156, 180, 268 and 269 to Doğa Özden's
    # certificates of issues 943 to 947 (T-287 to T-290): the last house of T-276 (268),
    # which they supersede; T-174 and T-186 keep their other houses. The adoption of 12
    # November 2026 took 179, T-291's only house, to T-294, which supersedes it, 237, the
    # only house of T-190, to Özden's issue-960 certificate (T-295), which supersedes it,
    # and 269, the only house of T-290, to his issue-962 certificate (T-296), which
    # supersedes it. The pass of 13 November took 269, T-296's only house, on to his
    # issue-967 certificate (T-297), which supersedes it. The pass of 14 November took 297 to
    # Joost de Winter's issue-977 certificate (T-299), which supersedes T-247 there; T-174
    # keeps its other houses. The pass of 15 November took 228, T-300's only house, to Roberto
    # Ono's issue-984 certificate (T-301), which supersedes it, and 147, first adopted, to his
    # issue-985 certificate (T-302). The pass of 16 November took 90, T-303's only house, to
    # Joost de Winter's issue-997 certificate (T-304), which supersedes it, and 204 and 232,
    # T-268's and T-275's only houses, to JoeGun's issue-1001 certificates (T-306, T-307),
    # which supersede them; T-174 and T-186 keep their other houses.
    for entry in ("T-128", "T-130"):
        assert view.position_marks(
            records.results[entry], view.standing(records.results[entry], records), records
        )[0].startswith("superseded by T-174")
    assert set(derived) == expected
    assert len(derived) == len(expected)
    assert {
        "T-020", "T-021", "T-030", "T-043", "T-044", "T-047", "T-049", "T-057", "T-072",
        "T-056", "T-078", "T-079", "T-087", "T-088", "T-089", "T-092",
    } <= set(derived)  # fmt: skip
    # A mark names the results the case's bound rests on now. At n = 29 that was T-155's
    # regularized certificate from 12 October, and since the house adoption of 17 October
    # it is T-195, PR #622's tighter certificate of the same packing. At n = 69 its side is
    # exactly the side of Evan Daniel's certificate, below T-088's, so the case cites both
    # T-101's replays and T-155's decision for it.
    assert view.position_marks(records.results["T-009"], view.SUPERSEDED, records) == [
        "superseded by T-195"
    ]
    assert view.position_marks(records.results["T-088"], view.SUPERSEDED, records) == [
        "superseded by T-101 and T-155"
    ]
    assert {str(records.results[entry]["kind"]) for entry in derived} == {
        "lower-bound",
        "upper-bound",
    }
    # A result of another kind (or an asymptotic bound, which carries no finite-case
    # standing) is marked only where its entry declares the whole of it implied, and in
    # part where it declares a part (think-rl2b, think-pz9e).
    assert [entry for entry in marked if entry not in derived] == [
        "T-031",
        "T-491",
        "T-492",
        "T-495",
        "T-496",
        "T-497",
    ]
    in_part = [
        str(entry["id"])
        for entry in records.register.results
        if any(item["extent"] == "part" for item in entry.get("superseded_by") or [])
    ]
    assert in_part == ["T-023", "T-036"]
    # Each superseded bound names the results its cases' bounds rest on now.
    for entry in derived:
        by = view.superseding(records.results[entry], records)
        assert by, entry
        assert entry not in by, entry
    assert view.superseding(records.results["T-037"], records) == ("T-060",)
    # T-019's counts are held now by Overbeck's candidate equality (T-153, a report at C1)
    # on n = 17's reported lane, Fitzharding's reported optimality at n = 19 (T-194, V0/C1),
    # Mira Cult's confirmed exact optimality proof at n = 18 (T-383, V3/C3, 20 Dec 2026),
    # DrTorkal's exact optimality proof at n = 17 (T-417), and Strydom's exact optimality
    # proof at n = 19 (T-436, 19 Dec 2026).
    assert view.position_marks(records.results["T-019"], view.SUPERSEDED, records) == [
        ("superseded by T-153 (reported), T-194 (reported), T-383, T-417 and T-436")
    ]
    # Only a bound supersedes: at n = 13 and 46 a correction and an audit carry the
    # lower bound's evidence beside the optimality results that hold it, at n = 46 since
    # 2026-10-11 T-064's replays of Daniel's s(k^2 - 3) = k family with T-008.
    for n, other in ((13, "T-005"), (46, "T-004")):
        assert other in view.held(n, records).lower_holders
        assert records.results[other]["kind"] not in check_results.BOUND_KINDS
    lower = {"id": "T-999", "kind": "lower-bound", "scope": {"n_values": [13, 46]}}
    assert view.superseding(lower, records) == ("T-006", "T-008", "T-064")
    # An exact value is superseded by a proof, never by a construction: Trump's packing,
    # T-011, holds n = 11's upper bound and supersedes no proof of s(11).
    assert view.held(11, records).upper_holders == {"T-011"}
    exact = {"id": "T-999", "kind": "optimality", "scope": {"n_values": [11]}}
    assert view.superseding(exact, records) == ("T-060",)
    upper = {"id": "T-999", "kind": "upper-bound", "scope": {"n_values": [11]}}
    assert view.superseding(upper, records) == ("T-011",)
    # T-060 implies T-036's bound and T-112 its equality case (think-7df0, think-d1bd);
    # T-060 implies T-023's exclusion and not its count of the branch, and the whole of
    # T-031's exclusion, since no packing of eleven squares fits at side 96/25
    # (think-rl2b).
    expected = {
        "T-036": ["superseded in part by T-060 and T-112"],
        "T-023": ["superseded in part by T-060"],
        "T-031": ["superseded by T-060"],
    }
    for entry, marks in expected.items():
        record = records.results[entry]
        assert view.position_marks(record, view.standing(record, records), records) == marks


def test_a_superseding_report_is_named_as_one() -> None:
    """A result no replay has confirmed holds a case's reported bound and never its
    verified one, so where it supersedes an entry the mark says so after its id. Until
    T-082's replays raised it to C3 on 6 October, T-044's mark named it, a report at C1,
    beside the confirmed results, and the rule is held on the register with T-082 put
    back at C1. Since 12 October T-019's mark names one live report, T-153, Overbeck's
    candidate equality at n = 17, beside the confirmed T-093, T-102 and T-103."""
    view = render_recent_results
    records = view.load_records()
    record = records.results["T-044"]
    (mark,) = view.supersessions(record, view.standing(record, records), records)
    assert "T-440" in mark.by
    # Li's reported optimality claim at n = 26 (T-384, V0/C1), Karakus's reported
    # lower bound at n = 40 (T-551, V0/C0) and FFMeat's reported optimality claim at
    # n = 29 (T-552, V0/C0) hold their cases' reported lanes. Bailey's reported lower
    # bounds at n = 41, 42 (T-553, V0/C0) held 41's until de Winter's reported exact
    # s(41) (T-580, V0/C0, #1489) took it on 29 December 2026; 42 is no count of T-044.
    assert mark.reported == frozenset({"T-384", "T-551", "T-552", "T-580"})
    assert "T-384 (reported)" in mark.words()
    assert "T-551 (reported)" in mark.words()
    assert "T-552 (reported)" in mark.words()
    assert "T-580 (reported)" in mark.words()
    assert "T-553" not in mark.by
    assert "T-440 (reported)" not in mark.words()
    reported = {**records.results["T-440"], "confirmation": "C1"}
    before = dataclasses.replace(records, results={**records.results, "T-440": reported})
    (mark,) = view.supersessions(record, view.standing(record, before), before)
    assert mark.reported == {
        result for result in mark.by if before.results[result]["confirmation"] in ("C0", "C1")
    }
    assert mark.reported == {"T-440", "T-384", "T-551", "T-552", "T-580"}
    assert "T-440 (reported)" in mark.words()
    assert "T-391 (reported)" not in mark.words()
    other = records.results["T-037"]
    marks = view.position_marks(other, view.standing(other, records), records)
    assert marks
    assert all("(reported)" not in words for words in marks)
    other = records.results["T-019"]
    (mark,) = view.supersessions(other, view.standing(other, records), records)
    assert mark.reported == {"T-153", "T-194"}
    assert "T-153 (reported)" in mark.words()
    assert "T-194 (reported)" in mark.words()
    assert "T-383 (reported)" not in mark.words()
    assert "T-093 (reported)" not in mark.words()


def test_beyond_horizon_results_derive_standing_without_materialized_case_files() -> None:
    """Pure beyond-horizon results (n > 324) derive standing from kind and confirmation
    rather than collapsing to superseded when no case record is materialized above 324."""
    view = render_recent_results
    records = view.load_records()
    for result_id in ("T-442", "T-443"):
        rec = records.results[result_id]
        assert view.standing(rec, records) == view.HOLDS
        assert not view.superseded(rec, view.HOLDS)
    t444 = records.results["T-444"]
    assert view.standing(t444, records) == view.SECOND_CERTIFICATE_REPORTED
    assert not view.superseded(t444, view.SECOND_CERTIFICATE_REPORTED)


def stating(records: Any, sides: dict[int, str], **changes: Any) -> Record:
    """A source-only report at C0 whose evidence no case bound cites, T-129's dated n = 105
    report, stating `sides` as its claim and cut to them."""
    claim = ", ".join(f"s({n}) <= {side}" for n, side in sides.items())
    entry = {
        **records.results["T-129"],
        "verification": "V0",
        "confirmation": "C0",
        "evidence": ["E-daniel-375-dated-105-130-report"],
        "claim": f"Reported {claim}.",
    }
    return {**entry, "scope": {"n_values": list(sides)}, **changes}


def test_a_bound_better_than_its_cases_hold_is_pending_adoption_not_superseded() -> None:
    """Superseded means replaced. A bound no case bound rests on is superseded where its
    cases hold one at least as good as each it states, and named by the results that hold
    them; where one it states is strictly better, nothing has replaced it, and it is
    pending adoption, with no mark. Until 9 October T-128, eight sides below every ceiling
    its cases held, read "superseded by T-098, T-115, T-125 and T-127" (think-h0d1); it was
    pending adoption from then until the house adoption of 11 October 2026 took five of its
    sides into the case records (think-fvz4). T-122, a report of n = 152's exact side cut
    below the outward-rounded rational T-098 holds there, is pending adoption still."""
    view = render_recent_results
    records = view.load_records()
    evidence = records.register.evidence
    entry = records.results["T-122"]
    assert view.standing(entry, records) == view.PENDING_ADOPTION
    assert not view.superseded(entry, view.PENDING_ADOPTION)
    assert view.position_marks(entry, view.PENDING_ADOPTION, records) == []
    row = next(
        row for row in render_results.render().splitlines() if row.startswith("| T-122 ")
    )
    assert (
        f"| {status_line(entry, evidence, how=render_results.confirmed_how(entry, evidence))} |"
        in row
    )
    assert "superseded" not in row
    # No live entry has been both confirmed and pending adoption since the house adoption
    # of 11 October 2026. One raised to C3 by an independently re-implemented replay, as
    # T-128 was by its review of 10 October, renders as T-128 did, with no mark.
    confirmation_ref = "E-test-n152-upper-replay"
    evidence = {
        **evidence,
        confirmation_ref: {
            "id": confirmation_ref,
            "claim": "upper-bound",
            "scope": {"n_values": [152]},
            "origin": "replayed-here",
            "performed_by": "repository",
            "method": "exact-algebraic",
            "certificate": "a synthetic n152 upper-bound certificate",
            "replay": "a synthetic complete replay",
            "replay_status": "passed",
            "relationship_to_generator": "independent-implementation",
            "independence": {"coverage": {"extent": "full", "unit": "the n152 certificate"}},
        },
    }
    records = dataclasses.replace(
        records, register=dataclasses.replace(records.register, evidence=evidence)
    )
    confirmed = {
        **entry,
        "verification": "V3",
        "confirmation": "C3",
        "evidence": [*entry["evidence"], confirmation_ref],
    }
    held = view.standing(confirmed, records)
    assert held == view.PENDING_ADOPTION
    cell = status_line(
        confirmed,
        evidence,
        view.position_marks(confirmed, held, records),
        how=render_results.confirmed_how(confirmed, evidence),
    )
    assert cell == f"{CONFIRMED}, independently re-implemented"
    assert [finding.n for finding in check_standing.improvements(entry, records)] == [152]
    adopted = records.results["T-186"]
    assert view.standing(adopted, records) == view.HOLDS
    assert status_line(adopted, evidence) == CONFIRMED
    # A dated report above both ceilings is superseded by their current holders: T-174 at
    # 108 and, since the adoption of 23 October 2026, T-229 at 105.
    worse = stating(
        records,
        {105: "10.80607786551970463257490535044771520398745274", 108: "10.9048210123203566"},
    )
    assert view.standing(worse, records) == view.SUPERSEDED
    assert view.position_marks(worse, view.SUPERSEDED, records) == [
        "superseded by T-174 and T-369"
    ]
    # A tie is no improvement: use the case's complete current exact side.
    tie = stating(records, {105: records.cases[105]["verified_upper_bound"]["exact_form"]})
    assert view.standing(tie, records) == view.SUPERSEDED
    # Better at one count and beaten at another: pending adoption as a whole, as a result
    # that holds one case of several stands; superseded on the beaten case alone.
    mixed = stating(records, {105: "10.789303783742975", 108: "10.95"})
    assert view.standing(mixed, records) == view.PENDING_ADOPTION
    assert view.position_marks(mixed, view.PENDING_ADOPTION, records) == []
    alone = {**mixed, "scope": {"n_values": [108]}}
    assert view.standing(alone, records) == view.SUPERSEDED
    assert view.position_marks(alone, view.SUPERSEDED, records) == ["superseded by T-174"]
    assert view.standing({**mixed, "scope": {"n_values": [105]}}, records) == (
        view.PENDING_ADOPTION
    )
    # A result a case bound rests on holds it, whatever its words state.
    held = records.results["T-174"]
    assert view.standing(held, records) == view.HOLDS
    assert view.standing({**held, "claim": "Reported s(105) <= 10.79."}, records) == view.HOLDS
    # Two lanes are never mixed: a report can hold only the reported lane, so a reported
    # ceiling below its side replaces it there, while a replayed result improves on the
    # verified ceiling it is below.
    case = records.cases[105]
    lower = {**case["reported_upper_bound"], "value": "10.789", "exact_form": "10789/1000"}
    split = dataclasses.replace(
        records, cases={**records.cases, 105: {**case, "reported_upper_bound": lower}}
    )
    report = stating(records, {105: "10.7893"})
    assert view.standing(report, split) == view.SUPERSEDED
    assert view.standing({**report, "confirmation": "C3"}, split) == view.PENDING_ADOPTION


def activity(**changes: Any) -> Record:
    entry: Record = {
        "state": "in-analysis",
        "what": "The complete replay.",
        "since": "2026-09-29",
        "link": "think-20mv",
    }
    entry.update(changes)
    return {key: value for key, value in entry.items() if value is not None}


def problems(entry: Record | None, reviewed: str = "2026-10-01") -> list[str]:
    return activity_problems({"id": "T-999", "activity": entry}, reviewed)


def test_an_activity_is_held_to_its_fields_its_link_and_its_age() -> None:
    assert problems(None) == []
    assert problems(activity()) == []
    assert problems(activity(state="waiting", party="source")) == []
    for link in (
        "https://github.com/jlevy/squares/issues/247",
        "https://github.com/jlevy/squares/pull/267",
        "https://github.com/jlevy/squares/tree/claude/replay-wand125-n50-l740-local",
        "packing/frontier/results.yaml",
    ):
        assert problems(activity(link=link)) == [], link

    def one(entry: Record, reviewed: str = "2026-10-01") -> str:
        (problem,) = problems(entry, reviewed)
        return problem

    assert "activity.state" in one(activity(state="queued"))
    assert "names who" in one(activity(state="waiting"))
    assert "names who" in one(activity(state="waiting", party="wand125"))
    assert "names no party" in one(activity(party="source"))
    assert "activity.what is required" in one(activity(what=" "))
    assert "activity.link is required" in one(activity(link=None))
    assert "is not a bead" in one(activity(link="see the notes"))
    assert "is not a bead" in one(activity(link="packing/frontier/no-such-file.yaml"))
    assert "is not a bead" in one(activity(link="../outside.md"))
    assert "not a calendar date" in one(activity(since="September"))
    assert "after the register's last_reviewed" in one(activity(since="2026-10-02"))


def test_an_activity_expires() -> None:
    """One dated more than `ACTIVITY_MAX_AGE` days before the register's last review is
    refused, so "in analysis" cannot outlive the work unremarked. The age is read from
    the register's own date and never the clock."""
    assert ACTIVITY_MAX_AGE == 30
    assert problems(activity(since="2026-09-29"), "2026-10-29") == []
    (stale,) = problems(activity(since="2026-09-29"), "2026-10-30")
    assert "31 days old" in stale
    assert "re-date it" in stale


def test_the_registers_activities_pass_and_the_schema_knows_the_field() -> None:
    register = safe_load(check_results.RESULTS.read_text(encoding="utf-8"))
    carrying = [entry for entry in register["results"] if entry.get("activity")]
    for entry in carrying:
        assert activity_problems(entry, str(register["last_reviewed"])) == [], entry["id"]
        assert entry["activity"]["state"] in result_status.ACTIVITY_STATES
    schema = safe_load(
        (check_results.FRONTIER / "results.schema.yaml").read_text(encoding="utf-8")
    )
    field = schema["$defs"]["result"]["properties"]["activity"]
    assert field["properties"]["state"]["enum"] == list(result_status.ACTIVITY_STATES)
    assert field["properties"]["party"]["enum"] == list(result_status.PARTIES)
    assert "activity" not in schema["$defs"]["result"]["required"]
    assert check_results.main() == 0


def test_a_superseded_bound_names_only_the_lanes_that_replaced_it() -> None:
    """A report can hold only the reported lane, so where a reported ceiling below its side
    replaces it, it is superseded by that lane's holder alone, and not by the holder of a
    verified ceiling it is still below. Held on n = 105 with its reported ceiling put at
    10.789 under T-117's report and its verified one left with its house, T-130's until 15
    October 2026, then T-170's (think-h0d1) and T-174's, and T-229's since 23 October
    2026."""
    view = render_recent_results
    records = view.load_records()
    case = records.cases[105]
    lane = case["reported_upper_bound"]
    lower = {
        **lane,
        "value": "10.789",
        "exact_form": "10789/1000",
        "evidence": ["E-rehwaldt-couzo-refinements-2026-10-07-report"],
    }
    split = dataclasses.replace(
        records, cases={**records.cases, 105: {**case, "reported_upper_bound": lower}}
    )
    report = stating(records, {105: "10.7893"})
    assert view.standing(report, split) == view.SUPERSEDED
    assert view.lane_holders(105, split, "upper", ["verified", "reported"]) == {
        "T-117",
        "T-369",
    }
    assert view.superseding(report, split) == ("T-117",)
    # A bound whose words state nothing at the case is named by both lanes' holders.
    silent = {**report, "claim": "Reported an improvement at n = 105."}
    assert view.superseding(silent, split) == ("T-117", "T-369")
