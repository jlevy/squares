#!/usr/bin/env python3
"""The corpus now states what it can prove about rigidity, and only that.

`rigidity: null` means "not assessed", and it sat on 99 of 100 records while the
evidence to settle 94 of them was already committed. Two sound arguments were available:
a hit in the translation escape screen exhibits a motion and so certifies NOT rigid, and
a perfect square is an exact tiling with no slack and so is rigid outright.

The direction of the screen is the whole point. A hit is strong and a miss is weak, so
these tests hold the asymmetry in place: no record may claim rigidity on a miss, and a
packing the catalogue calls "Rigid." may be called rigid here only on an argument of our
own, because promoting a source's word to a first-party claim is the conflation the field
split was built to prevent. Three of the four annotated packings therefore stay
`undetermined`; `n = 5` left that state on 2026-09-03 by being proved (`T-014`), not by
being annotated.
"""

from __future__ import annotations

import math
from pathlib import Path

import pytest
import yaml
from mpmath import mp

import devtools.assess_frontier_rigidity as assess
from devtools.assess_frontier_rigidity import (
    ESCAPE_EVIDENCE,
    TILING_EVIDENCE,
    plan,
    screen_cases,
)
from devtools.screen_translation_escape import PRIMARY_TOLERANCE, load_record, translated
from sqpack.assurance import check_case_semantics
from sqpack.known_best import KNOWN_BEST_CORPUS
from sqpack.verify import float_sign, verify_packing

#: The assessment's outcome at each corpus this test has seen. The 1-100 literals stay as
#: the golden for the inspected hundred; a wider corpus is pinned here when it lands, so
#: a record silently changing property still fails (think-93on). Each value counts the
#: not-rigid records, the locally-rigid records, and lists the undetermined ones.
GOLDEN_BY_CORPUS: dict[str, tuple[int, int, list[int]]] = {
    # Couzo's packings (T-056) replaced the renderings the screen excluded at n = 68, 103,
    # 105, 110 and 131, and the screen found a translating square in each; the catalogue's
    # packing replaced the last, n = 69, on 2026-10-05 (T-088), and the same holds there.
    "n=1..100": (86, 13, [40]),
    "n=1..200": (182, 17, [40]),
    # The adoption of 7 December 2026 (think-kfx0) moved 308 to Evan Daniel's issue-1135
    # packing (T-354), which had no single translating square; T-409 (15 December 2026,
    # #1243) replaced T-354 with a packing having 65 movable squares, returning 308 to
    # not-rigid, and Wave 4 (#1260, T-423) proved Ellsworth's n = 28 packing locally
    # rigid, leaving only n = 40 undetermined.
    "n=1..324": (302, 21, [40]),
}

ROOT = Path(__file__).resolve().parent.parent
FRONTIER = ROOT / "frontier"
CATALOGUE_RIGID = (5, 11, 28, 40)
# Adopted packings outside the catalogue's annotated four where no single square translates.
ADOPTED_IMMOBILE: tuple[int, ...] = ()


def _case(n: int) -> dict:
    text = (FRONTIER / f"n-{n:03d}.md").read_text(encoding="utf-8")
    return yaml.safe_load(text.split("---", 2)[1])["packing"]


def _rigidity(n: int) -> dict:
    block = _case(n)["rigidity"]
    assert block is not None, f"n={n} still carries rigidity: null"
    return block


def _by_property() -> dict[str, list[int]]:
    grouped: dict[str, list[int]] = {}
    for n in KNOWN_BEST_CORPUS.numbers:
        grouped.setdefault(_rigidity(n)["property"], []).append(n)
    return grouped


def test_every_record_now_carries_an_assessment() -> None:
    """Null meant "not assessed". Nothing is unassessed any more."""
    grouped = _by_property()
    not_rigid, locally_rigid, undetermined = GOLDEN_BY_CORPUS[KNOWN_BEST_CORPUS.label]
    assert sum(len(v) for v in grouped.values()) == KNOWN_BEST_CORPUS.count
    assert sorted(grouped) == ["locally-rigid", "not-rigid", "undetermined"]
    assert len(grouped["not-rigid"]) == not_rigid
    # The tilings plus two first-party arguments: n=11's tangent cones and n=5's T-014.
    assert len(grouped["locally-rigid"]) == locally_rigid
    assert grouped["undetermined"] == undetermined


