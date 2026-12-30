"""Read the recent results and each register entry's standing from the record.

This module once spliced three results tables into README. Those tables, and README's
New Results, Results by Others and survey sections with them, moved to the site's
overview (`devtools.render_overview`, `devtools.overview_data`), which reads its rows,
counts and standings from the functions here, as `frontier/RESULTS.md`
(`devtools.render_results`) reads `standing`. README now points at the site.

- **`recent_rows`**: one `Row` for every case `n <= 100` whose verified or reported
  lower bound is a recent result, with both lanes, and **`recent_counts`**, the four
  counts the site's survey section quotes.
- **`standing`**: whether a register entry holds a case bound now, and if not, why not.
- **`supersessions`**: whether an entry is superseded, wholly or in part, and by which
  entries, as `RESULTS.md` and the site's tables name them.
- **`relation`** and `LINEAGES`: the relation of a result by others to this project,
  read from the bibliography's typed lineage.

**Standing is derived from the case records, never stored** (epistemics.md, "Results by
Others"). An entry is the *current best* where a case in its scope has a bound that
rests on it (the code calls this `HOLDS`), read the way the per-case rows credit a
bound: the one first-party result behind a bound of this project's (`project_result`),
else every entry carrying the bound's own evidence (`results_carrying` over
`own_evidence`, which leaves the grid and area bounds out). So a shared checker, such as
the interval decision several first-party certificates cite, does not make every rung it
decided hold the bound. Where only a reported bound rests on an entry, it is the current
best as reported. An entry that holds no bound is a *second certificate* where it proves
the exact value of a proved case (it cites that case's verified upper bound beside a
lower bound of its own), or where it is a second proof of a value the record holds, a
simplification or a formalization, whose every stated bound equals its case record's in
the lane it can hold (`check_standing.restates`), such as a report that proves again a
value the case's reported lane holds under another entry's citation. Any other bound
that holds none is *superseded* where its case records hold a bound at least as good as
every bound it states, and *pending adoption* (`PENDING_ADOPTION`) where one it states
is strictly better than the case record's, in a lane it can hold
(`check_standing.improvements`): a report the case records have not taken in yet, such
as `T-128`'s eight rational certificates, which nothing on record has replaced, or a
simplification or a formalization replayed here before its case records adopt the value
its claim states. Superseded means replaced, so it is decided by the numbers the entry's
words state, compared exactly where the case record's bound is exact and, beside a
closed form, within one unit of its printed value's last place (`span`), where a tie is
all that can be said; an entry whose words state no bound the check reads is held to the
structure alone, and is superseded wherever no case bound rests on it.

**Standing is about bounds, so an entry whose evidence claims none has no standing**
(`NO_STANDING`): no later bound supersedes a rigidity or a case exclusion. The views show
such an entry's `kind` (epistemics.md, Result Kinds) and no standing, and
`devtools.check_results` holds it to a kind that is no bound.

**What supersedes an entry is named** (`supersessions`). A superseded bound is
superseded by the entries its cases' bounds rest on now (`superseding`), derived like
its standing. An entry of another kind is superseded only where a later result implies
it, which nothing derives, so its register entry declares it (`superseded_by`): the
whole of it, marked `superseded`, or a part, marked `superseded in part`.

**Recent is decided where the record already decides it; nothing here defines it.** A
verified lower bound is recent where the stage and the atlas star it,
`build_bound_citations.lower_origin`: this project's own new bound, or an external
source dated on or after `RECENT_SINCE`. A reported one is recent where the register's
coverage gate, `check_results.recent_evidence`, says a register entry must hold it, the
definition written for both lanes. So the verified rows and the stars cannot disagree,
and every recent reported bound has a register entry to show.

**Nothing about a source is restated in a row either.** The holder is the
bibliography's credit line as the stage prints it (`Source.credited`), or
`Squares Project (Levy)` for this project's own bound; the lineage is the bibliography's
typed `lineage`; the results are those that carry the bound's own evidence for this `n`,
as the stage lists them, each with its register `V` and `C`. The date is the register's
`published` for a source release it registers on its own, the release's `dated` where one
entry spans several releases (its `published` is the earliest of them), and for this
project's own bound the day the result was `established`.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from decimal import Decimal
from fractions import Fraction
from typing import Any, NamedTuple

from devtools import exact_sides
from devtools.build_bound_citations import (
    BIBLIOGRAPHY,
    FRONTIER,
    PROJECT_NAME,
    RECENT_SINCE,
    LowerOrigin,
    Register,
    Source,
    load_case,
    load_register,
    lower_origin,
    own_evidence,
    project_result,
    record_name,
    results_carrying,
)
from devtools.check_results import (
    BOUND_KINDS,
    SECOND_PROOF_KINDS,
    is_asymptotic,
    recent_evidence,
    scope_values,
)
from devtools.result_credit import source_lineage
from devtools.result_status import CONFIRMED_FROM
from sqpack.assurance import bounds_agree_at_declared_precision
from sqpack.yamlio import safe_load

#: The cases the recent rows cover. The survey counts they back are about "the hundred
#: cases", so they are held to `n <= 100` however far the corpus runs.
HUNDRED = 100

#: What a row calls this project's own bound, and each lineage the bibliography types.
PROJECT_LINEAGE = "this project"
LINEAGES = {
    "builds-on-project": "builds on",
    "credits-project": "credits second-hand",
    "independent": "independent",
}

#: A decimal that does not terminate within `EXACT_PLACES` is cut at `PLACES` and ends in
#: an ellipsis, written as an escape for the reason
#: `tests/test_generated_table_typography.py` gives. Cut, never rounded: a lower bound
#: shown rounded up would claim more than the record proves.
EXACT_PLACES = 6
PLACES = 4
ELLIPSIS = "…"

#: An entry's standing, derived from the case records (see the module docstring).
HOLDS = "current best"
HOLDS_REPORTED = "current best, reported"
SECOND_CERTIFICATE = "second certificate"
#: A second route to a value the case records hold, proved or reported, that no replay
#: has confirmed (`UNREPLAYED`): the same word as a replayed one would say it had been
#: checked.
SECOND_CERTIFICATE_REPORTED = "second certificate, reported"
#: A bound no case bound rests on, that states one strictly better than its case record
#: holds in a lane it can hold: not yet taken into the case records, and replaced by
#: nothing. The views draw no mark for it; its status says how far it has been checked.
PENDING_ADOPTION = "pending adoption"
SUPERSEDED = "superseded"
#: The mark of a result of a kind that is no bound, part of which a later result implies,
#: where its entry declares it (`superseded_by`, extent `part`); it is drawn after
#: `SUPERSEDED`'s place and does not hide the result.
SUPERSEDED_IN_PART = "superseded in part"
#: How much of a result a later one implies, as `superseded_by` declares it.
WHOLE = "whole"
PART = "part"
STANDINGS = (
    HOLDS,
    HOLDS_REPORTED,
    SECOND_CERTIFICATE,
    SECOND_CERTIFICATE_REPORTED,
    PENDING_ADOPTION,
    SUPERSEDED,
)
#: What `standing` returns for an entry whose evidence claims no bound: it has none.
NO_STANDING = ""
#: The confirmation rungs below a passed replay (epistemics.md, Confirmation), where a
#: result is recorded or reviewed and the status is not yet `confirmed`
#: (`devtools.result_status.CONFIRMED_FROM`). An entry at one is a report: it can hold the
#: reported lane and never the verified one (`check_standing`), and a second certificate
#: at one is `SECOND_CERTIFICATE_REPORTED`. One partition serves both, so the lane an
#: entry is held to and the word its standing takes cannot disagree at `C2`.
UNREPLAYED = frozenset(f"C{rung}" for rung in range(CONFIRMED_FROM))
#: The evidence claims that make an entry a bound on `s(n)`, as the evidence schema types
#: them; `derived-structure` and the witness claims are not bounds.
BOUND_CLAIMS = frozenset({"lower-bound", "upper-bound", "exact-value"})


@dataclass(frozen=True, slots=True)
class Lane:
    """One lower bound of a case, reported or verified, as a row shows it."""

    value: Fraction
    shown: str
    holder: str
    results: str
    recent: bool
    ours: bool
    lineage: str | None
    published: str | None
    bound: Mapping[str, Any] = field(default_factory=dict[str, Any], compare=False, repr=False)
    """The case record's bound the lane was read from, its `value` and `exact_form` as
    written, for the register's own test of whether two bounds are one value."""

    def same_value(self, other: Lane) -> bool:
        """Whether two lanes state one value: equal as numbers, or equal at the precision
        their records print, by `bounds_agree_at_declared_precision`, the rule the case
        pages and the stage's citations already apply to a reported and a verified bound.
        """
        return self.value == other.value or bounds_agree_at_declared_precision(
            self.bound, other.bound
        )


