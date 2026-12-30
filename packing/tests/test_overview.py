"""The overview page: every register entry shown, every count read from the record."""

from __future__ import annotations

import dataclasses
import html
import html.parser
import json
import math
import re
import struct
import textwrap
from collections import Counter
from collections.abc import Callable
from datetime import date
from decimal import Decimal
from html.parser import HTMLParser
from pathlib import Path
from typing import cast
from urllib.parse import urlsplit

import pytest

from devtools import (
    check_results,
    news_highlights,
    overview_data,
    overview_sections,
    render_case_pages,
    render_changelog,
    render_contributors,
    render_overview,
    render_recent_results,
    result_overview,
    result_status,
    site_assets,
    site_math,
    site_tallies,
    site_topics,
    site_urls,
)
from devtools.check_results import scope_values
from devtools.github_references import parse_github_reference
from devtools.profile_links import link_prose
from devtools.render_n11_lower_bounds_explainer import COMPOSITE_ASSETS
from devtools.render_n11_lower_bounds_explainer import MARKDOWN as EXPLAINER_ARTICLE
from devtools.render_n11_lower_bounds_explainer import PUBLICATION_STYLE as EXPLAINER_STYLE
from devtools.render_n11_lower_bounds_explainer import TEMPLATE as EXPLAINER_SHELL
from devtools.repo_links import (
    DEFAULT_BRANCH,
    REPO_URL,
    hash_pinned_links,
    repo_url,
)
from devtools.result_credit import OTHERS, source_lineage
from sqpack.yamlio import safe_load
from tests import site_renders

ID = re.compile(r'\sid="([^"]+)"')
#: A results-table row: its id, whose result it is, and its confirmation rung's level.
ROW = re.compile(
    r'<tr id="(t-\d{3})" data-source="(ours|others)" data-v="\d" data-c="(\d)"[^>]*>'
)


class _Tags(HTMLParser):
    """Read element roles, destinations and icon attributes independently of formatting."""

    def __init__(self, markup: str) -> None:
        super().__init__()
        self.tags: list[tuple[str, dict[str, str | None]]] = []
        self.feed(markup)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.tags.append((tag, dict(attrs)))


@pytest.fixture(scope="module")
def page() -> str:
    return site_renders.html("index.html")


@pytest.fixture(scope="module")
def atlas_page() -> str:
    return site_renders.html("atlas.html")


@pytest.fixture(scope="module")
def about() -> str:
    return site_renders.html("about.html")


@pytest.fixture(scope="module")
def tutorials() -> str:
    return site_renders.html("tutorials.html")


@pytest.fixture(scope="module")
def downloads() -> str:
    return site_renders.html("posters.html")


@pytest.fixture(scope="module")
def documentation() -> str:
    return site_renders.html("documentation.html")


@pytest.fixture(scope="module")
def report() -> str:
    return site_renders.html("report.html")


@pytest.fixture(scope="module")
def resources() -> str:
    return site_renders.html("resources.html")


@pytest.fixture(scope="module")
def results() -> str:
    return site_renders.html(render_overview.RESULTS_PAGE)


@pytest.fixture(scope="module")
def verification() -> str:
    return site_renders.html("verification.html")


@pytest.fixture(scope="module")
def recent_results() -> str:
    return next(
        page.html
        for page in render_overview.forwarder_pages()
        if page.name == "recent-results.html"
    )


@pytest.fixture(scope="module")
def result_bodies() -> dict[str, str]:
    """Render complete result bodies during setup, before per-test monkeypatches.

    Each preview still renders afresh; its complete context comes from the same
    shared overview. Rendering all bodies in call time took 12.92 s on run 37785086481.
    """
    return site_renders.result_bodies()


@pytest.fixture(scope="module")
def register() -> list[dict]:
    return safe_load(overview_data.RESULTS.read_text(encoding="utf-8"))["results"]


@pytest.fixture(scope="module")
def case_pages() -> dict[str, str]:
    """Every case record by served name, from the one render the test process shares
    (`tests.site_renders.case_records`). The 324 records take about fifteen seconds to
    render, so they are rendered here, during setup, as the pages are: a check that reads
    them carries no render in its own call time, which the pull-request surface caps."""
    return site_renders.case_records()


@pytest.fixture(scope="module")
def rendered() -> Callable[[str], str]:
    """Any site page by name, from the one render of each the test process shares
    (`tests.site_renders`). Every page is rendered here, during setup, the case record
    page among them, so no check carries a render in its own call time."""
    site_renders.pages()
    return site_renders.html


@pytest.fixture(scope="module")
def served() -> Callable[[str], str]:
    """Any site page by name as a reader's browser assembles it, with every shared asset
    it links put back in it (`tests.site_renders.served`): for a check of what a page
    carries, its programs' and stylesheets' text among it, rather than of how it names
    them. Every page is assembled here, during setup, as `rendered` renders them."""
    assembled = {name: site_renders.served(name) for name in render_overview.PAGES}
    return assembled.__getitem__


@pytest.fixture(scope="module")
def contributor_documents() -> dict[str, str]:
    """Render the contributor directory and every profile before per-test patches."""
    return {page.name: page.html for page in render_contributors.contributor_pages()}


def _asset_tag(path: Path, name: str = "index.html") -> str:
    """The element by which the page `name` loads `path`, a stylesheet or a page program
    of the repository's: a file of the site's shared assets named by its content
    (`site_assets`), so a page holding the element loads this text and no other."""
    assets = site_assets.shared().assets
    if path.suffix == ".css":
        return site_assets.stylesheet_tag(assets.stylesheet_file(path), name)
    return site_assets.script_tag(assets.script_file(path), name)


def test_every_register_entry_is_one_row(results: str, register: list[dict]) -> None:
    rows = ROW.findall(results)
    assert sorted(row_id for row_id, _, _ in rows) == sorted(r["id"].lower() for r in register)
    declared = {r["id"].lower(): r for r in register}
    for row_id, source, confirmation in rows:
        record = declared[row_id]
        assert source == ("others" if record.get("attribution") else "ours"), row_id
        assert f"C{confirmation}" == record["confirmation"], row_id


def test_counts_are_the_declared_rungs(register: list[dict]) -> None:
    stats = overview_data.stats(overview_data.load())
    ours = [r for r in register if not r.get("attribution")]
    others = [r for r in register if r.get("attribution")]
    assert (stats.total, stats.ours, stats.others) == (len(register), len(ours), len(others))
    assert stats.verification == Counter(r["verification"] for r in register)
    assert stats.confirmation_ours == Counter(r["confirmation"] for r in ours)
    assert stats.confirmation_others == Counter(r["confirmation"] for r in others)
    assert stats.cases_1_100_proved + stats.cases_1_100_open == 100


@pytest.fixture
def shared_html(request: pytest.FixtureRequest) -> str:
    """Resolve the shared page during setup, before its independent fresh render.

    Resolving it in the assertion rendered a cold overview twice in call time
    (12.49 s on run 37777128452, 9.19 s on run 37877186650). The fresh render remains
    uncached.
    """
    return cast(str, request.getfixturevalue(request.param))


@pytest.mark.parametrize(
    ("render", "shared_html"),
    [(render_overview.overview_page, "page"), (render_overview.results_page, "results")],
    ids=["overview", "results"],
    indirect=["shared_html"],
)
def test_the_render_is_deterministic(
    render: Callable[[], render_overview.Page], shared_html: str
) -> None:
    """A fresh render of each page is the shared one, byte for byte, which is what lets
    every other check read the shared render. One page per node: the two fresh renders
    together held one node past the per-test ceiling (12.25 s on run 37372707772)."""
    assert render().html == shared_html


def test_the_results_table_has_its_own_page_and_the_overview_points_to_it(
    page: str, results: str, served: Callable[[str], str]
) -> None:
    """The table is on `results.html`, marked current in the bar, with its sorting
    and filters; the overview keeps no row of it, only a pointer under the recent table."""
    assert render_overview.RESULTS_PAGE == "results.html"
    assert "results.html" in render_overview.SITE_PAGES
    # The old index address forwards to the canonical table without losing selectors.
    assert "all-results.html" not in render_overview.SITE_PAGES
    assert dict(render_overview.MOVED_PAGES)["all-results.html"] == "results.html"
    assert any(
        tag == "a"
        and attributes.get("href") == "results.html"
        and attributes.get("aria-current") == "page"
        for tag, attributes in _Tags(results).tags
    )
    assert "data-site-table" in results
    assert results.count(_asset_tag(render_overview.TABLE_SCRIPT)) == 1
    table = render_overview.TABLE_SCRIPT.read_text(encoding="utf-8")
    assert table in served(render_overview.RESULTS_PAGE)
    assert '<h1 id="every-result">' in results
    assert not ROW.findall(page)
    assert 'id="every-result"' not in page
    recent = page.split('id="recent-results"', 1)[1].split('<h2 id="report-your-results"', 1)[0]
    # The actions lead to the ratings account and complete table.
    attributes = overview_sections.all_results_link_attributes(site_renders.overview())
    assert (
        '<p class="site-action-row site-more">'
        f'<a class="site-action" href="results.html#all-results" {attributes}>'
        f"Results Table{overview_sections.arrow_icon('right')}</a></p>"
    ) in recent


def test_every_link_to_a_result_goes_to_its_row(
    page: str, results: str, verification: str, case_pages: dict[str, str]
) -> None:
    """The overview's recent table and replay table, and the case records, link a
    result at its row on the results page, never at a fragment of their own page."""
    rows = {row_id for row_id, _, _ in ROW.findall(results)}
    linked = re.findall(r'href="results\.html#([^"]+)"', page)
    assert linked
    # The archive action and Recently Added's introduction lead to the archive, the only
    # non-row destination on results.html.
    assert set(linked) - rows == {"all-results"}
    assert 'id="verification-ladders"' in verification
    assert 'class="site-ladders"' not in results
    assert not re.search(r'href="#t-\d+"', page)
    for record in case_pages.values():
        assert set(re.findall(r'href="\.\./results\.html#([^"]+)"', record)) <= rows | {
            "all-results"
        }
        assert 'href="index.html#t-' not in record
        assert 'href="../index.html#t-' not in record


def test_every_moved_fragment_is_one_the_forwarder_sends_on(
    page: str, results: str, verification: str
) -> None:
    """`forward.js` sends `#every-result` and a row's id from the overview to the results
    page (`tests/node/overview_forward` runs it): every row id is of the form it
    recognises, the section's lands on the page's title, and no id the overview keeps is."""
    forward = render_overview.FORWARD_SCRIPT.read_text(encoding="utf-8")
    for sent in (
        'id === "every-result"',
        'id === "verification-ladders"',
        'id === "verification-at-a-glance"',
        "/^t-\\d+$/.test(id)",
    ):
        assert sent in forward, sent
    assert f'"{render_overview.RESULTS_PAGE}"' in forward
    # Every other fragment goes to the explainer where it is served now, not through the
    # forwarder at its old address.
    assert f'"{overview_sections.LOWER_BOUNDS_PAPER}"' in forward
    assert '"explainer.html"' not in forward
    moved = re.compile(r"every-result|verification-ladders|verification-at-a-glance|t-\d+")
    assert all(moved.fullmatch(row_id) for row_id, _, _ in ROW.findall(results))
    assert 'id="every-result"' in results
    navigation = render_overview.NAVIGATION_SCRIPT.read_text(encoding="utf-8")
    for landing in ("verification-ladders", "verification-at-a-glance"):
        assert f'id="{landing}"' in verification, landing
        assert f'id="{landing}" href="verification.html#{landing}"' in results
        assert f'["#{landing}", "verification.html#{landing}"]' in navigation
    assert not [i for i in ID.findall(page) if moved.fullmatch(i)]


def test_the_page_fetches_only_the_shared_assets(page: str) -> None:
    """The page fetches what it is drawn with from the site's shared assets and nowhere
    else, and every file it names is one the build writes beside it. The same page with
    one program or one stylesheet named from anywhere else is refused."""
    render_overview.assert_fetches_only_assets("index.html", page)
    assert site_assets.shared().assets.referenced([page])
    for shared, elsewhere in (
        ('<script src="assets/js/', '<script src="js/'),
        ('<link rel="stylesheet" href="assets/css/', '<link rel="stylesheet" href="css/'),
        (
            '<link data-site-font-preload href="assets/fonts/',
            '<link data-site-font-preload href="https://example.com/fonts/',
        ),
    ):
        moved = page.replace(shared, elsewhere, 1)
        assert moved != page, shared
        with pytest.raises(SystemExit):
            render_overview.assert_fetches_only_assets("index.html", moved)


def test_the_bar_leads_with_the_full_and_compact_names(page: str) -> None:
    """One home link carries both responsive labels with a stable accessible name."""
    link = page.split('<a class="site-name"', 1)[1].split("</a>", 1)[0]
    assert '<span class="site-name-text site-name-full">The Squares Project</span>' in link
    assert '<span class="site-name-text site-name-short">Squares</span>' in link
    assert 'aria-label="The Squares Project home"' in link
    assert "<svg" not in link


def test_the_site_icons_have_stable_same_origin_addresses(page: str) -> None:
    icon = render_overview.favicon_html()
    assert page.count(icon) == 1
    assert 'type="image/svg+xml" href="favicon.svg"' in icon
    assert 'sizes="48x48" href="favicon-48.png"' in icon
    assert 'rel="apple-touch-icon"' in icon
    assert 'href="../favicon.svg"' in render_overview.favicon_html(root="../")
    assert "data:image/svg+xml," in render_overview.favicon_html(inline=True)
    render_overview.assert_fetches_only_assets("index.html", icon)


def test_the_hero_draws_case_53_and_keeps_its_ordinary_record_link() -> None:
    """The hero draws its case's default picture in its canonical pose (regularization
    policy, section 13), as a Regularized tile does."""
    from devtools.render_frontier_page import default_svg  # noqa: PLC0415

    hero = overview_sections.hero()
    assert overview_sections.HERO_CASE == 53
    assert overview_sections.HERO_CASES == (53,)
    assert re.findall(r'data-case="(\d+)"', hero) == ["53"]
    for n in overview_sections.HERO_CASES:
        assert f'href="cases/{n}.html" data-case="{n}"' in hero
        assert default_svg(n, units=1000) in hero
    assert hero.count("<svg ") == 1
    assert hero.count("<figcaption>") == 1
    assert "Best known packing for 53 identical squares</figcaption>" in hero


def test_the_hero_is_turned_by_its_cases_recorded_pose(monkeypatch: pytest.MonkeyPatch) -> None:
    """The hero applies the pose the flip regularization record states for its case
    (`flip_regularization.poses`), set here rather than read, since the record leaves the
    hero's case in its source's pose, and never draws the house drawing as published
    beside it."""
    from devtools import flip_regularization  # noqa: PLC0415
    from devtools.flip_regularization import Pose  # noqa: PLC0415
    from devtools.render_frontier_page import packing_svg  # noqa: PLC0415

    turned = Pose(rotate=90, flip=True)
    poses = dict.fromkeys(range(1, 325), turned)
    monkeypatch.setattr(flip_regularization, "poses", poses.copy)
    hero = overview_sections.hero()
    n = overview_sections.HERO_CASE
    assert packing_svg(n, units=1000, pose=turned) in hero
    assert packing_svg(n, units=1000) not in hero


def test_the_homepage_keeps_the_original_packing_graphic_above_its_intro(page: str) -> None:
    figure = re.search(r'<figure class="site-hero-figure[^"]*">(.*?)</figure>', page, re.DOTALL)
    assert figure is not None
    hero = figure[1]
    assert re.findall(r'data-case="(\d+)"', hero) == ["53"]
    assert hero.count("<svg ") == 1
    assert "Best known packing for 53 identical squares</figcaption>" in hero
    assert page.index('class="site-hero-figure') < page.index('id="the-problem"')
    assert page.count("data-case-popover") == 1


def _media_cards(page: str, section_id: str) -> list[tuple[str, str]]:
    """Direct poster cards under one Visuals or PDFs heading: destination and body."""
    section = page.split(f'id="{section_id}"', 1)[1]
    frame = section.split('class="site-cards-frame', 1)[1].split("</div></div>", 1)[0]
    return re.findall(
        r'<a class="site-card site-card-link" href="([^"]+)"(.*?)</a>', frame, re.DOTALL
    )


@pytest.fixture(scope="module")
def papers() -> str:
    return site_renders.html("papers.html")


def test_the_full_atlas_keeps_its_tiles_without_media_cards(atlas_page: str) -> None:
    """The complete Atlas is the packing grid; PDFs belong to Papers and the homepage."""
    atlas = atlas_page.split('id="the-atlas-of-square-packings"', 1)[1]
    assert "data-atlas-grid" in atlas
    assert 'class="site-cards-frame' not in atlas
    assert 'class="site-card ' not in atlas
    assert 'class="site-wide site-atlas-note"' not in atlas
    assert "PDFs and Videos" not in atlas_page
    assert 'id="kpress-page-model"' not in atlas_page


def test_pdf_and_video_sources_remain_reachable_in_their_separate_groups(
    page: str, downloads: str
) -> None:
    pdfs = downloads.split('id="pdfs"', 1)[1]
    assert "On the posters, each star marks" not in pdfs
    assert "Each poster is also an SVG" in pdfs
    for source in ("known-best-1-100.svg", "known-best-1-324.svg", "README.md"):
        assert source in pdfs, source
    video = page.split('id="video"', 1)[1].split("<h2", 1)[0]
    assert 'href="visualize.html">Videos' in video
    assert "A shorter film" not in page
    assert "Both films are on" not in page
    assert 'id="pdfs-and-videos"' in page
    assert "PDFs and Videos" not in page
    assert "PDFs and Videos" not in downloads


def test_the_homepage_sections_run_in_the_requested_order(page: str, atlas_page: str) -> None:
    landings = [
        "the-problem",
        "the-atlas-of-square-packings",
        # Recently Added moved to the Changelog page on 26 October 2026. Since 3 November
        # 2026 the log's newest days have a section of their own under News, each with
        # its own button (the owner: "each with its own section and button to go to the
        # dedicated page").
        "news",
        "changelog",
        "recent-results",
        "papers",
        "profiles",
        "report-your-results",
        "visuals",
        "more-resources",
        "squares-project-documentation",
    ]
    positions = [page.index(f'id="{identifier}"') for identifier in landings]
    assert positions == sorted(positions)
    # The owner dropped "View" from these action labels on 2026-10-23.
    assert 'href="atlas.html">Visual Atlas' in page
    assert 'href="news.html" data-news-carry>All News' in page
    assert 'href="changelog.html">Changelog' in page
    assert page.count('id="changelog"') == 1
    assert 'id="recently-added"' not in page
    assert 'href="papers.html">All Papers' in page
    assert ">View " not in page
    assert '<a class="site-action" href="results.html#all-results" data-all-results' in page
    assert 'aria-controls="homepage-atlas-cells"' in page
    assert len(re.findall(r'data-atlas-n="\d+"', page)) == 324
    assert len(re.findall(r'data-atlas-n="\d+"', atlas_page)) == 324
    # Both atlases show every case; the expander that showed the rest went on 2026-10-22.
    for markup in (page, atlas_page):
        assert "data-atlas-toggle" not in markup
        assert "data-atlas-rest" not in markup
    # The News box carries the newest three of each level for its filter
    # (`news_highlights.carried`) and shows three.
    news = page.split('id="news"', 1)[1].split('<h2 id="changelog"', 1)[0]
    carried = len(news_highlights.carried(render_changelog.load()))
    assert len(re.findall(r"<h3\b.*?</h3>", news, re.DOTALL)) == carried
    shown = news.split("<section ")[1:]
    assert sum(not card.startswith("hidden ") for card in shown) == news_highlights.LIMIT


def test_papers_groups_every_reading_and_the_resources_keep_detail_reachable(
    page: str, about: str, papers: str, tutorials: str, resources: str
) -> None:
    # Learn runs to the profiles; the report section's group-chat link is external.
    section = page.split('id="papers"', 1)[1].split('id="report-your-results"', 1)[0]
    assert 'id="learn-more"' in section
    selected = {href: card_text(body) for href, _, body in _page_cards(section)}
    complete = {href: card_text(body) for href, _, body in _page_cards(tutorials + papers)}
    assert len(selected) == 3
    assert selected.items() <= complete.items()
    assert 'target="_blank"' not in section
    for legacy_anchor in ("pdfs", "video", "pdfs-and-videos"):
        assert f'id="{legacy_anchor}"' in page
    assert len(_media_cards(page, "visuals")) == 1
    summary = page.split('id="more-resources"', 1)[1].split("</article>", 1)[0]
    assert 'id="other-square-packing-projects"' in summary
    assert 'href="resources.html">All Resources' in summary
    assert 'class="site-card' not in summary
    for url in overview_sections.project_urls():
        assert f'href="{html.escape(url, quote=True)}"' in resources
        assert f'href="{html.escape(url, quote=True)}"' not in summary
        assert f'href="{html.escape(url, quote=True)}"' not in about
    assert 'href="resources.html"' in about


def test_home_links_the_project_and_documentation_retains_the_complete_directory(
    page: str, documentation: str
) -> None:
    from devtools.paper_structure import parse  # noqa: PLC0415

    home_section = page.split('id="squares-project-documentation"', 1)[1].split(
        'id="more-resources"', 1
    )[0]
    about_section = documentation.split('id="squares-project-documentation"', 1)[1]
    assert 'href="about.html">About the Squares Project' in home_section
    assert "pop-doc-" not in home_section
    assert any(
        link.attrs.get("href") == REPO_URL and "Squares Project" in link.text()
        for link in parse(about_section).find_all("a")
    )
    for name in render_overview.DOCUMENT_PAGES:
        assert f'href="{name}"' in about_section


def test_the_posters_open_their_pdfs_from_the_homepage_and_papers(
    page: str, downloads: str
) -> None:
    """Each poster is a card headed by its picture that is itself the link to its PDF,
    typed as PDF and never marked for download, so the browser opens it in place."""
    for destination, section_id, specs in (
        (page, "visuals", overview_sections.PDF_CARD_SPECS[1:]),
        (downloads, "pdfs", overview_sections.PDF_CARD_SPECS),
    ):
        cards = dict(_media_cards(destination, section_id))
        assert list(cards) == [href for href, *_ in specs]
        for href, hero, *_ in specs:
            body = cards[href]
            assert body.startswith(' type="application/pdf"'), href
            image = re.search(
                r'<span class="site-card-hero"><img src="assets/([^" ]+)" alt=""', body
            )
            assert image is not None, href
            source = next(path for path in COMPOSITE_ASSETS if path.name == hero)
            assert (
                site_assets.shared().assets.referenced([body])[image[1]] == source.read_bytes()
            )
        for body in cards.values():
            assert re.search(r"\bdownload\b", body.partition(">")[0]) is None


def test_atlas_download_cards_and_paper_assets_match_the_canonical_pdf_names() -> None:
    from sqpack.known_best import composite_pdf_name  # noqa: PLC0415

    names = [composite_pdf_name(f"known-best-1-{last}") for last in (100, 324)]
    assert [card[0] for card in overview_sections.ATLAS_CARDS[:2]] == names
    assert [asset.name for asset in COMPOSITE_ASSETS if asset.suffix == ".pdf"] == names
    assert "44 by 51" not in overview_sections.ATLAS_CARDS[1][-1]
    assert "triangle" in overview_sections.ATLAS_CARDS[1][-1]


def test_every_lazy_homepage_media_card_reserves_its_source_image_dimensions(
    page: str,
) -> None:
    """A delayed thumbnail fetch cannot change its intrinsic aspect ratio."""
    cards = dict(_media_cards(page, "visuals"))
    for href, hero, *_ in overview_sections.PDF_CARD_SPECS[1:]:
        source = next(path for path in COMPOSITE_ASSETS if path.name == hero)
        width, height = struct.unpack(">II", source.read_bytes()[16:24])
        image = re.search(r'<img\b[^>]*\ssrc="assets/(images/[^" ]+)"[^>]*>', cards[href])
        assert image is not None
        assert (
            site_assets.shared().assets.referenced([cards[href]])[image[1]]
            == source.read_bytes()
        )
        assert f'width="{width}"' in image[0]
        assert f'height="{height}"' in image[0]
        assert 'loading="lazy"' in image[0]


def test_home_and_learn_link_to_the_full_film_and_workbench(page: str) -> None:
    for destination in (page,):
        section = destination.split('id="visuals"', 1)[1].split("</article>", 1)[0]
        assert 'href="visualize.html">Videos' in section
        assert 'href="workbench/">Open Workbench' in section
        assert "<video" not in section
        assert _asset_tag(render_overview.FILM_SCRIPT) not in destination
    assert len(_media_cards(page, "visuals")) == 1
    assert 'href="posters.html">All Posters' in page


def _page_cards(page: str) -> list[tuple[str, str, str]]:
    """Reading cards, including Explanations' separate Tutorial and Papers sections."""
    if '<h1 id="papers"' in page or '<h1 id="tutorial"' in page:
        frame = page
    else:
        frame = page.split('<div class="site-cards-frame', 1)[1].split("</div></div>", 1)[0]
    cards = re.findall(
        r'<a class="site-card site-card-link" href="([^"]+)"([^>]*)>(.*?)</a>', frame, re.DOTALL
    )
    assert frame.count("site-card-label") == len(cards), "a page card that is not a link"
    return cards


def _page_card_parts(page: str, href: str) -> tuple[str, str]:
    """A page card's value and note, including the Papers page's first card section."""
    (body,) = [body for address, _, body in _page_cards(page) if address == href]
    heading = re.search(r"<h3[^>]*>(.*?)</h3>", body, re.DOTALL)
    value = heading.group(1) if heading else body.split('class="site-card-value">', 1)[1]
    value = value.split('<span class="site-card-note">', 1)[0]
    note = body.split('<span class="site-card-note">', 1)[1]
    return value, note


def test_each_page_card_is_a_plain_link_to_its_page(about: str, papers: str) -> None:
    """Explanations holds four standalone papers and both tutorials once each.
    Their titles and descriptions are preserved. About holds the project story, one
    profiles card and the documents; survey and workbench cards do not belong to these
    pages."""
    cards = _page_cards(papers)
    entries = overview_sections.PAPERS[:-2]
    assert [paper.href for paper in entries] == [
        "papers/n11-lower-bounds-explainer.html",
        "papers/n11-threshold-bound-review.html",
        "papers/n11-optimality-review.html",
        "papers/square-packing-methods-survey.html",
    ]
    assert [paper.label for paper in entries] == [
        "Part I",
        "Part II",
        "Part III",
        "Methods tutorial",
    ]
    assert overview_sections.OPTIMALITY is entries[2]
    note = entries[2].description
    assert note.startswith("Explains Manasseh Ahmed\u2019s proof that Trump\u2019s packing")
    assert "(T-060)" in note
    assert "formal" not in note.lower()
    assert Counter(href for href, _, _ in cards) == Counter(paper.href for paper in entries)
    assert 'id="reading-and-research"' not in about
    assert "PAGE_CARDS" not in render_overview.ABOUT_ARTICLE.read_text(encoding="utf-8")
    assert re.findall(r'<a class="site-card site-card-link" href="([^"]+)"', about) == []
    assert f'href="{overview_sections.PROFILES_DIRECTORY}"' in about
    assert 'class="site-action" href="profiles/index.html"' not in about
    for page in (about, papers):
        assert (
            re.search(
                r'<a class="site-card[^"]*" href="'
                r'(?:frontier.html|atlas.html#the-frontier-survey|workbench/)"',
                page,
            )
            is None
        )
    displayed_entries = entries
    for (href, tag, body), paper in zip(cards, displayed_entries, strict=True):
        assert href in render_overview.SITE_PAGES, href
        assert tag == f' data-go="page" data-card-size="{paper.size}"', href
        assert "popovertarget" not in tag, href
        assert 'target="_blank"' not in tag, href
        assert "<button" not in body, href
        assert f'<span class="site-card-label">{paper.label}</span>' in body, href
        value, shown = _page_card_parts(papers, href)
        assert card_text(value) == paper.title, href
        assert card_text(shown) == paper.description.replace("\u2026", r"\ldots").replace(
            " >= ", r" \ge "
        ), href
        assert f'src="{overview_sections.embed_url(href)}"' not in papers, href
    frame = papers.split('<div class="site-cards-frame', 1)[1].split("</div></div>", 1)[0]
    for popover in ("popover", "<iframe", "<button"):
        assert popover not in frame, popover


def test_a_same_tab_link_card_leads_only_to_a_page_of_the_site() -> None:
    """`link_card` opens a new tab unless told otherwise; told otherwise, it emits no
    `target`, and refuses anything but a page the site serves (`is_site_page`): an
    address off the site, which never replaces this page, and a file beside the page,
    which is not one."""
    made = overview_sections.link_card("atlas.html", "Label", "Headline", "A note.")
    assert ' target="_blank" rel="noopener noreferrer">' in made
    same = overview_sections.link_card(
        "atlas.html", "Label", "Headline", "A note.", new_tab=False
    )
    assert same.startswith(
        '<a class="site-card site-card-link" href="atlas.html" data-go="page" '
        'data-card-size="small">'
    )
    assert "target=" not in same
    assert "rel=" not in same
    assert same.split(">", 1)[1] == made.split(">", 1)[1]
    for address in (
        "https://github.com/jlevy/squares",
        "square-packings-100-2026-12-14-7477d6.pdf",
    ):
        with pytest.raises(SystemExit, match="only a page of this site"):
            overview_sections.link_card(address, "Label", "Headline", "A note.", new_tab=False)


def test_a_site_page_is_a_page_the_site_serves() -> None:
    """`is_site_page` is the one rule for which cards navigate in the same tab: every
    page the site serves (`render_overview.SITE_PAGES`), the papers under `papers/`
    among them, and a directory served by its `index.html`, as `workbench/` is, with or
    without a query or fragment. Every page card's address and every paper's is one;
    nothing else is, and not an address a paper used to have, which serves a forwarder."""
    is_site_page = overview_sections.is_site_page
    for name in render_overview.SITE_PAGES:
        assert is_site_page(name), name
    assert overview_sections.OPTIMALITY_PAPER in render_overview.SITE_PAGES
    for address in (
        "workbench/",
        overview_sections.OPTIMALITY_PAPER,
        "atlas.html?recent=true",
        overview_sections.result_url("T-060"),
        *(href for href, *_ in overview_sections.PAGES),
        *(paper.href for paper in overview_sections.PAPERS),
    ):
        assert is_site_page(address), address
    for address in (
        "",
        "#recent-results",
        "https://github.com/jlevy/squares",
        "square-packings-100-2026-12-14-7477d6.pdf",
        "nowhere.html",
        "papers/",
        "workbench",
        "cases/",
        "cases/#n-11",
        *(old for old, _ in render_overview.MOVED_PAGES),
        *(old.removesuffix("index.html") for old, _ in render_overview.MOVED_PAGES),
    ):
        assert not is_site_page(address), address


def test_every_other_direct_card_opens_in_a_new_tab(papers: str, downloads: str) -> None:
    """Reading cards navigate in the same tab; the print PDFs open in a new tab."""
    direct = re.findall(r'<a class="site-card[^"]*"[^>]*>', papers + downloads)
    same_tab = len(_page_cards(papers))
    assert same_tab == len(render_overview.PAPERS)
    assert len(direct) == same_tab + len(overview_sections.PDF_CARD_SPECS)
    for tag in direct[:same_tab]:
        assert 'target="_blank"' not in tag, tag
    for tag in direct[same_tab:]:
        assert 'target="_blank"' in tag, tag
        assert 'rel="noopener noreferrer"' in tag, tag


def test_a_card_hero_is_served_beside_the_page_never_fetched() -> None:
    hero = overview_sections.card_hero("known-best-1-100-card.png")
    assert hero.startswith('<span class="site-card-hero"><img ')
    assert 'loading="lazy"' in hero
    for name in ("known-best-1-100-card.png", "known-best-1-324.png"):
        source = next(path for path in COMPOSITE_ASSETS if path.name == name)
        markup = overview_sections.card_hero(name)
        match = re.search(r'src="assets/(images/[^" ]+)"', markup)
        assert match is not None
        assert site_assets.shared().assets.referenced([markup])[match[1]] == source.read_bytes()
        width, height = render_overview.image_dimensions(source)
        assert f'width="{width}" height="{height}"' in markup
    for address in ("https://example.org/x.png", "//example.org/x.png"):
        with pytest.raises(SystemExit):
            overview_sections.card_hero(address)
    button = overview_sections.card(
        "pop-x",
        "Label",
        "Value",
        "Note",
        href="#x",
        action="Go",
        hero="known-best-1-100-card.png",
    )
    assert button.index('class="site-card-hero"') < button.index('class="site-card-label"')


def test_the_atlas_grid_arrives_with_static_sized_drawing_images(
    atlas_page: str, served: Callable[[str], str]
) -> None:
    """All tiles exist in static HTML; each external drawing reserves its box."""
    content = _atlas_tiles(atlas_page)
    found = re.findall(r'data-atlas-n="(\d+)"', content)
    assert [int(n) for n in found] == list(range(1, 325))
    drawings = re.findall(r"<img\b[^>]*>", content)
    assert len(drawings) == len(found)
    assert all('width="400" height="400"' in drawing for drawing in drawings)
    # Reference frames reserve the same SVG box but are not packing images.
    references = re.findall(r'<svg\b[^>]*class="site-atlas-reference"[^>]*>', content)
    assert len(references) == content.count(" data-atlas-row-smaller")
    assert "<template data-atlas-" not in atlas_page
    script = render_overview.ATLAS_GRID_SCRIPT.read_text(encoding="utf-8")
    assert "IntersectionObserver" not in script
    assert "cloneNode" not in script
    assert script in served("atlas.html")


def test_both_atlases_show_every_case_with_no_expander_under_the_tiles() -> None:
    """The homepage's atlas and the Atlas page's show all 324 cases from the first
    response, with scripts or without: the tiles end the block, with no button under
    them and no box of hidden cases. The expander, "Show More" and "Show Less" with the
    cases after the first hundred hidden, went on 2026-10-22 (the owner), and no note
    has followed the tiles since 2026-10-02. The script prepares the drawings and places
    the tiles; it hides none."""
    for homepage in (False, True):
        grid = overview_sections.atlas_grid(homepage=homepage)
        assert grid.count('class="site-atlas-cell"') == 324
        block = grid.split('<div class="site-atlas-cells"', 1)[1].split('id="pop-case"', 1)[0]
        for gone in ("site-action", "<button", " hidden", "Show More", "Show Less"):
            assert gone not in block, (homepage, gone)
        assert 'class="site-atlas-note"' not in grid
    script = render_overview.ATLAS_GRID_SCRIPT.read_text(encoding="utf-8")
    for gone in (
        "data-atlas-toggle",
        "data-atlas-rest",
        "atlasFirst",
        "atlasPreviewCount",
        "atlasCount",
        "beforeArrange",
        "hidden",
    ):
        assert gone not in script, gone


def test_the_stylesheet_keeps_no_expander_rule_and_the_action_button_stays() -> None:
    """With the expander gone the stylesheet keeps no rule for its row or for a box of
    hidden cases, and no switch from a hundred cases' triangle to every case's: the
    triangle's static canvas is the widest row's, 35 tiles, and the box of tiles names
    its last row's extra gap and Global's reference side itself. The controls keep their
    space above the tiles. The site's one action button rule, shared with the popover's
    action and widened to a <button>, stays for the recent table's own button."""
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    assert (
        ".kpress :is(.site-popover a, button).site-popover-action,\n"
        ".kpress :is(a, button).site-action {"
    ) in css
    assert ".kpress button:is(.site-popover-action, .site-action) {" in css
    action_row = _rule(css, ".kpress .site-action-row")
    # A table's own space below it since 2026-10-02 (think-0o9u), so text that follows
    # a button stands as clear of it as of a table.
    assert "margin-block: var(--site-action-space) var(--site-table-space);" in action_row
    assert "text-align: center;" in action_row
    for gone in (
        ".site-atlas-toggle",
        ".site-atlas-rest",
        "--site-atlas-toggle-space",
        "--site-atlas-first-",
        "--site-atlas-last-",
        "--site-atlas-global-side: var(",
        "--site-atlas-extra: var(",
    ):
        assert gone not in css, gone
    assert re.findall(r"--site-atlas-widest: (\d+);", css) == ["35"]
    grid = css[css.index(".site-page .site-atlas-grid {") :]
    assert "--site-atlas-controls-space: 1.2rem;" in grid[: grid.index("}")]
    tiles = overview_sections.atlas_grid().split('<div class="site-atlas-cells"', 1)[1]
    style = tiles.split('style="', 1)[1].split('"', 1)[0]
    assert re.match(r"--site-atlas-extra:[01];--site-atlas-global-side:[0-9.]+;", style)


def test_the_atlas_is_rendered_as_small_triangle_under_its_view_tabs(
    atlas_page: str, served: Callable[[str], str]
) -> None:
    """The atlas_page is rendered in Small Triangle, the default, with two view tabs over
    the tiles: a tablist of buttons, Triangle selected and the one stop in the tab order,
    each controlling the box of tiles the script places. The strip and static Triangle
    are present in the first response. Both scripts are linked, the views' first: the
    grid's calls it. `test_site_atlas_views` reads the two views in a browser."""
    block = re.findall(r'<div class="site-wide site-atlas-grid" ([^>]*)>', atlas_page)
    assert block == [
        (
            'data-atlas-view="triangle" data-atlas-size="small" '
            'data-atlas-scale="row" data-atlas-drawing="regularized" data-atlas-grid'
        )
    ]
    tabs = overview_sections.atlas_view_tabs()
    assert tabs == (
        '<div class="site-tabs site-chooser-small site-atlas-views" role="tablist" '
        'aria-label="Atlas layout" '
        'data-atlas-views data-atlas-panel="atlas-cells">'
        '<button type="button" role="tab" id="atlas-view-grid" data-atlas-tab="grid" '
        'aria-selected="false" aria-controls="atlas-cells" tabindex="-1">Grid</button>'
        '<button type="button" role="tab" id="atlas-view-triangle" data-atlas-tab="triangle" '
        'aria-selected="true" aria-controls="atlas-cells">Triangle</button>'
        "</div>"
    )
    assert atlas_page.count(tabs) == 1
    assert atlas_page.count('class="site-tabs site-chooser-small site-atlas-views"') == 1
    atlas = atlas_page.split('id="the-atlas-of-square-packings"', 1)[1].split("<h2", 1)[0]
    order = [
        atlas.index(mark)
        for mark in (
            "data-atlas-views",
            '<div class="site-atlas-cells" id="atlas-cells"',
            "<noscript>",
        )
    ]
    assert order == sorted(order)
    # The triangle's key and the line under the expander are gone since 2026-10-02
    # (the owner, think-l38m), and the expander since 2026-10-22: the tiles end the
    # block, with the survey's link after them for a reader without scripts.
    assert "site-atlas-key" not in atlas
    assert 'class="site-atlas-note"' not in atlas
    assert "data-atlas-toggle" not in atlas
    fallback = atlas[atlas.index("<noscript>") :]
    assert fallback.startswith('<noscript><p><a href="frontier.html">')
    assert fallback[fallback.index("</noscript>") :].startswith("</noscript></div>")
    assert not hasattr(overview_sections, "ATLAS_TRIANGLE_KEY")
    for gone in ("Each row ends at a perfect square", "is also in the frontier survey"):
        assert gone not in _seen(atlas_page), gone
    assert [key for key, _ in overview_sections.ATLAS_VIEWS] == ["grid", "triangle"]
    view = render_overview.ATLAS_VIEW_SCRIPT.read_text(encoding="utf-8")
    grid = render_overview.ATLAS_GRID_SCRIPT.read_text(encoding="utf-8")
    view_tag = _asset_tag(render_overview.ATLAS_VIEW_SCRIPT)
    grid_tag = _asset_tag(render_overview.ATLAS_GRID_SCRIPT)
    assert atlas_page.index(view_tag) < atlas_page.index(grid_tag)
    whole = served("atlas.html")
    assert whole.index(view) < whole.index(grid)
    assert "SiteAtlasView.mount({" in grid
    assert "cells.append" not in grid
    # No tile is written twice, for a second view or a second drawing: one tile a case.
    tiles = re.findall(r'<a class="site-atlas-cell" [^>]*data-atlas-n="(\d+)"', atlas_page)
    assert [int(n) for n in tiles] == list(range(1, 325))


def test_the_atlas_marks_each_perfect_square_and_nothing_else_on_a_tile(
    atlas_page: str,
) -> None:
    """A perfect square ends its left aligned row of the triangle, and its tile says so;
    first-grid markers identify the retained grid suffixes. Where a tile stands is the
    script's to write, since it follows from the window's width."""
    grid = _atlas_tiles(atlas_page)
    squares = re.findall(
        r'data-atlas-n="(\d+)" data-atlas-side="[^"]+" data-atlas-square(?: |>)', grid
    )
    assert [int(n) for n in squares] == [k * k for k in range(1, 19)]
    assert grid.count("data-atlas-square") == 18
    first_grids = re.findall(
        r'data-atlas-n="(\d+)" data-atlas-side="[^"]+"'
        r"(?: data-atlas-square)? data-atlas-grid-from",
        grid,
    )
    assert [int(n) for n in first_grids] == [
        1,
        2,
        6,
        12,
        20,
        30,
        42,
        56,
        # 72 left the grid for a packet house on 27 December 2026 (think-307l, T-532).
        73,
        # 90 left the grid for a packet house on 15 November 2026 (think-i8y9, T-303).
        91,
        111,
        133,
        # 157 left the grid for a packet house on 11 November 2026 (think-bcfs, T-293).
        158,
        # 183 left the grid for a packet house on 19 October 2026 (think-jh4w, T-220).
        184,
        212,
        242,
        274,
        # 308 left the grid for a packet house on 11 October 2026 (think-fvz4).
        309,
    ]
    first = re.search(r'<a\b[^>]* data-atlas-n="1"[^>]* style="([^"]+)"', grid)
    assert first is not None
    positions = {
        key.strip(): float(value)
        for key, value in (
            declaration.split(":", 1)
            for declaration in first[1].split(";")
            if declaration.strip()
        )
    }
    assert positions == {
        "--r": 1,
        "--c": 0,
        "--g": 1,
        "--i": 1,
        "--o": 0,
        "--site-atlas-side": 1,
    }
    assert 'class="site-atlas-key"' not in atlas_page


def test_the_web_keeps_grid_boundaries_without_dimension_captions() -> None:
    cell = overview_sections._atlas_cell  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    tile = cell(212, "open", grid_from=212)
    assert '<span class="site-atlas-n">212</span>' in tile
    assert "site-atlas-grid-start" not in tile
    assert "15\N{MULTIPLICATION SIGN}15" not in tile
    assert 'data-atlas-n="212"' in tile
    assert " data-atlas-grid-from" in tile
    assert "first grid packing in row 15" in tile


def _regularized_index() -> dict:
    import json  # noqa: PLC0415

    from devtools import render_frontier_page  # noqa: PLC0415

    return json.loads(render_frontier_page.REGULARIZED_INDEX.read_text(encoding="utf-8"))


def _atlas_tiles(page: str) -> str:
    """The Atlas page's static tiles, every case's in its row, without the box that holds
    them: what stands between the box's opening tag and the fallback after it."""
    cells = page.split('<div class="site-atlas-cells" id="atlas-cells"', 1)[1].split(">", 1)[1]
    tiles = cells.split("<noscript>", 1)[0]
    assert tiles.endswith("</div>")
    return tiles.removesuffix("</div>")


def test_the_atlas_offers_three_sizes_under_tabs_beside_the_views(
    atlas_page: str, served: Callable[[str], str]
) -> None:
    """Beside the view tabs, in one row over the tiles, three more choose the size of
    the tiles (think-ht8t): Small, the default and the size the page is rendered at, Medium,
    and Large. The strip is the view tabs' own, a tablist of buttons controlling the
    box of tiles, and ships `hidden` as they do; the key to a tile's marks follows them
    in the same box. The House and Regularized tabs that stood there went on 2026-10-04
    (think-k8x9), with their script: the views' script mounts the sizes, and the page
    links the views' and the grid's alone."""
    assert [key for key, _ in overview_sections.ATLAS_SIZES] == [
        "small",
        "medium",
        "large",
        "xlarge",
    ]
    assert overview_sections.ATLAS_SIZE == "small"
    tabs = overview_sections.atlas_size_tabs()
    # Each tab's accessible name is its size in full with the letter it shows, so a
    # reader who says the letter names it (WCAG 2.5.3); its title is the name alone.
    assert tabs == (
        '<div class="site-tabs site-chooser-small site-atlas-sizes" role="tablist" '
        'aria-label="Atlas tile size" '
        "data-atlas-sizes>"
        '<button type="button" role="tab" id="atlas-size-small" data-atlas-size-tab="small" '
        'aria-selected="true" aria-controls="atlas-cells" aria-label="Small (S)" '
        'title="Small">S</button>'
        '<button type="button" role="tab" id="atlas-size-medium" data-atlas-size-tab="medium" '
        'aria-selected="false" aria-controls="atlas-cells" aria-label="Medium (M)" '
        'title="Medium" tabindex="-1">M</button>'
        '<button type="button" role="tab" id="atlas-size-large" data-atlas-size-tab="large" '
        'aria-selected="false" aria-controls="atlas-cells" aria-label="Large (L)" '
        'title="Large" tabindex="-1">L</button>'
        '<button type="button" role="tab" id="atlas-size-xlarge" data-atlas-size-tab="xlarge" '
        'aria-selected="false" aria-controls="atlas-cells" aria-label="Extra large (XL)" '
        'title="Extra large" tabindex="-1">XL</button>'
        "</div>"
    )
    assert "aria-description" not in tabs
    assert atlas_page.count(tabs) == 1
    # The new-result key closes the controls box.
    controls = (
        '<div class="site-atlas-controls" data-atlas-controls>'
        f"{overview_sections.atlas_view_tabs()}{tabs}{overview_sections.atlas_scale_tabs()}"
        f"{overview_sections.atlas_drawing_tabs()}"
        f"{overview_sections.atlas_legend()}"
    )
    assert atlas_page.count(controls) == 1
    following = atlas_page.split(controls, 1)[1]
    assert following.startswith('</div><div class="site-atlas-cells"')
    atlas = atlas_page.split('id="the-atlas-of-square-packings"', 1)[1].split("<h2", 1)[0]
    cells = '<div class="site-atlas-cells" id="atlas-cells"'
    assert atlas.index(controls) < atlas.index(cells)
    for gone in ("data-atlas-layers", "data-atlas-layer-tab", "atlas-layer-house", "House"):
        assert gone not in atlas, gone
    assert not hasattr(overview_sections, "ATLAS_LAYERS")
    assert not hasattr(render_overview, "ATLAS_LAYER_SCRIPT")
    assert not (render_overview.BROWSER / "atlas-layer.js").exists()
    whole = served("atlas.html")
    assert "SiteAtlasLayer" not in whole
    view = render_overview.ATLAS_VIEW_SCRIPT.read_text(encoding="utf-8")
    grid = render_overview.ATLAS_GRID_SCRIPT.read_text(encoding="utf-8")
    # The size the address names is set before any tile is placed, as the view is, and a
    # change of size is a change of layout, moved as a change of view is, from a zoom that
    # followed the scroll too. Read by pattern, not quoted as JavaScript.
    assert re.search(r'\bSIZE_PARAM = "size";', view)
    mount = view[view.index("function mount(") :]
    assert "dataset.siteAtlasSize" in mount
    assert "priorWidth" in mount
    select_size = view.split("selectSize", 1)[1].split("};", 1)[0]
    changed = select_size[select_size.index("change(") :]
    assert changed.index("unzoom(next);") < changed.index("markSize(next);")
    assert "readdress(searchForSize(location.search, next));" in select_size
    assert "history.replaceState(history.state" in view
    assert '"--site-atlas-scale"' in view
    assert '"--site-atlas-cell-min"' in view
    assert '"--site-atlas-reference-gap"' in view
    assert "cells.append" not in grid


def test_one_tile_a_case_is_drawn_from_its_regularized_view_where_it_has_one() -> None:
    """Each case whose default picture is its regularized view (regularization policy,
    section 12) has one tile, drawn from that view: the regularized rendering reduced by
    `packing_svg`, the code that reduces a house rendering, so it differs from the house
    drawing only where the view moved a square or changed a square's shade. At tile
    resolution, subpixel moves can round to the same drawing. The website shows the
    selected drawing without layer labels or badges. Every other case is drawn from its
    house rendering. Read from the generator's own markup, before the page's renderer
    normalizes it.

    All 324 tiles start in Regularized mode on their canonical drawing
    (`atlas/regularized/`, the default picture in its flip regularization, section 13)
    and carry both drawings, so Original switches every tile to its house drawing as
    published; only a view's tile adds its generator's credit. Where the pose turns the
    default picture, the Regularized title says it is turned to its canonical pose, and
    the Original credit stays the packing as published."""
    from devtools import render_frontier_page as frontier  # noqa: PLC0415
    from devtools.default_drawings import credit_line, regularized_defaults  # noqa: PLC0415

    page = overview_sections.atlas_grid()
    regularized = overview_sections.atlas_regularized()
    tiles = _atlas_tiles(page)
    tile = re.compile(
        r'(<a class="site-atlas-cell" [^>]*>)(<img [^>]*>)'
        r'(<svg\b[^>]*class="site-atlas-reference"[^>]*>.*?</svg>)?'
        r'(<span class="site-atlas-n".*?</span>)</a>'
    )
    drawn = {
        int(re.findall(r'data-atlas-n="(\d+)"', a)[0]): (a, d, reference, n)
        for a, d, reference, n in tile.findall(tiles)
    }
    assert list(drawn) == list(range(1, 325))
    titles: dict[int, tuple[str, str]] = {}
    for n, (open_tag, drawing, reference, number) in drawn.items():
        assert bool(reference) == (" data-atlas-row-smaller" in open_tag), n
        assert number == f'<span class="site-atlas-n">{n}</span>', n
        is_regularized = n in regularized
        canonical = frontier.drawing_path(n, regularized=True)
        assert f'src="{canonical}"' in drawing
        assert f'alt="Regularized packing of {n} unit squares"' in drawing
        assert 'loading="lazy"' in drawing
        assert f'data-atlas-original-src="{frontier.drawing_path(n)}"' in drawing
        assert f'data-atlas-regularized-src="{canonical}"' in drawing
        for name in ("original-side", "regularized-side", "original-credit"):
            assert f" data-atlas-{name}=" in drawing, (n, name)
        shown = re.findall(r' data-atlas-regularized-credit="([^"]*)"', drawing)[0]
        assert f' title="{shown}"' in drawing, n
        credit = html.unescape(shown)
        original = html.unescape(
            re.findall(r' data-atlas-original-credit="([^"]*)"', drawing)[0]
        )
        assert original.startswith("Packing as published, "), n
        assert "canonical pose" not in original, n
        attribution = original.removeprefix("Packing as published, ")
        turned = [] if frontier.default_pose(n).identity else ["turned to its canonical pose"]
        label = "Packing as published"
        if is_regularized:
            label = "Regularized drawing"
            if regularized_defaults()[n]["side"]["against_house"] == "same":
                label += " at the published side"
        drawn_as = ", ".join([label, *turned, attribution])
        assert credit == (f"{drawn_as}. {credit_line(n)}" if is_regularized else drawn_as), n
        titles[n] = (original, credit)
        assert "regularized" not in open_tag
        assert "site-atlas-layer-mark" not in number
        assert 'width="400" height="400"' in drawing
        assert {frontier.drawing_path(n), canonical} <= set(frontier.drawing_paths())
    # Each tile's Original credit, then its Regularized title: 11's house drawing is its
    # default picture in its source's pose, and 17's is turned by its pose.
    assert titles[11] == ("Packing as published, Walter Trump 1979, [Kingbird]",) * 2
    assert titles[17] == (
        "Packing as published, John Bidwell 1998, [Kingbird]",
        "Packing as published, turned to its canonical pose, John Bidwell 1998, [Kingbird]",
    )

    # On 28 December 2026 (Wave 6 PR 4, #1443), T-575 re-housed 304 and settled it on
    # Evan Daniel's same-side regularized view (replacing T-369's view).
    assert titles[304][1].startswith("Regularized drawing at the published side,")
    assert titles[304][1].endswith(f". {credit_line(304)}")
    assert titles[88][1].startswith("Regularized drawing at the published side,")
    assert titles[88][1].endswith(
        ". Regularized by the Squares Project with Evan Daniel's regularizer"
        " (evand/square-packing, MIT)"
    )

    identical_thumbnails: set[int] = set()
    for n in regularized:
        assert (frontier.REGULARIZED_RENDERINGS / f"n-{n:03d}.svg").read_bytes() != (
            frontier.RENDERINGS / f"n-{n:03d}.svg"
        ).read_bytes(), n
        if frontier.packing_svg(
            n, units=overview_sections.ATLAS_UNITS, root=frontier.REGULARIZED_RENDERINGS
        ) == frontier.packing_svg(n, units=overview_sections.ATLAS_UNITS):
            identical_thumbnails.add(n)
    # Since the house adoption of 11 October 2026 (think-fvz4), the houses that are
    # already display-regularized packings (T-146) and Robert Barnett's precision
    # refinement of Ryan Xu's packing at 261 (T-150) had unchanged tile-scale shades under
    # their views: 70, 103, 236, 258, 261, 263, 269, 295 and 303, where 400-unit rounding
    # hid moves visible in the full SVG. Each of those views ties its exact house on every
    # goal of the improvement rule, so since 13 October 2026 none is a default picture
    # (policy, sections 11 and 12), and every view the atlas draws changes its tile.
    assert identical_thumbnails == set()
    assert "data-atlas-layer" not in tiles


def test_overview_tiles_omit_stars_and_frontier_keeps_lower_recency(
    rendered: Callable[[str], str],
) -> None:
    """Tiles show only counts; the survey retains recent lower-proof markers."""
    from devtools import render_frontier_page as frontier  # noqa: PLC0415

    recent = {
        n: flags.any for n, flags in overview_sections.recent_contributions_by_case().items()
    }
    page = overview_sections.atlas_grid()
    tiles = _atlas_tiles(page)
    found = re.findall(
        r'<a class="site-atlas-cell" [^>]*data-atlas-n="(\d+)"[^>]*aria-label="([^"]+)"[^>]*>'
        r"<img [^>]*>(?:<svg\b.*?</svg>)?"
        r'<span class="site-atlas-n( is-new-result)?">(.*?)</span></a>',
        tiles,
    )
    assert [int(n) for n, _, _, _ in found] == list(range(1, 325))
    lower_recent = frontier.recent_lower_bounds()
    frontier_page = rendered("frontier.html")
    rows = dict(re.findall(r'<tr id="n-(\d+)"[^>]*data-recent="(true|false)"', frontier_page))
    assert sorted(int(n) for n in rows) == list(range(1, 325))
    for n, name, ink, number in found:
        starred = recent[int(n)]
        assert lower_recent[int(n)] == (rows[n] == "true"), n
        assert not lower_recent[int(n)] or starred, n
        assert number == n, n
        assert "★" not in number, n
        assert (overview_sections.NEW_RESULT in name) == starred, n
        assert not ink, n
    assert sum(recent.values()) > 0
    assert not lower_recent[1]
    assert not lower_recent[25]


def test_upper_only_recent_contributions_use_ink_without_recency_glyphs(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from devtools.result_status import RecentContributions  # noqa: PLC0415

    # Prime immutable real-case facts before patching the recency provider.
    result_overview.film_facts()
    flags = {
        n: RecentContributions(upper=False, lower=False, optimal=False) for n in range(1, 325)
    }
    flags[1] = RecentContributions(upper=True, lower=False, optimal=False)
    from devtools import result_status  # noqa: PLC0415

    monkeypatch.setattr(overview_sections, "recent_contributions_by_case", lambda: flags)
    monkeypatch.setattr(result_status, "recent_contributions_by_case", lambda: flags)
    page = overview_sections.atlas_grid()
    first = _atlas_tiles(page)
    tile = re.search(r'<a class="site-atlas-cell" [^>]*data-atlas-n="1"[^>]*>.*?</a>', first)
    assert tile is not None
    assert ', new result"' in tile.group()
    assert 'class="site-atlas-n"' in tile.group()
    assert 'class="site-atlas-n is-new-result"' not in tile.group()
    assert "★" not in page
    facts = overview_sections.atlas_film_facts()
    assert facts[0]["star"] is True
    assert sum(bool(fact["star"]) for fact in facts) == 1
    assert "★" not in result_overview.film_facts_html(facts[0])
    assert 'class="is-upper is-new-result is-exact-value"' in result_overview.film_bound(
        facts[0]
    )


def test_the_atlas_key_explains_only_angle_colors_and_contact_shades() -> None:
    """The web key shows just the two color encodings, one per centered column."""
    key = overview_sections.atlas_legend()
    assert re.findall(r'data-atlas-legend-key="([^"]+)"', key) == ["angles", "contacts"]
    columns = key.split('class="site-atlas-legend-column"')[1:]
    assert len(columns) == 2
    assert re.findall(r'data-atlas-legend-key="([^"]+)"', columns[0]) == ["angles"]
    assert re.findall(r'data-atlas-legend-key="([^"]+)"', columns[1]) == ["contacts"]
    for removed in ("optimal", "exact", "numerical", "rigid", "recent", "degree"):
        assert f'data-atlas-legend-key="{removed}"' not in key
    assert "colors indicate distinct tilt angles" in key
    assert "shade indicates number of full-side contacts" in key
    assert "★" not in key
    assert re.search(r"\(\d+/\d+\)", key) is None
    swatches = re.findall(
        r'<span class="site-atlas-swatch" data-value="(\d+)"[^>]*>([^<]*)</span>', key
    )
    assert swatches == [
        ("0", "90°"),
        ("1", "45°"),
        ("2", ""),
        ("3", ""),
        ("4", "4"),
        ("3", "3"),
        ("2", "2"),
        ("1", "1"),
        ("0", "0"),
    ]
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    assert "color: var(--site-atlas-angle-label-ink);" in _rule(
        css, ".site-atlas-swatch[data-angle-label]"
    )
    assert "--site-atlas-angle-label-ink: #000;" in css
    legend = _rule(css, ".kpress .site-atlas-grid .site-atlas-legend")
    for declaration in (
        "color: var(--site-support-color);",
        "font-size: var(--site-font-size-note);",
        "flex-basis: 100%;",
        "grid-template-columns: repeat(2, minmax(0, max-content));",
        "justify-content: center;",
        "text-align: start;",
    ):
        assert declaration in legend, declaration


def test_the_sizes_scale_a_tile_by_one_token_in_either_view() -> None:
    """Medium is a scale of 1, the atlas as it was; Small two thirds and Large half as
    wide again, set on the block by its `data-atlas-size`. Each size's scale is its own
    token, which a triangle that follows the scroll also reads. The grid's least cell is
    the scale times 6.4rem, 4.6rem on a phone; Triangle uses the same minimum and gaps,
    reserving the gaps before sharing the block's width among its columns."""
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    block = _rule(css, ".site-page .site-atlas-grid")
    scales = (("small", "0.667"), ("medium", "1"), ("large", "1.5"), ("xlarge", "2.25"))
    for size, scale in scales:
        assert f"--site-atlas-scale-{size}: {scale};" in block
        assert f"--site-atlas-scale: var(--site-atlas-scale-{size});" in _rule(
            css, f'.site-page .site-atlas-grid[data-atlas-size="{size}"]'
        )
    assert "--site-atlas-scale: var(--site-atlas-scale-small);" in block
    assert "--site-atlas-cell-min: 6.4rem;" in block
    plain = re.sub(r"/\*.*?\*/", "", css, flags=re.DOTALL)
    assert re.search(
        r"@media \(max-width: 40rem\) \{\s*"
        r"\.site-page \.site-atlas-grid \{\s*--site-atlas-cell-min: 4\.6rem;\s*"
        r"--site-atlas-reference-gap: 0\.35rem;\s*\}",
        plain,
    )
    shared = _rule(css, ".site-atlas-cells")
    for declaration in (
        "--site-atlas-tile: calc(",
        "(100cqi - (var(--site-atlas-per-line) - 1) * var(--site-atlas-reference-gap)) /",
        "gap: var(--site-atlas-row-gap) var(--site-atlas-cell-gap);",
        "--site-atlas-cell: calc(var(--site-atlas-cell-min) * var(--site-atlas-scale));",
        "grid-template-columns: repeat(var(--site-atlas-per-line), var(--site-atlas-tile));",
    ):
        assert declaration in shared, declaration
    # The size tabs are drawn as the view tabs are, and hidden until the tiles are placed.
    assert "display: none;" in _rule(
        css,
        ".site-atlas-grid .site-atlas-views[hidden],\n"
        ".site-atlas-grid .site-atlas-sizes[hidden],\n"
        ".site-atlas-grid .site-atlas-drawings[hidden],\n"
        ".site-atlas-grid .site-atlas-scales[hidden],\n"
        ".site-atlas-grid .site-atlas-legend[hidden]",
    )


def test_the_regularized_set_is_the_layer_index_and_refuses_a_stale_drawing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The cases are the ones the layer's index lists as regularized whose view is the
    default picture (`default_drawings`), never a list kept here, so a view the layer
    gains joins the atlas at the next render once it improves on its house drawing. A
    drawing the index does not ask for, or one it asks for that is missing, refuses the
    page; so does an index that labels its drawings with another word than the badge's."""
    import json  # noqa: PLC0415

    from devtools import render_frontier_page as frontier  # noqa: PLC0415

    index = _regularized_index()
    listed = tuple(entry["n"] for entry in index["entries"] if entry["status"] == "regularized")
    drawn = tuple(n for n in listed if n in frontier.drawn_regularized())
    assert overview_sections.atlas_regularized() == drawn
    assert drawn, "the atlas has no regularized view to offer"
    assert set(drawn) <= set(listed)
    drawings = tmp_path / "rendering"
    drawings.mkdir()
    for n in listed[:2]:
        (drawings / f"n-{n:03d}.svg").write_text("", encoding="utf-8")
    copy = tmp_path / "index.json"
    copy.write_text(json.dumps(index), encoding="utf-8")
    monkeypatch.setattr(frontier, "REGULARIZED_INDEX", copy)
    monkeypatch.setattr(frontier, "REGULARIZED_RENDERINGS", drawings)
    with pytest.raises(SystemExit, match=r"stale \(missing \["):
        overview_sections.atlas_regularized()
    for n in listed[2:]:
        (drawings / f"n-{n:03d}.svg").write_text("", encoding="utf-8")
    assert overview_sections.atlas_regularized() == drawn
    (drawings / "n-001.svg").write_text("", encoding="utf-8")
    with pytest.raises(SystemExit, match=r"unexpected \[1\]"):
        overview_sections.atlas_regularized()
    (drawings / "n-001.svg").unlink()
    copy.write_text(json.dumps({**index, "label": "tidied"}), encoding="utf-8")
    with pytest.raises(SystemExit, match="labels its drawings 'tidied'"):
        overview_sections.atlas_regularized()


def test_the_view_tabs_are_the_section_tabs_strip() -> None:
    """A tab that switches a view in place is drawn by the rules that draw a section's
    link tabs, each selector widened to the button: one look, in the one stylesheet
    every page carries. site.css only places the strip over the tiles, on the bar's
    line, and hides it while it is `hidden`."""
    nav = render_overview.SITE_NAV_CSS.read_text(encoding="utf-8")
    for selector in (
        'nav.site-tabs a,\n.site-tabs :is([role="tab"], button) {',
        (
            "nav.site-tabs a + a,\n"
            '.site-tabs :is([role="tab"], button) + :is([role="tab"], button) {'
        ),
        (
            "nav.site-tabs a:is(:hover, :focus-visible),\n"
            '.site-tabs :is([role="tab"], button):is(:hover, :focus-visible) {'
        ),
        (
            'nav.site-tabs a[aria-current="page"],\n'
            '.site-tabs :is([role="tab"][aria-selected="true"], button[aria-pressed="true"]) {'
        ),
    ):
        assert selector in nav, selector
    button = _rule(nav, '.site-tabs :is([role="tab"], button)')
    for declaration in (
        "background: none;",
        "border: 0;",
        "font: inherit;",
        "cursor: pointer;",
    ):
        assert declaration in button
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    placed = _rule(
        css,
        ".site-atlas-grid .site-atlas-views,\n"
        ".site-atlas-grid .site-atlas-sizes,\n"
        ".site-atlas-grid .site-atlas-drawings,\n"
        ".site-atlas-grid .site-atlas-scales",
    )
    assert "line-height: var(--site-chooser-small-leading);" in _rule(
        nav, ".site-tabs.site-chooser-small"
    )
    assert "margin: 0;" in placed
    hidden = (
        ".site-atlas-grid .site-atlas-views[hidden],\n"
        ".site-atlas-grid .site-atlas-sizes[hidden],\n"
        ".site-atlas-grid .site-atlas-drawings[hidden],\n"
        ".site-atlas-grid .site-atlas-scales[hidden],\n"
        ".site-atlas-grid .site-atlas-legend[hidden]"
    )
    assert "display: none;" in _rule(css, hidden)
    assert "font-size" not in placed
    # The chooser strips share the tile block's center and wrap on a narrow block.
    row = _rule(css, ".site-atlas-grid .site-atlas-controls")
    for declaration in (
        "display: flex;",
        "flex-wrap: wrap;",
        "justify-content: center;",
        "margin-block-end: var(--site-atlas-controls-space);",
    ):
        assert declaration in row, declaration


def test_the_atlas_first_response_holds_the_room_its_scripts_would_take(
    page: str, atlas_page: str
) -> None:
    """What the atlas's scripts used to move after a first paint is in the first response.

    The rendering gate read a layout shift of 0.392 on `atlas.html` at 390 px whenever
    Chromium painted before the atlas's scripts ran (think-pusk): a chooser that arrived
    `hidden` and was revealed by `atlas-view.js`, and a tiles' box with no height until
    `atlas-canvas.js` mounted its stage. The browser tests that hold the page at that
    first frame (`test_site_atlas_drawings`, `test_site_n1024_wiring`) need a Chromium,
    which no behavioural shard of a pull request has; this reads the same three facts
    from the markup, the stylesheet and the scripts, with no browser.
    """
    for name, markup in (("index.html", page), ("atlas.html", atlas_page)):
        strips = [
            attributes
            for tag, attributes in _Tags(markup).tags
            if tag == "div" and attributes.get("role") == "tablist"
            if " site-atlas-" in f" {attributes.get('class') or ''}"
        ]
        assert any("data-atlas-drawings" in strip for strip in strips), name
        assert len(strips) >= 4, (name, strips)
        for strip in strips:
            assert "hidden" not in strip, (name, strip)
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    plain = re.sub(r"/\*.*?\*/", "", css, flags=re.DOTALL)
    # A reader without scripting cannot use the drawings chooser, so it is not shown.
    assert re.search(
        r"@media \(scripting: none\) \{\s*"
        r"\.site-atlas-grid \.site-atlas-drawings \{\s*display: none;\s*\}\s*\}",
        plain,
    )
    # The tiles' box keeps a window of room until the canvas has drawn or has failed,
    # and each script sets the attribute that ends it.
    reserved = (
        'html[data-site-nav-enhanced="true"] .site-page '
        ".site-atlas-grid:not([data-atlas-canvas-failed]):not([data-atlas-canvas-stage]):has( "
        ".site-atlas-cells[data-atlas-pose-bundle] ) .site-atlas-cells"
    )
    assert "min-block-size: 100vh;" in _rule(css, reserved)
    browser = render_overview.ATLAS_CANVAS_SCRIPT.parent
    assert "block.dataset.atlasCanvasStage = " in (browser / "atlas-canvas.js").read_text(
        encoding="utf-8"
    )
    assert 'grid.dataset.atlasCanvasFailed = "true";' in (browser / "atlas-grid.js").read_text(
        encoding="utf-8"
    )


def test_the_triangle_is_sized_and_timed_by_tokens_the_script_reads() -> None:
    """The shared cell minimum and gap and the move's duration and easing are tokens
    of the atlas block. The script reads the scaled cell minimum and gap to say how many
    a line holds, and the two timing tokens to move the tiles; reduced motion sets the
    duration to 0ms, which is no move. A tile's size is the stylesheet's, from the block's
    width and the tiles a line holds, and nothing in the sheet transitions or animates a
    tile's place."""
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    block = _rule(css, ".site-page .site-atlas-grid")
    for declaration in (
        "--site-atlas-cell-min: 6.4rem;",
        "--site-atlas-reference-gap: 0.5rem;",
        "--site-atlas-move-duration: 360ms;",
        "--site-atlas-move-easing: cubic-bezier(0.2, 0, 0, 1);",
        "container-type: inline-size;",
    ):
        assert declaration in block, declaration
    plain = re.sub(r"/\*.*?\*/", "", css, flags=re.DOTALL)
    assert re.search(
        r"@media \(prefers-reduced-motion: reduce\) \{\s*"
        r"\.site-page \.site-atlas-grid \{\s*--site-atlas-move-duration: 0ms;\s*\}",
        plain,
    )
    assert css.count("--site-atlas-move-duration:") == 2
    # The tile's width is declared in the rule both views share, so a change of view
    # restyles no drawing; the triangle's rule reads it. The line shares the width left
    # after reserving the same gaps Grid uses.
    shared = _rule(css, ".site-atlas-cells")
    assert "--site-atlas-tile: calc(" in shared
    compact_shared = " ".join(shared.split())
    assert (
        "--site-atlas-number-size: clamp(0.65rem, calc(var(--site-atlas-tile) * 0.28), 1rem);"
        in compact_shared
    )
    assert (
        "--site-atlas-line-height: calc( var(--site-atlas-tile) * 1.04 + "
        "var(--site-atlas-number-size) * 1.15 );" in compact_shared
    )
    # Counts reserve the same track height on every physical line, with the ordinary
    # gap between segment continuations, split segments and consecutive bound rows.
    triangle = 'html[data-site-atlas-view="triangle"] .site-atlas-grid:where([data-atlas-grid])'
    row = _rule(css, f"{triangle} .site-atlas-row")
    segment = _rule(css, f"{triangle} .site-atlas-segment")
    boundary = _rule(css, f'{triangle} .site-atlas-row:where(:not([data-atlas-row="1"]))')
    assert "grid-auto-rows: var(--site-atlas-line-height);" in segment
    assert "flex-wrap: nowrap;" in row
    assert "justify-content: end;" in row
    assert "--site-atlas-segment-columns: max(1, var(--site-atlas-segment-count));" in segment
    assert "margin-block-start: var(--site-atlas-row-gap);" in boundary
    assert "--site-atlas-row-space" not in shared
    assert "data-atlas-wrapped" not in row
    assert "transform-origin: 0 0;" in _rule(css, ".kpress .site-atlas-cell")
    cells = _rule(
        css,
        'html:not([data-site-atlas-view="grid"]) '
        '.site-atlas-grid:where([data-atlas-grid]):where([data-atlas-view="triangle"]) '
        ".site-atlas-cells",
    )
    assert "--site-atlas-tile:" not in cells
    assert "display: block;" in cells
    assert "overflow-x: auto;" in cells
    assert "direction: rtl;" in cells
    assert "--site-atlas-number-leading: 1.15;" in cells
    assert ".site-atlas-row" in css
    assert ".site-atlas-segment" in css
    tile = _rule(
        css,
        'html:not([data-site-atlas-view="grid"]) '
        '.kpress .site-atlas-grid:where([data-atlas-grid]):where([data-atlas-view="triangle"]) '
        ".site-atlas-cell",
    )
    assert "var(--site-atlas-line, var(--site-atlas-initial-line)) /" in tile
    for rule in (cells, tile):
        assert re.search(r"(?:^|[;\n])\s*transition(?:-[\w-]+)?\s*:", rule) is None
        assert re.search(r"(?:^|[;\n])\s*animation(?:-[\w-]+)?\s*:", rule) is None
    script = render_overview.ATLAS_VIEW_SCRIPT.read_text(encoding="utf-8")
    for token in (
        "--site-atlas-cell-min",
        "--site-atlas-reference-gap",
        "--site-atlas-scale",
        "--site-atlas-move-duration",
        "--site-atlas-move-easing",
        "--site-atlas-per-line",
    ):
        assert f'"{token}"' in script, token
    for written in ('setProperty("--site-atlas-line",', 'setProperty("--site-atlas-column",'):
        assert written in script, written
    # The script moves with transforms and opacity alone. The sizes it sets are those of a
    # triangle that follows the scroll: its stage, the window's height, and the runway
    # the stage stays pinned for, each once, as it is laid out; no tile is ever sized.
    assert "transform: `translate(" in script
    for sized in ("style.width", "style.left", "style.top"):
        assert sized not in script
    assert script.count("style.height") == 1
    assert "cells.style.height = `${laid.stage}px`;" in script
    assert script.count("style.blockSize") == 1


def test_a_following_triangle_keeps_its_sideways_swipe_and_prints_as_seen() -> None:
    """While a triangle follows the scroll, its stage pans sideways under the script, so
    neither the stage nor the page passes a sideways swipe on to the browser, where it
    would go back a page. On paper the stage prints as the reader sees it, framed and
    zoomed, in its place rather than pinned, and the empty runway is hidden, in a print
    block after the stage's own rules, which the site's first print block could not
    outrank. Unzoomed, the triangle is several pages wide."""
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    script = render_overview.ATLAS_VIEW_SCRIPT.read_text(encoding="utf-8")
    assert 'runway.className = "site-atlas-runway";' in script
    assert 'picture.className = "site-atlas-picture";' in script
    assert "picture.style.transform = `translate(" in script
    stage = ".site-page .site-atlas-grid[data-atlas-zoom] .site-atlas-cells"
    picture = ".site-page .site-atlas-grid[data-atlas-zoom] .site-atlas-picture"
    plain = re.sub(r"/\*.*?\*/", "", css, flags=re.DOTALL)
    start = plain.index("@media print {\n  .site-atlas-runway {")
    # The stage's and the picture's own rules, each its selector alone, before the print.
    own = {
        " ".join(selector.split()): body
        for selector, body in reversed(re.findall(r"([^{}]+)\{([^{}]*)\}", plain[:start]))
    }
    assert "overscroll-behavior-x: none;" in own[stage]
    assert picture in own
    assert "overscroll-behavior-x: none;" in _rule(
        css, "html:has(.site-atlas-grid[data-atlas-zoom])"
    )
    printed = plain[start : plain.index("\n}\n", start)]
    assert "display: none;" in _rule(printed, ".site-atlas-runway")
    paper = " ".join(_rule(printed, stage).split())
    assert paper == "position: static;"
    assert picture not in printed


def test_the_row_reference_ink_is_the_lightest_mix_a_graphic_can_take() -> None:
    """The Row reference square is the muted gray mixed toward the page, as light as it can
    be while keeping a graphic's 3:1 against the page in both themes (WCAG 1.4.11): the
    lightest whole percentage of the muted gray that does, in kpress's neutral palette,
    which the site's pages name."""
    from devtools.render_n11_lower_bounds_explainer import kpress_static  # noqa: PLC0415
    from sqpack.render.color import (  # noqa: PLC0415
        _linear_to_srgb,  # pyright: ignore[reportPrivateUsage]
        _oklch_linear_rgb,  # pyright: ignore[reportPrivateUsage]
        _srgb_to_linear,  # pyright: ignore[reportPrivateUsage]
    )

    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    found = re.search(
        r"--site-atlas-reference-ink: color-mix\(in srgb, var\(--kpress-doc-muted\) (\d+)%, "
        r"var\(--kpress-doc-bg\)\);",
        _rule(css, ".site-page .site-atlas-grid"),
    )
    assert found
    share = int(found[1])
    tokens = re.sub(
        r"/\*.*?\*/",
        "",
        (kpress_static() / "css" / "style-tokens.css").read_text(encoding="utf-8"),
        flags=re.DOTALL,
    )
    themes: dict[str, dict[str, str]] = {}
    for selector, body in re.findall(r"([^{}]+)\{([^{}]*)\}", tokens):
        declared = dict(re.findall(r"--kpress-doc-(muted|bg)\s*:\s*([^;]+);", body))
        if len(declared) == 2 and "data-kpress-palette" not in selector:
            dark = 'data-kpress-resolved-theme="dark"' in selector
            themes.setdefault("dark" if dark else "light", declared)
    assert set(themes) == {"light", "dark"}

    def encoded(value: str) -> list[float]:
        match = re.fullmatch(r"oklch\(([\d.]+)%\s+([\d.]+)\s+([\d.]+)\)", value.strip())
        assert match, value
        lightness, chroma, hue = (float(part) for part in match.groups())
        linear = _oklch_linear_rgb(lightness / 100, chroma, hue)
        return [_linear_to_srgb(min(1.0, max(0.0, channel))) for channel in linear]

    def luminance(colour: list[float]) -> float:
        red, green, blue = (_srgb_to_linear(channel) for channel in colour)
        return 0.2126 * red + 0.7152 * green + 0.0722 * blue

    def contrast(theme: str, percent: int) -> float:
        muted, page = encoded(themes[theme]["muted"]), encoded(themes[theme]["bg"])
        weight = percent / 100
        ink = [weight * a + (1 - weight) * b for a, b in zip(muted, page, strict=True)]
        lighter, darker = sorted((luminance(ink), luminance(page)), reverse=True)
        return (lighter + 0.05) / (darker + 0.05)

    assert all(contrast(theme, share) >= 3 for theme in themes), share
    assert min(contrast(theme, share - 1) for theme in themes) < 3, share


def test_a_case_records_step_answers_a_hover_without_moving() -> None:
    """A record's step arrows have no wash, since each meets the edge of the drawing's
    frame, and under reduced motion the arrow keeps still; so a step hovered or focused
    takes the text's ink, eased on the hover token, and changes nothing of its outline,
    which a keyboard's focus still rings."""
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    hovered = _rule(css, ".kpress .site-case-steps > a:is(:hover, :focus-visible)")
    assert hovered.split() == ["color:", "var(--kpress-doc-text);"]
    rest = _rule(css, ".kpress .site-case-steps > a")
    assert "color: var(--kpress-doc-link);" in rest
    assert "transition: var(--site-hover-transition);" in rest
    assert "outline" not in rest


def test_a_cases_visual_summary_carries_what_the_film_shows() -> None:
    """A case's visual summary, which opens its record (`render_case_pages.
    visual_summary`), is the film's panel for the case: for n = 11, settled by T-060,
    the exact value, its star and badges and both bounds' sources with this project's
    notes; for n = 17, still open, the film's chained bound and what is open; all read
    from the atlas figure and `bound-citations.json` (`atlas_film_facts`)."""
    facts = result_overview.film_facts()
    assert sorted(facts) == list(range(1, 325))
    eleven = facts[11]
    assert eleven["exact"] is True
    assert (eleven["lower"], eleven["upper"]) == (None, "3.877084")
    assert eleven["star"] is True
    assert [label for _, _, label in eleven["badges"]] == ["optimal", "exact", "rigid"]
    assert eleven["open"] == []
    assert eleven["record"] == "n-011"
    assert eleven["cite"]["lower"] == {
        "text": "Ahmed after Levy, Overbeck 2026, GitHub",
        "corrects": None,
        "note": "(confirmed T-060)",
    }
    assert eleven["cite"]["upper"] == {
        "text": "Trump 1979, Squares in Squares",
        "corrects": None,
        "note": "(confirmed T-011)",
    }
    seventeen = facts[17]
    assert seventeen["exact"] is True
    assert (seventeen["lower"], seventeen["upper"]) == (None, "4.675530")
    assert seventeen["open"] == []
    assert seventeen["cite"]["lower"]["note"] == "(confirmed T-417)"
    # A floor that stands in for Nagamochi 2005's withdrawn bound names the work it corrects.
    # n = 155 was this test's case until 2026-12-15, when T-403 (#1246) superseded T-180 on
    # every remaining open count below 325; exact optimal k^2 - 2 cases such as n = 34
    # (chelokot's T-086 replacing Nagamochi 2005) permanently retain the correction tag.
    assert facts[34]["cite"]["lower"]["corrects"] == "corrects Nagamochi 2005"
    assert facts[34]["cite"]["upper"] is None
    # The summary draws it between the reference and the note, as the frontier does.
    summary = result_overview.film_facts_html(facts[34])
    tag = '<span class="site-corrects">corrects Nagamochi 2005</span>'
    assert summary.count(tag) == 1
    assert "site-corrects" not in result_overview.film_facts_html(eleven)
    assert facts[1] == {**facts[1], "exact": True, "upper": "1", "lower": None, "open": []}


def test_the_atlas_grid_opens_each_case_in_the_case_popover(atlas_page: str) -> None:
    """A cell opens the page's one case popover, which fetches the case's record file
    and shows its record as its own page does (think-t21m). The atlas popover the
    script filled from a JSON of the film's facts, until 2026-10-03, is gone with its
    JSON; its button is the case popover's, to the record's own address."""
    assert atlas_page.count('id="pop-case" popover') == 1
    assert 'id="pop-atlas"' not in atlas_page
    assert "data-atlas-facts" not in atlas_page
    popover = render_case_pages.case_popover()
    rendered = _Tags(atlas_page).tags
    shell = [attrs for tag, attrs in rendered if tag == "div" and attrs.get("id") == "pop-case"]
    assert len(shell) == 1
    assert shell[0]["role"] == "dialog"
    assert shell[0]["aria-label"] == "Case record"
    actions_in_page = [
        attrs for tag, attrs in rendered if tag == "a" and "data-case-open" in attrs
    ]
    assert len(actions_in_page) == 1
    assert actions_in_page[0]["href"] == "atlas.html"
    actions = re.findall(
        r'<a class="site-popover-action" data-go="page" (data-case-[a-z]+) '
        r'href="([^"]+)">([^<]*)</a>',
        popover,
    )
    assert actions == [
        ("data-case-open", "atlas.html", "Open the Case Record"),
        ("data-case-frontier", "frontier.html", "Finite Frontier row"),
        ("data-case-atlas", "atlas.html", "Atlas diagram"),
    ]
    assert "All cases" not in popover
    script = render_overview.ATLAS_GRID_SCRIPT.read_text(encoding="utf-8")
    assert "data-atlas-popover" not in script
    assert "data-atlas-facts" not in script
    # Nor in the page as it is served, its stylesheets and programs with it.
    assert "site-atlas-tip" not in site_renders.served("atlas.html")


def test_the_document_is_kpress_viewport_with_its_contents_behaviours(
    page: str, served: Callable[[str], str]
) -> None:
    """A site page scrolls the document, so the document is the element kpress watches:
    with `<main>` marked instead, the contents rail's scroll-spy observed a pane that
    never scrolls. kpress's contents-rail and history modules ride on every page, since
    without them nothing marks the section in view: one shared file, which the page
    links."""
    assert page.count("<html data-kpress-viewport ") == 1
    assert '<main class="kpress-page-main kpress-viewport">' in page
    behaviors = site_assets.script_tag(render_overview.kpress_client_asset(), "index.html")
    assert page.count(behaviors) == 1
    whole = served("index.html")
    for module in render_overview.KPRESS_CLIENT_MODULES:
        assert f"/* kpress: js/{module} */" in whole, module


def test_the_big_tables_have_no_outer_border(
    page: str, results: str, rendered: Callable[[str], str]
) -> None:
    """The site's tables, the homepage preview, the All Results table and the frontier
    table, have no frame (the owner, 2026-10-02, `think-wadm`): KPress draws a border
    round every `.kpress-table`, and the site's rule takes it off every `.site-table`,
    keeping the rule under the header and the light rule under each row."""
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    assert ".kpress .site-table {\n  border: 0;\n}" in css
    rows = css[css.index(".kpress .site-table tbody tr {") :]
    assert "border-block-end: 1px solid var(--kpress-doc-border);" in rows[: rows.index("}")]
    for name, html_page in (
        ("index.html", page),
        ("results.html", results),
        ("frontier.html", rendered("frontier.html")),
    ):
        tables = re.findall(r'<table class="([^"]*)"', html_page)
        assert tables, name
        assert all("site-table" in classes.split() for classes in tables), (name, tables)


def test_overview_profiles_preview_and_about_context_link_are_distinct(
    about: str, page: str
) -> None:
    section = page.split('id="profiles"', 1)[1].split('id="report-your-results"', 1)[0]
    assert 'class="site-action" href="profiles/index.html"' in section
    assert "We track contributors and the authors cited" in section
    assert not re.search(r"profiles/(?!index\.html)[a-z0-9-]+\.html", section)
    assert re.search(r'<h[1-6][^>]*id="profiles"', about) is None
    links = [
        attrs
        for tag, attrs in _Tags(about).tags
        if tag == "a" and attrs.get("id") == "profiles"
    ]
    assert len(links) == 1
    assert links[0].get("href") == "profiles/index.html"
    assert "site-action" not in (links[0].get("class") or "").split()
    assert "We track contributors and the authors cited" not in about


def test_every_card_grid_sits_in_a_frame_it_can_measure(
    documentation: str, papers: str
) -> None:
    """Each About/Papers card grid is directly inside its measurable frame."""
    pages = documentation + papers
    grids = re.findall(r'(<div class="[^"]*">|</div>)<div class="site-cards[" ]', pages)
    every = re.findall(r'<div class="site-cards[" ]', pages)
    assert len(grids) == len(every), "a card grid outside a frame"
    assert all(before == '<div class="site-cards-frame site-wide">' for before in grids)
    assert "site-cards-dimensions" not in pages, "the rating ladders are no card grid"


def test_the_page_cards_keep_the_series_together_at_one_column_width(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The seven page cards stand in three lines: the Frontier page alone at the top, then
    the three parts of the n = 11 series in reading order, one card per paper, then the
    methods tutorial, first-principles tutorial and workbench (the series plan,
    2026-10-05; one, two and two while the
    site had two papers, the owner, 2026-10-02, `think-ns3d`). A section set in lines of
    its own (`SECTION_CARD_LINES`) is one frame holding a grid per line, a gap apart,
    each marked with its longest line's count, which the stylesheet caps a line of its
    size at, so the lines share one column width and each centres in it. Lines that do
    not count the section's cards are refused."""
    assert overview_sections.SECTION_CARD_LINES == {"pages": (1, 3, 3)}
    assert len(overview_sections.PAGES) == 7
    frame = overview_sections.page_cards().split('<div class="site-cards-frame site-wide">', 1)[
        1
    ]
    rows = re.findall(r'<div class="site-cards" data-cards-most="3">(.*?)</div>', frame)
    assert [
        re.findall(r'class="site-card site-card-link" href="([^"]+)"', row) for row in rows
    ] == [
        ["frontier.html"],
        [
            "papers/n11-lower-bounds-explainer.html",
            "papers/n11-threshold-bound-review.html",
            "papers/n11-optimality-review.html",
        ],
        ["papers/square-packing-methods-survey.html", "tutorial.html", "workbench/"],
    ]
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    gap = css[css.index(".site-cards + .site-cards {") :]
    assert "margin-block-start: var(--site-card-gap);" in gap[: gap.index("}")]
    screen = _screen_card_rules()
    for section, lines in overview_sections.SECTION_CARD_LINES.items():
        most, size = max(lines), overview_sections.SECTION_CARD_SIZES[section]
        rule = screen[screen.index(f'.site-cards[data-cards-most="{most}"] > .site-card {{') :]
        assert (
            "--site-cards-line: "
            f"min(var(--site-cards-{size}), {most}, var(--site-cards-count));"
            in rule[: rule.index("}")]
        ), section
    monkeypatch.setitem(overview_sections.SECTION_CARD_LINES, "pages", (2, 2))
    with pytest.raises(SystemExit, match="pages: 7 cards in lines of"):
        overview_sections.page_cards()


#: A container query naming how many cards of one size its frame fits to a line from a
#: given width.
_CARDS_TO_A_LINE = re.compile(
    r"@container \(width >= ([\d.]+)rem\) \{\s*\.site-cards \{\s*"
    r"--site-cards-(small|medium|large): (\d+);\s*\}\s*\}"
)
#: Each card size's minimum column, in rem, and the most to a line the stylesheet steps
#: to: `paper-design.md`, Cards.
#: Each size's minimum column in rem and the most cards it sets to a line: four at most for
#: every size (the owner, 2026-10-05).
CARD_COLUMNS = {"small": (12, 4), "medium": (16, 4), "large": (18, 4)}


def _screen_card_rules() -> str:
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    screen = css[css.index("@media screen {\n  .site-cards {") :]
    return screen[: screen.index("\n}\n")]


def test_every_card_line_centres_on_its_line() -> None:
    """On screen the cards are one wrapping row that centres every line it does not fill,
    four cards on a wide screen and the last line of a long section alike, and a medium
    card keeps the width of a column of the grid the frame fits: n 16rem columns and
    n - 1 1rem gaps. Print keeps that grid, filled from the left."""
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    base = css[css.index(".site-cards {") :]
    base = base[: base.index("}")]
    assert "--site-card-gap: 1rem;" in base
    assert "grid-template-columns: repeat(auto-fill, minmax(16rem, 1fr));" in base
    screen = _screen_card_rules()
    row = screen[: screen.index("}")]
    for declaration in ("display: flex;", "flex-wrap: wrap;", "justify-content: center;"):
        assert declaration in row
    card = screen[screen.index(".site-cards > .site-card {") :]
    card = card[: card.index("}")]
    assert "--site-cards-line: min(var(--site-cards-medium), var(--site-cards-count));" in card
    assert "calc((var(--site-cards-line) - 1) * var(--site-card-gap));" in card
    assert "flex: 0 0 calc((100% - var(--site-cards-gaps)) / var(--site-cards-line));" in card
    assert "min-inline-size: 0;" in card
    cards = css[css.index("/* ---------- Cards") : css.index(".kpress .site-card {")]
    assert "nth-child(2 of .site-card)" in cards
    assert "--site-cards-count" in cards


def test_each_card_size_is_a_column_of_its_own_grid() -> None:
    """A card of each size is as wide as a column of the grid of that size's columns the
    frame fits: n columns of minimum m rem and n - 1 1rem gaps need (m + 1)n - 1 rem, so
    each size's count steps at exactly those widths, and a card that names no size is
    medium."""
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    steps: dict[str, list[tuple[float, int]]] = {size: [] for size in CARD_COLUMNS}
    for width, size, count in _CARDS_TO_A_LINE.findall(css):
        steps[size].append((float(width), int(count)))
    assert tuple(steps) == overview_sections.CARD_SIZES
    for size, (minimum, most) in CARD_COLUMNS.items():
        assert [count for _, count in steps[size]] == list(range(2, most + 1)), size
        assert all(width == (minimum + 1) * count - 1 for width, count in steps[size]), size
    base = css[css.index(".site-cards {") :]
    base = base[: base.index("}")]
    screen = _screen_card_rules()
    for size in CARD_COLUMNS:
        assert f"--site-cards-{size}: 1;" in base
        if size != "medium":
            rule = screen[
                screen.index(f'.site-cards > .site-card[data-card-size="{size}"] {{') :
            ]
            assert (
                f"--site-cards-line: min(var(--site-cards-{size}), var(--site-cards-count));"
                in rule[: rule.index("}")]
            )
    assert '[data-card-size="medium"]' not in css


class _CardContents(HTMLParser):
    """Read sized cards' headline, note and address across independent child links."""

    def __init__(self) -> None:
        super().__init__()
        self.cards: list[tuple[str, str]] = []
        self.stack: list[str] = []
        self.size: str | None = None
        self.card_depth = 0
        self.capture_depth = 0
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        classes = set((attributes.get("class") or "").split())
        if tag not in {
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
            "param",
            "source",
            "track",
            "wbr",
        }:
            self.stack.append(tag)
        if "site-card" in classes:
            assert self.size is None, "cards do not nest"
            self.size = attributes["data-card-size"]
            self.card_depth = len(self.stack)
            self.parts = []
        if (
            self.size is not None
            and not self.capture_depth
            and (
                tag == "h3"
                or classes.intersection({"site-card-value", "site-card-note", "site-card-url"})
            )
        ):
            self.capture_depth = len(self.stack)
        if self.capture_depth:
            token = self.get_starttag_text()
            assert token is not None
            self.parts.append(token)

    def handle_endtag(self, tag: str) -> None:
        if not self.stack or self.stack[-1] != tag:
            return
        depth = len(self.stack)
        if self.capture_depth:
            self.parts.append(f"</{tag}>")
            if depth == self.capture_depth:
                self.capture_depth = 0
                self.parts.append(" ")
        if self.size is not None and depth == self.card_depth:
            self.cards.append((self.size, "".join(self.parts)))
            self.size = None
        self.stack.pop()

    def handle_data(self, data: str) -> None:
        if self.capture_depth:
            self.parts.append(html.escape(data))


def _card_sections(
    resources: str, documentation: str, papers: str, tutorials: str, downloads: str
) -> dict[str, list[tuple[str, str]]]:
    """Resources projects, About documents, and Learn reading/media cards."""
    about_frames = documentation.split('<div class="site-cards-frame')[1:]
    paper_frames = (tutorials + papers + downloads).split('<div class="site-cards-frame')[1:]
    assert len(about_frames) == 1
    assert len(paper_frames) == 3
    projects = resources.split('id="resources"', 1)[1]
    frames = [*paper_frames, projects, *about_frames]
    names = ("tutorial", "papers", "atlas", "projects", "documents")
    assert len(frames) == len(names)
    sections = {}
    for name, frame in zip(names, frames, strict=True):
        reader = _CardContents()
        reader.feed(frame)
        reader.close()
        sections[name] = reader.cards
    return sections


def test_every_card_names_one_of_three_sizes(
    resources: str, documentation: str, papers: str, tutorials: str, downloads: str
) -> None:
    """Every card says its size in `data-card-size`, small, medium or large, and a
    section's cards are all the size the section declares, so its lines are one grid."""
    assert overview_sections.CARD_SIZES == ("small", "medium", "large")
    sections = _card_sections(resources, documentation, papers, tutorials, downloads)
    projects = resources.split('id="resources"', 1)[1]
    assert sum(len(cards) for cards in sections.values()) == len(
        re.findall(
            r'<(?:button|a|div)\b[^>]*class="site-card[ "]',
            documentation + papers + tutorials + downloads + projects,
        )
    ), "a card with no size"
    assert [len(cards) for cards in sections.values()] == [
        2,
        len(overview_sections.PAPERS) - 2,
        len(overview_sections.PDF_CARD_SPECS),
        len(overview_sections.project_urls()),
        len(overview_sections.DOCUMENTS),
    ]
    declared_sizes = {
        "tutorial": "large",
        "papers": "large",
        **overview_sections.SECTION_CARD_SIZES,
    }
    for name, cards in sections.items():
        declared = declared_sizes[name]
        assert {size for size, _ in cards} == {declared}, name
    assert overview_sections.SECTION_CARD_SIZES == {
        "pages": "medium",
        "atlas": "medium",
        "projects": "medium",
        "profiles": "medium",
        "documents": "small",
    }


def test_no_card_leaves_its_math_as_plain_text(
    resources: str, documentation: str, papers: str, tutorials: str, downloads: str
) -> None:
    """A card's headline and note are prose whose mathematical runs are set as math
    (`n = 21`, a bound on `s(11)`), so on a card, which is sans, they are sans math
    rather than upright words: nothing `overview_data.MATH` would match is left outside
    a formula on any card."""
    cards = [
        text
        for section in _card_sections(
            resources, documentation, papers, tutorials, downloads
        ).values()
        for _, text in section
    ]
    assert len(cards) > len(overview_sections.OTHER_PROJECTS)
    typeset = 0
    for text in cards:
        left = overview_data.MATH.findall(overview_sections.words(text))
        assert not left, (left, overview_sections.reading_text(text))
        typeset += overview_sections.formulas(text)
    assert typeset >= 9


def test_each_sections_size_is_what_its_typical_card_asks_for(
    resources: str, documentation: str, papers: str, tutorials: str, downloads: str
) -> None:
    """A section's declared size follows its median card's text length. For an even
    count the median is the mean of the two middle lengths; a changed description
    crossing a size threshold requires the section's size to be declared again.
    The prominent Tutorial section deliberately retains the papers' large reading
    cards even though both introductory descriptions are brief."""
    declared_sizes = {
        "tutorial": "large",
        "papers": "large",
        **overview_sections.SECTION_CARD_SIZES,
    }
    for name, cards in _card_sections(
        resources, documentation, papers, tutorials, downloads
    ).items():
        if name == "tutorial":
            assert len(cards) == 2
            assert {size for size, _ in cards} == {"large"}
            assert [href for href, _, _ in _page_cards(tutorials)] == [
                "tutorial.html",
                "tutorial-advanced.html",
            ]
            continue
        lengths = sorted(len(overview_sections.reading_text(text)) for _, text in cards)
        middle = len(lengths) // 2
        typical = (
            lengths[middle]
            if len(lengths) % 2
            else (lengths[middle - 1] + lengths[middle]) // 2
        )
        assert overview_sections.size_for_length(typical) == declared_sizes[name], (
            name,
            lengths,
        )


def test_a_card_without_a_declared_size_takes_its_texts() -> None:
    """The default size counts a card's headline and note as they read, a formula once,
    and is small under 80 characters, large from 160 and medium between; a declared size
    wins, and a size that is not one of the three is refused."""
    assert (overview_sections.CARD_SMALL_BELOW, overview_sections.CARD_LARGE_FROM) == (80, 160)
    formula = overview_data.math_html("n = 11")
    assert overview_sections.reading_text(f"Earlier {formula} lower  bounds") == (
        "Earlier n=11 lower bounds"
    )
    assert [overview_sections.size_for_length(n) for n in (0, 79, 80, 159, 160, 400)] == [
        "small",
        "small",
        "medium",
        "medium",
        "large",
        "large",
    ]
    assert overview_sections.card_size("x" * 30, "y" * 49) == "small"
    assert overview_sections.card_size("x" * 30, "y" * 50) == "medium"
    assert overview_sections.card_size("x" * 30, "y" * 130) == "large"

    def built(note: str, size: str | None = None) -> str:
        made = overview_sections.card(
            "pop-x",
            "Label",
            "Headline",
            note,
            href="#recent-results",
            action="Go",
            size=cast("overview_sections.CardSize | None", size),
        )
        return made.split(">", 1)[0]

    assert built("A short note.").endswith('data-card-size="small"')
    assert built("y" * 200).endswith('data-card-size="large"')
    assert built("y" * 200, size="small").endswith('data-card-size="small"')
    link = overview_sections.link_card("atlas.html", "Label", "Headline", "A short note.")
    assert ' data-card-size="small" ' in link.split(">", 1)[0]
    with pytest.raises(SystemExit, match="not a card size"):
        built("A short note.", size="huge")


#: A cell of the rating-ladder diagram: the ladder it belongs to, then, where it holds a
#: rung, the chip's title, scale, level and label, and the description. Nothing follows
#: the description, so a cell with a tally in it is no match.
_LADDER_CELL_RE = re.compile(
    r'<div class="site-ladders-cell(?P<empty> site-ladders-empty)?" role="cell" '
    r'data-ladder="(?P<ladder>[SVC])">'
    r'(?:<div class="site-ladders-rung">'
    r'(?:<span class="site-chip site-rung-fill" title="(?P<title>[^"]*)" '
    r'data-rung="(?P<scale>[VC])" data-level="(?P<level>\d)">(?P<label>[VC]\d)</span>'
    r'|<span class="site-significance" data-level="(?P<s_level>\d)" role="img" '
    r'aria-label="Significance S(?P=s_level) of 5" title="(?P<s_title>[^"]*)">'
    r'<span aria-hidden="true">(?P<s_label>S\d)</span>'
    r'<span class="site-significance-bars" aria-hidden="true">'
    r"(?P<bars>(?:<i></i>)*)</span></span>)"
    r'<span class="site-ladders-meaning">(?P<meaning>[^<]*)</span></div>)?</div>'
)


class _LADDER_CELL:  # noqa: N801
    """The ladder diagram's cells, a chip's (V and C) and a significance mark's (S) read
    alike: `ladder`, `label`, `scale`, `level`, `title` and `meaning`, and for a mark
    five segments, filled up to the level."""

    @staticmethod
    def finditer(text: str) -> list[dict[str, str | None]]:
        cells = []
        for match in _LADDER_CELL_RE.finditer(text):
            cell = match.groupdict()
            if cell["s_label"]:
                bars = cell["bars"] or ""
                assert bars == overview_sections.SIGNIFICANCE_BAR * 5, cell
                cell |= {
                    "label": cell["s_label"],
                    "scale": "S",
                    "level": cell["s_level"],
                    "title": cell["s_title"],
                }
            cells.append(cell)
        return cells


def _seen(page: str) -> str:
    """A page's text as a reader sees it: without its inlined styles and programs, its
    comments, and its tags."""
    bare = re.sub(r"<(script|style)\b.*?</\1>", "", page, flags=re.DOTALL)
    bare = re.sub(r"<!--.*?-->", "", bare, flags=re.DOTALL)
    return re.sub(r"<[^>]+>", "", bare)


def _ladders(verification: str) -> str:
    """The Verification Ladders section's diagram on its guide page, the one block
    between the section's lead and the prose under it."""
    section = verification.split('id="verification-ladders"', 1)[1].split("<h2", 1)[0]
    assert section.count('class="site-ladders"') == 1
    return section.split('<div class="site-ladders-frame site-wide">', 1)[1].split("<p", 1)[0]


def test_a_table_of_results_uses_the_ladder_documentation_without_a_bottom_legend(
    page: str, results: str, verification: str
) -> None:
    """The archive links its separate ladder guide without a second table legend."""
    assert not hasattr(overview_sections, "rung_key")
    assert not hasattr(overview_sections, "rung_legend")
    assert "site-rung-legend" not in page
    assert "site-rung-legend" not in results
    assert 'id="verification-ladders"' in verification
    assert 'href="verification.html">Verification' in results
    assert 'class="site-ladders"' not in results
    assert results.index('<div class="site-table-tools') < results.index(
        '<table class="kpress-table site-table site-results"'
    )
    assert "site-ladders-key" not in page


def test_the_ladders_are_on_the_verification_page_and_the_archive_points_to_them(
    page: str, results: str, verification: str
) -> None:
    """The guide retains all ratings/evidence prose and old section anchors; the
    archive links it after the table without repeating the diagram."""
    heading = (
        '<h2 id="verification-ladders" class="site-navigation-heading">Verification Ladders'
        '<a id="verification-at-a-glance"></a></h2>'
    )
    assert verification.count(heading) == 1
    assert "Verification at a Glance" not in verification
    assert 'href="#verification-at-a-glance"' not in verification
    assert results.index('<div class="site-table-tools') < results.index(
        'class="site-action" href="verification.html">Verification'
    )
    section = verification.split(heading, 1)[1].split("<h2", 1)[0]
    lead = _rendered_text(section.split('<div class="site-ladders-frame', 1)[0])
    assert lead.startswith("Each result has an identifier, a claim, and three ratings")
    assert "S, its significance" in lead
    assert "V, the strongest verification its original evidence supports" in lead
    assert "C, what this repository has confirmed independently" in lead
    assert "under its review policy" in lead
    assert 'href="epistemics.html#results-by-others"' in section
    evidence = verification.split(
        '<h2 id="evidence-and-exactness" class="site-navigation-heading">', 1
    )[1].split("<h2", 1)[0]
    after = _rendered_text(evidence.split("</h2>", 1)[1])
    assert after.startswith("The ladders grade a result. Its evidence carries")
    assert "Finite precision is not enough where squares touch exactly." in after
    assert "T-004 and T-008 check Bentz" in after
    assert verification.count("Each result has an identifier, a claim, and three ratings") == 1
    # The overview keeps the destination without repeating the ratings diagram.
    for gone in (
        'id="verification-ladders"',
        'id="verification-at-a-glance"',
        '<span class="site-ladders-question">',
        '<a class="site-ladders-name"',
    ):
        assert gone not in page, gone
    assert 'class="site-ladders"' not in page
    assert _seen(page).count("Verification Ladders") == 0
    assert 'href="results.html#all-results"' in page
    assert 'id="all-results"' in results
    assert results.index('id="all-results"') < results.index('<div class="site-table-tools')
    for scale, _, _, question in overview_sections.DIMENSIONS:
        assert question in verification, scale


def test_the_frontier_survey_and_atlas_are_distinct_destinations(
    about: str, papers: str, atlas_page: str, rendered: Callable[[str], str]
) -> None:
    """Atlas opens the complete visual collection; Frontier owns the bounds table."""
    frontier = rendered("frontier.html")
    assert "<title>Visual Atlas · The Squares Project</title>" in atlas_page
    assert "data-atlas-grid" in atlas_page
    assert 'id="frontier-table"' not in atlas_page
    assert 'href="frontier.html"' in atlas_page
    assert 'id="packings"' in atlas_page
    assert 'id="the-frontier-survey"' in frontier
    assert 'id="the-survey"' in frontier
    assert 'id="best-known-results"' in frontier
    assert 'id="frontier-table"' in frontier
    assert "data-atlas-grid" not in frontier
    assert "frontier.html" in render_overview.PAGES
    for page in (about, papers):
        assert 'href="atlas.html#the-frontier-survey"' not in page
        assert not re.search(r'<a class="site-card[^>]*href="frontier.html"', page)


def test_the_frontier_page_explains_only_the_bounds_table(
    rendered: Callable[[str], str],
) -> None:
    """The standalone guide defines columns and verification without the removed history."""
    from devtools.render_frontier_page import frontier_cases  # noqa: PLC0415

    page = rendered("frontier.html")
    prose = page.split("</h1>", 1)[1].split('<div class="site-table-tools', 1)[0]
    text = _rendered_text(prose)
    cases = frontier_cases()
    proved = sum(case["status"] == "proved" for case in cases)
    opened = sum(case["status"] == "open" for case in cases)
    assert (
        f"up to {len(cases)}. Of these, {proved} have a proved optimum and {opened} are open"
        in text
    )
    for explanation in (
        "published values",
        "external certificates must be replayed in full",
        "assumptions discharged",
        "Finite-precision numerical checks do not count",
        "verified upper bound minus the verified lower bound",
        "cut rather than rounded",
        "Records opens the case file",
        "click a column heading to sort",
    ):
        assert explanation in text, explanation
    assert "Recent sorts recent verified bounds first" in text
    for removed in ("Audited sources.", "Seventeen squares.", "four recorded defects"):
        assert removed not in text
    assert not re.search(r"<p><strong>", prose)


def test_verification_ladders_is_one_ladder_diagram_significance_first(
    verification: str,
) -> None:
    """The section is one diagram, not three cards: a column a dimension in the order
    Significance, Verification, Confirmation, each headed by its name and question with
    no caps label, and a row a level, the highest first, so the rungs line up. It is a
    grid with table roles, never a `<table>`, which kpress would wrap and restyle and
    `overview/table.js` would look for."""
    assert [scale for scale, *_ in overview_sections.DIMENSIONS] == ["S", "V", "C"]
    diagram = _ladders(verification)
    for foreign in ("<table", "site-table", "site-card", "popovertarget"):
        assert foreign not in diagram, foreign
    assert "pop-dimension-" not in verification
    assert diagram.startswith(
        '<div class="site-ladders" role="table" aria-label="Verification ladders by level: '
        'significance, verification, confirmation">'
    )
    heads = re.findall(
        r'<div class="site-ladders-head" role="columnheader" data-ladder="([SVC])">'
        r'<a class="site-ladders-name" href="([^"]+)">([^<]+)</a> '
        r'<span class="site-ladders-question">([^<]+)</span></div>',
        diagram,
    )
    assert heads == [
        (scale, f"epistemics.html#{section}", name, html.escape(question, quote=True))
        for scale, name, section, question in overview_sections.DIMENSIONS
    ]
    rows = diagram.split('<div class="site-ladders-row" role="row"')[1:]
    assert len(rows) == diagram.count('role="row"')
    assert rows[0].count('role="columnheader"') == 1 + len(heads)
    levels = [re.match(r' data-level="(\d)">', row) for row in rows[1:]]
    assert [int(level.group(1)) for level in levels if level] == [5, 4, 3, 2, 1, 0]
    for level, row in zip(range(5, -1, -1), rows[1:], strict=True):
        assert f'<span class="site-ladders-level" role="rowheader">Level {level}</span>' in row
        cells = list(_LADDER_CELL.finditer(row))
        assert row.count('role="cell"') == len(cells) == len(heads), level
        assert [cell["ladder"] for cell in cells] == ["S", "V", "C"], level
        held = [cell["label"] for cell in cells if cell["label"]]
        # Significance has no level 0, so its cell there is empty and holds its place.
        assert held == ([f"{scale}{level}" for scale in "SVC"] if level else ["V0", "C0"])
        assert [bool(cell["empty"]) for cell in cells] == [not cell["label"] for cell in cells]


def test_the_ladder_diagram_says_what_the_rubric_says(verification: str) -> None:
    """Every rung of `epistemics.md` is a cell: its chip, titled with the rubric's own
    meaning, and its description, which is that meaning unless the rung has a short
    form."""
    levels = overview_sections.rubric_levels()
    assert [len(levels[scale]) for scale in "VCS"] == [6, 6, 5]
    meanings = {
        f"{scale}{level}": meaning
        for scale, rungs in levels.items()
        for level, meaning in rungs
    }
    assert overview_sections.rung_meanings() == meanings
    short = overview_sections.rung_short_meanings()
    assert set(short) == set(meanings)
    # A description differs from the rubric's meaning only where a short form is written:
    # the `Short` column of the V and C tables, or `RUNG_SHORT_MEANINGS` for S.
    written = {
        **overview_sections.rubric_short_forms(),
        **overview_sections.RUNG_SHORT_MEANINGS,
    }
    assert {label for label in short if short[label] != meanings[label]} == {
        label for label, form in written.items() if form != meanings[label]
    }
    cells = {
        cell["label"]: cell
        for cell in _LADDER_CELL.finditer(_ladders(verification))
        if cell["label"]
    }
    assert set(cells) == set(meanings)
    for label, cell in cells.items():
        assert (cell["ladder"], cell["scale"], cell["level"]) == (label[0], label[0], label[1])
        assert html.unescape(cell["title"] or "") == meanings[label], label
        assert html.unescape(cell["meaning"] or "") == short[label], label


def test_every_rung_has_a_description_that_fits_two_lines(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A cell's description is a box of exactly two lines, so every rung's text wraps to
    at most two lines of the narrowest cell, `SHORT_MEANING_LINE` characters each, and
    none is cut with an ellipsis. One that does not fit stops the build and asks for a
    short form, as does a short form for a rung the rubric does not have.
    `test_site_ladders` measures the same lines in a browser."""
    short = overview_sections.rung_short_meanings()
    for label, text in short.items():
        lines = textwrap.wrap(text, overview_sections.SHORT_MEANING_LINE)
        assert 1 <= len(lines) <= 2, (label, lines)
        assert not re.search(r"…|\.\.\.", text), label
    long_form = "A reusable technique, bound family, or resolved disputed value"
    assert overview_sections.rung_meanings()["S4"] == long_form
    try:
        monkeypatch.setattr(overview_sections, "RUNG_SHORT_MEANINGS", {})
        overview_sections.rung_short_meanings.cache_clear()
        with pytest.raises(SystemExit, match=r"S4's description.*does not fit two lines"):
            overview_sections.rung_short_meanings()
        monkeypatch.setattr(overview_sections, "RUNG_SHORT_MEANINGS", {"S0": "No such rung"})
        overview_sections.rung_short_meanings.cache_clear()
        with pytest.raises(SystemExit, match=r"names no rung of epistemics\.md: S0"):
            overview_sections.rung_short_meanings()
    finally:
        monkeypatch.undo()
        overview_sections.rung_short_meanings.cache_clear()
    assert overview_sections.rung_short_meanings() == short


def test_every_v_and_c_rung_has_a_short_form_in_the_rubric() -> None:
    """The V and C rungs' two-line descriptions are the `Short` column of their tables in
    `epistemics.md`, one place beside the full meaning the chip's title keeps: every rung
    has one, each at most 60 characters, and the diagram prints exactly those."""
    forms = overview_sections.rubric_short_forms()
    meanings = overview_sections.rung_meanings()
    assert set(forms) == {label for label in meanings if label[0] in "VC"}
    for label, form in forms.items():
        assert form, label
        assert len(form) <= 60, (label, form)
        assert "|" not in form
        assert "`" not in form
    assert forms["V3"] == "Checkable; review record pending"
    assert forms["C5"] == "Formal, replayed here, open, two experts"
    short = overview_sections.rung_short_meanings()
    assert all(short[label] == form for label, form in forms.items())


def test_the_diagram_carries_no_tally_and_keeps_the_rungs_no_result_stands_at(
    verification: str, register: list[dict]
) -> None:
    """The diagram says what each rung means and counts nothing: a cell is a chip and a
    description, with no "7 results" and no "no result yet", and the helpers that counted
    are gone. A rung is a cell whether or not a result stands at it, so V5 and C5, which
    the 2026-09-30 ladder reserves for formal, expert-reviewed work and no result has
    reached, are drawn like the rest."""
    diagram = _ladders(verification)
    assert "site-ladders-count" not in diagram
    assert not re.search(r"\d+ results?\b|no result yet", diagram)
    for retired in ("rung_counts", "count_label"):
        assert not hasattr(overview_sections, retired), retired
    assert not any(r["verification"] == "V5" or r["confirmation"] == "C5" for r in register)
    cells = {cell["label"] for cell in _LADDER_CELL.finditer(diagram) if cell["label"]}
    assert {"V5", "C5"} <= cells
    rungs = diagram.count('<div class="site-ladders-rung">')
    assert rungs == len(cells) == len(overview_sections.rung_meanings())


def test_every_rung_chip_in_the_diagram_is_titled_with_the_rubrics_meaning(
    results: str, verification: str
) -> None:
    """The diagram's wording is `epistemics.md`'s, not a second hand-written copy: every
    `S`, `V` and `C` chip in the ladder diagram carries its rung's full meaning as its
    title, the 2026-09-30 meanings included. Table chips read the same meanings from the
    table's shared `data-site-rung-meanings` map rather than repeating `title` per row."""
    meanings = overview_sections.rung_meanings()
    titled = {
        cell["label"]: html.unescape(cell["title"] or "")
        for cell in _LADDER_CELL.finditer(_ladders(verification))
        if cell["label"]
    }
    assert set(titled) == set(meanings)
    assert titled == meanings
    assert titled["V3"].startswith("Checkable: a published or audited proof")
    assert titled["C5"].startswith("Formal confirmation: replayed here, open")
    table = results.split('id="all-results"', 1)[1]
    shared = re.search(r'data-site-rung-meanings="([^"]+)"', table)
    assert shared
    assert json.loads(html.unescape(shared.group(1))) == meanings
    chips = re.findall(r'<span class="site-chip site-rung-fill"([^>]*)>([VC]\d)</span>', table)
    assert chips
    assert any(label == "V3" for _, label in chips)
    for attributes, label in chips:
        assert f'data-rung="{label[0]}"' in attributes
        assert f'data-level="{label[1:]}"' in attributes
        assert "title=" not in attributes


def test_the_ladder_diagram_is_its_own_component_on_the_shared_tokens() -> None:
    """The diagram's rules are its own (`.site-ladders`), and its measures agree with one
    another: the description's box is two lines and is never clipped; a rung sets its
    description beside the rail only where the cell holds the widest rail, the gap and
    the least description; and three columns stand only where each still holds that
    least. It
    stands the tables' space clear of the text. Its one rule is under the column heads:
    no cell and no row carries a border, and the rows are kept apart by space alone."""
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    for retired in (".site-level", "site-cards-dimensions", "site-ladders-count"):
        assert retired not in css, retired
    rules = css.split("/* ---------- The rating ladders ----------", 1)[1]
    rules = rules.split("/* The atlas grid:", 1)[0]
    assert "margin-block: var(--site-table-space);" in rules
    boxes = re.findall(r"\.site-ladders-meaning \{([^}]*)\}", rules)
    assert "block-size: calc(2 * var(--site-ladders-line));" in boxes[0]
    assert not any("overflow" in box or "clamp" in box for box in boxes)
    assert not re.search(r"text-overflow|line-clamp", rules)

    def rem(token: str) -> float:
        found = re.search(rf"--site-ladders-{token}: ([\d.]+)rem;", rules)
        assert found, token
        return float(found.group(1))

    rail, gap, least, inset = rem("rail"), rem("gap"), rem("meaning-min"), rem("inset")
    # Significance's marks take a wider rail than the chips, and every cell turns at the
    # one width, so the widest rail sets it.
    widest = max(rail, rem("significance-rail"))
    assert widest > rail
    beside = re.search(r"@container \(inline-size >= ([\d.]+)rem\)", rules)
    columns = re.search(r"@container site-ladders \(inline-size < ([\d.]+)rem\)", rules)
    assert beside, "no query sets a description beside its rail"
    assert columns, "no query stacks the ladders"
    assert float(beside.group(1)) == pytest.approx(widest + gap + least)
    assert float(columns.group(1)) / len(overview_sections.DIMENSIONS) - inset >= least

    def body(selector: str) -> str:
        found = re.search(rf"^{re.escape(selector)} \{{([^}}]*)\}}", rules, re.MULTILINE)
        assert found, selector
        return found.group(1)

    # The rail is the chip's own width, now that no count stands under the chip.
    assert "min-inline-size: var(--site-ladders-rail);" in body(".site-ladders-rung .site-chip")
    # The rail is never narrower than what stands in it, so a wider face's mark pushes the
    # description along rather than running into it.
    assert "minmax(var(--site-ladders-rail), max-content)" in rules
    bordered = re.findall(r"([^{}]+)\{[^{}]*\bborder[\w-]*:[^{}]*\}", rules)
    assert [selector.strip() for selector in bordered] == [".site-ladders-head"]
    assert "border-block-end: 1px solid var(--kpress-doc-text);" in body(".site-ladders-head")
    assert "padding-block: var(--site-ladders-row-space);" in body(".site-ladders-cell")
    # Enough to part two rungs that no rule divides, and little enough that they read
    # as one ladder (the owner, 2026-10-01: the rows were too far apart at 0.75rem).
    assert 0.3 <= rem("row-space") <= 0.5


def test_no_placeholder_or_raw_math_is_left(page: str) -> None:
    article = re.sub(r"<script.*?</script>", "", page, flags=re.DOTALL).split("<article", 1)[1]
    assert not re.search(r"\{\{[A-Z0-9_]+\}\}", page)
    assert not re.search(r"\bs\(\d+\) *[<>]=", article)
    assert not re.search(r"(?<![\w\\])\$[^$\s][^$<]*\$", article)


def test_every_record_link_is_on_main_or_a_site_page(overview: overview_data.Overview) -> None:
    for result in overview.results:
        for link in result.records:
            assert (
                link.url.startswith(f"{REPO_URL}/blob/{DEFAULT_BRANCH}/")
                or link.url in {"frontier.html", "asymptotics.html"}
                or re.fullmatch(r"cases/\d+\.html", link.url)
            ), (result.id, link)


def test_every_repository_link_on_the_page_names_main(page: str) -> None:
    """The deployed-site check refuses a repository link pinned to a commit: every one
    names `main`, the prose's `repo:` links and the "On GitHub" links alike."""
    from devtools.check_published_site import repository_links  # noqa: PLC0415

    assert not hash_pinned_links(page)
    links = repository_links(page)
    assert links
    assert {ref for _, ref, _ in links} == {DEFAULT_BRANCH}


def test_on_github_links_open_the_latest_version(documentation: str) -> None:
    """Each document card has an "On GitHub" link on `main`."""
    branch = f"{REPO_URL}/blob/{DEFAULT_BRANCH}/"
    also = re.findall(
        r'<a class="site-popover-also" href="([^"]+)"[^>]*>On GitHub</a>', documentation
    )
    assert len(also) == len(overview_sections.DOCUMENTS)
    assert all(url.startswith(branch) for url in also)


def test_the_document_cards_lead_with_readme_and_epistemics(
    documentation: str, rendered: Callable[[str], str]
) -> None:
    """The documentation section's cards are the reader documents the site renders, in
    the order of `DOCUMENT_PAGES`: README and `epistemics.md` first. The results
    register, the status table and the defect log have no card and no page; the prose
    of the overview links none of them (think-bk2e)."""
    assert re.findall(
        r'<div class="site-popover" id="pop-doc-([a-z]+)" popover', documentation
    ) == [
        "readme",
        "epistemics",
        "conventions",
        "development",
    ]
    assert re.findall(r">Expand ([A-Za-z.]+)<", documentation) == [
        "README.md",
        "epistemics.md",
        "conventions.md",
        "development.md",
    ]
    for name in ("all-results.html", "status.html", "defects.html"):
        assert f'"{name}' not in documentation, name
    for gone in ("RESULTS.md", "STATUS.md", "defects.md"):
        assert f">Expand {gone}<" not in documentation, gone
    # The survey's two case records are the site's own, not the files on GitHub; they
    # are linked from the Frontier page's prose since 2026-10-02. The files are linked
    # where a record is shown, the Records column and a result's popover, and from no
    # prose of either page.
    frontier = rendered("frontier.html")
    frontier_prose = frontier.split('id="the-frontier-survey"', 1)[1].split("</h1>", 1)[1]
    frontier_prose = frontier_prose.split('<div class="site-table-tools', 1)[0]
    overview_prose = re.sub(
        r'<div class="site-popover.*?</div>\s*</div>', "", documentation, flags=re.DOTALL
    )
    overview_prose = re.sub(r"<table.*?</table>", "", overview_prose, flags=re.DOTALL)
    for served in (overview_prose, frontier_prose):
        assert 'packing/frontier/n-007.md"' not in served
        assert 'packing/frontier/n-017.md"' not in served


#: The addresses a project card may open: a repository on GitHub, or a gist there,
#: which is a repository of its own (Kristiansen's n = 303 certificate, #755).
PROJECT_HOSTS = ("https://github.com/", "https://gist.github.com/")


def project_host_admitted(url: str) -> bool:
    """Whether a card in Other Square Packing Projects opens a place on a host the list
    admits, by its whole scheme and host, so a lookalike host is refused."""
    return url.startswith(PROJECT_HOSTS)


def test_a_project_card_on_an_unsupported_host_is_refused() -> None:
    """The negative control for the host check: an address off GitHub, or on a host
    that only begins like one of its hosts, is refused."""
    for url in (
        "https://example.com/",
        "https://example.com/amundsk/78f9f0e7b4669f2f509a281845081768",
        "https://github.com.example.com/evand/square-packing",
        "https://gist.github.com.example.com/amundsk/78f9f0e7b4669f2f509a281845081768",
        "http://github.com/evand/square-packing",
    ):
        assert not project_host_admitted(url), url
    assert project_host_admitted("https://github.com/evand/square-packing")
    assert project_host_admitted(
        "https://gist.github.com/amundsk/78f9f0e7b4669f2f509a281845081768"
    )


def test_a_gist_revision_names_the_gist_and_nothing_else_is_cut() -> None:
    """A gist's pinned revision names the gist, as a repository's `/tree/…` names the
    repository, so its card is at the gist's home. A path that only looks like a revision
    off a gist, or a gist's address with no revision, is left as it is."""
    gist = "https://gist.github.com/amundsk/78f9f0e7b4669f2f509a281845081768"
    revision = "511f56bf6e6afb4eb22f12d31371c2a2fe7b4767"
    assert overview_sections.source_repository(f"{gist}/{revision}") == gist
    assert overview_sections.source_repository(f"{gist}/{revision}/") == gist
    assert overview_sections.source_repository(gist) == gist
    for kept in (
        f"https://example.com/amundsk/78f9f0e7b4669f2f509a281845081768/{revision}",
        f"https://github.com/amundsk/square-packing/{revision}",
        f"https://gist.github.com/amundsk/78f9f0e7b4669f2f509a281845081768/{revision[:12]}",
    ):
        assert overview_sections.source_repository(kept) == kept
    assert (
        overview_sections.source_repository(
            f"https://github.com/evand/square-packing/tree/{revision}"
        )
        == "https://github.com/evand/square-packing"
    )


def test_other_projects_include_every_source_repository_the_record_reviews() -> None:
    coverage = safe_load(
        (overview_data.REPO / "packing/frontier/source-coverage.yaml").read_text(
            encoding="utf-8"
        )
    )
    reviewed = {
        overview_sections.source_repository(source["url"])
        for source in coverage["sources"]
        if source["role"] == "source-repository" and "github.com" in source["url"]
    }
    listed = [url for url, _, _ in overview_sections.OTHER_PROJECTS]
    assert reviewed <= set(listed)
    assert len(set(listed)) == len(listed)
    assert not any("jlevy/squares" in url for url in listed)
    assert all(project_host_admitted(url) for url in listed)


def test_every_source_the_coverage_register_reviews_has_a_card() -> None:
    """Each external reviewed source has one card in Other Square Packing Projects."""
    coverage = safe_load(overview_sections.SOURCE_COVERAGE.read_text(encoding="utf-8"))
    listed = [
        overview_sections.source_repository(url) for url in overview_sections.project_urls()
    ]
    reviewed = {
        overview_sections.source_repository(source["url"]) for source in coverage["sources"]
    }
    external = reviewed - {"https://github.com/jlevy/squares"}
    assert external <= set(listed), sorted(external - set(listed))
    assert len(set(listed)) == len(listed)


#: The record's files a website's card must find its address in: the source-coverage
#: register, the bibliography, the case records, and the retained captures of sources
#: with their packets' READMEs. A capture counts because the address of Friedman's
#: original page is the one the catalogue's own header links, as retained.
CITING_FILES = (
    "packing/frontier/source-coverage.yaml",
    "packing/resources/bibliography.yaml",
    "packing/frontier/n-*.md",
    "packing/resources/web/*.md",
    "packing/resources/web/*/README.md",
)


def test_every_website_card_opens_a_place_the_record_cites(
    resources: str, overview: overview_data.Overview
) -> None:
    """Each website's card, a catalogue's or another site's, opens an address the record
    itself cites (`CITING_FILES`), whole, so the list says no more than the record does.
    David Ellsworth's catalogue, the record's `[Kingbird]`, is present in the shared
    significance order, and its card counts exactly the results the register files
    under the catalogue's venue. No
    GitHub website is an issue or discussion rather than a repository, and every address
    `PROJECT_EXTRA_KEYS` and `SOURCE_VENUES`
    name is listed."""
    texts = [
        path.read_text(encoding="utf-8")
        for pattern in CITING_FILES
        for path in sorted(overview_data.REPO.glob(pattern))
    ]
    assert len(texts) > 300
    sites = [*overview_sections.CATALOGUE_SITES, *overview_sections.OTHER_SITES]
    for url, name, author, note in sites:
        whole = re.compile(re.escape(url) + r"""(?=[\s)\]>"'`|]|$)""", re.MULTILINE)
        assert any(whole.search(text) for text in texts), url
        parsed = urlsplit(url)
        if parsed.hostname == "github.com":
            assert re.fullmatch(r"/[^/]+/[^/]+/(?:issues|discussions)/[0-9]+", parsed.path), url
        assert all((name, author, note)), url
    assert [urlsplit(url).hostname for url, _, _, _ in overview_sections.CATALOGUE_SITES] == [
        "kingbird.myphotos.cc",
        "web.archive.org",
        "evand.github.io",
    ]
    assert overview_sections.CATALOGUE_SITES[0][0] == overview_sections.KINGBIRD
    ranked = overview_sections.listed_projects(overview)
    tally = dict(ranked)[overview_sections.KINGBIRD]
    bibliography = safe_load(overview_data.BIBLIOGRAPHY.read_text(encoding="utf-8"))
    filed = {
        entry["key"]
        for entry in bibliography["sources"]
        if entry.get("venue") == overview_sections.SOURCE_VENUES[overview_sections.KINGBIRD]
    }
    assert filed <= overview_sections.project_source_keys()[overview_sections.KINGBIRD]
    own = sorted(
        result.id
        for result in overview.results
        if filed & set((result.record.get("attribution") or {}).get("source_keys") or ())
    )
    assert own
    assert sorted(tally.results) == own
    section = re.split(
        r"<h[12]\b|</article>",
        resources.split('id="resources"', 1)[1],
        maxsplit=1,
    )[0]
    positions = [section.index(f'href="{url}"') for url, _ in ranked]
    assert positions == sorted(positions)
    named = {*overview_sections.PROJECT_EXTRA_KEYS, *overview_sections.SOURCE_VENUES}
    assert named <= set(overview_sections.project_urls())


def test_other_project_cards_are_links_showing_their_address(
    resources: str, overview: overview_data.Overview
) -> None:
    """Each other project's card links the project, with no popover, and shows its
    address beside GitHub's mark, or for a website the host's saved favicon or, where
    none is saved, the globe. A card with a tally of results is a box around that link
    and the tally; one with none is the link itself
    (`tests/test_site_project_tallies.py` holds the order, the tallies and their links)."""
    section = re.split(
        r"<h[12]\b|</article>",
        resources.split('id="resources"', 1)[1],
        maxsplit=1,
    )[0]
    cards = re.findall(
        r'<a class="site-card-link site-card-heading" href="([^"]+)"(.*?)</a>',
        section,
    )
    assert [url for url, _ in cards] == [
        url for url, _ in overview_sections.listed_projects(overview)
    ]
    assert sorted(url for url, _ in cards) == sorted(overview_sections.project_urls())

    for url, _body in cards:
        source = re.search(
            rf'<a class="site-card-url" href="{re.escape(url)}"[^>]*>(.*?)</a>',
            section,
            re.DOTALL,
        )
        assert source is not None, url
        if reference := parse_github_reference(url):
            assert f'<span class="site-card-url-text">#{reference.number}</span>' in source[1]
            assert f"{reference.repository}#{reference.number}" in source[0], url
        else:
            address = url.removeprefix("https://").rstrip("/")
            assert html.escape(address) in source[1].replace("<wbr>", ""), url
        icons = [
            (tag, attrs)
            for tag, attrs in _Tags(source[1]).tags
            if "site-link-icon" in (attrs.get("class") or "").split()
        ]
        assert len(icons) == 1, url
        tag, attributes = icons[0]
        if tag == "svg":
            assert attributes["aria-hidden"] == "true", url
            assert attributes["focusable"] == "false", url
        else:
            assert tag == "img", url
            assert attributes.get("alt") == "", url
    assert "popovertarget" not in section
    assert "pop-project-" not in resources


def test_record_line_links_point_at_their_entry(overview: overview_data.Overview) -> None:
    lines = overview_data.RESULTS.read_text(encoding="utf-8").splitlines()
    for result in overview.results:
        (register,) = (link for link in result.records if link.label == "register")
        line = int(register.url.rsplit("#L", 1)[1])
        assert lines[line - 1].strip() == f"- id: {result.id}", result.id


def _slug(heading: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", heading.lower()).strip("-")


def test_overview_ids_never_shadow_an_explainer_anchor(page: str, results: str) -> None:
    """`forward.js` sends a fragment the overview lacks to the explainer, so an old
    explainer deep link lands on the overview only if the overview has the same id."""
    explainer = EXPLAINER_ARTICLE.read_text(encoding="utf-8")
    explainer_ids = set(ID.findall(explainer + EXPLAINER_SHELL.read_text(encoding="utf-8")))
    explainer_ids |= {
        _slug(h) for h in re.findall(r"^#{1,4} (.+)$", explainer, flags=re.MULTILINE)
    }
    ours = {i for i in ID.findall(page) if not i.startswith("kpress-")}
    assert not ours & explainer_ids
    moved = {i for i in ID.findall(results) if i.startswith("t-")}
    assert moved
    assert not moved & explainer_ids


def test_the_nav_links_only_to_served_pages() -> None:
    nav = render_overview.nav_html("overview")
    served = {"./", *render_overview.SITE_PAGES, "workbench/", "profiles/"}
    for href in re.findall(r'href="([^"]+)"', nav):
        assert href.startswith("https://") or urlsplit(href).path in served, href
    assert nav.count('aria-current="page"') == 1


#: The four top-level destinations; collection links are nested beneath them. Overview,
#: News and Changelog sit under Project (the owner, 26 October 2026).
NAV_ENTRIES = [
    ("project", None, "Project"),
    ("results", None, "Results"),
    ("learn", None, "Learn"),
    ("about", None, "About"),
]
PAPERS_SECTION = {
    "papers.html",
    "tutorials.html",
    "posters.html",
    "tutorial.html",
    "tutorial-advanced.html",
    "visualize.html",
    "resources.html",
}


def test_the_nav_groups_learning_materials_under_one_landing_page() -> None:
    nav = render_overview.nav_html("papers")
    links = [attrs for tag, attrs in _Tags(nav).tags if tag == "a" and "data-page" in attrs]
    top_keys = {key for key, _, _ in NAV_ENTRIES}
    controls = [
        attrs
        for tag, attrs in _Tags(nav).tags
        if tag in {"a", "button"}
        and attrs.get("class") != "site-nav-fallback"
        and attrs.get("data-page") in top_keys
    ]
    assert [(attrs["data-page"], attrs.get("href")) for attrs in controls] == [
        (key, href) for key, href, _ in NAV_ENTRIES
    ]
    github = next(attrs for attrs in links if attrs["data-page"] == "github")
    assert github["aria-label"] == "GitHub"
    assert github["title"] == "GitHub"
    learn = next(attrs for attrs in controls if attrs["data-page"] == "learn")
    assert learn["aria-current"] == "true"
    alias_links = [
        attrs
        for tag, attrs in _Tags(render_overview.nav_html("explanations")).tags
        if tag == "a" and "data-page" in attrs
    ]
    assert [(a.get("href"), a.get("aria-current")) for a in alias_links] == [
        (a.get("href"), a.get("aria-current")) for a in links
    ]
    assert "papers.html" in render_overview.SITE_PAGES
    assert "papers.html" in render_overview.PAGES
    controls = [
        attrs
        for tag, attrs in _Tags(nav).tags
        if tag == "button" and attrs.get("class") == "site-nav-disclosure"
    ]
    assert [control["data-page"] for control in controls] == [
        "project",
        "results",
        "learn",
        "about",
    ]
    assert {control["aria-controls"] for control in controls} <= {
        attrs["id"] for _, attrs in _Tags(nav).tags if "id" in attrs
    }


@pytest.mark.parametrize("name", sorted(render_overview.PAGES))
def test_learn_is_current_on_its_papers_tutorial_and_film_pages(
    name: str, rendered: Callable[[str], str]
) -> None:
    bar = SITE_NAV_BLOCK.findall(rendered(name))[0]
    links = [attrs for tag, attrs in _Tags(bar).tags if tag in {"a", "button"}]
    learn = next(attrs for attrs in links if attrs.get("data-page") == "learn")
    assert bool(learn.get("aria-current")) is (name in PAPERS_SECTION)
    if name in PAPERS_SECTION:
        assert learn["aria-current"] == "true"
    assert set(render_overview.PAGES) >= PAPERS_SECTION


@pytest.mark.parametrize(
    ("prose", "tex"),
    [
        ("s(11) >= 2 + 4/sqrt(5) by a repair", [r"s(11) \ge 2 + 4/\sqrt{5}"]),
        ("s(17), s(18), s(19) >= 459/100 by", [r"s(17), s(18), s(19) \ge 459/100"]),
        ("a bound on s(N) for every 4 <= N <= 100", ["s(N)", r"4 \le N \le 100"]),
        ("s(46) = 7 from the 7 x 7 grid", ["s(46) = 7", r"7 \times 7"]),
        ("need side >= 3.8770835..., equal", [r"\ge 3.8770835\ldots"]),
        ("s(11) > 31/8 by a certificate", ["s(11) > 31/8"]),
        ("Goebel's n = 5 packing", ["n = 5"]),
    ],
)
def test_register_prose_math_is_found_and_set_in_tex(prose: str, tex: list[str]) -> None:
    runs = [match.group(0) for match in overview_data.MATH.finditer(prose)]
    assert [overview_data.prose_tex(run) for run in runs] == tex
    assert overview_data.tex_bounds(prose).count("data-kpress-math") >= len(tex)


@pytest.mark.parametrize("name", sorted(render_overview.PAGES))
def test_every_site_page_has_prepared_math_without_a_runtime_renderer(
    name: str, rendered: Callable[[str], str], served: Callable[[str], str]
) -> None:
    """Prepared mathematics is readable without a post-load geometry change."""
    page = rendered(name)
    assert site_assets.script_tag(site_assets.shared().katex_js, name) not in page
    assert _asset_tag(render_overview.MATH_SCRIPT, name) not in page
    whole = served(name)
    assert render_overview.MATH_SCRIPT.read_text(encoding="utf-8") not in whole
    if 'data-kpress-math="' in page:
        assert 'data-kpress-math-rendered="true"' in page
        assert "<math " in page


@pytest.mark.parametrize("name", ["index.html", "tutorial.html"])
def test_every_site_page_carries_the_explainers_text_tokens(
    name: str, rendered: Callable[[str], str], served: Callable[[str], str]
) -> None:
    """The type base, measure and heading scale come from the one file the explainer
    carries too, after kpress's stylesheets so they win at kpress's own scopes."""
    page = rendered(name)
    links = [
        site_assets.stylesheet_tag(site_assets.shared().kpress_css, name),
        _asset_tag(render_overview.PAPER_TYPE_CSS, name),
        _asset_tag(render_overview.SITE_CSS, name),
    ]
    assert [page.count(link) for link in links] == [1, 1, 1]
    assert [page.index(link) for link in links] == sorted(page.index(link) for link in links)
    whole = served(name)
    tokens = render_overview.PAPER_TYPE_CSS.read_text(encoding="utf-8")
    assert tokens in whole
    assert whole.index(tokens) > whole.index("/* kpress: css/style-tokens.css */")
    assert whole.index(tokens) < whole.index(
        render_overview.SITE_CSS.read_text(encoding="utf-8")
    )


def test_the_text_tokens_are_declared_in_one_place() -> None:
    """No page layer re-declares what `paper-type.css` owns, so no page can drift."""
    owned = (
        "--kpress-host-font-size-base:",
        "--kpress-measure:",
        "--kpress-font-size-h2:",
        "--kpress-host-font-sans:",
    )
    tokens = render_overview.PAPER_TYPE_CSS.read_text(encoding="utf-8")
    for name in owned:
        assert name in tokens, name
    for layer in (
        EXPLAINER_SHELL,
        EXPLAINER_STYLE,
        render_overview.SITE_CSS,
        render_overview.SITE_NAV_CSS,
    ):
        text = layer.read_text(encoding="utf-8")
        for name in owned:
            assert name not in text, f"{layer.name} re-declares {name}"
    assert "{{PAPER_TYPE_CSS}}" in EXPLAINER_SHELL.read_text(encoding="utf-8")


def test_the_shared_stylesheet_states_the_provers_two_palette_colours() -> None:
    """The first paper's stylesheet was a block of its shell, where the renderer filled
    in the two colours the prover's canvases also draw with. As a file of its own it
    states them, so they are held to the renderer's here and cannot drift apart."""
    from devtools import render_n11_lower_bounds_explainer  # noqa: PLC0415

    css = EXPLAINER_STYLE.read_text(encoding="utf-8")
    assert f"  --cert-below: {render_n11_lower_bounds_explainer.BELOW_ONE};\n" in css
    assert f"  --cert-near: {render_n11_lower_bounds_explainer.NEAR_LIMIT};\n" in css
    assert "{{" not in css


def test_the_nav_ends_in_an_accessible_theme_control() -> None:
    """The gear is a named button that opens a menu of three radio items, System, Light
    and Dark, and it is the bar's last item."""
    nav = render_overview.nav_html("overview")
    gear = re.search(r'<button type="button" class="site-theme-button"[^>]*>', nav)
    assert gear, "the nav has no theme gear"
    for attribute in (
        'aria-label="Color theme"',
        'aria-haspopup="menu"',
        'aria-expanded="false"',
        'popovertarget="site-theme-menu"',
    ):
        assert attribute in gear[0], attribute
    assert '<div class="site-theme-menu" id="site-theme-menu" popover role="menu"' in nav
    choices = re.findall(
        r'<button type="button" role="menuitemradio" aria-checked="false" tabindex="-1" '
        r'data-theme-choice="(\w+)">.*?<span>(\w+)</span>',
        nav,
    )
    assert choices == [("system", "System"), ("light", "Light"), ("dark", "Dark")]
    assert nav.index("site-theme") > nav.rindex('data-page="')


@pytest.mark.parametrize("name", sorted(render_overview.PAGES))
def test_every_site_page_carries_the_theme_control(
    name: str, rendered: Callable[[str], str], served: Callable[[str], str]
) -> None:
    page = rendered(name)
    script = render_overview.THEME_SCRIPT.read_text(encoding="utf-8")
    assert page.count('class="site-theme-button"') == 1
    assert page.count(_asset_tag(render_overview.THEME_SCRIPT, name)) == 1
    assert script in served(name)
    # kpress's own bootstrap, in the page itself, applies the stored choice before first
    # paint, and the control stores into the key that bootstrap reads.
    assert 'stored("kpress.theme")' in page
    assert 'storageKey = "kpress.theme"' in script


#: The closing credit as a page carries it: a line a block, a part beside each middle dot.
COLOPHON_LINE = re.compile(
    r'<span class="site-colophon-line">(.*?)</span>(?=<span class="site-colophon-line">|$)'
)
COLOPHON_PART = re.compile(r'<span class="site-colophon-part">(.*?)</span>(?= · |$)')


def test_the_closing_credit_separates_attribution_typesetting_and_version() -> None:
    """The shared footer keeps its version on the bottom line and retains tool links.

    The attribution names the site before the repository: a credits line with room for
    both says where to read the work first and where it is kept second (the owner,
    2026-10-26)."""
    from devtools.paper_structure import parse  # noqa: PLC0415
    from sqpack import release  # noqa: PLC0415

    footer = parse(render_overview.colophon_html())
    lines = footer.find_all("span", "site-colophon-line")
    assert [line.text() for line in lines] == [
        "The Squares Project · squaremath.org · github.com/jlevy/squares",
        "Formatted and typeset with Flowmark and KPress",
        release.PUBLICATION_EDITION,
    ]
    assert [link.attrs["href"] for link in footer.find_all("a")] == [
        render_overview.SITE_URL,
        "https://github.com/jlevy/squares",
        render_overview.FLOWMARK_URL,
        render_overview.KPRESS_URL,
    ]
    paper_lines = parse(render_overview.colophon_lines(edition="")).find_all(
        "span", "site-colophon-line"
    )
    assert len(paper_lines) == 2
    assert release.PUBLICATION_EDITION not in " ".join(line.text() for line in paper_lines)


class _ClosingCredits(HTMLParser):
    """Read exact footer structure/text independently of attribute serialization."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.footers: list[list[tuple[str, object]]] = []
        self.depth = 0
        self.lines = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        classes = (dict(attrs).get("class") or "").split()
        if tag == "span" and "site-colophon-line" in classes:
            self.lines += 1
        if self.depth or (tag == "p" and "site-colophon" in classes):
            if not self.depth:
                self.footers.append([])
            self.depth += 1
            self.footers[-1].append(("start", (tag, sorted(attrs))))

    def handle_endtag(self, tag: str) -> None:
        if self.depth:
            self.footers[-1].append(("end", tag))
            self.depth -= 1

    def handle_data(self, data: str) -> None:
        if self.depth:
            self.footers[-1].append(("text", data))


def test_closing_credit_comparison_accepts_unquoted_destinations() -> None:
    footer = render_overview.colophon_html()
    expected, compact = _ClosingCredits(), _ClosingCredits()
    expected.feed(footer)
    compact.feed(
        footer.replace(
            'href="https://github.com/jlevy/squares"', "href=https://github.com/jlevy/squares"
        )
    )
    assert len(expected.footers) == 1
    assert compact.footers == expected.footers
    assert compact.lines == expected.lines == 3


@pytest.mark.parametrize(
    "name", sorted((*render_overview.PAGES, *render_contributors.page_paths()))
)
def test_every_site_page_ends_with_the_closing_credit(
    name: str, rendered: Callable[[str], str], contributor_documents: dict[str, str]
) -> None:
    """Every page retains attribution, typesetting and version as three shared lines."""
    footer = render_overview.colophon_html()
    directory = str(Path(name).parent)
    if directory != ".":
        footer = render_case_pages.rebase_links(footer, directory)
    page = contributor_documents[name] if name in contributor_documents else rendered(name)
    expected, actual = _ClosingCredits(), _ClosingCredits()
    expected.feed(footer)
    actual.feed(page)
    assert len(expected.footers) == 1
    assert actual.footers == expected.footers
    assert actual.lines == expected.lines == 3


SITE_NAV_BLOCK = re.compile(r'<nav class="site-nav" aria-label="Site">.*?</nav>', re.DOTALL)


def _the_bar(page: str, *, root: str) -> list[tuple[str, str]]:
    """Compare destinations and order without binding pages to serialized markup."""
    bars = SITE_NAV_BLOCK.findall(page)
    assert len(bars) == 1, "a page carries exactly one navigation bar"
    links = [attrs for tag, attrs in _Tags(bars[0]).tags if tag == "a" and "data-page" in attrs]
    items = [
        attrs
        for tag, attrs in _Tags(bars[0]).tags
        if tag in {"a", "button"} and "data-page" in attrs
    ]
    assert sum(attrs.get("aria-current") == "page" for attrs in items) <= 1
    assert any(attrs.get("aria-current") in {"page", "true"} for attrs in items)
    destinations = []
    for attrs in links:
        href = attrs["href"] or ""
        if root and href.startswith(root):
            href = href.removeprefix(root)
        if href in {"", "./"}:
            href = "./"
        destinations.append((attrs["data-page"] or "", href))
    return destinations


def _workbench_page() -> str:
    """The workbench page as `build_site` gives it the bar, on its own template."""
    from workbench_tools import build_site  # noqa: PLC0415

    template = build_site.WORKBENCH_PACKAGE / "assets" / "template.html"
    return build_site.with_nav(template.read_text(encoding="utf-8"))


@pytest.mark.parametrize("name", [*sorted(render_overview.PAGES), "workbench/index.html"])
def test_every_site_page_carries_the_same_bar(
    name: str, rendered: Callable[[str], str]
) -> None:
    """All page shells expose the same navigation destinations and collection order."""
    assert name in render_overview.SITE_PAGES
    if name == "workbench/index.html":
        page, root = _workbench_page(), "../"
    else:
        # A page in a directory of its own, the case records', reaches the root from it.
        page, root = rendered(name), "../" * name.count("/")
    partial = render_overview.nav_html("overview")
    assert _the_bar(page, root=root) == _the_bar(partial, root="")


def test_videos_and_workbench_use_learn_without_a_second_page_switcher(
    rendered: Callable[[str], str],
) -> None:
    """Videos and Workbench are distinct destinations of the shared Learn menu."""
    for page in (rendered("visualize.html"), _workbench_page()):
        assert any(
            tag == "button"
            and attrs.get("data-page") == "learn"
            and attrs.get("aria-current") == "true"
            for tag, attrs in _Tags(page).tags
        )
        assert 'class="site-tabs"' not in page


def test_the_bars_type_is_set_from_the_papers_scale() -> None:
    """The bar's links and a section's tabs derive from the note step of the paper's
    scale, which is the first size under the body's prose; the site's name takes the sans
    base. Both come from the host base and the scale's own tokens, so no rule holds a
    size in pixels or rem, and the bar is one size on every page. Each token names the
    paper's value as its fallback, for the one page that carries the bar without
    `paper-type.css`, and the fallbacks are that file's values. `test_site_wide_blocks`
    holds the computed sizes to the body's in a browser."""
    css = render_overview.SITE_NAV_CSS.read_text(encoding="utf-8")
    tokens = dict(re.findall(r"\n  (--site-nav-[a-z-]+): ([^;]+);", css))
    typography = ("--site-nav-name-size", "--site-nav-font-size", "--site-nav-line")
    assert {name: " ".join(tokens[name].split()) for name in typography} == {
        "--site-nav-name-size": (
            "calc( var(--kpress-host-font-size-base, 18px) "
            "* var(--paper-font-scale-sans, calc(19 / 18)) )"
        ),
        "--site-nav-font-size": (
            "calc(var(--site-nav-name-size) * var(--paper-note-scale, 0.92))"
        ),
        # The line the bar's items are set on (`test_the_bars_name_is_aligned_by_its_text`).
        "--site-nav-line": "calc(var(--site-nav-font-size) * 1.43)",
    }
    paper = render_overview.PAPER_TYPE_CSS.read_text(encoding="utf-8")
    for declaration in (
        "  --kpress-host-font-size-base: 18px;\n",
        "  --paper-font-scale-sans: calc(19 / 18);\n",
        "  --paper-note-scale: 0.92;\n",
    ):
        assert declaration in paper, declaration


def test_the_bars_name_is_aligned_by_its_text() -> None:
    """The bar aligns its labels by their text baselines. Every item is set on one line,
    a length, so the larger name is no taller than a link. `test_site_wide_blocks`
    measures the baselines in a browser."""
    css = render_overview.SITE_NAV_CSS.read_text(encoding="utf-8")
    inner = css[css.index("\n.site-nav-inner {") :]
    assert "  align-items: baseline;\n" in inner[: inner.index("}")]
    assert "  --site-nav-line: calc(var(--site-nav-font-size) * 1.43);\n" in css
    links = css[css.index("\n.site-nav a {") :]
    assert "  line-height: var(--site-nav-line);\n" in links[: links.index("}")]
    name = css[css.index("\n.site-nav .site-name {") :]
    name = name[: name.index("}")]
    assert "white-space: nowrap;" in name
    for nudge in ("translate", "position: relative", "margin-block", "vertical-align"):
        assert nudge not in name, nudge


def test_the_section_tabs_sit_below_the_bars_rule() -> None:
    """The tabs are in the header slot, whose lower border is the rule under the bar, so
    they would stand over it. A header that holds tabs gives up its border and the bar
    draws the rule at its own foot, over the tabs, on a kpress page and in the
    application shell alike. The tabs stand one space under the rule and keep it below
    them only in the shell, where the application starts at the shell's edge; on a kpress
    page the first block starts `--site-page-top` under them. Print hides all three.
    `test_site_wide_blocks` measures the same in a browser."""
    css = render_overview.SITE_NAV_CSS.read_text(encoding="utf-8")
    shell_rule = ".site-app-shell .kpress-site-header {\n  border-block-end: 1px solid"
    handed = ".kpress-site-header:has(> .site-tabs) {\n  border-block-end: 0;\n}"
    drawn = (
        ".kpress-site-header > .site-nav:has(+ .site-tabs) {\n"
        "  border-block-end: 1px solid var(--kpress-doc-border);\n}"
    )
    # After the shell's own rule, which it has the same specificity as.
    assert css.index(shell_rule) < css.index(handed) < css.index(drawn)
    tabs = css[css.index("\n.site-tabs {") :]
    tabs = tabs[: tabs.index("}")]
    assert "--site-tabs-space: 0.7rem;" in tabs
    assert "margin: var(--site-tabs-space) auto 0;" in tabs
    assert (
        ".site-app-shell .site-tabs {\n  margin-block-end: var(--site-tabs-space);\n}"
    ) in css
    assert css.count("--site-tabs-space: ") == 1
    assert "@media print {\n  .site-tabs {\n    display: none;\n  }\n}" in css
    assert "@media print {\n  .site-nav,\n  .kpress-site-header {\n    display: none;" in css


def test_the_film_page_embeds_the_film_at_its_own_proportions(
    rendered: Callable[[str], str],
) -> None:
    """The film is inline with its controls, fetches nothing until it is started, and
    shows a poster at the video's own 16:9, so starting playback moves nothing."""
    page = rendered("visualize.html")
    video = re.search(r"<video [^>]*>", page)
    assert video is not None
    for attribute in (
        'class="site-film"',
        "controls",
        'preload="none"',
        "playsinline",
        'width="1920" height="1080"',
        'poster="ascent-n1-324-poster.png"',
    ):
        assert attribute in video[0], attribute
    assert f'<source src="{render_overview.FILM_URL}" type="video/mp4' in page
    assert page.index("<h1") < page.index("<video")
    assert 'class="site-tabs"' not in page


def test_the_film_starts_on_a_visit_to_its_page_and_nowhere_else(
    rendered: Callable[[str], str], served: Callable[[str], str]
) -> None:
    """Only the Visualize page marks its film for automatic playback. The markup mutes
    it, which a browser
    requires of a film it starts unasked, keeps its controls and its inline playback, and
    marks it `data-autoplay`; `overview/film.js`, which only this page carries, starts it
    unless the reader asks for reduced motion or the page is framed in a popover
    (`tests/node/overview_film` runs it). The markup itself has no `autoplay`, so a
    reader the script leaves alone fetches nothing (`preload="none"`), and no `loop`.
    Home and Learn link to this player, and the explainer's film is not marked."""
    page = rendered("visualize.html")
    videos = re.findall(r"<video [^>]*>", page)
    assert len(videos) == 1
    attributes = videos[0].removeprefix("<video ").removesuffix(">").split()
    for attribute in ("controls", "muted", "playsinline", "data-autoplay", 'preload="none"'):
        assert attribute in attributes, attribute
    assert not {"autoplay", "loop"} & {name.partition("=")[0] for name in attributes}
    script = render_overview.FILM_SCRIPT.read_text(encoding="utf-8")
    link = _asset_tag(render_overview.FILM_SCRIPT, "visualize.html")
    assert page.count(link) == 1
    assert page.index("</video>") < page.index(link)
    assert served("visualize.html").count(script) == 1
    for name in render_overview.PAGES:
        if name != "visualize.html":
            # The page as it is served, with every program it links.
            other = served(name)
            assert _asset_tag(render_overview.FILM_SCRIPT, name) not in site_renders.html(
                name
            ), name
            assert not re.search(r"<video\b[^>]*\sdata-autoplay\b", site_renders.html(name)), (
                name
            )
            assert not re.search(r"<video\b[^>]*\sautoplay\b", other), name
    explainer = re.findall(r"<video [^>]*>", EXPLAINER_ARTICLE.read_text(encoding="utf-8"))
    assert len(explainer) == 1
    assert 'preload="none"' in explainer[0]
    for absent in ("autoplay", "muted", "loop"):
        assert absent not in explainer[0], absent


def test_the_film_page_shows_no_title_and_keeps_one_for_a_screen_reader(
    rendered: Callable[[str], str],
) -> None:
    """The Visualize page shows the bar, the section tabs and the film: no page title and
    no subtitle. It keeps its document title and one `h1`, for a screen reader alone, and
    the film, the first block a reader sees, brings no margin of its own."""
    page = rendered("visualize.html")
    assert "<title>Videos · The Squares Project</title>" in page
    assert re.findall(r"<h1\b[^>]*>.*?</h1>", page, re.DOTALL) == [
        '<h1 class="site-visually-hidden" id="visualize">Videos</h1>'
    ]
    article = page.split('class="kpress-prose kpress-long-text site-page">', 1)[1]
    assert article.lstrip().startswith('<h1 class="site-visually-hidden"')
    assert re.search(r'</h1>\s*<figure class="site-film-frame', article)
    for gone in ('class="site-hero"', 'class="subtitle"', "The ascent"):
        assert gone not in article, gone
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    hidden = css[css.index("\n.site-visually-hidden {") :]
    hidden = hidden[: hidden.index("}")]
    for declaration in (
        "block-size: 1px;",
        "clip-path: inset(50%);",
        "inline-size: 1px;",
        "overflow: hidden;",
        "position: absolute;",
    ):
        assert declaration in hidden, declaration
    assert "display: none" not in hidden
    assert "visibility" not in hidden
    assert (
        "@media screen {\n"
        "  .site-page .site-visually-hidden:first-child + .site-film-frame {\n"
        "    margin-block-start: 0;\n  }\n}"
    ) in css


def test_no_site_stylesheet_keys_on_the_system_theme_alone() -> None:
    """An explicit Light or Dark choice must win over the system theme, so the site's
    styles key on kpress's resolved theme, never on `prefers-color-scheme`."""
    for sheet in (
        render_overview.SITE_CSS,
        render_overview.SITE_NAV_CSS,
        EXPLAINER_SHELL,
        EXPLAINER_STYLE,
    ):
        assert "prefers-color-scheme" not in sheet.read_text(encoding="utf-8"), sheet.name


CARD = re.compile(
    r'<button type="button" class="site-card" popovertarget="([^"]+)" '
    r'data-go="(scroll|external|page)" data-card-size="(?:small|medium|large)">'
)
ACTION = re.compile(
    r'<a class="site-popover-action" href="([^"]+)" data-go="(scroll|external|page)"'
)


def test_every_card_shows_where_it_goes_and_gets_there(
    documentation: str, results: str
) -> None:
    """Every card opens a popover that shows its target and ends in one button that goes
    there. Another page is rendered in a frame, in its embedded view, and the button
    expands it; a place on this page, or another site, is previewed, and the button goes
    there; a row on another page, such as a result's on the results page, is previewed
    too, and the button goes to that page. The card's icon and the button's agree, and
    every target on the site exists.
    The exceptions are the cards that are the link itself, with no popover: the page
    cards, the atlas's and the other projects' (their own tests above)."""
    cards = CARD.findall(documentation)
    assert "page" in {kind for _, kind in cards} <= {"scroll", "page", "external"}
    assert documentation.count('class="site-card"') == len(cards)
    ids = set(ID.findall(documentation))
    rows = set(ID.findall(results))
    served = {*render_overview.SITE_PAGES, "workbench/"}
    for target, kind in cards:
        start = documentation.index(f'<div class="site-popover" id="{target}" popover')
        # A card's panel ends where the next card begins, or the next popover: a table
        # row's popover, with a button of its own, can follow the section's last card.
        panel = re.split(
            r'<button type="button" class="site-card"|<div class="site-popover[ "]',
            documentation[start + 1 :],
            maxsplit=1,
        )[0]
        (action,) = ACTION.findall(panel)
        href, action_kind = action
        assert action_kind == kind == overview_sections.card_kind(href), target
        if kind == "scroll":
            assert 'class="site-popover-preview"' in panel, target
            assert href[1:] in ids, href
        elif kind == "external":
            assert 'class="site-popover-preview"' in panel, target
        elif 'class="site-popover-preview"' in panel:
            base, _, row = href.partition("#")
            assert base == render_overview.RESULTS_PAGE, href
            assert row in rows, href
            assert "<iframe" not in panel, target
        else:
            assert re.split(r"[?#]", href, maxsplit=1)[0] in served, href
            found = re.search(r'<iframe [^>]*src="([^"]+)"', panel)
            assert found is not None, target
            frame = html.unescape(found.group(1))
            assert frame == overview_sections.embed_url(href), target
            assert "view=embed" in frame, target


def test_an_embedded_page_keeps_its_query_and_fragment() -> None:
    embed = overview_sections.embed_url
    assert embed("papers.html") == "papers.html?view=embed"
    assert embed("frontier.html?recent=true") == "frontier.html?recent=true&view=embed"
    assert embed("frontier.html#n-21") == "frontier.html?view=embed#n-21"
    assert embed("workbench/") == "workbench/?view=embed"


CHIP = re.compile(r'<span class="site-chip( site-rung-fill)?"([^>]*)>([^<]+)</span>')


@pytest.mark.parametrize("name", ["index.html", "frontier.html", "results.html"])
def test_every_small_label_is_one_chip(name: str, rendered: Callable[[str], str]) -> None:
    """Rungs and case statuses share one chip; a rung chip carries its scale and level,
    which the stylesheet colours, and names the rung it shows."""
    html = rendered(name)
    chips = CHIP.findall(html)
    assert chips, name
    for fill, attributes, label in chips:
        if fill:
            assert f'data-rung="{label[0]}" data-level="{label[1:]}"' in attributes, label
    assert "site-rung " not in html
    assert "site-status-proved" not in html


#: A rung chip, and what may stand between two chips of one run: white space.
#: A rung as the site draws it, its label the one group: a V or C chip, or the
#: significance mark, S1 to S5 with its bars (`overview_sections.significance_mark`).
RUNG_CHIP = re.compile(
    r'(?:<span class="site-chip site-rung-fill"(?: title="[^"]*")? data-rung="[VC]" '
    r'data-level="\d">'
    r'|<span class="site-significance" data-level="\d" role="img" '
    r'aria-label="[^"]*"(?: title="[^"]*")?><span aria-hidden="true">)'
    r"([SVC]\d)</span>"
    r'(?:<span class="site-significance-bars" aria-hidden="true">'
    r"(?:<i></i>)*</span></span>)?"
)

#: The order the site lists a result's rungs in: significance first (think-ucon).
RUNG_ORDER = "SVC"


def _rung_runs(html: str) -> list[list[str]]:
    """Every run of rung chips with only white space between them, as their labels."""
    runs: list[list[str]] = []
    end = None
    for match in RUNG_CHIP.finditer(html):
        if end is not None and not html[end : match.start()].strip():
            runs[-1].append(match.group(1))
        else:
            runs.append([match.group(1)])
        end = match.end()
    return runs


def test_a_results_rungs_run_significance_first(overview: overview_data.Overview) -> None:
    """`rung_chips` is the one place the order is set: S, then V, then C. The status
    cell and a result overview's head open with it (`status_chips`)."""
    assert overview.results
    for result in overview.results:
        record = result.record
        rungs = overview_sections.result_rungs(result)
        assert rungs == (
            f"S{record['significance']['score']}",
            record["verification"],
            record["confirmation"],
        )
        chips = overview_sections.rung_chips(result)
        assert RUNG_CHIP.findall(chips) == list(rungs)
        assert overview_sections.status_chips(result).startswith(chips)


@pytest.mark.parametrize(
    "name", ["index.html", render_overview.RESULTS_PAGE, "cases/11.html", "atlas.html"]
)
def test_every_page_lists_significance_first(
    name: str, rendered: Callable[[str], str], case_pages: dict[str, str]
) -> None:
    """Wherever rungs sit side by side, on any page, they run S, V, C: a case record's
    three, and the V and C of a table's row, whose significance is a column of its own
    before them (`test_each_results_row_shows_its_rungs_significance_first`). No run
    repeats a scale or puts a later one first."""
    shown = case_pages[name] if name.startswith("cases/") else rendered(name)
    runs = [run for run in _rung_runs(shown) if len(run) > 1]
    if name.startswith("cases/"):
        assert any(len(run) == len(RUNG_ORDER) for run in runs), name
    for run in runs:
        places = [RUNG_ORDER.index(label[0]) for label in run]
        assert places == sorted(set(places)), (name, run)


def test_each_results_row_shows_its_rungs_significance_first(
    page: str, results: str, overview: overview_data.Overview
) -> None:
    """A row of All Results and of the homepage preview shows the result's significance
    in its own column, the second, and its V and C chips open its Rungs cell, so its
    rungs still read S, V, C across the row (`think-m3m4`)."""
    recent = {result.id for result in _recent_entries(overview)}
    assert recent
    table = _recent_table(page)

    def cell(row: str, column: str) -> str:
        """A row's cell of this class, from the end of its opening tag."""
        found = re.search(rf'<td class="{column}"[^>]*>', row)
        assert found, column
        return row[found.end() :]

    for result in overview.results:
        chips = overview_sections.ladder_chips(result)
        level = overview_sections.significance(result)
        mark = overview_sections.significance_mark(level)
        rows = [_row(results, result.id)]
        if result.id in recent:
            rows.append(_recent_row(table, result.id))
        for row in rows:
            assert cell(row, "site-rungs").startswith(chips), result.id
            assert cell(row, "site-col-s").startswith(mark), result.id
            assert row.index('class="site-col-s"') < row.index('class="site-rungs"')
            assert RUNG_CHIP.findall(row) == list(overview_sections.result_rungs(result))
    for title in re.findall(
        r'<th[^>]* title="([^"]*whether a case bound[^"]*)"', page + results
    ):
        assert title.startswith("Significance, verification and confirmation, then "), title


def test_the_poster_note_links_repository_sources_on_main(downloads: str) -> None:
    """The print-sheet context links the maintained SVGs and their source README."""
    from devtools.render_n11_lower_bounds_explainer import REPO  # noqa: PLC0415

    assert 'href="repo:' not in downloads
    for path in (
        "packing/atlas/known-best/known-best-1-100.svg",
        "packing/atlas/known-best/known-best-1-324.svg",
        "packing/atlas/known-best/README.md",
    ):
        assert (REPO / path).exists(), path
        assert f'href="{repo_url(path)}"' in downloads, path


# ---------- What the page shares with the register's views (think-o0om) ----------


@pytest.fixture(scope="module")
def overview() -> overview_data.Overview:
    return site_renders.overview()


@pytest.fixture(scope="module")
def records() -> render_recent_results.Records:
    return render_recent_results.load_records()


def _row(page: str, result_id: str) -> str:
    match = re.search(rf'<tr id="{result_id.lower()}"[^>]*>.*?</tr>', page, re.DOTALL)
    assert match, result_id
    return match.group(0)


_DIV = re.compile(r"<(/?)div\b")


def _row_popover(page: str, target: str) -> str:
    """A row's popover, from its opening tag to the `</div>` that closes it."""
    start = page.index(f'<div class="site-popover site-row-pop" id="{target}" popover')
    depth = 0
    for match in _DIV.finditer(page, start):
        depth += -1 if match.group(1) else 1
        if depth == 0:
            return page[start : match.end() + 1]
    raise AssertionError(f"{target}: its popover never closes")


def _outside_row_popovers(page: str) -> str:
    """A page's text with every row popover cut out of it, each one whole."""
    opening = '<div class="site-popover site-row-pop" id="'
    while opening in page:
        target = page[page.index(opening) + len(opening) :].split('"', 1)[0]
        page = page.replace(_row_popover(page, target), "", 1)
    return page


def test_every_result_shows_its_status_and_its_place_on_the_frontier(
    page: str,
    results: str,
    overview: overview_data.Overview,
    records: render_recent_results.Records,
) -> None:
    """A row's status line is derived, never restated. Its first chip is the status,
    which every row draws (`result_status.status`) and carries as an attribute, for the
    filter. After it comes `superseded`, on a bound that no case bound rests on now and
    whose cases hold a bound at least as good as each it states
    (`render_recent_results.superseded`), and that is all a row shows of a standing: a
    better bound the case records have not taken in yet, pending adoption, has no chip.
    That a bound is only reported is the status `recorded` and no chip of its own; a
    second proof of a held value says so by its kind; and a result that is no bound is
    marked only where its entry declares a later result that implies it
    (`superseded_by`), whatever its evidence makes its standing. Each table mark names
    the newest replacement and says `and others` for more; full records retain every
    replacement link. A mark of a
    result superseded in part is the same `superseded` chip, its standing kept as
    `superseded-in-part`, with `in part` after it (think-kmi4). Every chip is the one
    plain chip (think-ai94)."""
    held = render_recent_results.HOLDS
    recent = _recent_table(page)
    status = re.compile(r'<span class="site-chip" data-status="([^"]*)"[^>]*>([^<]+)</span>')
    standing = re.compile(r'<span class="site-chip" data-standing="([^"]*)">([^<]+)</span>')
    evidence = records.register.evidence
    replacement_dates = {
        result.id: overview_sections.first_day(result.dated[1]) for result in overview.results
    }
    for result in overview.results:
        expected = render_recent_results.standing(result.record, records)
        assert result.standing == expected, result.id
        assert result.status == result_status.status(result.record, evidence), result.id
        found = render_recent_results.supersessions(result.record, expected, records)
        assert result.supersessions == tuple(found), result.id
        marks = [mark.mark for mark in found]
        assert overview_sections.is_superseded(result) is (
            render_recent_results.SUPERSEDED in marks
        ), result.id
        for row in _result_rows(results, recent, result.id):
            tag = row.split(">", 1)[0]
            assert f'data-status="{result.status}"' in tag, result.id
            assert "data-standing=" not in tag, result.id
            assert status.findall(row) == [(result.status, result.status)], result.id
            # Each mark's chip says `superseded` and carries its own standing.
            assert standing.findall(row) == [
                (overview_sections.standing_key(mark), render_recent_results.SUPERSEDED)
                for mark in marks
            ], result.id
            line = row.split('<span class="site-standing">', 1)[1]
            assert line.startswith(overview_sections.status_chip(result.status)), result.id
            # The status line is a column of its own since 2026-10-02 (think-ybt5),
            # sorted on the status word, and the rungs' cell holds no part of it.
            # As a page serves it, KPress has labelled the cell, after its own attributes.
            shown = re.escape(
                overview_sections.status_marks(result, replacement_dates=replacement_dates)
            )
            cell = re.compile(
                rf'<td class="site-col-status" data-value="{result.status}"[^>]*>'
                rf'<span class="site-standing">{shown}</span></td>'
            )
            assert len(cell.findall(row)) == 1, result.id
            rungs = row.split('<td class="site-rungs"', 1)[1].split("</td>", 1)[0]
            assert "data-status=" not in rungs, result.id
            for word in (">current best<", ">reported<", ">second certificate<"):
                assert word not in row, (result.id, word)
    assert {result.status for result in overview.results} <= set(result_status.STATUSES)
    assert any(result.standing == held for result in overview.results)
    # A method's limit cites the bound it measures and derives `superseded`; it is no
    # bound, and declares no later result that implies it, so its row is not marked.
    by_id = {result.id: result for result in overview.results}
    assert by_id["T-003"].standing == render_recent_results.SUPERSEDED
    assert not overview_sections.is_superseded(by_id["T-003"])
    assert overview_sections.is_superseded(by_id["T-037"])
    # A superseded bound names the result its case's bound rests on now, as a link to
    # that result's row; a result of another kind that a later one implies in part
    # names it the same way, and stays current (think-6zg1, think-7df0).
    t060 = f'by <a href="{overview_sections.result_url("T-060")}">T-060</a>'
    assert t060 in _row(results, "T-037")
    assert not overview_sections.is_superseded(by_id["T-036"])
    in_part = render_recent_results.SUPERSEDED_IN_PART
    # Since 2026-10-06 T-112, the uniqueness corollary of T-060, implies its equality
    # clause, so its mark names both.
    assert by_id["T-036"].supersessions == (
        render_recent_results.Supersession(in_part, ("T-060", "T-112")),
    )
    assert replacement_dates["T-112"] >= replacement_dates["T-060"]
    t112 = f'by <a href="{overview_sections.result_url("T-112")}">T-112</a> and others'
    assert t112 in _row(results, "T-036")
    assert t060 not in _row(results, "T-036")
    # A superseding result that no replay has confirmed is named as a report, in the
    # register's words (`Supersession.words`). T-044's mark named T-082, at C1, as
    # "T-082 (reported)" until T-082's replays raised it to C3 on 6 October; since then it
    # names it as a confirmed result, and the words of a report are held on the same mark
    # with T-082 put back among the reports.
    t082 = f'<a href="{overview_sections.result_url("T-082")}">T-082</a>'
    newest = max(
        by_id["T-044"].supersessions[0].by, key=lambda other: (replacement_dates[other], other)
    )
    assert f'<a href="{overview_sections.result_url(newest)}">{newest}</a>' in _row(
        results, "T-044"
    )
    assert " and others" in _row(results, "T-044")
    assert f"{t082} (reported)" not in _row(results, "T-044")
    (mark,) = by_id["T-044"].supersessions
    shown = overview_sections.supersession_marks(by_id["T-044"])
    assert html.unescape(re.sub(r"<[^>]+>", "", shown)) == mark.words()
    reported = mark._replace(reported=frozenset({newest}))
    before = dataclasses.replace(by_id["T-044"], supersessions=(reported,))
    shown = overview_sections.supersession_marks(before)
    assert f'<a href="{overview_sections.result_url(newest)}">{newest}</a> (reported)' in shown
    assert html.unescape(re.sub(r"<[^>]+>", "", shown)) == reported.words()
    # A second proof says so by its kind, a simplification or, since the owner's decision
    # of 13 October 2026, a formalization (T-154), and draws no standing chip.
    for second, kind in (
        ("T-054", "simplification"),
        ("T-055", "simplification"),
        ("T-154", "formalization"),
    ):
        assert by_id[second].record["kind"] == kind, second
        assert "second certificate" not in _row(results, second), second
    for other in render_recent_results.STANDINGS:
        assert "data-tone" not in overview_sections.standing_chip(other), other
    for other in result_status.STATUSES:
        assert "data-tone" not in overview_sections.status_chip(other), other


@pytest.mark.parametrize(
    ("dates", "newest"),
    [
        (("2026-03", "2026-02-28", "2025-12-31"), "T-060"),
        (("2026", "2026-01-01", "2025-12-31"), "T-082"),
    ],
)
def test_table_supersession_names_the_newest_but_records_keep_every_replacement(
    overview: overview_data.Overview, dates: tuple[str, str, str], newest: str
) -> None:
    """Display dates override list/ID order; equal normalized dates use the ID tie-break."""
    by_id = {result.id: result for result in overview.results}
    replacements = {
        result_id: dataclasses.replace(
            by_id[result_id],
            record=by_id[result_id].record
            | {
                "attribution": {"published": dated},
                "established": "2100-01-01",
            },
        )
        for result_id, dated in zip(("T-060", "T-082", "T-112"), dates, strict=True)
    }
    mark = render_recent_results.Supersession(
        render_recent_results.SUPERSEDED_IN_PART,
        ("T-082", "T-060", "T-112"),
        reported=frozenset({"T-060", "T-082"}),
    )
    source = dataclasses.replace(by_id["T-036"], supersessions=(mark,))
    changed = replacements | {source.id: source}
    dated_overview = dataclasses.replace(
        overview, results=[changed.get(result.id, result) for result in overview.results]
    )
    row, _ = overview_sections.result_table_row(source, dated_overview, here=True, shown=True)
    status = row.split('<td class="site-col-status"', 1)[1].split("</td>", 1)[0]
    assert re.findall(r'<a href="([^"]+)">T-\d+</a>', status) == [
        overview_sections.result_url(newest)
    ]
    assert f"in part by {newest} (reported) and others" in _rendered_text(status)
    assert 'data-standing="superseded-in-part"' in status
    assert overview_sections.is_superseded(source) is False

    complete = overview_sections.supersession_marks(source)
    assert _rendered_text(complete) == mark.words()
    popover = result_overview.result_popover_html(source, dated_overview)
    head = popover.split('<p class="site-result-status">', 1)[1].split("</p>", 1)[0]
    for result_id in mark.by:
        link = f'<a href="{overview_sections.result_url(result_id)}">{result_id}</a>'
        assert link in complete
        assert link in head
    assert "and others" not in complete + head


def test_an_activity_is_a_chip_beside_the_status_and_only_where_recorded(
    overview: overview_data.Overview,
) -> None:
    """Who has the next move is drawn where the register records an `activity`, straight
    after the status: `in analysis` for work under way here, `waiting on source` for a
    request with another party, its title what is in hand and since when. A result with
    none recorded draws nothing for it."""
    for result in overview.results:
        chip = overview_sections.activity_chip(result)
        activity = result.record.get("activity")
        marks = overview_sections.status_marks(result)
        if not activity:
            assert chip == "", result.id
            assert "data-activity=" not in marks, result.id
            continue
        assert result.activity == result_status.activity_label(activity), result.id
        assert f'data-activity="{activity["state"]}"' in chip, result.id
        assert f">{html.escape(result.activity)}</span>" in chip, result.id
        assert f"Since {activity['since']}." in html.unescape(chip), result.id
        status = overview_sections.status_chip(result.status)
        assert marks.startswith(f"{status} {chip}"), result.id
    doing = overview_data.Result(
        {"activity": {"state": "in-analysis", "what": "a <b> replay", "since": "2026-09-29"}},
        group="",
        credit="",
        ours=False,
        status="recorded",
    )
    assert overview_sections.activity_chip(doing) == (
        '<span class="site-chip" data-activity="in-analysis" '
        'title="a &lt;b&gt; replay Since 2026-09-29.">in analysis</span>'
    )
    waiting = overview_data.Result(
        {
            "activity": {
                "state": "waiting",
                "party": "third-party",
                "what": "the boxes",
                "since": "2026-09-30",
            }
        },
        group="",
        credit="",
        ours=False,
        status="confirmed",
    )
    assert ">waiting on third party</span>" in overview_sections.activity_chip(waiting)


def test_every_result_shows_its_kind(
    page: str,
    results: str,
    overview: overview_data.Overview,
) -> None:
    """A result's kind is the register's `kind`, never restated: every row of both
    tables carries it as `data-kind`, for the Kind filter, and draws it as one plain
    chip in the rubric's words, on a line of its own under its rungs, the last thing in
    their cell: the status line has a column of its own since 2026-10-02 (`think-ybt5`).
    A result with no standing is of a kind that is no bound."""
    recent = _recent_table(page)
    for result in overview.results:
        kind = result.record["kind"]
        chip = overview_sections.kind_chip(result)
        label = overview_sections.topic_label(kind)
        assert chip == f'<span class="site-chip" data-kind="{kind}">{label}</span>'
        assert "data-tone" not in chip
        marks = overview_sections.status_marks(result)
        under = f'{overview_sections.ladder_chips(result)}<span class="site-kind">{chip}</span>'
        for row in _result_rows(results, recent, result.id):
            assert f' data-kind="{kind}" ' in row.split(">", 1)[0], result.id
            assert f">{under}</td>" in row, result.id
            assert row.count(chip) == 1, result.id
        asymptotic = check_results.is_asymptotic(result.record["scope"])
        if result.standing == render_recent_results.NO_STANDING:
            assert kind not in check_results.BOUND_KINDS or asymptotic, result.id
        if kind not in check_results.BOUND_KINDS or asymptotic:
            # Superseded only where the entry declares a later result that implies the
            # whole of it (`superseded_by`, think-nlo0, think-pz9e).
            declared = result.record.get("superseded_by") or []
            whole = any(item["extent"] == "whole" for item in declared)
            assert overview_sections.is_superseded(result) is whole, result.id
            assert ('data-standing="superseded">' in marks) is whole, result.id
    assert ">not a bound<" not in results + recent
    assert 'data-standing="not-a-bound"' not in results + recent
    # The popover's head and a chain's step show the kind beside the rungs, then the
    # status line.
    t036 = next(result for result in overview.results if result.id == "T-036")
    assert overview_sections.status_chips(t036) == (
        f"{overview_sections.rung_chips(t036)} {overview_sections.kind_chip(t036)} "
        f"{overview_sections.status_marks(t036)}"
    )
    assert overview_sections.kind_and_status(t036) == (
        f"{overview_sections.kind_chip(t036)} {overview_sections.status_chip('confirmed')} "
        f"{overview_sections.supersession_marks(t036)}"
    )
    # Its partial mark's chip says `superseded`, as the whole mark's does, and keeps its
    # own standing; `in part` leads the quiet text after it, so the line reads as the
    # register's does, and the status column is no wider than `superseded` (think-kmi4).
    t060 = f'<a href="{overview_sections.result_url("T-060")}">T-060</a>'
    t112 = f'<a href="{overview_sections.result_url("T-112")}">T-112</a>'
    marks = overview_sections.supersession_marks(t036)
    assert marks == (
        '<span class="site-superseded"><span class="site-chip" '
        'data-standing="superseded-in-part">superseded</span> '
        f'<span class="site-cell-quiet">in part by {t060} and {t112}</span></span>'
    )
    (in_part,) = t036.supersessions
    assert html.unescape(re.sub(r"<[^>]+>", "", marks)) == in_part.words()
    from devtools import result_overview  # noqa: PLC0415

    assert (
        f">{site_topics.topic_label(t036.record['kind'])}</span>"
        in result_overview.result_popover_html(t036, overview)
    )


def _recent_entries(overview: overview_data.Overview) -> list[overview_data.Result]:
    reference = overview_sections.reference_date(overview)
    return [
        result
        for result in overview_sections.recent_results(overview)
        if overview_sections.shown_by_default(
            result, overview_sections.RECENT_DEFAULTS, reference
        )
    ][: overview_sections.RECENT_LIMIT]


def _result_rows(table: str, recent: str, result_id: str) -> list[str]:
    rows = [_row(table, result_id)]
    if f'data-result="{result_id.lower()}"' in recent:
        rows.append(_recent_row(recent, result_id))
    return rows


def _recent_row(table: str, result_id: str) -> str:
    match = re.search(rf'<tr data-result="{result_id.lower()}"[^>]*>.*?</tr>', table, re.DOTALL)
    assert match, result_id
    return match.group(0)


def _recent_table(page: str) -> str:
    """The recent table as the page carries it, after kpress has wrapped it and labelled
    its cells, from its opening tag to its close."""
    match = re.search(
        r'<table class="kpress-table site-table site-results"[^>]*>'
        r".*?</table>",
        page,
        re.DOTALL,
    )
    assert match
    return match.group(0)


def test_recent_results_is_one_table_not_cards_or_a_list(
    page: str, overview: overview_data.Overview
) -> None:
    """The section is one `.site-table` of the recent results, one row each, with the
    columns every table of results has. Headlines and IDs link to the canonical
    result pages; status links name superseding results. Rows contain no lists or
    cards. Its only popovers are its rows' own. What a row's popover
    holds is the popover's own business, so the section is read without them."""
    section = page.split('id="recent-results"', 1)[1].split("<h2", 1)[0]
    recent = _recent_table(page)
    assert recent in section
    assert set(re.findall(r'<div class="(site-popover(?: [^"]*)?)"', section)) == {
        "site-popover site-row-pop"
    }
    section = _outside_row_popovers(section)
    assert "site-popover" not in section
    assert not re.search(r'class="site-card[ "]', recent)
    assert "site-rung-legend" not in section
    assert not re.search(r'class="site-card[ "]', section)
    assert 'href="recent-results.html"' not in section
    assert 'href="results.html#all-results"' in section
    assert "<li>" not in section
    # The recent table and no other: a reported bound is a row of it (think-d04u).
    assert section.count("<table") == 1
    assert "<details" not in section
    assert 'class="kpress-table site-table site-results"' in recent
    assert "site-recent-table" not in page
    # The script that sorts and filters the results page's table wires this one too.
    assert "data-site-table" in recent
    heads = re.findall(r"<th[^>]*>([^<]+)</th>", recent.split("</thead>", 1)[0])
    assert heads == ["Date", "S", "Result", "n", "Credit", "Rungs", "Status", "ID"]
    newest = _recent_entries(overview)
    assert re.findall(r'<tr data-result="(t-\d+)"', recent) == [r.id.lower() for r in newest]
    for result in newest:
        row = _recent_row(recent, result.id)
        # The headline and ID each link to this result's own page. Only a
        # supersession links to a different result's row on the complete table.
        linked = re.findall(r'href="results\.html#(t-\d+)"', row)
        named = {other.lower() for mark in result.supersessions for other in mark.by}
        assert set(linked) == named, result.id
        # The id, in its own cell, is the row's native trigger, which opens its popover
        # unscripted; the result's cell holds the result and no id.
        assert (
            f'<a class="site-row-open" href="result/{result.id.lower()}.html">'
            f"{result.id}</a></td>"
        ) in row
        assert row.count(f">{result.id}<") == 1
        cell = row.split('<td class="site-col-result"', 1)[1].split("</td>", 1)[0]
        assert "site-row-open" not in cell
        assert f'<a href="result/{result.id.lower()}.html">' in cell
        assert "<br" not in row
    # Results omitted by the bounded preview still have their rows on the full page.
    shown = {result.id for result in newest}
    complete = overview_sections.results_table(overview)
    for result in overview.results:
        if result.id not in shown:
            assert f'id="{result.id.lower()}"' in complete


def test_the_recent_table_contains_the_advertised_static_subset(
    page: str, overview: overview_data.Overview
) -> None:
    """Older and superseded entries remain reachable through the complete table."""
    listed = re.findall(r'<tr data-result="(t-\d+)"', _recent_table(page))
    expected = _recent_entries(overview)
    assert listed == [result.id.lower() for result in expected]
    assert 0 < len(listed) < len(overview.results)
    section = page.split('id="recent-results"', 1)[1].split("<h2", 1)[0]
    assert "data-filter=" not in section
    assert 'href="results.html#all-results" data-all-results' in section
    assert "site-recent-scope" not in section
    assert "last 180 days" not in _seen(section)
    assert "excluding superseded results" not in _seen(section)
    assert "S4 or higher" not in _seen(section)


def test_the_html_measures_an_age_from_the_register_and_never_from_the_clock(
    overview: overview_data.Overview, register: list[dict]
) -> None:
    """The rows a render starts `hidden`, and the count beside them, are measured from
    the newest `registered` date in the register, so two renders of one tree are the
    same bytes whatever day they run on. The script measures again from the reader's
    day (`tests/node/overview_table/`), by the same reckoning: a row dated exactly the
    maximum age ago still shows."""
    reference = overview_sections.reference_date(overview)
    assert reference == max(date.fromisoformat(str(r["registered"])) for r in register)
    source = Path(overview_sections.__file__).read_text(encoding="utf-8")
    for clock in ("today()", "now()", "time.time"):
        assert clock not in source, clock
    # The same answer `overview/table.js` gives (`ageCutoff`), which its Node test pins.
    assert overview_sections.age_cutoff(date(2026, 9, 30), 180) == "2026-04-03"
    assert overview_sections.age_cutoff(date(2026, 10, 1), 0) == "2026-10-01"
    assert overview_sections.age_cutoff(date(2024, 3, 1), 1) == "2024-02-29"

    def result(
        dated: str, score: int, standing: str = "current best", kind: str = "lower-bound"
    ) -> overview_data.Result:
        record = {
            "id": "T-900",
            "kind": kind,
            "scope": {"n_values": [11]},
            "established": dated,
            "registered": "2026-09-30",
            "significance": {"score": score},
        }
        return overview_data.Result(record, group="", credit="", ours=True, standing=standing)

    shows = overview_sections.shown_by_default
    recent = overview_sections.RECENT_DEFAULTS
    every = overview_sections.RESULTS_DEFAULTS
    assert every == overview_sections.FilterDefaults(significance=None, max_age=None)
    day = date(2026, 9, 30)
    assert shows(result("2026-04-03", 4), recent, day)
    assert not shows(result("2026-04-02", 5), recent, day)
    assert not shows(result("2026-09-29", 3), recent, day)
    assert not shows(result("1979", 5), recent, day)
    # A result dated after the reference is no older than any age.
    assert shows(result("2026-10-15", 4), recent, day)
    # The same row a day later is a day older.
    assert not shows(result("2026-04-03", 4), recent, date(2026, 10, 1))
    for dated, score in (("1979", 2), ("2026-04-02", 3), ("2026-09-29", 5)):
        assert shows(result(dated, score), every, day), dated
    assert shows(result("1979", 4), overview_sections.FilterDefaults(significance=4), day)
    assert not shows(result("1979", 2), overview_sections.FilterDefaults(max_age=30), day)
    # Hide superseded hides a bound of the one standing, and keeps every other.
    hiding = overview_sections.FilterDefaults(hide_superseded=True)
    for standing in render_recent_results.STANDINGS:
        current = standing != "superseded"
        bound = result("1979", 2, standing)
        assert overview_sections.is_superseded(bound) == (not current), standing
        assert shows(bound, hiding, day) == current, standing
        assert shows(result("2026-09-29", 5, standing), recent, day) == current, standing
        assert shows(bound, every, day), standing
    # A result that is no bound is not superseded by its standing, whatever its
    # evidence gives it: no later bound supersedes the limit of a method. Only a
    # declared later result does (`superseded_by`).
    for kind in sorted(set(check_results.KINDS) - check_results.BOUND_KINDS):
        other = result("1979", 2, "superseded", kind)
        assert not overview_sections.is_superseded(other), kind
        assert shows(other, hiding, day), kind


def test_a_credit_splits_at_what_it_builds_on_and_a_standing_into_its_chips() -> None:
    # A credit is set whole, whatever the register's credit line says: the finder, then
    # what the result builds on, quiet.
    credit = overview_sections.credit_cell("Hosono after Daniel, Tokoharu, Levy, Stromquist")
    assert credit == (
        'Hosono <span class="site-cell-quiet">after Daniel, Tokoharu, Levy, Stromquist</span>'
    )
    assert overview_sections.credit_cell("Levy") == "Levy"
    assert overview_sections.credit_cell("Levy after Burns, Massaccesi") == (
        'Levy <span class="site-cell-quiet">after Burns, Massaccesi</span>'
    )
    assert overview_sections.credit_cell("A & B") == "A &amp; B"
    # Of a standing a table draws one chip, `superseded`, the plain one; the partial
    # mark's says the same word and keeps its own standing (think-kmi4).
    assert overview_sections.standing_chip("superseded") == (
        '<span class="site-chip" data-standing="superseded">superseded</span>'
    )
    assert overview_sections.standing_chip("superseded in part", "superseded") == (
        '<span class="site-chip" data-standing="superseded-in-part">superseded</span>'
    )
    assert not hasattr(overview_sections, "standing_chips")


def test_only_t060_of_the_s5_results_still_holds(overview: overview_data.Overview) -> None:
    s5 = [r for r in overview.results if r.record["significance"]["score"] >= 5]
    holding = {r.id for r in s5 if r.standing == render_recent_results.HOLDS}
    # The audit's reading of the record; update it when the record moves on. T-060's
    # exact n = 11 value superseded T-037's 31/8, T-367 proved s(27) = 5 + sqrt(2)/2
    # on 2026-12-07, Wave 4 (2026-12-15) proved n = 17 (T-417), n = 20 (T-397), and
    # n = 190 (T-421), and 2026-12-19 proved s(k^2 - 6) = k for k >= 9 (T-424..T-426),
    # s(19) = 3 + 4*sqrt(2)/3 (T-436), and s(k^2 - 7) = k for k >= 11
    # (T-437, T-439, T-442, T-443).
    assert holding == {
        "T-060",
        "T-367",
        "T-382",
        "T-383",
        "T-397",
        "T-417",
        "T-421",
        "T-424",
        "T-425",
        "T-426",
        "T-436",
        "T-437",
        "T-439",
        "T-442",
        "T-443",
        "T-540",
        "T-541",
        "T-542",
    }


def test_recent_results_has_no_lead_line(page: str) -> None:
    """Nothing stands between the section's heading and its filter bar, since its prose
    follows the table (think-tgjv): the generated "Lead result" line the owner dropped
    on 2026-10-01 is gone, from the page, the template and the module that wrote it."""
    section = page.split('id="recent-results"', 1)[1].split("<h2", 1)[0]
    assert "site-recent-lead" not in section
    assert "Lead result" not in section
    assert 'class="site-recent-scope"' not in section
    assert "data-filter=" not in section
    template = render_overview.OVERVIEW_ARTICLE.read_text(encoding="utf-8")
    assert "RECENT_LEAD" not in template
    assert not hasattr(overview_sections, "recent_lead")
    assert not hasattr(overview_sections, "lead_result")


def _intro(page: str) -> str:
    """The homepage's two-paragraph problem statement, before the shared atlas."""
    return (
        page.split('id="the-problem"', 1)[1]
        .split("</h1>", 1)[1]
        .split('<h2 id="the-atlas-of-square-packings"', 1)[0]
    )


def _recent_prose(page: str) -> str:
    """Any prose between the Recent Major Results heading and its preview."""
    section = page.split('id="recent-results"', 1)[1].split("<h2", 1)[0]
    return section.split("</h2>", 1)[1].split('<div class="site-wide">', 1)[0].strip()


#: One formula as kpress writes it: the TeX for KaTeX, then its MathML.
_KPRESS_MATH = re.compile(
    r'<span class="kpress-math [^>]*><span class="kpress-math-render"[^>]*>'
    r"\\\((.*?)\\\)</span>.*?</math></span></span>",
    re.DOTALL,
)


def _rendered_text(markup: str) -> str:
    """Rendered prose as its words, with each formula's semantic source once."""

    class Prose(HTMLParser):
        def __init__(self) -> None:
            super().__init__()
            self.words: list[str] = []
            self.formula: list[str] = []
            self.math_depth = 0
            self.semantic_depth = 0

        def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
            found = dict(attrs)
            if tag == "span" and "kpress-math" in (found.get("class") or "").split():
                self.math_depth = 1
                self.formula = []
            elif tag == "span" and self.math_depth:
                self.math_depth += 1
            if tag == "span" and "kpress-math-semantic" in (found.get("class") or "").split():
                self.semantic_depth = self.math_depth

        def handle_endtag(self, tag: str) -> None:
            if tag == "span" and self.math_depth:
                if self.semantic_depth == self.math_depth:
                    self.semantic_depth = 0
                self.math_depth -= 1
                if not self.math_depth:
                    self.words.append("$" + "".join(self.formula) + "$")

        def handle_data(self, data: str) -> None:
            if self.semantic_depth:
                self.formula.append(data)
            elif not self.math_depth:
                self.words.append(data)

    parser = Prose()
    parser.feed(markup)
    return " ".join("".join(parser.words).split())


def _markdown_text(markdown: str) -> str:
    """Markdown's prose and formula semantics, comparable with prepared HTML."""
    from kpress.format.markdown import parse_markdown  # noqa: PLC0415

    return _rendered_text(parse_markdown(markdown, title="Expected prose").html)


def _template_paragraphs(section: str) -> list[str]:
    """A section of the overview's template after its heading, as its paragraphs."""
    prose = re.sub(r"<!--.*?-->", "", section, flags=re.DOTALL)
    return [" ".join(part.split()) for part in prose.split("\n\n") if part.strip()]


#: README's `project-intro` block, from the owner's 2026-10-03 text (`think-8lyq`),
#: with wording reviewed on 2026-10-11. It retains the
#: question after a colon, the lower bound glossed as a size below which no packing can
#: exist, and an example of each bound at $n = 29$, the case's current bounds as the
#: record reports them (the owner, 2026-10-03: "make the examples current"), each
#: written as the record writes it, with $\le$ and $\ge$. The lower is called reported,
#: the field `test_the_intros_examples_are_the_records` compares it with: when this was
#: written Hosono's certificate was not yet replayed here and stood at V0/C0, so "proved"
#: alone would have put a reported bound in a verified one's place. Its 6 October
#: certificate (T-108) is replayed here at V3/C3, so both lanes now hold 5.81, and the
#: word stays the owner's.
PROBLEM_STATEMENT = (
    (
        "The square packing problem is a simple and long-standing problem in geometry: "
        "what is the size of the smallest square that can hold $n$ unit squares, where "
        "the squares are free to rotate but cannot overlap? The side length of that "
        "smallest square is written $s(n)$."
    ),
    (
        "The value of $s(n)$ remains unknown for most $n$. In many cases, $s(n)$ is known "
        "only to lie between an upper bound "
        "(the size of the enclosing square for the tightest packing ever discovered, such "
        "as $s(29) \\le 5.934$) and a lower bound (a size below which it is proved that no "
        "packing can exist, such as the reported $s(29) \\ge 5.93383346267692$)."
    ),
)


def test_the_intros_examples_are_the_records() -> None:
    """The introduction's two examples are case 29's current bounds: its lower example
    is the reported lower bound, Hosono's 5.79 of 2026-09-28 when this was written,
    its 2319/400 = 5.7975 of 1 October (T-074) after it, its 581/100 = 5.81 of 6 October
    (T-108) after that, and its fine-net 291/50 = 5.82 (T-132, confirmed on 4 November)
    since, and its upper example is the reported upper bound rounded
    up, which also stands at or above the verified ceiling, so it is itself a proved
    ceiling. A new bound at $n = 29$ that leaves an example stale fails here rather
    than on the page."""
    from devtools import overview_data, site_documents  # noqa: PLC0415

    block = site_documents.intro_block(site_documents.README.read_text(encoding="utf-8"))
    upper = Decimal(re.findall(r"\$s\(29\) \\le ([\d.]+)\$", block)[0])
    lower = Decimal(re.findall(r"\$s\(29\) \\ge ([\d.]+)\$", block)[0])
    case = overview_data.load().cases[29]
    reported_upper = Decimal(case["reported_upper_bound"]["value"])
    ceiling = Decimal(case["verified_upper_bound"]["value"])
    assert max(reported_upper, ceiling) <= upper < reported_upper + Decimal("0.001")
    assert lower == Decimal(case["reported_lower_bound"]["value"])


def test_the_overview_opens_with_the_owners_two_paragraphs(page: str) -> None:
    from devtools import site_documents  # noqa: PLC0415

    intro = _intro(page)
    assert len(re.findall(r"<p>", intro)) == 2
    text = _rendered_text(intro)
    assert text == _markdown_text(" ".join(PROBLEM_STATEMENT))
    assert "data-kpress-math-error" not in intro
    assert 'data-kpress-math-rendered="true"' in intro
    assert "T-" not in text
    assert site_documents.OVERVIEW_INTRO_OPEN not in page
    assert 'class="site-project-card"' not in page
    readme = site_documents.README.read_text(encoding="utf-8")
    assert (
        site_documents.intro_block(readme)
        == site_documents.shared_blocks(readme)["project-intro"]
    )


def test_recent_major_results_opens_with_preview_then_recent_and_archive_actions(
    page: str,
) -> None:
    section = page.split('id="recent-results"', 1)[1].split("<h2", 1)[0]
    assert '<h2 id="recent-results" class="site-title">Results</h2>' in page
    assert _recent_prose(page) == ""
    assert "Recent progress, with each result linked to its complete record." not in page
    assert _asset_tag(render_overview.HOMEPAGE_CSS) in page
    order = [
        section.index(_recent_table(page)),
        section.index('href="results.html#all-results"'),
    ]
    assert order == sorted(order)
    assert "data-filter=" not in section
    assert "site-ladders" not in section
    assert "site-recent-scope" not in section


def test_recent_preview_headlines_link_to_their_canonical_result_pages(page: str) -> None:
    rows = re.findall(
        r'<tr data-result="([^"]+)"[^>]*>(.*?)</tr>', _recent_table(page), re.DOTALL
    )
    assert 0 < len(rows) <= overview_sections.RECENT_LIMIT
    for result_id, row in rows:
        headline = row.split('<td class="site-col-result"', 1)[1].split("</td>", 1)[0]
        assert f'<a href="result/{result_id}.html">' in headline


#: About's narrative paragraphs and the shared result invitation. The contribution
#: list is checked separately, with every credit and verification qualification.
SITE_STATEMENT = (
    (
        "Work on the square packing problem has exploded in the summer of 2026 thanks to "
        "AI-powered research efforts."
    ),
    "Contributions include:",
    (
        "Other new results are tabulated on the Results Table. "
        "See the Contributor Profiles for credited contributors and authors."
    ),
    (
        "This project now independently tabulates all known new results and does "
        "AI-assisted verification of the proofs and certificates behind them, to "
        "encourage open collaboration on open questions and formalizations of current "
        "proofs."
    ),
    (
        "If you have new results or know of newer results, please file an issue to "
        "report them, including what name you wish to be used for credits. Agents will "
        "validate, tabulate, and cite your work once it is a confirmed record."
    ),
    "We also have a group chat. Contact ojoshe if you wish to join.",
)

#: About's closing paragraph: the group-chat invitation of `SITE_STATEMENT`, its link
#: text naming the platform so that it stays the X account rather than the profile.
ABOUT_GROUP_CHAT = "We also have a group chat. Contact ojoshe on X if you wish to join."


def test_home_invitation_leads_to_the_complete_contribution_instructions(
    page: str, report: str
) -> None:
    home_section = page.split('id="report-your-results"', 1)[1].split("<h2", 1)[0]
    about_section = report.split('id="report-your-results"', 1)[1].split("</article>", 1)[0]
    assert 'href="report.html">Report a Result' in home_section
    assert f'href="{render_overview.NEW_ISSUE_URL}"' in about_section
    assert "what name you wish to be used for credits" in _rendered_text(about_section)
    assert "what name you wish to be used for credits" not in _rendered_text(home_section)
    # The group-chat invitation is on Home, About and the report page alike (the owner,
    # 2026-10-23).
    for section in (home_section, about_section):
        assert "We also have a group chat." in _rendered_text(section)
        assert 'href="https://x.com/ojoshe"' in section
    assert page.index('id="recent-results"') < page.index('id="report-your-results"')
    assert page.index('id="papers"') < page.index('id="report-your-results"')


def test_the_sites_own_statement_follows_readmes_introduction(
    about: str, results: str, report: str
) -> None:
    """About keeps the credited highlights and qualifies both seventeen-square proofs.
    Every named result keeps its source, attribution, and verification claims; the
    contribution invitation retains the owner's two paragraphs."""
    narrative = about.split("</h1>", 1)[1].split("</div>", 1)[0]
    contribution = report.split("</h1>", 1)[1].split('<p class="site-action-row', 1)[0]
    assert len(re.findall(r"<p>", narrative)) == 5
    assert len(re.findall(r"<p>", contribution)) == 2
    items = re.findall(r"<li>(.*?)</li>", narrative, re.DOTALL)
    assert len(items) == 6
    narrative_paragraphs = re.findall(r"<p>(.*?)</p>", narrative, re.DOTALL)
    assert [_rendered_text(paragraph) for paragraph in narrative_paragraphs] == [
        *(_markdown_text(text) for text in SITE_STATEMENT[:4]),
        ABOUT_GROUP_CHAT,
    ]
    assert [_rendered_text(item) for item in items] == [
        _markdown_text(
            "Joshua Levy began the Squares Project in August 2026 with new lower bounds "
            "for $n = 11, 17, 18, 19, 20$ and other low values."
        ),
        _markdown_text(
            "Marc Leonard Overbeck\u2019s certified lower bound of $31/8$ for eleven squares."
        ),
        "Manasseh Ahmed\u2019s proof of optimality for eleven squares.",
        _markdown_text(
            "Independently, Evan Daniel has proved the optimality of an infinite family, "
            r"$s(k^2 - 3) = k$ for every $k \ge 6$, along with exact values at "
            "21, 32, 45 and 60 squares."
        ),
        (
            "Marc Leonard Overbeck\u2019s candidate proof for seventeen squares, "
            "reported and unverified here (V0/C1)."
        ),
        (
            "Oscar Fitzharding\u2019s Lean proof report for seventeen squares, "
            "recorded at V3/C1 based on the inspected source build. Independent "
            "confirmation of the complete build is pending."
        ),
    ]
    text = _rendered_text(narrative)
    for claim in (
        "Work on the square packing problem has exploded",
        "Joshua Levy",
        "Marc Leonard Overbeck",
        "Manasseh Ahmed",
        "Evan Daniel",
        "Oscar Fitzharding",
        "Independently",
        "AI-assisted verification",
    ):
        assert claim in text, claim
    founder = '<a href="https://x.com/ojoshe" target="_blank" rel="noopener noreferrer">'
    for address, label in (
        ("profiles/joshua-levy.html", "Joshua Levy"),
        ("profiles/marc-leonard-overbeck.html", "Marc Leonard Overbeck"),
        ("profiles/manasseh-ahmed.html", "Manasseh Ahmed"),
        ("profiles/evan-daniel.html", "Evan Daniel"),
        ("papers/n11-lower-bounds-explainer.html", "new lower bounds"),
        ("papers/n11-threshold-bound-review.html", "certified lower bound of $31/8$"),
        ("papers/n11-optimality-review.html", "proof of optimality"),
        ("cases/11.html", "eleven squares"),
        ("results.html#t-064", "an infinite family"),
        ("verification.html#verification-ladders", "AI-assisted verification"),
        ("results.html", "Results Table"),
        (
            "news.html#changelog-entry-overbeck-n17-candidate-proof",
            "candidate proof for seventeen squares",
        ),
        (
            "news.html#changelog-entry-fitzharding-n17-reported-proof",
            "Lean proof report for seventeen squares",
        ),
        *((f"cases/{n}.html", str(n)) for n in (21, 32, 45, 60)),
    ):
        linked = re.search(
            rf'<a\b[^>]*href="{re.escape(address)}"[^>]*>(.*?)</a>', narrative, re.DOTALL
        )
        assert linked is not None, address
        assert _rendered_text(linked[1]) == _markdown_text(label), address
    paragraphs = re.findall(r"<p>(.*?)</p>", contribution, re.DOTALL)
    assert [_rendered_text(paragraph) for paragraph in paragraphs] == [
        _markdown_text(text) for text in SITE_STATEMENT[-2:]
    ]
    assert 'id="t-064"' in results
    # The register's own facts, as the sentences state them.
    by_id = {r.id: r for r in overview_data.load().results}
    groups = dict(OTHERS)
    assert by_id["T-060"].credit.startswith("Ahmed after Levy")
    assert by_id["T-060"].group == groups["builds-on-project"]
    assert by_id["T-037"].credit.startswith("Overbeck")
    assert by_id["T-037"].group == groups["builds-on-project"]
    exact = {"T-064": None, "T-052": [21], "T-051": [32], "T-053": [45], "T-062": [60]}
    for result, n_values in exact.items():
        record = by_id[result].record
        assert by_id[result].credit.startswith("Daniel"), result
        assert by_id[result].group == groups["independent"], result
        assert record["kind"] == "optimality", result
        assert int(record["verification"][1:]) >= 3, result
        assert int(record["confirmation"][1:]) >= 3, result
        assert n_values is None or record["scope"]["n_values"] == n_values, result
    assert "s(k^2 - 3) = k for every integer k >= 6" in by_id["T-064"].record["claim"]
    assert "Evan Daniel" in by_id["T-064"].record["claim"]
    for score in ("S4", "S5"):
        assert score not in " ".join(SITE_STATEMENT), score
    assert "all proofs" not in " ".join(SITE_STATEMENT)
    assert 'id="verification-ladders"' not in about
    assert render_overview.NEW_ISSUE_URL == (
        "https://github.com/jlevy/squares/issues/new?template=result-registration.md"
    )
    assert re.search(
        rf'<a href="{re.escape(render_overview.NEW_ISSUE_URL)}"[^>]*>file an issue</a>',
        paragraphs[0],
    )
    assert f"{founder}ojoshe</a>" in paragraphs[1]
    # About carries the group-chat invitation too, restored at the owner's request of
    # 2026-10-23. Its link stays the X account: an anchor reading only a personal label
    # ("ojoshe") would be rewritten to the profile by `profile_links`.
    assert f"{founder}ojoshe on X</a>" in narrative_paragraphs[-1]
    # Formal proofs are invited, not claimed.
    assert "formally" not in " ".join(SITE_STATEMENT).lower()


def test_the_project_statements_case_links_land_on_case_records(
    case_pages: dict[str, str],
) -> None:
    """The four cases named in the project statement have rendered records."""
    for n in (11, 21, 32, 45):
        assert render_case_pages.case_url(n) in case_pages, n


def test_the_changelog_page_carries_the_whole_history_and_news_sends_a_reader_to_it(
    rendered: Callable[[str], str],
) -> None:
    """The retained history is a page of its own, every entry at every significance, each
    with the GitHub issues and pull requests behind it; News shows the S3 and above
    stories and closes with a button to that page (the owner, 26 October 2026). The
    bookmarks News keeps without showing them lead there rather than to `CHANGELOG.md`
    on GitHub."""
    from devtools import render_changelog  # noqa: PLC0415

    document = render_changelog.load()
    changelog = rendered(render_changelog.CHANGELOG_PAGE)
    news = rendered("news.html")
    assert '<h1 id="changelog" class="site-title">Changelog</h1>' in changelog, (
        "the article owns the bookmark"
    )
    assert changelog.count('id="changelog"') == 1
    stories = {entry["id"] for entry in render_changelog.news_entries(document)}
    retained = {entry["id"] for entry in document["entries"]}
    assert stories < retained, "a page of every entry is more than the stories"
    for identifier in retained:
        assert f'id="{render_changelog.entry_anchor(identifier)}"' in changelog, identifier
    for day in {entry["date"] for entry in document["entries"]}:
        assert f'id="changelog-date-{day}"' in changelog, day
    issues = {number for entry in document["entries"] for number in entry.get("issues", ())}
    pulls = {number for entry in document["entries"] for number in entry["pull_requests"]}
    assert issues
    assert pulls
    for number in issues:
        assert f'href="{document["repository"]}/issues/{number}"' in changelog, number
    for number in pulls:
        assert f'href="{document["repository"]}/pull/{number}"' in changelog, number
    # News keeps its own cards and sends a reader on for the rest.
    assert sorted(re.findall(r'data-news-entry="([^"]+)"', news)) == sorted(stories)
    assert f'href="{render_changelog.CHANGELOG_PAGE}">Changelog' in news
    for anchor, target in render_changelog.news_forward_targets(document).items():
        assert f'id="{anchor}" href="{target}" data-news-target' in news, anchor
    assert "CHANGELOG.md#" not in news


def test_the_full_project_statement_lives_on_about_and_the_card_keeps_its_anchor(
    page: str, about: str
) -> None:
    heading = '<h1 id="the-squares-project" class="site-title">The Squares Project</h1>'
    assert about.count(heading) == 1
    assert re.findall(r'<h1\b[^>]*\bid="([^"]+)"', about) == [
        "the-squares-project",
    ]
    assert all('class="site-title"' in tag for tag in re.findall(r"<h1\b[^>]*>", about))
    assert re.search(r"<h2\b", about) is None
    assert 'id="changelog" href="changelog.html#changelog" data-news-target' in about
    assert "data-news-entry=" not in about
    assert '<a id="news"></a>' in about
    following = about.split(heading, 1)[1].lstrip()
    assert following.startswith(
        '<div class="site-profile-full-names">\n<p>Work on the square packing problem'
    )
    assert "Work on the square packing problem has exploded" not in page
    assert page.count('id="the-squares-project"') == 0
    assert 'href="about.html"' in page
    assert re.search(r'<h[1-6][^>]*id="profiles"', about) is None
    assert 'id="profiles" href="profiles/index.html"' in about
    assert 'class="site-action" href="profiles/index.html"' not in about
    home_preview = page.split('<h1 id="profiles" class="site-title">Profiles</h1>', 1)[1]
    home_preview = home_preview.split('<h1 id="squares-project-documentation"', 1)[0]
    assert "site-contributor-list" not in home_preview
    assert "profiles/manasseh-ahmed.html" not in home_preview
    assert "We track contributors and the authors cited" in home_preview
    assert 'href="profiles/index.html">All Profiles' in home_preview


def test_the_project_is_named_the_squares_project_wherever_it_is_named(
    page: str, documentation: str, rendered: Callable[[str], str]
) -> None:
    """The project's formal name is The Squares Project (the owner, 2026-10-01, in place
    of The Square Packing Project of earlier that day), and no page of the site calls it
    anything else in its own words: the README's title and its card, the closing
    section's heading, which carries its own fragment, and the sentence under it. Other
    Square Packing Projects, the plural, names other people's projects, and The Square
    Packing Problem the subject; neither is this project's name."""
    from devtools import site_documents  # noqa: PLC0415
    from devtools.paper_structure import parse  # noqa: PLC0415

    heading = (
        '<h1 id="squares-project-documentation" class="site-title">Project Documentation</h1>'
    )
    assert documentation.count(heading) == 1
    section = documentation.split(heading, 1)[1]
    intro = parse(section).find_all(cls="site-navigation-copy")[0]
    assert "Squares Project" in intro.text()
    readme = site_documents.README.read_text(encoding="utf-8")
    assert readme.startswith("# The Squares Project\n")
    # README's page is named for the file in its tab, since the project's name follows
    # it there as it does every page's name, and the overview's title is that name alone.
    assert "<title>README · The Squares Project</title>" in rendered("readme.html")
    assert "<title>The Squares Project</title>" in page
    labels = [label for _, label, _ in overview_sections.DOCUMENTS]
    assert labels[0] == "The Squares Project"
    for name in (
        "index.html",
        "documentation.html",
        "papers.html",
        "atlas.html",
        "readme.html",
        "visualize.html",
    ):
        text = re.sub(r"<(script|style)\b.*?</\1>", "", rendered(name), flags=re.DOTALL)
        text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
        assert not re.search(r"square packing project(?!s)", text, flags=re.IGNORECASE), name


def _the_central_case() -> re.Pattern[str]:
    """The framing the owner refused on 2026-09-30, as `site_documents` holds README's
    shared blocks to it: eleven squares is a central case, never the central one."""
    from devtools import site_documents  # noqa: PLC0415

    return site_documents.THE_CENTRAL_CASE


@pytest.mark.parametrize(
    "path",
    [
        render_overview.REPO / "README.md",
        render_overview.OVERVIEW_ARTICLE,
        render_overview.TEMPLATES / "paper-design.md",
        render_overview.PACKING / "devtools" / "render_overview.py",
    ],
    ids=lambda path: path.name,
)
def test_no_case_is_called_the_central_one(path: Path) -> None:
    """The project covers square packing at every n. "A central case" may be said of
    eleven squares; "the central case", "its central case" and "the central open case"
    may not, in README, the overview's template, the design notes or this renderer."""
    pattern = _the_central_case()
    found = pattern.findall(path.read_text(encoding="utf-8"))
    assert not found, f"{path.name}: {found}"
    assert not pattern.search("a central case, and a central open case")
    for phrase in ("the central case", "Its central\ncase", "the central open case"):
        assert pattern.search(phrase), phrase


def card_text(fragment: str) -> str:
    """A card's semantic text, with mathematical operators in the source's notation."""
    text = _rendered_text(fragment).replace("$", "")
    text = re.sub(r"\s*([=<>])\s*", r" \1 ", text)
    return text.replace("≥", r" \ge ").replace("≤", r" \le ").replace("…", r"\ldots")


EXPLAINER_TITLE = "New Lower Bounds for Square Packing for n = 11"
EXPLAINER_NOTE = (
    "How weighted points and 2-of-3 threshold atoms prove T-018, T-025 and T-026, "
    "s(11) \\ge 3.8264\\ldots, with interactive figures."
)


def papers_article(papers: str) -> str:
    """The Papers page's article: its introduction and its cards."""
    return papers.split("<article", 1)[1].split("</article>", 1)[0]


def test_the_explainer_card_says_what_the_explainer_now_is(papers: str, results: str) -> None:
    """The explainer proves the earlier, simpler lower bounds, so its card is titled as
    the owner put it and described in the series plan's line for Part I, `n = 11` and
    the bound set as math. The Papers card is the link to the explainer, so it holds
    no other; T-060, the optimality proof since registered, is
    linked from the Papers page's introduction. The wording stays within T-060's rungs:
    proved, never formally."""
    value, note = _page_card_parts(papers, overview_sections.LOWER_BOUNDS_PAPER)
    article = papers_article(papers)
    assert card_text(value) == EXPLAINER_TITLE
    assert card_text(note) == EXPLAINER_NOTE
    assert "kpress-math" in value
    assert "kpress-math" in note
    assert "formal" not in card_text(value + note).lower()
    assert '<a href="results.html#t-060">T-060</a>' in article
    assert 'id="t-060"' in results


#: What a popover card and its popover are made of, none of which the Papers page's
#: article holds: its cards are plain same-tab links.
POPOVER_MARKUP = (
    "pop-paper-",
    "popovertarget",
    " popover",
    "site-popover",
    "<iframe",
    "view=embed",
    "<button",
    'target="_blank"',
)


def test_the_papers_page_holds_one_large_card_for_each_paper(
    papers: str,
) -> None:
    """`papers.html` has one large card per paper, followed by PDF cards, in the order of
    the one list that defines them (`overview_sections.PAPERS`), so a new paper is one
    entry there. A paper is a full page the site serves, so its card is the link itself
    and goes there in the same tab: an `<a href>` with
    the page icon (`data-go="page"`), no popover, no framed preview and no new tab.
    Its shared case and contributor overlays enhance ordinary links outside the cards."""
    page = papers
    paper_specs = overview_sections.PAPERS
    assert [paper.href for paper in paper_specs] == [
        "papers/n11-lower-bounds-explainer.html",
        "papers/n11-threshold-bound-review.html",
        "papers/n11-optimality-review.html",
        "papers/square-packing-methods-survey.html",
        "tutorial.html",
        "tutorial-advanced.html",
    ]
    assert [paper.label for paper in paper_specs] == [
        "Part I",
        "Part II",
        "Part III",
        "Methods tutorial",
        "Tutorial",
        "Advanced tutorial",
    ]
    assert [paper.href for paper in paper_specs[:-2]] == [
        render_overview.paper_path(record.slug) for record in render_overview.PAPERS
    ]
    assert {paper.size for paper in paper_specs} == {"large"}
    paper_hrefs = {paper.href for paper in paper_specs}
    cards = [card for card in _page_cards(page) if card[0] in paper_hrefs]
    displayed_papers = paper_specs[:-2]
    assert [href for href, _, _ in cards] == [paper.href for paper in displayed_papers]
    assert len(re.findall(r'class="site-card[ "]', page)) == (len(render_overview.PAPERS))
    for (href, tag, body), paper in zip(cards, displayed_papers, strict=True):
        assert href in render_overview.SITE_PAGES, href
        assert tag == ' data-go="page" data-card-size="large"', href
        assert f'<span class="site-card-label">{paper.label}</span>' in body, href
        value, note = _page_card_parts(page, href)
        assert card_text(value) == paper.title, href
        # A formula in a description reads here as its TeX, so its opening words are held.
        assert card_text(note).startswith(paper.description[:32]), href
    article = papers_article(page).split('id="pdfs"', 1)[0]
    for markup in POPOVER_MARKUP:
        if markup == 'target="_blank"':
            continue  # Contributor citations are external; paper cards stay same-tab.
        assert markup not in article, markup
    programs = (
        render_overview.THEME_SCRIPT,
        render_overview.HEADROOM_SCRIPT,
        render_overview.TOOLTIP_SCRIPT,
        render_overview.ARTICLE_LOADER_SCRIPT,
        render_overview.POPOVER_SCRIPT,
        render_overview.CASE_POPOVER_SCRIPT,
    )
    tags = [_asset_tag(program, "papers.html") for program in programs]
    assert all(page.count(tag) == 1 for tag in tags)
    assert [page.index(tag) for tag in tags] == sorted(page.index(tag) for tag in tags)
    for selector in ("data-case-popover",):
        assert page.count(selector) == 1
        assert page.index(selector) < page.index(
            _asset_tag(render_overview.POPOVER_SCRIPT, "papers.html")
        )
    for program in (render_overview.TABLE_SCRIPT, render_overview.ROW_POPOVER_SCRIPT):
        assert _asset_tag(program, "papers.html") not in page
    assembled = site_renders.served("papers.html")
    for program in programs:
        assert program.read_text(encoding="utf-8") in assembled


def test_a_papers_card_holds_no_link_so_the_introduction_links_what_it_names(
    papers: str,
) -> None:
    """A paper's card is the link to its paper, and a link holds no other. What the
    descriptions name, the three parts of the series and the rows of T-037 and T-060, is
    linked from the page's introduction instead, above the cards. A paper's entry is its
    address, label, title, description and size, with no links of its own."""
    assert overview_sections.Paper._fields == (
        "href",
        "label",
        "title",
        "description",
        "size",
    )
    explainer = overview_sections.EXPLAINER
    assert explainer is overview_sections.PAPERS[0]
    assert explainer.href == overview_sections.LOWER_BOUNDS_PAPER
    assert overview_sections.THRESHOLD_REVIEW is overview_sections.PAPERS[1]
    article = papers_article(papers)
    paper_section = article.split('<h1 id="papers"', 1)[1]
    introduction, cards = paper_section.split('<div class="site-cards-frame', 1)
    assert re.findall(r'<a\b[^>]*href="([^"]+)"[^>]*>([^<]+)</a>', introduction) == [
        (overview_sections.LOWER_BOUNDS_PAPER, "Part I"),
        (overview_sections.THRESHOLD_BOUND_PAPER, "Part II"),
        ("profiles/marc-leonard-overbeck.html", "Marc Leonard Overbeck"),
        ("results.html#t-037", "T-037"),
        (overview_sections.OPTIMALITY_PAPER, "Part III"),
        ("profiles/manasseh-ahmed.html", "Manasseh Ahmed"),
        ("results.html#t-060", "T-060"),
        ("papers/square-packing-methods-survey.html", "How Record Square Packings Are Found"),
    ]
    for body in re.findall(r"<a\b[^>]*>(.*?)</a>", cards, re.DOTALL):
        assert "<a" not in body


def test_the_papers_page_says_what_each_paper_is(papers: str, tutorials: str) -> None:
    """Papers and Tutorials each carry their substantive catalogue and descriptions."""
    explainer = overview_sections.LOWER_BOUNDS_PAPER
    value, note = _page_card_parts(papers, explainer)
    assert card_text(value) == EXPLAINER_TITLE
    assert card_text(note) == EXPLAINER_NOTE

    value, note = _page_card_parts(tutorials, "tutorial.html")
    assert card_text(value) == "Square Packing from First Principles"
    assert card_text(note) == (
        "The problem, bounds, small examples, and how to read a packing result."
    )
    value, note = _page_card_parts(tutorials, "tutorial-advanced.html")
    assert card_text(value) == "Square Packing, Search, and Proof"
    assert card_text(note) == (
        "Linear programs, exact certificates, search, regularization, "
        "and global optimality proofs."
    )
    tutorial_section = tutorials.split('<h1 id="tutorial"', 1)[1]
    assert [href for href, _, _ in _page_cards(tutorials)] == [
        "tutorial.html",
        "tutorial-advanced.html",
    ]
    for href in ("tutorial.html", "tutorial-advanced.html"):
        assert f'href="{href}"' in tutorial_section
    assert explainer in {href for href, _, _ in _page_cards(papers)}
    assert not {"tutorial.html", "tutorial-advanced.html"} & {
        href for href, _, _ in _page_cards(papers)
    }


def test_the_optimality_papers_card_says_what_t060s_rungs_allow(
    register: list[dict], papers: str
) -> None:
    """The optimality paper is Part III, the third card: served where its renderer writes
    it, titled as its renderer titles it, and described as explaining
    the proof of T-060 in the words T-060's rungs allow, V3 and C3: a proof, never a
    formal one. The card is the link to the paper, in the same tab."""
    from devtools import render_n11_optimality_review as renderer  # noqa: PLC0415

    paper = overview_sections.PAPERS[2]
    assert paper.href == overview_sections.OPTIMALITY_PAPER == renderer.SITE_PATH
    assert paper.href in render_overview.SITE_PAGES
    assert paper.title == renderer.TITLE
    assert paper.title == "A Review of the Optimality Proof of the Trump Packing of 11 Squares"
    section = papers_article(papers)
    assert re.findall(r'<a class="site-card site-card-link" href="([^"]+)"', section) == [
        item.href for item in overview_sections.PAPERS if item.href.startswith("papers/")
    ]
    assert paper.href in section
    value, note = _page_card_parts(papers, paper.href)
    assert card_text(value) == paper.title
    text = card_text(note)
    assert text.startswith("Explains Manasseh Ahmed\u2019s proof that Trump\u2019s packing")
    assert "(T-060)" in text
    assert "is optimal" in text
    assert "s(11) = 3.8770835" in text
    assert "kpress-math" in note
    assert "formal" not in text.lower()
    t060 = next(r for r in register if r["id"] == "T-060")
    assert (t060["verification"], t060["confirmation"]) == ("V3", "C3")


def test_the_papers_page_introduces_the_papers_within_t060s_rungs(
    register: list[dict], papers: str
) -> None:
    """The linked series credits its proof sources and preserves T-060's V3/C3 scope.

    The methods tutorial names its retained-record figures. The template belongs to
    the reader tier, so a result absent from the register is refused.
    """
    from devtools import check_results  # noqa: PLC0415

    article = papers_article(papers)
    text = card_text(article)
    assert re.search(r"<h1\b[^>]*>Papers</h1>", article)
    assert '<a href="results.html#t-060">T-060</a>' in article
    assert f'<a href="{overview_sections.OPTIMALITY_PAPER}">Part III</a>' in article
    assert "machine-checked proof" in text
    assert "packing of eleven squares is optimal" in " ".join(text.split())
    assert "review record is pending" in text
    assert "Manasseh Ahmed" in text
    assert f'<a href="{overview_sections.THRESHOLD_BOUND_PAPER}">Part II</a>' in article
    assert "figures drawn from published record packings" in " ".join(text.split())
    assert "formal" not in text.lower()
    t060 = next(r for r in register if r["id"] == "T-060")
    assert (t060["verification"], t060["confirmation"]) == ("V3", "C3")
    assert render_overview.PAPERS_ARTICLE in check_results.READER_TIER
    assert render_overview.PAPERS_ARTICLE in render_overview.RENDER_INPUTS


def test_the_status_filter_offers_each_status_a_result_has(
    results: str, overview: overview_data.Overview
) -> None:
    """Status offers All, then each status some result has, in the workflow's order,
    each under its own word. Superseded is no status: the checkbox beside it asks that."""
    tools = re.search(r'<select data-filter="status">(.*?)</select>', results, re.DOTALL)
    assert tools
    offered = re.findall(r'<option value="([^"]*)"[^>]*>([^<]+)</option>', tools.group(1))
    present = {result.status for result in overview.results}
    assert offered[0] == ("", "All")
    assert offered[1:] == [
        (status, status) for status in result_status.STATUSES if status in present
    ]
    assert "superseded" not in dict(offered)
    assert '<select data-filter="standing">' not in results


def test_the_survey_counts_are_the_frontier_pages(page: str) -> None:
    """The survey's four counts are the Frontier page's since 2026-10-02
    (`test_the_frontier_page_opens_with_the_surveys_account`); the homepage states no
    count of cases and names no sentence of them."""
    assert not hasattr(overview_sections, "survey_counts")
    text = re.sub(r"<[^>]+>", "", page)
    assert "have a lower bound published or proved since" not in text
    assert "SURVEY_COUNTS" not in render_overview.OVERVIEW_ARTICLE.read_text(encoding="utf-8")


def test_a_reported_bound_is_a_row_of_the_results_table_and_no_block_of_its_own(
    page: str, results: str, verification: str, overview: overview_data.Overview
) -> None:
    """Every recent case whose reported lower bound says more than its verified one is
    carried by register entries, and each of those is a row of both tables with its
    status. The overview lists no case of them on its own; the Verification guide, where the
    statuses are defined, says how many results are not yet confirmed, each count the
    link to those rows (think-d04u; on the results page since 2026-10-02)."""
    waiting = [row for row in overview.recent if row.shows_reported]
    assert waiting
    carrying = {
        entry for row in waiting for entry in re.findall(r"T-\d{3}", row.reported.results)
    }
    assert carrying
    recent = _recent_table(page)
    by_id = {result.id: result for result in overview.results}
    for entry in sorted(carrying):
        chip = overview_sections.status_chip(by_id[entry].status)
        assert chip in _row(results, entry), entry
        if f'data-result="{entry.lower()}"' in recent:
            assert chip in _recent_row(recent, entry), entry
    # n = 11 reports T-060 rounded, and T-060 is verified: nothing awaits (think-pd2g).
    assert 11 not in [row.n for row in waiting]
    for gone in ("site-replay", "awaiting replay", 'id="replay-n-', "pop-replay-n-"):
        assert gone not in page, gone
    assert not hasattr(overview, "awaiting_replay")
    assert not hasattr(overview_sections, "awaiting_replay")
    sentence = overview_sections.status_counts(overview)
    held = Counter(result.status for result in overview.results)
    opening = f"Of the {len(overview.results)} results, {held['confirmed']} are confirmed"
    assert opening in sentence
    assert sentence.endswith(".")
    assert "this table shows" not in sentence
    for status, count in held.items():
        link = f"[{count} {status}](results.html?status={status})"
        assert (link in sentence) is (status != "confirmed"), status
        if status != "confirmed":
            linked = f'<a href="results.html?status={status}">{count} {status}</a>'
            assert linked in verification
            assert linked not in page
    # It stands where the statuses are defined, between their definitions and the rule
    # that the status is never set by hand.
    prose = verification.split('id="status-and-supersession"', 1)[1]
    text = _rendered_text(prose)
    assert text.index("a known defect remains open") < text.index(opening)
    assert text.index(opening) < text.index("Status follows the confirmation rung")
    assert opening not in _rendered_text(page)


def test_results_by_others_show_their_publication_date(
    results: str, overview: overview_data.Overview
) -> None:
    for result in overview.results:
        row = _row(results, result.id)
        attribution = result.record.get("attribution")
        if attribution:
            published = str(attribution["published"])
            assert result.dated == ("published", published)
            date_text = _seen(
                row.split('<td class="site-col-date"', 1)[1]
                .split("</td>", 1)[0]
                .split(">", 1)[1]
            )
            assert date_text == f"{published} published"
        else:
            assert result.dated[0] == "established"
    recent = overview_sections.recent_table(overview)
    dates = re.findall(
        r'([\d-]+)(?:</span>)? <span class="site-date-kind">(\w+)</span></td>', recent
    )
    assert dates
    assert [d for d, _ in dates] == sorted((d for d, _ in dates), reverse=True)
    assert dates == [(result.dated[1], result.dated[0]) for result in _recent_entries(overview)]


def test_both_tables_of_results_have_the_same_columns(
    page: str, results: str, overview: overview_data.Overview
) -> None:
    """Both tables use the same row schema and ordinary links to complete result pages."""
    table = overview_sections.results_table(overview)
    recent = overview_sections.recent_table(overview)
    head = overview_sections.result_head()
    assert table.count(head) == recent.count(head) == 1
    classes = re.compile(r'<td class="([^"]+)"')
    placed = re.compile(r'^<tr (?:id|data-result)="(t-\d+)"([^>]*?)(?: hidden)?>')
    wiring = re.compile(
        r' (?:data-row-popover="pop-result-t-\d+"'
        r'|data-result-row="t-\d+" data-result-href="result/t-\d+\.html")'
    )
    for result in _recent_entries(overview):
        here = _row(table, result.id)
        there = _recent_row(recent, result.id)
        assert classes.findall(here) == classes.findall(there)
        assert wiring.sub("", placed.sub(r'<tr key="\1"\2>', here)) == wiring.sub(
            "", placed.sub(r'<tr key="\1"\2>', there)
        )
        assert f'href="result/{result.id.lower()}.html"' in here
        assert f'data-result-row="{result.id.lower()}"' in here
        assert f'data-result-href="result/{result.id.lower()}.html"' in here
        assert "<dt>" not in here
        target = f"pop-result-{result.id.lower()}"
        assert "data-row-pop-src=" in _row_popover(recent, target)
        assert "<dt>" not in _row_popover(recent, target)
    assert table.count("data-result-popover") == 1
    assert recent.count("data-result-popover") == 0
    assert "data-result-popover" in _row_popover(table, overview_sections.RESULT_POPOVER_ID)
    assert re.findall(
        r"<th[^>]*>([^<]+)</th>", _recent_table(page).split("</thead>", 1)[0]
    ) == re.findall(r"<th[^>]*>([^<]+)</th>", results.split("</thead>", 1)[0])


def test_both_tables_of_results_end_with_the_same_id_column(
    overview: overview_data.Overview,
) -> None:
    """The id is a column of its own, the last since 2026-10-02 (`think-t090`; it was the
    first), in All Results and the homepage preview alike: one cell, written by one
    helper, holding the row's trigger and nothing else. On a phone it still opens each
    card, in both tables, which place their cells by class."""
    table = overview_sections.results_table(overview)
    recent = overview_sections.recent_table(overview)
    last = re.compile(r"<th([^>]*)>([^<]+)</th></tr></thead>")
    for html_table in (table, recent):
        head = last.search(html_table)
        assert head
        assert head.group(2) == "ID"
        assert 'class="site-col-id"' in head.group(1)
    for result in overview.results:
        trigger = (
            f'<a class="site-row-open" href="result/{result.id.lower()}.html">{result.id}</a>'
        )
        cell = f'<td class="site-col-id" data-value="{result.id}">{trigger}</td>'
        for row in _result_rows(table, recent, result.id):
            # The row's last cell, straight before the row's end.
            assert row.endswith(f"{cell}</tr>"), result.id
            assert row.count("site-row-open") == 1, result.id
            assert row.count(f">{result.id}<") == 1, result.id
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    # As narrow as an id, below the floor KPress keeps a cell to.
    assert "  .site-table .site-col-id {\n    min-width: 0;\n  }" in css
    # On a phone the id opens the card, in both tables, and the date, the row's first
    # cell, still follows the credit there.
    assert "  .site-results .site-col-id {\n    font-weight: 650;\n    grid-area: 1 / 1;" in css
    assert "    grid-column: 1 / -1;\n    order: 2;\n    text-align: end;" in css


def test_a_date_cell_leads_with_the_date_and_then_says_what_it_dates(
    overview: overview_data.Overview,
) -> None:
    """In both tables of results the date cell reads `2026-09-29 published`: the date,
    then the quiet word for what it dates, and nothing before the date. Both tables sort
    on the date alone, the cell's `data-value`, and filter on the row's `data-date`."""
    table = overview_sections.results_table(overview)
    recent = overview_sections.recent_table(overview)
    for result in overview.results:
        kind, dated = result.dated
        assert kind in {"published", "established"}
        cell = f'{dated} <span class="site-date-kind">{kind}</span>'
        assert overview_sections.date_cell(result) == cell
        table_cell = overview_sections.date_cell(
            result, recent_label=overview_sections.new_result_label(result, overview)
        )
        row = _row(table, result.id)
        assert f'<td class="site-col-date" data-value="{dated}">{table_cell}</td>' in row, (
            result.id
        )
        if f'data-result="{result.id.lower()}"' in recent:
            row = _recent_row(recent, result.id)
            assert f'<td class="site-col-date" data-value="{dated}">{table_cell}</td>' in row, (
                result.id
            )
        assert f'data-date="{overview_sections.first_day(dated)}"' in row, result.id
    assert '<th data-sort="text" title="Published, for a result by others;' in table
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    # On a wide table the word sits under the date; on a phone, beside it.
    assert ".site-table .site-date-kind {\n  color: var(--site-support-color);\n" in css
    assert ".site-results .site-date-kind {\n    display: inline;" in css


def test_a_recent_result_keeps_neutral_dates_and_its_significance_marks(
    page: str, results: str, overview: overview_data.Overview
) -> None:
    """Recent results retain metadata and significance without coloring their dates."""
    recent_cases = {n for n, fact in result_overview.film_facts().items() if fact["star"]}
    assert recent_cases == set(overview.recent_lower)
    recent_results = overview.starred
    assert {n for cases in recent_results.values() for n in cases} == recent_cases
    by_id = {result.id: result for result in overview.results}
    for result_id, cases in recent_results.items():
        result = by_id[result_id]
        assert result.standing == render_recent_results.HOLDS, result_id
        assert set(cases) <= set(scope_values(dict(result.record["scope"]))), result_id
    assert recent_results["T-060"] == (11,)
    assert recent_results["T-417"] == (17,)
    assert not {"T-037", "T-007", "T-057", "T-043", "T-093"} & set(recent_results)
    table = overview_sections.results_table(overview)
    recent = overview_sections.recent_table(overview)
    for result in overview.results:
        level = overview_sections.significance(result)
        mark = overview_sections.significance_mark(level)
        for row in _result_rows(table, recent, result.id):
            assert f'<td class="site-col-s" data-value="{level}">{mark}</td>' in row
            assert "site-star" not in row
            name = re.search(r' aria-label="([^"]*)"', row)
            assert name
            assert name.group(1).endswith(", new result") is (result.id in recent_results)
            label = overview_sections.new_result_label(result, overview)
            if label:
                assert label.startswith("New result: holds the verified lower bound for n = ")
                assert (f'<span title="{html.escape(label)}">{result.dated[1]}</span>') in row
            else:
                assert 'class="is-new-result"' not in row
    assert overview_sections.new_result_label(by_id["T-060"], overview).endswith("n = 11")
    assert "site-star" not in table + recent + page + results
    assert "Red indicates a recent result." not in _rendered_text(results)
    assert '<span class="is-new-result">new result</span>' not in results
    assert "site-rung-legend" not in page
    assert "\u00a0" not in table + recent


def test_a_table_of_results_is_one_flat_list_newest_first(
    page: str, results: str, overview: overview_data.Overview
) -> None:
    """Neither table of results has a heading row among its rows: every row is a
    result's, in one order on both pages, newest first by the date the table shows and
    then by id. The lineage the headings said is read from each row's credit, which is
    the register's credit line set whole, and the Source filter still narrows the table
    to this project's results or to others'."""
    table = overview_sections.results_table(overview)
    recent = overview_sections.recent_table(overview)
    order = [result.id.lower() for result in overview_sections.recent_results(overview)]
    assert re.findall(r'<tr id="(t-\d+)"', table) == order
    assert re.findall(r'<tr data-result="(t-\d+)"', recent) == [
        r.id.lower() for r in _recent_entries(overview)
    ]
    dates = [overview_sections.first_day(r.dated[1]) for r in overview.results]
    assert sorted(dates, reverse=True) == [
        overview_sections.first_day(r.dated[1])
        for r in overview_sections.recent_results(overview)
    ]
    for served in (table, recent, results, _recent_table(page)):
        assert 'class="site-group-row"' not in served
        assert "data-group=" not in served
        assert 'scope="colgroup"' not in served
    assert table.count("<tr ") == len(overview.results)
    assert recent.count("<tr ") == len(_recent_entries(overview))
    for title, _ in overview.groups:
        assert html.escape(title) not in results, title
    assert len(overview.groups) > 1
    # Each row's credit is the register's, whole: the finder, then what it builds on.
    for result in overview.results:
        rows = [_row(table, result.id)]
        if f'data-result="{result.id.lower()}"' in recent:
            rows.append(_recent_row(recent, result.id))
        for row in rows:
            opening = f'<td class="site-col-credit" data-value="{html.escape(result.credit)}">'
            assert opening in row, result.id
            cell = row.split(opening, 1)[1].split("</td>", 1)[0]
            assert _rendered_text(cell) == _rendered_text(result.credit_html), result.id
            assert Counter(re.findall(r'href="([^"]+)"', cell)) == Counter(
                re.findall(r'href="([^"]+)"', result.credit_html)
            ), result.id
            if " after " in result.credit:
                quiet = re.search(r'<span class="site-cell-quiet">(.*?)</span>', cell)
                assert quiet is not None, result.id
                assert (
                    _rendered_text(quiet[1])
                    == "after " + _rendered_text(result.credit_html).partition(" after ")[2]
                )
        source = "ours" if result.ours else "others"
        assert f'data-source="{source}"' in _row(table, result.id), result.id
    assert {result.ours for result in overview.results} == {True, False}
    bar = _filter_bar(results)
    assert '<label>Source <select data-filter="source">' in bar
    assert ">This project</option>" in bar
    assert ">Others</option>" in bar
    # The script has no heading logic left, and the stylesheet none for a results table.
    script = render_overview.TABLE_SCRIPT.read_text(encoding="utf-8")
    assert "site-group-row" not in script
    assert "rowsShown" not in script
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    assert ".site-results tr.site-group-row" not in css
    assert ".site-results tbody tr.site-group-row" not in css


def test_grouping_agrees_with_readmes_relation(
    overview: overview_data.Overview, records: render_recent_results.Records
) -> None:
    """The register's groups, which `RESULTS.md` prints and no page of the site does, are
    `source_lineage`'s, the lineage `render_recent_results.relation` names, so Hosono's
    T-048, T-054 and T-055 read as crediting this project second-hand in both."""
    titles = dict(OTHERS)
    for title, members in overview.groups[1:]:
        for result in members:
            lineage = source_lineage(result.record, records.sources)
            assert titles[lineage] == title, result.id
            if render_recent_results.is_recent_by_others(result.record):
                relation = render_recent_results.relation(result.record, records)
                assert render_recent_results.LINEAGES[str(lineage)] == relation, result.id
    group = {r.id: title for title, members in overview.groups for r in members}
    for result_id in ("T-048", "T-054", "T-055"):
        assert group[result_id] == "Crediting this project second-hand", result_id
        relation = render_recent_results.relation(records.results[result_id], records)
        assert relation == "credits second-hand", result_id


def test_each_row_detail_names_its_novelty_label(
    results: str, overview: overview_data.Overview, result_bodies: dict[str, str]
) -> None:
    """The complete result page carries the novelty; each row links to it and opens it
    in the one shared result popover.

    The bodies are the module's `result_bodies`, rendered in setup: rendering them in
    this call, as the first test of the module to ask, took 12.08 s on run 37877186650."""
    panel = _row_popover(results, overview_sections.RESULT_POPOVER_ID)
    assert "data-result-popover" in panel
    assert "<dt>" not in panel
    for result in overview.results:
        body = result_bodies[result.id]
        assert f'data-novelty="{result.novelty}"' in body
        row_html = _row(results, result.id)
        assert f'href="result/{result.id.lower()}.html"' in row_html
        assert f'data-result-href="result/{result.id.lower()}.html"' in row_html
        assert "<dt>" not in row_html


def test_the_page_title_style_is_upright() -> None:
    """KPress sets `h2` in italic; the title style, which the homepage's first `h2` takes
    through `site-title`, overrides it, so it reads as the frontier atlas's `h1` does."""
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    rule = css[
        css.index(".site-hero h1,\n.kpress :where(.site-page) h1,\n.kpress .site-title {") :
    ]
    assert "font-style: normal;" in rule[: rule.index("}")]


def test_card_headlines_take_the_page_titles_sans_face_and_weight() -> None:
    """A card's headline, and its popover's repeat of it, is set in the sans face at the
    medium weight by the same two tokens the page title uses, which KPress's sans `h3`
    resolves to as well; no value of its own."""
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    title = css[
        css.index(".site-hero h1,\n.kpress :where(.site-page) h1,\n.kpress .site-title {") :
    ]
    headline = css[
        css.index(".kpress .site-card .site-card-value,\n.site-popover .site-popover-value,") :
    ]
    assert ".kpress .site-article-header > h3 {" in headline[: headline.index("}")]
    for rule in (title[: title.index("}")], headline[: headline.index("}")]):
        assert "font-family: var(--kpress-font-sans);" in rule
        assert "font-weight: var(--site-font-weight-sans-medium);" in rule
    assert "--site-font-weight-sans-medium: var(--paper-font-weight-sans-medium);" in css
    text = render_overview.PAPER_TYPE_CSS.read_text(encoding="utf-8")
    assert "--paper-font-weight-sans-medium: 550;" in text


def test_every_heading_and_headline_shares_one_leading() -> None:
    """One line height, 1.15, for every heading and compact non-paragraph label on screen:
    the text layer every page carries sets it on `h1` to `h6`, and the site's stylesheet
    reads the same token for a card's headline, a popover's, a case record's title, a
    page's subtitle, a column's name in the rating ladders, and wrapped asymptotics table
    chips and theme labels. Print is left to KPress, and a formula in any heading takes no
    line of its own."""
    text = render_overview.PAPER_TYPE_CSS.read_text(encoding="utf-8")
    assert text.count("--paper-heading-leading: 1.15;") == 1
    assert (
        "@media screen {\n  .kpress-prose :is(h1, h2, h3, h4, h5, h6) {\n"
        "    line-height: var(--paper-heading-leading);\n  }\n}"
    ) in text
    assert text.count("var(--paper-heading-leading)") == 1
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    for selector in (
        ".kpress .site-card .site-card-value,\n.site-popover .site-popover-value,",
        ".kpress .site-case-title,\n.kpress .site-popover .site-case-title {",
        ".kpress .site-hero .subtitle {",
        ".kpress .site-ladders .site-ladders-name {",
        ".kpress .site-popover :is(h1, h2, h3, h4, h5, h6),",
        ".kpress .site-asym-table .site-asym-chip-wrap {",
        ".kpress .site-asym-table td.site-asym-theme {",
    ):
        rule = css[css.index(selector) :]
        assert "line-height: var(--paper-heading-leading);" in rule[: rule.index("}")], selector
    assert css.count("var(--paper-heading-leading)") == 7
    assert "--paper-heading-leading:" not in css
    math = css[css.index(".site-page :is(h1, h2, h3, h4) :is(.kpress-math, .katex),\n") :]
    math = math[: math.index("}")]
    assert ":is(.site-card-value, .site-popover-value, .site-case-title," in math
    assert "  :is(.kpress-math, .katex) {\n" in math
    assert "line-height: 0;" in math
    # The explainer's hero title keeps KPress's own leading, which its math is fitted to.
    paper = EXPLAINER_STYLE.read_text(encoding="utf-8")
    assert "paper-heading-leading" not in paper
    assert "paper-heading-leading" not in EXPLAINER_SHELL.read_text(encoding="utf-8")
    assert "height: 1.05em !important;" in paper


def test_the_bar_sits_close_to_the_top_of_every_page() -> None:
    """The space above the bar is kpress's page top margin, narrowed once in the stylesheet
    every page carries, so the explainer, the KPress pages and the workbench all agree."""
    css = render_overview.SITE_NAV_CSS.read_text(encoding="utf-8")
    assert "--kpress-page-margin-block-start: 1rem;" in css


def test_the_gear_sits_level_with_the_tab_text() -> None:
    """The gear shares the nav baseline and is centered against its capital height."""
    css = render_overview.SITE_NAV_CSS.read_text(encoding="utf-8")
    wrapper = _rule(css, ".site-theme")
    assert "align-self: baseline;" in wrapper
    assert "display: flex;" in wrapper
    icon = _rule(css, ".site-nav-icon,\n.site-theme-button svg")
    assert "--site-icon-size: 0.85em;" in css
    assert "block-size: var(--site-icon-size);" in icon
    assert "inline-size: var(--site-icon-size);" in icon
    assert "vertical-align: calc((1cap - var(--site-icon-size)) / 2);" in icon
    assert "--site-gear-drop" not in css


def test_every_page_starts_one_shared_space_below_the_bar() -> None:
    """The space from the bar's rule to a page's first block is one token, declared in the
    stylesheet every page carries and read by the site's column and the explainer's hero."""
    nav = render_overview.SITE_NAV_CSS.read_text(encoding="utf-8")
    assert "--site-page-top: 4rem;" in nav
    assert "padding-block-start: var(--site-page-top);" in render_overview.SITE_CSS.read_text(
        encoding="utf-8"
    )
    assert "padding-block-start: var(--site-page-top);" in EXPLAINER_STYLE.read_text(
        encoding="utf-8"
    )


def test_an_opening_picture_sits_one_token_nearer_the_bar() -> None:
    """The homepage's packing opens the page a token nearer the bar than a title does."""
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    assert "--site-hero-lift: 0.5rem;" in css
    assert "margin-block-start: calc(-1 * var(--site-hero-lift));" in css


def test_section_headings_share_one_space_above_and_one_below() -> None:
    """The space above an `h2` and the space below it are two tokens in the text layer
    both the site and the explainer read. Each has a screen value and, under print, the
    paper's own, so the explainer's PDF paginates as it did."""
    text = render_overview.PAPER_TYPE_CSS.read_text(encoding="utf-8")
    start = "@media print {\n  .kpress {\n    --paper-section-space"
    screen, _, printed = text.partition(start)
    assert "  --paper-section-space: calc(var(--kpress-font-size-base) * 2.7);\n" in screen
    assert "  --paper-section-space-below: 1.7rem;\n" in screen
    assert printed.startswith(": calc(var(--kpress-font-size-base) * 2.8);\n")
    assert "    --paper-section-space-below: 1.3rem;\n  }\n}" in printed[:120]
    paper = EXPLAINER_STYLE.read_text(encoding="utf-8")
    for css in (render_overview.SITE_CSS.read_text(encoding="utf-8"), paper):
        assert (
            "margin-block: var(--paper-section-space) var(--paper-section-space-below);" in css
        )
        assert "var(--paper-section-space) 1.3rem" not in css


def test_a_page_title_stands_one_space_above_what_follows_it() -> None:
    """The space under a page's title is one token: around its subtitle, and under a title
    that has none, a document's own `h1` among them, on screen. A hero title with a
    subtitle hands the space to the subtitle."""
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    assert css.count("--site-subtitle-space: 2rem;") == 1
    assert "  .kpress-long-text > .site-title:first-child," in css
    assert "  .kpress-long-text > :is(article, header):first-child > h1:first-of-type," in css
    assert "    --site-title-space-above: 6.25rem;" in css
    assert "  margin-block: var(--site-subtitle-space);\n" in css
    assert (
        ".kpress :where(.site-page, .kpress-prose) h1,\n"
        "  .kpress :is(h1, h2).site-title {\n"
        "    margin-block: var(--site-title-space-above) var(--site-title-space-below);\n  }"
    ) in css
    paper = EXPLAINER_STYLE.read_text(encoding="utf-8")
    assert "  .cert-page .hero .credits {\n    margin-block-start: 2.25rem;\n  }\n}" in paper
    assert "  margin-block: 2rem 2.2rem;\n" in render_overview.PAPER_TYPE_CSS.read_text(
        encoding="utf-8"
    )


def test_a_tables_filter_bar_is_set_a_step_under_its_tables_text() -> None:
    """A table's filter bar, its controls, their labels and its count, is set at the
    control size, 0.8 of the sans base, a step under the table's own note-size text,
    so it reads as the table's tools (the owner, 2026-10-02, `think-gwcu`; it was the
    support size). On a touch screen a field keeps 16 pixels at least, under which a
    phone's browser zooms the page into it on focus."""
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    assert "--site-font-size-control: calc(var(--site-font-size-sans-base) * 0.8);" in css
    bar = css[css.index("\n.site-table-tools {") :]
    bar = bar[: bar.index("}")]
    assert "font-size: var(--site-font-size-control);" in bar
    assert "gap: 0.4rem 0.9rem;" in bar
    fields = css[css.index(".site-table-tools :is(select, input) {") :]
    assert "padding: 0.05rem 0.3rem;" in fields[: fields.index("}")]
    coarse = css[css.index("@media (pointer: coarse) {") :]
    assert (
        '.site-table-tools :is(select, input:not([type="checkbox"])) {\n'
        "    font-size: max(16px, 1em);"
    ) in coarse[: coarse.index("\n}\n")]


def test_a_filter_at_its_default_is_gray_and_one_that_filters_is_the_text_colour(
    page: str, results: str, rendered: Callable[[str], str]
) -> None:
    """A control at its no-filter value is gray and a control that filters is the text
    colour, so the bar says what narrows the table (the owner, 2026-10-02,
    `think-pcei`): a select showing its empty-valued "All", an empty field's placeholder
    and an unchecked checkbox's words are gray, and the count is the text colour. Every
    select in every bar has its no-filter choice as the empty value the rule reads."""
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    for rule, colour in (
        ('.site-table-tools select:has(option[value=""]:checked) {', "--site-support-color"),
        (".site-table-tools select option {", "--kpress-doc-text"),
        (".site-table-tools input::placeholder {", "--site-support-color"),
        ('.site-table-tools label:has(input[type="checkbox"]:checked) {', "--kpress-doc-text"),
        (".site-table-tools .site-count {", "--kpress-doc-text"),
    ):
        block = css[css.index(rule) :]
        assert f"color: var({colour});" in block[: block.index("}")], rule
    assert 'class="site-table-tools' not in page
    for name, html_page in (
        ("results.html", results),
        ("frontier.html", rendered("frontier.html")),
    ):
        bar = html_page.split('<div class="site-table-tools', 1)[1].split("</div>", 1)[0]
        selects = re.findall(r"<select[^>]*>(.*?)</select>", bar, re.DOTALL)
        assert selects, name
        for options in selects:
            assert options.startswith('<option value=""'), (name, options[:60])


def test_every_table_stands_one_shared_space_from_the_text_around_it() -> None:
    """The space above and below a table is one token: above the filter bar of a table
    that has one, below every table's wrap, and around a document's own table, which
    KPress wraps. The rules that read it are for
    the screen alone, so print keeps KPress's spacing; the bar is not printed at all."""
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    assert css.count("--site-table-space: 2rem;") == 1
    bar = css[css.index("\n.site-table-tools {") :]
    assert "margin-block: var(--site-table-space) 0.5rem;" in bar[: bar.index("}")]
    start = css.index("@media screen {\n  .kpress-table-wrap,")
    screen = css[start : css.index("\n}\n", start)]
    assert (
        "  .kpress-table-wrap,\n  .site-table-wrap {\n"
        "    margin-block: var(--site-table-space);\n  }"
    ) in screen
    # The bar keeps its own gap to its table.
    assert (
        "  .site-table-tools + .site-table-wrap {\n    margin-block-start: 0;\n  }"
    ) in screen
    assert "site-replay" not in css
    # The rating ladders, which are no table, stand the same space clear of the text.
    ladders = css[css.index("@media screen {\n  .site-ladders-frame {") :]
    assert "margin-block: var(--site-table-space);" in ladders[: ladders.index("}")]
    # A table of results' legend stands close under its table and takes the table's
    # space below itself (the owner, 2026-10-04).
    assert (
        "  .site-table-wrap:has(+ .site-rung-legend) {\n    margin-block-end: 0.75rem;\n  }"
    ) in screen
    assert (
        "  .site-rung-legend {\n    margin-block-end: var(--site-table-space);\n  }"
    ) in screen
    # The action row under a table or grid takes it below itself too (think-0o9u).
    assert css.count("var(--site-table-space)") == 5
    assert "@media print {\n  .site-nav,\n  .site-table-tools {\n    display: none;" in css
    design = (render_overview.TEMPLATES / "paper-design.md").read_text(encoding="utf-8")
    assert "| Above and below a table | `--site-table-space` | 2rem, 32px |" in design


def test_every_tally_is_spaced_by_the_two_tally_tokens(resources: str) -> None:
    """A tally, counts in a line with a dot between each two ("75 people · 114
    records"), is spaced by two tokens (the owner, 2026-10-23): every dot is the one
    separator `site_tallies` emits, whose word spaces gain `--site-tally-gap`, and a
    tally set as a line of its own, the profile directory's summary and a profile's
    stacked counts, stands `--site-tally-space` clear on screen. A card's tally keeps
    the card's own padding. `test_site_navigation` measures both in Chromium."""
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    assert css.count("--site-tally-gap: 0.15em;") == 1
    assert css.count("--site-tally-space: 1.25rem;") == 1
    assert ".site-tally-sep {\n  word-spacing: var(--site-tally-gap);\n}" in css
    assert (
        "@media screen {\n"
        "  .kpress :is(.site-profile-summary, p:has(> .site-profile-tally)) {\n"
        "    margin-block: var(--site-tally-space);\n  }\n}"
    ) in css
    assert css.count("var(--site-tally-gap)") == 1
    assert css.count("var(--site-tally-space)") == 1
    assert site_tallies.TALLY_SEPARATOR == '<span class="site-tally-sep"> · </span>'
    # Every resource card's tally separates its counts with the shared dot alone.
    feet = [
        foot.split("</p>", 1)[0]
        for foot in resources.split('<p class="site-card-foot">')[1:]
        if 'class="site-project-tally"' in foot.split("</p>", 1)[0]
    ]
    assert sum(site_tallies.TALLY_SEPARATOR in foot for foot in feet) >= 9
    assert not [foot for foot in feet if "·" in foot.replace(site_tallies.TALLY_SEPARATOR, "")]
    design = (render_overview.TEMPLATES / "paper-design.md").read_text(encoding="utf-8")
    assert "| Above and below a tally set as its own line | `--site-tally-space` |" in design
    assert "### Tallies" in design


def test_the_icon_frame_is_one_pixel_at_icon_size() -> None:
    """The favicon draws case 11's container as one whole pixel at its display size,
    with its outer edge on the drawing's edge: (200 + w) / px = w."""
    from devtools.render_frontier_page import packing_svg  # noqa: PLC0415

    svg = packing_svg(11, units=200, frame_px=render_overview.FAVICON_PX)
    view = re.search(r'viewBox="([^"]+)"', svg)
    stroke = re.search(r'<rect [^>]*stroke-width="([\d.]+)"', svg)
    assert view is not None
    assert stroke is not None
    box = [float(v) for v in view.group(1).split()]
    width = float(stroke.group(1))
    assert box[2] / render_overview.FAVICON_PX == pytest.approx(width, abs=1e-3)
    assert box[0] == pytest.approx(-width / 2, abs=1e-3)
    assert 'shape-rendering="crispEdges"' in svg
    lines = re.search(r'<g stroke="[^"]+" stroke-width="([\d.]+)"', svg)
    assert lines is not None
    assert float(lines.group(1)) == pytest.approx(width / 2, abs=1e-3)


def test_page_subtitles_share_one_size() -> None:
    """Every hero's subtitle (the case records' "Every tracked case, n = 1 to 324, one
    record each"; the Results, Papers and Frontier pages carried one until 2026-10-02) is
    set from one scale of
    the sans base, a small step above it."""
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    assert "--site-subtitle-scale: 1.1;" in css
    rule = css[css.index(".kpress .site-hero .subtitle {") :]
    assert "var(--site-subtitle-scale)" in rule[: rule.index("}")]


def test_the_frontier_results_and_papers_pages_carry_no_subtitle(
    rendered: Callable[[str], str],
) -> None:
    """The three section pages' titles stand over their first paragraph with no subtitle
    between, since 2026-10-02 (the owner, think-wz9d): the lines "A survey of everything
    known for cases n = 1, …, 324", "A survey of all reviewed results" and "Papers and
    interactive explanations for specific results" are gone from the pages, the
    templates and the Frontier renderer's values, with no empty element left in the
    hero. The page descriptions are their own constants and stay. The former case
    directory is now a forwarding address for the Atlas."""
    from devtools.render_frontier_page import FRONTIER_ARTICLE  # noqa: PLC0415

    gone = (
        "A survey of everything known",
        "A survey of all reviewed results",
        "Papers and interactive explanations for specific results",
    )
    for name in ("atlas.html", "frontier.html", render_overview.RESULTS_PAGE, "papers.html"):
        page = rendered(name)
        assert 'class="subtitle"' not in page, name
        if name == "atlas.html":
            assert (
                '<h1 id="the-atlas-of-square-packings" class="site-title">'
                'Visual Atlas<a id="the-atlas"></a></h1>'
            ) in page
            assert 'id="the-frontier-survey"' not in page
        elif name == "frontier.html":
            assert 'id="the-frontier-survey"' in page
            assert "data-atlas-grid" not in page
        else:
            hero = page.split('<div class="site-hero">', 1)[1].split("</div>", 1)[0]
            assert re.fullmatch(r"\s*<h1[^>]*>[^<]+</h1>\s*", hero), name
        # The templates' comments record the dropped lines, and the stylesheet's comment
        # quotes one; a reader sees none of them.
        seen = _seen(page)
        for line in gone:
            assert line not in seen, (name, line)
        assert '<meta name="description" content="' in page, name
    assert "{{CASE_RANGE}}" not in FRONTIER_ARTICLE.read_text(encoding="utf-8")
    assert "{{COUNT}}" not in render_overview.RESULTS_ARTICLE.read_text(encoding="utf-8")
    assert render_overview.RESULTS_DESCRIPTION
    assert render_overview.PAPERS_DESCRIPTION
    assert render_overview.FRONTIER_DESCRIPTION
    assert render_case_pages.CASES_PAGE not in render_overview.PAGES
    assert dict(render_overview.MOVED_PAGES)[render_case_pages.CASES_PAGE] == "atlas.html"
    cases = next(
        file.html
        for file in site_renders.forwarders()
        if file.name == render_case_pages.CASES_PAGE
    )
    assert 'data-moved-to="../atlas.html"' in cases
    assert 'class="subtitle"' not in cases


def test_wrapped_chips_never_touch() -> None:
    """Chips wrap like words; every chip carries a block margin, so a wrapped row keeps a
    gap from the row above wherever chips sit."""
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    rule = css[css.index(".site-chip {") :]
    assert "margin-block: 0.15rem;" in rule[: rule.index("}")]


#: Every arrow a typed character could draw, as characters and as CSS or HTML escapes.
ARROW_CHARACTERS = re.compile(
    r"[\u2190-\u21ff\u27f0-\u27ff\u2b00-\u2b0d\u2b60-\u2bff]"
    r"|\\21[9a-f][0-9a-f]|\\u21[9a-f][0-9a-f]|&(?:[lrudh]arr|nearr|varr);|&#x?21[9a-f]",
    re.IGNORECASE,
)


class _VisibleText(html.parser.HTMLParser):
    """Prose text, excluding math, code and explicitly hidden drawing content."""

    SKIP = frozenset({"style", "script", "math", "code", "pre", "svg"})
    VOID = frozenset(
        {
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
            "param",
            "source",
            "track",
            "wbr",
        }
    )

    def __init__(self) -> None:
        super().__init__()
        self.stack: list[tuple[str, bool]] = []
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag not in self.VOID:
            hidden = (
                bool(self.stack and self.stack[-1][1])
                or tag in self.SKIP
                or dict(attrs).get("aria-hidden") == "true"
            )
            self.stack.append((tag, hidden))

    def handle_endtag(self, tag: str) -> None:
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data: str) -> None:
        if not self.stack or not self.stack[-1][1]:
            self.parts.append(data)


def _visible_text(page: str) -> str:
    parser = _VisibleText()
    parser.feed(page)
    return "".join(parser.parts)


@pytest.mark.parametrize("name", sorted(render_overview.PAGES))
def test_no_arrow_on_a_site_page_is_a_typed_character(
    name: str, rendered: Callable[[str], str]
) -> None:
    """Every arrow a site page shows is the one drawn icon set. The one exception is a
    repository document's own prose, where its author writes an arrow as notation
    (`experiment → series` in conventions.md): its article may show no more arrows than
    its Markdown source has, and the page around the article none."""
    from devtools.site_documents import DOCUMENTS  # noqa: PLC0415

    page = rendered(name)
    sources = {doc.name: doc.source for doc in DOCUMENTS}
    if name in sources:
        body = re.search(r"<article\b.*?</article>", page, re.DOTALL)
        assert body is not None, name
        written = len(ARROW_CHARACTERS.findall(sources[name].read_text(encoding="utf-8")))
        assert len(ARROW_CHARACTERS.findall(_visible_text(body.group(0)))) <= written, name
        page = page.replace(body.group(0), "")
    assert not ARROW_CHARACTERS.findall(_visible_text(page)), name


@pytest.mark.parametrize("name", sorted(render_overview.PAGES))
def test_every_arrow_icon_comes_from_the_one_set(
    name: str, rendered: Callable[[str], str]
) -> None:
    """Every inline arrow is `arrow_icon`'s markup, hidden from assistive technology, and
    no page draws an arrow of its own."""
    page = rendered(name)
    icons = re.findall(r"<span class=\"site-icon-arrow\"[^>]*></span>", page)
    allowed = {overview_sections.arrow_icon(d) for d in overview_sections.ARROW_DIRECTIONS}
    assert set(icons) <= allowed, name
    assert 'class="site-arrow' not in page


def test_the_icon_set_is_one_drawing_in_the_stylesheet() -> None:
    """The stylesheet draws every arrow from `--site-arrow` (and the sort pair), declared
    once, and no generated content or site script is an arrow character."""
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    nav = render_overview.SITE_NAV_CSS.read_text(encoding="utf-8")
    assert css.count("--site-arrow: url(") == 1
    assert css.count("--site-arrow-sort: url(") == 1
    assert css.count("--site-arrow-double: url(") == 1
    assert css.count("--site-arrow-download: url(") == 1
    assert "--site-arrow" not in nav
    for content in re.findall(r"content:\s*([^;]+);", css):
        assert not ARROW_CHARACTERS.search(content), content
    # The News disclosure's fade masks content, not an icon. Own that exception by
    # its exact selector and gradient so any other mask still has to use the icon set.
    fade_selector = ".kpress .site-news-body::before, .kpress .site-news-body::after"
    fades = 0
    rules = re.findall(r"([^{}]+)\{([^{}]*)\}", re.sub(r"/\*.*?\*/", "", css, flags=re.DOTALL))
    for selector, declarations in rules:
        for mask in re.findall(r"mask(?:-image)?:\s*([^;]+);", declarations):
            if " ".join(selector.split()) == fade_selector:
                assert mask == "linear-gradient(transparent, currentColor)"
                fades += 1
            else:
                assert re.match(r"var\(--site-arrow(?:-sort|-double|-download)?\)", mask), mask
    assert fades == 1
    # The double chevron is the arrow's head twice, in the arrow's own box and stroke.
    head = "stroke-width='1.6' stroke-linecap='round' stroke-linejoin='round'"
    double = re.search(r"--site-arrow-double: url\(\"([^\"]+)\"\);", css)
    assert double is not None
    assert head in double.group(1)
    assert "d='M3.5 3 8 7.5 12.5 3M3.5 8 8 12.5 12.5 8'" in double.group(1)
    download = re.search(r"--site-arrow-download: url\(\"([^\"]+)\"\);", css)
    assert download is not None
    assert head in download.group(1)
    assert "d='M8 2.5v8M4.5 7 8 10.5 11.5 7M3 13.5h10'" in download.group(1)
    scripts = (render_overview.PACKING / "devtools" / "overview").glob("*.js")
    for script in scripts:
        assert not ARROW_CHARACTERS.search(script.read_text(encoding="utf-8")), script.name
    assert not ARROW_CHARACTERS.search(
        render_overview.OVERVIEW_ARTICLE.read_text(encoding="utf-8")
    )
    with pytest.raises(ValueError, match="unknown arrow direction"):
        overview_sections.arrow_icon("sideways")


# The one hover transition and every hover's use of it are held by
# `tests/test_site_hover_motion.py`.


def test_every_popover_shares_one_margin_and_close_target() -> None:
    """Popover margins are one token on all four sides, and the close cross is one square
    tap target set in from the corner by another."""
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    popover = css[css.index(".site-popover {") :]
    assert "padding: var(--site-popover-pad);" in popover[: popover.index("}")]
    # Browser controls tests verify the shared hit targets. These declarations can
    # live on the control or its wrapper without changing their common dimensions.
    for dimension in ("block-size", "inline-size"):
        assert f"{dimension}: var(--site-popover-close);" in css
    for inset in ("inset-block-start", "inset-inline-end"):
        assert f"{inset}: var(--site-popover-close-inset);" in css


def test_a_popover_is_as_tall_as_the_window_allows() -> None:
    """A popover's height has one limit, read from one token: the window's height less a
    margin above and below, so a taller window shows more of a long panel. A card's and
    a row's popover, the case popover and a result overview may be that tall, and a
    framed page is that tall. No rule stops a popover at a
    fixed height, and none declares `max-height`, which is the same property as
    `max-block-size` and would override it. A phone keeps the heights it had."""
    css = re.sub(
        r"/\*.*?\*/", "", render_overview.SITE_CSS.read_text(encoding="utf-8"), flags=re.DOTALL
    )
    assert css.count("--site-popover-window-margin: clamp(1rem, 4dvh, 3rem);") == 1
    assert (
        css.count(
            "--site-popover-max-block: calc(100dvh - 2 * var(--site-popover-window-margin));"
        )
        == 1
    )
    limit = "max-block-size: var(--site-popover-max-block);"
    assert limit in _rule(css, ".site-popover")
    assert limit in _rule(css, ".site-popover.site-case-pop:popover-open")
    framed = _rule(css, '.site-popover[data-go="page"]:popover-open')
    assert "block-size: var(--site-popover-max-block);" in framed
    assert "max-block-size: none;" in framed
    result = render_overview.SITE_RESULT_CSS.read_text(encoding="utf-8")
    assert limit in _rule(
        result,
        ".site-popover:has(.site-result, [data-row-pop-src]):popover-open,\n"
        ".site-popover[data-result-popover]:popover-open",
    )
    for sheet in (css, result):
        popovers = [
            body
            for selector, body in re.findall(r"([^{}]+){([^{}]*)}", sheet)
            if ".site-popover" in selector or ".site-atlas-pop" in selector
        ]
        assert popovers
        assert not any("max-height" in body for body in popovers)
    # The phone's own heights, each restated under the phone's media query.
    phone = css.split("@media (max-width: 40rem) {")[1:]
    assert any(
        "  .site-popover {\n    max-block-size: min(80vh, 40rem);" in block for block in phone
    )
    assert any("    block-size: min(88vh, 56rem);" in block for block in phone)
    assert any(
        "  .site-popover.site-case-pop:popover-open {\n    max-block-size: calc(100dvh - 1rem);"
        in block
        for block in phone
    )


def _rule(css: str, selector: str) -> str:
    """Declarations of the first rule containing the requested selector."""
    rules = re.sub(r"/\*.*?\*/", "", css, flags=re.DOTALL)
    wanted = " ".join(selector.split())
    for found in re.finditer(r"([^{}]+)\{([^{}]*)\}", rules):
        choices = " ".join(found[1].split())
        if wanted == choices or wanted in [part.strip() for part in choices.split(",")]:
            return found[2]
    raise AssertionError(selector)


def test_no_site_text_breaks_inside_a_word() -> None:
    """KPress's `overflow-wrap: break-word` cuts a run only when it is longer than a whole
    line. `anywhere` also lets a column shrink to one character, so the site puts it on
    long runs by nature: exact decimals, repository paths, displayed card URLs and
    publication-credit addresses; no sheet breaks words with `word-break` or hyphenates
    them."""
    sheets = {
        sheet.name: re.sub(r"/\*.*?\*/", "", sheet.read_text(encoding="utf-8"), flags=re.DOTALL)
        for sheet in (
            render_overview.SITE_CSS,
            render_overview.SITE_RESULT_CSS,
            render_overview.SITE_NAV_CSS,
            render_overview.PAPER_TYPE_CSS,
        )
    }
    anywhere = {
        (name, selector.strip())
        for name, rules in sheets.items()
        for selector, body in re.findall(r"([^{}]+){([^{}]*)}", rules)
        if "overflow-wrap: anywhere" in body
    }
    assert anywhere == {
        ("paper-type.css", ".credits a"),
        ("site.css", ".site-case-decimal"),
        ("site.css", ".kpress .site-card .site-card-url"),
        ("site-result.css", ".site-result-links code"),
    }
    for name, rules in sheets.items():
        assert set(re.findall(r"word-break: ([a-z-]+)", rules)) <= {"normal"}, name
        assert "hyphens:" not in rules, name


def test_a_label_column_is_as_wide_as_its_labels() -> None:
    """No label column has a width of its own. The film panel's citation rows, in a
    case's visual summary, are table rows, so their label cell is as wide as "lower" or
    "upper" is drawn; and a name set as code is one box that a line breaks before, never
    inside. The frontier row's pairs, labels in a `max-content` column, went with its
    popover on 2026-10-03."""
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    assert ".site-pairs" not in css
    cite = _rule(css, ".site-atlas-pop .site-atlas-pop-cite")
    assert "display: table-row;" in cite
    assert "padding-inline-start" not in cite
    assert "text-indent" not in cite
    which = _rule(css, ".site-atlas-pop-which")
    assert "display: table-cell;" in which
    assert "white-space: nowrap;" in which
    assert "inline-size" not in which
    name = _rule(css, ".site-name")
    assert "display: inline-block;" in name
    assert "max-inline-size: 100%;" in name
    assert "minmax(min(100%, 17rem), 1fr)" in _rule(css, ".site-case-bounds")
    link = _rule(
        render_overview.SITE_RESULT_CSS.read_text(encoding="utf-8"),
        ".site-result-links a:has(> code)",
    )
    assert "display: inline-block;" in link
    assert "max-inline-size: 100%;" in link


def test_a_headline_that_is_all_math_sets_it_serif(page: str) -> None:
    """A headline that is mathematics standing alone, such as `n = 11`, is marked for
    serif mathematics, on a card and in its popover; a headline with words in it carries
    no mark, so its math follows the words into the sans. No popover forces sans
    mathematics on everything inside it."""
    formula = overview_data.math_html("n = 11")
    assert overview_sections.is_all_math(formula)
    assert overview_sections.is_all_math(f" {formula} {formula}\n")
    for mixed in (f"Earlier {formula} lower bounds", f"{formula}.", "Results", ""):
        assert not overview_sections.is_all_math(mixed), mixed
    assert overview_sections.SERIF_MATH == 'data-math-face="serif"'

    def built(value: str) -> str:
        return overview_sections.card(
            "pop-x", "Case", value, "A note.", href="#recent-results", action="Go"
        )

    alone = built(formula)
    assert f'<span class="site-card-value" data-math-face="serif">{formula}</span>' in alone
    assert f'<p class="site-popover-value" data-math-face="serif">{formula}</p>' in alone
    assert "data-math-face" not in built(f"Earlier {formula} lower bounds")
    link = overview_sections.link_card("atlas.html", "Case", formula, "A note.")
    assert f'<span class="site-card-value" data-math-face="serif">{formula}</span>' in link
    assert "data-math-face" not in overview_sections.link_card(
        "atlas.html", "Case", f"{formula} to 100", "A note."
    )

    headlines = re.findall(
        r'<span class="site-card-value"([^>]*)>(.*?)</span><span class="site-card-note">', page
    ) + re.findall(r'<p class="site-popover-value"([^>]*)>(.*?)</p>', page)
    assert len(headlines) > len(overview_sections.DOCUMENTS)
    for attributes, value in headlines:
        marked = overview_sections.SERIF_MATH in attributes
        assert marked == overview_sections.is_all_math(value), value
    shell = (
        render_overview.PACKING
        / "devtools"
        / "probes"
        / "render_n11_lower_bounds_explainer"
        / "host_math_init.js"
    ).read_text(encoding="utf-8")
    assert "closest('[data-math-face=\"serif\"]')" in shell


TABLE_BLEED = ".site-page .site-wide:is(.site-table-wrap, :has(> .site-table-wrap)) {"


def test_data_tables_bleed_like_the_atlas_only_above_1280_pixels() -> None:
    """A data table's wide track is one rule on shared tokens. It stops at its own
    maximum, and its growth term is zero at or below
    `--site-table-bleed-from` (80rem), so a table at 1280 pixels or narrower keeps the
    plain wide track."""
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    assert "--site-table-bleed-from: 80rem;" in css
    rule = css[css.index(TABLE_BLEED) :]
    rule = rule[: rule.index("\n}")]
    assert "--site-table-max: 100rem;" in css
    assert "var(--site-table-max)," in rule
    assert "--site-table-grow: max(0px, 100vw - var(--site-table-bleed-from));" in rule
    assert "calc(var(--site-wide) + var(--site-table-grow))" in rule
    assert "max-width: var(--site-table-wide);" in rule


def test_a_wide_block_keeps_one_gutter_inside_the_pages_content_area() -> None:
    """A table and its filter bar, a row of cards, the atlas grid and the film stop one
    token short of the page's content area on either side. That area is KPress's page
    container, `100cqw`, never the window: `100vw` counts a scrollbar the layout does
    not, and a narrow page clips at the document's edge. A wide track, a table's bleed
    and the film all read the one room; a document's own table keeps to its column in
    KPress's own narrow band, a phone's row cards are padded, and a result overview's
    bounds scroll inside their own box."""
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    assert css.count("--site-wide-gutter: 0.5rem;") == 1
    assert css.count("--site-wide-gutter:") == 1
    wide = css[css.index(".site-page .site-wide {") :]
    wide = wide[: wide.index("}")]
    assert "--site-wide-room: calc(100cqw - 2 * var(--site-wide-gutter));" in wide
    assert "max-width: min(var(--site-wide), var(--site-wide-room));" in wide
    rule = css[css.index(TABLE_BLEED) :]
    assert "    var(--site-wide-room),\n" in rule[: rule.index("\n}")]
    film = css[css.index(".site-page .site-film-frame {") :]
    assert "min(100cqw - 2 * var(--site-wide-gutter), " in film[: film.index("}")]
    # Flow blocks use their container; popovers and positioned filter menus may
    # cap their overlay against the viewport. Table growth remains room-capped.
    rules = re.sub(r"/\*.*?\*/", "", css, flags=re.DOTALL)
    viewport_rules = [
        (selector.strip(), declarations)
        for selector, declarations in re.findall(r"([^{}]+)\{([^{}]*)\}", rules)
        if "100vw" in declarations
    ]
    assert viewport_rules
    for selector, declarations in viewport_rules:
        if "--site-table-grow:" in declarations:
            assert selector == TABLE_BLEED.removesuffix(" {")
        elif selector == ".site-filter-options":
            assert "position: absolute;" in declarations
            assert "max-inline-size: calc(100vw - 2rem);" in declarations
            assert "overflow: auto;" in declarations
        else:
            assert all(
                ".site-popover" in part for part in re.split(r",(?![^()]*\))", selector)
            ), selector
    assert (
        "@container kpress-doc (max-width: 47.99rem) {\n"
        "  .kpress .site-page .kpress-table-wrap {\n    max-inline-size: 100%;\n  }\n}"
    ) in css
    row = css[css.index("  .site-results tr {") :]
    assert "padding: 0.7rem 0.5rem;" in row[: row.index("}")]
    result = render_overview.SITE_RESULT_CSS.read_text(encoding="utf-8")
    bounds = result[result.index(".site-result-bounds {") :]
    bounds = bounds[: bounds.index("}")]
    assert "max-inline-size: 100%;" in bounds
    assert "overflow-x: auto;" in bounds


class _TableAncestry(HTMLParser):
    """Each `<table>`'s own classes and the classes of the elements around it."""

    def __init__(self) -> None:
        super().__init__()
        self.stack: list[tuple[str, str]] = []
        self.tables: list[tuple[str, list[str]]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        classes = dict(attrs).get("class") or ""
        if tag == "table":
            # KPress's own table wrap, where it adds one, is not the site's.
            around = [c for _, c in reversed(self.stack) if c != "kpress-table-wrap"]
            self.tables.append((classes, around))
        if tag in {"div", "details", "section", "table"}:
            self.stack.append((tag, classes))

    def handle_endtag(self, tag: str) -> None:
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index][0] == tag:
                del self.stack[index:]
                break


def test_every_data_table_is_the_shared_component(page: str, results: str) -> None:
    """Every `.site-table` on the overview, the results page and the frontier atlas is a
    KPress table directly in a `.site-table-wrap`, and every one that fills its track is
    in a `.site-wide` the bleed rule takes (the wrap itself, or its parent). Only the
    compact replay table keeps to its content, and it is the rule's one exclusion."""
    from devtools.render_frontier_page import frontier_cases, table_html  # noqa: PLC0415

    seen = 0
    for text in (page, results, table_html(frontier_cases())):
        parser = _TableAncestry()
        parser.feed(text)
        for classes, around in parser.tables:
            if "site-table" not in classes.split():
                continue
            seen += 1
            assert "kpress-table" in classes.split()
            wrap = around[0].split()
            parent = around[1].split() if len(around) > 1 else []
            assert "site-table-wrap" in wrap, classes
            assert "site-wide" in wrap or "site-wide" in parent, classes
    assert seen >= 3


# ---------- Row popovers: the row is the unit (think-br9e) ----------

#: The pages whose tables have rows with detail. The frontier table's rows open the
#: case popover instead, since 2026-10-03 (`test_case_pages`).
ROW_PAGES = ("index.html", "results.html")


class _RowWiring(HTMLParser):
    """What ties a page's table rows to their popovers: every body row of a `.site-table`
    that is not a group heading, with the triggers in its cells; every row popover, with
    whether it sits inside a table; how many cells the page has and how many `<details>`
    sit inside one; and how often each id occurs.
    """

    def __init__(self) -> None:
        super().__init__()
        self.rows: list[tuple[dict[str, str | None], list[str | None]]] = []
        self.popovers: dict[str, dict[str, str | None]] = {}
        self.inside_tables: list[str] = []
        self.cells = 0
        self.cell_details = 0
        self.ids: Counter[str] = Counter()
        self.closers: Counter[str] = Counter()
        self._depth = {"table": 0, "tbody": 0, "td": 0, "th": 0}
        self._site_table = False
        self._row: list[str | None] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        found = dict(attrs)
        classes = (found.get("class") or "").split()
        if found.get("id"):
            self.ids[str(found["id"])] += 1
        if tag in self._depth:
            self._depth[tag] += 1
        if tag == "table":
            self._site_table = "site-table" in classes
        elif tag in {"td", "th"}:
            self.cells += 1
        elif tag == "tr":
            self._row = None
            if self._site_table and self._depth["tbody"]:
                self._row = []
                self.rows.append((found, self._row))
        elif tag == "a" and "site-row-open" in classes and self._row is not None:
            self._row.append(found.get("href"))
        elif tag == "button" and "site-popover-close" in classes:
            hides = found.get("popovertargetaction") == "hide"
            self.closers[str(found.get("popovertarget"))] += int(hides)
        elif tag == "details" and (self._depth["td"] or self._depth["th"]):
            self.cell_details += 1
        elif tag == "div" and "site-row-pop" in classes:
            self.popovers[str(found.get("id"))] = found
            if self._depth["table"]:
                self.inside_tables.append(str(found.get("id")))

    def handle_endtag(self, tag: str) -> None:
        if tag in self._depth:
            self._depth[tag] -= 1
        if tag == "tr":
            self._row = None
        elif tag == "table":
            self._site_table = False


@pytest.fixture(scope="module")
def row_wiring(rendered: Callable[[str], str]) -> Callable[[str], _RowWiring]:
    """The row wiring of each page the row checks read, parsed during setup from the
    module's `rendered` pages, so no check carries a render in its own call time."""
    parsed = {}
    for name in (*ROW_PAGES, "atlas.html"):
        parser = _RowWiring()
        parser.feed(rendered(name))
        parsed[name] = parser
    return parsed.__getitem__


@pytest.mark.parametrize("name", ROW_PAGES)
def test_no_table_cell_expands_on_its_own(
    name: str, row_wiring: Callable[[str], _RowWiring]
) -> None:
    """No `<td>` or `<th>` on a page with a site table holds a `<details>`: a row's
    detail is its popover. The replay table's own disclosure wraps the whole table."""
    wiring = row_wiring(name)
    assert wiring.rows, name
    assert wiring.cells > len(wiring.rows), name
    assert wiring.cell_details == 0, name


@pytest.mark.parametrize("name", ROW_PAGES)
def test_every_row_with_detail_is_wired_to_one_popover(
    name: str, row_wiring: Callable[[str], _RowWiring]
) -> None:
    """Every body row of `results.html` names its canonical result page and opens in the
    table's one shared result popover (`data-result-popover`, mirroring `frontier.html`'s
    `data-case-popover`, `think-v1qe`); the homepage's compact recent table keeps its
    per-row static fallback popovers (`data-row-popover`). Both keep an ordinary
    `<a class="site-row-open">` link for no-JS readers, place popovers outside every
    table with one close control, and leave `tabindex` to `row-popover.js`."""
    wiring = row_wiring(name)
    if name == render_overview.RESULTS_PAGE:
        seen_rows: list[str] = []
        for attributes, triggers in wiring.rows:
            row_id = attributes.get("data-result-row")
            href = attributes.get("data-result-href")
            assert row_id, attributes
            assert href == f"result/{row_id}.html", attributes
            assert attributes.get("aria-label"), row_id
            assert "tabindex" not in attributes, row_id
            assert triggers == [href], row_id
            seen_rows.append(row_id)
        assert len(seen_rows) == len(set(seen_rows)), name
        assert set(wiring.popovers) == {overview_sections.RESULT_POPOVER_ID}, name
        assert not wiring.inside_tables, name
        popover = wiring.popovers[overview_sections.RESULT_POPOVER_ID]
        assert wiring.ids[overview_sections.RESULT_POPOVER_ID] == 1
        assert "popover" in popover
        assert "data-result-popover" in popover
        assert (popover.get("class") or "").split()[0] == "site-popover"
        assert popover.get("role") == "dialog"
        assert popover.get("aria-label") == "Result record"
        assert wiring.closers[overview_sections.RESULT_POPOVER_ID] == 1
        return
    targets: list[str] = []
    for attributes, triggers in wiring.rows:
        target = attributes.get("data-row-popover")
        assert target, attributes
        assert attributes.get("aria-label"), target
        assert "tabindex" not in attributes, target
        assert triggers == [f"result/{target.removeprefix('pop-result-')}.html"], target
        targets.append(target)
    assert len(targets) == len(set(targets)), name
    assert set(targets) == set(wiring.popovers), name
    assert not wiring.inside_tables, name
    for target, popover in wiring.popovers.items():
        assert wiring.ids[target] == 1, target
        assert "popover" in popover, target
        assert (popover.get("class") or "").split()[0] == "site-popover", target
        assert popover.get("role") == "dialog", target
        assert popover.get("aria-labelledby") == f"{target}-title", target
        assert wiring.ids[f"{target}-title"] == 1, target
        assert wiring.closers[target] == 1, target


def test_the_tables_with_row_detail_are_the_ones_named(
    overview: overview_data.Overview, row_wiring: Callable[[str], _RowWiring]
) -> None:
    """The recent table on the overview keeps per-row popovers for its compact slice,
    while `results.html` carries one shared result popover (`pop-result`, `think-v1qe`);
    the frontier table's rows open the case popover instead (`think-necq`)."""
    recent = {f"pop-result-{r.id.lower()}" for r in _recent_entries(overview)}
    assert recent
    assert set(row_wiring("index.html").popovers) == recent
    assert {attrs["data-result-row"] for attrs, _ in row_wiring("results.html").rows} == {
        r.id.lower() for r in overview.results
    }
    assert set(row_wiring("results.html").popovers) == {overview_sections.RESULT_POPOVER_ID}
    assert not row_wiring("atlas.html").popovers


@pytest.mark.parametrize("name", ROW_PAGES)
def test_a_page_with_row_detail_carries_the_row_and_popover_scripts(
    name: str, rendered: Callable[[str], str], served: Callable[[str], str]
) -> None:
    """The row script makes the row the control, and the popover script typesets a
    popover's math when it opens and closes it when a link inside is followed."""
    page = rendered(name)
    whole = served(name)
    for script in (
        render_overview.ROW_POPOVER_SCRIPT,
        render_overview.POPOVER_SCRIPT,
        render_overview.TABLE_SCRIPT,
    ):
        assert page.count(_asset_tag(script, name)) == 1, script.name
        assert script.read_text(encoding="utf-8") in whole, script.name


def test_a_result_rows_popover_body_comes_from_one_function(
    overview: overview_data.Overview, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`result_row_popover_body` is the one source of what a result's row opens to, on
    the overview's recent table and on the results page alike: the result's whole
    overview. It is written once, as the result's fragment beside the pages; a row's
    popover names that fragment and holds the short detail, and no cell repeats either."""
    from devtools import result_overview  # noqa: PLC0415

    result = overview_sections.recent_results(overview)[0]
    body = overview_sections.result_row_popover_body(result, overview)
    assert body == result_overview.result_popover_html(result, overview)
    assert body.startswith(
        f'<div class="site-result" data-result-overview="{result.id.lower()}">'
    )

    def marked(
        result: overview_data.Result, _: overview_data.Overview, **_metadata: object
    ) -> str:
        return f"<p>BODY OF {result.id}</p>"

    monkeypatch.setattr(overview_sections, "result_row_popover_body", marked)
    fragments = render_overview.result_fragments()
    assert [file.name for file in fragments] == [
        f"result/{row.id.lower()}.html" for row in overview.results
    ]
    for file, row in zip(fragments, overview.results, strict=True):
        assert f"BODY OF {row.id}" in file.html
        assert "<main " in file.html
        heading = re.search(r"<h1\b[^>]*>(.*?)</h1>", file.html, re.DOTALL)
        assert heading is not None, row.id
        assert re.search(r'class=["\']?site-result-id["\']?>', heading[1]), row.id
        assert re.search(r'class=["\']?site-result-title["\']?>', heading[1]), row.id
        original = site_math.prepare(
            f"<h1>{html.escape(row.id)}: {overview_sections.tex_bounds(row.summary)}</h1>"
        )
        assert _visible_text(heading[1]) == _visible_text(original), row.id
        assert re.findall(r"<math\b.*?</math>", heading[1], re.DOTALL) == re.findall(
            r"<math\b.*?</math>", original, re.DOTALL
        ), row.id
        assert 'aria-label="Neighboring results"' in file.html
        for neighbor in re.findall(r'rel="(?:prev|next)" href="([^"]+)"', file.html):
            assert f"result/{neighbor}" in {page.name for page in fragments}
    results_table = overview_sections.results_table(overview)
    assert "BODY OF" not in results_table
    panel = _row_popover(results_table, overview_sections.RESULT_POPOVER_ID)
    assert "data-result-popover" in panel
    assert "data-result-body" in panel
    assert ">Open Result Record</a>" in panel
    assert "<dl" not in panel
    for row in overview.results:
        assert f'data-result-href="result/{row.id.lower()}.html"' in results_table
        assert f'href="result/{row.id.lower()}.html"' in results_table
    recent_table = overview_sections.recent_table(overview)
    assert "BODY OF" not in recent_table
    for row in _recent_entries(overview):
        target = f"pop-result-{row.id.lower()}"
        assert f'data-row-pop-src="result/{row.id.lower()}.html"' in _row_popover(
            recent_table, target
        )
        assert f'href="result/{row.id.lower()}.html"' in _row_popover(recent_table, target)


def test_result_preview_keeps_claim_scope_and_links_with_full_context_in_fragment(
    overview: overview_data.Overview, result_bodies: dict[str, str]
) -> None:
    """Table rows link to complete records retaining each claim and its context."""
    for result in overview.results:
        detail = overview_sections.result_row(result, trigger="row", shared_popover=True)
        full = result_bodies[result.id]
        href = overview_sections.result_fragment(result.id)
        assert f'data-result-href="{href}"' in detail.attributes, result.id
        assert f'href="{href}"' in detail.trigger, result.id
        assert detail.popover == "", result.id
        legacy = overview_sections.result_row(result, trigger="row")
        assert f'data-row-pop-src="{href}"' in legacy.popover, result.id
        assert "<dl" not in legacy.popover, result.id
        assert (
            link_prose(
                overview_sections.prose_html(
                    result.record["claim"], between='</p><p class="site-result-claim">'
                )
            )
            in full
        ), result.id
        assert (
            link_prose(overview_sections.prose_html(result.record["significance"]["rationale"]))
            in full
        ), result.id
        for link in result.records:
            assert f'href="{html.escape(link.url, quote=True)}"' in full, result.id
            label = html.escape(link.label)
            if link.url == "frontier.html":
                label = "Finite Frontier"
            elif link.url == "asymptotics.html":
                label = "Asymptotic Frontier"
            elif match := re.fullmatch(r"cases/(\d+)\.html", link.url):
                label = "Case record, " + overview_data.math_html(f"n = {match.group(1)}")
            elif match := re.fullmatch(r"evidence (\d+)", link.label):
                evidence = result.record["evidence"][int(match.group(1)) - 1]
                label = f"<code>{html.escape(evidence)}</code>"
            assert f">{label}</a>" in full, result.id
        assert [int(n) for n in re.findall(r'data-overview-case="(\d+)"', full)] == [
            n for n in result_overview.scope(result) if n in overview.cases
        ], result.id
        assert f'data-novelty="{result.novelty}"' in full, result.id
        for key, label in (("composition", "Composition"), ("next_rung", "Next rung")):
            if result.record.get(key):
                assert f"<dt>{label}</dt>" in full, result.id
                assert link_prose(overview_sections.prose_html(result.record[key])) in full, (
                    result.id
                )


#: What the two pages that list results may weigh. The result overviews are 4.9 MB
#: between them; a page that carried them, as both once would have, crosses its ceiling.
#: The results page was 2.77 MB with 81 results on 3 October 2026, and its significance
#: column and legend added 43 KB that day (`think-m3m4`, `think-42dx`), which took it
#: past 2.8. The shell every page carried then, its faces and math, about 1.8 MB of each,
#: became the site's shared assets on 4 October 2026 (`site_assets`), which a page links
#: rather than carries, and each ceiling came down by as much, keeping the room it had:
#: the overview measured 2.32 MB that day and the results page 1.01 MB.
#: index.html's ceiling was 4,300,000 before that, and PR 305 raised it to 4,700,000 on
#: 2026-10-03 for the 51 regularized atlas drawings it inlines (285,963 bytes): its merge
#: with main then rendered the page at 4,448,100 bytes. Lowered by the same 1.8 MB, that
#: is 2,900,000 here; the merge of main into PR 305 on 2026-10-04 rendered the page at
#: 2,670,052 bytes, over 2,500,000 by less than the drawings weigh. The owner dropped the
#: choice of drawing that day (think-k8x9): a regularized case is drawn once, from its
#: view, and its house drawing no longer ships, which rendered the page at 2,404,813
#: bytes with the new-result stars, and the ceiling is 2,500,000 again, without the
#: fetch think-yozo planned for the second drawings. The results' short rows took both
#: past it on 6 October: 2,548,891 and 1,200,769 bytes with the six results of that
#: morning, and 2,680,770 and 1,332,411 with Hosono's ten check2 results after them,
#: about 13 KB a result on each page. Each ceiling keeps about a hundred kilobytes above
#: the second measurement. Merged with main's T-101 the same day, as T-102 to T-111, they
#: measured 2,727,614 and 1,379,239 bytes, above both earlier ceilings and about 70 KB
#: under these. The prepared canonical pages of 7 October 2026 set 600,000 and 800,000
#: with 115 results registered. The intake pass of 10 October took the register to 145,
#: and the pages measured 627,942 and 822,485 bytes before the homepage's compaction.
#: The native homepage SVG preview and inert compressed expansion payload measured
#: 1,172,468 bytes on 10 October 2026; the retained startup budget is 1,300,000 bytes.
#: Merged with that layout on 11 October, the results page measured 843,037 bytes at
#: 146 results, and its ceiling kept about a hundred kilobytes above that. With the seven
#: days' arrivals and the weekly rollup above its table it measured 924,981 bytes at 160
#: results on 14 October, about six results under that ceiling, while the 14 October
#: intake registers about thirty (#514's review A, finding A2). That intake took the
#: register to 184 results and the table alone to 976,783 bytes, about 3.5 kB a row
#: (#602); with the two sections above it the page measured 1,046,291 bytes. The 18
#: October measurement of the table alone at 212 results is 1,141,207 bytes, without
#: repeating record bodies; three-run desktop/mobile, light/dark and no-JS checks pass
#: (CLS <=0.001, LCP <=576 ms, longest task <=153 ms, blocking <=123 ms), and the ceiling
#: moved to 1,250,000. Those timing figures are the table-only page's. At 217 results on
#: 19 October, when #514 merged main, the page measured 1,157,668 bytes without #514's two
#: sections and 1,203,554 with them: they cost 45,886 bytes and halve the headroom, from
#: 92,332 to 46,446 bytes (#514's review D, finding D1). No timing has been measured on
#: the page with the sections as of 19 October; `think-v1qe` owns that measurement and
#: the runway. The
#: ceiling holds the page through `RESULTS_ROOM_THROUGH` results
#: (`test_the_results_page_has_room_through_its_room_count`).
#: On 22 October, shared sprite-backed popover controls bring the complete 228-result
#: page to 1,324,108 bytes (+75,893 over main). The measured 1,400,000 ceiling leaves
#: 75,892 bytes, about 15 rows at the current P90 row plus recent entry (4,917 bytes).
#: think-xgqg records browser measurements; the upstream 238-result runway below is retained.
#: On 26 October the 250-result page measures 1,418,298 bytes, past 1,400,000, at a P90 row
#: of 4,674 bytes; the ceiling moves to 1,500,000, room for about 17 more rows (think-v1qe).
#: On 5 November #914's seven results take the page to 273 results and 1,511,394 source
#: bytes, past 1,500,000, at a P90 row of 4,661 bytes; the ceiling moves to 1,600,000, room
#: for 18 more rows (think-v1qe). After their review and adoptions the page measures
#: 1,512,211 bytes on 6 November, so the 18 rows reach 1,596,109 bytes, 3,891 below the
#: ceiling at 291 results, less than one row. On 12 November #967's T-297 takes the page to
#: 297 results and 1,600,513 source bytes, past 1,600,000, at a P90 row of 4,587 bytes; the
#: ceiling moves to 1,700,000, room for 21 more rows (think-v1qe). On 18 November #1009's
#: T-314 to T-326 take the page to 326 results and 1,706,120 source bytes, past 1,700,000,
#: at a P90 row of 4,507 bytes; the ceiling moves to 1,800,000, room for 20 more rows
#: (think-v1qe). On 20 November #1035 carries T-057's sources down the chain at 211, 182
#: and 156 and registers no result: its credit lines add 3,441 bytes to the 327-result
#: page, 1,716,490 source bytes against main's 1,713,049, and at a P90 row of 4,512 bytes
#: the room through 346 projects to 1,802,218, past 1,800,000 (hosted run 44271657178).
#: The ceiling moves to 1,900,000, the 100,000-byte step think-k8vt sets for intake: room
#: for 40 more rows, so the imports of the following days fit without another raise; the
#: 2,000,000-byte hard limit is then about 62 rows away (think-v1qe).
#: On 13 December 2026 (`think-v1qe`) replacing the 391 per-row result popovers on
#: `results.html` with one shared result popover (`pop-result`, mirroring `frontier.html`'s
#: `case_popover`) while keeping KPress/KaTeX sans math in table cells reduces
#: `results.html` from 1,999,898 to 1,325,724 source bytes at 391 results (P90 row 4,503
#: bytes). The measured ceiling tightens to 1,700,000 bytes (300,000 below
#: `HARD_HTML_LIMIT`), leaving 374,276 bytes (82 more rows with 5,030 to spare, room
#: through 473 results; 149 rows through 540 to the 2,000,000 hard limit).
#: On 24 December 2026 (`think-pz9e`), backfilling 53 historical literature results
#: (`T-477..T-529`, 529 total) takes `results.html` to 1,875,017 bytes; the measured
#: ceiling moves to 1,950,000 bytes (matching `site_urls.PAGE_BUDGET_EXCEPTIONS`),
#: leaving room through 540 results.
#: On 28 December 2026 (Wave 6 PR 3, think-752p), deduplicating the 17 static V/C/S
#: rubric tooltip strings from every table row into one `data-site-rung-meanings` map
#: read by `rating-tooltips.js` (keeping prepared KaTeX in both tables) reduces the
#: 573-result page (`T-556..T-573`) from 2,024,975 to 1,897,831 bytes (P90 row 4,723
#: bytes); the measured ceiling tightens to 1,950,000 bytes (matching
#: `site_urls.PAGE_BUDGET_EXCEPTIONS`), leaving room through 583 results.
#: On 29 December 2026 (#1496, think-tqpp), T-586 and T-587 take the 587-result page to
#: 1,955,316 bytes (P90 row 4,761 bytes), past 1,950,000; the measured ceiling moves to
#: 2,000,000 bytes, `HARD_HTML_LIMIT` (matching `site_urls.PAGE_BUDGET_EXCEPTIONS`),
#: leaving room through 596 results. The table's lightening is think-onf6.
#: On 29 December 2026 (think-onf6), each significance meter's five classed bars become
#: bare `<i></i>` that `site.css` fills from the meter's `data-level`, which reduces the
#: 601-result page (`T-593..T-601`) from 2,004,306 to 1,837,786 bytes at ac4a4fda55 (P90
#: row 4,460 bytes; `devtools.measure_results_page`; 1,838,594 bytes at 10e8d03bee); the
#: measured ceiling tightens to 1,900,000 bytes (matching
#: `site_urls.PAGE_BUDGET_EXCEPTIONS`), leaving room through 614 results and through 637
#: to `HARD_HTML_LIMIT`.
PAGE_CEILINGS = {"index.html": 1_300_000, render_overview.RESULTS_PAGE: 1_900_000}
#: How many results the results page's ceiling was set to hold, each result past the
#: register's count at what the table's 90th-percentile row costs now and an average
#: entry of the seven days: 160 on 14 October and 40 more, then, at 1,250,000 bytes, 217
#: on 19 October and 8 more (4,603 + 291 bytes each, about 9 results in the 46,446 bytes
#: left), then, at 1,300,000 bytes, 229 on 22 October and 9 more (4,654 + 263 bytes
#: each, in the 48,385 bytes left). A fixed count, so the room does not slide up with
#: every registration (#514's review B, finding B1). The intake that passes the count
#: re-measures the page, its timing included, and lightens the table (`think-onf6`);
#: while the ceiling stood below `HARD_HTML_LIMIT` it could instead move the ceiling as
#: a measured choice (`think-v1qe`): at 1,500,000 bytes, 250 on 26 October
#: and 17 more (4,674 bytes each, in the 81,702 bytes left), timing not re-measured; at
#: 1,600,000 bytes, 273 on 5 November and 18 more (4,661 bytes each, in the 88,606 bytes
#: left), timing not re-measured; at 1,512,211 bytes on 6 November the margin at 291 is
#: 3,891 bytes; at 1,700,000 bytes, 297 on 12 November and 21 more (4,587 bytes each, in
#: the 99,487 bytes left, 3,160 to spare), timing not re-measured; at 1,800,000 bytes, 326
#: on 18 November and 20 more (4,507 bytes each, in the 93,880 bytes left, 3,740 to
#: spare), timing not re-measured; at 1,900,000 bytes, 327 on 20 November and 40 more
#: (4,512 bytes each, in the 183,510 bytes left, 3,030 to spare), timing not re-measured;
#: at 2,000,000 bytes, 375 on 7 December and 16 more (4,495 bytes each, in the 75,845 bytes
#: left, 3,925 to spare), timing not re-measured; after the 13 December lightening
#: (`think-v1qe`), at 1,700,000 bytes, 391 results (1,325,724 bytes) and 82 more (4,503
#: bytes each, in the 374,276 bytes left, 5,030 to spare), timing not re-measured; on 24
#: December 2026 (`think-pz9e`), at 1,950,000 bytes, 529 results (1,875,017 bytes) and 11
#: more through 540; on 29 December 2026 (#1496, think-tqpp), at 2,000,000 bytes
#: (`HARD_HTML_LIMIT`), 587 results (1,955,316 bytes) and 9 more through 596 (4,761 +
#: 0 bytes each, the seven days' arrivals costing the page nothing since they moved to
#: their own page, in the 44,684 bytes left, 1,835 to spare), timing not re-measured; no
#: later intake can move it again, and the table's lightening is think-onf6. The test
#: asserts the count itself since 29 December 2026: review A of PR 1499 (finding A2)
#: found that main held 585 results against a room count of 583 while it stayed green,
#: because the projection adds no rows once the register passes the count. After the 29
#: December 2026 lightening (think-onf6), at 1,900,000 bytes, 601 results (1,837,786
#: bytes at ac4a4fda55) and 13 more through 614 (4,460 bytes each, in the 62,214 bytes
#: left, 4,234 to spare; at 10e8d03bee, 61,406 left and 3,426 to spare), timing
#: re-measured (`devtools.measure_results_page load`); the intake that passes 614 may
#: move the ceiling one measured step to `HARD_HTML_LIMIT`, which holds 36 such rows,
#: through 637, and past that the table is lightened again.
RESULTS_ROOM_THROUGH = 614


def test_no_page_carries_a_result_overview(
    page: str, results: str, overview: overview_data.Overview
) -> None:
    """A result's overview is fetched when its row is opened, never written into a page:
    the two pages that list results hold only each row's short detail and the address
    of its overview, and stay under their ceilings. The overviews are served from one
    directory that no page's address shadows."""
    for name, html_text in (("index.html", page), (render_overview.RESULTS_PAGE, results)):
        assert "data-result-overview=" not in html_text, name
        assert 'class="site-result"' not in html_text, name
        size = len(html_text.encode("utf-8"))
        print(f"{name}: {size:,} source bytes / {PAGE_CEILINGS[name]:,} ceiling")
        assert size < PAGE_CEILINGS[name], f"{name} is {size:,} bytes"
    sources = re.findall(r'data-result-href="([^"]+)"', results)
    assert sources == [
        overview_sections.result_fragment(result.id)
        for result in overview_sections.recent_results(overview)
    ]
    assert set(re.findall(r'data-row-pop-src="([^"]+)"', page)) == {
        overview_sections.result_fragment(result.id) for result in _recent_entries(overview)
    }
    assert results.count("data-result-popover") == 1
    assert page.count("data-result-popover") == 0
    directory = overview_sections.RESULT_FRAGMENTS
    assert directory == "result"
    served = {
        name.split("/", 1)[0].removesuffix(".html") for name in render_overview.SITE_PAGES
    }
    assert directory not in served
    assert render_overview.ROW_POPOVER_SCRIPT.read_text(encoding="utf-8").count(
        "data-result-popover"
    )


def test_the_results_page_has_room_through_its_room_count(results: str) -> None:
    """The archive keeps its existing ceiling through `RESULTS_ROOM_THROUGH` results,
    at the current 90th-percentile row cost. Recent arrivals live on their own page, so
    they no longer consume archive runway. The target remains a fixed result count, and
    the test fails once the register passes it."""
    table = results[results.index("site-table site-results") : results.index("</table>")]
    found = re.findall(r'<tr id="t-\d+".*?</tr>', table, re.DOTALL)
    rows = sorted(len(row.encode()) for row in found)
    row = rows[int(len(rows) * 0.9)]
    size = len(results.encode("utf-8"))
    assert len(found) <= RESULTS_ROOM_THROUGH, (
        f"results.html holds {len(found)} results, past RESULTS_ROOM_THROUGH = "
        f"{RESULTS_ROOM_THROUGH}: the intake that passes the count re-measures the page, "
        "its timing included (devtools.measure_results_page), and moves the count only "
        "with the ceiling, as the comment above RESULTS_ROOM_THROUGH says: one measured "
        "step up to HARD_HTML_LIMIT (think-k8vt), which never moves, and past that the "
        "table is lightened (think-onf6)"
    )
    more = RESULTS_ROOM_THROUGH - len(found)
    projected = size + more * row
    print(
        f"results.html: {size:,} bytes at {len(found)} results + {more} x {row:,} "
        f"= {projected:,} / {PAGE_CEILINGS[render_overview.RESULTS_PAGE]:,}"
    )
    assert projected < PAGE_CEILINGS[render_overview.RESULTS_PAGE]
    ceiling = site_urls.PAGE_BUDGET_EXCEPTIONS[render_overview.RESULTS_PAGE][0]
    assert ceiling == PAGE_CEILINGS[render_overview.RESULTS_PAGE]


#: What a row of the results table spends on its significance meter, the label and the
#: five bare bars (`overview_sections.significance_mark`): measured on 29 December 2026
#: (think-onf6) by `devtools.measure_results_page`, down from 508 bytes a row on average
#: with five classed bars.
RESULTS_ROW_METER_BYTES = 231


def test_a_results_row_carries_its_meter_in_its_lightened_shape(results: str) -> None:
    """Every row of the results table holds one significance meter, five bare bars and
    nothing more, in `RESULTS_ROW_METER_BYTES`: a class, a fill or an attribute put back
    on the bars would cost every row again, which is the weight think-onf6 took off the
    page. The tool's parts are the room test's rows, so the two read one page alike."""
    from devtools import measure_results_page  # noqa: PLC0415

    found = measure_results_page.measure(results)
    shares = {share.name: share for share in found.parts}
    bars = shares["significance bars"]
    meter = shares["significance meter"]
    assert bars.rows == meter.rows == found.rows
    assert bars.most + meter.most == RESULTS_ROW_METER_BYTES, (bars, meter)
    assert bars.total + meter.total == RESULTS_ROW_METER_BYTES * found.rows
    table = results[results.index("site-table site-results") : results.index("</table>")]
    marks = re.findall(
        r'<span class="site-significance-bars" aria-hidden="true">(.*?)</span>', table
    )
    assert len(marks) == found.rows
    assert set(marks) == {
        overview_sections.SIGNIFICANCE_BAR * overview_sections.SIGNIFICANCE_TOP
    }
    assert (
        found.p90_row
        == sorted(
            len(row.encode()) for row in re.findall(r'<tr id="t-\d+".*?</tr>', table, re.DOTALL)
        )[int(found.rows * 0.9)]
    )


def test_the_site_writes_each_result_overview_once_and_drops_a_withdrawn_one(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Each result, contributor page and forwarder is written and freshness checked.

    Withdrawn results and retired profiles are pruned; another builder's paper remains.
    """
    files = [
        render_overview.Page("index.html", "<p>page</p>"),
        render_overview.Page("result/t-001.html", "<p>one</p>\n"),
    ]
    (tmp_path / "result").mkdir()
    (tmp_path / "result" / "t-999.html").write_text("withdrawn", encoding="utf-8")
    paper = tmp_path / overview_sections.LOWER_BOUNDS_PAPER
    paper.parent.mkdir()
    paper.write_text("another build's", encoding="utf-8")
    render_overview.write_site(tmp_path, files)
    assert sorted(
        path.relative_to(tmp_path).as_posix() for path in tmp_path.rglob("*.html")
    ) == sorted(
        [
            "404.html",
            "index.html",
            "papers/n11-lower-bounds-explainer.html",
            "result/t-001.html",
            *(row.path for row in site_urls.load_registry() if row.status == "withdrawn"),
        ]
    )
    assert (tmp_path / "result" / "t-001.html").read_text(encoding="utf-8") == "<p>one</p>\n"
    monkeypatch.setattr(render_overview, "render_all", lambda: files[:1])
    monkeypatch.setattr(render_overview, "result_fragments", lambda: files[1:])
    monkeypatch.setattr(render_overview, "case_records", list)
    contributors = [
        render_overview.Page("profiles/index.html", "<p>profiles</p>"),
        render_overview.Page("profiles/levy.html", "<p>Levy</p>"),
    ]
    monkeypatch.setattr(render_contributors, "contributor_pages", lambda: contributors)
    forwarder = render_overview.Page("old.html", "<p>moved</p>")
    monkeypatch.setattr(render_overview, "forwarder_pages", lambda: [forwarder])
    assert [file.name for file in render_overview.render_site()] == [
        "index.html",
        "result/t-001.html",
        *(page.name for page in contributors),
        "old.html",
    ]
    # A forwarder is one of the files a render writes, so a build without it is stale.
    assert render_overview.main(["--output", str(tmp_path), "--check"]) == 1
    complete = [*files, *contributors, forwarder]
    render_overview.write_site(tmp_path, complete)
    assert render_overview.main(["--output", str(tmp_path), "--check"]) == 0
    profile = tmp_path / "profiles/levy.html"
    profile.write_text("changed profile", encoding="utf-8")
    assert render_overview.main(["--output", str(tmp_path), "--check"]) == 1
    render_overview.write_site(tmp_path, complete)
    profile.unlink()
    assert render_overview.main(["--output", str(tmp_path), "--check"]) == 1
    render_overview.write_site(tmp_path, complete)
    retired = tmp_path / "profiles/retired.html"
    retired.write_text("retired contributor", encoding="utf-8")
    assert render_overview.main(["--output", str(tmp_path), "--check"]) == 1
    render_overview.write_site(tmp_path, complete)
    assert not retired.exists()
    assert render_overview.main(["--output", str(tmp_path), "--check"]) == 0
    # The earlier profile directory holds only forwarders, so a file the build no longer
    # writes there is stale too.
    (tmp_path / render_overview.LEGACY_PROFILES_DIR).mkdir()
    retired = tmp_path / render_overview.LEGACY_PROFILES_DIR / "retired.html"
    retired.write_text("retired forwarder", encoding="utf-8")
    assert render_overview.main(["--output", str(tmp_path), "--check"]) == 1
    render_overview.write_site(tmp_path, complete)
    assert not retired.exists()
    assert render_overview.main(["--output", str(tmp_path), "--check"]) == 0
    (tmp_path / "result" / "t-001.html").write_text("changed", encoding="utf-8")
    assert render_overview.main(["--output", str(tmp_path), "--check"]) == 1


def test_check_finds_a_record_file_or_overview_left_from_another_build(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`--check` holds the directories the site writes whole, `result/` and `cases/`, to
    a fresh render: a file a later build would remove, a case dropped or a result
    withdrawn since, makes the build stale, as a missing or changed one does."""
    files = [
        render_overview.Page("index.html", "<p>page</p>"),
        render_overview.Page("cases/index.html", "<p>records</p>"),
    ]
    records = [render_overview.Page("cases/11.html", "<p>eleven</p>")]
    monkeypatch.setattr(render_overview, "render_all", lambda: files)
    monkeypatch.setattr(render_overview, "result_fragments", list)
    monkeypatch.setattr(render_overview, "case_records", lambda: records)
    monkeypatch.setattr(render_overview, "forwarder_pages", list)
    contributors = [
        render_overview.Page("profiles/index.html", "<p>profiles</p>"),
        render_overview.Page("profiles/levy.html", "<p>Levy</p>"),
    ]
    monkeypatch.setattr(render_contributors, "contributor_pages", lambda: contributors)
    assert render_overview.main(["--output", str(tmp_path)]) == 0
    assert render_overview.main(["--output", str(tmp_path), "--check"]) == 0
    (tmp_path / "cases" / "325.html").write_text("a dropped case", encoding="utf-8")
    assert render_overview.main(["--output", str(tmp_path), "--check"]) == 1
    render_overview.write_site(tmp_path, [*files, *records, *contributors])
    assert not (tmp_path / "cases" / "325.html").exists()
    assert render_overview.main(["--output", str(tmp_path), "--check"]) == 0


def test_a_result_row_popover_is_the_same_panel_in_both_tables(
    overview: overview_data.Overview,
) -> None:
    """`results.html` carries one shared result popover (`pop-result`, `think-v1qe`),
    while the homepage's compact recent table keeps per-row fallback popovers with the
    same expand control, close control and Open Result Record action."""
    entries = _recent_entries(overview)
    assert entries
    recent_table = overview_sections.recent_table(overview)
    results_table = overview_sections.results_table(overview)
    here = _row_popover(results_table, overview_sections.RESULT_POPOVER_ID)
    assert "data-result-popover" in here
    assert "data-result-body" in here
    assert 'popovertargetaction="hide" aria-label="Close">' in here
    assert ACTION.findall(here)
    for result in entries:
        target = f"pop-result-{result.id.lower()}"
        away = _row_popover(recent_table, target)
        face = overview_sections.headline_math_face(
            overview_sections.tex_bounds(result.summary)
        )
        assert f'<span class="site-card-label">{result.id}</span>' in away
        assert f'<p class="site-popover-value"{face} id="{target}-title">' in away
        assert 'popovertargetaction="hide" aria-label="Close">' in away
        assert ACTION.findall(away)
        assert "in the results table" not in away


def test_a_row_detail_escapes_its_words_and_keeps_its_html() -> None:
    """`row_detail` is the component: the row's attributes, its native trigger and its
    popover. The name, the label and the action's words are escaped; the trigger, the
    headline and the body are HTML and pass through."""
    detail = overview_sections.row_detail(
        "pop-x",
        name='a < b & "c"',
        trigger="<b>key</b>",
        label="A & B",
        title="<i>title</i>",
        body="<p>body</p>",
        action=("other.html#x", "Go <there>"),
    )
    assert detail.attributes == (
        'data-row-popover="pop-x" aria-label="a &lt; b &amp; &quot;c&quot;"'
    )
    assert detail.trigger == (
        '<button type="button" class="site-row-open" popovertarget="pop-x"><b>key</b></button>'
    )
    assert detail.popover.startswith(
        '<div class="site-popover site-row-pop" id="pop-x" popover role="dialog" '
        'aria-labelledby="pop-x-title">'
    )
    assert '<span class="site-card-label">A &amp; B</span>' in detail.popover
    assert 'id="pop-x-title"><i>title</i></p>' in detail.popover
    assert '<div class="site-row-pop-body"><p>body</p></div>' in detail.popover
    assert (
        '<a class="site-popover-action" href="other.html#x" data-go="page">Go &lt;there&gt;</a>'
    ) in detail.popover
    plain = overview_sections.row_detail(
        "pop-y", name="n", trigger="k", label="l", title="t", body="b"
    )
    assert "site-popover-actions" not in plain.popover
    assert "<template" not in plain.popover
    assert "data-row-pop-src" not in plain.popover
    assert overview_sections.plain_text("`s(11) >= 3`,  reported") == "s(11) >= 3, reported"


def test_a_deferred_row_body_waits_in_a_template_with_a_fallback_for_no_scripts(
    overview: overview_data.Overview,
) -> None:
    """A body too heavy to render once per row at load is held in a `<template>`, which
    `row-popover.js` places when the popover first opens (`tests/node/overview_rows`),
    with a `<noscript>` beside it for a reader whose template would stay inert. A body
    too heavy to carry at all is named instead (`source`), with the short form in its
    place for the script to replace; a body is one or the other. The result rows take
    the second way, on both tables, so neither holds a template."""
    held = overview_sections.row_detail(
        "pop-z",
        name="n",
        trigger="k",
        label="l",
        title="t",
        body="<p>long</p>",
        deferred=True,
        fallback="<p>short</p>",
    )
    assert (
        '<div class="site-row-pop-body"><template data-row-pop-body><p>long</p></template>'
        "<noscript><p>short</p></noscript></div>"
    ) in held.popover
    bare = overview_sections.row_detail(
        "pop-z", name="n", trigger="k", label="l", title="t", body="<p>long</p>", deferred=True
    )
    assert "<noscript>" not in bare.popover
    named = overview_sections.row_detail(
        "pop-z",
        name="n",
        trigger="k",
        label="l",
        title="t",
        body="<p>short</p>",
        source="beside/z.html?a=1&b=2",
    )
    assert (
        '<div class="site-row-pop-body" data-row-pop-src="beside/z.html?a=1&amp;b=2">'
        "<p>short</p></div>"
    ) in named.popover
    with pytest.raises(SystemExit, match="in a template or is fetched, not both"):
        overview_sections.row_detail(
            "pop-z",
            name="n",
            trigger="k",
            label="l",
            title="t",
            body="b",
            deferred=True,
            source="z",
        )
    results_table = overview_sections.results_table(overview)
    recent_table = overview_sections.recent_table(overview)
    assert "<template" not in results_table
    assert "<template" not in recent_table
    assert (
        results_table.count("data-result-popover")
        == results_table.count('<div class="site-popover site-row-pop"')
        == 1
    )
    assert recent_table.count("data-row-pop-src=") == recent_table.count(
        '<div class="site-popover site-row-pop"'
    )


def test_a_row_with_detail_takes_the_shared_wash_and_no_disclosure_style() -> None:
    """The row's hover wash is the shared table rule's; a row with detail, and a
    frontier row, which opens its case's record (think-necq), keeps it on keyboard
    focus, with a ring, and while its popover is open, and shows the pointer once its
    script has made it the control. No rule styles a `<details>` in a table."""
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    hover = css[css.index(".kpress .site-table tbody tr:hover {") :]
    assert "background: var(--site-wash);" in hover[: hover.index("}")]
    held = _rule(
        css,
        ".kpress\n  .site-table\n  tbody\n"
        "  tr:is([data-row-popover], [data-case-row], [data-result-row]):is(\n"
        "    :focus-visible,\n"
        '    [aria-expanded="true"]\n'
        "  )",
    )
    assert "background: var(--site-wash);" in held
    ring = _rule(
        css,
        ".kpress\n  .site-table\n  tbody\n"
        "  tr:is([data-row-popover], [data-case-row], [data-result-row]):focus-visible",
    )
    assert "outline: 2px solid var(--kpress-doc-accent);" in ring
    ready = _rule(
        css,
        ".kpress\n  .site-table\n  tbody\n"
        "  tr:is([data-row-ready], [data-case-row][aria-controls], "
        "[data-result-row][aria-controls])",
    )
    assert "cursor: pointer;" in ready
    trigger = css[css.index(".kpress .site-table .site-row-open {") :]
    for declaration in ("background: none;", "border: 0;", "color: inherit;", "font: inherit;"):
        assert declaration in trigger[: trigger.index("}")], declaration
    assert not re.search(r"\.site-(?:table|frontier)[^{}]*\b(?:details|summary)\b[^{}]*\{", css)


# ---------- Result filters: one bar on both tables of results (think-3pi5) ----------

#: The bar's controls, in its order: the row attribute each filters and how.
RESULT_FILTERS = [
    ("s", "min"),
    ("v", "min"),
    ("c", "min"),
    ("kind", ""),
    ("status", ""),
    ("current", ""),
    ("source", ""),
    ("n", "covers"),
    ("date", "age"),
    # The day the row reached the site, as an age like the date's (`?added-age=1`).
    ("added", "age"),
    # The four preset-only controls, out of the bar until a link sets them: the listed
    # project a row is attributed to, its significance exactly, the one day it arrived
    # (`?added=2026-10-12`, each day of the overview's seven) and the first day of a run
    # (`?added-since=2026-10-06`, the seven days' heading).
    ("project", "has"),
    ("s", ""),
    ("added", ""),
    ("added", "since"),
]

#: The bar's one checkbox, as `result_filters` writes it: its own label, after Status.
HIDE_SUPERSEDED = (
    '<label><input type="checkbox" data-filter="current"{checked}> Hide superseded</label>'
)

_COUNT = re.compile(r'(<span class="site-count"[^>]*>)[^<]*</span>')
_SELECTED = re.compile(
    r'<select data-filter="([a-z]+)"(?![^>]*data-preset)[^>]*>'
    r'(?:<option value="[^"]*">[^<]*</option>)*<option value="([^"]*)" selected>'
)


def _filter_bar(page: str) -> str:
    """A results table's tools bar as the page carries it, from its tag to its close."""
    match = re.search(
        r'<div class="site-table-tools site-result-filters">.*?</div>', page, re.DOTALL
    )
    assert match
    return match.group(0)


def _controls(bar: str) -> list[tuple[str, str]]:
    """Each control's row attribute and bound, in the bar's order."""
    found = []
    for attributes in re.findall(r"<(?:select|input)\b([^>]*)>", bar):
        key = re.search(r'data-filter="([^"]+)"', attributes)
        bound = re.search(r'data-bound="([^"]+)"', attributes)
        assert key, attributes
        found.append((key[1], bound[1] if bound else ""))
    return found


def _without_defaults(bar: str) -> str:
    """A bar less what is a table's own: its count, which option each select starts at,
    the value an input starts with and whether its checkbox starts checked."""
    bar = _COUNT.sub(r"\1</span>", bar).replace(" selected>", ">").replace(" checked>", ">")
    bar = re.sub(r' data-default-floor="[^"]*"| aria-pressed="(?:true|false)"', "", bar)
    return re.sub(r'(<input\b[^>]*?) value="[^"]*"', r"\1", bar)


def test_both_tables_of_results_carry_the_identical_filter_set(page: str, results: str) -> None:
    """The complete table exposes every filter while the static subset links to it."""
    assert "data-filter=" not in page.split('id="recent-results"', 1)[1].split("<h2", 1)[0]
    assert 'href="results.html#all-results" data-all-results' in page
    bar = _filter_bar(results)
    assert _controls(bar) == RESULT_FILTERS
    assert dict(_SELECTED.findall(bar)) == {
        "s": "",
        "v": "",
        "c": "",
        "kind": "",
        "status": "",
        "source": "",
    }
    assert HIDE_SUPERSEDED.format(checked="") in bar
    assert bar.count(" selected>") == bar.count("<select ") == 9
    assert bar.count("<input ") == 5


def test_the_filter_bar_is_one_helpers_and_reads_the_whole_register(
    overview: overview_data.Overview,
) -> None:
    """`result_filters` writes the bar for both tables, each passing where its own
    starts. Its choices come from the whole register, so a table that lists fewer
    results offers the same ones; only its count is the table's. Each rung select offers
    the rubric's levels above the lowest as floors, the top one bare."""
    recent = overview_sections.recent_results(overview)
    assert sorted(r.id for r in recent) == sorted(r.id for r in overview.results)
    assert [r.id for r in recent] == [
        r.id
        for r in sorted(
            overview.results,
            key=lambda r: (overview_sections.first_day(r.dated[1]), r.id),
            reverse=True,
        )
    ]
    every = overview_sections.RESULTS_DEFAULTS
    full = overview_sections.result_filters(overview, overview.results, every)
    part = overview_sections.result_filters(overview, recent, overview_sections.RECENT_DEFAULTS)
    few = overview_sections.result_filters(overview, recent[:3], every)
    assert full in overview_sections.results_table(overview)
    assert part not in overview_sections.recent_table(overview)
    assert "data-filter=" not in overview_sections.recent_table(overview)
    assert few.endswith(">3 results</span></div>")
    assert _COUNT.sub("", full) == _COUNT.sub("", few)
    assert _without_defaults(full) == _without_defaults(part)
    for defaults in (every, overview_sections.RECENT_DEFAULTS):
        assert overview_sections.result_filters(overview, [], defaults).endswith(
            ">0 results</span></div>"
        )
    assert overview_sections.rung_options("S") == [
        ("", "All"),
        ("2", "S2 and up"),
        ("3", "S3 and up"),
        ("4", "S4 and up"),
        ("5", "S5"),
    ]
    for scale in "VC":
        choices = overview_sections.rung_options(scale)
        assert choices[0] == ("", "All")
        assert choices[1] == ("1", f"{scale}1 and up")
        assert choices[-1] == ("5", f"{scale}5")
    statuses = re.search(r'<select data-filter="status">(.*?)</select>', full)
    assert statuses
    assert set(re.findall(r'<option value="([^"]+)"', statuses[1])) == {
        result.status for result in overview.results
    }
    # Kind offers the kinds the register holds, in the rubric's order and words: since 13
    # October 2026 formalization (T-154), straight after simplification.
    kinds = re.search(r'<label>Kind <select data-filter="kind">(.*?)</select>', full)
    assert kinds
    held = {result.record["kind"] for result in overview.results}
    offered = re.findall(r'<option value="([^"]*)"[^>]*>([^<]*)</option>', kinds[1])
    assert offered == [
        ("", "All"),
        *(
            (kind, overview_sections.topic_label(kind))
            for kind in check_results.KINDS
            if kind in held
        ),
    ]
    values = [value for value, _ in offered]
    assert ("formalization", "Formalization") in offered
    assert values.index("formalization") == values.index("simplification") + 1
    assert f' min="1" max="{max(overview.cases)}" ' in full
    assert 'data-bound="age" min="0" placeholder="any"> days</label>' in full
    assert 'data-bound="age" min="0" placeholder="any" value="180"> days</label>' in part
    assert overview_sections.count_text(3, 3) == "3 results"
    assert overview_sections.count_text(2, 3) == "2 of 3 results"


def _facets(tag: str) -> dict[str, str]:
    """A row's `data-*` attributes but for the ones that name it and its popover."""
    found = dict(re.findall(r'\sdata-([a-z-]+)="([^"]*)"', tag))
    return {
        key: value
        for key, value in found.items()
        if key not in {"result", "row-popover", "result-row", "result-href"}
    }


def test_every_facet_a_result_row_carries_has_a_filter_and_every_filter_a_facet(
    page: str, results: str, overview: overview_data.Overview
) -> None:
    """A row of either table carries the same facets, each from the register: whose
    result it is, its V, C and S levels, its kind, the listed projects it is attributed
    to, its status, whether it is current, which is to say not superseded, its cases, its
    date and the day the register took it in. The bar has a control for each and no
    control without one."""
    filtered = {key for key, _ in RESULT_FILTERS}
    recent = _recent_table(page)
    listed = {r.id for r in _recent_entries(overview)}
    for result in overview.results:
        record = result.record
        expected = {
            "source": "ours" if result.ours else "others",
            "v": record["verification"][1:],
            "c": record["confirmation"][1:],
            "s": str(record["significance"]["score"]),
            "kind": record["kind"],
            "project": " ".join(overview_sections.result_projects(result)),
            "status": result.status,
            "current": "false" if overview_sections.is_superseded(result) else "true",
            "n": overview_sections.result_cases(result),
            "date": overview_sections.first_day(result.dated[1]),
            "added": str(record.get("landed") or record["registered"]),
        }
        assert set(expected) == filtered
        tags = [_row(results, result.id).split(">", 1)[0]]
        if result.id in listed:
            tags.append(_recent_row(recent, result.id).split(">", 1)[0])
        for tag in tags:
            assert _facets(html.unescape(tag)) == expected, result.id
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", expected["date"]), result.id
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", expected["added"]), result.id
        if check_results.is_asymptotic(record["scope"]):
            assert expected["n"] in {"W(x)", "c*(k)", "δ_n", "asymptotic"}, result.id
        else:
            assert re.fullmatch(r"\d+(?:-\d+)?(?: \d+(?:-\d+)?)*", expected["n"]), result.id


def test_a_results_cases_and_date_are_written_for_the_filters() -> None:
    """A result's cases are a list of counts and ranges, and a date the register gives
    to the year or the month is the first day of it, so both order as the script reads
    them."""

    def cases(scope: dict) -> str:
        record = {"id": "T-900", "scope": scope}
        result = overview_data.Result(record, group="", credit="", ours=True)
        return overview_sections.result_cases(result)

    assert cases({"n_values": [11]}) == "11"
    assert cases({"n_values": [17, 18]}) == "17 18"
    assert cases({"n_values": [26, 18, 19, 20, 21]}) == "18-21 26"
    assert cases({"n_min": 1, "n_max": 100}) == "1-100"
    assert overview_sections.first_day("1979") == "1979-01-01"
    assert overview_sections.first_day("2005-03") == "2005-03-01"
    assert overview_sections.first_day("2026-09-04") == "2026-09-04"


def test_the_results_page_starts_with_every_result_showing(
    results: str, overview: overview_data.Overview
) -> None:
    """The results page's bar starts with Significance at All, no maximum age and
    Hide superseded clear, so no row is `hidden` in its HTML and its count is the whole
    register's."""
    for result in overview.results:
        tag = _row(results, result.id).split(">", 1)[0] + ">"
        assert not tag.endswith(" hidden>"), result.id
    assert f">{len(overview.results)} results</span>" in _filter_bar(results)
    assert HIDE_SUPERSEDED.format(checked="") in _filter_bar(results)
    assert re.findall(r'<tr id="(t-\d+)"', results) == [
        result.id.lower() for result in overview_sections.recent_results(overview)
    ]


def test_hide_superseded_starts_checked_on_the_overview_and_clear_on_the_results_page(
    page: str, results: str, overview: overview_data.Overview
) -> None:
    """Superseded entries are omitted from the recent subset and retained in the full table."""
    assert overview_sections.RECENT_DEFAULTS.hide_superseded is True
    assert overview_sections.RESULTS_DEFAULTS.hide_superseded is False
    assert HIDE_SUPERSEDED.format(checked="") in _filter_bar(results)
    recent = _recent_table(page)
    for result in overview.results:
        superseded = overview_sections.is_superseded(result)
        flag = f'data-current="{"false" if superseded else "true"}"'
        assert flag in _row(results, result.id).split(">", 1)[0]
        if f'data-result="{result.id.lower()}"' in recent:
            assert not superseded
            assert flag in _recent_row(recent, result.id).split(">", 1)[0]
    assert len(_recent_entries(overview)) < len(overview.results)


def test_rows_outside_a_tables_defaults_are_hidden_in_the_html_and_stay_in_it(
    overview: overview_data.Overview,
) -> None:
    """Under defaults that hide rows, as the overview's are, a row outside them is
    `hidden` in the HTML, never left out of it, and the count is written for the rows
    left, so the first paint is the filtered table. Both tables are the one table, so
    the results page's is rendered here under the overview's defaults."""
    defaults = overview_sections.RECENT_DEFAULTS
    reference = overview_sections.reference_date(overview)
    table = overview_sections.results_table(overview, defaults)
    shown = 0
    for result in overview.results:
        tag = _row(table, result.id).split(">", 1)[0] + ">"
        keeps = overview_sections.shown_by_default(result, defaults, reference)
        assert tag.endswith(" hidden>") == (not keeps), result.id
        shown += keeps
    assert 0 < shown < len(overview.results)
    assert f"{shown} of {len(overview.results)} results</span>" in _filter_bar(table)
    assert table.count("<tr ") == len(overview.results)


def test_a_row_named_by_the_address_shows_whatever_the_filters_hide() -> None:
    """A link to a result's row (`results.html#t-048`) must land on the row even
    when the default filter hides it. With scripts `table.js` keeps the row the fragment
    names, which `tests/node/overview_table/filters.test.mjs` runs; without them one
    rule shows a hidden row that is the target, as a table row and, on a phone, as the
    card a results row is there. A targeted row takes the wash in every site table."""
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    hidden = css[css.index("\n.site-table tr[hidden] {") :]
    assert "display: none;" in hidden[: hidden.index("}")]
    target = css[css.index("\n.site-table tr[hidden]:target {") :]
    assert "display: table-row;" in target[: target.index("}")]
    assert css.index("\n.site-table tr[hidden] {") < css.index(
        "\n.site-table tr[hidden]:target {"
    )
    phone = css[css.index("  .site-results tr[hidden]:target {") :]
    assert "display: grid;" in phone[: phone.index("}")]
    wash = css[css.index("\n.kpress .site-table tbody tr:target {") :]
    assert "background: var(--site-wash);" in wash[: wash.index("}")]


def test_without_scripts_no_row_stays_filtered() -> None:
    """A reader without scripts cannot change a filter, so the default must not hide
    anything from them: under `scripting: none` every row shows, as a table row or, on a
    phone, as the results table's card, and the bar, which would do nothing, is not
    shown."""
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    block = css[css.index("\n@media (scripting: none) {") :]
    block = block[: block.index("\n}\n")]
    assert ".site-result-filters {\n    display: none;" in block
    assert ".site-table tbody tr[hidden] {\n    display: table-row;" in block
    phone = css[css.index("\n@media (scripting: none) and (width < 40rem) {") :]
    phone = phone[: phone.index("\n}\n")]
    assert ".site-results tbody tr[hidden] {\n    display: grid;" in phone


def test_secondary_cell_content_is_quiet(results: str) -> None:
    """What a credit builds on, in a table of results, and a finder under a frontier
    bound take the one quiet style: the support colour in the sans face."""
    from devtools.render_frontier_page import frontier_cases, table_html  # noqa: PLC0415

    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    rule = css[css.index("\n.site-cell-quiet {") :]
    rule = rule[: rule.index("}")]
    assert "color: var(--site-support-color);" in rule
    assert "font-family: var(--kpress-font-sans);" in rule
    assert '<span class="site-cell-quiet">after ' in results
    assert "site-col-credit site-cell-quiet" not in results
    assert 'class="site-frontier-note site-cell-quiet"' in table_html(frontier_cases())


def _old_addresses() -> set[str]:
    """Every address a paper used to have, in every form a link may take: its path under
    the site's root, its directory where it was a directory's index, and either as an
    address on the deployed site."""
    old = {
        *(old for old, _ in render_overview.MOVED_PAGES),
        *(old.removesuffix("index.html") for old, _ in render_overview.MOVED_PAGES),
        *(old for old, _ in render_overview.MOVED_FILES),
    }
    return old | {render_overview.SITE_URL + address for address in old}


def test_a_paper_is_named_by_its_slug_in_the_source_and_on_the_site() -> None:
    """`conventions.md`: a paper has one name, its slug, which says the case, the subject
    and the kind of paper. The site serves it at `papers/<slug>.html`; the registry
    connects that address to its renderer, templates, tests and Pages scope. The methods
    survey retains its private packing_methods module and packing-methods templates."""
    import importlib  # noqa: PLC0415

    from devtools.pages_scope import BUILDER_INPUTS, load_workflow  # noqa: PLC0415

    slugs = tuple(paper.slug for paper in render_overview.PAPERS)
    assert slugs == (
        "n11-lower-bounds-explainer",
        "n11-threshold-bound-review",
        "n11-optimality-review",
        "square-packing-methods-survey",
    )
    packing = overview_data.REPO / "packing"
    jobs = load_workflow()["jobs"]
    skip_notices = next(
        step["run"]
        for step in jobs["scope"]["steps"]
        if step.get("name") == "Say why each skipped page is not built"
    )
    for slug in slugs:
        name = slug.replace("-", "_")
        private_name = "packing_methods" if slug == render_overview.PACKING_METHODS else name
        assert render_overview.paper_record(slug).module == f"devtools.render_{private_name}"
        renderer = importlib.import_module(render_overview.paper_record(slug).module)
        assert render_overview.paper_record(slug).title == renderer.TITLE
        assert slug == renderer.SLUG
        assert renderer.SITE_PATH == render_overview.paper_path(slug) == f"papers/{slug}.html"
        assert renderer.SITE_PATH in render_overview.SITE_PAGES
        assert renderer.SITE_ROOT == render_overview.PAPERS_ROOT == "../"
        assert renderer.SITE_PATH in {paper.href for paper in overview_sections.PAPERS}
        template_name = private_name.replace("_", "-")
        for template in (f"{template_name}-article.md", f"{template_name}-shell.html"):
            assert (render_overview.TEMPLATES / template).is_file(), template
        tests = packing / "tests"
        assert (tests / f"test_render_{private_name}.py").is_file() or (
            tests / f"test_{private_name}.py"
        ).is_file(), slug
        assert name in BUILDER_INPUTS, slug
        assert name in {line.split(" ", 1)[0] for line in skip_notices.splitlines()}, slug
    assert render_overview.paper_path("a-b", ".pdf") == "papers/a-b.pdf"


def test_reviewed_paper_titles_are_used_across_the_site(
    rendered: Callable[[str], str],
) -> None:
    """Independent editorial expectations require review when a paper title changes.

    Chicago title case keeps internal articles and short prepositions lowercase,
    capitalizes Are, preserves Trump, and leaves mathematical n and s unchanged.
    Check the reader's cards too, rather than only comparing their input records.
    """
    reviewed = {
        "n11-lower-bounds-explainer": "New Lower Bounds for Square Packing for n = 11",
        "n11-threshold-bound-review": (
            "A Review of the Certified Lower Bound s(11) > 31/8 for 11 Squares"
        ),
        "n11-optimality-review": (
            "A Review of the Optimality Proof of the Trump Packing of 11 Squares"
        ),
        "square-packing-methods-survey": "How Record Square Packings Are Found",
    }
    assert {paper.slug: paper.title for paper in render_overview.PAPERS} == reviewed
    assert render_overview.paper_title_problems() == []
    expected = {render_overview.paper_path(slug): title for slug, title in reviewed.items()}
    expected |= {
        "tutorial.html": "Square Packing from First Principles",
        "tutorial-advanced.html": "Square Packing, Search, and Proof",
    }
    selected = {
        "index.html": {
            "tutorial.html",
            "tutorial-advanced.html",
            overview_sections.LOWER_BOUNDS_PAPER,
        },
        "papers.html": {render_overview.paper_path(slug) for slug in reviewed},
        "tutorials.html": {"tutorial.html", "tutorial-advanced.html"},
    }
    for name, destinations in selected.items():
        page = rendered(name)
        assert {href for href, _, _ in _page_cards(page)} == destinations
        for href in destinations:
            value, _ = _page_card_parts(page, href)
            assert card_text(value) == expected[href], (name, href)


def test_paper_title_check_rejects_card_front_series_and_source_drift(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    from devtools import render_n11_optimality_review as renderer  # noqa: PLC0415

    assert render_overview.paper_title_problems(sources=()) == []
    paper = overview_sections.PAPERS[0]
    with monkeypatch.context() as patch:
        patch.setattr(
            overview_sections,
            "PAPERS",
            (paper._replace(title=paper.title.lower()), *overview_sections.PAPERS[1:]),
        )
        assert any("Papers card" in p for p in render_overview.paper_title_problems(sources=()))
    with monkeypatch.context() as patch:
        bad = tuple(
            (href, label, title.lower(), note)
            if href == paper.href
            else (href, label, title, note)
            for href, label, title, note in overview_sections.PAGES
        )
        patch.setattr(overview_sections, "PAGES", bad)
        assert any(
            "Overview card" in p for p in render_overview.paper_title_problems(sources=())
        )
    with monkeypatch.context() as patch:
        patch.setattr(renderer, "FRONT", renderer.FRONT._replace(title=renderer.TITLE.lower()))
        assert any(".FRONT:" in p for p in render_overview.paper_title_problems(sources=()))
    series = renderer.FRONT.series
    assert series is not None
    with monkeypatch.context() as patch:
        bad_series = series._replace(
            parts=(
                series.parts[0]._replace(
                    title=series.parts[0].title.replace("n = 11", "N = 11")
                ),
                *series.parts[1:],
            )
        )
        patch.setattr(renderer, "FRONT", renderer.FRONT._replace(series=bad_series))
        assert any(".series[" in p for p in render_overview.paper_title_problems(sources=()))
    source = tmp_path / "paper-links.md"
    source.write_text(
        "[How record square packings are found](papers/square-packing-methods-survey.html)\n"
        "[New Lower Bounds For Square Packing For $n = 11$]"
        "(papers/n11-lower-bounds-explainer.html)\n"
        "[A Review of the Certified Lower Bound S(11) > 31/8 for 11 Squares]"
        "(papers/n11-threshold-bound-review.html)\n"
    )
    problems = render_overview.paper_title_problems(sources=(source,))
    assert len(problems) == 3
    assert all(str(source) in problem for problem in problems)
    source.write_text("[Part I](papers/n11-lower-bounds-explainer.html)\n")
    assert render_overview.paper_title_problems(sources=(source,)) == []


def test_reviewed_external_paper_titles_check_authored_references(tmp_path: Path) -> None:
    """Check real bibliography references and reject sentence case for each work.

    The independent reviewed list also requires an editorial decision when the
    reference registry changes. Quoted source wording remains verbatim.
    """
    reviewed = (
        "Packing 10 or 11 Unit Squares in a Square",
        "Packing Unit Squares in Squares: A Survey and New Results",
        "Geometrical Packing and Covering Problems",
        "Packing Unit Squares in a Rectangle",
        "On Packing Squares with Equal Squares",
        "Rigorous Packing of Unit Squares into a Circle",
        "Complete Search in Continuous Global Optimization and Constraint Satisfaction",
        "The Double-Funnel Energy Landscape of the 38-Atom Lennard-Jones Cluster",
        "Illuminating Search Spaces by Mapping Elites",
        "Hidden Structure in Liquids",
    )
    assert reviewed == render_overview.REFERENCED_PAPER_TITLES
    sources = (
        render_overview.TEMPLATES / "n11-lower-bounds-explainer-article.md",
        render_overview.REPO / "TUTORIAL.md",
        render_overview.REPO / "TUTORIAL-ADVANCED.md",
        render_overview.REPO
        / "docs/project/research/research-2026-10-01-s-n-program-chronicle.md",
    )
    assert render_overview.paper_title_problems(sources=sources) == []
    text = " ".join("\n".join(path.read_text() for path in sources).split())
    assert all(title in text for title in reviewed)
    source = tmp_path / "external-references.md"
    source.write_text("\n".join(f"*{title.lower()}*" for title in reviewed))
    problems = render_overview.paper_title_problems(sources=(source,))
    assert len(problems) == len(reviewed)
    assert all(str(source) in problem for problem in problems)
    source.write_text("\n".join(f"> {title.lower()}" for title in reviewed))
    assert render_overview.paper_title_problems(sources=(source,)) == []


def test_paper_title_cli_checks_without_rendering_or_writing(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    from devtools import render_n11_optimality_review as renderer  # noqa: PLC0415

    def unexpected_render() -> list[render_overview.Page]:
        raise AssertionError("The title check must not render pages")

    monkeypatch.setattr(render_overview, "render_all", unexpected_render)
    output = tmp_path / "unwritten-site"
    args = ["--check-paper-titles", "--output", str(output)]
    assert render_overview.main(args) == 0
    success = capsys.readouterr().out
    assert "4 reviewed paper titles" in success
    assert "10 referenced titles" in success
    assert not output.exists()
    monkeypatch.setattr(renderer, "TITLE", renderer.TITLE.lower())
    assert render_overview.main(args) == 1
    assert "render_n11_optimality_review.TITLE" in capsys.readouterr().err
    assert not output.exists()


def test_each_address_a_paper_had_serves_a_forwarder_to_where_it_is() -> None:
    """A page that moved leaves a forwarder at its old address (`MOVED_PAGES`), so no
    link written before the move breaks. The forwarder names where the page is now four
    times, and they agree: as its canonical URL, in full; to the forwarding script, on
    the root element; in a refresh for a reader without scripts, inside `<noscript>` so
    it cannot outrun the script and drop the fragment; and in a link. It carries the
    overview's own forwarding script whole, the paper's preview by the paper's own title
    (`render_overview.forwarder_head`), and nothing else of a site page: no bar, no
    stamp, no stylesheet. `check_published_site` reads a deployed one the same way."""
    from devtools import check_published_site  # noqa: PLC0415
    from devtools import render_n11_lower_bounds_explainer as explainer  # noqa: PLC0415
    from devtools import render_n11_optimality_review as review  # noqa: PLC0415

    forwarders = {
        forwarder.name: forwarder.html for forwarder in render_overview.forwarder_pages()
    }
    assert list(forwarders) == [old for old, _ in render_overview.MOVED_PAGES]
    papers = {
        old: new
        for old, new in render_overview.MOVED_PAGES
        if new.startswith(f"{render_overview.PAPERS_DIR}/")
    }
    assert papers == {
        "explainer.html": "papers/n11-lower-bounds-explainer.html",
        "n11-optimality/t-060-explainer.html": "papers/n11-optimality-review.html",
        "n11-optimality/index.html": "papers/n11-optimality-review.html",
    }
    script = render_overview.FORWARD_SCRIPT.read_text(encoding="utf-8")
    titles = {explainer.SITE_PATH: explainer.TITLE, review.SITE_PATH: review.TITLE}
    for old, new in papers.items():
        page = forwarders[old]
        assert new in render_overview.SITE_PAGES, new
        assert old not in render_overview.SITE_PAGES, old
        assert old not in render_overview.PAGES, old
        says = check_published_site.forwarder_says(page)
        assert says == check_published_site.forwarder_expected(old, new), old
        assert says["canonical"] == render_overview.SITE_URL + new
        climbs = "../" * old.count("/")
        assert says["script"] == f"{climbs}{new}"
        assert page.count(f"<script>{script}</script>") == 1
        assert page.count("<script") == 3  # The executable forwarder plus two JSON-LD records.
        refresh = (
            f'<noscript><meta http-equiv="refresh" content="0; url={climbs}{new}"></noscript>'
        )
        assert refresh in page
        title = titles[new]
        assert f"<title>{html.escape(title, quote=False)}</title>" in page
        assert f'<meta property="og:title" content="{html.escape(titles[new])}">' in page
        assert f">{html.escape(titles[new])}</a>.</p>" in page
        assert "site-nav" not in page
        assert "<style" not in page
        # It fetches nothing, not even the shared assets a site page links.
        render_overview.assert_fetches_only_assets(old, page)
        assert f"{site_assets.ASSETS_DIR}/" not in page, old
    # The script reads the root element's `data-moved-to`.
    assert "movedTo" in script


def test_each_file_that_moved_keeps_its_canonical_paper_or_atlas_copy() -> None:
    """A file that moved and cannot forward is served at its old address as a copy
    (`MOVED_FILES`): each paper's Markdown and PDF under its slug, and both atlas PDFs
    under their dated names. Copies are made when the site is assembled, by the workflow's
    `publish` job and by `preview_site.copy_moved_files`."""
    assert dict(render_overview.MOVED_FILES) == {
        "known-best-1-100.pdf": "square-packings-100-2026-12-14-7477d6.pdf",
        "known-best-1-324.pdf": "square-packings-324-2026-12-14-7477d6.pdf",
        "square-packings-100-20261008.pdf": "square-packings-100-2026-12-14-7477d6.pdf",
        "square-packings-324-20261008.pdf": "square-packings-324-2026-12-14-7477d6.pdf",
        "t-018-explainer.md": "papers/n11-lower-bounds-explainer.md",
        "t-018-explainer.pdf": "papers/n11-lower-bounds-explainer.pdf",
        "n11-optimality/t-060-explainer.md": "papers/n11-optimality-review.md",
        "n11-optimality/t-060-explainer.pdf": "papers/n11-optimality-review.pdf",
    }
    pages = {new for _, new in render_overview.MOVED_PAGES}
    for old, new in render_overview.MOVED_FILES:
        assert Path(old).suffix == Path(new).suffix in {".md", ".pdf"}
        if old.startswith(("known-best-1-", "square-packings-")):
            assert new in {asset.name for asset in COMPOSITE_ASSETS}
        else:
            assert str(Path(new).with_suffix(".html")) in pages, new


def test_no_page_links_an_address_a_paper_used_to_have(
    rendered: Callable[[str], str], result_bodies: dict[str, str]
) -> None:
    """Every link on the site goes to a paper where it is served, never through a
    forwarder: the bar, the cards, the Papers introduction, a result's overview, and
    the reader documents, whose links to the site are written in full. A link to the
    directory the optimality paper was in, to an old Markdown or PDF, and to the
    deployed site's own old address are all found, which a pattern over the pages' paths
    alone (`test_site_documents`) does not read. The homepage download uses the
    canonical dated Atlas PDF; registered old copies remain available for compatibility."""
    old = _old_addresses()
    assert "explainer.html" in old
    assert "n11-optimality/" in old
    assert "https://squaremath.org/n11-optimality/t-060-explainer.pdf" in old
    download_alias = "known-best-1-324.pdf"
    copied_pdf = dict(render_overview.MOVED_FILES)[download_alias]
    registered = {row.path: row for row in site_urls.load_registry()}
    copy = registered[download_alias]
    assert (copy.kind, copy.status, copy.target, copy.canonical) == (
        "copy",
        "live",
        copied_pdf,
        copied_pdf,
    )
    assert (registered[copied_pdf].kind, registered[copied_pdf].status) == (
        "asset-file",
        "live",
    )
    bodies = {name: rendered(name) for name in render_overview.PAGES}
    bodies |= {f"the overview of {result}": body for result, body in result_bodies.items()}
    for name, body in bodies.items():
        if name == "index.html":
            anchors = re.findall(rf'<a\b[^>]*\shref="{re.escape(copied_pdf)}"[^>]*>', body)
            downloads = [
                anchor for anchor in anchors if re.search(r"\sdownload(?:\s|=|>)", anchor)
            ]
            assert len(downloads) == 1
        links = {
            html.unescape(link).partition("#")[0].partition("?")[0]
            for link in re.findall(r'\b(?:href|src|data-pop-src|poster)="([^"]+)"', body)
        }
        assert not links & old, (name, sorted(links & old))
    # The papers are linked, where they are served, from the pages that card them.
    for name, destinations in (
        (
            "index.html",
            ("tutorial.html", "tutorial-advanced.html", overview_sections.LOWER_BOUNDS_PAPER),
        ),
        (
            "papers.html",
            tuple(render_overview.paper_path(record.slug) for record in render_overview.PAPERS),
        ),
    ):
        for paper in destinations:
            assert f'href="{paper}"' in bodies[name], (name, paper)


def test_the_site_writes_its_forwarders_and_checks_them(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`render_overview` writes the forwarders with the pages, each in the directory its
    old address was in, and `--check` holds them to a fresh render as it holds a page."""
    page = render_overview.Page("index.html", "<p>page</p>")
    monkeypatch.setattr(render_overview, "render_all", lambda: [page])
    monkeypatch.setattr(render_overview, "result_fragments", list)
    monkeypatch.setattr(render_overview, "case_records", list)
    contributors = [
        render_overview.Page("profiles/index.html", "<p>profiles</p>"),
        render_overview.Page("profiles/levy.html", "<p>Levy</p>"),
    ]
    monkeypatch.setattr(render_contributors, "contributor_pages", lambda: contributors)
    moved = [old for old, _ in render_overview.MOVED_PAGES]
    assert [file.name for file in render_overview.render_site()] == [
        "index.html",
        *(profile.name for profile in contributors),
        *moved,
    ]
    assert {"explainer.html", "n11-optimality/index.html"} < set(moved)
    assert render_overview.main(["--output", str(tmp_path)]) == 0
    crawl, crawl_assets = site_urls.crawl_files()
    assert set(crawl) == {
        "404.html",
        "sitemap.xml",
        *(row.path for row in site_urls.load_registry() if row.status == "withdrawn"),
    }
    assert sorted(
        path.relative_to(tmp_path).as_posix() for path in tmp_path.rglob("*") if path.is_file()
    ) == sorted(
        [
            "index.html",
            *(profile.name for profile in contributors),
            *moved,
            *render_overview.support_files(),
            *crawl,
            *(f"{site_assets.ASSETS_DIR}/{name}" for name in crawl_assets),
        ]
    )
    assert render_overview.main(["--output", str(tmp_path), "--check"]) == 0
    directory_alias = tmp_path / render_case_pages.CASES_PAGE
    current_alias = directory_alias.read_text(encoding="utf-8")
    assert 'data-moved-to="../atlas.html"' in current_alias
    directory_alias.write_text("an old case directory", encoding="utf-8")
    assert render_overview.main(["--output", str(tmp_path), "--check"]) == 1
    directory_alias.write_text(current_alias, encoding="utf-8")
    assert render_overview.main(["--output", str(tmp_path), "--check"]) == 0
    (tmp_path / "explainer.html").write_text("an old page", encoding="utf-8")
    assert render_overview.main(["--output", str(tmp_path), "--check"]) == 1
    (tmp_path / "explainer.html").unlink()
    assert render_overview.main(["--output", str(tmp_path), "--check"]) == 1


def test_a_cases_status_is_one_chip_wherever_it_is_drawn(
    rendered: Callable[[str], str], overview: overview_data.Overview, case_pages: dict[str, str]
) -> None:
    """A case's status, `proved` or `open`, is one chip (`case_status_chip`) on every page
    that draws it, the frontier table and the case records alike, and its fill is the
    status's own (the owner, 2026-10-02, `think-c19o`): no page marks a case with the
    accent tone it had before."""
    statuses = {case["status"] for case in overview.cases.values()}
    assert statuses == {"proved", "open"}
    records = case_pages
    shown = {
        "frontier.html": rendered("frontier.html"),
        # A record draws its own case's status: one solved case and one open one.
        "case records": records["cases/11.html"] + records["cases/29.html"],
    }
    for name, page in shown.items():
        assert 'data-tone="accent"' not in page, name
        drawn = re.findall(
            r'<span class="site-chip" data-case-status="(\w+)">(\w+)</span>', page
        )
        assert drawn, name
        assert all(attribute == word for attribute, word in drawn), name
        assert {word for _, word in drawn} == statuses, name
        for status in statuses:
            assert page.count(overview_sections.case_status_chip(status)) >= 1, (name, status)


def test_an_indexed_line_anchor_is_the_line_a_line_by_line_search_finds() -> None:
    """`LineIndex` searches a file once rather than line by line, and must land where the
    line-by-line search did for every id an overview links, so no anchor moves."""
    for path, key in ((overview_data.RESULTS, "results"), (overview_data.EVIDENCE, "evidence")):
        ids = [entry["id"] for entry in safe_load(path.read_text(encoding="utf-8"))[key]]
        lines = path.read_text(encoding="utf-8").splitlines()
        index = overview_data.LineIndex.read(path)
        assert ids
        for entry in ids:
            whole = re.compile(re.escape(f"id: {entry}") + r"(?![\w-])")
            expected = next(n for n, line in enumerate(lines, start=1) if whole.search(line))
            assert index.line_of(f"id: {entry}") == expected, (path.name, entry)
    with pytest.raises(SystemExit, match="has no line containing"):
        index.line_of("id: E-no-such-entry")


def test_an_id_anchor_read_in_one_pass_lands_where_the_search_of_each_line_did(
    tmp_path: Path,
) -> None:
    """`LineIndex` reads every `id: NAME` in one pass (think-4ogr). On a text built to
    separate the two readings, each anchor is the line a search of every line finds: a
    longer id before the one it begins, an id first named inside another key or in
    prose, one that ends its line or the file, and a needle that is not an id anchor,
    which is still searched for. A needle no line holds whole is refused either way."""
    path = tmp_path / "register.yaml"
    path.write_text(
        "- id: E-a-b-97\n"
        "  prior_id: E-a\n"
        "  note: see id: E-c, and id: E-a-b; then id: T_1.\n"
        "- id: E-a-b\r\n"
        "- id: E-a\n"
        "  - id:  E-spaced\n"
        "- id: E-c\n"
        "- id: last",
        encoding="utf-8",
    )
    lines = path.read_text(encoding="utf-8").splitlines()
    index = overview_data.LineIndex.read(path)
    found = {}
    for needle in (
        "id: E-a-b-97",
        "id: E-a-b",
        "id: E-a",
        "id: E-c",
        "id: T_1",
        "id: last",
        "prior_id: E-a",
        "note: see",
        "id:  E-spaced",
        "id: ",
    ):
        whole = re.compile(re.escape(needle) + r"(?![\w-])")
        expected = next(n for n, line in enumerate(lines, start=1) if whole.search(line))
        found[needle] = index.line_of(needle)
        assert found[needle] == expected, needle
    assert found == {
        "id: E-a-b-97": 1,
        "id: E-a-b": 3,
        "id: E-a": 2,
        "id: E-c": 3,
        "id: T_1": 3,
        "id: last": 8,
        "prior_id: E-a": 2,
        "note: see": 3,
        "id:  E-spaced": 6,
        "id: ": 6,
    }
    for missing in ("id: E-a-", "id: E", "id: E-spaced", "note: se"):
        with pytest.raises(SystemExit, match="has no line containing"):
            index.line_of(missing)


def test_an_id_anchor_that_starts_inside_another_name_is_found_as_the_search_found_it(
    tmp_path: Path,
) -> None:
    """A name can end in `id`, so `id: grid: E-a` holds the anchor `id: E-a` inside the
    name `grid`, and the search of the whole text finds it there. The one-pass reading
    reads an anchor wherever one starts, consuming nothing, and lands on the same line;
    one that consumed `id: grid` first would pass over it and find a later line or
    none (review of #1171). Each case is held to the search it replaced."""

    def searched(text: str, needle: str) -> int | None:
        found = re.compile(re.escape(needle) + r"(?![\w-])").search(text)
        return None if found is None else text.count("\n", 0, found.start()) + 1

    path = tmp_path / "register.yaml"
    for text, lines in (
        (
            "note: id: grid: E-a\n- id: E-b\n- id: E-a\n",
            {"id: E-a": 1, "id: grid": 1, "id: E-b": 2},
        ),
        ("note: id: void: E-z\n", {"id: E-z": 1, "id: void": 1}),
        ("- id: id: id: E-q\n", {"id: id": 1, "id: E-q": 1}),
    ):
        path.write_text(text, encoding="utf-8")
        index = overview_data.LineIndex.read(path)
        for needle, line in lines.items():
            assert searched(text, needle) == line, (text, needle)
            assert index.line_of(needle) == line, (text, needle)
    with pytest.raises(SystemExit, match="has no line containing"):
        index.line_of("id: E")


def test_a_line_link_finds_an_id_whole_and_not_as_the_start_of_a_longer_one() -> None:
    """`overview_data.line_link` anchors the first line naming an id whole: T-020's first
    evidence entry, `E-n020-fractional-certificate`, comes after the entry whose id it
    begins, `E-n020-fractional-certificate-97-20`, and its link pointed there until
    2026-10-04 (`think-46fw`)."""
    lines = overview_data.EVIDENCE.read_text(encoding="utf-8").splitlines()
    for entry in ("E-n020-fractional-certificate", "E-n020-fractional-certificate-97-20"):
        own = lines.index(f"  - id: {entry}") + 1
        assert overview_data.line_link(overview_data.EVIDENCE, f"id: {entry}").endswith(
            f"#L{own}"
        ), entry
    longer = lines.index("  - id: E-n020-fractional-certificate-97-20")
    assert longer < lines.index("  - id: E-n020-fractional-certificate")


def test_atlas_scales_use_selected_witness_sides_and_accessible_reference_descriptions(
    atlas_page: str,
) -> None:
    """The scale data is the drawn witness's side, including retained derived views."""
    from fractions import Fraction  # noqa: PLC0415

    from devtools.render_regularized_atlas import (  # noqa: PLC0415
        regularized_entries,
        view_witness,
    )
    from sqpack.yamlio import load_yaml  # noqa: PLC0415

    sides = overview_sections.atlas_enclosing_sides()
    assert sides[5] == pytest.approx(2 + math.sqrt(0.5), abs=1e-15)
    assert sides[5] != math.sqrt(5)
    assert sides[25] == 5
    assert sides[36] == 6
    canonical = load_yaml(
        (overview_data.REPO / "packing/witnesses/known-best/n-011.yaml").read_text()
    )
    assert sides[11] == float(canonical["witness"]["side"])
    view = view_witness(regularized_entries()[0])
    assert sides[view["n"]] == float(Fraction(view["side"]))
    rendered = {
        int(n): float(side)
        for n, side in re.findall(r'data-atlas-n="(\d+)" data-atlas-side="([^"]+)"', atlas_page)
    }
    assert rendered == sides
    # Global's reference before the script counts the tiles shown: every case shows.
    assert f"--site-atlas-global-side:{max(sides.values())};" in atlas_page
    assert "--site-atlas-first-side" not in atlas_page
    tabs = overview_sections.atlas_scale_tabs()
    assert atlas_page.count(tabs) == 1
    assert 'role="tablist" aria-label="Atlas drawing scale"' in tabs
    assert [key for key, _ in overview_sections.ATLAS_SCALES] == ["fixed", "row", "global"]
    assert tabs.count('aria-selected="true"') == 1
    assert tabs.count('tabindex="-1"') == 2
    for key, text in overview_sections.ATLAS_SCALE_DESCRIPTIONS.items():
        tab = re.search(rf'<button[^>]*data-atlas-scale-tab="{key}"[^>]*>', tabs)
        assert tab
        assert f'aria-description="{html.escape(text, quote=True)}"' in tab[0]


def test_row_reference_flags_compare_actual_sides_and_reuse_renderer_frame_bounds() -> None:
    from xml.etree import ElementTree as ET  # noqa: PLC0415

    from devtools.render_frontier_page import packing_svg  # noqa: PLC0415

    svg = ET.fromstring(packing_svg(5, units=1000))
    left, _, extent, _ = map(float, svg.attrib["viewBox"].split())
    frame = svg.find("rect")
    assert frame is not None
    expected = (
        (float(frame.attrib["x"]) - left) / extent,
        float(frame.attrib["width"]) / extent,
    )
    assert overview_sections.atlas_frame_fractions() == expected
    assert overview_sections.atlas_frame_stroke_fraction() == (
        float(frame.attrib["stroke-width"]) / extent
    )
    cell = overview_sections._atlas_cell  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    for n in [5, 11, 18]:
        assert " data-atlas-row-smaller" in cell(n, "open")
    for n in [1, 2, 3, 4, 6, 9, 12, 16, 25, 36, 100, 324]:
        assert " data-atlas-row-smaller" not in cell(n, "open")
    # No visible-size threshold: a strictly smaller canonical projection is eligible.
    assert " data-atlas-row-smaller" in cell(5, "open", side=math.nextafter(3, 0))
    assert " data-atlas-row-smaller" not in cell(5, "open", side=3)
    assert " data-atlas-row-smaller" not in cell(5, "open", side=math.nextafter(3, 4))


def test_atlas_scale_projects_algebraic_coefficients_as_one_exact_side() -> None:
    """n=51's two coefficients name a square side in Q(sqrt(2)), not two dimensions."""
    from devtools.build_known_best_atlas import frame_from_witness  # noqa: PLC0415
    from sqpack.yamlio import load_yaml  # noqa: PLC0415

    witness = load_yaml(
        (overview_data.REPO / "packing/witnesses/known-best/n-051.yaml").read_text()
    )["witness"]
    assert witness["side"] == ["16/3", "5/3"]
    side = overview_sections.atlas_enclosing_sides()[51]
    assert side == float(frame_from_witness(witness).container_side.projected)
    assert side == pytest.approx((16 + 5 * math.sqrt(2)) / 3, abs=1e-15)
    assert side != 16 / 3


@pytest.mark.parametrize("n", [1, 5, 29, 51])
def test_the_side_read_alone_is_the_side_of_the_whole_frame(n: int) -> None:
    """The atlas reads each enclosing side without making a corner
    (`side_from_witness`), and that is the frame's own side, source identity and
    projection both, for each scalar kind and representation the atlas holds: rational
    corners, decimal center-angle, rational and algebraic center-basis. None of the four
    is drawn from a regularized view, so each has one side in both of the atlas's
    modes."""
    from devtools.build_known_best_atlas import (  # noqa: PLC0415
        frame_from_witness,
        side_from_witness,
    )
    from sqpack.yamlio import load_yaml  # noqa: PLC0415

    witness = load_yaml(
        (overview_data.REPO / f"packing/witnesses/known-best/n-{n:03d}.yaml").read_text()
    )["witness"]
    assert witness["squares"]
    whole = frame_from_witness(witness).container_side
    assert side_from_witness(witness) == whole
    assert n not in overview_sections.atlas_regularized()
    assert overview_sections.atlas_enclosing_sides(original=True)[n] == float(whole.projected)
    assert overview_sections.atlas_enclosing_sides()[n] == float(whole.projected)


def test_the_selected_sides_are_the_drawn_views_and_leave_the_house_sides_alone() -> None:
    """The selected mode takes its sides from the house reading and replaces only those
    of the cases drawn from a regularized view, each with its view's own side. Every
    drawn view is read here, since most keep their house side and would not show a
    view that was ignored: the cases whose view is narrower than the house packing
    (n = 106, 152, 177 and 301 among them) are what tell the two apart. The house table
    is the one the selected mode read from, so it is held to the house witnesses
    afterwards, not only to itself. A case with a view that is not drawn, n = 29, keeps
    its house side. A view's scalars are its source's, rational or in a number field,
    and the side read alone is the whole frame's for one of each."""
    from devtools.build_known_best_atlas import (  # noqa: PLC0415
        frame_from_witness,
        side_from_witness,
    )
    from devtools.render_regularized_atlas import (  # noqa: PLC0415
        regularized_entries,
        view_witness,
    )
    from sqpack.yamlio import load_yaml  # noqa: PLC0415

    def house(n: int) -> float:
        path = overview_data.REPO / f"packing/witnesses/known-best/n-{n:03d}.yaml"
        return float(side_from_witness(load_yaml(path.read_text())["witness"]).projected)

    original = overview_sections.atlas_enclosing_sides(original=True)
    before = dict(original)
    selected = overview_sections.atlas_enclosing_sides()
    assert overview_sections.atlas_enclosing_sides(original=True) == before
    assert selected is not original
    drawn = set(overview_sections.atlas_regularized())
    entries = {entry["n"]: entry for entry in regularized_entries()}
    assert drawn <= set(entries)
    assert set(selected) == set(original)
    kinds: dict[str, dict] = {}
    differing = []
    for n in sorted(drawn):
        view = view_witness(entries[n])
        assert selected[n] == float(side_from_witness(view).projected), n
        kinds.setdefault(view["scalar"]["kind"], view)
        if selected[n] != original[n]:
            differing.append(n)
    assert {106, 152, 177, 301} <= set(differing)
    for n in differing:
        assert original[n] == house(n), n
        assert selected[n] < original[n], n
    assert set(kinds) == {"rational", "algebraic-number-field"}
    for view in kinds.values():
        assert side_from_witness(view) == frame_from_witness(view).container_side
    assert 29 in entries
    assert 29 not in drawn
    assert selected[29] == original[29] == house(29)
    for n in set(original) - drawn:
        assert selected[n] == original[n], n


def test_atlas_scale_refuses_an_invalid_exact_root_declaration(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An invalid algebraic root cannot become plausible scale data for a real tile."""
    from sqpack import yamlio  # noqa: PLC0415

    load_yaml = yamlio.load_yaml

    def invalid_root(text: str):
        document = load_yaml(text)
        witness = document["witness"]
        if witness["n"] == 51:
            witness["scalar"]["isolating_interval"] = ["1", "1"]
        return document

    overview_sections.atlas_enclosing_sides.cache_clear()
    try:
        with monkeypatch.context() as patch:
            patch.setattr(yamlio, "load_yaml", invalid_root)
            with pytest.raises(ValueError, match="isolating interval must be nonempty"):
                overview_sections.atlas_enclosing_sides()
    finally:
        overview_sections.atlas_enclosing_sides.cache_clear()


def test_significance_is_one_box_with_five_filled_or_empty_segments() -> None:
    """A meter is its level once, in `data-level`, and five bare bars that `site.css`
    fills up to it, in the forced-colors palette too; no bar carries a class or a fill of
    its own, which cost every row of `results.html` about 277 bytes (think-onf6). The
    browser test `test_significance_meter_spacing_rejects_oversized_boxes` measures the
    fill."""
    bars = overview_sections.SIGNIFICANCE_BAR * overview_sections.SIGNIFICANCE_TOP
    for level in range(overview_sections.SIGNIFICANCE_TOP + 1):
        mark = overview_sections.significance_mark(level, "Importance, not assurance.")
        assert mark == (
            f'<span class="site-significance" data-level="{level}" role="img" '
            f'aria-label="Significance S{level} of 5" title="Importance, not assurance.">'
            f'<span aria-hidden="true">S{level}</span>'
            f'<span class="site-significance-bars" aria-hidden="true">{bars}</span></span>'
        )
    assert overview_sections.SIGNIFICANCE_BAR == "<i></i>"
    with pytest.raises(ValueError, match="zero and five"):
        overview_sections.significance_mark(6)
    css = (render_overview.TEMPLATES / "site.css").read_text(encoding="utf-8")
    fills = re.findall(
        r'\.site-significance\[data-level="(\d)"\] > \.site-significance-bars > '
        r":nth-child\(-n \+ (\d)\)",
        css,
    )
    levels = [(str(level), str(level)) for level in range(1, 6)]
    assert fills == levels * 2, "one fill rule a level, and again for forced colors"
    forced = css[css.index("@media (forced-colors: active) {\n  .site-significance[") :]
    assert forced.index("background: CanvasText;") < forced.index("}\n}")
    assert ".site-significance-bar " not in css
    assert ".site-significance-bar[" not in css


def test_all_results_places_collection_actions_after_the_table(
    results: str, verification: str, atlas_page: str
) -> None:
    article = results.split("<article", 1)[1].split("</article>", 1)[0]
    article = re.sub(r"<noscript>.*?</noscript>", "", article, flags=re.DOTALL)
    table = article.index('id="all-results"')
    assert article.count('id="all-results"') == 1
    table_end = article.index("</table>", table)
    for destination, label in (
        ("atlas.html", "Visual Atlas"),
        ("frontier.html", "Finite Frontier"),
        ("asymptotics.html", "Asymptotic Frontier"),
        ("verification.html", "Verification"),
    ):
        action = f'class="site-action" href="{destination}">{label}'
        assert action not in article[:table]
        assert article.index(action) > table_end
    for fragment in (
        "verification-ladders",
        "evidence-and-exactness",
        "results-and-credits",
        "status-and-supersession",
    ):
        assert f'id="{fragment}"' not in article
        assert f'id="{fragment}"' in verification
        assert f'href="verification.html#{fragment}"' in results
    assert 'href="epistemics.html">Project Epistemics' in verification
    assert 'class="site-ladders"' not in article
    assert 'id="packings"' in atlas_page
    assert 'class="site-collection-nav"' not in atlas_page
    assert 'href="frontier.html"' in atlas_page
    assert 'id="frontier-table"' not in atlas_page


def test_learning_collections_have_substantive_pages(
    papers: str, tutorials: str, downloads: str
) -> None:
    assert len(_page_cards(papers)) == 4
    assert [href for href, _, _ in _page_cards(tutorials)] == [
        "tutorial.html",
        "tutorial-advanced.html",
    ]
    assert len(_media_cards(downloads, "pdfs")) == 2
    for record in render_overview.PAPERS:
        for suffix in (".pdf", ".md"):
            assert f'href="{render_overview.paper_path(record.slug, suffix)}"' not in downloads
    assert 'id="paper-editions"' in downloads
    assert 'href="papers.html"' in downloads
    assert "<table" not in downloads
    visible = re.sub(r"<noscript>.*?</noscript>", "", papers, flags=re.DOTALL)
    for fragment in ("tutorial", "pdfs", "visuals", "resources"):
        assert re.search(rf'<h[1-6][^>]*id="{fragment}"', visible) is None
    for target in (
        "tutorials.html#tutorial",
        "posters.html#pdfs",
        "visualize.html",
        "resources.html",
    ):
        assert f'href="{target}"' in papers


def test_about_subcategories_keep_their_complete_content_on_dedicated_pages(
    about: str, documentation: str, report: str
) -> None:
    assert len(set(re.findall(r'popovertarget="(pop-doc-[^"]+)"', documentation))) == len(
        overview_sections.DOCUMENTS
    )
    assert "what name you wish to be used for credits" in _rendered_text(report)
    assert f'href="{render_overview.NEW_ISSUE_URL}"' in report
    visible = re.sub(r"<noscript>.*?</noscript>", "", about, flags=re.DOTALL)
    assert 'popovertarget="pop-doc-' not in visible
    for fragment in ("report-your-results", "squares-project-documentation"):
        assert re.search(rf'<h[1-6][^>]*id="{fragment}"', visible) is None
    assert 'href="documentation.html"' in about
    assert 'href="report.html"' in about


def test_all_results_is_one_canonical_collection_with_a_recent_compatibility_route(
    page: str, results: str, recent_results: str, overview: overview_data.Overview
) -> None:
    """The complete filterable table owns Results; old Recent addresses remain usable."""
    assert "recent-results.html" not in render_overview.SITE_PAGES
    assert "recent-results.html" not in render_overview.PAGES
    assert not hasattr(render_overview, "recent_results_page")
    assert dict(render_overview.MOVED_PAGES)["recent-results.html"] == "results.html"
    assert '<h1 id="every-result">Results Table</h1>' in results
    assert 'data-moved-to="results.html"' in recent_results
    assert 'rel="canonical" href="https://squaremath.org/results.html"' in recent_results
    assert "data-site-table" in results
    assert sorted(row_id for row_id, _, _ in ROW.findall(results)) == sorted(
        result.id.lower() for result in overview.results
    )
    assert "data-recent-results" not in results
    assert "data-recent-toggle" not in results
    assert 'href="recent-results.html"' not in page
    assert page.count(f"Results Table{overview_sections.arrow_icon('right')}") == 1
    assert 'href="results.html#all-results" data-all-results' in page


def test_menu_page_headers_and_metadata_use_the_same_labels(
    rendered: Callable[[str], str],
) -> None:
    """The menu model names actual page H1s, browser previews and current crumbs;
    the category containers never invent a landing page. The homepage is the exception:
    Overview in the menu, the project's name in its tab and preview (the owner,
    2026-10-23)."""
    from devtools import site_navigation  # noqa: PLC0415

    for group in site_navigation.NAVIGATION:
        for item in (group, *group.children):
            if not item.path:
                continue
            path = "index.html" if item.path == "./" else item.path
            if path not in render_overview.PAGES:
                continue
            page = rendered(path)
            heading = re.search(r"<h1\b[^>]*>(.*?)</h1>", page, re.DOTALL)
            assert heading is not None, path
            expected_heading = (
                "The Square Packing Problem" if path == "index.html" else item.label
            )
            assert _rendered_text(heading[1]).strip() == expected_heading, path
            name = render_overview.PROJECT_NAME if path == "index.html" else item.label
            assert f"<title>{render_overview.page_title(name)}</title>" in page, path
            assert f'property="og:title" content="{html.escape(name, quote=True)}"' in page
            if path == "index.html":
                # The homepage is where a trail would start, so it carries none.
                assert 'aria-label="Breadcrumb"' not in page, path
                continue
            breadcrumb = page.split('aria-label="Breadcrumb"', 1)[1].split("</nav>", 1)[0]
            assert f'aria-current="page">{html.escape(item.label)}</span>' in breadcrumb, path


def test_contributor_directory_uses_its_menu_label(
    contributor_documents: dict[str, str],
) -> None:
    """The canonical directory title does not drift from Contributor Profiles."""
    from devtools import site_navigation  # noqa: PLC0415

    page = contributor_documents[render_contributors.DIRECTORY_PATH]
    label = site_navigation.navigation_title(render_contributors.DIRECTORY_PATH)
    assert label == "Contributor Profiles"
    assert f"<h1>{label}</h1>" in page
    assert f"<title>{render_overview.page_title(label)}</title>" in page


def test_overview_keeps_its_problem_heading_and_visual_atlas_section(page: str) -> None:
    """Overview is the menu's label for the homepage, whose title and link preview are the
    project's name (the owner, 2026-10-23); the original problem and Atlas anchor
    addresses survive the concise visible labels."""
    assert '<h1 id="the-problem" class="site-title">The Square Packing Problem</h1>' in page
    assert '<p class="site-navigation-copy">The Square Packing Problem</p>' not in page
    assert (
        '<h2 id="the-atlas-of-square-packings" class="site-title">'
        'Visual Atlas<a id="the-atlas"></a></h2>'
    ) in page
    assert "<title>The Squares Project</title>" in page
    assert '<meta property="og:title" content="The Squares Project">' in page
    assert '<meta name="twitter:title" content="The Squares Project">' in page
    assert "Overview · " not in page
    assert '<a data-page="overview" href="./" aria-current="page">Overview</a>' in page
    assert '<h2 id="recent-results" class="site-title">Results</h2>' in page
    assert 'aria-label="Breadcrumb"' not in page


def test_posters_replaces_the_download_catalogue(downloads: str) -> None:
    """The dedicated page offers packing posters; the old address remains usable."""
    from devtools.paper_structure import parse  # noqa: PLC0415

    tree = parse(downloads)
    assert [heading.text() for heading in tree.find_all("h1")] == ["Posters"]
    assert "<title>Posters · The Squares Project</title>" in downloads
    assert 'href="https://squaremath.org/posters.html"' in downloads
    assert 'id="pdfs"' in downloads
    assert "Paper Editions" not in tree.text()
    assert ("downloads.html", "posters.html") in render_overview.MOVED_PAGES
    forwarder = next(
        page for page in render_overview.forwarder_pages() if page.name == "downloads.html"
    )
    assert 'data-moved-to="posters.html"' in forwarder.html
    assert "<title>Posters · The Squares Project</title>" in forwarder.html


def test_site_introductions_use_prose_without_reclassifying_controls(
    *,
    page: str,
    tutorials: str,
    resources: str,
    documentation: str,
    report: str,
    downloads: str,
    contributor_documents: dict[str, str],
) -> None:
    """Standalone introductions use prose; navigation and controls retain their roles."""
    from devtools.paper_structure import parse  # noqa: PLC0415

    guidance = parse(page).find_all(cls="site-navigation-copy")
    assert guidance
    assert all(node.text().strip() for node in guidance)
    for source in (tutorials, resources, documentation, report, downloads):
        introductions = parse(source).find_all(cls="site-navigation-copy")
        assert introductions, "A standalone collection needs an introduction"
        assert all(node.text().strip() for node in introductions)
    directory = parse(contributor_documents[render_contributors.DIRECTORY_PATH])
    assert directory.find_all("h1")
    assert directory.find_all("p")[0].text().strip()
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    intro = _rule(css, ".kpress .site-navigation-copy")
    assert "font-family: var(--kpress-font-prose);" in intro
    assert "font-weight: 400;" in intro