def test_rigid_records_are_exactly_the_tilings_plus_n5_and_n11() -> None:
    """Rigidity is claimed only where an argument exists, never from a screen miss."""
    perfect = [n for n in KNOWN_BEST_CORPUS.numbers if math.isqrt(n) ** 2 == n]
    assert _by_property()["locally-rigid"] == sorted([*perfect, 5, 11, 28])
    for n in perfect:
        assert _rigidity(n)["evidence"] == [TILING_EVIDENCE]
        assert _rigidity(n)["assurance"] == "verified"
    # n=11 rests on the tangent-cone work, n=5 on the order-2m proof reviewed as T-014,
    # and n=28 on the exact simultaneous-motion isolation proof T-423 (#1260); none is
    # anything this assessment derived.
    for n in (5, 11, 28):
        assert TILING_EVIDENCE not in _rigidity(n)["evidence"]
        assert ESCAPE_EVIDENCE not in _rigidity(n)["evidence"]


def test_no_record_claims_rigidity_from_a_screen_miss() -> None:
    """The asymmetry that makes the screen sound: hits prove, misses do not."""
    for n in KNOWN_BEST_CORPUS.numbers:
        block = _rigidity(n)
        if ESCAPE_EVIDENCE in block["evidence"]:
            assert block["property"] in {"not-rigid", "undetermined"}, (
                f"n={n} claims {block['property']} on escape-screen evidence"
            )


def test_the_catalogues_rigid_annotation_is_not_promoted_to_our_finding() -> None:
    """The conflation the split exists to prevent, held in place by a test.

    `n = 5` left the undetermined bucket on 2026-09-03, and how it left is the whole
    point: not by adopting the annotation but by proving the statement. What this now
    asserts for it is the basis -- a verified first-party formal claim resting on this
    repository's own local-rigidity record -- which is a stricter test of the same rule.
    """
    for n in CATALOGUE_RIGID:
        assert _case(n)["reported_upper_bound"]["catalogue_rigid"] == "rigid"
    for n in (40,):
        assert _rigidity(n)["property"] == "undetermined", (
            f"n={n}: the catalogue's word became our claim"
        )
    twenty_eight = _rigidity(28)
    assert twenty_eight["property"] == "locally-rigid"
    assert twenty_eight["assurance"] == "verified"
    assert twenty_eight["method"] == "exact-algebraic"
    assert "E-n028-gold14526-1260-isolation-cleanroom" in twenty_eight["evidence"]
    assert ESCAPE_EVIDENCE not in twenty_eight["evidence"]
    five = _rigidity(5)
    assert five["property"] == "locally-rigid"
    assert five["assurance"] == "verified"
    assert five["method"] == "proof-audited"
    assert "E-n005-fixed-side-local-rigidity" in five["evidence"]
    assert ESCAPE_EVIDENCE not in five["evidence"]


def test_the_immobile_records_are_exactly_the_tilings_and_the_annotated_four() -> None:
    """An independent partition that agrees with the catalogue's own four plus T-354 at 308.

    The screen knows nothing about the catalogue. That it finds no movable square in
    exactly the tilings, the catalogue's four (n = 5, 11, 28, 40) and Evan Daniel's
    issue-1135 packing at n = 308 (T-354) is a real cross-check on both.
    """
    cases, _excluded = screen_cases()
    immobile = sorted(n for n, case in cases.items() if case["movable_square_count"] == 0)
    perfect = [n for n in KNOWN_BEST_CORPUS.numbers if math.isqrt(n) ** 2 == n]
    assert immobile == sorted([*perfect, *CATALOGUE_RIGID, *ADOPTED_IMMOBILE])


@pytest.mark.parametrize("n", [10, 17, 31, 47, 73])
def test_the_exhibited_motion_is_real(n: int) -> None:
    cases, _excluded = screen_cases()
    assert _rigidity(n)["property"] == "not-rigid"
    certificate = cases[n]["movable_squares"][0]
    squares, side, _ids = load_record(n)
    direction = (
        mp.mpf(certificate["direction"]["x"]),
        mp.mpf(certificate["direction"]["y"]),
    )
    moved = translated(
        squares, certificate["square_index"], direction, mp.mpf(certificate["slide_distance"])
    )
    report = verify_packing(
        moved,
        side,
        sign=float_sign(mp.mpf(PRIMARY_TOLERANCE)),
        check_shapes=False,
        bucket=True,
    )
    assert report.valid, f"n={n}: the motion this record calls a certificate does not replay"


def test_the_scope_names_the_square_it_moved() -> None:
    """A claim a reader cannot check is not evidence."""
    cases, _excluded = screen_cases()
    for n, case in cases.items():
        if case["movable_square_count"] == 0:
            continue
        block = _rigidity(n)
        if ESCAPE_EVIDENCE not in block["evidence"]:
            # Stronger exact-algebraic classification (e.g. n = 17 six-ball T-418) owns
            # the rigidity block instead of the single-square escape screen.
            assert block["assurance"] == "verified"
            continue
        index = case["movable_squares"][0]["square_index"]
        assert f"Square {index} of the retained witness" in block["scope"]


