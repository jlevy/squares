"""Measure `results.html`: what each row carries, part by part, and what a load costs.

`results.html` lists every registered result in one table, and its rows are almost all
of the page, so the page's room under its ceiling (`site_urls.PAGE_BUDGET_EXCEPTIONS`,
`tests/test_overview.py`'s `RESULTS_ROOM_THROUGH`) is a question of what a row costs,
and lightening the page (think-onf6) is a question of which part of a row to make
lighter. Two modes, from `packing/`:

- `bytes` needs no browser. It takes the page as the site build writes it
  (`render_overview.results_page`, with the GitHub links `render_overview.write_site`
  decorates, which is the file hosted CI's `overview` job measures), or a built file
  with `--html`, and reports the page's bytes, the rows' share and the rest, the
  90th-percentile row as `test_the_results_page_has_room_through_its_room_count` ranks
  it, and the rows of that cost left under the ceiling and under
  `site_urls.HARD_HTML_LIMIT`; then every part of a row, each byte given to the
  innermost part that holds it (`PARTS`): the row's own attributes one by one, each
  column's cell, and inside the cells the prepared KaTeX, the semantic MathML and their
  wrapper, the significance meter and its bars, the chips and the case values, each
  with its total, the rows that carry it, its mean and its 90th percentile a row; and
  the same bytes by attribute name across every element of a row. `--baseline PATH`
  prints each figure beside a second page's, such as one saved before a change with
  `--save PATH`. `--write DIR` writes the rendered page into DIR with every shared file
  it names, as `render_overview.write_site` writes the site, for `load`.
- `load DIR...` times `results.html` in each directory in Chromium, every protocol the
  one its own tool sets: `check_site_rendering DIR --page results.html --runs N`
  (layout shift, largest contentful paint, longest task and blocking time at 1280 and
  390 px, light and dark, and the no-JS reading), `measure_site_pages load` at both
  widths (DOMContentLoaded, load, first contentful paint and the bytes moved),
  Chromium's main-thread counters at load (`measure_news_page.load_counters`), and the
  reader's actions on the table (`ACTIONS`: a sort by each of three columns, a kind
  filter, the superseded toggle), each timed by the `interact` probe from the action to
  the second animation frame after it, the frame that paints the table's answer, at
  1280 px. Directories are measured in the order given, so naming a baseline and a
  candidate alternately (`load A B A B`) spreads a shared host's drift over both, and
  `--markdown` ends with each directory's readings pooled over its rounds (`pooled`).

Timings on a shared host are advisory, as `results.html`'s exception says.

Usage, from `packing/`:
    PYTHONPATH=. .venv/bin/python -m devtools.measure_results_page bytes
    PYTHONPATH=. .venv/bin/python -m devtools.measure_results_page bytes --save before.html
    PYTHONPATH=. .venv/bin/python -m devtools.measure_results_page bytes --baseline before.html
    PYTHONPATH=. .venv/bin/python -m devtools.measure_results_page bytes --write SITE_DIR
    SQPACK_CHROMIUM=... PYTHONPATH=. .venv/bin/python -m devtools.measure_results_page \
        load BEFORE_DIR AFTER_DIR --runs 3 --markdown
"""

from __future__ import annotations

import argparse
import gzip
import json
import re
import statistics
import sys
import time
from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from dataclasses import asdict, dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

from devtools import site_urls
from sqpack.probes import probe

