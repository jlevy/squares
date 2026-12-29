"""The recent rows, their counts and each entry's standing are what the record says.

`devtools.render_recent_results` reads them for the site's overview and `RESULTS.md`
(README's three generated results tables moved to the site). These are the properties
that make them mean something: the rows are exactly the cases the record calls recent,
the verified bounds the atlas stars and the reported bounds the register's coverage gate
must hold; the counts are the rows; and standing is derived from the case records.
"""

from __future__ import annotations

import re
from fractions import Fraction

import pytest

from devtools import check_results
from devtools import render_recent_results as view
from devtools.build_bound_citations import PROJECT_NAME, load_case, recent_lower_bounds
from devtools.check_results import recent_evidence

ELLIPSIS = "…"


@pytest.fixture(scope="module")
def records() -> view.Records:
    return view.load_records()


@pytest.fixture(scope="module")
def rows(records: view.Records) -> list[view.Row]:
    return view.recent_rows(records)


def test_the_rows_are_the_recent_cases(records: view.Records, rows: list[view.Row]) -> None:
    """The row set is the atlas's stars plus the reported bounds the register must hold."""
    starred = {n for n in recent_lower_bounds() if n <= view.HUNDRED}
    reported = {
        n
        for n in range(1, view.HUNDRED + 1)
        if any(
            recent_evidence(records.register.evidence[item], records.sources)
            for item in load_case(n)["reported_lower_bound"]["evidence"]
        )
    }
    assert {row.n for row in rows} == starred | reported
    assert {row.n for row in rows if row.verified.recent} == starred
    assert [row.n for row in rows] == sorted(row.n for row in rows)


def test_every_recent_lane_names_its_holder_entry_lineage_and_date(
    records: view.Records, rows: list[view.Row]
) -> None:
    """Credit is the bibliography's, and the coverage gate gives each a register entry."""
    credited = {source.credited for source in records.register.sources.values()}
    for row in rows:
        for lane in (row.verified, row.reported):
            if not lane.recent:
                continue
            assert lane.holder in credited | {PROJECT_NAME}, (row.n, lane.holder)
            assert lane.results.startswith("T-"), (row.n, lane.results)
            assert lane.lineage, row.n
            assert lane.published, row.n


def test_the_counts_are_the_rows(rows: list[view.Row]) -> None:
    counts = view.recent_counts(rows)
    verified = [row for row in rows if row.verified.recent]
    assert counts.cases == len(rows)
    assert counts.verified == len(verified)
    assert counts.ours == sum(row.verified.holder == PROJECT_NAME for row in verified)
    assert counts.exact == sum(row.exact for row in verified)


@pytest.mark.parametrize(
    ("value", "shown"),
    [
        (Fraction(31, 8), "3.875"),
        (Fraction(15680, 3951), f"3.9686{ELLIPSIS}"),
        (Fraction(116511, 25000), "4.66044"),
        (Fraction(5), "5"),
        (Fraction(2, 3), f"0.6666{ELLIPSIS}"),
    ],
)
def test_decimals_are_exact_or_cut_never_rounded_up(value: Fraction, shown: str) -> None:
    assert view.digits(value) == shown


def test_standing_is_one_of_the_derived_words(records: view.Records) -> None:
    for record in records.register.results:
        standing = view.standing(record, records)
        assert standing in (*view.STANDINGS, view.NO_STANDING), record["id"]