def test_rigidity_evidence_must_resolve_and_cover_its_case() -> None:
    """Until this check existed, rigidity refs were the one kind nothing resolved."""
    case = _case(31)
    covered = {
        ESCAPE_EVIDENCE: {"scope": {"n_values": [31]}},
        "E-other": {"scope": {"n_values": [7]}},
    }
    assert not [e for e in check_case_semantics(case, covered) if "rigidity" in e]

    case["rigidity"]["evidence"] = ["E-does-not-exist"]
    assert any("rigidity: unknown evidence" in e for e in check_case_semantics(case, covered))

    case["rigidity"]["evidence"] = ["E-other"]
    assert any(
        "rigidity: evidence E-other does not cover" in e
        for e in check_case_semantics(case, covered)
    )


def test_the_assessment_is_reproducible() -> None:
    """--check must fail on a hand edit rather than accepting it."""
    assert not [n for n, _p, text, desired in plan() if text != desired]


@pytest.mark.parametrize("mutation", ["case", "scope", "null", "boolean-case"])
def test_preserving_owned_rendering_refuses_changed_metadata(mutation: str) -> None:
    existing = (assess.FRONTIER / "n-088.md").read_text()
    _, front, body = existing.split("---\n", 2)
    document = yaml.safe_load(front)
    if mutation == "case":
        document["packing"]["n"] = 108
    elif mutation == "scope":
        document["packing"]["rigidity"]["scope"] = "A different packing."
    elif mutation == "null":
        document["packing"]["rigidity"] = None
    else:
        document["packing"]["n"] = True
    regenerated = "---\n" + yaml.safe_dump(document, sort_keys=False) + "---\n" + body
    with pytest.raises(ValueError, match="mismatched rigidity metadata"):
        assess.preserve_block_rendering(existing, regenerated, 88)


def test_preserving_last_frontmatter_block_keeps_the_yaml_envelope() -> None:
    existing = (assess.FRONTIER / "n-088.md").read_text()
    _, front, body = existing.split("---\n", 2)
    document = yaml.safe_load(front)
    case = document["packing"]
    case["rigidity"] = case.pop("rigidity")
    reordered = "---\n" + yaml.safe_dump(document, sort_keys=False) + "---\n" + body
    preserved = assess.preserve_block_rendering(reordered, reordered, 88)
    assert preserved == reordered
    assert yaml.safe_load(preserved.split("---\n", 2)[1]) == document


@pytest.mark.parametrize(
    "record",
    [
        pytest.param(
            {
                "verified_upper_bound": {"value": "3.0001"},
                "verified_lower_bound": {"value": "3"},
            },
            id="side above k",
        ),
        pytest.param(
            {"verified_upper_bound": {"value": "3"}, "verified_lower_bound": {"value": "2.9"}},
            id="side below k",
        ),
        pytest.param({}, id="no verified bounds"),
        pytest.param(
            {"reported_upper_bound": {"value": "3.0"}}, id="reported but not verified"
        ),
    ],
)
def test_the_tiling_claim_refuses_when_the_side_is_not_pinned_at_k(record) -> None:
    """The tiling argument rests on the side, not on `n`.

    A perfect square `n` is necessary for the tiling argument and not sufficient: what
    makes the packing a tiling is that the side is exactly `k`, which is a property of
    the record. The first version of the assessor read only `math.isqrt(n)` and never
    opened the record, so a perfect-square case whose retained side had regressed above
    `k` would still have been stamped `verified` `locally-rigid` with scope text
    asserting "no slack anywhere". The claims were all true at the time; nothing checked
    them, and `--check` could not have caught it either, because it regenerates from the
    same assumption. This is the check that can fail.
    """
    cases, excluded = assess.screen_cases()
    with pytest.raises(assess.RigidityAssessmentError, match="do not pin the side"):
        assess.rigidity_for(9, cases, excluded, record)


def test_the_tiling_claim_is_written_when_the_side_is_pinned() -> None:
    """The positive half, so the test above is not passing for a trivial reason."""
    cases, excluded = assess.screen_cases()
    pinned = {
        "verified_upper_bound": {"value": "3"},
        "verified_lower_bound": {"value": "3"},
    }
    block = assess.rigidity_for(9, cases, excluded, pinned)
    assert block is not None
    assert block["property"] == "locally-rigid"
    assert block["assurance"] == "verified"
    assert "verified above and below at exactly 3" in block["scope"]