PAGE = "results.html"
PROBES = Path(__file__).parent / "probes"
#: Elements that take no end tag, as HTML defines them.
VOID = frozenset(
    (
        "area",
        "base",
        "br",
        "col",
        "embed",
        "hr",
        "img",
        "input",
        "link",
        "meta",
        "source",
        "wbr",
    )
)
#: A row of the results table as the room test finds it.
ROW = re.compile(r'<tr id="t-\d+".*?</tr>', re.DOTALL)
#: One attribute of a start tag, as written.
ATTRIBUTE = re.compile(r"""\s+([^\s=/>]+)(?:\s*=\s*(?:"[^"]*"|'[^']*'|[^\s>]+))?""")
#: The cell a column's class names.
COLUMNS = {
    "site-col-date": "date cell",
    "site-col-s": "significance cell",
    "site-col-result": "result cell",
    "site-col-n": "cases cell",
    "site-col-credit": "credit cell",
    "site-rungs": "rungs cell",
    "site-col-status": "status cell",
    "site-col-id": "id cell",
}
#: The parts `_part` names, besides each row attribute (`row attribute: NAME`) and the
#: row's own tag (`row tag`), the `<tr` and `>` of its start tag and its end tag.
PARTS = (
    "row tag",
    *COLUMNS.values(),
    "other cell",
    "math: prepared KaTeX",
    "math: semantic MathML",
    "math: wrapper",
    "significance meter",
    "significance bars",
    "rung chips",
    "kind chip",
    "standing chip",
    "other chips",
    "case values",
)
#: The widths a load is measured at, as `check_site_rendering` sets them.
WIDTHS = (1280, 390)
#: The reader's actions on the table that `load` times, each a control and, for a
#: filter, the value it is set to and then back from. A sort or a toggle is pressed
#: twice, so both of its states are timed.
ACTIONS: tuple[tuple[str, str, str | None], ...] = (
    ("sort by date", ".site-results thead th:nth-child(1)", None),
    ("sort by significance", ".site-results thead th:nth-child(2)", None),
    ("sort by id", ".site-results thead th:nth-child(8)", None),
    ("kind: upper bound", 'select[data-filter="kind"]', "upper-bound"),
    ("hide superseded", 'input[data-filter="current"]', None),
)
INTERACT = probe(PROBES, "measure_results_page/interact")


#: The part an element is by its class, the first of these it has.
CLASS_PARTS = (
    ("kpress-math-render", "math: prepared KaTeX"),
    ("kpress-math-semantic", "math: semantic MathML"),
    ("kpress-math", "math: wrapper"),
    ("site-significance-bars", "significance bars"),
    ("site-significance", "significance meter"),
    ("site-n-value", "case values"),
)
#: The part a chip (`.site-chip`) is by the attribute it is coloured by.
CHIP_PARTS = (
    ("data-rung", "rung chips"),
    ("data-kind", "kind chip"),
    ("data-status", "standing chip"),
)


def _part(tag: str, attrs: Mapping[str, str | None], inherited: str) -> str:
    """The part an element and what it holds belong to, short of a part inside it."""
    classes = set((attrs.get("class") or "").split())
    if tag == "td":
        return next((COLUMNS[name] for name in COLUMNS if name in classes), "other cell")
    if "site-chip" in classes:
        return next((part for name, part in CHIP_PARTS if name in attrs), "other chips")
    return next((part for name, part in CLASS_PARTS if name in classes), inherited)


class _Row(HTMLParser):
    """One row's bytes, given to the innermost part that holds each, and by attribute. A
    comment, a declaration or a processing instruction counts in the part it sits in, in
    the shape written (`<!--…-->`, `<!…>`, `<?…>`); one written otherwise fails the sum
    `row_parts` checks."""

    def __init__(self, markup: str) -> None:
        super().__init__(convert_charrefs=False)
        self.markup = markup
        self.starts = [0, *(index + 1 for index, char in enumerate(markup) if char == "\n")]
        self.stack: list[tuple[str, str]] = []
        self.parts: Counter[str] = Counter()
        self.attributes: Counter[str] = Counter()

    def _here(self) -> str:
        return self.stack[-1][1] if self.stack else "row tag"

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        raw = self.get_starttag_text() or ""
        own = tag == "tr" and not self.stack
        part = "row tag" if own else _part(tag, dict(attrs), self._here())
        size = len(raw.encode())
        for match in ATTRIBUTE.finditer(raw, len(tag) + 1):
            written = len(match.group(0).encode())
            name = match.group(1).lower()
            self.attributes[name] += written
            if own:
                self.parts[f"row attribute: {name}"] += written
                size -= written
        self.parts[part] += size
        if tag not in VOID:
            self.stack.append((tag, part))

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.stack.pop()

    def handle_endtag(self, tag: str) -> None:
        line, column = self.getpos()
        start = self.starts[line - 1] + column
        part = self._here()
        while self.stack and self.stack.pop()[0] != tag:
            pass
        self.parts[part] += len(self.markup[start : self.markup.index(">", start) + 1].encode())

    def _text(self, text: str) -> None:
        self.parts[self._here()] += len(text.encode())

    def handle_data(self, data: str) -> None:
        self._text(data)

    def handle_entityref(self, name: str) -> None:
        self._text(f"&{name};")

    def handle_charref(self, name: str) -> None:
        self._text(f"&#{name};")

    def handle_comment(self, data: str) -> None:
        self._text(f"<!--{data}-->")

    def handle_decl(self, decl: str) -> None:
        self._text(f"<!{decl}>")

    def handle_pi(self, data: str) -> None:
        self._text(f"<?{data}>")