@dataclass(frozen=True, slots=True)
class Row:
    """One case with a recent lower bound in either lane."""

    n: int
    exact: bool
    verified: Lane
    reported: Lane

    @property
    def shows_reported(self) -> bool:
        """The reported lane is its own entry only where it says something else.

        It says nothing else where it carries the same register entries as the verified
        lane, which is one result reported and then verified, or where the same holder
        reports the verified value at the precision its record prints. A record may keep
        a source's rounded display beside the exact verified value: n = 11 reports
        `3.87708359002281` for T, which the verified lane carries to 32 places, and
        comparing the two as numbers listed T-060 as awaiting its own replay, with a
        reported value below the verified one (think-pd2g).
        """
        reported, verified = self.reported, self.verified
        if reported.results and reported.results == verified.results:
            return False
        return reported.holder != verified.holder or not reported.same_value(verified)

    @property
    def described(self) -> list[Lane]:
        """The recent lanes the lineage and date columns describe, verified first."""
        shown = [self.verified, *([self.reported] if self.shows_reported else [])]
        return [lane for lane in shown if lane.recent] or [self.reported]


class RecentCounts(NamedTuple):
    """The four counts the site's survey section quotes."""

    cases: int
    """Cases with a recent lower bound, reported or verified: the table's rows."""
    verified: int
    """Of those, the cases whose verified bound itself is recent: the atlas's stars."""
    ours: int
    """Of those, this project's own."""
    exact: int
    """Of those, the proved cases: new exact values."""


