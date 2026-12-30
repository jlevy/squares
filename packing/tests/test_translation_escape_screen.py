#!/usr/bin/env python3
"""Replay, contract, and mutation controls for the single-square translation screen.

The screen's whole value is that a hit is a certificate rather than an opinion, so the
controls here are about whether the certificate could fail: an independent rescreen of
small records, the closed forms the certified slides must equal, the catalogue's own
rigidity flags, and a mutation that must break the replay.  A screen whose replay
accepts an overstated slide is not checking anything.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import mpmath as mp
import pytest
import yaml

from devtools import screen_translation_escape
from devtools.screen_translation_escape import (
    DIGITS,
    OUTPUT,
    PRIMARY_TOLERANCE,
    ROOT,
    SEPARATING,
    SHAPE_RESIDUAL_LIMIT,
    SLIDING,
    ActiveContacts,
    RecordGeometry,
    check_sample,
    identity_errors,
    load_record,
    manifest_entries,
    schema_errors,
    screen_corpus,
    screen_errors,
    screen_record,
    shape_residual,
    translated,
)
from sqpack.known_best import KNOWN_BEST_CORPUS, parse_unitsquare_svg, unitsquare_witness
from sqpack.verify import float_sign, verify_packing
from sqpack.witness import witness_document

FRONTIER = ROOT / "frontier"
GOLDEN_SCREENED = {"n=1..100": 100, "n=1..200": 200, "n=1..324": 324}
#: The UnitSquare renderings expose six-decimal polygon coordinates, so their shape
#: residual exceeds the screen's limit and they are excluded by measurement (think-ecqk).
#: n = 68, 103, 105, 110 and 131 were excluded the same way until their records moved to
#: Couzo's binary64 packings (T-056) on 2026-09-29, and n = 69, the last, until its record
#: moved to the catalogue's packing (T-088) on 2026-10-05. None is excluded now; the
#: retained rendering of n = 69 is still what the exclusion is tested on.
GOLDEN_EXCLUDED: dict[str, list[int]] = {
    "n=1..100": [],
    "n=1..200": [],
    "n=1..324": [],
}
#: The retained UnitSquare rendering the exclusion controls are built from.
RENDERING = ROOT / "resources/web/known-best-packings/unitsquare/n069.svg"


def _rendering_entry(directory: Path) -> dict[str, Any]:
    """A manifest entry for the n = 69 rendering's witness, written where the test says.

    The corpus no longer draws on a rendering, so the control the screen's exclusion needs
    is built from the retained bytes, exactly as the atlas built n = 69 until 2026-10-05.
    """
    geometry = parse_unitsquare_svg(RENDERING.read_text(encoding="utf-8"), expected_n=69)
    witness = unitsquare_witness(
        69, geometry, source_path=str(RENDERING), source_url="https://example.invalid/n069.svg"
    )
    path = directory / "n-069-rendering.yaml"
    path.write_text(
        witness_document(witness, schema="../witness.schema.yaml"), encoding="utf-8"
    )
    return {
        "n": 69,
        "reported_side": geometry.side,
        "witness": {"path": str(path)},
        "source": {"kind": "unitsquare-rendering"},
    }


#: Cases whose movable-square count differs between the screen's four tolerances; each
#: still carries a replayed hit at the primary tolerance. Couzo's and de Winter's poses
#: carry binary64 coordinates, so a contact gap near the tightest tolerance moves more
#: of them than it moved the 28-digit records they replaced. The house adoption of 11
#: October 2026 (think-fvz4) moved the n = 1..324 list only at adopted counts: 23 of them
#: left it and 156 and 232 joined it. Its pass of 12 October moved it at its own nine:
#: 176 and 270 joined, and 238, 271, 272 and 304 left. The pass for issue 528 (T-158)
#: moved it at its three: 175 and 264 joined, and 232 stayed; that for issue 552 (T-160)
#: at 154, which left. The pass of 15 October 2026 moved it at its eight: 154 and 304
#: joined, and 211 and 302 left; once a hold skipped only the held entry, its ten next
#: candidates moved it again: 129 and 204 joined, and 156, 176 and 303 left. The
#: adoption of 16 October 2026 (think-z7wn) moved it at its fifteen: 176 joined. The
#: adoption of 17 October 2026 (think-3mry) moved it at its 37: 86, 132 and 181 joined,
#: and 110, 130, 179, 180, 210, 239 and 268 left (the shorter lists, which had not taken
#: 176 in, are the same list cut at their corpora). The adoption of 19 October 2026
#: moved it at its four: 229 joined, the dilation of a binary64 packing. The adoption of
#: 20 October 2026 moved it at its five: 154 left, 308 stayed off it, 204 stayed, and 227
#: and 260 joined. De Winter's certificates there (T-196) keep at least 1e-9 from every wall
#: and every pair, between the screen's 1e-10 and 1e-8, so every square moves at the two
#: tighter tolerances and 26 and 11 at the two looser. The adoption of 21 October 2026
#: moved it at its two: 270 left, its exact certificate's least margins being 1e-20 and
#: above every tolerance, and 260 stayed on Couzo's certificate (T-223, think-xu4d). The
#: adoption of 22 October 2026 (think-ql4v) moved it at its four, to Evan Daniel's
#: regularized views (T-225), least margins 1e-20: 260 left, and 204, 227 and 229 stayed.
#: The adoption of 23 October 2026 (think-4h23) moved it at its two, to Mykhailo
#: Polkovskyi's #719 re-solves (T-229): 105 joined, its least margins 5e-21 against every
#: wall and 1e-20 between pairs, and 204 stayed. The same pass (think-icp1) moved it at
#: 303, to Evan Daniel's dilation certificate of issue 728 (T-230): 303 joined, the
#: dilation of a binary64 packing, as 229 did, its least margins 6.0e-13 against every wall
#: and 1.2e-12 between pairs, at the screen's tightest tolerance of 1e-12. The adoption of
#: 24 October 2026 (think-h01y) moved 204 to the release's lower 204 file (T-231), its least
#: margins 5e-21 and 1e-20, and 204 stayed; the same pass (think-tqb5) moved 303 again, to
#: Amund Kristiansen's dilation certificate of issue 755 (T-239): 303 stayed, its least
#: margins 6.0e-13 and 1.2e-12 again. The adoption of 25 October 2026 (think-bk9r) moved
#: 268 and 303 to Francisco Couzo's issue-763 certificates (T-240): 268 joined and 303
#: stayed, each certificate's least margins 1e-15 against every wall and 2.1e-13 between
#: pairs, below the screen's tightest tolerance of 1e-12. The adoption of 26 October 2026
#: (think-3anz) moved 268 again, to Evan Daniel's descent of Vladislav Lavrentev's packing
#: (T-242): 268 stayed, its least margins 5e-21 against every wall and 1e-20 between pairs.
#: The adoption of issue 914 on 5 and 6 November 2026 (think-lrj4) moved it at its seven, to
#: Evan Daniel's certificates (T-267 to T-273): 268 left, its new certificate stable across
#: the tolerances, and 175, 204, 260, 293, 303 and 304 stayed. The adoption of 9 November
#: 2026 (think-463r) moved it at its five, to Doğa Özden's rationally promoted certificates
#: (T-275 to T-279), each with three squares on a wall and 31 to 61 more within 1e-12 of
#: one (review F4 of #927 to #931): 268 joined and 303 left, and 232, 299 and 307 stayed.
#: The same day's later pass (think-he66) moved it at its two, to his certificates of issues
#: 935 and 936 (T-282, T-283): 172 left, its new certificate stable across the tolerances,
#: and 270 joined, with three squares on a wall and 31 more 7.3e-8 to 2.9e-6 from one
#: (review F4 of #935 and #936).
#: The pass of 15 November 2026 (think-17ex) moved it at 147 and 228, to Roberto Ono's
#: certificates (T-302, T-301), each opened from contact by about 3e-10 between pairs and
#: touching three walls: both joined. The same pass (think-i8y9) moved it at 90, from the
#: grid to jazivxt's certificate (T-303), a contact arrangement opened by about 1.2e-12
#: between pairs and 2.1e-15 from the left and bottom walls: 90 joined.
#: The pass of 16 November 2026 (think-0y9m) moved it at 127 and 305 from T-174, at 204
#: from T-268, 232 from T-275 and 264 from T-186, to JoeGun's certificates (T-305 to T-309),
#: each opened from contact by about 1e-11 or 1e-12 between pairs and touching three walls:
#: 127 and 305 joined, and 204, 232 and 264 stayed.
#: The pass of 18 November 2026 (think-i38n) moved it at thirteen, to Mykhailo Polkovskyi's
#: certificates of issue 1009 (T-314 to T-326), each clearing every wall by at least 1e-28
#: and every pair by at least 2e-28: 147, 156 and 268 left, their new certificates stable
#: across the tolerances; 210, 262, 272 and 292 joined; and 180, 260, 270, 295, 299 and 307
#: stayed, 295 stable as before. Lane w7-optd-1118 (think-8yyy) screened Joost de Winter's
#: re-solves of T-282's arrangement (T-286, T-285) for the 21 November adoption at 172 and
#: 199. With those houses, 199 left and 172 stayed out.
#: Re-screening the adopted counts with the screen's own `--update --n` rebuilds the
#: retained screen byte for byte.
GOLDEN_UNSTABLE = {
    "n=1..100": [
        68,
        84,
        86,
        88,
    ],
    "n=1..200": [
        68,
        84,
        86,
        88,
        105,
        106,
        # 110 joined on 23 December 2026 (Wave 5A, T-460, #1372).
        110,
        # 127 joined on 16 November 2026 with JoeGun's certificate there (T-305,
        # think-0y9m), a near-contact arrangement opened by about 1.1e-11; 204, 232 and
        # 264 stayed with his certificates there (T-306 to T-308), and 305 joined with
        # T-309, opened the same way.
        127,
        129,
        # 130 joined on 7 December 2026 with Joost de Winter's issue-1063 enclosure (T-369,
        # think-3iqa).
        130,
        # 132 left on 11 November 2026: Joost de Winter's certificate there (T-292,
        # think-bcfs) is stable across tolerances.
        146,
        # 147 joined on 15 November 2026 with Roberto Ono's certificate there (T-302,
        # think-17ex), and 228 with his certificate there (T-301): their least pair margins,
        # 3.0e-10 and 2.4e-10, lie between the screen's tolerances, as T-196's did. 147 left
        # on 18 November 2026: Mykhailo Polkovskyi's certificate there (T-314, think-i38n)
        # is stable across tolerances.
        # 172 left on 9 November 2026: Doğa Özden's certificate there (T-282, think-he66) is
        # stable across tolerances. 156 and 180 joined on 11 November 2026 with his
        # certificates there (T-287, T-288, think-xq4o); 156 left on 18 November 2026 with
        # Polkovskyi's re-solve of it (T-315), and 180 stayed with his of T-288 (T-316).
        # 199 left on 21 November: Joost de Winter's re-solve there (T-285, think-8yyy) is
        # stable across tolerances, and 172 stays out with his re-solve of T-282 (T-286).
        175,
        176,
        177,
        # T-339 at 179 changes the screen's outcome across tolerances.
        179,
        180,
        181,
        # 199 rejoined on 14 December 2026 (Wave 2B, T-399, #1218).
        199,
    ],
    "n=1..324": [
        68,
        84,
        86,
        88,
        105,
        106,
        # 110 joined on 23 December 2026 (Wave 5A, T-460, #1372).
        110,
        # 127 joined on 16 November 2026 with JoeGun's certificate there (T-305,
        # think-0y9m), a near-contact arrangement opened by about 1.1e-11; 204, 232 and
        # 264 stayed with his certificates there (T-306 to T-308), and 305 joined with
        # T-309, opened the same way.
        127,
        129,
        # 130 joined on 7 December 2026 with Joost de Winter's issue-1063 enclosure (T-369,
        # think-3iqa).
        130,
        # 132 left on 11 November 2026: Joost de Winter's certificate there (T-292,
        # think-bcfs) is stable across tolerances.
        146,
        # 147 joined on 15 November 2026 with Roberto Ono's certificate there (T-302,
        # think-17ex), and 228 with his certificate there (T-301): their least pair margins,
        # 3.0e-10 and 2.4e-10, lie between the screen's tolerances, as T-196's did. 147 left
        # on 18 November 2026: Mykhailo Polkovskyi's certificate there (T-314, think-i38n)
        # is stable across tolerances.
        # 172 left on 9 November 2026: Doğa Özden's certificate there (T-282, think-he66) is
        # stable across tolerances. 156 and 180 joined on 11 November 2026 with his
        # certificates there (T-287, T-288, think-xq4o); 156 left on 18 November 2026 with
        # Polkovskyi's re-solve of it (T-315), and 180 stayed with his of T-288 (T-316).
        # 199 left on 21 November: Joost de Winter's re-solve there (T-285, think-8yyy) is
        # stable across tolerances, and 172 stays out with his re-solve of T-282 (T-286).
        175,
        176,
        177,
        # T-339 at 179 changes the screen's outcome across tolerances.
        179,
        180,
        181,
        # 199 rejoined on 14 December 2026 (Wave 2B, T-399, #1218).
        199,
        # 204 left on 7 December 2026: T-370's issue-1037 certificate there (think-36ui)
        # is stable across tolerances.
        206,
        # 207 left on 23 October 2026: T-174's algebraic witness there is stable across
        # tolerances (think-ot5c). 210 joined on 18 November 2026 with Mykhailo Polkovskyi's
        # certificate there (T-317, think-i38n).
        210,
        227,
        228,
        # 229 left on 7 December 2026 (think-kfx0): Evan Daniel's issue-1135 certificate
        # there (T-348) is stable across tolerances.
        232,
        # 240 joined on 7 December 2026 (think-kfx0) with Evan Daniel's issue-1135
        # certificate there (T-350).
        240,
        241,
        259,
        # 260, 293 and 299 joined on 31 October 2026, with the new witnesses the adoption
        # wrote there (think-3guf), whose margins are 1e-12 and 1e-20 dilations.
        260,
        # 261 left on 14 December 2026 (Wave 2B, T-400, #1223): stable across tolerances.
        # 262 joined on 18 November 2026 with Polkovskyi's certificate there (T-319).
        262,
        # T-344 at 263 changes the screen's outcome across tolerances.
        263,
        # 264 left on 7 December 2026: Joost de Winter's issue-1127 certificate there
        # (T-355) is stable across tolerances.
        266,
        267,
        # 268 left on 5 November 2026, when the adoption of issue 914 (T-270) wrote a
        # witness stable across tolerances there (think-lrj4), joined again on 9 November
        # 2026 with Doğa Özden's further arrangement of it (T-276, think-463r), and left
        # again on 18 November 2026 with Polkovskyi's further arrangement of T-289's (T-320).
        # It joined again on 20 November 2026 with Joost de Winter's certificate there
        # (T-331, think-78aj), whose margins are about 1e-59.
        268,
        # 269 left on 13 November 2026: Doğa Özden's certificate of issue 967 there (T-297,
        # think-n73d) is stable across tolerances.
        # 270 joined on 9 November 2026 with Doğa Özden's further arrangement of T-224's
        # packing (T-283, think-he66).
        270,
        # 272 and 292 joined on 18 November 2026 with Polkovskyi's certificates there
        # (T-322, T-323). 273 left on 7 December 2026 (think-kfx0): Evan Daniel's
        # issue-1135 certificate there (T-353) is stable across tolerances. 292 left on
        # 15 December 2026 (Wave 3 Stage 5A, T-407, #1243): stable across tolerances.
        272,
        293,
        # 295 joined on 7 December 2026 with T-370's issue-1037 certificate (think-36ui)
        # and left on 28 December 2026 with T-574's exact Q(sqrt(2)) house (#1449):
        # stable across tolerances.
        297,
        # 298 joined on 11 December 2026 with Joost de Winter's issue-1198 certificate
        # (T-390, think-79k7); 264 stays out as T-390 there is stable across tolerances.
        298,
        299,
        301,
        # 303 left on 9 November 2026: Doğa Özden's certificate there (T-278, think-463r)
        # is stable across tolerances.
        304,
        305,
        307,
        # 308 joined on 15 December 2026 (Wave 3 Stage 5A, T-409, #1243) and left on 19
        # December 2026 (Wave 2A, T-434, #1277): stable across tolerances.
    ],
}

"""Records screened at a corpus whose result has actually been looked at.

