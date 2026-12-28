"""Prepared formulas use the face required by their actual browser text context.

Serif prose uses serif mathematics; sans text uses sans mathematics, while a
headline consisting only of mathematics is serif. The walk checks complete canonical
pages and fetched case articles using their prepared visual trees and retained MathML,
with a controlled wrong-profile mutation proving that a face mismatch is detected.
The shared browser launcher fails when an installed-browser gate cannot launch it.
"""

from __future__ import annotations

import html
import os
import re
import socket
from collections.abc import Iterator, Sequence
from pathlib import Path
from typing import Any

import pytest

from devtools import (
    overview_data,
    overview_sections,
    render_case_pages,
    render_overview,
    site_math,
)
from devtools.measure_site_pages import MATH_FACES
from devtools.preview_site import MATH_FACE, press, serve, settle_math
from sqpack.yamlio import safe_load
from tests import site_browser, site_renders

SANS_TEXT = "Source Sans 3 Variable"
SERIF_TEXT = "KPress Quotes"
SERIF_MATH, SANS_MATH = "KPress Math Text", "KPress Math Text Sans"
#: The cases whose records are walked: the settled case, with a closed form in every
#: panel, and an open one.
CASES = (11, 29)
#: A result row's popover headline on the results page, as `row_detail` writes one that
#: is not mathematics alone (so unmarked): the popover's id and the headline's HTML.
#: These are the popovers whose headlines have words and a formula; the page and paper
#: cards navigate and open none.
ROW_HEADLINE = re.compile(
    r'<p class="site-popover-value" id="(pop-result-t-\d+)-title">(.*?)</p>', re.DOTALL
)
#: One actual semantic MathML tree retained beside a statically prepared formula.
FORMULA = re.compile(
    r'<span class="kpress-math-semantic">(<math\b.*?</math>)</span>', re.DOTALL
)
#: A popover headline the writer marks as mathematics alone (`headline_math_face`), on a
#: card's popover or a result row's: the headline's HTML.
MARKED_HEADLINE = re.compile(
    r'<p class="site-popover-value" data-math-face="serif"[^>]*>(.*?)</p>', re.DOTALL
)
#: A popover's headline element, whole, as `row_detail` writes it.
HEADLINE_ELEMENT = re.compile(r'<p class="site-popover-value"[^>]*>.*?</p>', re.DOTALL)
#: A register result whose summary is one bound, `s(11) ≥ 381/100 = 3.81`, so the rows'
#: writer marks its headline as mathematics alone; any of the register's one-bound
#: summaries would do. The `one_bound` fixture checks that this is still so.
ONE_BOUND = "T-018"
#: A register summary that is one code span and nothing outside it, as the register
#: writes it: the formula's text.
LONE_SPAN = re.compile(r"`([^`]+)`")
#: A formula that is one bound on one count: `s(n)`, one relation, then the value, which
#: may be written two ways (`381/100 = 3.81`) but bounds nothing else.
SINGLE_BOUND = re.compile(r"s\(\d+\) [≥≤<>] [^≥≤<>]+")

#: A walk's findings: the formulas set in the wrong face, and every formula counted by
#: (surface, text face, math face).
Walk = tuple[list[str], dict[tuple[str, str, str], dict[str, Any]]]


def marked_formulas(page: str) -> int:
    """The formulas in the popover headlines `page` marks as mathematics alone. The walk
    counts formulas, one per `.kpress-math`, and a marked headline can hold more than one
    (`is_all_math` takes two formulas with nothing between them), so this counts the same
    things rather than the headlines."""
    return sum(len(FORMULA.findall(headline)) for headline in MARKED_HEADLINE.findall(page))


