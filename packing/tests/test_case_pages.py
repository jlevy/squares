"""The case records: one record per case at an address of its own, `cases/11.html`,
shown by the record page (`cases/`) and opened the same way, in one case popover, from
the overview's atlas grid and from the frontier table's rows (think-t21m)."""

from __future__ import annotations

import html
import re
import xml.etree.ElementTree as ET
from fractions import Fraction
from html.parser import HTMLParser
from pathlib import Path
from typing import Literal
from urllib.parse import urljoin, urlsplit

import pytest

from devtools import (
    overview_sections,
    paper_structure,
    render_case_pages,
    render_contributors,
    render_overview,
    site_assets,
)
from devtools import render_frontier_page as frontier_page
from devtools import render_research_tables as tables
from devtools.overview_data import math_html
from devtools.profile_links import link_prose
from devtools.render_overview import assert_fetches_only_assets
from devtools.repo_links import DEFAULT_BRANCH, REPO_URL, hash_pinned_links
from sqpack.probes import probe
from tests import site_renders

PROBES = Path(__file__).resolve().parent / "probes"

#: The record page carries the account and the index, and no record: it fetches each
#: record file. Measured at about 1.9 MB on 2026-10-03, when it carried the site's shell
#: inline, its faces and math, as every page did; at 40,771 bytes on 2026-10-04, once it
#: linked the shell from the site's shared assets (`site_assets`) instead.
PAGE_CEILING_BYTES = 100_000
#: One record file is the record alone, with no styles or shell. Measured on 2026-10-03:
#: from 16 KB (n = 1) to 217 KB (n = 11, whose prose and results are the longest, and
#: n = 17 close behind), 10.4 MB for all 324.
RECORD_CEILING_BYTES = 300_000


@pytest.fixture(scope="module")
def page() -> str:
    return next(
        p.html for p in site_renders.forwarders() if p.name == render_case_pages.CASES_PAGE
    )


@pytest.fixture(scope="module")
def records() -> dict[str, str]:
    return site_renders.case_records()


@pytest.fixture(scope="module")
def result_bodies() -> dict[str, str]:
    return site_renders.result_bodies()


@pytest.fixture(scope="module")
def frontier() -> str:
    return site_renders.html("frontier.html")


@pytest.fixture(scope="module")
def overview() -> str:
    return site_renders.html("index.html")


@pytest.fixture(scope="module")
def n11_result_page() -> str:
    """The complete selected result; the records fixture covers every case."""
    pages = list(render_overview.iter_result_fragments(result_ids=frozenset({"T-060"})))
    assert len(pages) == 1
    assert pages[0].name == "result/t-060.html"
    return pages[0].html


@pytest.fixture(scope="module")
def served() -> dict[str, str]:
    """The entry pages as a reader's browser assembles them, with every shared asset
    they link put back in them (`tests.site_renders.served`), by name."""
    names = ("index.html", "atlas.html")
    return {name: site_renders.served(name) for name in names}


@pytest.fixture(scope="module")
def numbers() -> list[int]:
    return sorted(int(path.stem.split("-")[1]) for path in tables.FRONTIER.glob("n-*.md"))


def _program_tag(path: Path, name: str) -> str:
    """The element by which the page `name` loads `path`, a page program: a file of the
    site's shared assets named by its content (`site_assets`)."""
    return site_assets.script_tag(site_assets.shared().assets.script_file(path), name)


def _record(records: dict[str, str], n: int) -> str:
    """Case `n`'s record, the one article its record file carries."""
    text = records[render_case_pages.case_url(n)]
    start = text.index('<article class="site-case"')
    return text[start : text.rindex("</article>") + len("</article>")]


def test_every_case_has_a_record_file_at_its_own_address(
    records: dict[str, str], numbers: list[int]
) -> None:
    assert render_case_pages.case_url(11) == "cases/11.html"
    assert sorted(records) == sorted(f"cases/{n}.html" for n in numbers)
    for n in numbers:
        record = _record(records, n)
        assert record.startswith(f'<article class="site-case" data-case="{n}" '), n
        assert record.count('<article class="site-case"') == 1, n


def test_the_old_record_directories_forward_to_the_atlas() -> None:
    assert render_case_pages.CASES_PAGE == "cases/index.html"
    assert render_case_pages.CASES_PAGE not in render_overview.SITE_PAGES
    assert render_case_pages.CASES_PAGE not in render_overview.PAGES
    assert "cases.html" not in render_overview.SITE_PAGES
    assert ("cases.html", "atlas.html") in render_overview.MOVED_PAGES
    assert (render_case_pages.CASES_PAGE, "atlas.html") in render_overview.MOVED_PAGES


def test_a_record_file_is_a_complete_styled_canonical_page(records: dict[str, str]) -> None:
    """Scripts and no-script readers get the same complete record at its own address."""
    text = records["cases/29.html"]
    assert "<title>29 Unit Squares in a Square: Bounds and Best Packing" in text
    canonical = render_overview.canonical_url("cases/29.html")
    assert f'<link rel="canonical" href="{canonical}">' in text
    assert f'<meta property="og:url" content="{canonical}">' in text
    assert "Packing 29 unit squares:" in text
    assert text.count("<h1 ") == 1
    assert "<main " in text
    assert 'class="kpress-site-header"' in text
    assert 'rel="stylesheet"' in text
    assert "BreadcrumbList" in text
    assert "case-forward" not in text
    assert 'data-kpress-math-rendered="true"' in text
    assert_fetches_only_assets("cases/29.html", text)
    assert f"{site_assets.ASSETS_DIR}/" in text


