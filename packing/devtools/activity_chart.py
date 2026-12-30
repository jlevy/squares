"""Server-rendered Results Activity stacked bar chart (`news.html` and homepage `#news`).

Renders a continuous timeline of registered results grouped by their **official
publication or announcement date** (`result.dated`, not website import date) in both
Weekly (Monday-anchored) and Daily granularities as inline SVGs. Within each bar,
segments stack monotonically by significance from S5 (darkest, most saturated) at the
baseline up to S1 (lightest) at the top, color-coded by five semantic result-type groups
drawn from the site's OKLCH hue tokens (`paper-design.md`, Results Activity Chart).

With JavaScript disabled, the initial Weekly chart and legend render cleanly with zero
layout shift and identical geometry. `packing/devtools/overview/activity-chart.js`
enhances the figure with the By Week / By Day toggle, clickable type legend filters
(with dynamic re-stacking and y-axis rescaling), and an accessible hover/focus tooltip.
"""

from __future__ import annotations

import html
import json
import math
import re
from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from functools import cache
from pathlib import Path
from typing import TYPE_CHECKING

from devtools import result_credit
from sqpack.yamlio import safe_load

if TYPE_CHECKING:
    from devtools.overview_data import Overview, Result

#: Significance scores ordered from baseline (bottom, darkest) to top (lightest).
SIGNIFICANCE_ORDER: tuple[int, ...] = (5, 4, 3, 2, 1)

#: Start of the continuous modern research series (`By Week` and `By Day`). Earlier
#: historical literature results (1975-Jul 2026) stay visible in the subtitle and on the
#: all-time `By Year` timeline rather than leaving a half-year empty stretch in weekly/daily
#: views.
SERIES_START = date(2026, 8, 1)


@dataclass(frozen=True, slots=True)
class TypeGroup:
    """One semantic result-type bucket mapped to a site OKLCH hue token."""

    key: str
    label: str
    short_label: str
    kinds: frozenset[str]


#: Five perceptually distinct type buckets aligned with `site.css` topic hues.
#: Ordered from foundational milestones to structural/supporting results so within any
#: significance band the stacking order is deterministic across every bar.
TYPE_GROUPS: tuple[TypeGroup, ...] = (
    TypeGroup(
        key="optimality",
        label="Optimality",
        short_label="Optimality",
        kinds=frozenset({"optimality", "restricted-optimality", "uniqueness"}),
    ),
    TypeGroup(
        key="formalization",
        label="Formalization & audits",
        short_label="Formalization",
        kinds=frozenset({"formalization", "audit"}),
    ),
    TypeGroup(
        key="lower-bound",
        label="Lower bounds",
        short_label="Lower bounds",
        kinds=frozenset({"lower-bound", "case-exclusion"}),
    ),
    TypeGroup(
        key="upper-bound",
        label="Upper bounds",
        short_label="Upper bounds",
        kinds=frozenset({"upper-bound"}),
    ),
    TypeGroup(
        key="structure",
        label="Exact sides & structure",
        short_label="Exact & structure",
        kinds=frozenset(
            {"exact-side", "rigidity", "correction", "method-limit", "simplification"}
        ),
    ),
)

_KIND_TO_GROUP: dict[str, TypeGroup] = {
    kind: group for group in TYPE_GROUPS for kind in group.kinds
}

_GROUP_TO_INDEX: dict[str, int] = {group.key: idx for idx, group in enumerate(TYPE_GROUPS)}

_SEED_DATA_NOTE = re.compile(r"(?:[;,]\s*)?register seed data\b[^;]*", re.IGNORECASE)
_AFTER_CLAUSE = re.compile(r"\s+after\s+")
_CERT_SUFFIX = re.compile(r"\s+certificate$", re.IGNORECASE)
_AUTHOR_SPLIT = re.compile(r"(?:\s*,\s*|\s+and\s+)")
_RESULT_ID_NUM = re.compile(r"^([A-Za-z]+)-(\d+)$")


def primary_credit_names(credit: str) -> tuple[str, ...]:
    """Extract primary credited author surname(s)/handle(s) from a canonical credit line.

    Strips `after ...` lineage tails, trailing `certificate` role suffixes, and
    `register seed data ...` provenance notes, then splits `;`, `,`, and ` and ` clauses
    with first-seen deduplication.
    """
    cleaned = _SEED_DATA_NOTE.sub("", credit.replace(r"\|", "|"))
    names: list[str] = []
    for clause in cleaned.split(";"):
        head = _AFTER_CLAUSE.split(clause.strip(), maxsplit=1)[0].strip()
        if not head:
            continue
        head = _CERT_SUFFIX.sub("", head).strip()
        for part in _AUTHOR_SPLIT.split(head):
            name = part.strip()
            if name:
                names.append(name)
    return tuple(dict.fromkeys(names))