class Held(NamedTuple):
    """Which register entries one case's bounds rest on, and what standing needs besides."""

    verified: frozenset[str]
    """Entries a verified bound, lower or upper, rests on."""
    reported: frozenset[str]
    """Entries a reported bound, lower or upper, rests on."""
    upper_evidence: frozenset[str]
    """The verified upper bound's evidence, the grid's included: an exact value's top."""
    proved: bool
    """Whether the case is proved, so its verified bounds meet at an exact value."""
    lower_holders: frozenset[str]
    """Entries a lower bound, verified or reported, rests on: what a lower bound that
    holds none of them was superseded by."""
    upper_holders: frozenset[str]
    """Entries an upper bound, verified or reported, rests on."""


#: How narrow the enclosure of an algebraic house's written side is (`span`). The enclosure
#: is for reading a bound as numbers, and it decides no order: `check_standing.relation`
#: holds a stated bound to the root itself (`root_side`), since register entries state
#: rationals within 1e-87 of these roots (review A2 of #756).
ROOT_WIDTH = Fraction(1, 10**60)


def _root_side(text: object) -> exact_sides.Algebraic | None:
    """An algebraic house's side as the house writer writes it (`exact_sides.form`): its
    root form, or at degree two the quadratic closed form `exact_sides.quadratic_text`
    writes, held exactly; None for any other form."""
    try:
        side = exact_sides.read_form(str(text or ""))
    except exact_sides.ExactSideError:
        return None
    return side if isinstance(side, exact_sides.Algebraic) else None


def root_side(bound: Mapping[str, Any]) -> exact_sides.Algebraic | None:
    """A case record's bound as the algebraic number its exact form states, where that form
    is one the house writer writes (`exact_sides.form`), held exactly: its root form, or the
    quadratic closed form `exact_sides.quadratic_text` writes, ``(a+b*sqrt(d))/c``, as at
    51 and 295 (review A14 of #756). None for a fraction, a closed form other than
    `exact_sides.quadratic_text`'s, or no exact form. An order against it is decided by
    `exact_sides.compare`, never read from `span`'s enclosure."""
    return _root_side(bound.get("exact_form"))


def _rational(text: object) -> Fraction | None:
    """An exact form as a number, or None where it is a closed form such as a root."""
    if text is None:
        return None
    try:
        return Fraction(str(text))
    except ValueError, ZeroDivisionError:
        return None


