#!/usr/bin/env python3
"""Render the site's own pages: overview, Visual Atlas, Finite Frontier, and tutorials.

The published site used to have one top-level page, the n = 11 explainer. This renderer
adds the front door and the pages around it, as the plan in
`docs/project/specs/active/plan-2026-09-29-github-pages-overview.md` lays out:

- `index.html`, the overview: the problem, the headline and recent results and the
  verification statistics, generated from the register;
- `recent-results.html`, a compatibility forwarder to the complete results table;
- `results.html`, every registered result in one table, which the overview's cards
  and recent list point into by row (`#t-018`);
- `atlas.html`, the graphical Visual Atlas with every tracked packing (`1..324` static
  SVG fallback and up to `1..1,024` via compiled pose bundles);
- `frontier.html`, the Finite Frontier: one row for every case (`1..324` from its
  `SquarePackingCase/v2` record, plus `325..1,024` via the extended JSON index when
  wired);
- `cases/N.html`, each complete canonical case record (`case_records`). Atlas tiles
  and survey rows open the same pages in their case popover (`render_case_pages`).
  The old `cases/` and `cases.html` directories forward to Atlas;
- `papers.html`, the Papers section's page: one large card per paper, from the one list
  `overview_sections.PAPERS`. The three parts of the n = 11 series, in reading order
  (`PAPERS`, entries with a part number): the lower-bounds explainer
  (`papers/n11-lower-bounds-explainer.html`,
  `render_n11_lower_bounds_explainer`), the threshold-bound review
  (`papers/n11-threshold-bound-review.html`, `render_n11_threshold_bound_review`) and the
  optimality review (`papers/n11-optimality-review.html`, `render_n11_optimality_review`),
  then the standalone methods tutorial (`papers/square-packing-methods-survey.html`,
  `render_packing_methods`) and the first-principles tutorial (`tutorial.html`). The
  bar's Papers entry is current throughout the section;
- a forwarder at each address a page used to have (`MOVED_PAGES`), the papers' old
  addresses among them, so an old link still arrives, query and fragment kept
  (`forwarder_pages`);
- `tutorial.html` and `tutorial-advanced.html`, the two tutorials as reader pages;
- a forwarder at each address a page used to have (`MOVED_PAGES`), so an old link still
  arrives, query and fragment kept (`forwarder_pages`);
- `visualize.html`, the Videos page with the n = 1 to 324 film at full size;
  `workbench_tools.build_site` builds the separate Workbench at `workbench/`.

Every page is a complete kpress document with shared assets linked relative to its
served path and its mathematical notation prepared during the build. The explainer's paper
typography and accent are carried by `templates/site.css`, and one navigation partial,
`templates/site-nav.html`, joins the pages. No value on a page is typed into a template:
bounds, rungs, credits and counts are read from the record at render time.

Usage, from `packing/`:
    uv run --frozen --all-extras --group dev python -m devtools.render_overview
    uv run --frozen --all-extras --group dev python -m devtools.render_overview --check
    uv run --frozen --all-extras --group dev python -m devtools.render_overview --output DIR
"""

from __future__ import annotations

import argparse
import html
import json
import re
import struct
import sys
import xml.etree.ElementTree as ET
from collections.abc import Callable, Iterator, Mapping, Sequence
from datetime import datetime
from functools import cache
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal, NamedTuple
from urllib.parse import quote

from devtools import repo_links, site_navigation
from devtools.repo_links import repo_url
from devtools.site_icons import GITHUB_ICON_INPUTS
from sqpack.contributors import PROFILES_DIR
from sqpack.release import PUBLICATION_EDITION, PUBLICATION_HISTORY

if TYPE_CHECKING:
    from kpress.format.assets import AssetRef

PACKING = Path(__file__).resolve().parents[1]
REPO = PACKING.parent
TEMPLATES = PACKING / "devtools" / "templates"
SITE_CSS = TEMPLATES / "site.css"
#: The result overview's styles, the popover body a result's row opens
#: (`devtools.result_overview`), kept apart from `site.css` and inlined after it.
SITE_RESULT_CSS = TEMPLATES / "site-result.css"
SITE_CONTRIBUTOR_CSS = TEMPLATES / "site-contributor.css"
SITE_NAV = TEMPLATES / "site-nav.html"
SITE_NAV_CSS = TEMPLATES / "site-nav.css"
#: The text tokens every page shares with the explainer: its type base, reading measure,
#: heading scale and pinned faces. The explainer's shell inlines the same file.
PAPER_TYPE_CSS = TEMPLATES / "paper-type.css"
OVERVIEW_ARTICLE = TEMPLATES / "overview-article.md"
ATLAS_ARTICLE = TEMPLATES / "atlas-article.md"
ABOUT_ARTICLE = TEMPLATES / "about-article.md"
NEWS_ARTICLE = TEMPLATES / "news-article.md"
CHANGELOG_ARTICLE = TEMPLATES / "changelog-article.md"
#: The invitation to report results, with its button: About's and the overview's alike.
REPORT_RESULTS = TEMPLATES / "report-results.md"
RESULTS_ARTICLE = TEMPLATES / "all-results-article.md"
ASYMPTOTICS_ARTICLE = TEMPLATES / "asymptotics-article.md"
ASYMPTOTICS_PAGE = "asymptotics.html"
ASYMPTOTICS_DESCRIPTION = (
    "Asymptotic bounds on wasted space W(x), deficiency c*(k), and s(n), general "
    "theorems, open problems, and historical errata for square packing."
)
VERIFICATION_ARTICLE = TEMPLATES / "verification-article.md"
VISUALIZE_ARTICLE = TEMPLATES / "visualize-article.md"
PAPERS_ARTICLE = TEMPLATES / "papers-article.md"
TUTORIALS_ARTICLE = TEMPLATES / "tutorials-article.md"
POSTERS_ARTICLE = TEMPLATES / "posters-article.md"
DOCUMENTATION_ARTICLE = TEMPLATES / "documentation-article.md"
REPORT_ARTICLE = TEMPLATES / "report-article.md"
RESOURCES_ARTICLE = TEMPLATES / "resources-article.md"
BROWSER = PACKING / "devtools" / "overview"
FORWARD_SCRIPT = BROWSER / "forward.js"
NEWS_CARDS_SCRIPT = BROWSER / "news-cards.js"
NEWS_FORWARD_SCRIPT = BROWSER / "news-forward.js"
NEWS_FILTERS_SCRIPT = BROWSER / "news-filters.js"
FILTER_MENU_SCRIPT = BROWSER / "filter-menu.js"
TABLE_SCRIPT = BROWSER / "table.js"
ACTIVITY_CHART_SCRIPT = BROWSER / "activity-chart.js"
MATH_SCRIPT = BROWSER / "math.js"
POPOVER_SCRIPT = BROWSER / "popover.js"
ROW_POPOVER_SCRIPT = BROWSER / "row-popover.js"
#: Atlas layout, size, scale and page-local Regularized/Original drawing controls.
ATLAS_VIEW_SCRIPT = BROWSER / "atlas-view.js"
#: Progressive Canvas 2D tiled/LOD atlas renderer for quantized pose bundles.
ATLAS_CANVAS_SCRIPT = BROWSER / "atlas-canvas.js"
ATLAS_GRID_SCRIPT = BROWSER / "atlas-grid.js"
#: Site directory and URL base holding quantized pose bundles (`meta.json`, `poses-*.bin`).
ATLAS_DATA_DIR = "atlas-data"
ATLAS_POSE_BUNDLE_URL = f"{ATLAS_DATA_DIR}/"
#: Pinned build-time object-storage partition manifest hydrated into static Pages outputs.
PUBLISHED_PARTITIONS_MANIFEST = PACKING / "storage" / "published-partitions.yaml"
#: Static quantized pose bundle and extended-frontier JSON files copied into `atlas-data/`.
ATLAS_DATA_FILES: tuple[str, ...] = (
    f"{ATLAS_DATA_DIR}/meta.json",
    f"{ATLAS_DATA_DIR}/poses-1-324.bin",
    f"{ATLAS_DATA_DIR}/poses-325-1024.bin",
    f"{ATLAS_DATA_DIR}/frontier-cases-325-1024.json",
)
EMBED_SCRIPT = BROWSER / "embed.js"
CASE_POPOVER_SCRIPT = BROWSER / "case-popover.js"
ARTICLE_LOADER_SCRIPT = BROWSER / "article-loader.js"
#: What starts the Visualize page's film when the page is visited.
FILM_SCRIPT = BROWSER / "film.js"
THEME_SCRIPT = BROWSER / "theme.js"
HEADROOM_SCRIPT = BROWSER / "headroom.js"
NAVIGATION_SCRIPT = BROWSER / "navigation.js"
TOOLTIP_SCRIPT = BROWSER / "rating-tooltips.js"
HOMEPAGE_CSS = BROWSER / "homepage.css"
#: The results page's own styles: its overview above the table, the last seven days'
#: registrations and the weekly rollup before them (think-2z22).
RESULTS_CSS = BROWSER / "results.css"
#: Stacked bar chart of published results over time, shown on News and homepage `#news`.
ACTIVITY_CHART_CSS = BROWSER / "activity-chart.css"
#: The frame the site's flattened kpress client modules are placed in.
KPRESS_CLIENT_FRAME = BROWSER / "kpress-client.js"
#: kpress's client modules a site page carries, in dependency order: the contents rail's
#: scroll-spy and drawer (`toc.js`) and hash-navigation history (`history.js`), with
#: the helpers they import.
KPRESS_CLIENT_MODULES = (
    "viewport.js",
    "overlay.js",
    "runtime.js",
    "tooltips.js",
    "toc.js",
    "history.js",
)
KPRESS_CLIENT_API = {
    "runtime.js": "behaviors",
    "tooltips.js": "positionTooltip",
    "toc.js": "initKpressToc",
}
OUTPUT = PACKING / "site"

#: Where the deploy serves the site: the one statement of the published root. Every
#: canonical URL and every address in a link preview is built from it (`canonical_url`,
#: `head_tags`), and `render_n11_lower_bounds_explainer.SITE_URL` is this constant.
SITE_URL = "https://squaremath.org/"
#: The project's formal name (the owner, 2026-10-01). A page's title and its link
#: preview carry it (`page_title`, `head_tags`; think-3w07), and since 2026-10-11 the
#: bar's name in `site-nav.html` does too: the owner renamed the site from "Square
#: Packing".
PROJECT_NAME = "The Squares Project"
SITE_NAME = PROJECT_NAME
#: What stands between a page's own name and the project's in `<title>`.
TITLE_SEPARATOR = " \u00b7 "
#: The picture a shared link to any page of the site shows: the homepage's hero, the
#: best packing known of `overview_sections.HERO_CASE` squares, on the page's light
#: background with the project's name under it. `devtools.social_card` draws it when
#: the site is built, at this size, and it is served under this name at the site's
#: root; it is not checked in. 1200 by 630 is the large card every consumer shows
#: uncropped, 1.905 to 1.
SOCIAL_CARD = "social-card.png"
SOCIAL_CARD_WIDTH = 1200
SOCIAL_CARD_HEIGHT = 630
#: The locale Open Graph names the site's language by; every page is `lang="en"`.
SITE_LOCALE = "en_US"
#: The longest description a page may carry. A search result and a link preview both cut
#: a longer one mid-sentence, at about this length.
DESCRIPTION_LIMIT = 160
#: The two tools the closing line credits, at the addresses the repository already uses:
#: README links Flowmark there, and KPress is the `vendor/kpress` submodule's origin.
FLOWMARK_URL = "https://github.com/jlevy/flowmark"
KPRESS_URL = "https://github.com/jlevy/kpress"
#: Where a reader reports a result the site does not have yet: a new issue on the
#: repository, opened on its result-report form, which asks the name to credit.
NEW_ISSUE_URL = f"{repo_links.REPO_URL}/issues/new?template=result-registration.md"
OVERVIEW_DESCRIPTION = (
    "Packing unit squares in the smallest square: the problem, every current result, "
    "and how each one is verified."
)
RESULTS_DESCRIPTION = (
    "Every reviewed result on packing unit squares in the smallest square, this project's "
    "and others': its claim, credit, date and ratings, with its records."
)
ATLAS_DESCRIPTION = (
    "The best known square packings and reported or verified bounds for 1 to 324 unit "
    "squares, with drawings, case records and the complete Finite Frontier."
)
PAPERS_DESCRIPTION = (
    "Research papers on square packing: the eleven-square proof series and the "
    "methods used to discover and verify record packings."
)
VISUALIZE_DESCRIPTION = (
    "The best packings known of n unit squares, n = 1 to 324, built one square at a "
    "time in an eight-minute film, and a workbench to move the squares yourself."
)
#: The release containing the displayed film.
FILM_RELEASE = "v0.4.2"
FILM_URL = (
    f"https://github.com/jlevy/squares/releases/download/{FILM_RELEASE}/"
    "ascent-n1-324-1080p60-citations.mp4"
)


def film_release_date() -> str:
    """The day `FILM_RELEASE` was first published, as the site writes a date without
    its year: 28 September. The films show the record as it stood that day."""
    entry = next(entry for entry in PUBLICATION_HISTORY if entry.version == FILM_RELEASE)
    day = datetime.strptime(entry.first_published, "%B %d, %Y").date()  # noqa: DTZ007
    return f"{day.day} {day:%B}"


FRONTIER_DESCRIPTION = (
    "Every tracked case of packing n unit squares in the smallest square, n = 1 to 324: "
    "the best known packing, the reported and verified bounds, and their records."
)

#: The results table's canonical page; row ids are the results' (`#t-018`).
#: The legacy `all-results.html` address forwards here with query and fragment kept.
RESULTS_PAGE = "results.html"
RECENT_RESULTS_PAGE = "recent-results.html"
VERIFICATION_PAGE = "verification.html"

#: The repository documents served as pages outside the navigation, reached from the
#: overview's cards, in the cards' order; `site_documents` renders them. README and
#: `epistemics.md` lead, then the synopsis and the two reference documents.
DOCUMENT_PAGES: tuple[str, ...] = (
    "readme.html",
    "epistemics.html",
    "conventions.html",
    "development.html",
)
#: The directory the site's papers are served from, under its root.
PAPERS_DIR = "papers"
#: The papers' slugs, naming their subject and, for case-specific papers, their case. A paper is
#: `papers/<slug>.html`, with its Markdown and its PDF beside it under the same slug
#: (`paper_path`), and its renderer, templates and tests carry the slug in their names:
#: `render_n11_lower_bounds_explainer`, `render_n11_threshold_bound_review`,
#: `render_n11_optimality_review`, `render_packing_methods`. Every renderer imports
#: this module, so the slugs are
#: written once, here.
N11_LOWER_BOUNDS_EXPLAINER = "n11-lower-bounds-explainer"
N11_THRESHOLD_BOUND_REVIEW = "n11-threshold-bound-review"
N11_OPTIMALITY_REVIEW = "n11-optimality-review"
PACKING_METHODS = "square-packing-methods-survey"
#: From a paper's page back up to the site's root, which is where the bar's links, the
#: other pages and the atlas's files are.
PAPERS_ROOT = "../"


class PaperRecord(NamedTuple):
    """One of the site's papers, as every tool that has to know the papers reads it: its
    slug, the renderer module that writes it, the label its cards carry, its part in the
    n = 11 series (None for a standalone paper), and its title as its page sets it, in
    title case and plain text."""

    slug: str
    module: str
    label: str
    part: int | None
    title: str