The count itself is derived below -- the corpus less the shape-residual exclusions -- so
widening the corpus does not falsify this test. What this pins is the one corpus whose
number someone has checked, so a change *at* `n = 1..100` still fails."""
# Closed forms the retained certificates must reproduce, from the geometry of each
# packing rather than from this screen: a corner rattler in a square pocket slides the
# pocket's diagonal.  Evaluated inside the tests, at the screen's working precision.
CLOSED_FORMS = {
    10: lambda: mp.sqrt(2) / 2 - mp.mpf(1) / 2,
    27: lambda: 3 / mp.sqrt(2) - 2,
    38: lambda: 2 * mp.sqrt(2) - mp.mpf(5) / 2,
    67: lambda: 3 * mp.sqrt(2) - 4,
}


def _screen() -> dict[str, Any]:
    mp.mp.dps = DIGITS
    return json.loads(OUTPUT.read_text(encoding="utf-8"))["screen"]


def _cases() -> dict[int, dict[str, Any]]:
    return {case["n"]: case for case in _screen()["cases"]}


def _packing_record(n: int) -> dict[str, Any]:
    text = (FRONTIER / f"n-{n:03d}.md").read_text(encoding="utf-8")
    return yaml.safe_load(text.split("---\n")[1])["packing"]


def _rigid_flag(n: int) -> bool | None:
    """Whether the catalogue calls this packing rigid.

    The field was a tri-state boolean (`rigid`) and became a three-valued enum
    (`catalogue_rigid`: rigid / semi-rigid / not-stated), because `false` had meant
    "the catalogue did not say" while reading as "not rigid". Only an explicit
    "rigid" is a positive claim here; "semi-rigid" is not, and neither is silence.
    Both spellings are read so this cross-check cannot go vacuous across the rename.
    """
    bound = _packing_record(n).get("reported_upper_bound", {})
    catalogue = bound.get("catalogue_rigid")
    if catalogue is not None:
        return True if catalogue == "rigid" else None
    value = bound.get("rigid")
    if isinstance(value, dict):
        value = value.get("value")
    return value if isinstance(value, bool) else None


def test_retained_screen_satisfies_its_own_contract() -> None:
    document = json.loads(OUTPUT.read_text(encoding="utf-8"))
    assert document["softschema"]["contract"] == "packing.squares:TranslationEscapeScreen/v1"
    assert document["softschema"]["status"] == "enforced"
    screen = document["screen"]
    assert schema_errors(screen) == []
    assert screen_errors(screen) == []
    # The screen covers the whole corpus less whatever its own shape-residual limit
    # excluded, so the count follows `KNOWN_BEST_CORPUS` rather than a literal.
    screened = KNOWN_BEST_CORPUS.count - len(screen["excluded"])
    assert screen["aggregate"]["records_screened"] == screened
    golden = GOLDEN_SCREENED.get(KNOWN_BEST_CORPUS.label)
    assert golden is None or screened == golden
    # Every hit is replayed at the primary tolerance, so a case whose hit count moves
    # between tolerances is still soundly not-rigid; it is listed rather than hidden, and
    # the list is pinned per corpus so a new one cannot arrive unnoticed.
    unstable = sorted(
        case["n"] for case in screen["cases"] if not case["stable_across_tolerances"]
    )
    assert unstable == GOLDEN_UNSTABLE.get(KNOWN_BEST_CORPUS.label, unstable)
    assert screen["aggregate"]["tolerance_disagreement_ns"] == unstable


def test_small_records_rescreen_to_the_retained_result() -> None:
    """Recompute a few records from the witnesses, not from the retained file."""
    cases = _cases()
    entries = {entry["n"]: entry for entry in manifest_entries()}
    for n in (5, 10, 11, 27):
        screened = screen_translation_escape._screen_entry(entries[n])  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
        assert screened == (True, cases[n])


# Back on the pull-request surface since 31 October 2026. The slow lane's 1s floor
# refused its marker on main four times between 25 and 30 October, at 0.85s to 0.90s
# (runs 40208626081, 40294622148, 40656970104 and 41026564353). Other hosted draws read
# 1.14s to 2.86s and a shared four-cpu box 1.75s, all inside the quick lane's
# classification ceiling. History of the marker: it was set at 14.52s when the case was
# SQUISH's n = 108 (run 37739373988), and kept at 3.18s once the 11 October adoption
# moved the case to T-130 at n = 84. T-174 has been the house since 17 October.
def test_an_adopted_house_retains_its_replayed_tolerance_instability() -> None:
    """A fresh screen of an unstable adopted house reproduces the retained result.

    SQUISH's n = 108 was the case until the house adoption of 11 October 2026
    (think-fvz4) gave 108 to T-128, whose packing is stable across the screen's
    tolerances. Couzo's n = 84 (T-130), adopted the same day, is not, and nor is PingYou
    Ltd's refinement of it (T-174), the house since 17 October 2026.
    """
    entry = next(row for row in manifest_entries() if row["n"] == 84)
    screened = screen_translation_escape._screen_entry(entry)  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    assert screened == (True, _cases()[84])
    assert screened[1]["stable_across_tolerances"] is False


def test_every_retained_result_names_the_record_the_manifest_holds() -> None:
    entries = {entry["n"]: entry for entry in manifest_entries()}
    assert identity_errors(_screen(), entries) == []


def test_the_sampled_check_refuses_a_record_replaced_under_the_screen(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Run 37268431203: T-092 replaced n = 208, 209, 228, 263, 272, 303 and 306 without a
    # re-screen, none of the seven is on the sampled stride, and only the deferred
    # re-screen after the merge saw it. A replaced record now fails the sampled check.
    retained = _cases()[208]["reported_side"]
    replaced = [
        {**entry, "reported_side": "14.9"} if entry["n"] == 208 else entry
        for entry in manifest_entries()
    ]
    monkeypatch.setattr(screen_translation_escape, "manifest_entries", lambda: replaced)
    with pytest.raises(ValueError, match=f"n=208: screened on the record of side {retained}"):
        # A stride longer than the corpus replays n = 1 alone; the identity check covers
        # every record whatever the stride.
        check_sample(stride=KNOWN_BEST_CORPUS.count)


def test_certified_slides_equal_their_closed_forms() -> None:
    """The four documented rattler pairs, checked against the algebra they come from."""
    cases = _cases()
    for n, closed_form in CLOSED_FORMS.items():
        expected = closed_form()
        case = cases[n]
        separating = [
            item for item in case["movable_squares"] if item["witness_kind"] == SEPARATING
        ]
        assert case["separating_square_count"] == 2
        assert len(separating) == 2
        diagonal = mp.sqrt(2) / 2
        for item in separating:
            x, y = mp.mpf(item["direction"]["x"]), mp.mpf(item["direction"]["y"])
            off_diagonal = f"n={n} does not slide along a 45 degree diagonal"
            assert abs(abs(x) - diagonal) < mp.mpf("1e-20"), off_diagonal
            assert abs(x) == abs(y), off_diagonal
        assert {
            (mp.sign(mp.mpf(item["direction"]["x"])), mp.sign(mp.mpf(item["direction"]["y"])))
            for item in separating
        } == {(1, 1), (-1, -1)}
        for item in separating:
            # The file rounds to 21 significant digits; agreement to 1e-21 is agreement
            # to every digit it publishes.
            assert abs(mp.mpf(item["slide_distance"]) - expected) < mp.mpf("1e-21")


def test_a_proved_optimal_packing_still_has_rattlers() -> None:
    """n=10 is proved optimal and moves anyway: optimality and rigidity are separate."""
    assert _packing_record(10)["status"] == "proved"
    assert _cases()[10]["separating_square_count"] == 2


def test_no_record_the_catalogue_calls_rigid_has_any_play() -> None:
    """The catalogue's rigid flags and this screen must not contradict each other.

    A hit on a record flagged rigid would be a real finding about the catalogue or about
    the witness, so it fails here rather than passing quietly.
    """
    cases = _cases()
    flagged = [n for n in cases if _rigid_flag(n) is True]
    assert flagged, "no record carries a rigidity flag; the cross-check would be vacuous"
    for n in flagged:
        assert cases[n]["movable_square_count"] == 0, f"n={n} is flagged rigid but has play"


def test_exclusions_are_measured_rather_than_asserted(tmp_path: Path) -> None:
    """A rendering is dropped by a measurement, and it is not a close call."""
    excluded = _screen()["excluded"]
    assert [item["n"] for item in excluded] == GOLDEN_EXCLUDED[KNOWN_BEST_CORPUS.label]
    for item in excluded:
        assert item["bead"] == "think-ecqk"
        assert mp.mpf(item["shape_residual"]) > mp.mpf("1e-9")
    screened, exclusion = screen_translation_escape._screen_entry(  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
        _rendering_entry(tmp_path)
    )
    assert screened is False
    assert exclusion["bead"] == "think-ecqk"
    assert mp.mpf(exclusion["shape_residual"]) > mp.mpf("1e-9")
    squares, _, _ = load_record(27)
    assert shape_residual(squares) < SHAPE_RESIDUAL_LIMIT


def test_replay_rejects_an_overstated_slide() -> None:
    """The mutation control: the replay must fail on a distance the geometry forbids.

    Doubling a certified slide drives the square into whatever stopped it.  If the
    replay still accepted the packing, the build-time replay that gates every published
    certificate would be decoration.
    """
    certificate = _cases()[27]["movable_squares"][0]
    squares, side, _ = load_record(27)
    direction = (
        mp.mpf(certificate["direction"]["x"]),
        mp.mpf(certificate["direction"]["y"]),
    )
    distance = mp.mpf(certificate["slide_distance"])
    index = certificate["square_index"]
    tolerance = float_sign(mp.mpf(PRIMARY_TOLERANCE))
    honest = verify_packing(
        translated(squares, index, direction, distance),
        side,
        sign=tolerance,
        check_shapes=False,
        bucket=True,
    )
    overstated = verify_packing(
        translated(squares, index, direction, 2 * distance),
        side,
        sign=tolerance,
        check_shapes=False,
        bucket=True,
    )
    assert honest.valid
    assert not overstated.valid


def _contact_degrees(n: int) -> tuple[list[int], set[int]]:
    """Active blockers per square, and which squares the screen found movable."""
    mp.mp.dps = DIGITS
    squares, side, _ = load_record(n)
    geometry = RecordGeometry(squares, side)
    tolerance = mp.mpf(PRIMARY_TOLERANCE)
    degrees = [
        len(ActiveContacts(geometry, index, tolerance).groups) for index in range(len(squares))
    ]
    return degrees, {item["square_index"] for item in _cases()[n]["movable_squares"]}


def test_no_clearance_or_contact_count_heuristic_would_find_these() -> None:
    """Why the screen is not replaceable by a cheap proxy.

    Every square in every retained record touches something, so free space finds
    nothing; and contact degree does not separate the movable squares either.  In
    n = 57 a movable square and an immovable one carry the same number of active
    blockers, and the degree that is movable in n = 27 is immovable in n = 5.
    """
    for n in (5, 10, 27, 57):
        degrees, _ = _contact_degrees(n)
        assert all(degree > 0 for degree in degrees), f"n={n} has a square touching nothing"

    degrees, movable = _contact_degrees(57)
    moving = {degrees[index] for index in movable}
    fixed = {degrees[index] for index in range(len(degrees)) if index not in movable}
    assert moving & fixed, "contact degree would have separated the movable squares"

    loose, movable = _contact_degrees(27)
    rigid_degrees, no_play = _contact_degrees(5)
    assert not no_play
    assert {loose[index] for index in movable} & set(rigid_degrees)


def test_the_artifact_states_its_own_one_sidedness() -> None:
    """The file has to carry the epistemics, not just this module's docstring."""
    screen = _screen()
    assert "rigidity" in screen["one_sidedness"]
    assert any("cannot establish rigidity" in claim for claim in screen["claim_boundaries"])
    kinds = {
        item["witness_kind"] for case in screen["cases"] for item in case["movable_squares"]
    }
    assert kinds == {SEPARATING, SLIDING}