def _fixed(scaled: int, places: int) -> str:
    whole, part = divmod(scaled, 10**places)
    return f"{whole}.{part:0{places}d}" if places else str(whole)


def digits(value: Fraction) -> str:
    """The value in decimals, exactly where it terminates soon, else cut and marked."""
    for places in range(EXACT_PLACES + 1):
        scaled = value * 10**places
        if scaled.denominator == 1:
            return _fixed(scaled.numerator, places)
    return _fixed(value.numerator * 10**PLACES // value.denominator, PLACES) + ELLIPSIS


def magnitude(bound: Mapping[str, Any]) -> Fraction:
    """A bound's value: its exact form where that is a number, else its recorded value."""
    rational = _rational(bound.get("exact_form"))
    return rational if rational is not None else Fraction(str(bound["value"]))


def span(bound: Mapping[str, Any]) -> tuple[Fraction, Fraction]:
    """The numbers a case record's bound may be, as a closed interval, for comparing a
    stated bound with it exactly. Its exact form where that is a number, and the value it
    prints where it gives no exact form. Beside a closed form, such as a root or `sqrt`,
    the printed value is a display that may be cut or rounded either way, so it stands for
    every number within one unit of its last printed place, as
    `bounds_agree_at_declared_precision` reads a display: n = 5's verified ceiling prints
    `2 + (1/2)sqrt(2)` rounded up in its 32nd place. An algebraic house's side, written as
    the one root of its minimal polynomial in an interval or, at degree two, as the
    quadratic closed form `exact_sides.quadratic_text` writes (`exact_sides.form`), is read
    exactly by `root_side`; its span here is only an enclosure `ROOT_WIDTH` wide, which
    holds rationals that are not the root, so a comparison that decides anything holds a
    number to `root_side` instead."""
    rational = _rational(bound.get("exact_form"))
    if rational is not None:
        return rational, rational
    rooted = _root_side(bound.get("exact_form"))
    if rooted is not None:
        return exact_sides.enclosure(rooted, ROOT_WIDTH)
    value = Fraction(str(bound["value"]))
    exponent = Decimal(str(bound["value"])).as_tuple().exponent
    if not bound.get("exact_form") or not isinstance(exponent, int):
        return value, value
    unit = Fraction(10) ** exponent
    return value - unit, value + unit


def shown(bound: Mapping[str, Any]) -> str:
    """The value cell: the exact form and its decimals, or a closed form's decimals."""
    exact = bound.get("exact_form")
    value = magnitude(bound)
    if _rational(exact) is None:
        return digits(value)
    if value.denominator == 1 or str(exact) == digits(value):
        return f"`{exact}`"
    return f"`{exact}` = {digits(value)}"


def rungs(records: Iterable[Mapping[str, Any]]) -> str:
    return ", ".join(
        f"{record['id']} `{record['verification']}/{record['confirmation']}`"
        for record in records
    )


def published(source: Source, carrying: Sequence[Mapping[str, Any]]) -> str | None:
    """When the source published the bound, by the register where it can say."""
    dates = [
        str(record["attribution"]["published"])
        for record in carrying
        if (record.get("attribution") or {}).get("source_keys") == [source.key]
    ]
    if dates:
        return min(dates)
    if source.dated is not None:
        return source.dated.isoformat()
    return None if source.year is None else str(source.year)


@dataclass(frozen=True, slots=True)
class Records:
    """What every row is read from, loaded once per render."""

    register: Register
    results: Mapping[str, Mapping[str, Any]]
    sources: Mapping[str, Mapping[str, Any]]
    cases: Mapping[int, Mapping[str, Any]]
    answered: dict[int, Held] = field(
        init=False, default_factory=dict, compare=False, repr=False
    )
    """What `held` has answered for these records, by case. `held` reads the records and
    nothing else, so its answer for a case lasts as long as they do; a copy made with
    `dataclasses.replace` starts empty, since this is no argument of the constructor.
    One render of the result pages asked for the 324 cases 84,649 times (think-9wlv)."""


def _scope(record: Mapping[str, Any]) -> list[int]:
    return sorted(scope_values(dict(record["scope"])))


def load_records() -> Records:
    """The register, the bibliography, and every case a table row can name."""
    register = load_register()
    bibliography = safe_load(BIBLIOGRAPHY.read_text(encoding="utf-8"))
    wanted = set(range(1, HUNDRED + 1))
    for record in register.results:
        wanted.update(_scope(record))
    return Records(
        register=register,
        results={str(record["id"]): record for record in register.results},
        sources={str(source["key"]): source for source in bibliography["sources"]},
        cases={
            n: load_case(n)
            for n in sorted(wanted)
            if (FRONTIER / f"{record_name(n)}.md").exists()
        },
    )


def lane(
    n: int,
    bound: Mapping[str, Any],
    origin: LowerOrigin | None,
    records: Records,
    *,
    recent: bool,
    label: str,
) -> Lane:
    """One lane's value, holder, results, lineage and date, given whether it is recent."""
    value, cell = magnitude(bound), shown(bound)
    if origin is None:
        if recent:
            raise ValueError(f"n={n} {label}: a recent bound whose evidence names no source")
        # A derived bound, or a historical report whose evidence names no one source.
        return Lane(
            value,
            cell,
            "",
            "",
            recent=False,
            ours=False,
            lineage=None,
            published=None,
            bound=bound,
        )
    register = records.register
    if origin.source is None:
        result = project_result(n, origin.novel, register.results)
        return Lane(
            value,
            cell,
            PROJECT_NAME,
            rungs([result]),
            recent=recent,
            ours=True,
            lineage=PROJECT_LINEAGE,
            published=str(result["established"]),
            bound=bound,
        )
    source = origin.source
    carrying = [
        records.results[item] for item in results_carrying(n, origin.own, register.results)
    ]
    if source.lineage is not None and source.lineage not in LINEAGES:
        raise ValueError(f"n={n} {label}: {source.key} has unknown lineage {source.lineage}")
    lineage = LINEAGES.get(source.lineage or "")
    if recent and lineage is None:
        raise ValueError(
            f"n={n} {label}: {source.key} is a recent source and the bibliography "
            "gives it no lineage"
        )
    return Lane(
        value,
        cell,
        source.credited,
        rungs(carrying),
        recent=recent,
        ours=False,
        lineage=lineage,
        published=published(source, carrying),
        bound=bound,
    )


def verified_lane(n: int, case: Mapping[str, Any], records: Records) -> Lane:
    """The verified lower bound, recent where the atlas stars it."""
    bound = case["verified_lower_bound"]
    origin = lower_origin(n, bound, records.register)
    recent = origin is not None and origin.recent
    return lane(n, bound, origin, records, recent=recent, label="lower")


def reported_lane(n: int, case: Mapping[str, Any], records: Records) -> Lane:
    """The reported lower bound, recent where the register's coverage gate says so.

    The star is decided for verified bounds, whose evidence always names its source. A
    reported bound can rest on a historical report the migration carried without one
    (`E-migrated-lower-report`), which the star cannot be asked about; the coverage gate,
    `check_results.recent_evidence`, is the definition written for both lanes, and it is
    the one that guarantees a recent reported bound a register entry to show.
    """
    bound = case["reported_lower_bound"]
    evidence = records.register.evidence
    recent = any(recent_evidence(evidence[item], records.sources) for item in bound["evidence"])
    try:
        origin = lower_origin(n, bound, records.register, "reported lower")
    except ValueError:
        if recent:
            raise
        origin = None
    return lane(n, bound, origin, records, recent=recent, label="reported lower")


def recent_rows(records: Records | None = None) -> list[Row]:
    """Every case `n <= 100` with a recent lower bound in either lane, in `n` order."""
    records = records or load_records()
    rows: list[Row] = []
    for n in range(1, HUNDRED + 1):
        case = records.cases[n]
        verified = verified_lane(n, case, records)
        reported = reported_lane(n, case, records)
        if verified.recent or reported.recent:
            rows.append(Row(n, case["status"] == "proved", verified, reported))
    return rows


def recent_counts(rows: Sequence[Row]) -> RecentCounts:
    verified = [row for row in rows if row.verified.recent]
    return RecentCounts(
        cases=len(rows),
        verified=len(verified),
        ours=sum(row.verified.ours for row in verified),
        exact=sum(row.exact for row in verified),
    )


def _lower_holders(n: int, bound: Mapping[str, Any], records: Records, label: str) -> set[str]:
    """The entries a lower bound rests on, credited as the per-case table credits it."""
    register = records.register
    try:
        origin = lower_origin(n, bound, register, label)
    except ValueError:
        # A historical report whose evidence names several sources: every entry that
        # carries any of it, since no one source is its holder.
        own = own_evidence(bound["evidence"], register)
        return set(results_carrying(n, own, register.results))
    if origin is None:
        return set()
    if origin.source is None:
        return {str(project_result(n, origin.novel, register.results)["id"])}
    return set(results_carrying(n, origin.own, register.results))


def _upper_holders(n: int, bound: Mapping[str, Any] | None, records: Records) -> set[str]:
    """The entries an upper bound rests on: those carrying its own, non-grid evidence."""
    evidence = (bound or {}).get("evidence") or []
    own = own_evidence(evidence, records.register)
    return set(results_carrying(n, own, records.register.results))


def held(n: int, records: Records) -> Held:
    """Which entries case `n`'s four bounds rest on, answered once for each of `records`'
    cases (`Records.answered`)."""
    kept = records.answered.get(n)
    if kept is None:
        kept = records.answered[n] = _held(n, records)
    return kept


def _held(n: int, records: Records) -> Held:
    case = records.cases[n]
    upper = case.get("verified_upper_bound")
    lower = _lower_holders(n, case["verified_lower_bound"], records, "lower")
    reported_lower = _lower_holders(n, case["reported_lower_bound"], records, "reported lower")
    verified_upper = _upper_holders(n, upper, records)
    reported_upper = _upper_holders(n, case.get("reported_upper_bound"), records)
    return Held(
        verified=frozenset(lower | verified_upper),
        reported=frozenset(reported_lower | reported_upper),
        upper_evidence=frozenset(str(item) for item in (upper or {}).get("evidence") or []),
        proved=case["status"] == "proved",
        lower_holders=frozenset(lower | reported_lower),
        upper_holders=frozenset(verified_upper | reported_upper),
    )


def lane_holders(n: int, records: Records, direction: str, lanes: Iterable[str]) -> set[str]:
    """The entries case `n`'s bounds in `direction` (`lower` or `upper`) rest on, in the
    named `lanes` (`verified`, `reported`), read as `held` reads them."""
    case = records.cases[n]
    found: set[str] = set()
    for lane in lanes:
        bound = case.get(f"{lane}_{direction}_bound")
        if direction == "upper":
            found |= _upper_holders(n, bound, records)
        elif bound:
            label = "lower" if lane == "verified" else "reported lower"
            found |= _lower_holders(n, bound, records, label)
    return found


def _is_historical_upper(record: Mapping[str, Any]) -> bool:
    """A pre-project historical upper-bound entry (`attribution.published < RECENT_SINCE`)."""
    attribution = record.get("attribution")
    return (
        str(record.get("kind")) == "upper-bound"
        and isinstance(attribution, Mapping)
        and str(attribution.get("published") or "") < RECENT_SINCE.isoformat()
    )


def standing(record: Mapping[str, Any], records: Records) -> str:
    """Whether an entry holds a case bound now, and if not, why not. An entry whose
    evidence claims no bound (or whose scope is asymptotic) has no standing, `NO_STANDING`.

    A bound that holds none is superseded only where nothing it states is strictly better
    than its case records' bounds; where something is, it is `PENDING_ADOPTION`. An entry
    better at some of its cases and beaten at others is pending adoption as a whole, as
    an entry that still holds one case of several is the current best; asked of the
    beaten cases alone (`result_overview.standing_on`), it is superseded there."""
    entry = str(record["id"])
    cited = {str(item) for item in record["evidence"]}
    claims = {records.register.evidence[item].get("claim") for item in cited}
    if is_asymptotic(record.get("scope") or {}) or not claims & BOUND_CLAIMS:
        return NO_STANDING
    cases = [held(n, records) for n in _scope(record) if n in records.cases]
    if any(entry in case.verified for case in cases):
        return HOLDS
    if any(entry in case.reported for case in cases):
        return HOLDS_REPORTED
    if not cases:
        reported = str(record["confirmation"]) in UNREPLAYED
        second_kind = str(record.get("kind")) in SECOND_PROOF_KINDS
        return (
            (SECOND_CERTIFICATE_REPORTED if reported else SECOND_CERTIFICATE)
            if second_kind
            else (HOLDS_REPORTED if reported else HOLDS)
        )
    # `check_standing` reads this module, so its reader of stated bounds is imported here.
    from devtools.check_standing import improvements, restates  # noqa: PLC0415

    # A second proof: of a proved case's value, a simplification or a formalization
    # that restates the value its case records hold in the lane it can hold, or a
    # pre-project historical upper-bound record whose value equals the case record's
    # current re-certified bound.
    second = (
        (
            "lower-bound" in claims
            and any(case.proved and cited & case.upper_evidence for case in cases)
        )
        or (
            "exact-value" in claims
            and any(case.proved for case in cases)
            and restates(record, records)
        )
        or (str(record.get("kind")) in SECOND_PROOF_KINDS and restates(record, records))
        or (_is_historical_upper(record) and restates(record, records))
    )
    if second:
        reported = str(record["confirmation"]) in UNREPLAYED
        return SECOND_CERTIFICATE_REPORTED if reported else SECOND_CERTIFICATE
    return PENDING_ADOPTION if improvements(record, records) else SUPERSEDED


def _declared(record: Mapping[str, Any], extent: str) -> tuple[str, ...]:
    """The results an entry's `superseded_by` names with this `extent`, in id order."""
    named = {
        str(item["result"])
        for item in record.get("superseded_by") or []
        if item["extent"] == extent
    }
    return tuple(sorted(named))


def superseded(record: Mapping[str, Any], held: str) -> bool:
    """Whether a table of results marks an entry superseded, given its standing `held`.

    A bound, a result whose `kind` is one of `BOUND_KINDS`, is superseded where no case
    bound rests on it now and the case records hold one at least as good as each it
    states, which is derived from the case records and never stored. A better bound they
    have not taken in yet is pending adoption and not superseded: nothing replaced it.
    That a bound is only reported is the result's status (`devtools.result_status`:
    recorded), and a second proof of a value another result holds says so by its kind,
    simplification or formalization.

    A result of any other kind has no place on the frontier to lose, though it may cite
    the evidence of the bound it is about and so derive a standing: `T-003`, the limit
    of a method, cites the bound it measures and derives `superseded`, and no later
    bound supersedes a method's limit. Such a result is superseded only where its
    register entry declares a later result that implies the whole of it
    (`superseded_by`, extent `whole`), which `devtools.check_results` holds to the
    register."""
    if str(record.get("kind")) in BOUND_KINDS and not is_asymptotic(record.get("scope") or {}):
        return held == SUPERSEDED
    return bool(_declared(record, WHOLE))


def superseding(record: Mapping[str, Any], records: Records) -> tuple[str, ...]:
    """The results a superseded bound was superseded by, in id order: the bounds, entries
    of a kind in `BOUND_KINDS`, that the bounds of its own cases rest on now, verified or
    reported, read as `held` reads them. An upper bound's are the upper bounds' holders;
    a lower bound's and an exact value's are the lower bounds' holders, since a
    construction never supersedes a proof. An audit or a correction that cites a bound's
    evidence carries it and supersedes nothing. Empty where no register entry carries
    those bounds.

    Where the entry's words state its bound at a case (`check_standing.findings`), only
    the lanes whose bound ties or beats it there are named. A lane whose bound is worse
    than the entry's replaced nothing: a report beaten in the reported lane is not
    superseded by the holder of a worse verified bound. Where the words state none, both
    lanes are named, as `held` reads them. At a count the entry restates under the owner's
    option D (`check_standing.restated`) both lanes are named too, whatever its words
    state: the predecessor shrunk to first contact proves at least as much, so the bounds
    the case rests on supersede it there, even where its stated side is below them."""
    # `check_standing` reads this module, so its reader of stated bounds is imported here.
    from devtools.check_standing import (  # noqa: PLC0415
        BEATEN,
        EQUAL,
        LANES,
        LOWER,
        UPPER,
        findings,
        restated,
    )

    direction = UPPER if str(record["kind"]) == "upper-bound" else LOWER
    replaced = {
        finding.n: {lane for lane in LANES if getattr(finding, lane) in {BEATEN, EQUAL}}
        for finding in findings(record, records)
        if finding.direction == direction
    }
    restates_at = restated(record)
    found: set[str] = set()
    for n in _scope(record):
        if n in records.cases:
            lanes = set(LANES) if n in restates_at else replaced.get(n, set(LANES))
            found |= lane_holders(n, records, direction, lanes)
    found.discard(str(record["id"]))
    return tuple(
        sorted(entry for entry in found if records.results[entry]["kind"] in BOUND_KINDS)
    )


#: What follows a superseding result's id where no replay has confirmed it: a report,
#: `C0` or `C1`, which holds a case's reported bound and never its verified one
#: (`check_standing`). Until 2026-10-06 a mark named such a result like any other, and
#: "superseded by … T-082" read as though a confirmed result had taken the bound.
REPORTED_MARK = "(reported)"


class Supersession(NamedTuple):
    """One mark of supersession a view draws after a result's status, and the results
    that supersede it, in id order, with those of them no replay has confirmed."""

    mark: str
    """`SUPERSEDED`, or `SUPERSEDED_IN_PART` where a later result implies only part."""
    by: tuple[str, ...]
    reported: frozenset[str] = frozenset()
    """The results among `by` that are reports, standing below `C2`."""

    def named(self) -> tuple[str, ...]:
        """The superseding results as a mark prints them: `T-082 (reported)` for a
        report, the id alone for a confirmed result."""
        return tuple(
            f"{result} {REPORTED_MARK}" if result in self.reported else result
            for result in self.by
        )

    def words(self) -> str:
        """The mark as text, as `RESULTS.md` prints it: `superseded by T-030 and T-046`,
        or `superseded by T-070 and T-082 (reported)`."""
        return f"{self.mark} by {listed(self.named())}" if self.by else self.mark


def listed(ids: Sequence[str]) -> str:
    """Result ids as prose lists them: `T-030`, `T-030 and T-046`, `T-020, T-030 and
    T-046`."""
    return " and ".join(filter(None, (", ".join(ids[:-1]), ids[-1]))) if ids else ""


def supersessions(
    record: Mapping[str, Any], stands: str, records: Records
) -> list[Supersession]:
    """Every mark of supersession an entry carries, given its standing `stands`, whole
    before in part: `superseded` (`superseded`) by the results its cases' bounds rest on
    now for a bound (`superseding`), or by those its entry declares for a result of
    another kind; and `superseded in part` by those its entry declares, which only a
    result of another kind can (`superseded_by`, extent `part`)."""
    bound = str(record.get("kind")) in BOUND_KINDS and not is_asymptotic(
        record.get("scope") or {}
    )
    marks: list[Supersession] = []
    if superseded(record, stands):
        by = superseding(record, records) if bound else _declared(record, WHOLE)
        marks.append(Supersession(SUPERSEDED, by, reports(by, records)))
    part = () if bound else _declared(record, PART)
    if part:
        marks.append(Supersession(SUPERSEDED_IN_PART, part, reports(part, records)))
    return marks


def reports(results: Iterable[str], records: Records) -> frozenset[str]:
    """The results among `results` that no replay has confirmed: below `C2`, which is
    recorded or reviewed (`UNREPLAYED`)."""
    return frozenset(
        result
        for result in results
        if str(records.results[result]["confirmation"]) in UNREPLAYED
    )


def position_marks(record: Mapping[str, Any], held: str, records: Records) -> list[str]:
    """An entry's place on the frontier as the marks a table draws after its status,
    each with the results that supersede it (`supersessions`), or nothing."""
    return [mark.words() for mark in supersessions(record, held, records)]


def is_recent_by_others(record: Mapping[str, Any]) -> bool:
    """An entry by others published on or after `RECENT_SINCE`."""
    attribution = record.get("attribution")
    return bool(attribution) and str(attribution["published"]) >= RECENT_SINCE.isoformat()


def relation(record: Mapping[str, Any], records: Records) -> str:
    lineage = source_lineage(record, records.sources)
    if lineage not in LINEAGES:
        raise ValueError(
            f"{record['id']}: a recent result by others whose sources give no lineage"
        )
    return LINEAGES[lineage]