def test_an_entry_that_claims_no_bound_has_no_standing(records: view.Records) -> None:
    """Standing is about finite-case bounds. An entry whose evidence claims no finite bound
    has no standing: either its kind is not one of the three bounds, or its scope is
    asymptotic (think-pz9e); no standing says only what an entry is not."""
    without = {}
    asymptotic = {}
    for record in records.register.results:
        if view.standing(record, records) == view.NO_STANDING:
            if check_results.is_asymptotic(record["scope"]):
                asymptotic[record["id"]] = record["kind"]
            else:
                assert record["kind"] not in check_results.BOUND_KINDS, record["id"]
                without[record["id"]] = record["kind"]
    assert asymptotic, "asymptotic historical results carry no finite-case standing"
    assert set(asymptotic.values()) & set(check_results.BOUND_KINDS)
    assert view.NO_STANDING not in view.STANDINGS
    assert not any("bound" in standing for standing in view.STANDINGS)
    assert set(without.values()) == {
        "uniqueness",
        "rigidity",
        "case-exclusion",
        "restricted-optimality",
        "method-limit",
        "audit",
        # T-085, from 2026-10-02: the correction of Nagamochi's Lemma 1 cites the exact
        # recomputation of its counterexample, which claims no bound.
        "correction",
        # T-246, from 2026-10-25: the exact side of the s(29) record configuration, which
        # no one has decided as a packing at that side.
        "exact-side",
    }
    # T-112, from 2026-10-06: the uniqueness of the optimal packing of eleven squares
    # cites only its derived-structure entry, which claims no bound.
    # T-124 reports local minima of source configurations, without a global bound.
    assert without["T-124"] == "restricted-optimality"
    assert without["T-246"] == "exact-side"
    # T-261, from 2026-10-31: Evan Daniel's grade-C local minima, as T-124 reports others.
    assert without["T-261"] == "restricted-optimality"
    # T-345, from 2026-12-02: zengxiaohan66-ui's exclusion of one family at 18 squares,
    # which cites only its derived-structure proof entry and claims no bound.
    assert without["T-345"] == "case-exclusion"
    # T-356, from 2026-12-07: zengxiaohan66-ui's transverse B/C local branch exclusion at
    # 18 squares, which cites only its derived-structure proof entry and claims no bound.
    assert without["T-356"] == "case-exclusion"
    # T-357, from 2026-12-07: Joost de Winter's exact degree-734 side polynomial and
    # S_734 Galois group for T-293 at 157 squares; exact-side entry claiming no new bound.
    assert without["T-357"] == "exact-side"
    # T-358, from 2026-12-07: zengxiaohan66-ui's four-tilted case exclusion at 18 squares,
    # which cites only its derived-structure proof entry and claims no bound.
    assert without["T-358"] == "case-exclusion"
    # T-359..T-361, from 2026-12-07: Joost de Winter's exact side polynomials for n = 83,
    # 84, and 86 (jlevy/squares#1128), which cite derived-structure entries and claim no bound.
    assert without["T-359"] == "exact-side"
    assert without["T-360"] == "exact-side"
    assert without["T-361"] == "exact-side"
    # T-363 and T-364, from 2026-12-07: Joost de Winter's exact algebraic-side
    # realizations across eleven existing packings and finite-neighborhood local
    # optimality proof for Ryan Xu's n = 261 packing; neither claims a new bound.
    assert without["T-363"] == "exact-side"
    assert without["T-364"] == "restricted-optimality"
    # T-371, from 2026-12-07: Joost de Winter's exact number-field realizations for
    # eleven existing constructions and three side identities; claims no bound.
    assert without["T-371"] == "exact-side"
    # T-376 and T-377, from 2026-12-08: Joost de Winter's exact degree-2,128 and
    # degree-2,717 minimal side polynomials, S_d Galois groups, and global contact
    # obstructions for T-187 (n = 146) and T-271 (n = 293) (jlevy/squares#1163);
    # exact-side entries claiming no new bound.
    assert without["T-376"] == "exact-side"
    assert without["T-377"] == "exact-side"
    # T-378, from 2026-12-08: Joost de Winter's exact degree-480 minimal side
    # polynomial, S_480 Galois group, and Q(W) coordinate-field equality for T-225
    # (n = 227) (jlevy/squares#1127 follow-up comment 7530091215); exact-side entry
    # claiming no new bound.
    assert without["T-378"] == "exact-side"
    # T-381, from 2026-12-10: Joost de Winter's three pure-Python restricted-orientation
    # exclusions at n = 20 (jlevy/squares#1055 follow-up); case-exclusion entry claiming
    # no unrestricted bound on s(20).
    assert without["T-381"] == "case-exclusion"
    # T-389, from 2026-12-11: Evan Daniel's exact degree-8 minimal side polynomial,
    # S_8 Galois group, and exact C_4 quarter-turn symmetry for T-347's regularized view
    # at n = 209 (jlevy/squares#1194); exact-side entry claiming no new bound.
    assert without["T-389"] == "exact-side"
    # T-402, from 2026-12-14: Joost de Winter's local-minimality certificates for 22
    # algebraic packings below 325 plus explicit neighbourhood box H7 at n = 206
    # (jlevy/squares#1223); restricted-optimality entry claiming no new bound on s(n).
    assert without["T-402"] == "restricted-optimality"
    # T-410..T-416, from 2026-12-15: Joost de Winter's seven exact minimal side
    # polynomials and S_d Galois groups at n = 206, 240, 292 (#1247) and n = 71, 273,
    # 304, 308 (historical T-354, #1248); exact-side entries claiming no new bound.
    for entry in ("T-410", "T-411", "T-412", "T-413", "T-414", "T-415", "T-416"):
        assert without[entry] == "exact-side"
    # T-418..T-420 and T-423, from 2026-12-15: Wave 4 structure/rigidity/Galois entries
    # (#1253 Claims C, D, G at n = 17; #1260 Claim B at n = 28) claiming no new bound.
    assert without["T-418"] == "uniqueness"
    assert without["T-419"] == "rigidity"
    assert without["T-420"] == "exact-side"
    assert without["T-423"] == "rigidity"
    # T-447, T-448, T-450, and T-453, from 2026-12-19: Wave 2C structure/rigidity/
    # restricted-optimality entries (#1314 Claims B/C at n = 28, #1286 Claim C3 at n = 38,
    # #1328 at n = 30) claiming no new unrestricted bound on s(n).
    assert without["T-447"] == "rigidity"
    assert without["T-448"] == "case-exclusion"
    assert without["T-450"] == "restricted-optimality"
    assert without["T-453"] == "case-exclusion"
    # T-455, from 2026-12-20: Wave 2E companion audit (#1348, Gold14526) for T-383.
    assert without["T-455"] == "audit"
    # T-456, from 2026-12-20: Wave 3 companion audit (#1350, Joost de Winter) for T-180.
    assert without["T-456"] == "audit"
    # T-459, from 2026-12-20: Wave 4 companion audit (#1355, Joost de Winter) for T-382.
    assert without["T-459"] == "audit"
    # T-463, from 2026-12-23: Wave 5B exact Krawczyk-isolated side descriptions and local
    # minimality across the last 30 counts below 325 (#1385, Joost de Winter); exact-side
    # entry claiming no new bound on s(n).
    assert without["T-463"] == "exact-side"
    # T-480, from 2026-12-24 (think-pz9e): Stromquist 1984 Memo III 0°/45° restricted
    # optimality at n = 11 (Gardner conjecture), claiming no unrestricted bound on s(11).
    assert without["T-480"] == "restricted-optimality"
    # T-539, from 2026-12-27 (Wave 6 PR 1, #1440): Mohsen Karimi's global uniqueness proof
    # for Göbel's n = 5 packing, claiming uniqueness rather than a new bound.
    assert without["T-539"] == "uniqueness"
    # T-549, from 2026-12-27 (Wave 6 PR 2, #1450): asa.jp single-measure cover limits.
    assert without["T-549"] == "method-limit"
    # T-583, from 2026-12-29 (#1462): FFMeat's reported Lean proof that Göbel's packing of
    # 40 is the only one at its side, claiming uniqueness rather than a new bound.
    assert without["T-583"] == "uniqueness"
    assert len(without) == 53