def _result_sort_key(result_id: str) -> tuple[int, str, int]:
    """Deterministic within-day tie-breaker matching numeric `T-NNN` register order."""
    match = _RESULT_ID_NUM.match(result_id)
    if match is not None:
        return (0, match.group(1), int(match.group(2)))
    return (1, result_id, 0)


#: SVG coordinate geometry tuned to the `.site-news` column (~700px desktop) so text
#: renders at crisp ~1:1 CSS pixels and toggling between Weekly and Daily never shifts.
VIEW_WIDTH = 700
VIEW_HEIGHT = 196
PAD_LEFT = 32
PAD_RIGHT = 10
PAD_TOP = 12
PAD_BOTTOM = 26
PLOT_WIDTH = VIEW_WIDTH - PAD_LEFT - PAD_RIGHT
PLOT_HEIGHT = VIEW_HEIGHT - PAD_TOP - PAD_BOTTOM
PLOT_BOTTOM = PAD_TOP + PLOT_HEIGHT


@dataclass(frozen=True, slots=True)
class ActivityBucket:
    """One time bin (a single calendar day or a Monday-anchored ISO week)."""

    start: date
    end: date
    label: str
    total: int
    #: Counts keyed by `(significance_score, type_group_key)` for nonzero cells.
    cells: tuple[tuple[int, str, int], ...]

    def by_significance(self) -> dict[int, int]:
        counts: Counter[int] = Counter()
        for sig, _, n in self.cells:
            counts[sig] += n
        return dict(counts)

    def by_type(self) -> dict[str, int]:
        counts: Counter[str] = Counter()
        for _, group_key, n in self.cells:
            counts[group_key] += n
        return dict(counts)


def type_group_for_kind(kind: str) -> TypeGroup:
    """Map a registered result `kind` to its activity chart type group."""
    group = _KIND_TO_GROUP.get(kind)
    if group is None:
        raise ValueError(f"unmapped result kind for activity chart: {kind!r}")
    return group


def publication_day(result: Result) -> date:
    """Official publication or announcement date (`result.dated`), not import date."""
    from devtools import overview_sections  # noqa: PLC0415

    _, raw = result.dated
    return date.fromisoformat(overview_sections.first_day(raw))


def partition_by_era(results: Iterable[Result]) -> tuple[list[Result], list[Result]]:
    """Split results into `(modern, earlier)` around `SERIES_START`."""
    modern: list[Result] = []
    earlier: list[Result] = []
    for result in results:
        if publication_day(result) >= SERIES_START:
            modern.append(result)
        else:
            earlier.append(result)
    return modern, earlier


def _short_date(day: date) -> str:
    return f"{day.day} {day.strftime('%b')}"


def _week_label(start: date, end: date) -> str:
    if start.month == end.month:
        return f"Week of {start.day}\u2013{end.day} {end.strftime('%b %Y')}"
    return f"Week of {_short_date(start)} \u2013 {_short_date(end)} {end.year}"


def _day_label(day: date) -> str:
    return f"{day.day} {day.strftime('%b %Y')}"


def nice_y_max(peak: int) -> tuple[int, tuple[int, ...]]:
    """Choose a clean upper y-axis ceiling and 3-5 evenly spaced integer ticks."""
    if peak <= 0:
        return 4, (0, 2, 4)
    raw_step = peak / 4.0
    magnitude = 10 ** math.floor(math.log10(raw_step))
    step = magnitude
    for mult in (1, 2, 2.5, 5, 10):
        candidate = mult * magnitude
        if candidate >= raw_step:
            step = math.ceil(candidate)
            break
    step = max(1, step)
    top = int(math.ceil(peak / step) * step)
    ticks = tuple(range(0, top + 1, step))
    return top, ticks