def test_every_record_file_is_small(records: dict[str, str]) -> None:
    sizes = {name: len(text.encode()) for name, text in records.items()}
    # These cases preserve their full algebraic proofs and verified result history. 204
    # holds ten verified certificates and a section for each of the six that have been
    # its house; each house's section lists every other certificate's side, so the page
    # grows with each adoption. T-231's (think-h01y, 23 October 2026) took it to 320,783
    # bytes: its section is 20,311 and its register entry 7,206. The adoption of T-257
    # (think-3guf, 31 October 2026) took it to 353,894, and that of T-264 (think-ybep, 4
    # November 2026) to 380,427, about 26.5 KB an adoption; the ceiling allowed one more,
    # which T-268's adoption (#914, think-lrj4) used on 5 November 2026: 410,384 bytes,
    # 19,616 below it, less than one more adoption, so the next adoption at 204 moves it as
    # a measured choice (think-rp0d). 260 measured 305,912 bytes on 5 November 2026 once
    # T-269 (#914) was registered beside T-265's house section; its ceiling allowed T-269's
    # adoption, and after it, on 6 November 2026, 260 measures 326,413 bytes, 28,587 below,
    # as the published budgets in `site_urls` say. 303 measured 307,154 bytes in hosted CI
    # on 9 November 2026 once T-278 (#930) was registered beside T-272's house section, and
    # 326,923 locally after T-278's adoption (think-463r); its ceiling, 360,000, allows one
    # more adoption at the larger growth. T-306's adoption at 204 (#1001, think-0y9m, 16
    # November 2026) took 204 to 437,573 bytes in hosted CI, past 430,000, so its ceiling
    # moves to 475,000 as a measured choice for one more adoption. 268 measured 305,839 bytes
    # in hosted CI (run 44736391021) after T-331's adoption (think-78aj, 20 November 2026),
    # its eleventh house, past 300,000, so its ceiling moves to 340,000 as a measured choice
    # for one more adoption, as `site_urls` publishes it. 18 measured 360,136 bytes in
    # hosted CI (run 47785501977, 7 December 2026) once T-356 and T-358 were registered,
    # past 350,000, so its ceiling moves to 400,000 to match `site_urls`. 237 measured
    # 301,546 bytes on 7 December 2026 once T-371 (#1061, think-l9fk) joined its case
    # page, past 300,000, so its ceiling moves to 340,000 as a measured choice for one
    # more adoption, as `site_urls` publishes it. T-369's adoption (#1063, think-3iqa,
    # 7 December 2026) took 260 to 365,633 bytes, 270 to 316,138 bytes, and 299 to
    # 300,415 bytes locally, so their ceilings move to 405,000, 355,000, and 340,000 to
    # match `site_urls`. T-390's adoption (#1198, think-79k7, 11 December 2026) took 264
    # to 319,341 bytes locally (319,191 in hosted CI), so its ceiling moves to 360,000 to
    # match `site_urls`. The intake pass of 29 December 2026 (PR #1495, T-576..T-585)
    # took 156 to 306,690 bytes in hosted CI, past 300,000, so its ceiling moves to
    # 350,000 to match `site_urls`.
    exceptions = {
        "cases/11.html": 500_000,
        "cases/17.html": 650_000,
        "cases/18.html": 570_000,
        "cases/19.html": 445_000,
        "cases/20.html": 350_000,
        "cases/26.html": 330_000,
        "cases/28.html": 360_000,
        "cases/29.html": 385_000,
        "cases/127.html": 340_000,
        "cases/156.html": 350_000,
        "cases/204.html": 505_000,
        "cases/211.html": 375_000,
        "cases/232.html": 365_000,
        "cases/237.html": 365_000,
        "cases/260.html": 405_000,
        "cases/261.html": 350_000,
        "cases/264.html": 360_000,
        "cases/268.html": 385_000,
        "cases/270.html": 385_000,
        "cases/271.html": 350_000,
        "cases/295.html": 340_000,
        "cases/299.html": 340_000,
        "cases/303.html": 435_000,
        "cases/304.html": 410_000,
        "cases/305.html": 320_000,
        "cases/307.html": 345_000,
        "cases/308.html": 340_000,
    }
    for name, size in sizes.items():
        assert size < exceptions.get(name, RECORD_CEILING_BYTES), (name, size)


def test_every_in_page_link_of_every_record_reaches_an_id_on_its_page(
    records: dict[str, str],
) -> None:
    """Review F1 of #897: the adoption writer made its "the certificate" link by stripping
    every character outside `[a-z0-9 -]`, so at 204 and 299, the first adoption whose name
    has diacritics, the link read `#doa-zdens-…` beside the heading id
    `doğa-özdens-…`. Every `href="#…"` a record's page carries must name an id on it."""
    from urllib.parse import unquote  # noqa: PLC0415

    def targets(text: str) -> set[str]:
        # kpress percent-encodes a fragment's non-ASCII characters; a browser decodes it.
        return {unquote(html.unescape(value)) for value in re.findall(r'href="#([^"]+)"', text)}

    broken: dict[str, list[str]] = {}
    for name, text in records.items():
        ids = {html.unescape(value) for value in re.findall(r'\sid="([^"]+)"', text)}
        missing = sorted(target for target in targets(text) if target not in ids)
        if missing:
            broken[name] = missing
    assert not broken
    assert "doğa-özdens-certificate-t-264" in targets(records["cases/204.html"])
    assert "doğa-özdens-certificate-t-263" in targets(records["cases/299.html"])


@pytest.mark.parametrize("tex", ["n = 17", r"s(17) \geq 4.6", "x < y", r"\sqrt{2}"])
@pytest.mark.parametrize("display", ["inline", "display"])
def test_case_math_compaction_keeps_xml_semantics_and_surrounding_markup(
    tex: str, display: Literal["inline", "display"]
) -> None:
    from kpress.format.markdown import (  # noqa: PLC0415
        _render_math,  # pyright: ignore[reportPrivateUsage]
    )

    original = _render_math(tex, display=display, math="auto", env={})
    before = '<p title="&#x03b1;">&#x03b1;</p>'
    after = '<a href="../profiles/manasseh-ahmed.html">Ahmed</a>'
    source = before + original + after
    compact = render_case_pages.compact_math_entities(source)
    assert compact.startswith(before)
    assert compact.endswith(after)
    assert ET.tostring(ET.fromstring(f"<div>{compact}</div>")) == ET.tostring(
        ET.fromstring(f"<div>{source}</div>")
    )
    assert len(compact.encode()) <= len(source.encode())
    assert render_case_pages.compact_math_entities(compact) == compact