def test_standing_agrees_with_the_recent_rows(
    records: view.Records, rows: list[view.Row]
) -> None:
    """An entry a recent row names as a bound's holder holds a bound by `standing` too."""
    for row in rows:
        for entry in re.findall(r"T-\d{3}", row.verified.results):
            assert view.standing(records.results[entry], records) == view.HOLDS, (row.n, entry)
        if row.shows_reported and row.reported.recent:
            for entry in re.findall(r"T-\d{3}", row.reported.results):
                assert view.standing(records.results[entry], records) in {
                    view.HOLDS,
                    view.HOLDS_REPORTED,
                }, (row.n, entry)


@pytest.mark.parametrize(
    ("entry", "expected"),
    [
        # A rung of the n = 18 ladder shares its interval decision with the rung that
        # holds the bound; a shared checker does not make it hold.
        ("T-027", view.SUPERSEDED),
        # A rigidity theorem claims no bound on s(n), so it has no standing.
        ("T-014", view.NO_STANDING),
        ("T-036", view.NO_STANDING),
        ("T-059", view.NO_STANDING),
        # A second proof of s(45) = 7, whose bound Evan Daniel's cover holds.
        ("T-054", view.SECOND_CERTIFICATE),
        # A second, point-only route to s(21) = 5, reported until its complete replay here
        # was recorded on 2026-10-02.
        ("T-055", view.SECOND_CERTIFICATE),
        # Fitzharding's Lean proof of s(17) = L, a formalization of the value T-153 holds
        # in n = 17's reported lane by a route of its own, not yet built here.
        ("T-154", view.SECOND_CERTIFICATE_REPORTED),
        # Couzo's eight rational certificates of 8 October, pending adoption until the
        # house adoption of 11 October 2026 took five of them into the case records.
        ("T-128", view.SUPERSEDED),
        # The exact side of n = 152 cut below the rational ceiling T-098 holds there,
        # which the case records have not taken in.
        ("T-122", view.PENDING_ADOPTION),
    ],
)
def test_standing_is_read_from_the_case_records(
    records: view.Records, entry: str, expected: str
) -> None:
    assert view.standing(records.results[entry], records) == expected