def row_parts(row: str) -> tuple[Counter[str], Counter[str]]:
    """A row's bytes by part and by attribute name. The parts sum to the row's bytes."""
    parser = _Row(row)
    parser.feed(row)
    parser.close()
    total = sum(parser.parts.values())
    if total != len(row.encode()):
        raise ValueError(
            f"parts of a row sum to {total:,}, not its {len(row.encode()):,} bytes"
        )
    return parser.parts, parser.attributes


def _gzip_bytes(data: bytes) -> int:
    # `measure_news_page.gzip_bytes`, copied so that `bytes` never imports that module's brotli.
    return len(gzip.compress(data, compresslevel=6, mtime=0))


def p90(sizes: Sequence[int]) -> int:
    """The 90th-percentile size as the room test ranks it: `sorted(sizes)[int(n * 0.9)]`."""
    ranked = sorted(sizes)
    return ranked[int(len(ranked) * 0.9)] if ranked else 0


@dataclass(frozen=True)
class Share:
    """One part's bytes over every row."""

    name: str
    total: int
    rows: int
    mean: float
    p90: int
    most: int


@dataclass(frozen=True)
class Measurement:
    """What `results.html` and each of its rows carry."""

    page_bytes: int
    gzip_bytes: int
    rows: int
    row_bytes: int
    other_bytes: int
    p90_row: int
    ceiling: int
    hard_limit: int
    parts: list[Share] = field(default_factory=list[Share])
    attributes: list[Share] = field(default_factory=list[Share])

    def room(self, limit: int) -> int:
        """Rows at the P90 cost that still fit under `limit`, as the room test admits
        them: the most rows whose bytes added to the page's stay strictly below it."""
        return max(limit - self.page_bytes - 1, 0) // self.p90_row if self.p90_row else 0


def _shares(per_row: Sequence[Mapping[str, int]]) -> list[Share]:
    shares = []
    for name in {name for row in per_row for name in row}:
        sizes = [row.get(name, 0) for row in per_row]
        shares.append(
            Share(
                name=name,
                total=sum(sizes),
                rows=sum(1 for size in sizes if size),
                mean=round(sum(sizes) / len(sizes), 1),
                p90=p90(sizes),
                most=max(sizes),
            )
        )
    return sorted(shares, key=lambda share: (-share.total, share.name))


def measure(page: str, *, ceiling: int | None = None) -> Measurement:
    """Measure `page`, a rendered `results.html`, against `ceiling` (the page's own
    ceiling from `site_urls.PAGE_BUDGET_EXCEPTIONS` when none is given)."""
    start = page.index("site-table site-results")
    rows = ROW.findall(page[start : page.index("</table>", start)])
    if not rows:
        raise ValueError("no result row found in the results table")
    by_part: list[Counter[str]] = []
    by_attribute: list[Counter[str]] = []
    for row in rows:
        parts, attributes = row_parts(row)
        by_part.append(parts)
        by_attribute.append(attributes)
    sizes = [len(row.encode()) for row in rows]
    data = page.encode()
    return Measurement(
        page_bytes=len(data),
        gzip_bytes=_gzip_bytes(data),
        rows=len(rows),
        row_bytes=sum(sizes),
        other_bytes=len(data) - sum(sizes),
        p90_row=p90(sizes),
        ceiling=site_urls.PAGE_BUDGET_EXCEPTIONS[PAGE][0] if ceiling is None else ceiling,
        hard_limit=site_urls.HARD_HTML_LIMIT,
        parts=_shares(by_part),
        attributes=_shares(by_attribute),
    )