@pytest.fixture(scope="module")
def one_bound() -> overview_data.Result:
    """`ONE_BOUND` as a result row reads it: its register record, which is all the row's
    headline is written from. Parsing the register takes a fraction of a second, where
    the overview's whole load takes seconds.

    The control's premise is a fact about the data, so it is checked here, from the
    register's text alone and without the writer: the result is in the register once,
    and its summary is one code span, with nothing outside it, holding a single bound.
    A register change that breaks the premise fails in setup and names `ONE_BOUND`,
    where the control's own assertions would report it as a writer regression.
    """
    register = safe_load(overview_data.RESULTS.read_text(encoding="utf-8"))
    matches = [entry for entry in register["results"] if entry["id"] == ONE_BOUND]
    assert len(matches) == 1, (
        f"data: {ONE_BOUND} is in the register {len(matches)} times, not once; "
        "set ONE_BOUND to another result whose summary is one bound alone"
    )
    result = overview_data.Result(matches[0], group="", credit="", ours=False)
    alone = LONE_SPAN.fullmatch(result.summary)
    assert alone, (
        f"data: {ONE_BOUND}'s summary {result.summary!r} is no longer one formula with "
        "nothing outside it; set ONE_BOUND to another result whose summary is one bound "
        "alone"
    )
    assert SINGLE_BOUND.fullmatch(alone.group(1)), (
        f"data: {ONE_BOUND}'s summary {result.summary!r} is no longer a single bound; "
        "set ONE_BOUND to another result whose summary is one bound alone"
    )
    return result


@pytest.fixture(scope="module")
def frontier_math_counts() -> tuple[int, int]:
    return site_renders.frontier_math_counts()


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    sync_api = site_browser.api()
    with sync_api.sync_playwright() as driver:
        launched = site_browser.launch(driver)
        yield launched
        launched.close()