#: The site's papers, in reading order: the one list a new paper is entered in. They are
#: the n = 11 series, read I, II, III, followed by standalone papers. Only records
#: with a part number belong to that series (the plan of 2026-10-05,
#: `docs/project/specs/done/plan-2026-10-05-n11-explainer-series.md`): the project's
#: own lower bounds, the review of Overbeck's s(11) > 31/8, and the review of the
#: optimality proof. The standalone methods tutorial follows the series and explains
#: how record configurations are found and verified. `SITE_PAGES`, the cards
#: (`overview_sections.PAPERS`), each paper's
#: series strip (`paper_front.series`), the structure audit (`paper_structure`), the
#: Pages scope (`pages_scope`), the preview build (`preview_site`) and the deployed-site
#: check (`check_published_site`) read it, so a new paper is one entry here and its
#: renderer. Each title is its renderer's `TITLE`, which `tests/test_overview.py` holds
#: it to; the renderers import this module, so the title is written here rather than read
#: from them.
PAPERS: tuple[PaperRecord, ...] = (
    PaperRecord(
        slug=N11_LOWER_BOUNDS_EXPLAINER,
        module="devtools.render_n11_lower_bounds_explainer",
        label="Part I",
        part=1,
        title="New Lower Bounds for Square Packing for n = 11",
    ),
    PaperRecord(
        slug=N11_THRESHOLD_BOUND_REVIEW,
        module="devtools.render_n11_threshold_bound_review",
        label="Part II",
        part=2,
        title="A Review of the Certified Lower Bound s(11) > 31/8 for 11 Squares",
    ),
    PaperRecord(
        slug=N11_OPTIMALITY_REVIEW,
        module="devtools.render_n11_optimality_review",
        label="Part III",
        part=3,
        title="A Review of the Optimality Proof of the Trump Packing of 11 Squares",
    ),
    PaperRecord(
        slug=PACKING_METHODS,
        module="devtools.render_packing_methods",
        label="Methods tutorial",
        part=None,
        title="How Record Square Packings Are Found",
    ),
)


#: Reviewed title case for authored references to external works. These are citations,
#: not papers served by this site. Archives and Markdown block quotations retain their
#: original wording and capitalization.
REFERENCED_PAPER_TITLES: tuple[str, ...] = (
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


def paper_record(slug: str) -> PaperRecord:
    """The site's paper `slug`; a slug that names no paper of the site is refused."""
    for paper in PAPERS:
        if paper.slug == slug:
            return paper
    raise ValueError(f"no paper of the site has the slug {slug!r}")


def paper_title_problems(*, sources: Sequence[Path] | None = None) -> list[str]:
    """Check paper-title references against the editorially reviewed registry.

    Fronts may wrap mathematical notation in HTML or Markdown, but its letters keep
    their case. Full titles in reader sources must match too; short descriptive links
    and part labels are independent prose. This check imports renderers without
    rendering pages or writing output. Reviewed CMOS titles are pinned separately in
    the behavioral tests; this is not a grammatical title-case converter.
    """
    import importlib  # noqa: PLC0415

    from devtools import overview_sections, site_documents  # noqa: PLC0415

    problems: list[str] = []
    records = {record.slug: record for record in PAPERS}

    def plain(title: str) -> str:
        return " ".join(
            re.sub(r"</?[A-Za-z][^>]*>", "", html.unescape(title))
            .replace("$", "")
            .replace("*", "")
            .split()
        )

    def check(where: str, title: str, expected: str) -> None:
        if plain(title) != expected:
            problems.append(f"{where}: paper title {title!r}; expected {expected!r}")

    for record in PAPERS:
        renderer = importlib.import_module(record.module)
        check(f"{record.module}.TITLE", renderer.TITLE, record.title)
        check(f"{record.module}.FRONT", renderer.FRONT.title, record.title)
        if renderer.FRONT.series is not None:
            for part in renderer.FRONT.series.parts:
                if part.slug not in records:
                    problems.append(f"{record.module}.series: unknown paper {part.slug!r}")
                    continue
                check(
                    f"{record.module}.series[{part.slug}]", part.title, records[part.slug].title
                )
        path = paper_path(record.slug)
        cards = [paper for paper in overview_sections.PAPERS if paper.href == path]
        if len(cards) != 1:
            problems.append(f"Papers cards: expected one card for {path}, found {len(cards)}")
        for card in cards:
            check(f"Papers card {path}", card.title, record.title)
        page_cards = [card for card in overview_sections.PAGES if card[0] == path]
        if len(page_cards) != 1:
            problems.append(
                f"Overview cards: expected one card for {path}, found {len(page_cards)}"
            )
        for card in page_cards:
            check(f"Overview card {path}", card[2], record.title)

    if sources is None:
        sources = (
            *(document.source for document in site_documents.DOCUMENTS),
            *sorted(TEMPLATES.glob("*-article.md")),
        )
    titles = (*(record.title for record in PAPERS), *REFERENCED_PAPER_TITLES)
    for source in sources:
        text = source.read_text(encoding="utf-8")
        text = re.sub(r"(?m)^[ \t]*>.*$", "", text)
        text = re.sub(r"</?[A-Za-z][^>]*>", "", html.unescape(text))
        text = text.replace("$", "").replace("*", "")
        for title in titles:
            pattern = r"\s+".join(re.escape(word) for word in title.split())
            for match in re.finditer(r"(?<!\w)" + pattern + r"(?!\w)", text, re.IGNORECASE):
                if plain(match.group()) != title:
                    line = text[: match.start()].count("\n") + 1
                    check(f"{source}:{line}", match.group(), title)
    return problems


def paper_path(slug: str, suffix: str = ".html") -> str:
    """Where a paper is served, by path under the site's root: its page, or with
    `suffix` its Markdown (`.md`) or its PDF (`.pdf`)."""
    return f"{PAPERS_DIR}/{slug}{suffix}"


#: Where the person profiles were served until 2026-10-13: every address under it is a
#: forwarder to the same name under `PROFILES_DIR` (`MOVED_PAGES`).
LEGACY_PROFILES_DIR = "contributors"

#: The profiles the reviewed preview served under `LEGACY_PROFILES_DIR` before the move,
#: by their id there, each with the id of the record it forwards to. The set is fixed: a
#: profile added since has only its `profiles/` address, and `kleddamag`,
#: `queuingtheorydotcom` and `wand125` forward to the records that credit Marc Leonard
#: Overbeck, Manasseh Ahmed and Hiroaki Hosono by name.
LEGACY_PROFILES: dict[str, str] = {
    **{
        identifier: identifier
        for identifier in (
            "erich-friedman",
            "evan-daniel",
            "f-gobel",
            "francisco-couzo",
            "gustavo-massaccesi",
            "guzhou0806",
            "hiroshi-nagamochi",
            "joshua-levy",
            "michael-j-kearney",
            "mira",
            "peter-shiu",
            "ryu-sungjoon",
            "sam-burns",
            "tokoharu",
            "walter-stromquist",
            "walter-trump",
            "wolfram-bentz",
        )
    },
    "kleddamag": "marc-leonard-overbeck",
    "queuingtheorydotcom": "manasseh-ahmed",
    "wand125": "hiroaki-hosono",
}

#: Every page the published site serves, by path under the site root, whichever build
#: writes it. The navigation bar links only to these, and tests hold it to that.
SITE_PAGES: tuple[str, ...] = (
    "index.html",
    "news.html",
    "changelog.html",
    "atlas.html",
    "frontier.html",
    "about.html",
    RESULTS_PAGE,
    ASYMPTOTICS_PAGE,
    VERIFICATION_PAGE,
    f"{PROFILES_DIR}/index.html",
    "papers.html",
    "tutorials.html",
    "posters.html",
    "documentation.html",
    "report.html",
    "resources.html",
    *(paper_path(paper.slug) for paper in PAPERS),
    "tutorial.html",
    "tutorial-advanced.html",
    "visualize.html",
    "workbench/index.html",
    *DOCUMENT_PAGES,
)

#: Every page that moved or was withdrawn, by the path it was served at and where a
#: visit to it is sent now: a path under the site's root, or the address of a file on
#: `main`. Three generated views of the record were served as reader documents until
#: 2026-10-01 (think-bk2e). The results register's page gave way to the Results Table
#: and the status table's to the Visual Atlas, each built from the same record; the
#: defect log is internal to the repository, so its old address opens the file on
#: GitHub. The papers moved to `papers/<slug>.html` the same day (think-cmz6): the
#: explainer from `explainer.html`, where it had been since the overview took the root,
#: and the optimality paper from `n11-optimality/t-060-explainer.html`, with the landing
#: address its directory had. Each old path is still served, as a forwarder
#: (`forwarder_pages`), so a link written before the change arrives with its query and
#: its fragment. Nothing on the site links an old path; a test holds every page to that.
#: The person profiles moved from `contributors/` (`LEGACY_PROFILES_DIR`) to `profiles/`
#: on 2026-10-13 (think-0v2c), since the directory lists cited paper authors beside the
#: project's contributors; the directory and each profile the reviewed preview served
#: there keep a forwarder at the earlier address (`LEGACY_PROFILES`).
#: Retired synopsis addresses, retired on 2026-12-24 (`think-6o6w`) when `SYNOPSIS.md` was
#: archived to `docs/project/research/research-2026-10-01-s-n-program-chronicle.md` and its
#: live reference sections moved to `operating-rules.md` and `conventions.md`. Every
#: historical synopsis URL forwards to its live on-site destination.
LEGACY_SYNOPSIS_PAGES: tuple[tuple[str, str], ...] = (
    ("synopsis.html", "documentation.html"),
    ("synopsis/the-program-at-a-glance.html", RESULTS_PAGE),
    ("synopsis/workflow-entry-contracts.html", "documentation.html"),
    ("synopsis/handoff-record.html", "documentation.html"),
    ("synopsis/what-is-built.html", "development.html"),
    ("synopsis/terminology.html", "conventions.html"),
    ("synopsis/the-problem.html", "tutorial.html"),
    ("synopsis/the-lay-of-the-land-by-n.html", "frontier.html"),
    ("synopsis/n-11-end-to-end.html", "tutorial-advanced.html"),
    ("synopsis/theoretical-results.html", RESULTS_PAGE),
    ("synopsis/the-cell-decomposition.html", "tutorial-advanced.html"),
    ("synopsis/the-corner-and-the-method-it-forced.html", "tutorial-advanced.html"),
    ("synopsis/the-program-so-far.html", "documentation.html"),
    ("synopsis/the-hypothesis-registry.html", "documentation.html"),
    ("synopsis/sessions-conducted.html", "documentation.html"),
    ("synopsis/experiments-conducted.html", "documentation.html"),
    ("synopsis/the-defect-record.html", "documentation.html"),
    ("synopsis/where-this-stands.html", "frontier.html"),
    ("synopsis/references.html", "resources.html"),
)
MOVED_PAGES: tuple[tuple[str, str], ...] = (
    ("downloads.html", "posters.html"),
    ("all-results.html", RESULTS_PAGE),
    (RECENT_RESULTS_PAGE, RESULTS_PAGE),
    ("status.html", "atlas.html"),
    ("defects.html", repo_url(repo_links.DEFECTS, kind="blob")),
    ("explainer.html", paper_path(N11_LOWER_BOUNDS_EXPLAINER)),
    ("n11-optimality/t-060-explainer.html", paper_path(N11_OPTIMALITY_REVIEW)),
    ("n11-optimality/index.html", paper_path(N11_OPTIMALITY_REVIEW)),
    # Atlas owns case browsing; the retired directories keep incoming selectors.
    ("cases.html", "atlas.html"),
    ("cases/index.html", "atlas.html"),
    *LEGACY_SYNOPSIS_PAGES,
    (f"{LEGACY_PROFILES_DIR}/index.html", f"{PROFILES_DIR}/index.html"),
    *(
        (f"{LEGACY_PROFILES_DIR}/{old}.html", f"{PROFILES_DIR}/{new}.html")
        for old, new in LEGACY_PROFILES.items()
    ),
)
#: What a forwarder that leads off the site calls the place it sends a reader, by that
#: place's address. A forwarder to a page of the site calls the page by the page's own
#: name, from the record the page writes its head from (`forwarded_metas`).
OFF_SITE_TITLES: dict[str, str] = {
    repo_url(repo_links.DEFECTS, kind="blob"): "defects.md on GitHub",
}
#: Every file that moved and is not a page, the same way: the papers' Markdown and PDF,
#: which a script cannot forward. Each old path is served as a copy of the new one, made
#: when the site is assembled, since the files come from other builds than this one: by
#: the Pages workflow's `publish` job, and by `preview_site.copy_moved_files` on one
#: machine. The first paper's had been linked since September, a dated review among the
#: links; the optimality paper's PDF was linked from the README. Atlas PDFs keep their
#: original addresses as copies of the dated October 8 edition too.
#: Atlas PDFs moved from `known-best-1-{100,324}.pdf` to `square-packings-*-20261008.pdf`
#: and now to dated+hashed `square-packings-*-YYYY-MM-DD-<hash>.pdf`; the retired addresses
#: remain served as assembly-time copies of the active PDFs so existing links stay live.
MOVED_FILES: tuple[tuple[str, str], ...] = (
    ("known-best-1-100.pdf", "square-packings-100-2026-12-14-7477d6.pdf"),
    ("known-best-1-324.pdf", "square-packings-324-2026-12-14-7477d6.pdf"),
    ("square-packings-100-20261008.pdf", "square-packings-100-2026-12-14-7477d6.pdf"),
    ("square-packings-324-20261008.pdf", "square-packings-324-2026-12-14-7477d6.pdf"),
    ("t-018-explainer.md", paper_path(N11_LOWER_BOUNDS_EXPLAINER, ".md")),
    ("t-018-explainer.pdf", paper_path(N11_LOWER_BOUNDS_EXPLAINER, ".pdf")),
    ("n11-optimality/t-060-explainer.md", paper_path(N11_OPTIMALITY_REVIEW, ".md")),
    ("n11-optimality/t-060-explainer.pdf", paper_path(N11_OPTIMALITY_REVIEW, ".pdf")),
)
FORWARDER = TEMPLATES / "site-forwarder.html"

#: Every file a render reads beside the record `overview_data.INPUTS` names; `inputs()`
#: is the two together. The Pages workflow's deploy filter and the scope tool are checked
#: against that, so a page cannot go stale because an input moved unseen. The record is
#: read through `sqpack`'s loaders and the pages are kpress pages, so the package, the
#: vendored kpress and the locked environment are inputs, as they are the explainer's.
RENDER_INPUTS: tuple[Path, ...] = (
    Path(__file__).resolve(),
    PACKING / "site-changelog.yaml",
    PACKING / "site-changelog.schema.yaml",
    PACKING / "devtools/render_changelog.py",
    PACKING / "devtools/profile_links.py",
    PACKING / "devtools/render_n11_lower_bounds_explainer.py",
    PACKING / "atlas/rendering/trump11-overview.svg",
    PACKING / "atlas/rendering/kingbird29-overview.svg",
    *GITHUB_ICON_INPUTS,
    PACKING / "devtools/site_popovers.py",
    PACKING / "devtools/site_navigation.py",
    NAVIGATION_SCRIPT,
    RESOURCES_ARTICLE,
    PACKING / "devtools/site_resources.py",
    PACKING / "devtools/site_tallies.py",
    PACKING / "devtools/record_presentation.py",
    PACKING / "devtools/github_references.py",
    # The News label rubric, whose `Short` column a News meter and the archive's S
    # buttons quote (`render_changelog.news_significance_meanings`).
    PACKING / "campaign" / "result-import.md",
    PACKING / "devtools/news_highlights.py",
    PACKING / "devtools/build_known_best_atlas.py",
    PACKING / "devtools/atlas_print_font.py",
    PACKING / "devtools/default_drawings.py",
    PACKING / "devtools/improvement_rule.py",
    PACKING / "devtools/pictured_source.py",
    PACKING / "devtools/evand_exact_certificates.py",
    PACKING / "devtools/fonts/atlas-print",
    SITE_CSS,
    PACKING / "devtools/templates/site-math.css",
    PACKING / "devtools/site_math.py",
    PACKING / "devtools/site_assets.py",
    PACKING / "devtools/probes/site_assets/preload_fonts.js",
    PACKING / "devtools/node/render-site-math.mjs",
    SITE_RESULT_CSS,
    SITE_CONTRIBUTOR_CSS,
    SITE_NAV,
    SITE_NAV_CSS,
    PAPER_TYPE_CSS,
    OVERVIEW_ARTICLE,
    ATLAS_ARTICLE,
    ABOUT_ARTICLE,
    NEWS_ARTICLE,
    CHANGELOG_ARTICLE,
    REPORT_RESULTS,
    RESULTS_ARTICLE,
    ASYMPTOTICS_ARTICLE,
    PACKING / "devtools" / "render_asymptotics.py",
    PACKING / "devtools" / "tex_plain.py",
    PACKING / "frontier" / "asymptotic-waste-bounds.yaml",
    PACKING / "frontier" / "general-theorems.yaml",
    PACKING / "frontier" / "open-questions.yaml",
    VERIFICATION_ARTICLE,
    VISUALIZE_ARTICLE,
    PAPERS_ARTICLE,
    TUTORIALS_ARTICLE,
    POSTERS_ARTICLE,
    DOCUMENTATION_ARTICLE,
    REPORT_ARTICLE,
    FORWARDER,
    BROWSER,
    PACKING / "src" / "sqpack",
    PACKING / "devtools" / "site_documents.py",
    PACKING / "devtools" / "paper_front.py",
    PACKING / "devtools" / "result_overview.py",
    PACKING / "devtools" / "atlas_legend.py",
    PACKING / "devtools" / "result_status.py",
    PACKING / "devtools" / "site_urls.py",
    PACKING / "site-urls.yaml",
    PACKING / "devtools" / "hydrate_pages_data.py",
    PUBLISHED_PARTITIONS_MANIFEST,
    PACKING / "devtools" / "render_n1024_cases.py",
    PACKING / "devtools" / "site_horizons.py",
    # The card every page's head names is drawn beside the pages, in the page's colours.
    PACKING / "devtools" / "social_card.py",
    PACKING / "devtools" / "rung_scale.py",
    # The atlas's regularized layer: which cases have a view, and their drawings
    # (`overview_sections.atlas_regularized`, `render_frontier_page.packing_svg`).
    PACKING / "atlas" / "known-best" / "regularized" / "index.json",
    PACKING / "atlas" / "known-best" / "regularized" / "rendering",
    REPO / repo_links.TUTORIAL,
    REPO / repo_links.TUTORIAL_ADVANCED,
    REPO / repo_links.README,
    REPO / repo_links.CONVENTIONS,
    REPO / repo_links.DEVELOPMENT,
    PACKING / "devtools" / "repo_links.py",
    REPO / "vendor" / "kpress",
    PACKING / "pyproject.toml",
    PACKING / "uv.lock",
)

#: The one place a site page fetches what it is drawn with: the site's shared assets
#: (`site_assets`), named by a relative path from wherever the page is served.
_ASSET_PATH = r"(?:\.\./)*assets/"
# A fetch a page may not make: a script with a source outside the shared assets, a
# `<link>` that is not the canonical link, a data URI, or a stylesheet or face preload
# from the shared assets, a CSS import, or a `url()` in the page's own text that is not a
# data URI or a fragment. A shared stylesheet's own `url()`s name the faces beside it.
_EXTERNAL_REFERENCE = re.compile(
    rf'<script(?![^>]*\ssrc="{_ASSET_PATH}js/)[^>]*\ssrc='
    r'|<link(?![^>]*\srel="canonical")(?![^>]*\shref="data:)'
    rf'(?![^>]*\srel="(?:stylesheet|preload)"[^>]*\shref="{_ASSET_PATH})'
    rf'(?![^>]*\sdata-site-font-preload(?=\s|>)[^>]*\shref="{_ASSET_PATH}fonts/)[^>]*\shref='
    r"|@import\b"
    r"""|url\(\s*(?!["']?(?:data:|#))"""
)
#: A page a build writes is named here as if it stood at the site's root, as
#: `kpress_page` writes every address; a page under a directory is rebased after.
_FROM_ROOT = "index.html"


def canonical_url(name: str) -> str:
    """A served page's canonical URL, from its path under the site's root: the address it
    is served at. A directory's `index.html` is served as the directory, so the overview
    is the root and the workbench is `workbench/`."""
    if name == "index.html" or name.endswith("/index.html"):
        return SITE_URL + name.removesuffix("index.html")
    return SITE_URL + name


#: What a page is to Open Graph: a page of the site, or a paper.
PageKind = Literal["website", "article"]
_ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")

#: Chromium's speculation rules, which every site page's head carries
#: (`speculation_rules_tag`): another page of the site is prerendered once a reader holds
#: the pointer on its link for about 200 ms or presses it ("moderate"), so the click swaps
#: in a page whose layout is already done. On a phone Chrome reads "moderate" from the
#: viewport instead, prerendering a large link near the last tap once scrolling stops.
#: Other browsers ignore the element, and Chromium keeps at most two such prerenders
#: alive. Only pages are matched: the root, a directory index and `.html`, so a linked
#: file (a PDF, the multi-megabyte poster SVGs News links) is never fetched on a hover.
#: The site is static, so an unused prerender costs its fetch and its layout. What it
#: saves is measured in `think-gr4c`, provisionally until `think-15b4` builds the tool.
SPECULATION_RULES: Mapping[str, Any] = {
    "prerender": [
        {
            "where": {
                "and": [
                    {"href_matches": ["/", "/*/", "/*.html"]},
                    {"not": {"selector_matches": "[download]"}},
                ]
            },
            "eagerness": "moderate",
        }
    ]
}


class PageMeta(NamedTuple):
    """What a page says of itself in its `<head>`: to a tab, to a search engine and to
    whatever draws a preview of a shared link (`head_tags`)."""

    name: str
    """The page's own name, with no site name after it: `Results`. The overview's is
    the project's name."""
    description: str
    """One or two plain sentences on this page and no other, `DESCRIPTION_LIMIT`
    characters at most."""
    path: str
    """Where the page is served, under the site's root: `results.html`,
    `workbench/index.html`. Its canonical URL is read from this (`canonical_url`)."""
    kind: PageKind = "website"
    """`article` for a paper, `website` for every other page."""
    published: str = ""
    """For a paper that states them, the day it was first published and the day it was
    last revised, as ISO dates (`2026-09-05`)."""
    modified: str = ""
    structured_data: tuple[Mapping[str, Any], ...] = ()
    extra_meta: tuple[tuple[str, str], ...] = ()


#: The records the Results Table, Posters, Visual Atlas and Finite Frontier write their
#: heads from, named here because a forwarder to any of them previews it
#: (`forwarded_metas`).
RESULTS_META = PageMeta("Results Table", RESULTS_DESCRIPTION, RESULTS_PAGE)
VERIFICATION_META = PageMeta(
    "Verification",
    "How to read result ratings, evidence, credits, and supersession "
    "in the square-packing archive.",
    VERIFICATION_PAGE,
)
POSTERS_META = PageMeta(
    "Posters",
    "Printable PDF posters of the first 100, 324, or 1,024 best-known square packings, "
    "with bounds and linked source records.",
    "posters.html",
)
DOCUMENTATION_META = PageMeta(
    "Project Documentation",
    "Project guides, research records, verification policy, and development.",
    "documentation.html",
)
RESOURCES_META = PageMeta(
    "Resources",
    (
        "Square-packing projects, repositories, and references, "
        "linked to their authors and registered results."
    ),
    "resources.html",
)
ATLAS_META = PageMeta(
    "Visual Atlas",
    ATLAS_DESCRIPTION,
    "atlas.html",
)
FRONTIER_META = PageMeta(
    "Finite Frontier",
    FRONTIER_DESCRIPTION,
    "frontier.html",
    structured_data=(
        {
            "@context": "https://schema.org",
            "@type": "Dataset",
            "name": "Square packing frontier register",
            "description": FRONTIER_DESCRIPTION,
            "url": canonical_url("frontier.html"),
            "license": repo_url("LICENSE"),
            "creator": {"@type": "Organization", "name": PROJECT_NAME},
        },
    ),
)


def atlas_meta(available_max_n: int | None = None) -> PageMeta:
    """Page metadata for `atlas.html`, widening the stated case horizon above 324."""
    from sqpack.known_best import KNOWN_BEST_CORPUS  # noqa: PLC0415

    if available_max_n is None or available_max_n <= KNOWN_BEST_CORPUS.last_n:
        return ATLAS_META
    description = (
        "The best known square packings and reported or verified bounds for 1 to "
        f"{available_max_n:,} unit squares, with drawings, case records and the "
        "complete Finite Frontier."
    )
    return ATLAS_META._replace(description=description)


def frontier_meta(available_max_n: int | None = None) -> PageMeta:
    """Page metadata for `frontier.html`, widening the stated case horizon above 324."""
    from sqpack.known_best import KNOWN_BEST_CORPUS  # noqa: PLC0415

    if available_max_n is None or available_max_n <= KNOWN_BEST_CORPUS.last_n:
        return FRONTIER_META
    description = (
        "Every tracked case of packing n unit squares in the smallest square, "
        f"n = 1 to {available_max_n:,}: best known packing, reported and verified "
        "bounds, and their records."
    )
    dataset = {
        "@context": "https://schema.org",
        "@type": "Dataset",
        "name": "Square packing frontier register",
        "description": description,
        "url": canonical_url("frontier.html"),
        "license": repo_url("LICENSE"),
        "creator": {"@type": "Organization", "name": PROJECT_NAME},
    }
    return FRONTIER_META._replace(description=description, structured_data=(dataset,))


def breadcrumb_data(*items: tuple[str, str]) -> dict[str, Any]:
    """Structured breadcrumbs, with each address resolved from the site's root."""
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": position,
                "name": label,
                "item": canonical_url(path),
            }
            for position, (label, path) in enumerate(items, start=1)
        ],
    }