def rendered_page() -> str:
    """`results.html` as the site build writes it: `render_overview.results_page`, with
    the GitHub links `render_overview.write_site` decorates (`decorate_github_links`)."""
    from devtools import render_overview  # noqa: PLC0415
    from devtools.site_github_links import decorate_github_links  # noqa: PLC0415

    return decorate_github_links(render_overview.results_page().html)


def write_page(directory: Path) -> str:
    """Render `results.html` and write it into `directory` with the shared files it
    names (`render_overview.write_site`), returning the page as written."""
    from devtools import render_overview  # noqa: PLC0415

    render_overview.write_site(directory, [render_overview.results_page()])
    return (directory / PAGE).read_text(encoding="utf-8")


def _signed(value: float) -> str:
    return f"{value:+,.0f}" if value else "0"


#: The page-level figures `bytes` reports, each a label and how it is read.
SUMMARY: tuple[tuple[str, Callable[[Measurement], int]], ...] = (
    ("page bytes", lambda m: m.page_bytes),
    ("gzip bytes (level 6, as served)", lambda m: m.gzip_bytes),
    ("result rows", lambda m: m.rows),
    ("row bytes", lambda m: m.row_bytes),
    ("rest of the page", lambda m: m.other_bytes),
    ("P90 row", lambda m: m.p90_row),
    ("headroom to the ceiling", lambda m: m.ceiling - m.page_bytes),
    ("rows of room to the ceiling", lambda m: m.room(m.ceiling)),
    ("headroom to HARD_HTML_LIMIT", lambda m: m.hard_limit - m.page_bytes),
    ("rows of room to HARD_HTML_LIMIT", lambda m: m.room(m.hard_limit)),
)


def _share_lines(shares: Sequence[Share], earlier: Sequence[Share] | None) -> list[str]:
    if earlier is None:
        return [
            "| part | total | rows | mean a row | P90 a row | most |",
            "| --- | ---: | ---: | ---: | ---: | ---: |",
            *(
                f"| {s.name} | {s.total:,} | {s.rows:,} | {s.mean:,.1f} | {s.p90:,} "
                f"| {s.most:,} |"
                for s in shares
            ),
        ]
    before = {share.name: share for share in earlier}
    now = {share.name: share for share in shares}
    lines = [
        "| part | baseline total | now total | change | baseline P90 | now P90 |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    order = sorted(
        set(before) | set(now), key=lambda name: (-(before.get(name) or now[name]).total, name)
    )
    for name in order:
        was, is_ = before.get(name), now.get(name)
        old_total, new_total = (was.total if was else 0), (is_.total if is_ else 0)
        lines.append(
            f"| {name} | {old_total:,} | {new_total:,} | {_signed(new_total - old_total)} | "
            f"{was.p90 if was else 0:,} | {is_.p90 if is_ else 0:,} |"
        )
    return lines


def report(found: Measurement, baseline: Measurement | None = None) -> str:
    """The `bytes` measurement as Markdown, beside `baseline` when one is given."""
    lines = [f"{PAGE}, ceiling {found.ceiling:,}, hard limit {found.hard_limit:,}", ""]
    if baseline:
        lines += ["| measure | baseline | now | change |", "| --- | ---: | ---: | ---: |"]
        for label, value in SUMMARY:
            before, now = value(baseline), value(found)
            lines.append(f"| {label} | {before:,} | {now:,} | {_signed(now - before)} |")
    else:
        lines += ["| measure | now |", "| --- | ---: |"]
        lines += [f"| {label} | {value(found):,} |" for label, value in SUMMARY]
    for title, shares, earlier in (
        ("Bytes by part of a row", found.parts, baseline.parts if baseline else None),
        (
            "Bytes by attribute name, every element of a row",
            found.attributes,
            baseline.attributes if baseline else None,
        ),
    ):
        lines += ["", title, "", *_share_lines(shares, earlier)]
    return "\n".join(lines)


def _as_json(found: Measurement) -> dict[str, Any]:
    data: dict[str, Any] = asdict(found)
    data["room_to_ceiling"] = found.room(found.ceiling)
    data["room_to_hard_limit"] = found.room(found.hard_limit)
    return data