@pytest.fixture(scope="module")
def root(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return tmp_path_factory.mktemp("site")


def walk(
    browser: Any,
    address: str,
    *,
    presses: Sequence[str],
    whole: bool,
    ready: str = "",
    shown_popover: str = "",
) -> Walk:
    """Open the actual page and walk its prepared formulas after each interaction.
    The whole-page scroll also places lazy drawings; ready names a fetched or
    canonical article whose content must be visible before the walk."""
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    try:
        page.goto(address, wait_until="load")
        if ready:
            page.locator(ready).wait_for()
        if whole:
            assert settle_math(page) == 0, "math left untypeset"
        for selector in presses:
            press(page, selector)
            if shown_popover:
                assert page.locator(shown_popover).is_visible()
            page.keyboard.press("Escape")
        found: list[dict[str, Any]] = page.evaluate(MATH_FACES)
        rows = {(row["surface"], row["text"], row["math"]): row for row in found}
        return page.evaluate(MATH_FACE), rows
    finally:
        page.close()


@pytest.fixture(scope="module")
def overview(browser: Any, root: Path) -> Walk:
    path = site_renders.write(root, "index.html")["index.html"]
    return walk(browser, path.as_uri(), presses=(), whole=True)


@pytest.fixture(scope="module")
def results(browser: Any, root: Path) -> Walk:
    path = site_renders.write(root, render_overview.RESULTS_PAGE)[render_overview.RESULTS_PAGE]
    return walk(browser, path.as_uri(), presses=(), whole=True)


@pytest.fixture(scope="module")
def frontier_atlas(browser: Any, root: Path) -> Walk:
    path = site_renders.write(root, "frontier.html")["frontier.html"]
    return walk(browser, path.as_uri(), presses=(), whole=False)


@pytest.fixture(scope="module")
def served(root: Path) -> Iterator[str]:
    """The Atlas and two complete records, served for fetch overlays."""
    if live := os.environ.get("SQPACK_SITE_PREVIEW_URL"):
        yield live.rstrip("/") + "/"
        return
    files = [
        site_renders.page("frontier.html"),
        *(
            render_overview.Page(
                render_case_pages.case_url(n),
                site_renders.case_records(CASES)[render_case_pages.case_url(n)],
            )
            for n in CASES
        ),
    ]
    directory = root / "served"
    render_overview.write_site(directory, files)
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = int(probe.getsockname()[1])
    server = serve(directory, port)
    try:
        yield f"http://127.0.0.1:{port}/"
    finally:
        server.shutdown()
        server.server_close()


@pytest.fixture(scope="module")
def case_records(browser: Any, served: str) -> dict[int, Walk]:
    """Each complete canonical case page, without a dynamic reader wrapper."""
    return {
        n: walk(
            browser,
            f"{served}{render_case_pages.case_url(n)}",
            presses=(),
            whole=True,
            ready=f'article.site-case[data-case="{n}"]',
        )
        for n in CASES
    }


@pytest.fixture(scope="module")
def frontier_popover(browser: Any, served: str) -> Walk:
    """The frontier page with case 11's row pressed: its record in the case popover."""
    return walk(
        browser, f"{served}frontier.html", presses=("#n-11 td.site-thumb img",), whole=False
    )


def test_the_overviews_sans_surfaces_set_sans_math_and_its_math_headline_serif(
    overview: Walk,
) -> None:
    """The overview's cards, notes, popovers and tables are sans text with sans math; each
    formula of a popover headline that is mathematics alone is serif, such as a result
    row's whose summary is one bound; and nothing is set wrongly. How many such headlines
    the page holds is a fact about the data, which can be none, so
    `test_a_row_headline_of_math_alone_sets_its_math_serif` holds the serif half with one
    the test writes itself."""
    wrong, rows = overview
    assert wrong == []
    for surface in ("card headline", "card note", "popover headline", "table cell"):
        assert rows[(surface, SANS_TEXT, SANS_MATH)]["count"] > 0, surface
        assert rows[(surface, SANS_TEXT, SANS_MATH)]["alone"] == 0, surface
    # The overview lists the register's most recent rows, so how many of their headlines
    # are mathematics alone is a fact about the data, read from the page as written: on
    # 2026-12-25 T-530 and T-531 moved T-436's `s(19) = ...` off it and left none. Every
    # formula of a headline the writer marks is set serif and alone, and nothing else is.
    marked = marked_formulas(site_renders.html("index.html"))
    headline = rows.get(("popover headline", SANS_TEXT, SERIF_MATH), {"count": 0, "alone": 0})
    assert headline["count"] == headline["alone"] == marked
    assert ("card headline", SANS_TEXT, SERIF_MATH) not in rows


def test_the_results_table_sets_sans_math(results: Walk) -> None:
    """The complete results table uses native MathML with the surrounding sans text face
    (mirroring `frontier.html`), and any serif math in sans text stays restricted to
    all-math popover headlines."""
    wrong, rows = results
    assert wrong == []
    native = rows[("table cell", SANS_TEXT, SANS_TEXT)]
    assert native["count"] > 0
    assert native["backend"] == "native-mathml"
    serif = {key[0]: row for key, row in rows.items() if key[1:] == (SANS_TEXT, SERIF_MATH)}
    assert set(serif) <= {"popover headline"}
    assert all(row["count"] == row["alone"] for row in serif.values())


def test_the_frontier_table_sets_sans_math(
    frontier_atlas: Walk, frontier_math_counts: tuple[int, int]
) -> None:
    """The frontier atlas's table is sans math. The page has no subtitle: its range of
    cases, set as sans math under the title, went on 2026-10-02 (the owner,
    `think-wz9d`). Its case popover, which fetches a record, is walked where the
    records are served (`frontier_popover`)."""
    wrong, rows = frontier_atlas
    assert wrong == []
    native = rows[("table cell", SANS_TEXT, SANS_TEXT)]
    assert native["count"] == frontier_math_counts[0]
    assert native["backend"] == "native-mathml"
    assert not [key for key in rows if key[0] == "subtitle"]


def test_the_case_popover_sets_its_count_serif_and_its_panels_sans(
    frontier_popover: Walk,
) -> None:
    """The count remains a serif math headline. Main bound statements use serif text
    and math; numeric rails and other panels keep their sans faces. The record's steps
    are arrows alone beside the count, with no formula (the owner, 2026-10-23)."""
    wrong, rows = frontier_popover
    assert wrong == []
    assert rows[("popover", SANS_TEXT, SANS_MATH)]["count"] > 0
    assert rows[("visual summary", SANS_TEXT, SANS_MATH)]["count"] > 0
    assert rows[("visual summary", SERIF_TEXT, SERIF_MATH)]["count"] > 0
    assert rows[("popover", SERIF_TEXT, SERIF_MATH)]["count"] == 1
    count = rows[("popover", SANS_TEXT, SERIF_MATH)]
    assert count["count"] == count["alone"] == 1
    for surface, text, face in rows:
        if surface in {"popover", "visual summary"}:
            allowed = {(SANS_TEXT, SANS_MATH), (SERIF_TEXT, SERIF_MATH)}
            if surface == "popover":
                allowed.add((SANS_TEXT, SERIF_MATH))
            assert (text, face) in allowed, (surface, text, face)


@pytest.mark.parametrize("n", CASES)
def test_a_case_records_panels_set_sans_math(case_records: dict[int, Walk], n: int) -> None:
    wrong, rows = case_records[n]
    assert wrong == []
    for surface in ("case bounds", "visual summary"):
        assert rows[(surface, SANS_TEXT, SANS_MATH)]["count"] > 0, surface
    assert rows[("case head", SERIF_TEXT, SERIF_MATH)]["count"] == 1
    assert rows[("visual summary", SERIF_TEXT, SERIF_MATH)]["count"] > 0
    count = rows[("case head", SANS_TEXT, SERIF_MATH)]
    assert count["count"] == count["alone"] == 1
    allowed_serif_case = {
        ("case head", SANS_TEXT, SERIF_MATH),
        ("case head", SERIF_TEXT, SERIF_MATH),
    }
    assert not [
        key
        for key in rows
        if key[0].startswith("case") and key[2] != SANS_MATH and key not in allowed_serif_case
    ]


def test_a_row_headline_of_math_alone_sets_its_math_serif(
    browser: Any, root: Path, one_bound: overview_data.Result
) -> None:
    """The overview's serif half, whatever rows the register puts on the page. One result
    row's headline becomes `ONE_BOUND`'s, a single bound, written by `result_row` from
    its register summary as the page's rows are, and prepared by `site_math` as the
    page is; its real row trigger opens it. The walk counts every formula of a marked
    headline serif and alone, this one included, and finds nothing set wrongly. A row
    writer that leaves a one-bound summary unmarked, a marked headline whose math the
    site sets sans, or the walk's failing to see it alone, fails here even on a page
    whose data marks none.

    `one_bound` has already checked the data, so each failure here is in the code, and
    its message names the step: the page (`site_renders`), the row writer
    (`result_row`, through `row_detail`, `tex_bounds`, `link_prose` and
    `headline_math_face`), `site_math.prepare`, or the site's faces as the walk sees them.
    """
    overview_html = site_renders.html("index.html")
    target, headline = ROW_HEADLINE.findall(overview_html)[0]
    plain = f'<p class="site-popover-value" id="{target}-title">{headline}</p>'
    assert overview_html.count(plain) == 1, (
        f"page: the overview does not write {target}'s headline once as a plain popover value"
    )
    popover = overview_sections.result_row(one_bound, trigger=one_bound.id).popover
    written = HEADLINE_ELEMENT.findall(popover)
    assert len(written) == 1, (
        f"writer: result_row wrote {len(written)} headline elements for {ONE_BOUND}, not one"
    )
    assert overview_sections.SERIF_MATH in written[0], (
        f"writer: result_row left {ONE_BOUND}'s headline, a single bound alone, "
        f"unmarked: {written[0]!r}"
    )
    marked = MARKED_HEADLINE.findall(written[0])
    assert len(marked) == 1, (
        f"writer: result_row's headline for {ONE_BOUND} is not one marked headline: "
        f"{written[0]!r}"
    )
    assert overview_sections.is_all_math(marked[0]), (
        f"writer: result_row marked {ONE_BOUND}'s headline as math alone, but it holds "
        f"more: {marked[0]!r}"
    )
    # The headline takes the place of the target row's, so it takes that row's id.
    own = f'id="pop-result-{one_bound.id.lower()}-title"'
    assert written[0].count(own) == 1, (
        f"writer: result_row's headline for {ONE_BOUND} does not carry its {own} once"
    )
    element = written[0].replace(own, f'id="{target}-title"')
    # A fragment comes back behind a stylesheet of its own; the page links the site's.
    style, prepared = site_math.prepare(element).split("</style>", 1)
    assert style.startswith("<style>"), (
        "prepare: site_math.prepare no longer returns a fragment behind its own stylesheet"
    )
    assert 'data-site-math="serif"' in prepared, (
        "prepare: site_math.prepare did not set the marked headline's math serif: "
        f"{prepared[:200]!r}"
    )
    page = overview_html.replace(plain, prepared, 1)
    assert marked_formulas(page) == marked_formulas(overview_html) + 1, (
        f"prepare: the page with {ONE_BOUND}'s headline does not mark exactly one more "
        "formula than the overview"
    )
    site_renders.write(root, "index.html")
    alone = root / "math-alone.html"
    alone.write_text(page, encoding="utf-8")
    wrong, rows = walk(
        browser,
        alone.as_uri(),
        presses=(f'tr[aria-controls="{target}"] td.site-col-date',),
        whole=False,
        shown_popover=f"#{target}",
    )
    assert wrong == [], f"faces: the site sets these formulas in the wrong face: {wrong}"
    serif = rows[("popover headline", SANS_TEXT, SERIF_MATH)]
    assert serif["count"] == serif["alone"] == marked_formulas(page), (
        f"walk: of the page's {marked_formulas(page)} marked formulas, the walk saw "
        f"{serif['count']} serif in a sans headline and {serif['alone']} of them alone"
    )


def test_the_walk_catches_serif_math_in_a_sans_headline(browser: Any, root: Path) -> None:
    """The control changes one prepared formula in a worded sans headline to the
    serif profile. The clean baseline passes and the same walk names the wrong face,
    from its actual semantic MathML, after its real row trigger opens it."""
    overview_html = site_renders.html("index.html")
    target, headline, semantic = next(
        (target, headline, FORMULA.findall(headline)[0])
        for target, headline in ROW_HEADLINE.findall(overview_html)
        if len(FORMULA.findall(headline)) == 1 and re.match(r"\s*\w", headline)
    )
    plain = f'<p class="site-popover-value" id="{target}-title">{headline}</p>'
    assert overview_html.count(plain) == 1
    assert 'data-site-math="sans"' in headline
    # Change the prepared profile, preserving the real visual tree and MathML.
    damaged = plain.replace('data-site-math="sans"', 'data-site-math="serif"', 1)
    baseline = site_renders.write(root, "index.html")["index.html"]
    trigger = f'tr[aria-controls="{target}"] td.site-col-date'
    clean, _ = walk(
        browser,
        baseline.as_uri(),
        presses=(trigger,),
        whole=False,
        shown_popover=f"#{target}",
    )
    assert clean == []
    marked = root / "marked.html"
    marked.write_text(overview_html.replace(plain, damaged, 1), encoding="utf-8")
    wrong, _ = walk(
        browser,
        marked.as_uri(),
        presses=(trigger,),
        whole=False,
        shown_popover=f"#{target}",
    )
    where = f"p.site-popover-value in #{target}-title"
    example = html.unescape(re.sub(r"<[^>]+>", "", semantic))[:40]
    assert example
    assert wrong == [f"serif math in sans text: {where}: {example}"]


def test_frontier_native_math_wrong_face_is_reported(
    browser: Any,
    frontier_math_counts: tuple[int, int],
    tmp_path: Path,
) -> None:
    path = site_renders.write(tmp_path, "frontier.html")["frontier.html"]
    source = path.read_text()
    source = source.replace(
        "</head>",
        '<style>.site-frontier [data-site-native-math="frontier"] :is(mi,mn,mtext,ms) '
        '{font-family:"Times New Roman";}</style></head>',
        1,
    )
    path.write_text(source)
    wrong, rows = walk(browser, path.as_uri(), presses=(), whole=False)
    assert any("native frontier math" in finding for finding in wrong)
    mutant = rows[("table cell", SANS_TEXT, "Times New Roman")]
    assert mutant["count"] == frontier_math_counts[0]
    assert mutant["backend"] == "native-mathml"