def page_title(name: str) -> str:
    """A page's `<title>`: its own name, then the project's. The overview's name is the
    project's, written once."""
    return name if name == PROJECT_NAME else f"{name}{TITLE_SEPARATOR}{PROJECT_NAME}"


def social_card_url() -> str:
    """The card image's address on the deployed site, which every page names in full."""
    return SITE_URL + SOCIAL_CARD


def social_card_alt() -> str:
    """What the card is a picture of, for a reader who cannot see it."""
    from devtools.overview_sections import HERO_CASE  # noqa: PLC0415

    return (
        f"The best packing known of {HERO_CASE} unit squares in a square: rows of upright "
        "squares around a diagonal band of tilted ones. Under it, the name "
        f"{PROJECT_NAME}."
    )


def head_tags(page: PageMeta) -> str:
    """A page's identity and its link preview, the one definition every page's head is
    written from: the site's own pages (`kpress_page`), the two papers and the workbench.

    One tag to a line: the title, the description, the canonical link, the Open Graph set
    and the Twitter set. The preview's title is the page's own name, since `og:site_name`
    already says whose page it is, and its description is the page's own. Every address
    is absolute, built from `SITE_URL`, because a crawler reads these off the markup with
    no base to resolve against: the canonical URL and `og:url` are one address, the one
    the page is served at, and the image is the site's one card (`SOCIAL_CARD`), with the
    size `devtools.social_card` draws it at so a consumer can reserve its box. None of
    them is a load: no browser fetches any of them to draw the page.

    The description is refused if it is empty, runs over `DESCRIPTION_LIMIT` or breaks
    across lines, and a paper's dates if they are not ISO dates, so a page that would
    carry a broken tag does not render. `check_published_site.head_problems` holds a
    rendered page to this set.
    """
    description = page.description.strip()
    if not description or "\n" in description or len(description) > DESCRIPTION_LIMIT:
        raise SystemExit(
            f"{page.path}: a description is one line of at most {DESCRIPTION_LIMIT} "
            f"characters, and this is {len(description)}: {description!r}"
        )
    if not page.name.strip():
        raise SystemExit(f"{page.path}: a page has a name")
    page = page._replace(name=site_navigation.navigation_title(page.path, page.name))
    for moment in (page.published, page.modified):
        if moment and not _ISO_DATE.fullmatch(moment):
            raise SystemExit(f"{page.path}: {moment!r} is not an ISO date")
    if (page.published or page.modified) and page.kind != "article":
        raise SystemExit(f"{page.path}: only an article states when it was published")

    def attribute(value: str) -> str:
        return html.escape(value, quote=True)

    def meta(key: str, value: str) -> str:
        # Open Graph's tags are `property`; the description and Twitter's are `name`.
        named = "property" if key.startswith(("og:", "article:")) else "name"
        return f'<meta {named}="{key}" content="{attribute(value)}">'

    url = canonical_url(page.path)
    image = social_card_url()
    alt = social_card_alt()
    article = [
        meta(f"article:{key}_time", moment)
        for key, moment in (("published", page.published), ("modified", page.modified))
        if moment
    ]
    title = page.name if page.kind == "article" else page_title(page.name)
    structured = tuple(
        data for data in page.structured_data if data.get("@type") != "BreadcrumbList"
    )
    if trail := site_navigation.breadcrumb_data(page.path, page.name, SITE_URL):
        structured += (trail,)
    return "\n".join(
        (
            f"<title>{html.escape(title, quote=False)}</title>",
            meta("description", description),
            meta("robots", "max-image-preview:large"),
            *(
                (meta("google-site-verification", SEARCH_CONSOLE_VERIFICATION),)
                if SEARCH_CONSOLE_VERIFICATION
                else ()
            ),
            *(meta(key, value) for key, value in page.extra_meta),
            *(
                '<script type="application/ld+json">'
                + json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace(
                    "<", "\\u003c"
                )
                + "</script>"
                for data in structured
            ),
            f'<link rel="canonical" href="{attribute(url)}">',
            meta("og:type", page.kind),
            meta("og:site_name", PROJECT_NAME),
            meta("og:locale", SITE_LOCALE),
            meta("og:title", page.name),
            meta("og:description", description),
            meta("og:url", url),
            meta("og:image", image),
            meta("og:image:type", "image/png"),
            meta("og:image:width", str(SOCIAL_CARD_WIDTH)),
            meta("og:image:height", str(SOCIAL_CARD_HEIGHT)),
            meta("og:image:alt", alt),
            *article,
            meta("twitter:card", "summary_large_image"),
            meta("twitter:title", page.name),
            meta("twitter:description", description),
            meta("twitter:image", image),
            meta("twitter:image:alt", alt),
        )
    )


def speculation_rules_tag() -> str:
    """`SPECULATION_RULES` as the element a site page's head carries, after `head_tags`.

    The site's own pages carry it (`kpress_page`, `static_content_page`); the papers and
    the forwarders do not. A paper is a versioned publication whose bytes this would
    change, and a reader reaching one from a site page is prerendered by that page's
    rules, which are what decide; a forwarder leaves at once.
    """
    return (
        '<script type="speculationrules">'
        + json.dumps(SPECULATION_RULES, separators=(",", ":")).replace("<", "\\u003c")
        + "</script>"
    )


def inputs() -> tuple[Path, ...]:
    """Every file any page this module renders reads: its own inputs and the record's.

    The page modules are imported here rather than at the top because
    `render_frontier_page` reads `render_n11_lower_bounds_explainer`, which imports this module.
    The forwarders preview the papers from the papers' own records (`forwarded_metas`), so
    the files the explainer's sentence is read from are inputs too: its walkthrough's
    certificates, which name the case, and T-026's record with what it is checked against.
    """
    from devtools import overview_data  # noqa: PLC0415
    from devtools import render_n11_lower_bounds_explainer as explainer  # noqa: PLC0415
    from devtools.evand_exact_certificates import COMPARISON_RECEIPT  # noqa: PLC0415
    from devtools.render_case_pages import CASES_INPUTS  # noqa: PLC0415
    from devtools.render_contributors import inputs as contributor_inputs  # noqa: PLC0415
    from devtools.render_frontier_page import FRONTIER_INPUTS  # noqa: PLC0415

    return tuple(
        dict.fromkeys(
            (
                *RENDER_INPUTS,
                BROWSER / "favicon-48.png",
                BROWSER / "apple-touch-icon.png",
                *overview_data.INPUTS,
                COMPARISON_RECEIPT,
                *FRONTIER_INPUTS,
                *CASES_INPUTS,
                *contributor_inputs(),
                *explainer.COMPOSITE_ASSETS,
                *explainer.WALKTHROUGH,
                explainer.THRESHOLD_CERTIFICATE,
                explainer.THRESHOLD_FINE_CERTIFICATE,
                explainer.CURRENT_BOUND_RECORD,
                explainer.THRESHOLD_PROOF,
            )
        )
    )


class Page(NamedTuple):
    """One rendered page: where it is served and its bytes."""

    name: str
    html: str