def test_schema_is_declared_where_the_artifact_says_it_is() -> None:
    document = json.loads(OUTPUT.read_text(encoding="utf-8"))
    declared = Path(OUTPUT).parent / document["softschema"]["schema"]
    assert declared.is_file()
    assert (
        yaml.safe_load(declared.read_text(encoding="utf-8"))["$id"]
        == (document["softschema"]["contract"])
    )


def test_a_pool_worker_screens_at_the_same_precision_as_this_process(tmp_path: Path) -> None:
    """The corpus is screened across processes, and the precision is per-process state.

    `mp.mp.dps` is a global that a `forkserver` or `spawn` child does not inherit, and a
    worker left at mpmath's default of 15 digits does not raise.  It returns a
    differently rounded case, which is the one failure this screen cannot afford: the
    output would read as a result rather than as a bug.

    Two derivations, and a control that stops them agreeing vacuously.  The control
    screens one record's already-materialized geometry at 15 digits and requires the
    published decimals to move, so the working precision is load bearing here rather
    than decorative.  The comparison then requires a real two-process run, over a
    screened case and an excluded record, to reproduce the single-process result exactly
    -- through `screen_corpus` itself, so what is checked is the path the tool takes.
    """
    squares, side, square_ids = load_record(10)
    mp.mp.dps = DIGITS
    at_working_precision = screen_record(10, squares, side, square_ids)
    mp.mp.dps = 15
    try:
        lowered = screen_record(10, squares, side, square_ids)
    finally:
        mp.mp.dps = DIGITS
    assert lowered != at_working_precision

    entries = [entry for entry in manifest_entries() if entry["n"] == 10]
    entries.append(_rendering_entry(tmp_path))
    original = screen_translation_escape.manifest_entries
    screen_translation_escape.manifest_entries = lambda: entries
    try:
        serial = screen_corpus(1)
        pooled = screen_corpus(2)
    finally:
        screen_translation_escape.manifest_entries = original

    assert [case["n"] for case in serial[0]] == [10]
    assert [item["n"] for item in serial[1]] == [69]
    assert pooled == serial