def bucket_results(
    results: Iterable[Result],
    *,
    granularity: str,
) -> tuple[ActivityBucket, ...]:
    """Aggregate results by official publication date into continuous week or day bins."""
    from devtools import overview_sections  # noqa: PLC0415

    if granularity not in {"week", "day"}:
        raise ValueError(f"granularity must be 'week' or 'day', got {granularity!r}")

    records: list[tuple[date, int, str]] = []
    for result in results:
        day = publication_day(result)
        sig = overview_sections.significance(result)
        group = type_group_for_kind(str(result.record["kind"]))
        records.append((day, sig, group.key))

    if not records:
        return ()

    first_day = min(day for day, _, _ in records)
    last_day = max(day for day, _, _ in records)

    if granularity == "week":
        start_monday = first_day - timedelta(days=first_day.weekday())
        end_monday = last_day - timedelta(days=last_day.weekday())
        bin_starts: list[date] = []
        cursor = start_monday
        while cursor <= end_monday:
            bin_starts.append(cursor)
            cursor += timedelta(days=7)
        counts_by_bin: dict[date, Counter[tuple[int, str]]] = {b: Counter() for b in bin_starts}
        for day, sig, group_key in records:
            monday = day - timedelta(days=day.weekday())
            counts_by_bin[monday][(sig, group_key)] += 1
        buckets: list[ActivityBucket] = []
        for monday in bin_starts:
            sunday = monday + timedelta(days=6)
            counter = counts_by_bin[monday]
            cells = tuple(
                (sig, group.key, counter[(sig, group.key)])
                for sig in SIGNIFICANCE_ORDER
                for group in TYPE_GROUPS
                if counter[(sig, group.key)] > 0
            )
            buckets.append(
                ActivityBucket(
                    start=monday,
                    end=sunday,
                    label=_week_label(monday, sunday),
                    total=sum(n for _, _, n in cells),
                    cells=cells,
                )
            )
        return tuple(buckets)

    # Daily granularity: every continuous calendar day from first_day through last_day.
    day_starts: list[date] = []
    cursor = first_day
    while cursor <= last_day:
        day_starts.append(cursor)
        cursor += timedelta(days=1)
    counts_by_day: dict[date, Counter[tuple[int, str]]] = {d: Counter() for d in day_starts}
    for day, sig, group_key in records:
        counts_by_day[day][(sig, group_key)] += 1
    daily_buckets: list[ActivityBucket] = []
    for day in day_starts:
        counter = counts_by_day[day]
        cells = tuple(
            (sig, group.key, counter[(sig, group.key)])
            for sig in SIGNIFICANCE_ORDER
            for group in TYPE_GROUPS
            if counter[(sig, group.key)] > 0
        )
        daily_buckets.append(
            ActivityBucket(
                start=day,
                end=day,
                label=_day_label(day),
                total=sum(n for _, _, n in cells),
                cells=cells,
            )
        )
    return tuple(daily_buckets)