def interactions(browser: Any, url: str, *, runs: int) -> list[dict[str, Any]]:
    """Each of `ACTIONS` timed `runs` times over one load at 1280 px, light, by the
    `interact` probe: from the action to the second animation frame after it. A sort or
    a toggle is pressed again for its other state; a filter is set to its value and back,
    and both are timed. Reports each action's median, least and most, and the rows shown."""
    from devtools import check_site_rendering  # noqa: PLC0415

    context = browser.new_context(viewport={"width": 1280, "height": 900})
    try:
        page = context.new_page()
        response = page.goto(url, wait_until="load", timeout=60_000)
        if response is None or not response.ok:
            raise ValueError(f"navigation failed: {url}")
        check_site_rendering.wait_for_fonts(page)
        page.wait_for_timeout(check_site_rendering.SETTLE_MS)
        found = []
        for name, selector, value in ACTIONS:
            times: list[float] = []
            shown: list[int] = []
            for _ in range(runs):
                for setting in (value, "") if value is not None else (None, None):
                    timed = page.evaluate(INTERACT, {"selector": selector, "value": setting})
                    times.append(timed["ms"])
                    shown.append(timed["rows"])
            found.append(
                {
                    "action": name,
                    "median_ms": round(statistics.median(times), 1),
                    "least_ms": round(min(times), 1),
                    "most_ms": round(max(times), 1),
                    "timed": len(times),
                    "rows_shown": sorted(set(shown)),
                }
            )
        return found
    finally:
        context.close()


def _median_counters(samples: Sequence[Mapping[str, float]]) -> dict[str, float]:
    # `measure_news_page._median_counters`, copied since that one is private to its module.
    return {key: statistics.median(sample[key] for sample in samples) for key in samples[0]}


def measure_directory(directory: Path, *, runs: int) -> dict[str, Any]:
    """Every `load` reading of `results.html` in one built site directory."""
    from playwright.sync_api import sync_playwright  # noqa: PLC0415

    from devtools import measure_news_page, measure_site_pages  # noqa: PLC0415
    from devtools.preview_site import launch_chromium, serve  # noqa: PLC0415

    data = (directory / PAGE).read_bytes()
    started = time.monotonic()
    report: dict[str, Any] = {
        "directory": str(directory),
        "raw_bytes": len(data),
        "gzip_bytes": _gzip_bytes(data),
        "host_before": measure_news_page.host(),
    }
    checked = measure_news_page.rendering(directory, runs, page=PAGE)
    report["check_site_rendering"] = {
        "protocol": checked["protocol"],
        "scenarios": [
            {
                key: row[key]
                for key in ("width", "scheme", "cls", "lcpMs", "longestTaskMs", "blockingMs")
            }
            | {
                "sample_lcp_ms": [sample["lcpMs"] for sample in row["samples"]],
                "no_js_content_chars": row["static"].get("contentChars"),
                "no_js_unreadable_math": row["static"].get("unreadableMath"),
                "shown_math": row["samples"][0].get("shownMath"),
                "unreadable_math": row["samples"][0].get("unreadableMath"),
            }
            for row in checked["pages"]
        ],
        "failures": checked["failures"],
        "exit": checked["exit"],
    }
    report["verdict"] = measure_news_page.verdict(checked)
    server = serve(directory, 0, as_pages=True)
    base = f"http://127.0.0.1:{server.server_port}"
    try:
        report["loads"] = measure_site_pages.measure_load(
            base, [PAGE], widths=WIDTHS, runs=runs
        )
        with sync_playwright() as driver:
            browser = launch_chromium(driver)
            try:
                report["chromium"] = browser.version
                report["counters"] = [
                    {"width": width}
                    | _median_counters(
                        [
                            measure_news_page.load_counters(
                                browser, f"{base}/{PAGE}", width=width
                            )
                            for _ in range(runs)
                        ]
                    )
                    for width in WIDTHS
                ]
                report["interactions"] = interactions(browser, f"{base}/{PAGE}", runs=runs)
            finally:
                browser.close()
    finally:
        server.shutdown()
        server.server_close()
    report["wall_seconds"] = round(time.monotonic() - started, 1)
    report["host_after"] = measure_news_page.host()
    return report