def page_assets(*, styles: Sequence[Path] = ()) -> tuple[str, str]:
    """Shared face preloads and stylesheets, followed by the site's type and layout.

    The returned script is retained for self-contained paper callers. General site
    pages prepare mathematics during the build and do not load that runtime.
    """
    from devtools import site_assets  # noqa: PLC0415
    from devtools.render_n11_lower_bounds_explainer import (  # noqa: PLC0415
        code_symbol_face_css,
        kpress_static,
        site_glyph_face_css,
    )

    bundle = site_assets.shared()
    static = kpress_static()
    code_symbols = bundle.assets.stylesheet(
        "code-symbols.css", code_symbol_face_css(static, bundle.assets.face)
    )
    site_glyphs = bundle.assets.stylesheet(
        "site-glyphs.css", site_glyph_face_css(static, bundle.assets.face)
    )
    own = (
        PAPER_TYPE_CSS,
        SITE_NAV_CSS,
        SITE_CSS,
        SITE_RESULT_CSS,
        SITE_CONTRIBUTOR_CSS,
        *styles,
    )
    head = "\n".join(
        [
            bundle.head(_FROM_ROOT),
            site_assets.stylesheet_tag(code_symbols, _FROM_ROOT),
            site_assets.stylesheet_tag(site_glyphs, _FROM_ROOT),
            *(
                site_assets.stylesheet_tag(bundle.assets.stylesheet_file(path), _FROM_ROOT)
                for path in own
            ),
        ]
    )
    return head, site_assets.script_tag(bundle.katex_js, _FROM_ROOT)


def assert_fetches_only_assets(name: str, page: str) -> None:
    """Refuse a page that would fetch anything to be drawn but the site's shared assets
    (`site_assets`): a script or stylesheet with another source, a CSS import, or a
    `url()` or `<link>` that is not a data URI or a fragment. What a reader opens
    afterwards is fetched then, from the site itself: a page a card's popover frames,
    and a result's overview (`result_fragments`)."""
    checked = re.sub(
        r'<link rel="(?:icon|apple-touch-icon)"[^>]*href="(?:\.\./)*'
        r'(?:favicon\.svg|favicon-48\.png|apple-touch-icon\.png)"[^>]*>',
        "",
        page,
    )
    hit = _EXTERNAL_REFERENCE.search(checked)
    if hit:
        excerpt = page[max(hit.start() - 60, 0) : hit.end() + 80]
        raise SystemExit(f"{name} fetches more than the site's assets: ...{excerpt}...")


def nav_html(current: str, *, root: str = "") -> str:
    """The navigation bar, with the current page marked."""
    return site_navigation.navigation_links(current, root=root)


class NavShell(NamedTuple):
    """The navigation bar for a page kpress does not render, in the three places it goes.

    `head` opens the page's `<head>`: kpress's pre-paint theme bootstrap, kpress's design
    tokens with the one face the bar is set in, the text tokens every page shares
    (`paper-type.css`), and `site-nav.css`. `header` is the bar
    in the shell `site-nav.css` gives an application page, for the start of `<body>`,
    with the page's section tabs after the bar when it has them.
    `script` is the gear's program, `overview/theme.js`, for the end of `<body>`.
    """

    head: str
    header: str
    script: str


#: The face the bar is set in, the one `@font-face` of kpress's tokens an application page
#: needs: `--kpress-font-sans` leads with it.
_NAV_FACE = re.compile(r'font-family:\s*"Source Sans 3 Variable";\s*font-style:\s*normal;')


def nav_shell(current: str, *, root: str, tabs: str = "") -> NavShell:
    """The site's navigation bar, gear included, for an application page: the workbench.

    The same partial, stylesheet and theme program every kpress page carries, with the
    theme bootstrap kpress's standalone page runs before first paint, so the bar sits
    where it does on every page and one stored choice, `kpress.theme`, drives the theme
    on all of them. kpress's tokens come whole but for their faces, of which only the
    bar's own is kept and inlined; the page's own stylesheet, placed after them, keeps
    any of its own custom properties the tokens also name. `tabs`, a section's tab bar
    (when supplied), follows the bar in the header, as on a kpress page.
    """
    from devtools.render_n11_lower_bounds_explainer import (  # noqa: PLC0415
        FONT_FACE_BLOCK,
        inline_font_urls,
        kpress_static,
        theme_bootstrap,
    )

    static = kpress_static()
    tokens = (static / "css" / "style-tokens.css").read_text(encoding="utf-8")
    tokens = FONT_FACE_BLOCK.sub(
        lambda match: match.group(0) if _NAV_FACE.search(match.group(0)) else "", tokens
    )
    if not _NAV_FACE.search(tokens):
        raise SystemExit("kpress's style-tokens.css no longer declares the bar's face")
    tokens = inline_font_urls(tokens, static / "css")
    head = (
        f"{favicon_html()}\n"
        f"<script>{theme_bootstrap(static)}</script>\n"
        f"<script>{_script_text(EMBED_SCRIPT)}</script>\n"
        f"<style>{tokens}</style>\n"
        f"<style>{PAPER_TYPE_CSS.read_text(encoding='utf-8')}</style>\n"
        f"<style>{SITE_NAV_CSS.read_text(encoding='utf-8')}</style>"
    )
    header = (
        '<div class="site-app-shell">\n<header class="kpress-site-header">\n'
        f"{nav_html(current, root=root)}{tabs}</header>\n</div>"
    )
    scripts = f"<script>{kpress_client_script()}</script>\n" + "\n".join(
        f"<script>{_script_text(path)}</script>"
        for path in (THEME_SCRIPT, NAVIGATION_SCRIPT, HEADROOM_SCRIPT, TOOLTIP_SCRIPT)
    )
    return NavShell(head, header, scripts)


#: The icon's size in a tab, in CSS pixels: whole pixels, so its one-pixel frame
#: (`packing_svg(frame_px=)`) lands on the pixel grid.
FAVICON_PX = 16


@cache
def favicon_url() -> str:
    """The site's icon: case 11, Trump's packing of eleven squares, drawn small as a
    data URI, so it costs no fetch. It names its ink and paper, since a tab has no page
    colour to inherit."""
    from devtools.render_frontier_page import packing_svg  # noqa: PLC0415

    svg = packing_svg(11, units=200, ink="#17202a", paper="#ffffff", frame_px=FAVICON_PX)
    svg = svg.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
    return f"data:image/svg+xml,{quote(svg)}"


def image_dimensions(source: Path) -> tuple[int, int]:
    """An existing PNG or SVG's intrinsic size, without a native imaging runtime."""
    if source.suffix == ".png":
        with source.open("rb") as image:
            header = image.read(24)
        if header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
            raise SystemExit(f"{source}: expected a PNG with an IHDR header")
        width, height = struct.unpack(">II", header[16:24])
    elif source.suffix == ".svg":
        attributes = ET.parse(source).getroot().attrib
        width, height = (int(attributes[name]) for name in ("width", "height"))
    else:
        raise SystemExit(f"{source}: no intrinsic-size reader for this image format")
    if width < 1 or height < 1:
        raise SystemExit(f"{source}: image dimensions must be positive")
    return width, height


def favicon_html(*, inline: bool = False, root: str = "") -> str:
    """The site's icon as the link every page's head carries once: the site's pages, the
    two papers, the workbench, each case's record file and each forwarder to a page of
    the site (`check_published_site.head_problems`)."""
    if inline:
        return f'<link rel="icon" type="image/svg+xml" href="{favicon_url()}">'
    return "\n".join(
        (
            f'<link rel="icon" type="image/svg+xml" href="{root}favicon.svg">',
            f'<link rel="icon" type="image/png" sizes="48x48" href="{root}favicon-48.png">',
            (
                f'<link rel="apple-touch-icon" sizes="180x180" '
                f'href="{root}apple-touch-icon.png">'
            ),
        )
    )


def colophon_lines(*, edition: str = PUBLICATION_EDITION) -> str:
    """Project attribution, typesetting credit, then the optional edition on separate lines.

    The attribution names the site before the repository, since a credits line with room
    for both says where to read the work first and where it is kept second (the owner,
    2026-10-26). Papers omit the site edition because their own edition appears in their
    credits.
    """

    def part(markup: str) -> str:
        return f'<span class="site-colophon-part">{markup}</span>'

    def line(*parts: str) -> str:
        shown = [part(markup) for markup in parts if markup]
        return f'<span class="site-colophon-line">{" · ".join(shown)}</span>'

    def address(url: str) -> str:
        shown = url.removeprefix("https://").removesuffix("/")
        return f'<a href="{url}">{html.escape(shown)}</a>'

    return (
        line(
            html.escape(PROJECT_NAME),
            address(SITE_URL),
            address(repo_links.REPO_URL),
        )
        + line(
            f'Formatted and typeset with <a href="{FLOWMARK_URL}">Flowmark</a> '
            f'and <a href="{KPRESS_URL}">KPress</a>',
        )
        + (line(html.escape(edition)) if edition else "")
    )


def colophon_html() -> str:
    """The shared site footer, with the edition on its own bottom line."""
    return f'<p class="site-colophon">{colophon_lines()}</p>'


def article_overlay_shells(page: str) -> str:
    """Add the shared article overlays once, including on standalone record pages."""
    from devtools.render_case_pages import case_popover  # noqa: PLC0415

    shells = []
    if "data-case-popover" not in page:
        shells.append(case_popover())
    return page.replace(
        "</body>",
        '<div class="kpress site-overlay-shells">' + "".join(shells) + "</div></body>",
        1,
    )


def article_page_scripts(page_scripts: Sequence[Path]) -> tuple[Path, ...]:
    """Load shared fetch/lifecycle code before every article controller."""
    return tuple(
        dict.fromkeys(
            (
                THEME_SCRIPT,
                NAVIGATION_SCRIPT,
                HEADROOM_SCRIPT,
                TOOLTIP_SCRIPT,
                ARTICLE_LOADER_SCRIPT,
                POPOVER_SCRIPT,
                *page_scripts,
                CASE_POPOVER_SCRIPT,
            )
        )
    )


def _navigation_heading(body: str, path: str) -> str:
    """Use the menu's page name for its first heading, retaining legacy anchor IDs."""
    if path in {"index.html", "./", ""}:
        return body
    title = site_navigation.navigation_title(path)
    if not title:
        return body
    heading = re.search(r"(<h1\b[^>]*>)(.*?)(</h1>)", body, re.DOTALL)
    if heading is not None:
        aliases = "".join(re.findall(r'<a\b[^>]*\bid="[^"]+"[^>]*></a>', heading[2]))
        return body[: heading.start(2)] + html.escape(title) + aliases + body[heading.end(2) :]
    markdown_heading = re.search(r"^# ([^\n]+)$", body, re.MULTILINE)
    if markdown_heading is None:
        return body
    anchor = re.sub(r"[^a-z0-9]+", "-", markdown_heading[1].lower()).strip("-")
    return (
        body[: markdown_heading.start()]
        + f'<h1 id="{anchor}">{html.escape(title)}</h1>'
        + body[markdown_heading.end() :]
    )


def kpress_page(
    markdown: str,
    *,
    name: str,
    current: str,
    title: str,
    description: str,
    toc: bool | Literal["auto"],
    rewrite_body: Callable[[str], str] | None = None,
    page_scripts: Sequence[Path] = (),
    page_styles: Sequence[Path] = (),
    trust_mode: Literal["trusted", "sanitized"] = "trusted",
    strict_anchors: bool = False,
    tabs: str = "",
    kind: PageKind = "website",
    structured_data: tuple[Mapping[str, Any], ...] = (),
    extra_meta: tuple[tuple[str, str], ...] = (),
    prepare_math: bool = True,
) -> Page:
    """One standalone kpress page with the site's layer, nav and colophon.

    `title` is the page's own name, with no site name after it, and `description` its
    own sentence: its `<title>`, description, canonical link and link preview are the
    site's one set (`head_tags`), in place of the tags kpress's shell writes. `kind` is
    `article` for a paper.

    `tabs`, a section's tab bar (when supplied), follows the navigation bar in the
    header slot, where the workbench's shell also puts it, so it sits in one place on
    every page of its section.

    `page_scripts` are page programs in checked `.js` files, each placed in its own
    script element after the math scripts and the navigation bar's theme control
    (`overview/theme.js`); no script text is written here.
    `strict_anchors` raises kpress's `broken_anchor` warning, an in-page `#…` link
    with no target, to a failure; the reader documents are rendered that way.
    """
    from kpress.format.model import DocumentInput, RenderOptions  # noqa: PLC0415
    from kpress.format.render import render_page  # noqa: PLC0415

    title = site_navigation.navigation_title(name, title)
    markdown = _navigation_heading(markdown, name)
    document = DocumentInput(
        title=page_title(title),
        source_text=markdown,
        source_path=name,
        body_markdown=markdown,
        trust_mode=trust_mode,
    )
    head, _math_scripts = page_assets(styles=page_styles)
    options = RenderOptions(
        asset_mode="inline",
        asset_policy="none",
        content_card=False,
        show_doc_header=False,
        include_toc="auto" if toc == "auto" else "on" if toc else "off",
        head_extra_html=(
            f"{favicon_html()}{head}<script>{_script_text(EMBED_SCRIPT)}</script>"
        ),
        header_html=nav_html(name or current) + tabs,
        footer_html=colophon_html(),
    )
    rendered = render_page(document, options)
    errors = [
        d
        for d in rendered.diagnostics
        if d.get("severity") == "error" or (strict_anchors and d.get("type") == "broken_anchor")
    ]
    if errors:
        raise SystemExit(f"{name}: kpress reported errors: {errors[:3]}")
    page = _site_head(
        name,
        rendered.html,
        PageMeta(
            title,
            description,
            name,
            kind,
            structured_data=structured_data,
            extra_meta=extra_meta,
        ),
    )
    prose = 'class="kpress-prose kpress-long-text'
    page = page.replace(prose + '"', prose + ' site-page"', 1)
    page = _document_scrolls(name, page)
    page = page.replace(
        "</header>", "</header>" + site_navigation.breadcrumbs_html(name, title), 1
    )
    page = _KPRESS_CELL_LABELS.sub("", page)
    # Site pages have no model-driven widgets; TOC/history use their static DOM.
    page = re.sub(
        r'<script type="application/json" id="kpress-(?:page-model|diagnostics)">.*?</script>',
        "",
        page,
        flags=re.DOTALL,
    )
    if rewrite_body is not None:
        page = rewrite_body(page)
    page = article_overlay_shells(page)
    from devtools import site_assets  # noqa: PLC0415

    assets = site_assets.shared().assets
    programs = "".join(
        f"\n{site_assets.script_tag(ref, _FROM_ROOT)}"
        for ref in (
            kpress_client_asset(),
            *(assets.script_file(path) for path in article_page_scripts(page_scripts)),
        )
    )
    page = page.replace("</body>", f"{programs}\n</body>", 1)
    from devtools import site_math  # noqa: PLC0415

    if prepare_math:
        page = site_math.prepare(page)
    assert_fetches_only_assets(name, page)
    return Page(name, page)


#: The column label and position kpress writes on every table cell, `data-col` and
#: `data-col-index`, hooks for a downstream decorator (`kpress.contract`) that nothing on
#: the site reads: about 128 KB of the frontier page, whose size has a ceiling, and a
#: little of every page with a table. Every page drops them (`think-k8xp`).
_KPRESS_CELL_LABELS = re.compile(r' data-col="[^"]*" data-col-index="\d+"')


#: What kpress's standalone shell writes of a page's identity: its own link-preview tags,
#: then the title. The site writes the whole set itself (`head_tags`), so this goes.
_KPRESS_IDENTITY = re.compile(
    r'(?:<(?:meta (?:property="og:|name="twitter:)|link rel="canonical")[^>]*>\s*)*'
    r"<title>[^<]*</title>"
)