def _x_axis_ticks(
    buckets: Sequence[ActivityBucket], *, granularity: str
) -> list[tuple[int, str]]:
    """Select clean, non-overlapping x-axis labels anchored on month boundaries."""
    if not buckets:
        return []
    ticks: list[tuple[int, str]] = []
    seen_months: set[tuple[int, int]] = set()
    if granularity == "week":
        min_gap = 3 if len(buckets) > 16 else 2
        for index, bucket in enumerate(buckets):
            anchor_date = bucket.end if bucket.start.month != bucket.end.month else bucket.start
            ym = (anchor_date.year, anchor_date.month)
            if ym not in seen_months:
                seen_months.add(ym)
                label = f"{anchor_date.strftime('%b')} {anchor_date.day}"
                ticks.append((index, label))
            elif len(buckets) <= 24 and index % min_gap == 0:
                ticks.append((index, f"{bucket.start.strftime('%b')} {bucket.start.day}"))
        if len(buckets) > 10:
            pruned: list[tuple[int, str]] = []
            for idx, lbl in ticks:
                if not pruned or idx - pruned[-1][0] >= min_gap:
                    pruned.append((idx, lbl))
            ticks = pruned
        if ticks and len(buckets) - 1 - ticks[-1][0] >= min_gap:
            last = buckets[-1].start
            ticks.append((len(buckets) - 1, f"{last.strftime('%b')} {last.day}"))
        return ticks

    # Daily: place ticks on the 1st and 15th of each month with comfortable spacing.
    min_day_gap = max(12, len(buckets) // 9)
    for index, bucket in enumerate(buckets):
        day = bucket.start
        if index == 0 or day.day in {1, 15}:
            label = f"{day.strftime('%b')} {day.day}"
            if not ticks or index - ticks[-1][0] >= min_day_gap:
                ticks.append((index, label))
    if ticks and len(buckets) - 1 - ticks[-1][0] >= min_day_gap:
        last = buckets[-1].start
        ticks.append((len(buckets) - 1, f"{last.strftime('%b')} {last.day}"))
    return ticks


def _render_svg(buckets: Sequence[ActivityBucket], *, granularity: str) -> str:
    """Render one inline SVG stacked bar chart for `'week'` or `'day'`."""
    peak = max((bucket.total for bucket in buckets), default=0)
    y_max, y_ticks = nice_y_max(peak)
    count = max(1, len(buckets))
    slot = PLOT_WIDTH / count
    gap = max(1.0, min(7.0, slot * 0.24)) if granularity == "week" else max(0.5, slot * 0.18)
    bar_width = max(1.4, slot - gap)
    scale = PLOT_HEIGHT / y_max if y_max > 0 else 0.0

    parts: list[str] = [
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" class="site-activity-svg" '
            f'viewBox="0 0 {VIEW_WIDTH} {VIEW_HEIGHT}" '
            f'role="img" aria-label="Published results per {granularity}, stacked from S5 '
            f"(most significant, darkest) at the bottom to S1 (lightest) at the top, "
            f'color-coded by result type" '
            f'data-activity-svg="{granularity}" '
            f'data-plot-top="{PAD_TOP}" data-plot-bottom="{PLOT_BOTTOM}" '
            f'data-plot-height="{PLOT_HEIGHT}" data-y-max="{y_max}">'
        )
    ]

    # Horizontal gridlines and right-aligned y-axis tick labels.
    parts.append('<g class="site-activity-grid" data-activity-grid="true">')
    for tick in y_ticks:
        y = PLOT_BOTTOM - tick * scale
        cls = "site-activity-axis" if tick == 0 else "site-activity-gridline"
        parts.append(
            f'<line class="{cls}" x1="{PAD_LEFT}" y1="{y:.2f}" '
            f'x2="{VIEW_WIDTH - PAD_RIGHT}" y2="{y:.2f}"/>'
        )
        parts.append(
            f'<text class="site-activity-ylabel" x="{PAD_LEFT - 6}" '
            f'y="{y + 3.5:.2f}" text-anchor="end">{tick}</text>'
        )
    parts.append("</g>")

    # X-axis tick labels.
    parts.append('<g class="site-activity-xaxis">')
    for idx, label in _x_axis_ticks(buckets, granularity=granularity):
        cx = PAD_LEFT + (idx + 0.5) * slot
        parts.append(
            f'<line class="site-activity-xtick" x1="{cx:.2f}" y1="{PLOT_BOTTOM}" '
            f'x2="{cx:.2f}" y2="{PLOT_BOTTOM + 4}"/>'
        )
        parts.append(
            f'<text class="site-activity-xlabel" x="{cx:.2f}" '
            f'y="{PLOT_BOTTOM + 17}" text-anchor="middle">{html.escape(label)}</text>'
        )
    parts.append("</g>")

    # Stacked bar columns (one interactive <g> per bucket).
    # Cell counts live directly on each <rect> (`data-s`, `data-type`, `data-count`),
    # avoiding duplicated JSON payloads in the HTML.
    parts.append('<g class="site-activity-bars">')
    for idx, bucket in enumerate(buckets):
        slot_x = PAD_LEFT + idx * slot
        bar_x = slot_x + gap / 2.0
        aria = f"{bucket.label}: {bucket.total} result{'s' if bucket.total != 1 else ''}"
        parts.append(
            f'<g class="site-activity-col" tabindex="0" role="button" '
            f'aria-label="{html.escape(aria, quote=True)}" '
            f'data-activity-col="{idx}" '
            f'data-label="{html.escape(bucket.label, quote=True)}">'
        )
        # Full-height hover/focus hit band so quiet or short bars are easy to inspect.
        parts.append(
            f'<rect class="site-activity-hit" x="{slot_x:.2f}" y="{PAD_TOP}" '
            f'width="{slot:.2f}" height="{PLOT_HEIGHT}"/>'
        )
        # Stack segments strictly S5 -> S4 -> S3 -> S2 -> S1 from PLOT_BOTTOM upward.
        y_cursor = float(PLOT_BOTTOM)
        for sig, gkey, n in bucket.cells:
            seg_h = n * scale
            y_top = y_cursor - seg_h
            parts.append(
                f'<rect class="site-activity-seg" '
                f'data-s="{sig}" data-type="{gkey}" data-count="{n}" '
                f'x="{bar_x:.2f}" y="{y_top:.2f}" '
                f'width="{bar_width:.2f}" height="{seg_h:.2f}"/>'
            )
            y_cursor = y_top
        parts.append("</g>")
    parts.append("</g>")
    parts.append("</svg>")
    return "".join(parts)