def test_the_recent_rows_date_this_projects_bounds_by_establishment(
    records: view.Records, rows: list[view.Row]
) -> None:
    for row in rows:
        if row.verified.ours:
            entry = re.findall(r"T-\d{3}", row.verified.results)[0]
            assert row.verified.published == records.results[entry]["established"], row.n


def test_every_recent_result_by_others_has_a_relation(records: view.Records) -> None:
    for record in records.register.results:
        if view.is_recent_by_others(record):
            assert view.relation(record, records) in view.LINEAGES.values(), record["id"]


def test_a_rounded_report_of_the_verified_result_is_not_awaiting_replay(
    rows: list[view.Row],
) -> None:
    """think-pd2g. n = 11's record reports T as the source's rounded display,
    `3.87708359002281`, below the 32-place verified value; both lanes carry T-060.
    Compared as numbers they differed, so T-060 was listed as awaiting its own replay,
    with a reported value below the verified one. The source's value stays as reported."""
    case = load_case(11)
    assert case["reported_lower_bound"]["value"] == "3.87708359002281"
    eleven = next(row for row in rows if row.n == 11)
    assert eleven.reported.value < eleven.verified.value
    assert eleven.reported.results == eleven.verified.results == "T-060 `V3/C3`"
    assert not eleven.shows_reported
    assert eleven.described == [eleven.verified]
    # Each clause decides n = 11 by itself: the same entry, and the same value printed.
    assert eleven.reported.same_value(eleven.verified)


def _lane(value: str, exact_form: str | None, holder: str, results: str) -> view.Lane:
    bound = {"value": value, "exact_form": exact_form}
    return view.Lane(
        view.magnitude(bound),
        view.shown(bound),
        holder,
        results,
        recent=True,
        ours=False,
        lineage="independent",
        published="2026-09-01",
        bound=bound,
    )


T = "3.87708359002281417730789706010096"


@pytest.mark.parametrize(
    ("reported", "verified", "shows"),
    [
        # One result carried by both lanes is one lane, whatever each prints.
        (
            _lane("3.8", None, "A", "T-900 `V4/C3`"),
            _lane("3.9", "39/10", "A", "T-900 `V4/C3`"),
            False,
        ),
        # The same holder's rounded display of the verified closed form.
        (
            _lane("3.87708359002281", None, "A", "T-901 `V0/C0`"),
            _lane(T, f"root(P, {T})", "A", "T-900 `V4/C3`"),
            False,
        ),
        # A display agrees within half a unit of the coarser printed place, and no further.
        (
            _lane("4.68", None, "A", "T-901 `V0/C0`"),
            _lane("4.675", "187/40", "A", "T-900 `V4/C3`"),
            False,
        ),
        (
            _lane("4.68", None, "A", "T-901 `V0/C0`"),
            _lane("4.6749", "46749/10000", "A", "T-900 `V4/C3`"),
            True,
        ),
        # Two exact forms agree only where they are one number.
        (
            _lane("4.68", "117/25", "A", "T-901 `V0/C0`"),
            _lane("4.6789", "46789/10000", "A", "T-900 `V4/C3`"),
            True,
        ),
        (
            _lane("4.68", "117/25", "A", "T-901 `V0/C0`"),
            _lane("4.68", "468/100", "A", "T-900 `V4/C3`"),
            False,
        ),
        # Another holder's report is its own entry however close the value.
        (
            _lane("4.68", None, "B", "T-901 `V0/C0`"),
            _lane("4.68", "117/25", "A", "T-900 `V4/C3`"),
            True,
        ),
    ],
)
def test_a_reported_lane_is_its_own_entry_only_where_it_says_something_else(
    reported: view.Lane, verified: view.Lane, *, shows: bool
) -> None:
    row = view.Row(18, exact=False, verified=verified, reported=reported)
    assert row.shows_reported is shows