def _site_head(name: str, page: str, meta: PageMeta) -> str:
    """Put the site's identity tags (`head_tags`) where kpress's shell wrote its own.

    kpress writes four link-preview tags on every page whatever it is told, with
    `og:type` always `website` and the preview's title the tab's, so they are taken out
    with the title they precede rather than added to: a head with two `og:title` is read
    differently by each consumer. A shell that stops writing them there fails here.
    """
    found = _KPRESS_IDENTITY.search(page)
    body = page.find("<body")
    if found is None or body < 0 or found.start() > body:
        raise SystemExit(f"{name}: kpress's shell no longer writes a title in its head")
    identity = head_tags(meta) + "\n" + speculation_rules_tag()
    page = page[: found.start()] + identity + page[found.end() :]
    head = page[: page.find("<body")]
    stray = [
        tag
        for tag in ("<title>", 'property="og:title"', 'name="twitter:card"', 'rel="canonical"')
        if head.count(tag) != 1
    ]
    if stray:
        raise SystemExit(f"{name}: the head does not carry exactly one of {stray}")
    return page


#: kpress's standalone shell marks `<main>` as the pane the document scrolls in.
_MAIN_VIEWPORT = '<main class="kpress-page-main kpress-viewport" data-kpress-viewport>'


def _document_scrolls(name: str, page: str) -> str:
    """Name the document as kpress's viewport, as the explainer's shell does.

    `site.css` lets a site page scroll the document rather than `<main>`, so the
    navigation bar can stick, and kpress has to be told: its scroll-spy observes and
    listens on the element marked `data-kpress-viewport`, and with `<main>` still marked
    it watched a pane that never scrolls and the contents rail never followed the
    reader. Its popovers place themselves against the same element.
    """
    if page.count(_MAIN_VIEWPORT) != 1 or page.count("<html ") != 1:
        raise SystemExit(f"{name}: kpress's shell no longer marks <main> as its viewport")
    page = page.replace(
        _MAIN_VIEWPORT, _MAIN_VIEWPORT.removesuffix(" data-kpress-viewport>") + ">"
    )
    return page.replace("<html ", "<html data-kpress-viewport ", 1)


def kpress_client_asset() -> AssetRef:
    """kpress's contents-rail and history modules as one classic script, a file of the
    site's shared assets.

    Flattened by the explainer's checked flattener, since kpress ships them as modules,
    which a page read from a file cannot load; see
    `render_n11_lower_bounds_explainer.kpress_client_js`.
    """
    from devtools import site_assets  # noqa: PLC0415

    return site_assets.shared().assets.script("kpress-behaviors.js", kpress_client_script())


def kpress_client_script() -> str:
    """The site's checked KPress behaviors and shared tooltip placement API."""
    from devtools.render_n11_lower_bounds_explainer import (  # noqa: PLC0415
        kpress_client_js,
        kpress_static,
    )

    return kpress_client_js(
        kpress_static(),
        modules=KPRESS_CLIENT_MODULES,
        api=KPRESS_CLIENT_API,
        frame=KPRESS_CLIENT_FRAME,
    )


def _script_text(path: Path) -> str:
    """A page program's text, refused if it would close its own script element early."""
    script = path.read_text(encoding="utf-8")
    if "</script" in script.lower():
        raise SystemExit(f"{path.name} contains a closing script tag")
    return script


def fill(template: str, values: dict[str, str], *, where: str) -> str:
    """Substitute every `{{NAME}}`; a placeholder left over or a value unused fails."""
    unused = [key for key in values if "{{" + key + "}}" not in template]
    if unused:
        raise SystemExit(f"{where}: values with no placeholder: {', '.join(unused)}")
    for key, value in values.items():
        template = template.replace("{{" + key + "}}", value)
    left = re.findall(r"\{\{[A-Z_]+\}\}", template)
    if left:
        raise SystemExit(f"{where}: unfilled placeholders: {', '.join(sorted(set(left)))}")
    return template


def _template_markdown(path: Path, values: dict[str, str]) -> str:
    markdown = fill(path.read_text(encoding="utf-8"), values, where=path.name)
    # The prose names a repository file as `repo:PATH`, which becomes its link on `main`
    # through the one helper every page links the repository with (`repo_links`).
    return re.sub(
        r'(\]\(|href=")repo:([^)"\s#]+)',
        lambda match: match[1] + repo_url(match[2]),
        markdown,
    )


def report_results() -> str:
    """The invitation to report a result, its two paragraphs and its button, as About
    and the overview both carry it under a heading of their own."""
    from devtools import overview_sections  # noqa: PLC0415

    return _template_markdown(
        REPORT_RESULTS,
        {"NEW_ISSUE_URL": NEW_ISSUE_URL, "ARROW_RIGHT": overview_sections.arrow_icon("right")},
    )


def _use_atlas_canvas(
    *,
    available_max_n: int | None,
    pose_bundle: str | None,
) -> bool:
    """Whether the rendered atlas pages link `atlas-canvas.js` and mount `SiteAtlasCanvas`."""
    from sqpack.known_best import KNOWN_BEST_CORPUS  # noqa: PLC0415

    return pose_bundle is not None or (
        available_max_n is not None and available_max_n > KNOWN_BEST_CORPUS.last_n
    )


def overview_page(
    *,
    available_max_n: int | None = None,
    default_max_n: int | None = None,
    pose_bundle: str | None = None,
    include_1024: bool = False,
    poster_1024_dir: Path | None = None,
) -> Page:
    """A short introduction, bounded previews, papers, and links to the full pages."""
    from devtools import (  # noqa: PLC0415
        activity_chart,
        news_highlights,
        overview_data,
        overview_sections,
        render_changelog,
        render_contributors,
    )

    use_canvas = _use_atlas_canvas(
        available_max_n=available_max_n,
        pose_bundle=pose_bundle,
    )
    effective_pose_bundle = (
        pose_bundle
        if pose_bundle is not None
        else (ATLAS_POSE_BUNDLE_URL if use_canvas else None)
    )
    atlas_markup = (
        overview_sections.atlas_preview()
        if (available_max_n is None and default_max_n is None and effective_pose_bundle is None)
        else overview_sections.atlas_grid(
            homepage=True,
            default_max_n=default_max_n,
            available_max_n=available_max_n,
            pose_bundle=effective_pose_bundle,
        )
    )
    atlas_scripts = (
        (ATLAS_VIEW_SCRIPT, ATLAS_CANVAS_SCRIPT, ATLAS_GRID_SCRIPT)
        if use_canvas
        else (ATLAS_VIEW_SCRIPT, ATLAS_GRID_SCRIPT)
    )

    overview = overview_data.load()
    document = render_changelog.load()
    values = {
        "HERO": overview_sections.hero(),
        "ACTIVITY_CHART": activity_chart.render_activity_chart(overview),
        "NEWS_PREVIEW": news_highlights.render(document),
        # The log's newest days under the News box, each section with its own button
        # (the owner, 3 November 2026).
        "CHANGELOG_PREVIEW": overview_sections.changelog_preview(overview, document),
        "ATLAS_GRID": atlas_markup,
        "PAPER_CARDS": overview_sections.homepage_paper_cards(),
        "PDF_CARDS": overview_sections.homepage_pdf_card(
            include_1024=include_1024,
            poster_1024_dir=poster_1024_dir,
        ),
        "RECENT": overview_sections.recent_table(overview),
        "RESULTS_LINK_ATTRIBUTES": overview_sections.all_results_link_attributes(overview),
        "PROFILES": render_contributors.profile_preview(),
        "ARROW_RIGHT": overview_sections.arrow_icon("right"),
        "ARROW_DOWNLOAD": overview_sections.arrow_icon("download"),
        "ATLAS_PDF": (
            overview_sections.poster_1024_pdf_name(poster_1024_dir)
            if include_1024
            else overview_sections.PDF_CARD_SPECS[1][0]
        ),
    }
    markdown = _template_markdown(OVERVIEW_ARTICLE, values)
    return kpress_page(
        markdown,
        name="index.html",
        current="overview",
        title=PROJECT_NAME,
        description=OVERVIEW_DESCRIPTION,
        toc=False,
        rewrite_body=_case_links,
        # `results.css` draws the Recent Major Results table, and the rollup the
        # Changelog section shares with the Changelog page.
        page_styles=(HOMEPAGE_CSS, RESULTS_CSS, ACTIVITY_CHART_CSS),
        page_scripts=(
            ACTIVITY_CHART_SCRIPT,
            NEWS_CARDS_SCRIPT,
            NEWS_FILTERS_SCRIPT,
            FORWARD_SCRIPT,
            TABLE_SCRIPT,
            POPOVER_SCRIPT,
            ROW_POPOVER_SCRIPT,
            CASE_POPOVER_SCRIPT,
            *atlas_scripts,
        ),
    )


def atlas_page(
    *,
    available_max_n: int | None = None,
    default_max_n: int | None = None,
    pose_bundle: str | None = None,
) -> Page:
    """Every tracked packing, with controls and links to its case record."""
    from devtools import overview_sections  # noqa: PLC0415
    from devtools.site_horizons import resolve_page_horizon  # noqa: PLC0415
    from sqpack.known_best import KNOWN_BEST_CORPUS  # noqa: PLC0415

    horizon = resolve_page_horizon("atlas", available_override=available_max_n)
    effective_available = horizon.available_max_n
    meta = atlas_meta(effective_available)
    if effective_available > KNOWN_BEST_CORPUS.last_n:
        available_math = f"{effective_available:,}".replace(",", "{,}")
        scope_prose = (
            f"The Visual Atlas shows the best-known packings for all {effective_available:,} "
            f"cases (with formal case proof records for "
            f"$n = 1\\ldots {KNOWN_BEST_CORPUS.last_n}$ "
            f"and exact-verified witnesses through $n = {available_math}$)."
        )
    else:
        scope_prose = (
            f"The Visual Atlas shows the best-known packings for all "
            f"{KNOWN_BEST_CORPUS.last_n} cases."
        )

    use_canvas = _use_atlas_canvas(
        available_max_n=available_max_n,
        pose_bundle=pose_bundle,
    )
    effective_pose_bundle = (
        pose_bundle
        if pose_bundle is not None
        else (ATLAS_POSE_BUNDLE_URL if use_canvas else None)
    )
    atlas_markup = (
        overview_sections.atlas_grid()
        if (available_max_n is None and default_max_n is None and effective_pose_bundle is None)
        else overview_sections.atlas_grid(
            default_max_n=default_max_n,
            available_max_n=available_max_n,
            pose_bundle=effective_pose_bundle,
        )
    )
    atlas_scripts = (
        (ATLAS_VIEW_SCRIPT, ATLAS_CANVAS_SCRIPT, ATLAS_GRID_SCRIPT)
        if use_canvas
        else (ATLAS_VIEW_SCRIPT, ATLAS_GRID_SCRIPT)
    )
    markdown = _template_markdown(
        ATLAS_ARTICLE,
        {
            "SCOPE_PROSE": scope_prose,
            "ATLAS_GRID": atlas_markup,
        },
    )
    return kpress_page(
        markdown,
        name=meta.path,
        current="atlas",
        title=meta.name,
        description=meta.description,
        structured_data=meta.structured_data,
        toc=False,
        rewrite_body=lambda page: _case_links(_authored_profile_links(page)),
        page_scripts=(
            FORWARD_SCRIPT,
            POPOVER_SCRIPT,
            *atlas_scripts,
            CASE_POPOVER_SCRIPT,
        ),
    )


def news_page() -> Page:
    """Public contribution and launch announcements, grouped by day."""
    from devtools import activity_chart, render_changelog  # noqa: PLC0415

    news_markup = render_changelog.render_news(render_changelog.load())
    markdown = _template_markdown(
        NEWS_ARTICLE,
        {
            "ACTIVITY_CHART": activity_chart.render_activity_chart_from_register(),
            "NEWS": news_markup,
        },
    )
    return kpress_page(
        markdown,
        name="news.html",
        current="news",
        title="News",
        description=(
            "Project news: newly launched results, papers and downloads, rated S3 and "
            "above, with the detail on each. The Changelog lists every change."
        ),
        toc=False,
        page_styles=(ACTIVITY_CHART_CSS,),
        page_scripts=(
            ACTIVITY_CHART_SCRIPT,
            NEWS_CARDS_SCRIPT,
            FILTER_MENU_SCRIPT,
            NEWS_FILTERS_SCRIPT,
            NEWS_FORWARD_SCRIPT,
        ),
        rewrite_body=_case_links,
    )


def changelog_page() -> Page:
    """The whole record as one concise log: a disclosure a day, newest first, holding
    that day's results, new record packings and rows beyond the corpus, then its site and
    project changes as one line each (`overview_sections.changelog_rollup`).

    News and this page divide the work rather than share it. News carries the
    mathematical and newsworthy items, fewer of them and with the detail on each; this
    page is concise and close to complete, and links each change to its GitHub issues and
    pull requests, and to its News story where it has one. The section was the home
    page's Recently Added until 26 October 2026, when the owner moved it here and asked
    the home page for a button instead.
    """
    from devtools import overview_data, overview_sections, render_changelog  # noqa: PLC0415

    overview = overview_data.load()
    document = render_changelog.load()
    markdown = _template_markdown(
        CHANGELOG_ARTICLE,
        {
            "CHANGELOG": overview_sections.changelog_rollup(overview, document),
            "CHANGELOG_SINCE": overview_sections.changelog_since(overview, document),
            "CHANGELOG_FILE": repo_url(repo_links.CHANGELOG),
            "ARROW_EXTERNAL": overview_sections.arrow_icon("external"),
        },
    )
    return kpress_page(
        markdown,
        name=render_changelog.CHANGELOG_PAGE,
        current="changelog",
        title="Changelog",
        description=(
            "The Squares Project changelog: every retained contribution and launch, "
            "newest merge date first, with the issues and pull requests behind each one."
        ),
        toc=False,
        rewrite_body=_case_links,
        # The log draws with the rollup classes `results.css` defines, as the home page's
        # Changelog section does.
        page_styles=(RESULTS_CSS,),
        page_scripts=(POPOVER_SCRIPT,),
    )


def about_page() -> Page:
    """The project narrative, approach, attribution, and supporting resources."""
    from devtools import render_changelog  # noqa: PLC0415

    markdown = _template_markdown(
        ABOUT_ARTICLE,
        {
            "NEWS_LEGACY_ANCHORS": render_changelog.legacy_news_anchors(
                render_changelog.load()
            ),
        },
    )
    return kpress_page(
        markdown,
        name="about.html",
        current="about",
        title="The Squares Project",
        description=(
            "The Squares Project studies square packing through proofs, verified "
            "computations, and a public research record. "
            "Read about its approach and contributors."
        ),
        toc=False,
        rewrite_body=lambda page: _case_links(_authored_profile_links(page, full_names=True)),
        page_scripts=(POPOVER_SCRIPT, NEWS_FORWARD_SCRIPT),
    )


def results_page() -> Page:
    """Every registered result, one row each at its own id, sortable and filterable."""
    from devtools import overview_data, overview_sections  # noqa: PLC0415
    from devtools.render_case_pages import compact_visual_math_classes  # noqa: PLC0415

    overview = overview_data.load()
    values = {
        "ARROW_RIGHT": overview_sections.arrow_icon("right"),
        "RESULTS_TABLE": overview_sections.results_table(overview),
    }
    markdown = fill(
        RESULTS_ARTICLE.read_text(encoding="utf-8"), values, where=RESULTS_ARTICLE.name
    )
    page = kpress_page(
        markdown,
        name=RESULTS_META.path,
        current="results",
        title=RESULTS_META.name,
        description=RESULTS_META.description,
        toc=False,
        rewrite_body=_authored_profile_links,
        page_styles=(RESULTS_CSS,),
        page_scripts=(TABLE_SCRIPT, POPOVER_SCRIPT, ROW_POPOVER_SCRIPT),
    )

    return page._replace(html=compact_visual_math_classes(page.html, profile_links=True))


def asymptotics_page() -> Page:
    """Asymptotics, general theorems, open problems, and historical errata."""
    from devtools import render_asymptotics  # noqa: PLC0415
    from devtools.render_case_pages import compact_visual_math_classes  # noqa: PLC0415

    values = render_asymptotics.template_values()
    markdown = fill(
        ASYMPTOTICS_ARTICLE.read_text(encoding="utf-8"),
        values,
        where=ASYMPTOTICS_ARTICLE.name,
    )
    page = kpress_page(
        markdown,
        name=ASYMPTOTICS_PAGE,
        current="asymptotics",
        title="Asymptotic Frontier",
        description=ASYMPTOTICS_DESCRIPTION,
        toc=True,
        strict_anchors=True,
        page_scripts=(TABLE_SCRIPT, POPOVER_SCRIPT, ROW_POPOVER_SCRIPT),
    )
    return page._replace(html=compact_visual_math_classes(page.html))