class _HtmlEvents(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.events: list[tuple[str, object]] = []
        self.elements: list[tuple[str, dict[str, str | None]]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.events.append(("start", (tag, attrs)))
        self.elements.append((tag, dict(attrs)))

    def handle_endtag(self, tag: str) -> None:
        self.events.append(("end", tag))

    def handle_data(self, data: str) -> None:
        self.events.append(("text", data))


@pytest.mark.parametrize("separator", ["\n", "\u2028", "\r\n"])
@pytest.mark.parametrize("all_html_classes", [False, True])
def test_visual_math_compaction_keeps_html_tree_and_foreign_xml(
    separator: str, *, all_html_classes: bool
) -> None:
    foreign = (
        '<math xmlns="http://www.w3.org/1998/Math/MathML"><mtext>'
        '<span class="mord">native</span></mtext></math>'
        '<svg xmlns="http://www.w3.org/2000/svg"><foreignObject>'
        '<span class="mord">drawing</span></foreignObject></svg>'
    )
    self_closing = '<input class="widget"/><br class="clear"/><span class="mord"/>'
    source = (
        f'<p class="site-result-meta">before{separator}after</p>'
        '<article class="site-result">record</article>'
        '<span class="katex-html"><span class="mord">x</span>'
        '<span class="mrel">&lt;</span><span class="mord mathnormal">y</span></span>'
        "<span title=' class=\"mord\"'>literal class spelling</span>"
        + foreign
        + self_closing
        + '<a href="../profiles/manasseh-ahmed.html">Ahmed</a>'
    )
    compact = render_case_pages.compact_visual_math_classes(
        source, all_html_classes=all_html_classes
    )
    original_tree, compact_tree = _HtmlEvents(), _HtmlEvents()
    original_tree.feed(source)
    compact_tree.feed(compact)
    assert original_tree.events == compact_tree.events
    assert foreign in compact
    assert self_closing in compact
    assert '<article class="site-result">record</article>' in compact
    assert ("<p class=site-result-meta>" in compact) == all_html_classes
    assert len(compact.encode()) < len(source.encode())
    assert (
        render_case_pages.compact_visual_math_classes(
            compact, all_html_classes=all_html_classes
        )
        == compact
    )


def test_a_records_links_are_written_from_its_own_directory(
    records: dict[str, str], tmp_path: Path
) -> None:
    """Every relative link in a record file resolves from `cases/`, where the record
    page that shows it also stands: a site page climbs out (`../atlas.html`), a
    neighbouring record does not (`12.html`). A host page
    elsewhere rebases them against the record file's own address
    (`overview/case-popover.js`)."""
    record = _record(records, 11)
    assert 'href="../frontier.html#n-11"' in record
    assert 'href="../results.html#t-018"' in record
    parsed = _HtmlEvents()
    parsed.feed(record)
    assert ("a", {"href": "../profiles/walter-trump.html"}) in parsed.elements
    for name, page in records.items():
        links = _HtmlEvents()
        links.feed(page)
        for tag, attributes in links.elements:
            href = attributes.get("href")
            if tag != "a" or not href or "profiles/" not in href:
                continue
            parts = urlsplit(href)
            if parts.scheme or parts.netloc:
                continue
            target = urlsplit(urljoin("https://example.test/" + name, href)).path
            assert target.startswith("/profiles/"), (name, href, target)
    assert 'href="10.html" rel="prev" data-case-step="10"' in record
    assert 'href="12.html" rel="next" data-case-step="12"' in record
    assert "data-case-index" not in record
    relative = [
        html.unescape(url)
        for url in re.findall(r'\s(?:href|src)="([^"]*)"', record)
        if not re.match(r"#|[a-zA-Z][a-zA-Z0-9+.-]*:|/", url)
    ]
    support_paths = render_overview.support_file_paths()
    served = {
        f"../{name}"
        for name in (
            *render_overview.SITE_PAGES,
            *support_paths,
            *render_contributors.page_paths(),
        )
    } | {
        "./",
        "../",
    }
    cases = {f"{n}.html" for n in site_renders.overview().cases}
    for url in relative:
        target = url.partition("#")[0].partition("?")[0]
        assert target in served or target in cases, url

    linked_images = {
        name: source
        for name, source in render_case_pages.CASE_IMAGE_FILES.items()
        if f'src="../{name}"' in record
    }
    assert linked_images
    render_overview.write_site(
        tmp_path, [render_overview.Page("cases/11.html", records["cases/11.html"])]
    )
    for name, source in linked_images.items():
        assert name in support_paths
        written = tmp_path / name
        assert written.read_bytes() == source.read_bytes()
        width, height = render_overview.image_dimensions(written)
        image = re.search(rf'<img\b[^>]*src="\.\./{re.escape(name)}"[^>]*>', record)
        assert image is not None
        assert f'width="{width}"' in image[0]
        assert f'height="{height}"' in image[0]


@pytest.mark.parametrize(
    ("url", "moved"),
    [
        ("frontier.html#n-11", "../frontier.html#n-11"),
        ("cases/12.html", "12.html"),
        ("cases/12.html#n-3", "12.html#n-3"),
        ("cases/", "./"),
        ("./", "../"),
        ("papers/x.html?y=1#z", "../papers/x.html?y=1#z"),
        ("#fn-1", "#fn-1"),
        ("https://github.com/jlevy/squares", "https://github.com/jlevy/squares"),
        ("mailto:a@b.c", "mailto:a@b.c"),
        ("", ""),
    ],
)
def test_a_link_from_the_root_is_written_again_from_the_records_directory(
    url: str, moved: str
) -> None:
    assert render_case_pages.rebase_link(url, render_case_pages.CASES_DIR) == moved


def test_rebasing_leaves_scripts_and_styles_alone() -> None:
    script = probe(PROBES, "case_pages/attribute_text")
    style = '<style>a[href="b.html"] {}</style>'
    markup = (
        f'<a href="frontier.html">x</a><script>{script}</script>{style}<img src="poster.png">'
    )
    assert render_case_pages.rebase_links(markup, "cases") == (
        f'<a href="../frontier.html">x</a><script>{script}</script>{style}'
        '<img src="../poster.png">'
    )


def test_the_atlas_grid_and_the_frontier_table_open_the_same_record(
    numbers: list[int], frontier: str
) -> None:
    """Both entry points name each case's record file and open it in the one case
    popover: the atlas grid's cells and the frontier table's `n` are links marked
    `data-case`, and a frontier row names its record for the popover to open. A case
    drawn from its regularized view, the atlas's one tile for it since the House and
    Regularized tabs went (think-k8x9), links the same record, which draws the same view
    and keeps the house drawing as published."""
    grid = overview_sections.atlas_grid()
    assert "<template data-atlas-regularized>" not in grid
    link = r'href="cases/(\d+)\.html" data-case="(\d+)" data-atlas-n="(\d+)"'
    cells = re.findall(link, grid)
    assert [int(n) for n, _, _ in cells] == numbers
    assert all(a == b == c for a, b, c in cells)
    for n in overview_sections.atlas_regularized():
        tile = re.findall(
            rf'<a class="site-atlas-cell" id="atlas-n-{n}" href="cases/{n}\.html"[^>]*>', grid
        )
        assert len(tile) == 1, n
        assert "regularized" not in tile[0], n
    links = re.findall(
        r'<a(?: class="is-new-result")? aria-label="n = \d+: '
        r'(?:recent result; )?open its case record" '
        r'href="cases/(\d+)\.html" '
        r'data-case="(\d+)"',
        frontier,
    )
    assert [int(n) for n, _ in links] == numbers
    assert all(a == b for a, b in links)
    rows = re.findall(r'data-case-row="(\d+)" data-case-href="cases/(\d+)\.html"', frontier)
    assert [int(n) for n, _ in rows] == numbers
    assert all(a == b for a, b in rows)
    for markup in (grid, frontier):
        popovers = [
            node
            for node in paper_structure.parse(markup).walk()
            if "data-case-popover" in node.attrs
        ]
        assert len(popovers) == 1
        assert popovers[0].attrs["id"] == render_case_pages.CASE_POPOVER_ID
        assert popovers[0].attrs["role"] == "dialog"


def test_the_frontier_rows_minimal_popovers_are_gone(
    frontier: str, served: dict[str, str]
) -> None:
    """The popover each frontier row opened until 2026-10-03, its construction, lower
    bound kind and verification notes, went with think-necq: a row opens the case's
    record, which carries all of that. Neither its script nor its styles come with the
    page as it is served."""
    assert "pop-frontier-n-" not in frontier
    assert not re.search(r"<tr\b[^>]*\sdata-row-popover", frontier)
    whole = served["atlas.html"]
    assert render_overview.ROW_POPOVER_SCRIPT.read_text(encoding="utf-8") not in whole
    assert "site-pairs" not in whole


def test_case_entry_pages_carry_the_case_popover_script(
    overview: str, served: dict[str, str]
) -> None:
    """Both Atlas entry pages load the shared popover and grid controls once, with
    each served page carrying the linked programs."""
    atlas = site_renders.html("atlas.html")
    case_popover = render_case_pages.CASE_POPOVER_SCRIPT
    grid_script = render_overview.ATLAS_GRID_SCRIPT
    for name, page in (
        ("index.html", overview),
        ("atlas.html", atlas),
    ):
        assert page.count(_program_tag(case_popover, name)) == 1, name
        assert case_popover.read_text(encoding="utf-8") in served[name], name
        assert page.count(_program_tag(grid_script, name)) == 1, name
        assert grid_script.read_text(encoding="utf-8") in served[name], name
    assert "data-atlas-facts" not in served["atlas.html"]
    assert 'id="pop-atlas"' not in atlas


def test_the_popover_fetches_the_record_and_opens_its_address() -> None:
    markup = render_case_pages.case_popover()
    assert 'id="pop-case" popover' in markup
    assert "data-case-popover" in markup
    assert "data-case-body" in markup
    assert 'data-case-open href="atlas.html"' in markup
    assert 'data-case-frontier href="frontier.html">Finite Frontier row</a>' in markup
    assert 'data-case-atlas href="atlas.html">Atlas diagram</a>' in markup
    assert markup.count('data-go="page"') == 3
    assert "site-card-label" not in markup
    assert "<iframe" not in markup


def test_a_case_count_precedes_its_diagram_and_ordered_status_row() -> None:
    """The common header leads with the count between its steps, then one diagram and
    the status tags."""
    case = dict(next(case for case in frontier_page.frontier_cases() if case["n"] == 15))
    case["reported_status"] = "open" if case["status"] != "open" else "proved"
    markup = render_case_pages.record_head(
        case,
        first=1,
        last=324,
        corrects={"result": "T-018", "credit": "Published result"},
    ).split("</header>", 1)[0]
    eyebrow = markup.index('class="site-card-label site-case-eyebrow"')
    figure = markup.index('class="site-case-figure"')
    title = markup.index('class="site-case-title" data-math-face="serif"')
    badges = markup.index('class="site-case-badges"')
    correction = markup.index('class="site-corrects"')
    # The status row's credit, after the title: an "As published" caption before it
    # credits its source too (regularization policy, sections 12 and 13).
    reported = markup.index('class="site-credit"', title)
    status = markup.index('class="site-chip"')
    assert eyebrow < title < figure < badges < correction < reported < status
    assert 'class="is-new-result" title="Recent result"' not in markup
    assert "site-star" not in markup
    assert markup.count('<figure class="site-case-figure"') == 1
    assert 'class="site-case-interval" data-math-face="serif"' in markup
    assert math_html("n = 15") in markup
    assert 'data-case-step="14"' in markup
    assert 'data-case-step="16"' in markup
    assert "All cases" not in markup
    assert "data-case-index" not in markup


def test_a_regularized_default_draws_its_view_and_keeps_the_house_as_published() -> None:
    """Regularization policy, section 12 (the owner, 13 October 2026): a case whose
    default picture is its regularized view draws the view first, its caption carrying
    the regularization's credit line, and keeps the house drawing one click away in a
    disclosure named "As published", with its source's credit. A case whose view ties its
    house drawing, and a case with no view, draw the house drawing; each head drawing is
    in its canonical pose (section 13), and the house drawing as published follows it
    exactly where that pose turns it (`test_the_as_published_disclosure_follows_...`)."""
    from devtools import default_drawings  # noqa: PLC0415

    cases = {case["n"]: case for case in frontier_page.frontier_cases()}
    record = default_drawings.drawn_views()
    drawn = sorted(frontier_page.drawn_regularized())
    kept = sorted(set(record) - set(drawn))
    plain = next(n for n in sorted(cases) if n not in record)
    n = drawn[0]
    head = render_case_pages.record_head(cases[n], first=1, last=324).split("</header>")[0]
    view = frontier_page.default_svg(n, units=1000)
    house = frontier_page.packing_svg(n, units=1000)
    assert view != house
    figure = head.index('<figure class="site-case-figure">')
    disclosure = head.index('<details class="site-case-published"><summary>As published')
    assert figure < head.index(view) < disclosure < head.index(house)
    assert head.index('class="site-case-title"') < figure
    assert link_prose(html.escape(default_drawings.credit_line(n))) in head[:disclosure]
    assert 'href="profiles/evan-daniel.html">Daniel</a>' in head[:disclosure]
    published = head[disclosure:]
    assert '<figure class="site-case-figure site-case-published-figure">' in published
    assert "The packing as published, " in published
    upper = cases[n]["reported_upper_bound"]
    assert (
        frontier_page.credit(upper.get("found_by"), upper.get("found_year"), n=n) in published
    )
    assert published.count("<svg ") == 1
    for other in [*kept[:1], plain]:
        head = render_case_pages.record_head(cases[other], first=1, last=324)
        head = head.split("</header>")[0]
        assert head.index('<p class="site-case-title"') < head.index(
            frontier_page.default_svg(other, units=1000)
        ), other
        turned = not frontier_page.default_pose(other).identity
        assert ("site-case-published" in head) is turned, other
        assert "Regularized by" not in head, other
    if kept:
        data = render_case_pages.record_head(cases[kept[0]], first=1, last=324)
        assert '<span class="site-card-label">Regularized drawing</span>' not in data


def test_as_published_credits_the_source_of_the_drawn_packing() -> None:
    """The house drawing kept "as published" is credited to the source whose packing it
    pictures, the rule the atlas builder reads the witness by
    (`devtools.pictured_source`), not to the source of the side: where an exact optimum
    of a packing reports the side, the packing is its finder's (review B1 of #591, at 14
    counts). A record that names no finder is credited to its source
    alone, with no empty credit before it (B3)."""
    from devtools.build_bound_citations import load_case  # noqa: PLC0415
    from devtools.pictured_source import (  # noqa: PLC0415
        EXACT_OPTIMA_SOURCE_KEY,
        pictured_source_key,
    )

    drawn = sorted(frontier_page.drawn_regularized())
    uppers = {n: load_case(n)["reported_upper_bound"] for n in drawn}
    solved = [n for n in drawn if uppers[n].get("source_key") == EXACT_OPTIMA_SOURCE_KEY]
    if not solved:
        pytest.skip("no drawn default reports its side from the exact optima")
    n = solved[0]
    caption = render_case_pages.as_published(n)
    pictured = pictured_source_key(n, EXACT_OPTIMA_SOURCE_KEY)
    assert pictured != EXACT_OPTIMA_SOURCE_KEY
    assert f'<span class="site-credit">{html.escape(pictured)}</span>' in caption
    assert html.escape(EXACT_OPTIMA_SOURCE_KEY) not in caption
    unfound = [n for n in drawn if not uppers[n].get("found_by")]
    if unfound:
        caption = render_case_pages.as_published(unfound[0])
        assert (
            "<figcaption>The packing as published, in its source\u2019s pose "
            '<span class="site-credit">'
        ) in caption
        assert ",  " not in caption


def test_the_as_published_disclosure_follows_a_view_or_a_turning_pose(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Regularization policy, section 13 (the owner, 23 October 2026): the head drawing
    is the default picture in its canonical pose, and the house drawing as published
    keeps its source's pose. So the "As published" disclosure follows the head drawing
    wherever the two differ: where a regularized view is drawn, whatever its pose, and
    where the pose turns the house drawing. Its caption says the drawing in it is in its
    source's pose. The poses here are set, not the record's, so the rule is held whatever
    the record decides."""
    from devtools import default_drawings, flip_regularization  # noqa: PLC0415
    from devtools.flip_regularization import IDENTITY, Pose  # noqa: PLC0415

    record = default_drawings.drawn_views()
    view = min(frontier_page.drawn_regularized())
    turned = Pose(rotate=270, flip=True)
    house = next(
        n
        for n in range(1, 325)
        if n not in record
        and frontier_page.packing_svg(n, units=1000, pose=turned)
        != frontier_page.packing_svg(n, units=1000)
    )
    opening = '<details class="site-case-published">'
    for pose in (IDENTITY, turned):
        poses = dict.fromkeys(range(1, 325), pose)
        monkeypatch.setattr(flip_regularization, "poses", poses.copy)
        figure = render_case_pages.packing_figure(house)
        head = figure.split("</figure>")[0]
        assert frontier_page.packing_svg(house, units=1000, pose=pose) in head, pose
        assert (opening in figure) is not pose.identity, pose
        if not pose.identity:
            published = figure.split(opening)[1]
            assert frontier_page.packing_svg(house, units=1000) in published
            assert "The packing as published, in its source\u2019s pose" in published
        figure = render_case_pages.packing_figure(view)
        head = figure.split("</figure>")[0]
        drawn = frontier_page.packing_svg(
            view, units=1000, root=frontier_page.REGULARIZED_RENDERINGS, pose=pose
        )
        assert drawn in head, pose
        assert opening in figure, pose
        assert frontier_page.packing_svg(view, units=1000) in figure.split(opening)[1]


def test_the_old_case_directory_retains_known_counts_in_its_forwarder(
    page: str, numbers: list[int]
) -> None:
    """Atlas is the directory; the legacy address retains validated case selectors."""
    assert 'data-moved-to="../atlas.html"' in page
    assert f'data-case-numbers="{",".join(map(str, numbers))}"' in page
    assert "data-case-reader" not in page
    assert '<article class="site-case"' not in page
    assert 'href="../atlas.html"' in page
    assert "site-case-index" not in page


def test_the_page_fetches_only_the_shared_assets_and_is_under_its_ceiling(page: str) -> None:
    """The page fetches nothing but the site's shared assets, each a file the build
    writes, and names every one from `cases/`, where it stands: `../assets/`, never an
    `assets/` beside it that the site does not have."""
    assert_fetches_only_assets(render_case_pages.CASES_PAGE, page)
    assert not re.search(r'(?:href|src)="assets/', page)
    assert len(page.encode()) < PAGE_CEILING_BYTES


def test_every_record_opens_with_its_visual_summary(
    records: dict[str, str], numbers: list[int]
) -> None:
    """The eyebrow and the count between its steps precede the diagram and the status
    icons, followed by the number line, main bound, further data and original prose,
    without duplicating the drawing."""
    for n in numbers:
        record = _record(records, n)
        order = [
            record.index('<header class="site-case-head"'),
            record.index('class="site-card-label site-case-eyebrow"'),
            record.index('class="site-case-title"'),
            record.index('<figure class="site-case-figure'),
            record.index('<p class="site-case-status"'),
            record.index('<section class="site-case-summary'),
            record.index('<div class="site-atlas-gap"'),
            record.index('<p class="site-atlas-pop-bound"'),
            record.index('<div class="site-case-data"'),
            record.index('<div class="site-case-prose"'),
        ]
        assert order == sorted(order), n
        # The default picture, and for a case drawn from its regularized view or turned
        # by its pose the house drawing as published, in a disclosure after it
        # (`test_the_as_published_disclosure_follows_a_view_or_a_turning_pose`).
        published = (
            n in frontier_page.drawn_regularized() or not frontier_page.default_pose(n).identity
        )
        figures = record.count('<figure class="site-case-figure')
        assert figures - record.count("site-case-published-figure") == 1, n
        assert record.count('<details class="site-case-published">') == published, n
        assert figures == 1 + published, n
        assert 'class="site-case-interval" data-math-face="serif"' in record, n
        assert 'class="site-atlas-pop-bound" data-math-face="serif"' in record, n
        assert "<svg " in record, n
        assert f"s({n})" in html.unescape(re.sub(r"<[^>]+>", "", record)), n
        assert "data-kpress-math" in record, n


def test_a_result_about_one_case_shows_the_same_visual_summary(n11_result_page: str) -> None:
    document = _HtmlEvents()
    document.feed(n11_result_page)
    document.close()

    def positions(tag: str, classes: str) -> list[int]:
        required = set(classes.split())
        return [
            index
            for index, (element_tag, attrs) in enumerate(document.elements)
            if element_tag == tag and required <= set((attrs.get("class") or "").split())
        ]

    assert positions("section", "site-case-summary")
    order = [
        positions("span", "site-card-label site-case-eyebrow")[0],
        positions("figure", "site-case-figure")[0],
        positions("p", "site-popover-value site-result-case-n")[0],
        positions("div", "site-atlas-gap")[0],
    ]
    assert order == sorted(order)
    assert (
        sum(
            tag == "figure" and attrs.get("class") == "site-case-figure"
            for tag, attrs in document.elements
        )
        == 1
    )
    assert any(
        document.elements[index][1].get("data-math-face") == "serif"
        for index in positions("p", "site-atlas-pop-bound")
    )


def _declarations(css: str, selector: str) -> str:
    """The declarations of every rule in `css` whose selector is exactly `selector`."""
    rules = re.sub(r"/\*.*?\*/", "", css, flags=re.DOTALL)
    found = re.findall(rf"(?:^|}}|{{)\s*{re.escape(selector)} {{([^}}]*)}}", rules)
    assert found, selector
    return "".join(found)


@pytest.mark.parametrize("units", [1000, overview_sections.ATLAS_UNITS])
def test_the_compact_case_drawing_keeps_its_own_line_weight(units: int) -> None:
    """The canonical and fetched article share a compact drawing, whose lines keep
    the weight they have at 12rem however large it is shown
    (`think-pkz0`): the stylesheet draws them in the page's units (`non-scaling-stroke`)
    at the share of the drawing's width the drawing gives them up to 12rem across. The
    shares are read here from the drawing itself, at the record's units and a result
    overview's, so the stylesheet and the drawing cannot part."""
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    assert "inline-size: min(20rem, 100%);" in _declarations(css, ".site-case-figure")
    assert ".site-case-pop .site-case-figure" not in css
    figure = _declarations(css, ".site-case-figure")
    assert "container-type: inline-size;" in figure
    assert "--site-case-figure-lines: min(100cqi, 12rem);" in figure
    assert "vector-effect: non-scaling-stroke;" in _declarations(
        css, ".site-case-figure > svg :is(rect, path)"
    )
    # The figure's rules name its drawing alone: a caption's typeset radical is an `svg`.
    assert not re.search(r"\.site-case-figure svg\b", css)
    svg = frontier_page.packing_svg(11, units=units)
    box = re.search(r'viewBox="\S+ \S+ (\S+) \S+"', svg)
    frame = re.search(r'<rect [^>]*stroke-width="([\d.]+)"', svg)
    lines = re.search(r'<g [^>]*stroke-width="([\d.]+)"', svg)
    assert box is not None
    assert frame is not None
    assert lines is not None
    width = Fraction(box.group(1))
    for selector, drawn in (
        (".site-case-figure > svg > rect", frame),
        (".site-case-figure > svg path", lines),
    ):
        share = re.search(
            r"stroke-width: calc\(var\(--site-case-figure-lines\) \* ([\d.]+) / ([\d.]+)\);",
            _declarations(css, selector),
        )
        assert share, selector
        assert (
            Fraction(share.group(1)) / Fraction(share.group(2))
            == Fraction(drawn.group(1)) / width
        )


def test_no_math_is_left_as_source_text(records: dict[str, str]) -> None:
    for name, text in records.items():
        assert not re.search(r"\{\{[A-Z0-9_]+\}\}", text), name
        article = re.sub(r"<script.*?</script>", "", text, flags=re.DOTALL)
        assert not re.search(r"(?<![\w\\])\$[^$\s][^$<]*\$", article), name
    record = _record(records, 11)
    # The case files' formulas, which they write in code spans, are set as math.
    assert "<code>s(11)</code>" not in record
    assert "<code>31/8</code>" not in record


def test_case_291_typesets_the_general_bound_and_retains_the_exact_ceiling(
    records: dict[str, str],
) -> None:
    record = _record(records, 291)
    formula = re.search(r"General bound: (.*?)\.</p>", record, re.DOTALL)
    assert formula is not None
    assert "data-kpress-math-rendered" in formula[1]
    assert "sqrt(" not in formula[1]
    assert "&gt;=" not in formula[1]
    assert "<msqrt>" in formula[1]
    # Since T-155 the ceiling is the regularized certificate's exact side, a fraction too
    # long for the bound's panel (`render_case_pages.bound_tex`), which prints its decimal;
    # the record's prose typesets the side itself.
    assert 'id="the-verified-upper-bound-is-a-ceiling"' in record
    assert "<mn>17.53553390593273762200422181052425</mn>" in record
    assert "17.53553390593274" in record
    # Since 15 December 2026 (T-403, #1246), de Winter's confirmed 4303/250 = 17.212
    # replaces Trevor Green's unverified DS7 reported lower bound at n = 291.
    assert re.search(
        r'href=(?:"\.\./profiles/joost-de-winter\.html"'
        r"|\.\./profiles/joost-de-winter\.html)>de Winter</a>",
        record,
    )
    assert (
        "Unrestricted unit-square packing with independent rotations and disjoint interiors."
        in record
    )
    # n = 290 took the same exact side on 13 October 2026 (T-156); n = 150 still holds
    # Evan Daniel's certificate side rounded up (T-101), short enough to set as a fraction.
    assert "<mn>17.53553390593273762200422181052425</mn>" in _record(records, 290)
    earlier = _record(records, 150)
    assert "<mn>1277817459305203</mn>" in earlier
    assert "<mn>100000000000000</mn>" in earlier


def test_case_11_carries_its_polynomial_results_verification_and_links(
    records: dict[str, str],
) -> None:
    record = _record(records, 11)
    assert "Minimal polynomial, degree 8" in record
    assert "<msup><mi>s</mi><mn>8</mn></msup>" in record
    assert "<msup><mi>s</mi><mn>7</mn></msup>" in record
    for result in ("T-018", "T-026", "T-033"):
        assert f'<a href="../results.html#{result.lower()}">{result}</a>' in record
    assert '<a href="../frontier.html#n-11">' in record
    branch = f"{REPO_URL}/blob/{DEFAULT_BRANCH}/"
    assert f'class="site-case-github" href="{branch}packing/frontier/n-011.md"' in record
    # What the frontier row's popover said until 2026-10-03 is the record's now.
    assert '<span class="site-card-label">Verification</span>' in record


def test_a_case_records_results_list_significance_first(records: dict[str, str]) -> None:
    """Each result in a case record shows its rungs after its id as the tables do: S,
    then V, then C (`overview_sections.rung_chips`)."""
    results = {result.id: result for result in site_renders.overview().results}
    heads = re.findall(
        r'<li class="site-case-result" data-result="(T-\d{3})">'
        r'<p class="site-case-result-head"><a [^>]*>T-\d{3}</a> (.*?) '
        r'<span class="site-credit">',
        _record(records, 11),
    )
    assert {"T-018", "T-026", "T-033"} <= {result_id for result_id, _ in heads}
    for result_id, chips in heads:
        assert chips == overview_sections.rung_chips(results[result_id]), result_id
        assert [label[0] for label in re.findall(r">([SVC]\d)</span>", chips)] == list("SVC")


def test_every_repository_link_names_main(page: str, records: dict[str, str]) -> None:
    from devtools.check_published_site import repository_links  # noqa: PLC0415

    for text in (page, *records.values()):
        assert not hash_pinned_links(text)
    links = [link for text in records.values() for link in repository_links(text)]
    assert links
    assert {ref for _, ref, _ in links} == {DEFAULT_BRANCH}


def test_a_link_to_another_case_file_opens_its_record(records: dict[str, str]) -> None:
    """`n-013.md` links `n-012.md`; in a record that is case 12's record file."""
    record = _record(records, 13)
    assert 'href="12.html"' in record
    assert 'href="32.html"' in record


@pytest.mark.parametrize(
    ("code", "tex"),
    [
        ("s(11) > 31/8 = 3.875", "s (11) > 31 / 8 = 3.875"),
        ("2 + 4/sqrt(5) = 3.788854\u2026", r"2 + 4 / \sqrt{5} = 3.788854 \ldots"),
        ("18*sqrt(5)/101", r"18 \sqrt{5} / 101"),
        ("\u2308\u221a112\u2309 = 11", r"\lceil\sqrt{112}\rceil = 11"),
        ("cos \u03b8\u2081", r"\cos \theta _{1}"),
        ("n \u2264 100", r"n \le 100"),
        ("10\u207b\u2079", "10 ^{-9}"),
        ("4.85e-30", r"4.85 \times 10^{-30}"),
        ("2 + \u00bd\u221a2", r"2 + \tfrac{1}{2} \sqrt{2}"),
        ("x, y \u2208 {1, 2}", r"x , y \in \{1 , 2\}"),
        ("k", "k"),
    ],
)
def test_a_code_span_that_is_mathematics_becomes_tex(code: str, tex: str) -> None:
    assert render_case_pages.code_tex(code) == tex


@pytest.mark.parametrize(
    "code",
    [
        "T-026",
        "V4/C5",
        "n-012.md",
        "reported_lower_bound",
        "minSide 32 = 6",
        "uv run --frozen --group dev packing-validate",
        "280af3d4\u2026e6e5",
        "campaign/series/x.json",
        "D4",
        "",
    ],
)
def test_a_code_span_that_names_something_stays_code(code: str) -> None:
    assert render_case_pages.code_tex(code) is None


def test_the_prose_sets_formulas_and_keeps_names() -> None:
    body = (
        "# Title\n\nA bound `s(11) > 31/8` from [`T-018`](RESULTS.md), in `exact_form`.\n\n"
        "## Section\n\n```\ns(61) > 7\u221a3/2 + 2\u221a2 \u2212 1\n```\n\n"
        "```bash\nuv run x\n```\n"
        "<!-- footer -->\n"
    )
    shown = render_case_pages.prose_markdown(body)
    assert "$s (11) > 31 / 8$" in shown
    assert "[`T-018`](RESULTS.md)" in shown
    assert "`exact_form`" in shown
    assert "### Title" in shown
    assert "#### Section" in shown
    assert "$$\ns (61) > 7 \\sqrt{3} / 2 + 2 \\sqrt{2} - 1\n$$" in shown
    assert "```bash\nuv run x\n```" in shown
    assert "footer" not in shown


def test_a_cases_badges_are_one_mark_wherever_a_case_is_drawn(
    records: dict[str, str], frontier: str
) -> None:
    """The film's badges, optimal, exact, numerical and rigid, are the site's one mark
    for a case's properties (the owner, 2026-10-03, think-7cbx): the visual summary lists
    them with their words, and where a case is one line, a record's head and a frontier
    row, they stand after its status chip as glyphs alone, each named, from one builder
    (`result_overview.case_badges`)."""
    from devtools import result_overview  # noqa: PLC0415

    facts = result_overview.film_facts()
    assert [label for _, _, label in facts[11]["badges"]] == ["optimal", "exact", "rigid"]
    badges = result_overview.case_badges(11)
    for glyph, style, label in facts[11]["badges"]:
        named = result_overview.badge_glyph(
            glyph, style, label, named=True, recent=label == "optimal"
        )
        mark = ET.fromstring(named)
        assert mark.tag == "span"
        assert mark.text == glyph
        assert mark.attrib == {
            "class": "site-atlas-badge",
            "data-style": style,
            "role": "img",
            "aria-label": label,
            "title": label,
            **({"data-recent": "true"} if label == "optimal" else {}),
        }
        assert named in badges
        # The summary's list draws the same square, its word beside it.
        listed = result_overview.badge_glyph(glyph, style, label, recent=label == "optimal")
        assert f"{listed}{label}</li>" in _record(records, 11)
    head = _record(records, 11).split("</header>", 1)[0]
    assert badges in head
    row = frontier.split('<tr id="n-11" ', 1)[1].split("</tr>", 1)[0]
    assert badges in row
    # A case with no property the film marks has no row of them.
    plain = [n for n, fact in facts.items() if not fact["badges"]]
    if plain:
        assert result_overview.case_badges(plain[0]) == ""


def test_a_records_heading_ids_are_its_own(records: dict[str, str]) -> None:
    """Each record's headings take ids counted within the record alone (`_own_ids`), so
    a heading added to one case file never renumbers another record's: the same heading
    has the same id in every record, and none carries a count of the records above."""
    seen: dict[str, set[str]] = {}
    for name, text in records.items():
        ids = re.findall(r'<h[1-6][^>]*\sid="([^"]*)"', text)
        assert len(ids) == len(set(ids)), name
        for heading, found in re.findall(r'<h[1-6][^>]*\sid="([^"]*)"[^>]*>(.*?)</h', text):
            seen.setdefault(re.sub(r"<[^>]+>", "", found).strip(), set()).add(heading)
    assert seen["The packing"] == {"the-packing"}
    assert all(len(ids) == 1 for title, ids in seen.items() if title.startswith("The ")), {
        title: ids for title, ids in seen.items() if len(ids) > 1
    }


def test_a_link_to_a_record_file_is_marked_for_the_case_popover() -> None:
    marked = render_case_pages.mark_case_links(
        '<p><a href="cases/11.html">x</a> <a href="cases/13.html#a">z</a> '
        '<a aria-label="y" href="cases/12.html" data-case="12">y</a> '
        '<a href="frontier.html">f</a></p>'
    )
    assert marked == (
        '<p><a href="cases/11.html" data-case="11">x</a> '
        '<a href="cases/13.html#a" data-case="13">z</a> '
        '<a aria-label="y" href="cases/12.html" data-case="12">y</a> '
        '<a href="frontier.html">f</a></p>'
    )


def test_the_record_page_lists_no_heading_it_does_not_show(page: str) -> None:
    """kpress lists every heading of a page in its page model; the record page's would
    be every record's, about 80 KB of headings it does not show, so its list is empty."""
    assert "kpress-page-model" not in page
    assert "kpress-diagnostics" not in page


def test_a_record_files_description_has_room(records: dict[str, str]) -> None:
    """Each record file's description is its own and keeps clear of the limit
    `head_tags` refuses past, so a rewording does not fail the render."""
    descriptions = re.findall(
        r'<meta name="description" content="([^"]*)"', "".join(records.values())
    )
    assert len(descriptions) == len(records) == len(set(descriptions))
    assert (
        max(len(html.unescape(text)) for text in descriptions)
        <= render_overview.DESCRIPTION_LIMIT
    )


def test_a_record_files_description_counts_its_squares(records: dict[str, str]) -> None:
    """One square is a unit square, and every other count is squares."""
    said = {
        n: re.findall(r'<meta name="description" content="([^"]*)"', records[f"cases/{n}.html"])
        for n in (1, 2, 11)
    }
    assert said[1][0].startswith("Packing 1 unit square:")
    assert said[2][0].startswith("Packing 2 unit squares:")
    assert said[11][0].startswith("Packing 11 unit squares:")


def test_a_footnote_in_a_case_file_is_refused() -> None:
    """kpress gathers footnotes at the foot of the one render, outside every record, so
    the render refuses one rather than lose it from its record file; the mark it looks
    for is the one kpress writes."""
    from kpress.format.model import DocumentInput, RenderOptions  # noqa: PLC0415
    from kpress.format.render import render_page  # noqa: PLC0415

    markdown = "# T\n\nA note.[^x]\n\n[^x]: The note.\n"
    document = DocumentInput(
        title="t", source_text=markdown, source_path="t.md", body_markdown=markdown
    )
    page = render_page(document, RenderOptions(asset_mode="inline", asset_policy="none")).html
    assert render_case_pages.FOOTNOTE_MARK in page
    with pytest.raises(SystemExit, match="footnote"):
        render_case_pages.refuse_footnotes(page)
    render_case_pages.refuse_footnotes("<p>No note.</p>")


def test_each_record_steps_to_its_neighbours_with_the_sites_arrows(
    records: dict[str, str], numbers: list[int]
) -> None:
    """A record's steps flank its count on the title's line (the owner, 2026-10-23): the
    count, the record's heading, then the nav of its steps, the site's drawn left arrow to
    the previous case and right arrow to the next, never the arrow characters the site's
    face lacks. Each arrow stands alone, with no count of its own beside it; its
    accessible name and its tooltip name the case it loads."""
    left, right = overview_sections.arrow_icon("left"), overview_sections.arrow_icon("right")
    for n in (numbers[0], 11, numbers[-1]):
        record = _record(records, n)
        assert record.count('class="site-case-steps"') == 1
        line = record[record.index('<div class="site-case-title-line">') :]
        line = line[: line.index("</nav></div>")]
        steps = line[line.index('<nav class="site-case-steps" aria-label="Cases">') :]
        assert 'class="site-case-title"' in line[: line.index("<nav")]
        assert "←" not in steps
        assert "→" not in steps
        assert "kpress-math" not in steps
        for neighbor, direction, arrow, word in (
            (n - 1, "prev", left, "Previous"),
            (n + 1, "next", right, "Next"),
        ):
            match = re.search(rf'<a\b([^>]*rel="{direction}"[^>]*)>(.*?)</a>', steps, re.DOTALL)
            expected = numbers[0] <= neighbor <= numbers[-1]
            assert (match is not None) == expected
            if match is not None:
                assert match[2] == arrow
                assert f'data-case-step="{neighbor}"' in match[1]
                assert f'aria-label="{word} case, n = {neighbor}"' in match[1]
                assert f'title="n = {neighbor}"' in match[1]
        assert "data-case-index" not in steps
        assert "All cases" not in steps


def test_case_eleven_reserves_and_locally_serves_its_original_figure(
    records: dict[str, str],
) -> None:
    """The complete case needs no remote image and reserves the source SVG's size."""
    path = "atlas/trump11-overview.svg"
    source = render_case_pages.CASE_IMAGE_FILES[path]
    figure = ET.parse(source).getroot()
    record = _record(records, 11)
    image = re.search(r"<img\b[^>]*trump11-overview\.svg[^>]*>", record)
    assert image is not None
    assert f'src="../{path}"' in image[0]
    for dimension in ("width", "height"):
        assert f'{dimension}="{figure.attrib[dimension]}"' in image[0]
    assert "raw.githubusercontent.com" not in image[0]
    assert path in render_overview.support_file_paths()
    assert render_overview.support_files()[path] == source.read_bytes()