def _daily_payload_json(
    daily: Sequence[ActivityBucket],
    modern: Sequence[ResultPoint],
    earlier: Sequence[ResultPoint] = (),
) -> str:
    """Compact JSON payload driving the lazy Daily & By-Year SVGs and bar tooltip credits.

    Stores the modern start date (`d0`), a frequency-ordered `names` table covering both
    modern and historical contributors, per-day item lists `days` for `day >= SERIES_START`,
    and a sparse `earlierYears` map keyed by year string for `day < SERIES_START` only.
    `activity-chart.js` derives day labels, ISO week indices, full-span yearly buckets
    (`earlierYears` + `days`), and stacked cell tallies on the fly so published HTML stays
    compact.
    """
    peak = max((bucket.total for bucket in daily), default=0)
    y_max, y_ticks = nice_y_max(peak)

    all_points = [*modern, *earlier]
    name_counts: Counter[str] = Counter()
    points_by_day: dict[date, list[ResultPoint]] = {}
    for point in modern:
        points_by_day.setdefault(point.day, []).append(point)
    for point in all_points:
        for name in point.credits:
            name_counts[name] += 1

    # Order the deduplicated name table by descending frequency (ties broken
    # alphabetically) so the most common contributors take 1-digit indices in JSON.
    names = [name for name, _ in sorted(name_counts.items(), key=lambda kv: (-kv[1], kv[0]))]
    name_to_idx = {name: idx for idx, name in enumerate(names)}

    days_payload: list[list[list[int]]] = []
    for bucket in daily:
        day_points = sorted(
            points_by_day.get(bucket.start, ()),
            key=lambda p: (-p.sig, _result_sort_key(p.result_id), p.order),
        )
        items = [
            [
                p.sig,
                _GROUP_TO_INDEX[p.group_key],
                *(name_to_idx[name] for name in p.credits),
            ]
            for p in day_points
        ]
        days_payload.append(items)

    points_by_earlier_year: dict[int, list[ResultPoint]] = {}
    for point in earlier:
        points_by_earlier_year.setdefault(point.day.year, []).append(point)
    earlier_years: dict[str, list[list[int]]] = {}
    for year in sorted(points_by_earlier_year):
        year_points = sorted(
            points_by_earlier_year[year],
            key=lambda p: (-p.sig, p.day, _result_sort_key(p.result_id), p.order),
        )
        earlier_years[str(year)] = [
            [
                p.sig,
                _GROUP_TO_INDEX[p.group_key],
                *(name_to_idx[name] for name in p.credits),
            ]
            for p in year_points
        ]

    all_years = [p.day.year for p in all_points]
    y0 = min(all_years) if all_years else SERIES_START.year
    y_end = max(all_years) if all_years else SERIES_START.year

    payload = {
        "view": [VIEW_WIDTH, VIEW_HEIGHT, PAD_LEFT, PAD_RIGHT, PAD_TOP, PAD_BOTTOM],
        "yMax": y_max,
        "yTicks": list(y_ticks),
        "xTicks": [[idx, lbl] for idx, lbl in _x_axis_ticks(daily, granularity="day")],
        "d0": daily[0].start.isoformat() if daily else "",
        "names": names,
        "days": days_payload,
        "y0": y0,
        "yEnd": y_end,
        "earlierYears": earlier_years,
    }
    # Escape `</` so the JSON stays safe inside `<script type="application/json">`.
    return json.dumps(payload, separators=(",", ":")).replace("</", "<\\/")


@dataclass(frozen=True, slots=True)
class ResultPoint:
    """Minimal per-result fields required for the activity chart (`results.yaml`)."""

    day: date
    sig: int
    group_key: str
    kind: str
    credits: tuple[str, ...] = ()
    order: int = 0
    result_id: str = ""


def _parse_first_day(raw: str) -> date:
    """Parse an ISO date (`YYYY-MM-DD`) or year-only string (`YYYY`) to its first day."""
    text = raw.strip()
    if len(text) == 4 and text.isdigit():
        return date(int(text), 1, 1)
    return date.fromisoformat(text[:10])