def verification_page() -> Page:
    """The archive's reading guide, with the complete epistemics policy one level deeper."""
    from devtools import overview_data, overview_sections  # noqa: PLC0415

    values = {
        "EPISTEMICS_URL": "epistemics.html",
        "ARROW_RIGHT": overview_sections.arrow_icon("right"),
        "STATUS_COUNTS": overview_sections.status_counts(overview_data.load()),
        "VERIFICATION": overview_sections.verification_block(),
    }
    return kpress_page(
        _template_markdown(VERIFICATION_ARTICLE, values),
        name=VERIFICATION_META.path,
        current=VERIFICATION_META.path,
        title=VERIFICATION_META.name,
        description=VERIFICATION_META.description,
        toc=False,
        rewrite_body=_authored_profile_links,
        page_styles=(RESULTS_CSS,),
    )


def papers_page() -> Page:
    """The Papers section's page: a short introduction and one large card per paper,
    each the link to its paper, which is a full page of the site. Shared article overlays
    remain available for marked record links. The introduction's links to the three parts of the
    series are the cards' own addresses, filled from the one constant each."""
    from devtools import overview_sections  # noqa: PLC0415

    values = {
        "PAPER_CARDS": overview_sections.paper_cards(papers=overview_sections.PAPERS[:-2]),
        "LOWER_BOUNDS_PAPER": overview_sections.LOWER_BOUNDS_PAPER,
        "THRESHOLD_BOUND_PAPER": overview_sections.THRESHOLD_BOUND_PAPER,
        "OPTIMALITY_PAPER": overview_sections.OPTIMALITY_PAPER,
        "METHODS_PAPER_TITLE": html.escape(paper_record(PACKING_METHODS).title),
        "METHODS_PAPER": paper_path(PACKING_METHODS),
    }
    markdown = fill(
        PAPERS_ARTICLE.read_text(encoding="utf-8"), values, where=PAPERS_ARTICLE.name
    )
    return kpress_page(
        markdown,
        name="papers.html",
        current="explanations",
        title="Papers",
        description=PAPERS_DESCRIPTION,
        toc=False,
        rewrite_body=lambda page: _authored_profile_links(page, full_names=True),
    )


def tutorials_page() -> Page:
    """The complete catalogue of first-principles and advanced tutorials."""
    from devtools import overview_sections  # noqa: PLC0415

    markdown = _template_markdown(
        TUTORIALS_ARTICLE,
        {
            "TUTORIAL_CARDS": overview_sections.paper_cards(
                papers=overview_sections.PAPERS[-2:]
            ),
            "ARROW_RIGHT": overview_sections.arrow_icon("right"),
        },
    )
    return kpress_page(
        markdown,
        name="tutorials.html",
        current="tutorials.html",
        title="Tutorials",
        description=(
            "First-principles and advanced tutorials on square packing, search, and proof."
        ),
        toc=False,
    )


def posters_page(
    *,
    include_1024: bool = False,
    poster_1024_dir: Path | None = None,
) -> Page:
    """The packing-poster PDFs and their source links (plus optional 1..1,024 poster)."""
    from devtools import overview_sections  # noqa: PLC0415

    posters_intro = (
        "Download the first 100, 324, or 1,024 best-known packings as a printable PDF."
        if include_1024
        else (
            "Download the first hundred packings or the complete 324-case Atlas "
            "as a printable PDF."
        )
    )
    markdown = _template_markdown(
        POSTERS_ARTICLE,
        {
            "POSTERS_INTRO": posters_intro,
            "PDF_CARDS": overview_sections.pdf_cards(
                include_1024=include_1024,
                poster_1024_dir=poster_1024_dir,
            ),
            "PDF_NOTE": overview_sections.pdf_note(include_1024=include_1024),
        },
    )
    return kpress_page(
        markdown,
        name=POSTERS_META.path,
        current=POSTERS_META.path,
        title=POSTERS_META.name,
        description=POSTERS_META.description,
        toc=False,
    )


def documentation_page() -> Page:
    """The complete catalogue of reader and developer documentation."""
    from devtools import overview_sections  # noqa: PLC0415

    return kpress_page(
        _template_markdown(
            DOCUMENTATION_ARTICLE,
            {"DOCUMENTATION_BLOCK": overview_sections.documentation_block()},
        ),
        name=DOCUMENTATION_META.path,
        current=DOCUMENTATION_META.path,
        title=DOCUMENTATION_META.name,
        description=DOCUMENTATION_META.description,
        toc=False,
    )


def report_page() -> Page:
    """The complete contribution instructions and existing result-submission form."""
    return kpress_page(
        _template_markdown(REPORT_ARTICLE, {"REPORT_RESULTS": report_results()}),
        name="report.html",
        current="report.html",
        title="Report a Result",
        description="Submit square-packing results with evidence and contribution credits.",
        toc=False,
    )


def resources_page() -> Page:
    """The complete shared resource directory, nested under Learn."""
    from devtools import overview_data, overview_sections  # noqa: PLC0415

    markdown = _template_markdown(
        RESOURCES_ARTICLE,
        {
            "RESOURCE_CARDS": overview_sections.other_project_cards(overview_data.load()),
            "ARROW_RIGHT": overview_sections.arrow_icon("right"),
        },
    )
    return kpress_page(
        markdown,
        name=RESOURCES_META.path,
        current="learn",
        title=RESOURCES_META.name,
        description=RESOURCES_META.description,
        toc=False,
        rewrite_body=lambda page: _authored_profile_links(page, full_names=True),
    )


def tutorial_page() -> Page:
    """`TUTORIAL.md` as a page; `site_documents` rewrites and checks its links."""
    from devtools.site_documents import tutorial_page as build  # noqa: PLC0415

    return build()


def frontier_extra_files(
    *,
    available_max_n: int | None = None,
    default_max_n: int | None = None,
    pose_bundle_files: Mapping[str, bytes] | None = None,
    pose_bundle_dir: Path | None = None,
    witness_manifest: Path | None = None,
) -> dict[str, bytes]:
    """Build optional `atlas-data/frontier-cases-325-max_n.json` bytes for extended builds."""
    from sqpack.known_best import KNOWN_BEST_CORPUS  # noqa: PLC0415

    last_corpus_n = KNOWN_BEST_CORPUS.last_n
    if (
        available_max_n is None
        or available_max_n <= last_corpus_n
        or (pose_bundle_files is None and pose_bundle_dir is None and witness_manifest is None)
    ):
        return {}
    from devtools.render_frontier_page import (  # noqa: PLC0415
        frontier_extra_filename,
        frontier_extra_json_bytes,
    )

    n_min = last_corpus_n + 1
    data = frontier_extra_json_bytes(
        available_max_n=available_max_n,
        default_max_n=default_max_n,
        n_min=n_min,
        pose_bundle_files=pose_bundle_files,
        pose_bundle_dir=pose_bundle_dir,
        witness_manifest_path=witness_manifest,
    )
    return {frontier_extra_filename(n_min, available_max_n): data}


def frontier_page(
    *,
    available_max_n: int | None = None,
    default_max_n: int | None = None,
    extra_data_url: str | None = None,
) -> Page:
    """The reported and verified bounds, with one row per tracked case."""
    from devtools.render_frontier_page import (  # noqa: PLC0415
        frontier_extra_filename,
        frontier_markdown,
    )
    from devtools.site_horizons import resolve_page_horizon  # noqa: PLC0415
    from sqpack.known_best import KNOWN_BEST_CORPUS  # noqa: PLC0415

    last_corpus_n = KNOWN_BEST_CORPUS.last_n
    horizon = resolve_page_horizon("frontier", available_override=available_max_n)
    effective_available = horizon.available_max_n
    meta = frontier_meta(effective_available)
    if effective_available > last_corpus_n:
        extra_name = frontier_extra_filename(last_corpus_n + 1, effective_available)
        url = extra_data_url if extra_data_url is not None else f"{ATLAS_DATA_DIR}/{extra_name}"
        markdown = frontier_markdown(
            fill,
            available_max_n=effective_available,
            default_max_n=default_max_n,
            extra_data_url=url,
        )
    else:
        markdown = frontier_markdown(fill)

    return kpress_page(
        markdown,
        name=meta.path,
        current="frontier",
        title=meta.name,
        description=meta.description,
        structured_data=meta.structured_data,
        toc=False,
        rewrite_body=lambda page: _case_links(_authored_profile_links(page)),
        page_scripts=(POPOVER_SCRIPT, CASE_POPOVER_SCRIPT, TABLE_SCRIPT),
    )


def static_content_page(
    body: str, *, meta: PageMeta, current: str, page_scripts: Sequence[Path] = ()
) -> Page:
    """A complete styled page around an already rendered article."""
    from devtools import site_assets, site_math  # noqa: PLC0415
    from devtools.render_case_pages import rebase_links  # noqa: PLC0415
    from devtools.render_n11_lower_bounds_explainer import (  # noqa: PLC0415
        kpress_static,
        theme_bootstrap,
    )

    body = _navigation_heading(body, meta.path)
    head, _math_scripts = page_assets()
    programs = (
        site_assets.script_tag(kpress_client_asset(), _FROM_ROOT)
        + "\n"
        + "\n".join(
            site_assets.script_tag(site_assets.shared().assets.script_file(path), _FROM_ROOT)
            for path in article_page_scripts(page_scripts)
        )
    )
    page = fill(
        (TEMPLATES / "case-record.html").read_text(encoding="utf-8"),
        {
            "HEAD": head_tags(meta)
            + "\n"
            + speculation_rules_tag()
            + "\n"
            + favicon_html()
            + head
            + f"\n<script>{_script_text(EMBED_SCRIPT)}</script>",
            "BOOTSTRAP": theme_bootstrap(kpress_static()),
            "NAV": nav_html(meta.path or current),
            "RECORD": body,
            "FOOTER": colophon_html(),
            "PROGRAMS": "",
        },
        where="case-record.html",
    )
    page = page.replace(
        "</header>", "</header>" + site_navigation.breadcrumbs_html(meta.path, meta.name), 1
    )
    page = article_overlay_shells(page)
    page = page.replace("</body>", f"{programs}\n</body>", 1)
    page = site_math.prepare(page)
    directory = str(Path(meta.path).parent)
    if directory != ".":
        page = rebase_links(page, directory)
    assert_fetches_only_assets(meta.path, page)
    return Page(meta.path, page)


def _authored_profile_links(page: str, *, full_names: bool = False) -> str:
    """Link only template-marked authored fragments, then remove their wrappers."""
    from devtools.profile_links import link_prose  # noqa: PLC0415

    return re.sub(
        r'<div class="site-profile-prose">(.*?)</div>',
        lambda match: (
            '<div class="site-profile-full-names">'
            + link_prose(match[1], full_names=True)
            + "</div>"
            if full_names
            else link_prose(match[1])
        ),
        page,
        flags=re.DOTALL,
    )


def _case_links(page: str) -> str:
    """A page's links to case records, its prose's among them, marked for its case
    popover (`render_case_pages.mark_case_links`)."""
    from devtools.render_case_pages import mark_case_links  # noqa: PLC0415

    return mark_case_links(page)


def resolve_case_manifests(
    *,
    witness_manifest: Path | None = None,
    regularized_manifest: Path | None = None,
    witness_dir: Path | None = None,
    regularized_dir: Path | None = None,
) -> tuple[Path | None, Path | None]:
    """Resolve optional witness and regularization manifest paths for extended case pages."""
    effective_witness = witness_manifest
    if effective_witness is None and witness_dir is not None:
        candidate = witness_dir / "manifest.json"
        if candidate.is_file():
            effective_witness = candidate
    effective_reg = regularized_manifest
    if effective_reg is None and regularized_dir is not None and regularized_dir.exists():
        effective_reg = regularized_dir
    return effective_witness, effective_reg


def case_records(
    *,
    available_max_n: int | None = None,
    pose_bundle_files: Mapping[str, bytes] | None = None,
    pose_bundle_dir: Path | None = None,
    witness_manifest: Path | None = None,
    regularized_manifest: Path | None = None,
    workers: int = 8,
) -> list[Page]:
    """Each case's record file, `cases/11.html`, beside the record page: the record
    alone, which the record page and every case popover fetch
    (`render_case_pages.case_records`). Like a result's overview, a record file is not
    among `PAGES`.

    When `available_max_n > KNOWN_BEST_CORPUS.last_n` and a pose bundle is provided,
    links `cases/324.html` forward to `325.html` and emits `cases/325..{available_max_n}.html`
    in parallel.
    """
    from devtools.render_case_pages import case_records as build  # noqa: PLC0415
    from sqpack.known_best import KNOWN_BEST_CORPUS  # noqa: PLC0415

    base = build()
    if (
        available_max_n is None
        or available_max_n <= KNOWN_BEST_CORPUS.last_n
        or (pose_bundle_files is None and pose_bundle_dir is None)
    ):
        return base
    from devtools import render_n1024_cases  # noqa: PLC0415

    last_corpus_n = KNOWN_BEST_CORPUS.last_n
    linked = [
        render_n1024_cases.link_case_324_to_extended(page, next_n=last_corpus_n + 1)
        if page.name == f"cases/{last_corpus_n}.html"
        else page
        for page in base
    ]
    extended = render_n1024_cases.render_extended_case_pages(
        pose_bundle_files=pose_bundle_files,
        pose_bundle_dir=pose_bundle_dir,
        witness_manifest_path=witness_manifest,
        regularization_manifest_path=regularized_manifest,
        n_min=last_corpus_n + 1,
        n_max=available_max_n,
        workers=workers,
    )
    return [*linked, *extended]


def film_markdown(*, inline: bool = False) -> str:
    """The shared film; inline readers choose when to play."""
    values = {"FILM_URL": FILM_URL}
    markdown = fill(
        VISUALIZE_ARTICLE.read_text(encoding="utf-8"), values, where=VISUALIZE_ARTICLE.name
    )
    if inline:
        heading = '<h1 class="site-visually-hidden" id="visualize">Videos</h1>'
        if not markdown.startswith(heading):
            raise ValueError("the film template no longer starts with its page heading")
        markdown = markdown.removeprefix(heading).replace(" data-autoplay", "", 1)
    return markdown


def visualize_page() -> Page:
    """The Videos page: the film of the ascent at full size.

    The film starts when the page is visited: its markup mutes it and marks it
    `data-autoplay`, and `overview/film.js` starts it unless the reader asks for reduced
    motion or the page is framed in a popover. No other page carries that script, so no
    other film on the site starts unasked."""
    markdown = film_markdown()
    return kpress_page(
        markdown,
        name="visualize.html",
        current="explanations",
        title="Videos",
        description=VISUALIZE_DESCRIPTION,
        toc=False,
        page_scripts=(FILM_SCRIPT,),
    )


def _document_page(name: str) -> Callable[[], Page]:
    def build() -> Page:
        from devtools.site_documents import document_page  # noqa: PLC0415

        return document_page(name)

    return build


#: The pages this renderer owns, by served name.
PAGES: dict[str, Callable[[], Page]] = {
    "index.html": overview_page,
    "news.html": news_page,
    "changelog.html": changelog_page,
    "atlas.html": atlas_page,
    "frontier.html": frontier_page,
    "about.html": about_page,
    RESULTS_PAGE: results_page,
    ASYMPTOTICS_PAGE: asymptotics_page,
    VERIFICATION_PAGE: verification_page,
    "papers.html": papers_page,
    "tutorials.html": tutorials_page,
    "posters.html": posters_page,
    "documentation.html": documentation_page,
    "report.html": report_page,
    "resources.html": resources_page,
    "tutorial.html": tutorial_page,
    "tutorial-advanced.html": _document_page("tutorial-advanced.html"),
    "visualize.html": visualize_page,
    **{name: _document_page(name) for name in DOCUMENT_PAGES},
}