def load_markdown(reports: Sequence[dict[str, Any]]) -> str:
    """The `load` report as the tables a pull request carries."""
    lines = [
        (
            "| Directory | Raw | Gzip | Worst median CLS | LCP ms | Longest task ms "
            "| Blocking ms | No-JS readable | Passes |"
        ),
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |",
    ]
    for found in reports:
        worst = found["verdict"]["worst_medians"]
        lines.append(
            f"| {found['directory']} | {found['raw_bytes']:,} | {found['gzip_bytes']:,} "
            f"| {worst['cls']:.3f} | {worst['lcpMs']:.0f} | {worst['longestTaskMs']:.0f} "
            f"| {worst['blockingMs']:.0f} "
            f"| {'yes' if not found['verdict']['no_js_failures'] else 'no'} "
            f"| {'yes' if found['verdict']['passes'] else 'no'} |"
        )
    lines += [
        "",
        (
            "| Directory | Width | Scheme | CLS | LCP ms | Longest task ms | Blocking ms "
            "| LCP runs |"
        ),
        "| --- | ---: | --- | ---: | ---: | ---: | ---: | --- |",
    ]
    for found in reports:
        for row in found["check_site_rendering"]["scenarios"]:
            runs = ", ".join(f"{value:.0f}" for value in row["sample_lcp_ms"])
            lines.append(
                f"| {found['directory']} | {row['width']} | {row['scheme']} | {row['cls']:.3f} "
                f"| {row['lcpMs']:.0f} | {row['longestTaskMs']:.0f} | {row['blockingMs']:.0f} "
                f"| {runs} |"
            )
    lines += [
        "",
        "| Directory | Width | DCL ms | Load ms | FCP ms | Transfer bytes |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for found in reports:
        lines += [
            f"| {found['directory']} | {row['width']} | {row['dcl_ms']:.0f} "
            f"| {row['load_ms']:.0f} | {row['fcp_ms']:.0f} | {row['transfer_bytes']:,.0f} |"
            for row in found["loads"]
        ]
    lines += [
        "",
        (
            "| Directory | Width | Script ms | Layout ms | Style ms | Task ms | Layouts "
            "| Style recalcs |"
        ),
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for found in reports:
        lines += [
            f"| {found['directory']} | {row['width']} | {row['script_ms']:.0f} "
            f"| {row['layout_ms']:.0f} | {row['style_ms']:.0f} | {row['task_ms']:.0f} "
            f"| {row['layouts']:.0f} | {row['style_recalcs']:.0f} |"
            for row in found["counters"]
        ]
    lines += [
        "",
        "| Directory | Action (1280 px) | Median ms | Least ms | Most ms | Timed | Rows |",
        "| --- | --- | ---: | ---: | ---: | ---: | --- |",
    ]
    for found in reports:
        lines += [
            f"| {found['directory']} | {row['action']} | {row['median_ms']:.1f} "
            f"| {row['least_ms']:.1f} | {row['most_ms']:.1f} | {row['timed']} "
            f"| {', '.join(str(count) for count in row['rows_shown'])} |"
            for row in found["interactions"]
        ]
    return "\n".join(lines)


def pooled(reports: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    """Each directory's readings over every round it was measured in: for each figure,
    the median of the rounds' own medians, the worst over the scenarios for the four
    `check_site_rendering` limits and the 1280 px reading for the rest."""
    rounds: dict[str, list[dict[str, Any]]] = {}
    for found in reports:
        rounds.setdefault(found["directory"], []).append(found)

    def middle(values: Sequence[float], digits: int = 1) -> float:
        return round(statistics.median(values), digits)

    rows = []
    for directory, taken in rounds.items():
        scenarios = [found["check_site_rendering"]["scenarios"] for found in taken]
        row: dict[str, Any] = {"directory": directory, "rounds": len(taken)}
        for key in ("cls", "lcpMs", "longestTaskMs", "blockingMs"):
            row[key] = max(
                middle([round_[index][key] for round_ in scenarios], 3 if key == "cls" else 1)
                for index in range(len(scenarios[0]))
            )
        for key in ("dcl_ms", "load_ms", "fcp_ms"):
            row[key] = middle([found["loads"][0][key] for found in taken])
        for key in ("task_ms", "style_ms", "layout_ms"):
            row[key] = middle([found["counters"][0][key] for found in taken])
        row["actions"] = {
            action["action"]: middle(
                [
                    next(
                        a["median_ms"]
                        for a in found["interactions"]
                        if a["action"] == action["action"]
                    )
                    for found in taken
                ]
            )
            for action in taken[0]["interactions"]
        }
        rows.append(row)
    return rows


def pooled_markdown(reports: Sequence[dict[str, Any]]) -> str:
    """`pooled` as one table, a row a directory."""
    rows = pooled(reports)
    actions = list(rows[0]["actions"]) if rows else []
    lines = [
        "| Directory | Rounds | CLS | LCP ms | Longest task ms | Blocking ms "
        "| DCL ms (1280) | Load ms (1280) | Task ms (1280) | Style ms (1280) | "
        + " | ".join(f"{name} ms" for name in actions)
        + " |",
        "| --- | ---: |" + " ---: |" * (8 + len(actions)),
    ]
    lines += [
        f"| {row['directory']} | {row['rounds']} | {row['cls']:.3f} | {row['lcpMs']:.0f} "
        f"| {row['longestTaskMs']:.0f} | {row['blockingMs']:.0f} | {row['dcl_ms']:.0f} "
        f"| {row['load_ms']:.0f} | {row['task_ms']:.0f} | {row['style_ms']:.0f} | "
        + " | ".join(f"{row['actions'][name]:.0f}" for name in actions)
        + " |"
        for row in rows
    ]
    return "\n".join(lines)


def _bytes_mode(args: argparse.Namespace, parser: argparse.ArgumentParser) -> int:
    if args.html and args.write:
        parser.error("--write renders the page; it cannot measure --html")
    if args.write:
        page = write_page(args.write)
    else:
        page = args.html.read_text(encoding="utf-8") if args.html else rendered_page()
    if args.save:
        args.save.write_text(page, encoding="utf-8")
    found = measure(page, ceiling=args.ceiling)
    baseline = (
        measure(args.baseline.read_text(encoding="utf-8"), ceiling=args.ceiling)
        if args.baseline
        else None
    )
    if args.json:
        payload: dict[str, Any] = {"now": _as_json(found)}
        if baseline:
            payload["baseline"] = _as_json(baseline)
        print(json.dumps(payload, indent=2))
    else:
        print(report(found, baseline))
    return 0


def _load_mode(args: argparse.Namespace) -> int:
    reports = [measure_directory(path, runs=args.runs) for path in args.directory]
    if args.markdown:
        print(load_markdown(reports))
        print()
        print(pooled_markdown(reports))
    else:
        json.dump(reports, sys.stdout, indent=2)
        print()
    return 0 if all(found["verdict"]["passes"] for found in reports) else 1


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    modes = parser.add_subparsers(dest="mode", required=True)
    sizes = modes.add_parser("bytes", help="the page's and each row's bytes; no browser")
    sizes.add_argument("--html", type=Path, help="a built results.html to measure")
    sizes.add_argument("--baseline", type=Path, help="a results.html to compare against")
    sizes.add_argument("--save", type=Path, help="write the measured page here")
    sizes.add_argument(
        "--write", type=Path, help="write the page and its shared files into this directory"
    )
    sizes.add_argument("--ceiling", type=int, help="the ceiling to measure room against")
    sizes.add_argument("--json", action="store_true", help="print the measurement as JSON")
    loads = modes.add_parser("load", help="time results.html in each built directory")
    loads.add_argument("directory", type=Path, nargs="+", metavar="DIR")
    loads.add_argument("--runs", type=int, default=3)
    loads.add_argument("--markdown", action="store_true", help="print tables, not JSON")
    args = parser.parse_args(argv)
    if args.mode == "load":
        if args.runs < 1:
            parser.error("--runs must be positive")
        if missing := [str(path) for path in args.directory if not (path / PAGE).is_file()]:
            parser.error(f"no {PAGE} in {', '.join(missing)}")
        return _load_mode(args)
    return _bytes_mode(args, parser)


if __name__ == "__main__":
    raise SystemExit(main())