@cache
def _load_register_points_cached(
    results_key: tuple[Path, int, int],
    bib_key: tuple[Path, int, int],
) -> tuple[ResultPoint, ...]:
    results_path, _, _ = results_key
    bib_path, _, _ = bib_key
    doc = safe_load(results_path.read_text(encoding="utf-8"))
    bib = safe_load(bib_path.read_text(encoding="utf-8"))
    sources = {entry["key"]: entry for entry in bib.get("sources", ())}
    points: list[ResultPoint] = []
    for order, rec in enumerate(doc.get("results", ())):
        attr = rec.get("attribution")
        raw_date = (
            str(attr["published"])
            if isinstance(attr, dict) and attr.get("published") is not None
            else str(rec.get("established") or rec["registered"])
        )
        kind = str(rec["kind"])
        credit = result_credit.credit_line(rec, sources)
        points.append(
            ResultPoint(
                day=_parse_first_day(raw_date),
                sig=int(rec["significance"]["score"]),
                group_key=type_group_for_kind(kind).key,
                kind=kind,
                credits=primary_credit_names(credit),
                order=order,
                result_id=str(rec.get("id", "")),
            )
        )
    return tuple(points)


def load_register_points(
    path: Path | None = None,
    *,
    bibliography_path: Path | None = None,
) -> tuple[ResultPoint, ...]:
    """Read `frontier/results.yaml` and `resources/bibliography.yaml` (mtime-cached) so
    `news_page()` stays fast without parsing all 324 case files."""
    packing_root = Path(__file__).resolve().parent.parent
    target = path if path is not None else packing_root / "frontier" / "results.yaml"
    bib_target = (
        bibliography_path
        if bibliography_path is not None
        else packing_root / "resources" / "bibliography.yaml"
    )
    reg_stat = target.stat()
    bib_stat = bib_target.stat()
    return _load_register_points_cached(
        (target, reg_stat.st_mtime_ns, reg_stat.st_size),
        (bib_target, bib_stat.st_mtime_ns, bib_stat.st_size),
    )


def partition_points_by_era(
    points: Iterable[ResultPoint],
) -> tuple[list[ResultPoint], list[ResultPoint]]:
    """Split lightweight register points into `(modern, earlier)` around `SERIES_START`."""
    modern: list[ResultPoint] = []
    earlier: list[ResultPoint] = []
    for point in points:
        if point.day >= SERIES_START:
            modern.append(point)
        else:
            earlier.append(point)
    return modern, earlier


def bucket_points(
    points: Iterable[ResultPoint],
    *,
    granularity: str,
) -> tuple[ActivityBucket, ...]:
    """Aggregate lightweight register points into continuous week or day bins."""
    if granularity not in {"week", "day"}:
        raise ValueError(f"granularity must be 'week' or 'day', got {granularity!r}")

    records = [(p.day, p.sig, p.group_key) for p in points]
    if not records:
        return ()

    first_day = min(day for day, _, _ in records)
    last_day = max(day for day, _, _ in records)

    if granularity == "week":
        start_monday = first_day - timedelta(days=first_day.weekday())
        end_monday = last_day - timedelta(days=last_day.weekday())
        bin_starts: list[date] = []
        cursor = start_monday
        while cursor <= end_monday:
            bin_starts.append(cursor)
            cursor += timedelta(days=7)
        counts_by_bin: dict[date, Counter[tuple[int, str]]] = {b: Counter() for b in bin_starts}
        for day, sig, group_key in records:
            monday = day - timedelta(days=day.weekday())
            counts_by_bin[monday][(sig, group_key)] += 1
        buckets: list[ActivityBucket] = []
        for monday in bin_starts:
            sunday = monday + timedelta(days=6)
            counter = counts_by_bin[monday]
            cells = tuple(
                (sig, group.key, counter[(sig, group.key)])
                for sig in SIGNIFICANCE_ORDER
                for group in TYPE_GROUPS
                if counter[(sig, group.key)] > 0
            )
            buckets.append(
                ActivityBucket(
                    start=monday,
                    end=sunday,
                    label=_week_label(monday, sunday),
                    total=sum(n for _, _, n in cells),
                    cells=cells,
                )
            )
        return tuple(buckets)

    day_starts: list[date] = []
    cursor = first_day
    while cursor <= last_day:
        day_starts.append(cursor)
        cursor += timedelta(days=1)
    counts_by_day: dict[date, Counter[tuple[int, str]]] = {d: Counter() for d in day_starts}
    for day, sig, group_key in records:
        counts_by_day[day][(sig, group_key)] += 1
    daily_buckets: list[ActivityBucket] = []
    for day in day_starts:
        counter = counts_by_day[day]
        cells = tuple(
            (sig, group.key, counter[(sig, group.key)])
            for sig in SIGNIFICANCE_ORDER
            for group in TYPE_GROUPS
            if counter[(sig, group.key)] > 0
        )
        daily_buckets.append(
            ActivityBucket(
                start=day,
                end=day,
                label=_day_label(day),
                total=sum(n for _, _, n in cells),
                cells=cells,
            )
        )
    return tuple(daily_buckets)