def render_all(
    *,
    available_max_n: int | None = None,
    default_max_n: int | None = None,
    pose_bundle: str | None = None,
    include_1024: bool = False,
    poster_1024_dir: Path | None = None,
) -> list[Page]:
    """Every page, in a fixed order."""
    if (
        available_max_n is None
        and default_max_n is None
        and pose_bundle is None
        and not include_1024
        and poster_1024_dir is None
    ):
        return [build() for build in PAGES.values()]
    rendered: list[Page] = []
    for name, build in PAGES.items():
        if name == "index.html":
            rendered.append(
                overview_page(
                    available_max_n=available_max_n,
                    default_max_n=default_max_n,
                    pose_bundle=pose_bundle,
                    include_1024=include_1024,
                    poster_1024_dir=poster_1024_dir,
                )
            )
        elif name == "atlas.html":
            rendered.append(
                atlas_page(
                    available_max_n=available_max_n,
                    default_max_n=default_max_n,
                    pose_bundle=pose_bundle,
                )
            )
        elif name == "frontier.html":
            rendered.append(
                frontier_page(
                    available_max_n=available_max_n,
                    default_max_n=default_max_n,
                )
            )
        elif name == "posters.html":
            rendered.append(
                posters_page(
                    include_1024=include_1024,
                    poster_1024_dir=poster_1024_dir,
                )
            )
        else:
            rendered.append(build())
    return rendered


def iter_result_fragments(*, result_ids: frozenset[str] | None = None) -> Iterator[Page]:
    """Complete result pages, optionally selecting ids without narrowing their context.

    Chains, amendments and neighbors always use the complete register; row overlays
    extract each page's article on input."""
    from devtools import (  # noqa: PLC0415
        overview_data,
        overview_sections,
        render_case_pages,
        result_overview,
        site_urls,
    )

    overview = overview_data.load()
    rows = site_urls.load_registry()
    amendments = {row.path: row.amendments for row in rows}
    registered_paths = {row.path for row in rows}
    ordered = sorted(overview.results, key=lambda result: result.id)
    positions = {result.id: index for index, result in enumerate(ordered)}
    for result in overview.results:
        if result_ids is not None and result.id not in result_ids:
            continue
        index = positions[result.id]
        path = overview_sections.result_fragment(result.id)
        summary = overview_sections.plain_text(result.summary)
        description = f"{result.id}: {summary}. {result.credit}; {result.status}."
        if len(description) > DESCRIPTION_LIMIT:
            description = description[: DESCRIPTION_LIMIT - 1].rsplit(" ", 1)[0] + "."
        meta = PageMeta(
            f"{result.id}: {summary[:90]}",
            description,
            path,
            structured_data=(
                breadcrumb_data(
                    ("Home", "index.html"), (RESULTS_META.name, RESULTS_PAGE), (result.id, path)
                ),
            ),
        )
        body = overview_sections.result_row_popover_body(
            result,
            overview,
            amendments=amendments.get(path, ()),
            registered_paths=registered_paths,
        )
        body = body.replace('<div class="site-result"', '<article class="site-result"', 1)
        links = []
        for neighbor, relation, label in (
            (index - 1, "prev", "Previous result"),
            (index + 1, "next", "Next result"),
        ):
            if 0 <= neighbor < len(ordered):
                other = ordered[neighbor].id
                target = overview_sections.result_fragment(other)
                links.append(
                    f'<a rel="{relation}" href="{target}">{label}: {html.escape(other)}</a>'
                )
        navigation = (
            '<nav class="site-result-neighbors" aria-label="Neighboring results">'
            + " ".join(links)
            + "</nav>"
        )
        body = body.removesuffix("</div>") + navigation + "</article>"
        heading = (
            f'<h1 id="{result.id.lower()}">'
            f'<span class="site-result-id">{html.escape(result.id)}:</span> '
            f'<span class="site-result-title">'
            f"{overview_sections.tex_bounds(result.summary)}</span></h1>"
        )
        body = body.replace(">", ">" + heading, 1)
        page = static_content_page(body, meta=meta, current="results")
        compact = result_overview.compact_case_tables(page.html)
        compact = render_case_pages.compact_visual_math_classes(
            compact, all_html_classes=True, result_article_attributes=True
        )
        yield Page(page.name, compact)


def result_fragments() -> list[Page]:
    """Materialize canonical result pages for complete site publication."""
    return list(iter_result_fragments())


def forwarded_metas(available_max_n: int | None = None) -> dict[str, PageMeta]:
    """Each page of the site a forwarder leads to (`MOVED_PAGES`), by its path, with the
    record that page writes its own head from: the Results Table's, Visual Atlas's, and
    Finite Frontier's (`RESULTS_META`, `atlas_meta`, `frontier_meta`), each paper's
    `page_meta`, the explainer's as the site publishes it, and the profile directory's
    and each profile's (`render_contributors.page_metas`). They are read from the pages'
    own records and not restated, so a forwarder cannot preview a page by another name,
    kind or description than the page's own head gives it.

    The renderers are imported here rather than at the top, as in `inputs`, since each of
    them imports this module."""
    from devtools import (  # noqa: PLC0415
        render_contributors,
        render_n11_optimality_review,
        site_documents,
    )
    from devtools import render_n11_lower_bounds_explainer as explainer  # noqa: PLC0415

    metas = (
        RESULTS_META,
        POSTERS_META,
        atlas_meta(available_max_n),
        frontier_meta(available_max_n),
        DOCUMENTATION_META,
        RESOURCES_META,
        *site_documents.document_metas().values(),
        explainer.published_page_meta(),
        render_n11_optimality_review.page_meta(),
        *render_contributors.page_metas().values(),
    )
    return {meta.path: meta for meta in metas}


def forwarder_head(new: str, meta: PageMeta | None, *, old: str = "") -> str:
    """A forwarder's identity, by the rule for where it leads (`forwarder_pages`).

    To a page of the site, the identity that page's own head carries: the site's whole
    set, written from `meta`, the page's own record (`forwarded_metas`), and the site's
    icon. Its canonical link and `og:url` are the page's, so a consumer that keys a
    preview by `og:url` files the share under the page, and its name, its kind, its
    description and, for a paper, its dates are the page's, so a shared old address
    previews the page as a share of the page would. It is held as any page's head is
    (`check_published_site.head_problems`), and against the page's own head wherever the
    check has that too (`check_published_site.forwarder_problems`).

    Off the site, where `meta` is None, its title (`OFF_SITE_TITLES`) and a canonical
    link to that address and nothing else: the site does not write the page it leads
    to, so a preview could not say what it shows.
    """
    if meta is None:
        return (
            f"<title>{html.escape(OFF_SITE_TITLES[new], quote=False)}</title>\n"
            f'<link rel="canonical" href="{html.escape(new, quote=True)}">'
        )
    return f"{head_tags(meta)}\n{favicon_html(root='../' * old.count('/'))}"


def forwarder_pages(*, available_max_n: int | None = None) -> list[Page]:
    """A forwarder at each address a page used to have (`MOVED_PAGES`), so no link written
    before the change breaks.

    A forwarder is a few lines and no page of the site: `overview/forward.js`, the script
    the overview already forwards its own old fragments with, reads where the reader is
    sent from the root element and sends them there with the query string and the
    fragment they came with: the page's canonical address, a directory's own address
    where the page is its `index.html`, as the profile directory is
    (`check_published_site.forwarder_expected`). File navigation uses the registered
    physical output; the no-script refresh and link also name that file, so directory
    indexes open their content in either transport. A crawler sees the canonical
    address. It has no
    bar, no stamp and no styles, and is not among `PAGES`. A target is written as the
    old path's reader must follow it: relative for a page of the site, climbing out of
    the old path's directory where it has one, and whole for an address off it.

    A forwarder to a page of the site also carries a link preview of that page
    (`forwarder_head`), since an old address is still shared: GitHub Pages cannot answer
    one with a redirect a crawler follows, and the crawlers that draw link previews run
    no script and do not reliably follow a refresh, so a forwarder with a title and a
    canonical link alone previewed as a bare title or as nothing (think-esmk,
    2026-10-03). Its preview is the page's own, at the page's address, with the site's
    card. The one forwarder off the site, the defect log's, carries no preview.
    """
    import posixpath  # noqa: PLC0415

    from devtools.profile_links import person_label  # noqa: PLC0415

    metas = forwarded_metas(available_max_n=available_max_n)
    template = FORWARDER.read_text(encoding="utf-8")
    pages = []
    for old, new in MOVED_PAGES:
        external = new.startswith("https://")
        file_target = new if external else posixpath.relpath(new, posixpath.dirname(old))
        target = file_target
        if not external and new.endswith("/index.html"):
            directory = new.removesuffix("index.html")
            target = posixpath.relpath(directory, posixpath.dirname(old)) + "/"
        meta = None if external else metas.get(new)
        if not external and meta is None:
            raise SystemExit(f"{old} forwards to {new}, which `forwarded_metas` does not name")
        values = {
            "TARGET": html.escape(target, quote=True),
            "FILE_TARGET": html.escape(file_target, quote=True),
            "TITLE": html.escape(
                OFF_SITE_TITLES[new] if meta is None else person_label(meta.name, new)
            ),
            "HEAD": forwarder_head(new, meta, old=old),
            "FORWARD_SCRIPT": _script_text(FORWARD_SCRIPT),
        }
        page = fill(template, values, where=FORWARDER.name)
        if old in {"cases.html", "cases/index.html"}:
            from devtools.render_frontier_page import frontier_cases  # noqa: PLC0415

            numbers = [int(case["n"]) for case in frontier_cases()]
            if available_max_n is not None and numbers and available_max_n > numbers[-1]:
                numbers.extend(range(numbers[-1] + 1, available_max_n + 1))
            known = ",".join(str(n) for n in numbers)
            page = page.replace("<html ", f'<html data-case-numbers="{known}" ', 1)
        assert_fetches_only_assets(old, page)
        pages.append(Page(old, page))
    return pages


def render_site(
    *,
    available_max_n: int | None = None,
    default_max_n: int | None = None,
    pose_bundle: str | None = None,
    pose_bundle_files: Mapping[str, bytes] | None = None,
    pose_bundle_dir: Path | None = None,
    witness_manifest: Path | None = None,
    regularized_manifest: Path | None = None,
    case_workers: int = 8,
    include_1024: bool = False,
    poster_1024_dir: Path | None = None,
) -> list[Page]:
    """Every page, result, case, profile and historical address this build serves."""
    from devtools.render_contributors import contributor_pages  # noqa: PLC0415

    all_pages = (
        render_all()
        if (
            available_max_n is None
            and default_max_n is None
            and pose_bundle is None
            and not include_1024
            and poster_1024_dir is None
        )
        else render_all(
            available_max_n=available_max_n,
            default_max_n=default_max_n,
            pose_bundle=pose_bundle,
            include_1024=include_1024,
            poster_1024_dir=poster_1024_dir,
        )
    )
    all_records = (
        case_records()
        if (
            available_max_n is None
            and pose_bundle_files is None
            and pose_bundle_dir is None
            and witness_manifest is None
            and regularized_manifest is None
        )
        else case_records(
            available_max_n=available_max_n,
            pose_bundle_files=pose_bundle_files,
            pose_bundle_dir=pose_bundle_dir,
            witness_manifest=witness_manifest,
            regularized_manifest=regularized_manifest,
            workers=case_workers,
        )
    )
    all_forwarders = (
        forwarder_pages()
        if available_max_n is None
        else forwarder_pages(available_max_n=available_max_n)
    )
    return [
        *all_pages,
        *result_fragments(),
        *all_records,
        *contributor_pages(),
        *all_forwarders,
    ]


def asset_files(files: Sequence[Page]) -> dict[str, bytes]:
    """The shared assets `files` name, by path under the site's `assets/`
    (`site_assets.SiteAssets.referenced`)."""
    from devtools import site_assets  # noqa: PLC0415

    return site_assets.shared().assets.referenced(file.html for file in files)


FAVICON_FILES = ("favicon.svg", "favicon-48.png", "apple-touch-icon.png")
SEARCH_CONSOLE_VERIFICATION = ""


def support_file_paths() -> tuple[str, ...]:
    """Lightweight declarations of stable files written beside overview pages."""
    from devtools.render_case_pages import CASE_IMAGE_FILES  # noqa: PLC0415
    from devtools.render_frontier_page import drawing_paths  # noqa: PLC0415

    return (*FAVICON_FILES, *drawing_paths(), *CASE_IMAGE_FILES)


@cache
def support_files() -> dict[str, bytes]:
    """Stable icons and standalone atlas drawings."""
    from devtools.render_case_pages import CASE_IMAGE_FILES  # noqa: PLC0415
    from devtools.render_frontier_page import drawing_files, packing_svg  # noqa: PLC0415
    from devtools.site_documents import document_files  # noqa: PLC0415

    svg = packing_svg(11, units=200, ink="#17202a", paper="#ffffff", frame_px=48)
    svg = svg.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
    data = svg.encode("utf-8")
    files = {
        "favicon.svg": data,
        **drawing_files(),
        **document_files(),
        **{name: source.read_bytes() for name, source in CASE_IMAGE_FILES.items()},
    }
    for name in FAVICON_FILES[1:]:
        files[name] = (BROWSER / name).read_bytes()

    return files


class ResolvedPoseBundle(NamedTuple):
    """Resolved atlas horizon settings and optional pose bundle bytes for a site build."""

    available_max_n: int | None
    default_max_n: int | None
    pose_bundle_url: str | None
    files: dict[str, bytes] | None


def load_pose_bundle_files(bundle_dir: Path) -> tuple[dict[str, Any], dict[str, bytes]]:
    """Read and validate `meta.json` and referenced `poses-*.bin` shards from `bundle_dir`."""
    meta_path = bundle_dir / "meta.json"
    if not meta_path.is_file():
        raise FileNotFoundError(f"pose bundle metadata not found: {meta_path}")
    meta_bytes = meta_path.read_bytes()
    meta = json.loads(meta_bytes.decode("utf-8"))
    if not isinstance(meta, dict) or not isinstance(meta.get("shards"), list):
        raise TypeError(f"invalid pose bundle metadata in {meta_path}")
    files: dict[str, bytes] = {"meta.json": meta_bytes}
    for shard in meta["shards"]:
        name = str(shard["file"])
        if (
            "/" in name
            or "\\" in name
            or not name.startswith("poses-")
            or not name.endswith(".bin")
        ):
            raise ValueError(f"invalid pose shard filename in {meta_path}: {name!r}")
        shard_path = bundle_dir / name
        if not shard_path.is_file():
            raise FileNotFoundError(f"pose bundle shard missing: {shard_path}")
        files[name] = shard_path.read_bytes()
    return meta, files


def write_pose_bundle_files(output: Path, bundle_files: Mapping[str, bytes]) -> list[Path]:
    """Write `meta.json` and `poses-*.bin` into `<output>/atlas-data/`, pruning stale shards."""
    from kpress.output import write_bytes_atomic  # noqa: PLC0415

    target_dir = output / ATLAS_DATA_DIR
    target_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for name in sorted(bundle_files):
        target = target_dir / name
        data = bundle_files[name]
        if not target.is_file() or target.read_bytes() != data:
            write_bytes_atomic(target, data)
        written.append(target)
    for stale in sorted(target_dir.glob("poses-*.bin")):
        if stale.name not in bundle_files:
            stale.unlink()
    return written


def stale_pose_bundle_files(output: Path, bundle_files: Mapping[str, bytes]) -> list[str]:
    """Return site-relative paths of missing, drifted, or extra files under `atlas-data/`."""
    target_dir = output / ATLAS_DATA_DIR
    stale = [
        f"{ATLAS_DATA_DIR}/{name}"
        for name, data in sorted(bundle_files.items())
        if not (target_dir / name).is_file() or (target_dir / name).read_bytes() != data
    ]
    if target_dir.is_dir():
        stale += [
            f"{ATLAS_DATA_DIR}/{extra.name}"
            for extra in sorted(target_dir.glob("poses-*.bin"))
            if extra.name not in bundle_files
        ]
    return stale


def resolve_pose_bundle(
    *,
    pose_bundle_dir: Path | None = None,
    build_pose_bundle: bool = False,
    witness_dir: Path | None = None,
    regularized_dir: Path | None = None,
    preview_evand: Path | None = None,
    available_max_n: int | None = None,
    default_max_n: int | None = None,
    workers: int = 1,
) -> ResolvedPoseBundle:
    """Resolve optional pose-bundle files and horizon bounds for a site render."""
    from sqpack.known_best import KNOWN_BEST_CORPUS  # noqa: PLC0415

    if default_max_n is not None and default_max_n < 1:
        raise ValueError(f"--default-max-n must be >= 1, got {default_max_n}")
    if available_max_n is not None and available_max_n < 1:
        raise ValueError(f"--available-max-n must be >= 1, got {available_max_n}")

    wants_build = (
        build_pose_bundle
        or witness_dir is not None
        or regularized_dir is not None
        or preview_evand is not None
    )
    if pose_bundle_dir is not None and wants_build:
        raise ValueError(
            "cannot combine --pose-bundle-dir with --build-pose-bundle, --witness-dir, "
            "--regularized-dir, or --preview-evand"
        )

    if pose_bundle_dir is not None:
        meta, files = load_pose_bundle_files(pose_bundle_dir)
        bundle_max_n = int(meta["max_n"])
        effective_available = available_max_n if available_max_n is not None else bundle_max_n
        if effective_available > bundle_max_n:
            raise ValueError(
                f"--available-max-n {effective_available} exceeds pose bundle max_n "
                f"{bundle_max_n} in {pose_bundle_dir}"
            )
        return ResolvedPoseBundle(
            available_max_n=effective_available,
            default_max_n=default_max_n,
            pose_bundle_url=ATLAS_POSE_BUNDLE_URL,
            files=files,
        )

    if wants_build:
        from devtools import build_atlas_pose_bundle  # noqa: PLC0415

        built = build_atlas_pose_bundle.build_pose_bundle(
            max_n=available_max_n,
            preview_evand=preview_evand,
            witness_dir=witness_dir,
            regularized_dir=regularized_dir,
            workers=workers,
        )
        return ResolvedPoseBundle(
            available_max_n=int(built.meta["max_n"]),
            default_max_n=default_max_n,
            pose_bundle_url=ATLAS_POSE_BUNDLE_URL,
            files=built.files,
        )

    pose_bundle_url = (
        ATLAS_POSE_BUNDLE_URL
        if (available_max_n is not None and available_max_n > KNOWN_BEST_CORPUS.last_n)
        else None
    )
    return ResolvedPoseBundle(
        available_max_n=available_max_n,
        default_max_n=default_max_n,
        pose_bundle_url=pose_bundle_url,
        files=None,
    )


#: Default staged `n = 1..1024` poster artifacts copied to site root with `--poster-1024-dir`.
POSTER_1024_FILES: tuple[str, ...] = (
    "square-packings-1024-2026-12-14-7477d6.pdf",
    "known-best-1-1024.svg",
    "known-best-1-1024.png",
)


def load_poster_1024_files(poster_dir: Path) -> dict[str, bytes]:
    """Read and validate staged `1..1024` poster PDF, SVG, and PNG from `poster_dir`."""
    from devtools.overview_sections import poster_1024_pdf_name  # noqa: PLC0415

    expected = (
        poster_1024_pdf_name(poster_dir),
        "known-best-1-1024.svg",
        "known-best-1-1024.png",
    )
    files: dict[str, bytes] = {}
    for name in expected:
        source = poster_dir / name
        if not source.is_file():
            raise FileNotFoundError(f"staged 1..1024 poster file missing: {source}")
        files[name] = source.read_bytes()
    return files


def write_poster_1024_files(output: Path, poster_files: Mapping[str, bytes]) -> list[Path]:
    """Write staged `known-best-1-1024.{pdf,svg,png}` files into the output site root."""
    from kpress.output import write_bytes_atomic  # noqa: PLC0415

    written: list[Path] = []
    for name in sorted(poster_files):
        target = output / name
        data = poster_files[name]
        if not target.is_file() or target.read_bytes() != data:
            write_bytes_atomic(target, data)
        written.append(target)
    return written


def stale_poster_1024_files(output: Path, poster_files: Mapping[str, bytes]) -> list[str]:
    """Return site-relative paths of missing or drifted staged 1..1024 poster files."""
    return [
        name
        for name, data in sorted(poster_files.items())
        if not (output / name).is_file() or (output / name).read_bytes() != data
    ]


def write_site(
    output: Path,
    files: Sequence[Page],
    *,
    pose_bundle_dir: Path | None = None,
    pose_bundle_files: Mapping[str, bytes] | None = None,
    atlas_extra_files: Mapping[str, bytes] | None = None,
    poster_1024_files: Mapping[str, bytes] | None = None,
) -> None:
    """Write `files` under `output`, with the shared assets they name under `assets/`,
    and drop any result fragment, case record file, profile, profile forwarder or asset
    already there that is not among them, so a directory built before a result was
    withdrawn, a case dropped or an asset changed does not keep serving it."""
    from devtools import site_assets  # noqa: PLC0415
    from devtools.overview_sections import RESULT_FRAGMENTS  # noqa: PLC0415
    from devtools.render_case_pages import CASES_DIR  # noqa: PLC0415
    from devtools.site_github_links import decorate_github_links  # noqa: PLC0415

    if pose_bundle_dir is not None and pose_bundle_files is not None:
        raise ValueError("pass either pose_bundle_dir or pose_bundle_files, not both")

    output.mkdir(parents=True, exist_ok=True)
    kept = {output / file.name for file in files}
    for directory in (RESULT_FRAGMENTS, CASES_DIR, PROFILES_DIR, LEGACY_PROFILES_DIR):
        for stale in sorted((output / directory).glob("*.html")):
            if stale not in kept:
                stale.unlink()
    for file in files:
        target = output / file.name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(decorate_github_links(file.html), encoding="utf-8")
    site_assets.write_assets(output, asset_files(files))
    for name, data in support_files().items():
        target = output / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    if pose_bundle_files is not None:
        merged = (
            {**pose_bundle_files, **atlas_extra_files}
            if atlas_extra_files
            else pose_bundle_files
        )
        write_pose_bundle_files(output, merged)
    elif pose_bundle_dir is not None:
        _, loaded_bundle = load_pose_bundle_files(pose_bundle_dir)
        merged = {**loaded_bundle, **atlas_extra_files} if atlas_extra_files else loaded_bundle
        write_pose_bundle_files(output, merged)
    elif atlas_extra_files:
        from kpress.output import write_bytes_atomic  # noqa: PLC0415

        target_dir = output / ATLAS_DATA_DIR
        target_dir.mkdir(parents=True, exist_ok=True)
        for name in sorted(atlas_extra_files):
            target = target_dir / name
            data = atlas_extra_files[name]
            if not target.is_file() or target.read_bytes() != data:
                write_bytes_atomic(target, data)
    if poster_1024_files:
        write_poster_1024_files(output, poster_1024_files)
    from devtools.site_urls import write_crawl_files  # noqa: PLC0415

    write_crawl_files(output)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument(
        "--check",
        action="store_true",
        help="exit non-zero if a file on disk differs from a fresh render",
    )
    parser.add_argument(
        "--check-paper-titles",
        action="store_true",
        help="check paper-title references without rendering or writing pages",
    )
    parser.add_argument(
        "--pose-bundle-dir",
        type=Path,
        default=None,
        metavar="DIR",
        help="prebuilt directory containing meta.json and poses-*.bin to copy into atlas-data/",
    )
    parser.add_argument(
        "--build-pose-bundle",
        action="store_true",
        help="compile a quantized pose bundle on demand and write it into atlas-data/",
    )
    parser.add_argument(
        "--witness-dir",
        type=Path,
        default=None,
        metavar="DIR",
        help=("with --build-pose-bundle: staged verified Witness/v2 directory for 325..max_n"),
    )
    parser.add_argument(
        "--regularized-dir",
        type=Path,
        default=None,
        metavar="DIR",
        help=(
            "with --build-pose-bundle --witness-dir: staged regularized views and flip poses"
        ),
    )
    parser.add_argument(
        "--preview-evand",
        type=Path,
        default=None,
        metavar="DIR",
        help="with --build-pose-bundle: provisional evand/square-packing data directory",
    )
    parser.add_argument(
        "--pose-bundle-workers",
        type=int,
        default=1,
        help="worker processes when --build-pose-bundle compiles a pose bundle (default 1)",
    )
    parser.add_argument(
        "--available-max-n",
        type=int,
        default=None,
        metavar="N",
        help="highest case n offered by the atlas Range control (default: live corpus limit)",
    )
    parser.add_argument(
        "--default-max-n",
        type=int,
        default=None,
        metavar="N",
        help="initial default case horizon for atlas pages (default: site_horizons policy)",
    )
    parser.add_argument(
        "--witness-manifest",
        type=Path,
        default=None,
        metavar="PATH",
        help="optional manifest.json from assemble_n1024_packings.py for extended case pages",
    )
    parser.add_argument(
        "--regularized-manifest",
        type=Path,
        default=None,
        metavar="PATH",
        help=(
            "optional regularization-manifest.json (or staged regularized dir) "
            "for extended case pages"
        ),
    )
    parser.add_argument(
        "--case-workers",
        type=int,
        default=8,
        help="worker processes for rendering extended cases/325..max_n.html pages (default 8)",
    )
    parser.add_argument(
        "--poster-1024-dir",
        type=Path,
        default=None,
        metavar="DIR",
        help=(
            "optional staged directory containing known-best-1-1024.{pdf,svg,png} to copy into "
            "the site root and wire as the third PDF poster on posters.html and index.html"
        ),
    )
    args = parser.parse_args(argv)
    if args.check_paper_titles:
        problems = paper_title_problems()
        if problems:
            print("\n".join(problems), file=sys.stderr)
            return 1
        print(
            f"{len(PAPERS)} reviewed paper titles and {len(REFERENCED_PAPER_TITLES)} "
            "referenced titles agree across renderers, cards and references"
        )
        return 0
    from devtools.render_contributors import contributor_pages  # noqa: PLC0415

    bundle = resolve_pose_bundle(
        pose_bundle_dir=args.pose_bundle_dir,
        build_pose_bundle=args.build_pose_bundle,
        witness_dir=args.witness_dir,
        regularized_dir=args.regularized_dir,
        preview_evand=args.preview_evand,
        available_max_n=args.available_max_n,
        default_max_n=args.default_max_n,
        workers=args.pose_bundle_workers,
    )
    effective_witness_manifest, effective_reg_manifest = resolve_case_manifests(
        witness_manifest=args.witness_manifest,
        regularized_manifest=args.regularized_manifest,
        witness_dir=args.witness_dir,
        regularized_dir=args.regularized_dir,
    )
    poster_1024_files = (
        load_poster_1024_files(args.poster_1024_dir)
        if args.poster_1024_dir is not None
        else None
    )
    include_1024 = poster_1024_files is not None
    output = args.output.resolve()
    pages = (
        render_all()
        if (
            bundle.available_max_n is None
            and bundle.default_max_n is None
            and bundle.pose_bundle_url is None
            and not include_1024
        )
        else render_all(
            available_max_n=bundle.available_max_n,
            default_max_n=bundle.default_max_n,
            pose_bundle=bundle.pose_bundle_url,
            include_1024=include_1024,
            poster_1024_dir=args.poster_1024_dir,
        )
    )
    fragments = result_fragments()
    records = (
        case_records()
        if (
            bundle.available_max_n is None
            and bundle.files is None
            and effective_witness_manifest is None
            and effective_reg_manifest is None
        )
        else case_records(
            available_max_n=bundle.available_max_n,
            pose_bundle_files=bundle.files,
            witness_manifest=effective_witness_manifest,
            regularized_manifest=effective_reg_manifest,
            workers=args.case_workers,
        )
    )
    extra_frontier = frontier_extra_files(
        available_max_n=bundle.available_max_n,
        default_max_n=bundle.default_max_n,
        pose_bundle_files=bundle.files,
        witness_manifest=effective_witness_manifest,
    )
    contributors = contributor_pages()
    forwarders = (
        forwarder_pages()
        if bundle.available_max_n is None
        else forwarder_pages(available_max_n=bundle.available_max_n)
    )
    if args.check:
        from devtools.site_github_links import decorate_github_links  # noqa: PLC0415

        stale = [
            p.name
            for p in (*pages, *fragments, *records, *contributors, *forwarders)
            if not (output / p.name).is_file()
            or (output / p.name).read_text(encoding="utf-8") != decorate_github_links(p.html)
        ]
        # A file left in a directory this module writes whole, a result withdrawn or a
        # case dropped since, is stale too: `write_site` would remove it.
        from devtools.overview_sections import RESULT_FRAGMENTS  # noqa: PLC0415
        from devtools.render_case_pages import CASES_DIR  # noqa: PLC0415
        from devtools.site_urls import crawl_files  # noqa: PLC0415

        crawl, crawl_assets = crawl_files()
        stale += [
            name
            for name, text in crawl.items()
            if not (output / name).is_file()
            or (output / name).read_text(encoding="utf-8") != text
        ]
        written = {
            p.name for p in (*pages, *fragments, *records, *contributors, *forwarders)
        } | set(crawl)
        stale += [
            path.relative_to(output).as_posix()
            for directory in (RESULT_FRAGMENTS, CASES_DIR, PROFILES_DIR, LEGACY_PROFILES_DIR)
            for path in sorted((output / directory).glob("*.html"))
            if path.relative_to(output).as_posix() not in written
        ]
        from devtools import site_assets  # noqa: PLC0415

        stale += site_assets.stale_assets(
            output,
            {
                **asset_files([*pages, *fragments, *records, *contributors, *forwarders]),
                **crawl_assets,
            },
        )
        stale += [
            name
            for name, data in support_files().items()
            if not (output / name).is_file() or (output / name).read_bytes() != data
        ]
        if bundle.files is not None:
            merged_atlas = (
                {**bundle.files, **extra_frontier} if extra_frontier else bundle.files
            )
            stale += stale_pose_bundle_files(output, merged_atlas)
        elif extra_frontier:
            stale += [
                f"{ATLAS_DATA_DIR}/{name}"
                for name, data in sorted(extra_frontier.items())
                if not (output / ATLAS_DATA_DIR / name).is_file()
                or (output / ATLAS_DATA_DIR / name).read_bytes() != data
            ]
        if poster_1024_files is not None:
            stale += stale_poster_1024_files(output, poster_1024_files)
        if stale:
            print(f"stale or missing: {', '.join(stale)}", file=sys.stderr)
            return 1
        print(
            f"{len(pages)} pages, {len(fragments)} result overviews, {len(records)} case "
            f"records, {len(contributors)} profile pages and {len(forwarders)} forwarders "
            "match a fresh render"
        )
        return 0
    write_site(
        output,
        [*pages, *fragments, *records, *contributors, *forwarders],
        pose_bundle_files=bundle.files,
        atlas_extra_files=extra_frontier or None,
        poster_1024_files=poster_1024_files,
    )
    for page in pages:
        print(f"wrote {output / page.name} ({len(page.html) // 1024} KB)")
    for forwarder in forwarders:
        print(f"wrote {output / forwarder.name}, a forwarder")
    shared = asset_files([*pages, *fragments, *records, *contributors, *forwarders])
    print(
        f"wrote {len(shared)} shared assets under {output / 'assets'}/ "
        f"({sum(len(data) for data in shared.values()) // 1024} KB in all)"
    )
    if bundle.files is not None:
        bundle_bytes = sum(len(data) for data in bundle.files.values())
        print(
            f"wrote {len(bundle.files)} pose bundle files under {output / ATLAS_DATA_DIR}/ "
            f"({bundle_bytes // 1024} KB in all)"
        )
    if poster_1024_files is not None:
        poster_bytes = sum(len(data) for data in poster_1024_files.values())
        print(
            f"wrote {len(poster_1024_files)} staged 1..1024 poster files under {output}/ "
            f"({poster_bytes // 1024} KB in all)"
        )
    total = sum(len(fragment.html.encode("utf-8")) for fragment in fragments)
    places = sorted({(output / fragment.name).parent for fragment in fragments})
    print(
        f"wrote {len(fragments)} result overviews under "
        f"{', '.join(f'{place}/' for place in places)} ({total // 1024} KB in all)"
    )
    kept = sum(len(record.html.encode("utf-8")) for record in records)
    print(
        f"wrote {len(records)} case records under {output / 'cases'}/ "
        f"({kept // 1024} KB in all)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