def _render_from_points(points: Iterable[ResultPoint]) -> str:
    """Render the complete Results Activity figure from lightweight register points."""
    modern, earlier = partition_points_by_era(points)
    weekly = bucket_points(modern, granularity="week")
    daily = bucket_points(modern, granularity="day")
    if not weekly:
        return ""

    all_points = [*modern, *earlier]
    first_pub = min(p.day for p in modern)
    since_label = first_pub.strftime("%b %Y")
    earlier_note = ""
    if earlier:
        years = [p.day.year for p in earlier]
        min_year, max_year = min(years), max(years)
        if max_year == SERIES_START.year and SERIES_START.month > 1:
            end_label = (SERIES_START - timedelta(days=1)).strftime("%b %Y")
            span = f"{min_year}\u2013{end_label}"
        else:
            span = f"{min_year}\u2013{max_year}" if min_year != max_year else str(min_year)
        earlier_note = f" (+ {len(earlier)} earlier, {span})"

    week_peak = max((b.total for b in weekly), default=0)
    day_peak = max((b.total for b in daily), default=0)
    active_days = sum(1 for b in daily if b.total > 0)
    type_totals: Counter[str] = Counter()
    sig_totals: Counter[int] = Counter()
    for bucket in weekly:
        for sig, gkey, n in bucket.cells:
            type_totals[gkey] += n
            sig_totals[sig] += n

    all_type_totals: Counter[str] = Counter(p.group_key for p in all_points)
    all_sig_totals: Counter[int] = Counter(p.sig for p in all_points)
    year_counts: Counter[int] = Counter(p.day.year for p in all_points)
    y0 = min(year_counts)
    y_end = max(year_counts)
    year_span_count = y_end - y0 + 1
    year_span_label = f"{y0}\u2013{y_end}" if y0 != y_end else str(y0)
    active_years = len(year_counts)

    week_summary = (
        f"{len(modern)} published since {since_label}{earlier_note} \u00b7 "
        f"{len(weekly)} weeks \u00b7 peak {week_peak}/wk"
    )
    day_summary = (
        f"{len(modern)} published since {since_label}{earlier_note} \u00b7 "
        f"{len(daily)} days ({active_days} active) \u00b7 peak {day_peak}/day"
    )
    year_summary = (
        f"{len(all_points)} published across {year_span_label} \u00b7 "
        f"{year_span_count} year{'s' if year_span_count != 1 else ''} ({active_years} active)"
    )

    legend_buttons = "".join(
        f'<button type="button" class="site-activity-type-btn" '
        f'data-activity-type="{group.key}" aria-pressed="true" '
        f'title="{html.escape(group.label, quote=True)}">'
        f'<span class="site-activity-swatch" data-type="{group.key}" data-s="4" '
        f'aria-hidden="true"></span>'
        f'<span class="site-activity-type-name">{html.escape(group.short_label)}</span>'
        f'<span class="site-activity-type-count" data-activity-type-count="{group.key}" '
        f'data-modern-count="{type_totals[group.key]}" '
        f'data-all-count="{all_type_totals[group.key]}">'
        f"{type_totals[group.key]}</span>"
        f"</button>"
        for group in TYPE_GROUPS
    )

    sig_buttons = "".join(
        f'<button type="button" class="site-activity-sig-btn" '
        f'data-activity-sig="{sig}" aria-pressed="true" '
        f'title="Significance S{sig}">'
        f'<span class="site-activity-swatch" data-s="{sig}" aria-hidden="true"></span>'
        f'<span class="site-activity-sig-name">S{sig}</span>'
        f'<span class="site-activity-type-count" data-activity-sig-count="{sig}" '
        f'data-modern-count="{sig_totals[sig]}" '
        f'data-all-count="{all_sig_totals[sig]}">'
        f"{sig_totals[sig]}</span>"
        f"</button>"
        for sig in SIGNIFICANCE_ORDER
    )

    weekly_svg = _render_svg(weekly, granularity="week")
    daily_json = _daily_payload_json(daily, modern, earlier)

    return (
        '<figure class="site-activity" data-activity-chart '
        'data-granularity="week" data-color-mode="type">\n'
        '<div class="site-activity-bar">\n'
        '<div class="site-tabs site-chooser-small" role="group" '
        'aria-label="Color and key mode">\n'
        '<button type="button" data-activity-mode="type" aria-pressed="true">'
        "By Type</button>\n"
        '<button type="button" data-activity-mode="significance" aria-pressed="false">'
        "By Significance</button>\n"
        "</div>\n"
        '<div class="site-tabs site-chooser-small" role="group" '
        'aria-label="Chart granularity">\n'
        '<button type="button" data-activity-granularity="year" aria-pressed="false" '
        f'title="All-time timeline by publication year '
        f'({html.escape(year_span_label, quote=True)})">'
        "By Year</button>\n"
        '<button type="button" data-activity-granularity="week" aria-pressed="true">'
        "By Week</button>\n"
        '<button type="button" data-activity-granularity="day" aria-pressed="false">'
        "By Day</button>\n"
        "</div>\n"
        "</div>\n"
        '<div class="site-activity-frame">\n'
        '<div class="site-activity-head">\n'
        '<p class="site-activity-title">Published Results Over Time</p>\n'
        f'<p class="site-activity-summary" data-activity-summary '
        f'data-since-label="{html.escape(since_label, quote=True)}" '
        f'data-year-span="{html.escape(year_span_label, quote=True)}" '
        f'data-total-modern="{len(modern)}" '
        f'data-total-all="{len(all_points)}" '
        f'data-year-summary="{html.escape(year_summary, quote=True)}" '
        f'data-week-summary="{html.escape(week_summary, quote=True)}" '
        f'data-day-summary="{html.escape(day_summary, quote=True)}">'
        f"{html.escape(week_summary)}</p>\n"
        "</div>\n"
        '<div class="site-activity-stage" data-activity-stage>\n'
        '<div class="site-activity-panel" data-activity-panel="year" hidden></div>\n'
        f'<div class="site-activity-panel" data-activity-panel="week">{weekly_svg}</div>\n'
        '<div class="site-activity-panel" data-activity-panel="day" hidden>'
        f'<script type="application/json" data-activity-daily>{daily_json}</script>'
        "</div>\n"
        '<div class="site-activity-tooltip" data-activity-tooltip role="status" '
        'aria-live="polite" hidden></div>\n'
        "</div>\n"
        "</div>\n"
        '<figcaption class="site-activity-footer">\n'
        '<div class="site-activity-key" data-activity-key="type">\n'
        '<div class="site-activity-legend" role="group" aria-label="Filter by result type">\n'
        f"{legend_buttons}\n"
        '<button type="button" class="site-activity-reset" data-activity-reset="type" hidden>'
        "All</button>\n"
        "</div>\n"
        "</div>\n"
        '<div class="site-activity-key" data-activity-key="significance" hidden>\n'
        '<div class="site-activity-legend" role="group" aria-label="Filter by significance">\n'
        f"{sig_buttons}\n"
        '<button type="button" class="site-activity-reset" '
        'data-activity-reset="significance" hidden>All</button>\n'
        "</div>\n"
        "</div>\n"
        "</figcaption>\n"
        "</figure>\n"
    )


def render_activity_chart_from_register(path: Path | None = None) -> str:
    """Fast path for `news_page()` reading only `frontier/results.yaml` (mtime-cached)."""
    return _render_from_points(load_register_points(path))


def render_activity_chart(overview: Overview) -> str:
    """Render the Results Activity stacked bar chart figure from a loaded `Overview`."""
    from devtools import overview_sections  # noqa: PLC0415

    points = [
        ResultPoint(
            day=publication_day(r),
            sig=overview_sections.significance(r),
            group_key=type_group_for_kind(str(r.record["kind"])).key,
            kind=str(r.record["kind"]),
            credits=primary_credit_names(r.credit),
            order=idx,
            result_id=r.id,
        )
        for idx, r in enumerate(overview.results)
    ]
    return _render_from_points(points)
