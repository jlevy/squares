"""The live-site check's parsing, on fixtures: the network half is not a unit of the gate."""

from __future__ import annotations

import hashlib
import http.client
import json
import re
import struct
import threading
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace
from typing import NoReturn, Self, cast

import pytest
from playwright.sync_api import Browser, BrowserContext
from playwright.sync_api import Error as PlaywrightError

from devtools import (
    check_published_site,
    overview_data,
    overview_sections,
    render_case_pages,
    render_changelog,
    render_overview,
    site_urls,
)
from devtools import render_n11_lower_bounds_explainer_pdf as pdf
from devtools.check_published_site import (
    LINK_CHECKED_PAGES,
    LOWER_BOUNDS_MARKDOWN,
    LOWER_BOUNDS_PDF,
    OMITTED_TREES,
    OPTIMALITY_PAPER,
    OPTIMALITY_PAPER_FILES,
    OPTIMALITY_PAPER_MARKDOWN,
    PAPER_VERSIONS,
    RECORD_FILE_SAMPLE,
    RECORD_LINK_PAGES,
    RECORD_LINK_SAMPLE,
    REVIEW_PAPERS,
    SERVED,
    SITE_PAGES,
    WORKBENCH_HOME,
    WORKBENCH_REVISION,
    RecordLinks,
    absent_links,
    cross_paper_link_checks,
    heading_ids,
    issue_links,
    paper_citations,
    paper_files,
    pdf_pages,
    record_link_checks,
    rendered_record_links,
    repository_links,
    row_records,
)
from devtools.check_published_site import LOWER_BOUNDS_PAPER as EXPLAINER
from devtools.overview_sections import result_fragment
from devtools.render_n11_lower_bounds_explainer import (
    COMPOSITE_ASSETS,
    MARKDOWN_OUTPUT,
    PAGE_URL,
)
from devtools.render_n11_lower_bounds_explainer_pdf import BROWSER_OVERRIDE, EXPECTED_PAGE_COUNT
from devtools.render_n11_lower_bounds_explainer_pdf import OUTPUT as PDF_OUTPUT
from devtools.repo_links import DEFAULT_BRANCH, REPO_URL, RepositoryTree, branch_paths
from sqpack.release import EXPLAINER_VERSION, OPTIMALITY_REVIEW_EDITION, PUBLICATION_EDITION
from tests import site_renders
from tests.site_renders import prepared_forwarders

LEARN_CURRENT = (
    '<span class="site-nav-fallback" data-page="learn" aria-current="true">Learn</span>'
)
PAPERS_CURRENT = '<a data-page="papers" href="../papers.html" aria-current="true">Papers</a>'
PAPER_NAVIGATION = '<ul id="site-nav-links">' + LEARN_CURRENT + PAPERS_CURRENT + "</ul>"

pytestmark = pytest.mark.usefixtures(prepared_forwarders.__name__)

#: A page's text linking into the repository four ways: from markup, from Markdown, from plain
#: text, and from inside a script, which the check must not read. `{{REPO_URL}}` and `{{SHA}}`
#: are filled in by the test; the script makes it a page, so it is a fixture and not a string.
REPOSITORY_LINKS = (
    Path(__file__).resolve().parent
    / "fixtures"
    / "check_published_site"
    / "repository-links.html"
)

COMMIT = "0123456789abcdef0123456789abcdef01234567"

#: News carries the current launch stories, the merged launch groups included, and sends
#: a reader to the Changelog for the rest. Parse only this small section; the fixture does
#: not rebuild the site or prepare math.
CHANGELOG_BODY = '<h1 id="news">News</h1>' + render_changelog.render_news(
    render_changelog.load()
)

#: The Changelog page carries the whole retained history, every entry at every
#: significance, as its article's one `changelog` section (`render_overview`
#: `changelog_page`). Since 26 October 2026 that section is the day rollup rather than a
#: story an entry, so the fixture builds it the way the page does and nothing else of the
#: page; building it the old way left the story links out and the audit rightly refused
#: it.
HISTORY_BODY = '<h1 id="changelog">Changelog</h1>' + overview_sections.changelog_rollup(
    overview_data.load(), render_changelog.load()
)

#: The tree `main` holds at the deploy: every path a fixture page links on `main`.
CHANGELOG_LINKS = branch_paths(CHANGELOG_BODY + HISTORY_BODY)
TREE = RepositoryTree(
    files=frozenset(
        {
            "README.md",
            "LICENSE",
            *(f"packing/{name}.md" for name in SITE_PAGES),
            *(path for kind, path in CHANGELOG_LINKS if kind == "blob"),
        }
    ),
    directories=frozenset(
        {"", "packing", *(path for kind, path in CHANGELOG_LINKS if kind == "tree")}
    ),
)

Fetch = Callable[..., tuple[int, bytes]]

#: The check's own reading of the checkout's commit, to tell it from a test's stand-in.
CHECKOUT_COMMIT = check_published_site.checkout_commit
#: The check's own head checks, which `failures` leaves out unless a test asks for them.
HEAD_CHECKS = check_published_site.head_checks


#: The pages a forwarder leads to, by their addresses, each with the record it writes its
#: own head from. A fixture page there says what the page says, as a deployed one does,
#: since the check holds each forwarder's preview to the head of the page it leads to.
FORWARDED = {
    render_overview.canonical_url(path): meta
    for path, meta in render_overview.forwarded_metas().items()
}


def head(path: str, *, description: str | None = None) -> str:
    """A page's head as the site writes one (`render_overview.head_tags`, then the
    site's icon), for the page served at `path` under the root, saying something of its
    own: a page a forwarder leads to, what its own record says."""
    meta = FORWARDED.get(render_overview.canonical_url(path)) or render_overview.PageMeta(
        name=f"Page {path}", description=f"What a reader finds at {path}.", path=path
    )
    if description is not None:
        meta = meta._replace(description=description)
    tags = f"{render_overview.head_tags(meta)}{render_overview.favicon_html(root='/')}"
    return f'<!doctype html><html lang="en"><head>{tags}</head>'


def card(width: int = render_overview.SOCIAL_CARD_WIDTH, height: int = 630) -> bytes:
    """The start of a PNG of this size, which is all the check reads of the card."""
    header = b"\x89PNG\r\n\x1a\n" + struct.pack(">I", 13) + b"IHDR"
    return header + struct.pack(">II", width, height) + b"\x08\x06\x00\x00\x00"


def workbench_page(commit: str, *, home: str = "../") -> bytes:
    return (
        head(check_published_site.WORKBENCH_PAGE)
        + f'<meta name="squares-workbench-revision" content="{commit}">'
        f'<div id="site-note"><a href="{home}">the overview</a></div>'
    ).encode()


def source_receipt(page: bytes) -> bytes:
    return f"\n%sqpack-source-html-sha256: {hashlib.sha256(page).hexdigest()}\n".encode()


#: How many canonical case records the fake deploy's Frontier Survey indexes.
CASE_COUNT = 324


def page(
    canonical: str,
    *,
    ref: str = DEFAULT_BRANCH,
    stamp: str = PUBLICATION_EDITION,
    link: str = "README.md",
    bar: str = "",
) -> bytes:
    """A served page as the check reads one: the head of the page served at `canonical`,
    with its canonical link, then for a paper its shared navigation state (`bar`), the
    stamp and a repository link; Frontier indexes every canonical case record."""
    path = canonical.removeprefix(render_overview.SITE_URL) or "index.html"
    index = (
        "".join(
            f'<tr id="n-{n}" data-case-href="cases/{n}.html">'
            f'<td><a href="cases/{n}.html" data-case="{n}">{n}</a></td></tr>'
            for n in range(1, CASE_COUNT + 1)
        )
        if path == "frontier.html"
        else ""
    )
    return (
        f"{head(path)}{bar}"
        f'<p>({stamp})</p><a href="{REPO_URL}/blob/{ref}/{link}">Repository</a>{index}'
        + (CHANGELOG_BODY if path == "news.html" else "")
        + (HISTORY_BODY if path == render_changelog.CHANGELOG_PAGE else "")
    ).encode()


def explainer_page(canonical: str = PAGE_URL, **kwargs: str) -> bytes:
    """The explainer has active Learn/Papers navigation and its own paper edition."""
    kwargs.setdefault("stamp", EXPLAINER_VERSION)
    return page(canonical, bar=PAPER_NAVIGATION, **kwargs)


#: The result overviews the fixture's results table names, by address beside the pages.
OVERVIEWS = ("result/t-001.html", "result/t-002.html")


def case_record(n: int) -> bytes:
    """A case's record file as it is served: a page's head for its own address, then
    its record, which names its case."""
    canonical = render_overview.canonical_url(render_case_pages.case_url(n))
    return page(canonical) + f'<article class="site-case" data-case="{n}"></article>'.encode()


def result_overview(
    result_id: str, *, ref: str = DEFAULT_BRANCH, link: str = "README.md"
) -> bytes:
    """A result's overview as it is served: the one block, with a repository link."""
    return (
        f'<article class="site-result" data-result-overview="{result_id}">'
        f'<a href="{REPO_URL}/blob/{ref}/{link}">Register</a></article>\n'
    ).encode()


#: The record link the fixture's renderer writes for every result: the one file `TREE`
#: holds at the root.
RECORD = f"{REPO_URL}/blob/{DEFAULT_BRANCH}/README.md"
#: What the renderer is taken to write for the fixture site: one record link in each of
#: two result rows, and the first overview, sampled, with the link `result_overview` gives.
EXPECTED_RECORDS = RecordLinks(
    rows={"t-001": RECORD, "t-002": RECORD},
    overviews={OVERVIEWS[0]: result_overview("t-001").decode()},
)


def result_row(row: str, *, here: bool, records: bool = True) -> str:
    """A result's row and the popover it opens, as a table of results writes them: the
    row named by `id` on the results page (`here`) and by `data-result` anywhere else,
    and its popover, whose short form ends with its line of record links."""
    link = f'<a href="{RECORD}">register</a>' if records else ""
    return (
        f'<tr {"id" if here else "data-result"}="{row}" data-s="3"><td>{row}</td>'
        '<td class="site-col-result">A result</td></tr>'
        f'<div class="site-popover site-row-pop" id="pop-result-{row}" popover role="dialog">'
        f'<dl class="site-detail"><dt>Records</dt><dd><div class="site-records">{link}</div>'
        "</dd></dl></div>"
    )


def lazy_result_row(row: str, *, here: bool, body_fallback: bool = True) -> str:
    """The deployed row: its bound popover fetches the complete result page, with
    static links to that same page in the row and the popover's fallback."""
    address = result_fragment(row)
    target = f"pop-result-{row}"
    body = (
        f'<p><a href="{address}">Read the complete result record</a></p>'
        if body_fallback
        else ""
    )
    return (
        f'<tr {"id" if here else "data-result"}="{row}" data-s="3" '
        f'data-row-popover="{target}"><td><a class="site-row-open" href="{address}">'
        f"{row}</a></td><td>A result</td></tr>"
        f'<div class="site-popover site-row-pop" id="{target}" popover role="dialog" '
        f'aria-labelledby="{target}-title"><div class="site-row-pop-body" '
        f'data-row-pop-src="{address}">{body}</div>'
        f'<p class="site-popover-actions"><a class="site-popover-action" '
        f'href="{address}">Open Result Record</a></p></div>'
    )


def lazy_site_pages(*, body_fallback: bool = True) -> dict[str, bytes]:
    """The deployed lazy shape on both tables, with each complete result page served."""
    pages = site_pages()
    for name in RECORD_LINK_PAGES:
        here = name == render_overview.RESULTS_PAGE
        for address in OVERVIEWS:
            pages[name] = pages[name].replace(
                f'<div class="site-row-pop-body" data-row-pop-src="{address}"></div>'.encode(),
                b"",
            )
        for row in EXPECTED_RECORDS.rows:
            pages[name] = pages[name].replace(
                result_row(row, here=here).encode(),
                lazy_result_row(row, here=here, body_fallback=body_fallback).encode(),
            )
    for address in OVERVIEWS:
        pages[address] = head(address).encode() + pages[address]
    return pages


def results_table(*, here: bool) -> bytes:
    """The table of results on a page, every row's popover with its record link."""
    rows = "".join(result_row(row, here=here) for row in EXPECTED_RECORDS.rows)
    return f"<table><tbody>{rows}</tbody></table>".encode()


def review_paper(review: str, *, ref: str = COMMIT, link: str = "README.md") -> bytes:
    """A review's page has active Learn/Papers navigation, version and citation."""
    slug = review.removeprefix("papers/").removesuffix(".html")
    return (
        head(review)
        + PAPER_NAVIGATION
        + f"<p>({PAPER_VERSIONS[slug]})</p>"
        + f'<a href="{REPO_URL}/blob/{ref}/{link}#anchor">Receipt</a>'
    ).encode()


def optimality_paper(*, ref: str = COMMIT, link: str = "README.md") -> bytes:
    """The optimality paper's page as the check reads one (`review_paper`)."""
    return review_paper(OPTIMALITY_PAPER, ref=ref, link=link)


def optimality_markdown(*, ref: str = COMMIT, link: str = "README.md") -> bytes:
    """The paper's Markdown, with the same citation as a Markdown link."""
    return f"[Receipt]({REPO_URL}/blob/{ref}/{link}#anchor)\n".encode()


def site_pages(**overrides: bytes) -> dict[str, bytes]:
    """Every page a good deploy serves, by served name, each named as its renderer names it,
    and the result overviews its results table names, by their address."""
    return site_naming(OVERVIEWS, **overrides)


def site_naming(named: Sequence[str], /, **overrides: bytes) -> dict[str, bytes]:
    """`site_pages`, with the results table, whichever page stands for it, naming the
    overviews in `named`."""
    pages = {
        name: page(render_overview.canonical_url(name), link=f"packing/{name}.md")
        for name in SITE_PAGES
    }
    pages[EXPLAINER] = explainer_page()
    # The record files a check samples, beside the record page that indexes them all.
    for n in {1, RECORD_FILE_SAMPLE, CASE_COUNT, CASE_COUNT + 1, 1024}:
        pages[render_case_pages.case_url(n)] = case_record(n)
    pages[check_published_site.EXTENDED_FRONTIER_JSON] = json.dumps(
        {
            "availableMaxN": 1024,
            "defaultMaxN": CASE_COUNT,
            "cases": [{"n": n} for n in range(CASE_COUNT + 1, 1025)],
        }
    ).encode()
    for address in OVERVIEWS:
        pages[address] = result_overview(address.rsplit("/", 1)[1].removesuffix(".html"))
    for review in REVIEW_PAPERS:
        pages[review] = review_paper(review)
        pages[paper_files(review)[0]] = optimality_markdown()
    pages[LOWER_BOUNDS_MARKDOWN] = b"the Markdown edition\n"
    pages[render_overview.SOCIAL_CARD] = card()
    # What keeps the links written before the papers moved: the forwarders the
    # overview's build writes, and each moved file again at its old address.
    for forwarder in render_overview.forwarder_pages():
        pages[forwarder.name] = forwarder.html.encode()
    pages.update(overrides)
    for old, new in render_overview.MOVED_FILES:
        if new in pages:
            pages.setdefault(old, pages[new])
    pages[render_overview.RESULTS_PAGE] += "".join(
        f'<div class="site-row-pop-body" data-row-pop-src="{address}"></div>'
        for address in named
    ).encode()
    for name in RECORD_LINK_PAGES:
        pages[name] += results_table(here=name == render_overview.RESULTS_PAGE)
    return pages


def test_fake_deploy_variants_keep_the_prepared_forwarders_immutable(
    prepared_forwarders: tuple[render_overview.Page, ...],
) -> None:
    first = render_overview.forwarder_pages()
    second = render_overview.forwarder_pages()
    assert first is not second
    assert tuple(first) == tuple(second) == prepared_forwarders
    first.pop()
    assert tuple(render_overview.forwarder_pages()) == prepared_forwarders
    changed = site_pages(**{"cases.html": b"a deliberately broken forwarder"})
    original = site_pages()
    assert changed is not original
    assert original["cases.html"] == next(
        page.html.encode() for page in prepared_forwarders if page.name == "cases.html"
    )
    assert changed["cases.html"] != original["cases.html"]


def fake_site(
    pages: dict[str, bytes],
    *,
    workbench: bytes | None = None,
    pdf_page_count: int = EXPECTED_PAGE_COUNT,
    receipt: bytes | None = None,
    requested: list[str] | None = None,
    lost: Sequence[str] = (),
) -> Fetch:
    """A deployed site at any root: its pages, the workbench, the PDF, and every link.
    An address ending in one of `lost` is a 404. It answers at once or not at all, so
    the retry callback the check always offers (#496 E2) is accepted and never called."""

    def fetch(
        url: str,
        *,
        head: bool = False,
        timeout: float = 30.0,
        on_retry: Callable[[int, float], object] | None = None,  # noqa: ARG001 - the seam's signature
    ) -> tuple[int, bytes]:
        assert timeout == 1
        if requested is not None:
            requested.append(url)
        if any(url.endswith(name) for name in lost):
            return 404, b"Not found"
        if url.startswith(REPO_URL):
            return 200, b""
        if url.endswith("/workbench/"):
            return 200, workbench if workbench is not None else workbench_page(COMMIT)
        if url.endswith(".pdf"):
            pages_ = b"1 0 obj << /Type /Page >> endobj\n" * pdf_page_count
            tail = receipt if receipt is not None else source_receipt(pages[EXPLAINER])
            return 200, b"%PDF-1.7\n" + pages_ + b"%%EOF" + tail
        name = "index.html" if url.endswith("/") else url.rsplit("/", 1)[1]
        nested = "/".join(url.rsplit("/", 2)[1:])
        if nested.startswith("result/") and nested not in pages:
            return 404, b"Not found"
        body = pages.get(nested, pages.get(name, b"served"))
        return 200, b"" if head else body

    return fetch


def fixture_records(monkeypatch: pytest.MonkeyPatch) -> None:
    """Hold the fixture site to the fixture's record links, as rendered at its commit.
    A test that asks about the renderer itself, or about another checkout, sets its own
    first, and that is kept."""
    monkeypatch.setattr(
        check_published_site, "deployed_registry_checks", lambda *_args, **_kwargs: []
    )
    if check_published_site.rendered_record_links is rendered_record_links:
        monkeypatch.setattr(
            check_published_site, "rendered_record_links", lambda: EXPECTED_RECORDS
        )
    if check_published_site.checkout_commit is CHECKOUT_COMMIT:
        monkeypatch.setattr(check_published_site, "checkout_commit", lambda: COMMIT)


def failures(
    monkeypatch: pytest.MonkeyPatch,
    fetch: Fetch,
    *,
    site: str = "https://example.org",
    browser: bool = False,
    heads: bool = False,
) -> list[str]:
    """What the check fails on this site. The head checks read every page again for what
    it says of itself, so a page a test breaks in one way fails them in others; they are
    left out unless `heads` asks for them, and the tests of the heads ask."""
    monkeypatch.setattr(check_published_site, "fetch", fetch)
    # These fixtures test specialized assurance; the complete walk has its own fixtures.
    monkeypatch.setattr(
        check_published_site, "deployed_registry_checks", lambda *_args, **_kwargs: []
    )
    monkeypatch.setattr(
        check_published_site, "head_checks", HEAD_CHECKS if heads else lambda *_: []
    )
    monkeypatch.setattr(
        check_published_site,
        "repository_tree",
        lambda commit: TREE if commit == COMMIT else None,
    )
    fixture_records(monkeypatch)
    return [
        line
        for passed, line in check_published_site.check(site, COMMIT, timeout=1, browser=browser)
        if not passed
    ]


def test_repository_links_are_read_from_markup_and_markdown_but_not_from_scripts() -> None:
    sha = "0123456789abcdef0123456789abcdef01234567"
    text = (
        REPOSITORY_LINKS.read_text(encoding="utf-8")
        .replace("{{REPO_URL}}", REPO_URL)
        .replace("{{SHA}}", sha)
    )
    assert repository_links(text) == {
        ("blob", sha, "packing/a.py"),
        ("tree", sha, "packing/atlas/known-best"),
        ("blob", "main", "README.md"),
    }


def test_pdf_pages_counts_page_objects_and_refuses_what_is_not_a_pdf() -> None:
    pdf = b"%PDF-1.7\n1 0 obj << /Type /Pages /Kids [2 0 R 3 0 R] >> endobj\n"
    pdf += b"2 0 obj << /Type /Page >> endobj\n3 0 obj << /Type/Page >> endobj\n%%EOF"
    assert pdf_pages(pdf) == 2
    assert pdf_pages(b"<html>not a pdf</html>") == 0


def test_the_served_files_are_the_markdown_edition_the_pdf_and_the_composite_assets() -> None:
    """The Markdown and the PDF are beside the page under `papers/`, by the paper's slug
    and as the renderer and the exporter name them; the atlas's files are at the root."""
    assert SERVED[0] == LOWER_BOUNDS_MARKDOWN == "papers/n11-lower-bounds-explainer.md"
    assert SERVED[1] == LOWER_BOUNDS_PDF == "papers/n11-lower-bounds-explainer.pdf"
    assert LOWER_BOUNDS_MARKDOWN.endswith(f"/{MARKDOWN_OUTPUT.name}")
    assert LOWER_BOUNDS_PDF.endswith(f"/{PDF_OUTPUT.name}")
    assert set(SERVED[2:]) == {
        *(asset.name for asset in COMPOSITE_ASSETS),
        *render_overview.POSTER_1024_FILES,
        *render_overview.ATLAS_DATA_FILES,
    }


def test_the_checked_pages_are_every_page_the_site_serves_but_the_workbench() -> None:
    """The overview's renderer is the list: a page added there is checked without an edit.

    The explainer is served under `papers/` by its slug, where the Papers card links it
    and where its own canonical URL says it is, so the three cannot disagree.
    """
    assert tuple(render_overview.PAGES) == SITE_PAGES
    assert SITE_PAGES.index("index.html") == 0
    assert f"https://squaremath.org/{EXPLAINER}" == PAGE_URL
    assert EXPLAINER == "papers/n11-lower-bounds-explainer.html"
    assert {*SITE_PAGES, EXPLAINER, "workbench/index.html"} <= set(render_overview.SITE_PAGES)
    assert {
        "index.html",
        "news.html",
        "atlas.html",
        "about.html",
        "results.html",
    } == LINK_CHECKED_PAGES
    assert render_overview.canonical_url("index.html") == check_published_site.SITE_URL
    assert (
        render_overview.canonical_url("tutorial.html") == "https://squaremath.org/tutorial.html"
    )
    # The papers page was added to the renderer alone, and is checked here for it.
    assert "papers.html" in SITE_PAGES
    assert render_overview.canonical_url("papers.html") == "https://squaremath.org/papers.html"


def test_live_source_check_accepts_the_receipt_written_by_the_pdf_exporter(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    page = tmp_path / "n11-lower-bounds-explainer.html"
    page.write_bytes(b"<html>the exact publication source</html>\n")
    output = page.with_suffix(".pdf")
    monkeypatch.setattr(pdf, "PAGE", page)
    monkeypatch.setattr(pdf, "OUTPUT", output)
    monkeypatch.setattr(pdf, "render_pdf_bytes", lambda: b"%PDF-1.7\n%%EOF\n")
    pdf.update()
    assert check_published_site.pdf_source_matches(output.read_bytes(), page.read_bytes())


def test_check_accepts_the_requested_build_and_rejects_a_stale_stamp(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    requested: list[str] = []
    assert failures(monkeypatch, fake_site(site_pages(), requested=requested)) == []
    assert "https://example.org/" in requested
    assert f"https://example.org/{EXPLAINER}" in requested
    assert "https://example.org/index.html" not in requested, "the overview is the root"

    stale = site_pages(**{EXPLAINER: explainer_page(stamp="v0.0.0")})
    (failure,) = failures(monkeypatch, fake_site(stale))
    assert failure == f"version {EXPLAINER_VERSION!r} is not on {EXPLAINER}"

    stale = site_pages(**{"index.html": page(render_overview.SITE_URL, stamp="v0.0.0-deadbe")})
    (failure,) = failures(monkeypatch, fake_site(stale))
    assert failure == f"version {PUBLICATION_EDITION!r} is not on index.html"

    # A paper carries its own version and not the site's edition (the owner,
    # 2026-10-01); a paper that prints the site's edition beside its own fails for that.
    site_edition = f"<p>({PUBLICATION_EDITION})</p>".encode()
    for name, paper in ((EXPLAINER, explainer_page()), (OPTIMALITY_PAPER, optimality_paper())):
        stamped = site_pages(**{name: paper + site_edition})
        (failure,) = failures(monkeypatch, fake_site(stamped))
        assert failure == (
            f"the site's edition {PUBLICATION_EDITION!r} is on {name}, which carries its "
            "own version"
        )
    unversioned = site_pages(
        **{
            OPTIMALITY_PAPER: optimality_paper().replace(
                OPTIMALITY_REVIEW_EDITION.encode(), b""
            )
        }
    )
    (failure,) = failures(monkeypatch, fake_site(unversioned))
    assert failure == f"version {OPTIMALITY_REVIEW_EDITION!r} is not on {OPTIMALITY_PAPER}"


def test_check_requires_active_learn_and_papers_on_the_explainer(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The paper must expose both its active category and submenu destination."""
    for marker in (LEARN_CURRENT, PAPERS_CURRENT):
        unmarked = marker.replace(' aria-current="true"', "")
        bare = site_pages(
            **{EXPLAINER: explainer_page().replace(marker.encode(), unmarked.encode())}
        )
        (failure,) = failures(monkeypatch, fake_site(bare))
        assert failure == (
            f"{EXPLAINER}: Learn/Papers is not current in the shared navigation, "
            "linked from a level below"
        )


def test_paper_navigation_checks_attributes_independent_of_order() -> None:
    reordered = PAPER_NAVIGATION.replace(
        'class="site-nav-fallback" data-page="learn" aria-current="true"',
        'aria-current="true" data-page="learn" class="site-nav-fallback"',
    ).replace(
        'data-page="papers" href="../papers.html" aria-current="true"',
        'aria-current="true" href="../papers.html" data-page="papers"',
    )
    assert check_published_site.paper_navigation_current(reordered)
    assert not check_published_site.paper_navigation_current(
        reordered.replace('href="../papers.html"', 'href="../learn.html"')
    )


def test_check_requires_each_page_to_name_its_own_canonical_url(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A page served under another's name, or the explainer still claiming the root.

    The explainer's canonical URL is how a search engine and a share card find it; one
    left at `/` after the move would point both at the overview.
    """
    swapped = site_pages(**{EXPLAINER: explainer_page(render_overview.SITE_URL)})
    (failure,) = failures(monkeypatch, fake_site(swapped))
    assert f"{EXPLAINER} names canonical URL" in failure

    for name in SITE_PAGES:
        wrong = site_pages(**{name: page(PAGE_URL)})
        found = failures(monkeypatch, fake_site(wrong))
        assert any(f"{name} names canonical URL" in line for line in found), name
        # Serving another page as Frontier also loses its canonical-record index.
        assert len(found) == (2 if name == "frontier.html" else 1), found

    missing = site_pages(**{"index.html": b"<p>(" + PUBLICATION_EDITION.encode() + b")</p>"})
    found = failures(monkeypatch, fake_site(missing))
    assert any("index.html names canonical URL None" in line for line in found), found


def test_check_requires_frontier_to_link_every_registered_case_record(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    complete = page(render_overview.canonical_url("frontier.html"))
    for n in (17, CASE_COUNT):
        lost = re.sub(
            rf'<tr id="n-{n}"[^>]*>.*?</tr>', "", complete.decode(), flags=re.DOTALL
        ).encode()
        found = failures(monkeypatch, fake_site(site_pages(**{"frontier.html": lost})))
        assert any(
            "frontier.html indexes 323 registered case records in order" in line
            for line in found
        )


def test_check_refuses_a_repository_link_pinned_to_a_commit(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A link to the commit a page was built from 404s once a squash merge leaves that
    commit on no branch, so every page, full hash or short, is held to `main`.

    Only the overview, the frontier atlas and the explainer have each link asked of
    GitHub as well.
    """
    for name in SITE_PAGES:
        for ref in (COMMIT, COMMIT[:8]):
            pinned = page(render_overview.canonical_url(name), ref=ref)
            found = failures(monkeypatch, fake_site(site_pages(**{name: pinned})))
            url = f"{REPO_URL}/blob/{ref}/README.md"
            assert found == [f"{name}: 1 repository links pinned to a commit: [{url!r}]"], (
                name,
                found,
            )

    requested: list[str] = []
    assert failures(monkeypatch, fake_site(site_pages(), requested=requested)) == []
    asked = {url.removeprefix(f"{REPO_URL}/blob/{DEFAULT_BRANCH}/") for url in requested}
    for name in SITE_PAGES:
        assert (f"packing/{name}.md" in asked) == (name in LINK_CHECKED_PAGES), name
    assert "README.md" in asked, "the explainer's links are still asked"


def test_check_requires_every_path_linked_on_main_to_be_in_the_commit(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A path on `main` that the deployed commit's tree lacks is a 404 from the start."""
    for name in SITE_PAGES:
        gone = page(render_overview.canonical_url(name), link="packing/gone.md")
        found = failures(monkeypatch, fake_site(site_pages(**{name: gone})))
        assert found == [
            f"{name}: linked on main but not in {COMMIT[:12]}: ['blob/packing/gone.md']"
        ], name


def test_check_requires_every_result_overview_the_results_table_names(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A row's popover fetches its result's overview from beside the page, so a deploy
    without one, or with another result's under its name, shows only as a popover that
    keeps its short detail. Each named overview is asked for, and its repository links
    are held to `main` and to the commit's tree as a page's are."""
    requested: list[str] = []
    assert failures(monkeypatch, fake_site(site_pages(), requested=requested)) == []
    for address in OVERVIEWS:
        assert f"https://example.org/{address}" in requested

    lost = site_naming((*OVERVIEWS, "result/t-003.html"))
    assert failures(monkeypatch, fake_site(lost)) == [
        "result overview result/t-003.html: HTTP 404, 9 bytes, but it is None"
    ]

    swapped = site_pages(**{"result/t-002.html": result_overview("t-001")})
    (failure,) = failures(monkeypatch, fake_site(swapped))
    assert failure.startswith("result overview result/t-002.html: HTTP 200, ")
    assert failure.endswith("but it is 'result/t-001.html'")

    assert failures(monkeypatch, fake_site(site_naming(()))) == [
        "results.html names 0 result overviews",
        f"result overview {OVERVIEWS[0]}: sampled for its record links and not served",
    ]

    # The second overview is not one the fixture samples for its record links, so each
    # of these is the one failure.
    pinned = site_pages(**{"result/t-002.html": result_overview("t-002", ref=COMMIT[:8])})
    url = f"{REPO_URL}/blob/{COMMIT[:8]}/README.md"
    assert failures(monkeypatch, fake_site(pinned)) == [
        f"the result overviews: 1 repository links pinned to a commit: [{url!r}]"
    ]

    gone = site_pages(**{"result/t-002.html": result_overview("t-002", link="packing/gone.md")})
    missing = f"linked on main but not in {COMMIT[:12]}: ['blob/packing/gone.md']"
    assert failures(monkeypatch, fake_site(gone)) == [f"the result overviews: {missing}"]


def test_absent_links_names_what_a_deploy_dropped_and_rows_are_read_one_by_one() -> None:
    packet = f"{REPO_URL}/blob/{DEFAULT_BRANCH}/packing/resources/web/a-packet/README.md"
    line = f"{RECORD}?plain=1#L12"
    rendered = f'<a href="{line}">register</a> <a href="{packet}">packet</a>'
    assert absent_links(rendered, rendered) == []
    assert absent_links(rendered, f'<a href="{RECORD}">register</a>') == [
        "blob/packing/resources/web/a-packet/README.md"
    ]
    # The path is what is asked for, not the anchor into it or the link's words.
    assert (
        absent_links(f"{line}\n{packet}", f'<a href="{RECORD}">r</a><a href="{packet}">p</a>')
        == []
    )
    # A commit-pinned link to the same file is not the link on `main`.
    pinned = packet.replace(f"/{DEFAULT_BRANCH}/", f"/{COMMIT}/")
    assert absent_links(packet, f'<a href="{pinned}">packet</a>') == [
        "blob/packing/resources/web/a-packet/README.md"
    ]

    table = (
        "<table><thead><tr><th>ID</th></tr></thead><tbody>"
        + result_row("t-001", here=True, records=False).replace(
            '<div class="site-records"></div>', ""
        )
        + result_row("t-002", here=True)
        + "</tbody></table>"
        + '<div class="site-popover site-row-pop" id="pop-case-18" popover>'
        + '<div class="site-records">not a result</div></div>'
    )
    # A popover without its line is not given the next one's, and only result rows'
    # popovers are read.
    assert row_records(table) == {"t-002": f'<a href="{RECORD}">register</a>'}
    assert row_records(result_row("t-007", here=False)) == {
        "t-007": f'<a href="{RECORD}">register</a>'
    }
    # Even a malformed outer popover cannot borrow a nested neighbor's records.
    nested = (
        '<div class="site-popover site-row-pop" id="pop-result-t-001">'
        + result_row("t-002", here=True)
        + "</div>"
    )
    assert row_records(nested) == {"t-002": f'<a href="{RECORD}">register</a>'}


@pytest.mark.parametrize("body_fallback", [False, True], ids=["single-action", "body-link"])
def test_check_accepts_the_deployed_lazy_record_links_without_refetching(
    monkeypatch: pytest.MonkeyPatch, *, body_fallback: bool
) -> None:
    requested: list[str] = []
    assert (
        failures(
            monkeypatch,
            fake_site(lazy_site_pages(body_fallback=body_fallback), requested=requested),
        )
        == []
    )
    for address in OVERVIEWS:
        assert requested.count(f"https://example.org/{address}") == 1
    requested.clear()

    def registry_prefetch(
        site: str,
        read: Fetch,
        *,
        timeout: float,
        rows: Sequence[site_urls.SiteURL],
        results: list[tuple[bool, str]],
    ) -> list[tuple[bool, str]]:
        """The seam's shape: a walk appends its verdicts to `results`. This one has none."""
        assert rows
        for address in OVERVIEWS:
            read(f"{site.rstrip('/')}/{address}", timeout=timeout)
        return results

    monkeypatch.setattr(check_published_site, "deployed_registry_checks", registry_prefetch)
    assert all(
        passed
        for passed, _ in check_published_site.check(
            "https://example.org", COMMIT, timeout=1, browser=False
        )
    )
    for address in OVERVIEWS:
        assert requested.count(f"https://example.org/{address}") == 1


def test_check_shares_fragment_requests_but_keeps_queries_methods_and_failures(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    website = fake_site(site_pages())
    assert failures(monkeypatch, website) == []
    requested: list[tuple[str, bool]] = []
    resource = f"{REPO_URL}/blob/main/README.md"

    def fetch(
        url: str,
        *,
        head: bool = False,
        timeout: float = 30.0,
        on_retry: Callable[[int, float], object] | None = None,
    ) -> tuple[int, bytes]:
        requested.append((url, head))
        if "?missing" in url:
            return 503, b""
        return website(url, head=head, timeout=timeout, on_retry=on_retry)

    def registry_prefetch(
        _site: str, read: Fetch, *, results: list[tuple[bool, str]], **_kwargs: object
    ) -> list[tuple[bool, str]]:
        read(resource + "#L1", timeout=1)
        read(resource + "#L2", head=True, timeout=1)
        read(resource + "?raw=1#L1", head=True, timeout=1)
        read(resource + "?raw=1#L2", timeout=1)
        read(resource + "?raw=2#L1", timeout=1)
        for url in (resource + "?missing#L1", resource + "?missing#L2"):
            assert read(url, head=True, timeout=1) == (503, b"")
        return results  # A walk's verdicts go into `results`; this one contributes none.

    monkeypatch.setattr(check_published_site, "fetch", fetch)
    monkeypatch.setattr(check_published_site, "deployed_registry_checks", registry_prefetch)
    checked = check_published_site.check(
        "https://example.org", COMMIT, timeout=1, browser=False
    )
    assert all(passed for passed, _ in checked)
    assert [(url, head) for url, head in requested if url.startswith(resource)] == [
        (resource, False),
        (resource + "?raw=1", True),
        (resource + "?raw=1", False),
        (resource + "?raw=2", False),
        (resource + "?missing", True),
    ]
    pages = site_pages()
    pages[EXPLAINER] += (
        f'<a href="{resource}#L1">one</a><a href="{resource}#L2">two</a>'.encode()
    )
    urls: list[str] = []
    assert failures(
        monkeypatch,
        fake_site(pages, requested=urls, lost=(f"blob/{DEFAULT_BRANCH}/README.md",)),
    ) == [
        f"link HTTP 404: {resource}",
        f"link HTTP 404: {resource}#L1",
        f"link HTTP 404: {resource}#L2",
    ]
    assert urls.count(resource) == 1


def test_live_progress_reports_phases_requests_and_retries_without_changing_verdicts(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    real_fetch = check_published_site.fetch
    website = fake_site(site_pages())
    assert failures(monkeypatch, website) == []
    monkeypatch.setattr(check_published_site, "forwarders_followed", lambda *_args, **_kw: [])
    monkeypatch.setattr(
        check_published_site,
        "workbench_startup",
        lambda *_args, **_kw: (True, "browser started"),
    )
    expected = check_published_site.check("https://example.org", COMMIT, timeout=1)
    events: list[str] = []
    requests: list[tuple[str, bool]] = []
    clock = [0.0]
    resource = f"{REPO_URL}/blob/main/README.md"

    def fetch_once(url: str, *, head: bool = False, timeout: float = 30.0) -> tuple[int, bytes]:
        assert events, "progress must precede network work"
        assert "start" in events[0]
        requests.append((url, head))
        clock[0] += 0.25
        if url == resource and requests.count((url, head)) == 1:
            clock[0] += 5
            return 503, b""
        return website(url, head=head, timeout=timeout)

    def advance(delay: float) -> None:
        clock[0] += delay

    def fetch(
        url: str,
        *,
        head: bool = False,
        timeout: float = 30.0,
        on_retry: Callable[[int, float], object] | None = None,
    ) -> tuple[int, bytes]:
        return real_fetch(url, head=head, timeout=timeout, sleep=advance, on_retry=on_retry)

    monkeypatch.setattr(check_published_site, "fetch", fetch)
    monkeypatch.setattr(check_published_site, "fetch_once", fetch_once)
    monkeypatch.setattr(check_published_site.time, "monotonic", lambda: clock[0])
    actual = check_published_site.check(
        "https://example.org", COMMIT, timeout=1, progress=events.append
    )
    assert actual == expected
    assert any("repository links: retry HEAD" in line and "HTTP 503" in line for line in events)
    assert any("registry: start" in line for line in events)
    assert any("content: complete" in line for line in events)
    assert any("publication files: start" in line for line in events)
    assert any("browser forwarders: start" in line for line in events)
    assert any("browser workbench: complete" in line for line in events)
    assert any(f"HEAD {resource}: HTTP 200 in 7.50s" in line for line in events)
    assert "complete" in events[-1]
    assert f"unique_requests={len(set(requests))}" in events[-1]
    assert "retries=1" in events[-1]
    assert f"audit +{clock[0]:.2f}s" in events[-1]


def test_live_cli_keeps_progress_separate_and_preserves_failure_exit_status(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def check(
        _site: str,
        _commit: str,
        *,
        progress: Callable[[str], object],
        results: list[tuple[bool, str]],
        **_kwargs: object,
    ) -> list[tuple[bool, str]]:
        progress("audit registry: start")
        assert capsys.readouterr().err == "audit registry: start\n"
        results.append((False, "link HTTP 503: https://example.org/missing"))
        return results

    monkeypatch.setattr(check_published_site, "check", check)
    assert check_published_site.main(["--commit", COMMIT, "--no-browser"]) == 1
    assert capsys.readouterr().out == (
        "FAIL link HTTP 503: https://example.org/missing\n0 of 1 checks passed\n"
    )


def test_check_always_offers_fetch_its_retry_callback(monkeypatch: pytest.MonkeyPatch) -> None:
    """A retry is counted whether or not progress is reported (#496 E2): the callback is
    the check's, not a feature of progress, so no test double shapes the production
    call. With progress, the retry the transport reports is the one line it prints."""
    website = fake_site(site_pages())
    assert failures(monkeypatch, website) == []
    offered: list[object] = []

    def fetch(
        url: str,
        *,
        head: bool = False,
        timeout: float = 30.0,
        on_retry: Callable[[int, float], object] | None = None,
    ) -> tuple[int, bytes]:
        offered.append(on_retry)
        assert on_retry is not None
        if url == "https://example.org/":
            on_retry(503, 2.0)
        return website(url, head=head, timeout=timeout)

    monkeypatch.setattr(check_published_site, "fetch", fetch)
    silent = check_published_site.check("https://example.org", COMMIT, timeout=1, browser=False)
    assert offered
    assert all(callable(callback) for callback in offered)
    events: list[str] = []
    reported = check_published_site.check(
        "https://example.org", COMMIT, timeout=1, browser=False, progress=events.append
    )
    assert reported == silent
    retry = "retry GET https://example.org/: HTTP 503, waiting 2s"
    assert any(retry in line for line in events)
    assert events[-1].endswith("total_retries=1")


def verdict_lines(results: Sequence[tuple[bool, str]]) -> list[str]:
    """The verdicts as `main` prints them, then its summary."""
    failed = sum(not passed for passed, _ in results)
    return [f"{'ok  ' if passed else 'FAIL'} {line}" for passed, line in results] + [
        f"{len(results) - failed} of {len(results)} checks passed"
    ]


def live_main(
    monkeypatch: pytest.MonkeyPatch, *, browser: bool = False
) -> tuple[list[str], list[str]]:
    """A live `main` against the fixture site on a clock that moves a minute a request
    and a minute for the forwarders' visit: the requests it makes, by URL, and the names
    of the browser phases it opens, each as a list the test clears between runs."""
    requested: list[str] = []
    opened: list[str] = []
    clock = [0.0]

    def forwarders_followed(*_args: object, **_kwargs: object) -> list[tuple[bool, str]]:
        opened.append("forwarders")
        clock[0] += 60.0
        return []

    def workbench_startup(*_args: object, **_kwargs: object) -> tuple[bool, str]:
        opened.append("workbench")
        return True, "browser started"

    monkeypatch.setattr(check_published_site, "forwarders_followed", forwarders_followed)
    monkeypatch.setattr(check_published_site, "workbench_startup", workbench_startup)
    monkeypatch.setattr(check_published_site.time, "monotonic", lambda: clock[0])
    website = fake_site(site_pages())
    assert failures(monkeypatch, website, browser=browser) == []
    opened.clear()

    def fetch(
        url: str,
        *,
        head: bool = False,
        timeout: float = 30.0,
        on_retry: Callable[[int, float], object] | None = None,
    ) -> tuple[int, bytes]:
        requested.append(url)
        clock[0] += 60.0
        return website(url, head=head, timeout=timeout, on_retry=on_retry)

    monkeypatch.setattr(check_published_site, "fetch", fetch)
    return requested, opened


LIVE_ARGS = ("--site", "https://example.org", "--commit", COMMIT, "--timeout", "1")


def test_the_live_cli_prints_the_same_verdicts_with_no_deadline(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Without a deadline the output is what `check` returns, line for line, and the
    exit status is the verdicts': the deadline is an option, not a change (#496 F1)."""
    requested, opened = live_main(monkeypatch)
    expected = check_published_site.check(
        "https://example.org", COMMIT, timeout=1, browser=False
    )
    requested.clear()
    capsys.readouterr()
    assert check_published_site.main([*LIVE_ARGS, "--no-browser"]) == 0
    assert capsys.readouterr().out == "".join(f"{line}\n" for line in verdict_lines(expected))
    assert len(requested) > 1
    assert opened == []


def test_a_deadline_prints_the_verdicts_reached_and_fails_the_audit(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A run the job's ceiling would kill prints nothing, so the audit stops itself first
    (#496 F1, E5): every verdict reached, in order, then one failure naming the phase
    the deadline passed in and how many checks were made, then the summary. No request
    is made past the deadline; the minute a request takes here is the clock's."""
    requested, _ = live_main(monkeypatch)
    expected = verdict_lines(
        check_published_site.check("https://example.org", COMMIT, timeout=1, browser=False)
    )[:-1]
    requested.clear()
    capsys.readouterr()
    arguments = [*LIVE_ARGS, "--no-browser", "--deadline-minutes", "3"]
    assert check_published_site.main(arguments) == 1
    printed = capsys.readouterr().out.splitlines()
    verdicts, deadline, summary = printed[:-2], printed[-2], printed[-1]
    assert 0 < len(verdicts) < len(expected)
    assert verdicts == expected[: len(verdicts)]
    assert deadline == (
        f'FAIL audit deadline of 3 min exceeded during phase "content" after '
        f"{len(verdicts)} checks; remaining checks not run"
    )
    assert summary == f"{len(verdicts)} of {len(verdicts) + 1} checks passed"
    assert len(requested) == 3


def test_a_deadline_in_the_registry_walk_keeps_the_verdicts_it_reached() -> None:
    """The registry walk is the audit's first phase and fetches every registered page,
    so it appends to the caller's list as it goes: a deadline that passes during it
    leaves the registry checks and every page verdict already reached for `main` to
    print (#496 F1)."""
    walked: list[str] = []

    def read(url: str, **_kwargs: object) -> tuple[int, bytes]:
        if len(walked) == 2:
            raise check_published_site._DeadlineError("registry", 60.0)  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
        walked.append(url)
        return 200, b"<!doctype html><title>page</title>"

    rows = site_urls.load_registry()
    registry = site_urls.validate_registry(rows)
    results: list[tuple[bool, str]] = []
    with pytest.raises(check_published_site._DeadlineError):  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
        check_published_site.deployed_registry_checks(
            "https://example.org", read, timeout=1, rows=rows, results=results
        )
    assert results[: len(registry)] == registry
    first = walked[0].removeprefix("https://example.org/")
    assert any(line.startswith(f"registered {first}: HTTP 200") for _, line in results)


def test_a_deadline_is_read_at_each_phase_boundary_before_a_browser_opens(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """The browser phases keep their own timeouts, so the boundary before each is what
    bounds them: a deadline that passes during the last request before the forwarders
    are visited stops the audit there, and no browser is opened; one that passes while
    they are visited stops it before the workbench is started."""
    requested, opened = live_main(monkeypatch, browser=True)
    events: list[str] = []
    expected = verdict_lines(
        check_published_site.check(
            "https://example.org", COMMIT, timeout=1, browser=True, progress=events.append
        )
    )[:-1]
    assert opened == ["forwarders", "workbench"]
    # Each phase starts at a whole minute of the clock, one a request: the deadline that
    # lands there, in minutes, and the requests made by then.
    started = re.compile(r"audit \+(\d+)\.00s (.+): start; total_unique_requests=(\d+) .*")
    starts = {
        found[2]: (int(found[1]) // 60, int(found[3]))
        for line in events
        if (found := started.fullmatch(line))
    }
    before_forwarders, requests_before = starts["browser forwarders"]
    before_workbench, _ = starts["workbench"]
    assert before_forwarders == requests_before
    assert before_workbench == before_forwarders + 1
    assert requests_before < len(requested)

    for minutes, phase, visited in (
        (before_forwarders, "publication files", []),
        (before_workbench, "browser forwarders", ["forwarders"]),
    ):
        requested.clear()
        opened.clear()
        capsys.readouterr()
        assert check_published_site.main([*LIVE_ARGS, "--deadline-minutes", str(minutes)]) == 1
        printed = capsys.readouterr().out.splitlines()
        verdicts, deadline = printed[:-2], printed[-2]
        assert verdicts == expected[: len(verdicts)]
        assert deadline == (
            f'FAIL audit deadline of {minutes} min exceeded during phase "{phase}" after '
            f"{len(verdicts)} checks; remaining checks not run"
        )
        assert len(requested) == before_forwarders
        assert opened == visited


class FakePage:
    """A page of `FakeContext`: `goto` takes a minute of the clock and commits the start
    address, `wait_for_url` commits the arrival, so every visit arrives. Closing it alone
    fails: a page closed at its arrival's commit is still loading, and Chromium can
    acknowledge that close and never carry it out, so a visit closes its context."""

    def __init__(self, clock: list[float]) -> None:
        self.clock = clock
        self.url = ""

    def goto(self, url: str, *, wait_until: str, timeout: float) -> None:
        assert wait_until == "commit"
        assert timeout > 0
        self.clock[0] += 60.0
        self.url = url

    def wait_for_url(self, url: str, *, wait_until: str, timeout: float) -> None:
        assert wait_until == "commit"
        assert timeout > 0
        self.url = url

    def close(self) -> NoReturn:
        pytest.fail("a forwarder visit closed its page rather than its context")


class FakeContext:
    """One visit's context of `FakeBrowser`: the page it opened and whether it was
    closed."""

    def __init__(self, clock: list[float]) -> None:
        self.clock = clock
        self.pages: list[FakePage] = []
        self.closed = False

    def new_page(self) -> FakePage:
        assert not self.closed
        assert not self.pages, "a visit opens one page in its context"
        self.pages.append(FakePage(self.clock))
        return self.pages[-1]

    def close(self) -> None:
        self.closed = True


class FakeBrowser:
    """The contexts it opened, a visit each on the shared clock, and whether it was
    closed."""

    def __init__(self, clock: list[float]) -> None:
        self.clock = clock
        self.contexts: list[FakeContext] = []
        self.closed = False

    def new_context(self) -> FakeContext:
        assert not self.closed
        self.contexts.append(FakeContext(self.clock))
        return self.contexts[-1]

    def close(self) -> None:
        self.closed = True


REFUSED = "Target page, context or browser has been closed"


class RefusingContext(FakeContext):
    """A context of `RefusingBrowser`, in which Playwright cannot open a page."""

    def new_page(self) -> NoReturn:
        assert not self.closed
        raise PlaywrightError(REFUSED)


class RefusingBrowser(FakeBrowser):
    """A `FakeBrowser` whose every context refuses its page."""

    def new_context(self) -> FakeContext:
        assert not self.closed
        self.contexts.append(RefusingContext(self.clock))
        return self.contexts[-1]


def test_a_deadline_between_forwarder_visits_stops_before_the_next_and_keeps_the_arrivals() -> (
    None
):
    """Each visit waits up to twice the timeout, so the boundary before the phase alone
    does not bound it (#507 A1): `before_visit` is read before every visit, what it
    raises leaves the arrivals already reached in the caller's list, and no page is
    opened past it. With nothing to read, every moved page is visited and arrives, each in
    a context of its own that `prepare` is given before the page opens and that is closed
    after the visit."""
    site = "https://example.org/"
    clock = [0.0]
    browser = FakeBrowser(clock)
    prepared: list[FakeContext] = []

    def prepare(context: BrowserContext) -> None:
        fake = cast(FakeContext, context)
        assert not fake.pages
        prepared.append(fake)

    arrivals = check_published_site.forwarder_arrivals(
        cast(Browser, browser), site, timeout=1, prepare=prepare
    )
    assert [passed for passed, _ in arrivals] == [True] * len(render_overview.MOVED_PAGES)
    assert len(browser.contexts) == len(render_overview.MOVED_PAGES) > 3
    assert prepared == browser.contexts
    assert all(context.closed and len(context.pages) == 1 for context in browser.contexts)

    stopped = FakeBrowser(clock)
    results: list[tuple[bool, str]] = []

    def before_visit() -> None:
        if len(stopped.contexts) == 3:
            raise check_published_site._DeadlineError("browser forwarders", 180.0)  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]

    with pytest.raises(check_published_site._DeadlineError):  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
        check_published_site.forwarder_arrivals(
            cast(Browser, stopped), site, timeout=1, before_visit=before_visit, results=results
        )
    assert results == arrivals[:3]
    assert len(stopped.contexts) == 3
    assert all(context.closed for context in stopped.contexts)


@pytest.mark.parametrize("raises", ["new_page", "prepare"])
def test_a_forwarder_visit_that_never_opens_its_page_still_closes_its_context(
    raises: str,
) -> None:
    """A visit's context is closed however the visit ends, not only after an arrival
    (#693 A1): when `prepare` or the page's opening raises, `forwarder_arrivals` lets the
    error through with no verdict for the visit, and the context it opened is closed."""
    browser = RefusingBrowser([0.0]) if raises == "new_page" else FakeBrowser([0.0])

    def prepare(_context: BrowserContext) -> None:
        if raises == "prepare":
            raise PlaywrightError(REFUSED)

    results: list[tuple[bool, str]] = []
    with pytest.raises(PlaywrightError, match=REFUSED):
        check_published_site.forwarder_arrivals(
            cast(Browser, browser),
            "https://example.org/",
            timeout=1,
            prepare=prepare,
            results=results,
        )
    assert results == []
    (context,) = browser.contexts
    assert context.closed
    assert context.pages == []
    assert not browser.closed


def test_a_refused_forwarder_page_is_a_failed_verdict_with_its_context_and_browser_closed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Through `forwarders_followed`, a page the browser refuses to open is the browser's
    own error, so it is the phase's one failed verdict, and both the visit's context and
    the browser are closed before it is reported (#693 A1)."""
    launched: list[FakeBrowser] = []

    class Chromium:
        def launch(self, **_options: object) -> FakeBrowser:
            launched.append(RefusingBrowser([0.0]))
            return launched[-1]

    @contextmanager
    def driver() -> Iterator[SimpleNamespace]:
        yield SimpleNamespace(chromium=Chromium())

    monkeypatch.setattr(check_published_site, "sync_playwright", driver)
    assert check_published_site.forwarders_followed("https://example.org/", timeout=1) == [
        (False, f"the forwarders could not be visited: {REFUSED}")
    ]
    (browser,) = launched
    (context,) = browser.contexts
    assert context.closed
    assert browser.closed


def test_a_deadline_during_the_forwarder_visits_prints_the_arrivals_and_closes_the_browser(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Through `main`, on a clock that moves a minute a request and a minute a visit: a
    deadline that passes while the forwarders are visited stops the audit before the
    next visit, prints every arrival reached and then the line naming the phase, closes
    the browser, and starts no workbench. `_DeadlineError` is not a browser error, so
    `forwarders_followed` lets it through rather than reporting a failed visit."""
    clock = [0.0]
    launched: list[FakeBrowser] = []
    opened: list[str] = []

    class Chromium:
        def launch(self, **_options: object) -> FakeBrowser:
            launched.append(FakeBrowser(clock))
            return launched[-1]

    @contextmanager
    def driver() -> Iterator[SimpleNamespace]:
        yield SimpleNamespace(chromium=Chromium())

    def workbench_startup(*_args: object, **_kwargs: object) -> tuple[bool, str]:
        opened.append("workbench")
        return True, "browser started"

    monkeypatch.setattr(check_published_site, "sync_playwright", driver)
    monkeypatch.setattr(check_published_site, "workbench_startup", workbench_startup)
    monkeypatch.setattr(check_published_site.time, "monotonic", lambda: clock[0])
    website = fake_site(site_pages())
    assert failures(monkeypatch, website, browser=True) == []

    def fetch(
        url: str,
        *,
        head: bool = False,
        timeout: float = 30.0,
        on_retry: Callable[[int, float], object] | None = None,
    ) -> tuple[int, bytes]:
        clock[0] += 60.0
        return website(url, head=head, timeout=timeout, on_retry=on_retry)

    monkeypatch.setattr(check_published_site, "fetch", fetch)
    launched.clear()
    opened.clear()
    events: list[str] = []
    expected = verdict_lines(
        check_published_site.check(
            "https://example.org", COMMIT, timeout=1, browser=True, progress=events.append
        )
    )[:-1]
    # With no deadline every moved page is visited, in a browser that is then closed.
    (whole,) = launched
    assert len(whole.contexts) == len(render_overview.MOVED_PAGES) > 3
    assert all(context.closed for context in whole.contexts)
    assert whole.closed
    assert opened == ["workbench"]
    started = re.compile(r"audit \+(\d+)\.00s browser forwarders: start; .*")
    (before_forwarders,) = [
        int(found[1]) // 60 for line in events if (found := started.fullmatch(line))
    ]

    launched.clear()
    opened.clear()
    capsys.readouterr()
    minutes = before_forwarders + 3
    assert check_published_site.main([*LIVE_ARGS, "--deadline-minutes", str(minutes)]) == 1
    printed = capsys.readouterr().out.splitlines()
    verdicts, deadline = printed[:-2], printed[-2]
    assert verdicts == expected[: len(verdicts)]
    arrived = "ok   visiting https://example.org/"
    assert [line.startswith(arrived) for line in verdicts[-4:]] == [False, True, True, True]
    assert deadline == (
        f'FAIL audit deadline of {minutes} min exceeded during phase "browser forwarders" '
        f"after {len(verdicts)} checks; remaining checks not run"
    )
    (stopped,) = launched
    assert len(stopped.contexts) == 3
    assert all(context.closed for context in stopped.contexts)
    assert stopped.closed
    assert opened == []


def test_an_interrupted_audit_prints_the_verdicts_reached(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A reader who stops the audit still sees what it had checked, and the run fails."""

    def check(
        _site: str, _commit: str, *, results: list[tuple[bool, str]], **_kwargs: object
    ) -> list[tuple[bool, str]]:
        results.append((True, "page https://example.org/: HTTP 200, 5 bytes"))
        results.append((False, "link HTTP 503: https://example.org/missing"))
        raise KeyboardInterrupt

    monkeypatch.setattr(check_published_site, "check", check)
    assert check_published_site.main(["--commit", COMMIT, "--no-browser"]) == 1
    assert capsys.readouterr().out == (
        "ok   page https://example.org/: HTTP 200, 5 bytes\n"
        "FAIL link HTTP 503: https://example.org/missing\n"
        "FAIL audit interrupted after 2 checks; remaining checks not run\n"
        "1 of 3 checks passed\n"
    )


def test_a_deadline_bounds_the_live_audit_only(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    monkeypatch.setattr(check_published_site, "check", lambda *_args, **_kwargs: [])
    for arguments in (
        ["--local", str(tmp_path), "--deadline-minutes", "5"],
        ["--commit", COMMIT, "--deadline-minutes", "0"],
        ["--commit", COMMIT, "--deadline-minutes", "-1"],
    ):
        with pytest.raises(SystemExit, match="2"):
            check_published_site.main(arguments)
        assert "--deadline-minutes" in capsys.readouterr().err


@pytest.mark.parametrize(
    "separator",
    ["\n", "\r", "\v", "\u2028", "\u2029"],
    ids=["LF", "CR", "vertical-tab", "line-separator", "paragraph-separator"],
)
def test_record_markup_counts_only_literal_lf_as_a_source_line(
    monkeypatch: pytest.MonkeyPatch, separator: str
) -> None:
    content = f'<a href="{RECORD}">Register</a>'
    article = (
        '<article class="site-result" data-result-overview="t-001">' + content + "</article>"
    )
    served = "<p>Before" + separator + "ordinary text " * 20 + "</p>\n" + article
    compared: list[str] = []

    def compare_exact_article(rendered: str, published: str) -> list[str]:
        compared.append(published)
        return absent_links(rendered, published)

    monkeypatch.setattr(check_published_site, "absent_links", compare_exact_article)
    expected = RecordLinks(rows={"t-001": RECORD}, overviews={})
    checks = record_link_checks(
        expected,
        {"index.html": lazy_result_row("t-001", here=False)},
        {OVERVIEWS[0]: served},
    )
    assert compared == [content]
    assert all(passed for passed, _ in checks), checks


@pytest.fixture
def filtered_record_tables() -> tuple[
    RecordLinks, dict[str, str], dict[str, str], tuple[str, ...]
]:
    """Register-backed lightweight tables: the renderer's recent homepage selection
    and its complete results page, with every result article's actual record links."""
    overview = overview_data.load()
    reference = overview_sections.reference_date(overview)
    home_rows = tuple(
        result.id.lower()
        for result in overview_sections.recent_results(overview)
        if overview_sections.shown_by_default(
            result, overview_sections.RECENT_DEFAULTS, reference
        )
    )[: overview_sections.RECENT_LIMIT]
    expected = rendered_record_links()
    assert 0 < len(home_rows) < len(expected.rows)
    pages = {
        name: "<table><tbody>"
        + "".join(
            lazy_result_row(row, here=name == render_overview.RESULTS_PAGE)
            for row in (home_rows if name == "index.html" else expected.rows)
        )
        + "</tbody></table>"
        for name in RECORD_LINK_PAGES
    }
    overviews = {
        result_fragment(row): (
            f'<article class="site-result" data-result-overview="{row}">'
            + "".join(f'<a href="{record}">Record</a>' for record in records.splitlines())
            + "</article>"
        )
        for row, records in expected.rows.items()
    }
    overviews.update(expected.overviews)
    return expected, pages, overviews, home_rows


def test_record_links_accept_the_filtered_homepage_and_complete_results_table(
    filtered_record_tables: tuple[RecordLinks, dict[str, str], dict[str, str], tuple[str, ...]],
) -> None:
    expected, pages, overviews, home_rows = filtered_record_tables
    checks = record_link_checks(expected, pages, overviews)
    assert all(passed for passed, _ in checks), checks
    assert checks[0][1].startswith(f"index.html: each of {len(home_rows)} result rows")
    assert checks[1][1].startswith(
        f"{render_overview.RESULTS_PAGE}: each of {len(expected.rows)} result rows"
    )


@pytest.mark.parametrize("name", RECORD_LINK_PAGES)
def test_record_links_reject_a_deleted_required_row_on_each_table(
    filtered_record_tables: tuple[RecordLinks, dict[str, str], dict[str, str], tuple[str, ...]],
    name: str,
) -> None:
    expected, pages, overviews, home_rows = filtered_record_tables
    # Complete-table coverage includes a result the homepage intentionally omits.
    row = (
        home_rows[0]
        if name == "index.html"
        else next(row for row in expected.rows if row not in home_rows)
    )
    required = len(home_rows) if name == "index.html" else len(expected.rows)
    full = lazy_result_row(row, here=name == render_overview.RESULTS_PAGE)
    assert pages[name].count(full) == 1
    pages[name] = pages[name].replace(full, "")
    failed = [
        line for passed, line in record_link_checks(expected, pages, overviews) if not passed
    ]
    assert len(failed) == 1, failed
    assert failed[0].startswith(f"{name}: 1 of {required} result rows"), failed
    assert f"{row}: requires one row and its own popover" in failed[0]


@pytest.mark.parametrize("name", RECORD_LINK_PAGES)
@pytest.mark.parametrize(
    "shadow",
    [
        '<div id="pop-result-t-001">Unrelated element</div>',
        '<div id="pop-result-t-001">Unclosed unrelated element',
        '<input id="pop-result-t-001">',
    ],
    ids=["completed", "unclosed", "void"],
)
def test_check_rejects_global_popover_id_shadows(
    monkeypatch: pytest.MonkeyPatch, name: str, shadow: str
) -> None:
    pages = lazy_site_pages()
    pages[name] = shadow.encode() + pages[name]
    failed = failures(monkeypatch, fake_site(pages))
    assert len(failed) == 1
    assert failed[0].startswith(f"{name}: 1 of 2 result rows lack record links")
    assert "t-001" in failed[0]
    assert "invalid bindings" in failed[0]


@pytest.mark.parametrize("name", RECORD_LINK_PAGES)
@pytest.mark.parametrize(
    "mutation",
    [
        "missing row",
        "missing popover",
        "wrong binding",
        "missing binding",
        "wrong source",
        "missing source",
        "external source",
        "traversal source",
        "root source",
        "duplicate source",
        "wrong row link",
        "missing row link",
        "wrong fallback",
        "wrong action",
        "missing action",
        "duplicate row",
        "duplicate source attribute",
    ],
)
def test_check_rejects_lazy_row_binding_mutants(
    monkeypatch: pytest.MonkeyPatch, name: str, mutation: str
) -> None:
    pages = lazy_site_pages()
    full = lazy_result_row("t-002", here=name == render_overview.RESULTS_PAGE)
    row, popover = full.split("</tr>", 1)
    row += "</tr>"
    source = 'data-row-pop-src="result/t-002.html"'
    row_link = '<a class="site-row-open" href="result/t-002.html">t-002</a>'
    fallback = '<p><a href="result/t-002.html">Read the complete result record</a></p>'
    action = (
        '<p class="site-popover-actions"><a class="site-popover-action" '
        'href="result/t-002.html">Open Result Record</a></p>'
    )
    mutations = {
        "missing row": popover,
        "missing popover": row,
        "wrong binding": full.replace(
            'data-row-popover="pop-result-t-002"', 'data-row-popover="pop-result-t-001"'
        ),
        "missing binding": full.replace('data-row-popover="pop-result-t-002"', ""),
        "wrong source": full.replace(source, 'data-row-pop-src="result/t-001.html"'),
        "missing source": full.replace(source, ""),
        "external source": full.replace(
            source, 'data-row-pop-src="https://other.example/result/t-002.html"'
        ),
        "traversal source": full.replace(
            source, 'data-row-pop-src="result/../result/t-002.html"'
        ),
        "root source": full.replace(source, 'data-row-pop-src="/result/t-002.html"'),
        "duplicate source": full.replace(
            source, source + '></div><div class="site-row-pop-body" ' + source
        ),
        "wrong row link": full.replace(row_link, row_link.replace("t-002.html", "t-001.html")),
        "missing row link": full.replace(row_link, "t-002"),
        "wrong fallback": full.replace(fallback, fallback.replace("t-002.html", "t-001.html")),
        "wrong action": full.replace(action, action.replace("t-002.html", "t-001.html")),
        "missing action": full.replace(action, ""),
        "duplicate row": full + full,
        "duplicate source attribute": full.replace(
            source, 'data-row-pop-src="result/t-001.html" ' + source
        ),
    }
    pages[name] = pages[name].replace(full.encode(), mutations[mutation].encode())
    requested: list[str] = []
    failed = failures(monkeypatch, fake_site(pages, requested=requested))
    row_failures = [line for line in failed if line.startswith(f"{name}: 1 of 2 result rows")]
    assert len(row_failures) == 1, (mutation, failed)
    assert "t-002" in row_failures[0]
    assert "invalid bindings" in row_failures[0]
    assert all(url.startswith(("https://example.org/", REPO_URL)) for url in requested)
    assert not any("../" in url for url in requested)


@pytest.mark.parametrize("name", RECORD_LINK_PAGES)
@pytest.mark.parametrize("mutation", ["missing", "wrong target", "inside replaced body"])
def test_single_fallback_rows_require_their_own_persistent_canonical_action(
    monkeypatch: pytest.MonkeyPatch, name: str, mutation: str
) -> None:
    pages = lazy_site_pages(body_fallback=False)
    full = lazy_result_row(
        "t-002", here=name == render_overview.RESULTS_PAGE, body_fallback=False
    )
    action = (
        '<p class="site-popover-actions"><a class="site-popover-action" '
        'href="result/t-002.html">Open Result Record</a></p>'
    )
    if mutation == "missing":
        changed = full.replace(action, "")
    elif mutation == "wrong target":
        changed = full.replace(action, action.replace("t-002.html", "t-001.html"))
    else:
        changed = full.replace(action, "").replace(
            'data-row-pop-src="result/t-002.html"></div>',
            f'data-row-pop-src="result/t-002.html">{action}</div>',
        )
    assert changed != full
    pages[name] = pages[name].replace(full.encode(), changed.encode())
    failed = failures(monkeypatch, fake_site(pages))
    assert len(failed) == 1, failed
    assert failed[0].startswith(f"{name}: 1 of 2 result rows lack record links")
    assert "t-002" in failed[0]
    assert "invalid bindings" in failed[0]


@pytest.mark.parametrize("mutation", ["missing", "non-200", "wrong result", "dropped record"])
def test_check_requires_each_lazy_rows_served_record_page(
    monkeypatch: pytest.MonkeyPatch, mutation: str
) -> None:
    pages = lazy_site_pages()
    # Outside the separately sampled overview, with the same link as its neighbor.
    address = OVERVIEWS[1]
    if mutation == "wrong result":
        pages[address] = pages[address].replace(
            b'data-result-overview="t-002"', b'data-result-overview="t-001"'
        )
    elif mutation == "dropped record":
        # A matching link outside this result's article cannot replace a dropped record.
        pages[address] = pages[address].replace(
            RECORD.encode(), f"{REPO_URL}/blob/main/packing/index.html.md".encode()
        )
        pages[address] += f'<nav><a href="{RECORD}">Another link</a></nav>'.encode()
    base = fake_site(pages, lost=(address,) if mutation == "missing" else ())

    def served(
        url: str,
        *,
        head: bool = False,
        timeout: float = 30.0,
        on_retry: Callable[[int, float], object] | None = None,
    ) -> tuple[int, bytes]:
        status, body = base(url, head=head, timeout=timeout, on_retry=on_retry)
        return (
            (503, body) if mutation == "non-200" and url.endswith(address) else (status, body)
        )

    failed = failures(monkeypatch, served)
    for name in RECORD_LINK_PAGES:
        assert any(
            line.startswith(f"{name}: 1 of 2 result rows lack record links") and "t-002" in line
            for line in failed
        ), failed


def test_check_requires_every_record_of_each_lazy_row(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    additional = f"{REPO_URL}/blob/main/packing/index.html.md"
    expected = RecordLinks(
        rows={**EXPECTED_RECORDS.rows, "t-002": f"{RECORD}\n{additional}"},
        overviews=EXPECTED_RECORDS.overviews,
    )
    monkeypatch.setattr(check_published_site, "rendered_record_links", lambda: expected)
    pages = lazy_site_pages()
    pages[OVERVIEWS[1]] = pages[OVERVIEWS[1]].replace(
        b"</article>", f'<a href="{additional}">Evidence</a></article>'.encode()
    )
    assert failures(monkeypatch, fake_site(pages)) == []
    pages[OVERVIEWS[1]] = pages[OVERVIEWS[1]].replace(
        additional.encode(), f"{REPO_URL}/blob/main/README.md".encode()
    )
    failed = failures(monkeypatch, fake_site(pages))
    assert len(failed) == 2
    assert all("t-002 lacks ['blob/packing/index.html.md']" in line for line in failed)


def test_a_record_free_expected_row_still_requires_its_binding() -> None:
    expected = RecordLinks(rows={"t-002": ""}, overviews={})
    ((passed, line),) = record_link_checks(expected, {"index.html": ""}, {})
    assert not passed
    assert "t-002: requires one row and its own popover" in line


def test_check_requires_every_record_link_the_renderer_writes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Every other check asks whether a link that was written resolves, so a deploy that
    wrote fewer links passed all of them (D-512): the Pages jobs' partial checkout dropped
    each link into the literature archive and the campaign. The renderer says what the
    rows and the sampled overviews link, and a page that lacks one link fails."""
    assert failures(monkeypatch, fake_site(site_pages())) == []

    for name in RECORD_LINK_PAGES:
        here = name == render_overview.RESULTS_PAGE
        pages = site_pages()
        full, bare = (result_row("t-002", here=here, records=keep) for keep in (True, False))
        assert pages[name].count(full.encode()) == 1
        pages[name] = pages[name].replace(full.encode(), bare.encode())
        lacks = (
            f"{name}: 1 of 2 result rows lack record links the renderer writes: "
            "t-002 lacks ['blob/README.md']"
        )
        assert failures(monkeypatch, fake_site(pages)) == [lacks], name
        # A row that is gone lacks its links as one that lost them does.
        pages[name] = pages[name].replace(bare.encode(), b"")
        (failure,) = failures(monkeypatch, fake_site(pages))
        assert failure.startswith(f"{name}: 1 of 2 result rows lack record links"), name

    # The sampled overview with its record link dropped: it links another file `main`
    # holds, so every link that was written resolves and only this check fails.
    address = OVERVIEWS[0]
    dropped = site_pages(**{address: result_overview("t-001", link="packing/index.html.md")})
    lacks = (
        f"result overview {address}: lacks 1 of the 1 repository links the renderer "
        "writes for it: ['blob/README.md']"
    )
    assert failures(monkeypatch, fake_site(dropped)) == [lacks]

    # The expectation rendered in a checkout that is not at the deployed commit says so,
    # since the failure may then be the checkout's.
    monkeypatch.setattr(check_published_site, "checkout_commit", lambda: "f" * 40)
    (failure,) = failures(monkeypatch, fake_site(dropped))
    assert failure.endswith(f" (expected as rendered at {'f' * 12}, not {COMMIT[:12]})")
    assert failures(monkeypatch, fake_site(site_pages())) == []


def test_check_fails_when_the_record_links_cannot_be_rendered(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def refuses() -> RecordLinks:
        raise SystemExit("the register has no T-060 to sample")

    monkeypatch.setattr(check_published_site, "rendered_record_links", refuses)
    refused = (
        "the record links cannot be rendered in this checkout: "
        "the register has no T-060 to sample"
    )
    assert failures(monkeypatch, fake_site(site_pages())) == [refused]


def test_the_sample_cites_the_archive_and_the_campaign_whatever_the_checkout(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """What the deploy is held to is what the renderer writes from the register: every
    result's row, and the overviews of `RECORD_LINK_SAMPLE`, which between them cite
    files under directories of both trees a partial checkout omits. The answer is the
    same in such a checkout, which is where the deployed pages are rendered."""
    expected = rendered_record_links()
    assert set(expected.overviews) == {result_fragment(result) for result in RECORD_LINK_SAMPLE}
    assert len(expected.rows) >= 61
    assert set(expected.rows) >= {result.lower() for result in RECORD_LINK_SAMPLE}
    cited = {path for body in expected.overviews.values() for _, path in branch_paths(body)}
    for tree in OMITTED_TREES:
        assert any(path.startswith(tree) and "/" in path.removeprefix(tree) for path in cited)
    packet = "packing/resources/web/n11-optimality-2026-09-29"
    settled = {path for _, path in branch_paths(expected.overviews[result_fragment("T-060")])}
    assert {f"{packet}/receipts/final-composition.json", f"{packet}/source/PROOF.md"} <= settled
    assert f"{packet}/source/PROOF.md" in expected.rows["t-060"]
    # Held to itself the expectation passes; T-060's overview without its packet's links
    # does not, and the line names what is gone.
    held = record_link_checks(expected, {}, expected.overviews)
    assert [passed for passed, _ in held] == [True] * len(RECORD_LINK_SAMPLE)
    address = result_fragment("T-060")
    served = {address: expected.overviews[address].replace(f"/{packet}/", "/packing/frontier/")}
    ((passed, line),) = record_link_checks(
        RecordLinks({}, {address: expected.overviews[address]}), {}, served
    )
    assert not passed
    assert f"blob/{packet}/receipts/final-composition.json" in line

    site_renders.leave_out_the_archive_and_the_campaign(monkeypatch)
    assert rendered_record_links() == expected


@pytest.mark.parametrize(
    ("review", "label"),
    [
        ("papers/n11-threshold-bound-review.html", "Part II"),
        ("papers/n11-optimality-review.html", "Part III"),
        ("papers/square-packing-methods-survey.html", "Methods tutorial"),
    ],
)
def test_check_requires_each_review_where_its_papers_card_points(
    monkeypatch: pytest.MonkeyPatch, review: str, label: str
) -> None:
    """The Papers page's cards open each review, which a build of its own writes under
    `papers/`: a deploy without it, or without active Learn/Papers navigation,
    or that lacks its own version, fails, and so does one without its Markdown or its
    PDF."""
    assert review in REVIEW_PAPERS
    assert OPTIMALITY_PAPER == "papers/n11-optimality-review.html"
    assert OPTIMALITY_PAPER_FILES == (
        "papers/n11-optimality-review.md",
        "papers/n11-optimality-review.pdf",
    )
    assert review in render_overview.SITE_PAGES
    files = paper_files(review)
    requested: list[str] = []
    assert failures(monkeypatch, fake_site(site_pages(), requested=requested)) == []
    for name in (review, *files):
        assert f"https://example.org/{name}" in requested, name

    (failure,) = failures(monkeypatch, fake_site(site_pages(), lost=(review,)))
    assert failure.startswith(f"{label} {review}: HTTP 404, ")
    assert failure.endswith("Learn/Papers is not current in the shared navigation")

    for marker in (LEARN_CURRENT, PAPERS_CURRENT):
        unmarked = marker.replace(' aria-current="true"', "")
        bare = site_pages(
            **{review: review_paper(review).replace(marker.encode(), unmarked.encode())}
        )
        (failure,) = failures(monkeypatch, fake_site(bare))
        assert failure.startswith(f"{label} {review}: HTTP 200, ")
        assert failure.endswith("Learn/Papers is not current in the shared navigation")

    slug = review.removeprefix("papers/").removesuffix(".html")
    unversioned = site_pages(
        **{review: review_paper(review).replace(PAPER_VERSIONS[slug].encode(), b"v0")}
    )
    (failure,) = failures(monkeypatch, fake_site(unversioned))
    assert failure == f"version {PAPER_VERSIONS[slug]!r} is not on {review}"

    # A lost file is also what its old address was to be a copy of, where it had one.
    for name in files:
        found = failures(monkeypatch, fake_site(site_pages(), lost=(f"/{name}",)))
        assert found[0] == f"served {name}: HTTP 404", name
        assert all(line.startswith("moved file ") for line in found[1:]), found


def test_the_versions_the_check_holds_are_the_papers_own() -> None:
    """Every paper of the site has the version its front prints, and only those."""
    assert set(PAPER_VERSIONS) == {paper.slug for paper in render_overview.PAPERS}
    assert PAPER_VERSIONS[render_overview.N11_OPTIMALITY_REVIEW] == OPTIMALITY_REVIEW_EDITION
    assert PAPER_VERSIONS[render_overview.N11_LOWER_BOUNDS_EXPLAINER] == EXPLAINER_VERSION


def _paper_page(*headings: str, links: str = "") -> str:
    """A paper's page as the link check reads it: its headings, each with its id, and
    its links."""
    return "".join(f'<h2 id="{anchor}">{anchor}</h2>' for anchor in headings) + links


def test_every_link_between_papers_names_a_paper_and_a_heading_it_has() -> None:
    """A link from one paper to another (`devtools.paper_links`) names a paper the site
    serves and, with an anchor, a heading of that paper, on the page and in the Markdown
    edition alike. A link to a paper not in the build is reported and not failed; one to
    a paper the site does not serve, or to a heading the paper does not have, fails."""
    explainer, threshold, optimality, methods = (
        render_overview.paper_path(paper.slug) for paper in render_overview.PAPERS
    )
    site = render_overview.SITE_URL + "papers/"
    pages = {
        explainer: _paper_page(
            "the-result-and-proof-roadmap",
            links='<a href="n11-threshold-bound-review.html#the-result">II</a>'
            '<a href="n11-optimality-review.html">III</a><a href="papers.html">Papers</a>',
        ),
        threshold: _paper_page("the-result", "what-is-new"),
        optimality: _paper_page(
            "the-result",
            links=(
                '<a href="n11-lower-bounds-explainer.html#the-result-and-proof-roadmap">I</a>'
            ),
        ),
    }
    pages[methods] = _paper_page(
        "from-a-seed-to-a-certified-bound",
        links='<a href="n11-lower-bounds-explainer.html">Lower bounds</a>',
    )
    markdowns = {
        paper_files(optimality)[0]: (
            f"[I]({site}n11-lower-bounds-explainer.html#the-result-and-proof-roadmap) "
            f"[II]({site}n11-threshold-bound-review.html#what-is-new)\n"
        ),
    }
    assert heading_ids(pages[threshold]) == {"the-result", "what-is-new"}
    found = cross_paper_link_checks(pages, markdowns)
    assert [passed for passed, _ in found] == [True] * 4
    assert found[0][1] == (
        f"{explainer}: 2 links to other papers, "
        "each to a paper served here and a heading it has"
    )
    assert paper_files(optimality)[0] in found[-1][1]

    broken = {
        **pages,
        explainer: pages[explainer].replace("#the-result", "#no-such-heading"),
    }
    (failure, *_) = cross_paper_link_checks(broken, {})
    assert not failure[0]
    assert f"{threshold}#no-such-heading, no heading of that paper" in failure[1]
    stray = {paper_files(optimality)[0]: f"[x]({site}n11-no-such-paper.html)\n"}
    ((_, line),) = [found for found in cross_paper_link_checks(pages, stray) if not found[0]]
    assert line.startswith(paper_files(optimality)[0])
    assert "n11-no-such-paper.html, no paper of the site" in line
    unbuilt = {name: text for name, text in pages.items() if name != threshold}
    (first, *_) = cross_paper_link_checks(unbuilt, {})
    assert first[0]
    assert "not in this build, so not checked" in first[1]


def test_the_optimality_papers_citations_name_the_deployed_commit(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The paper is the one page whose repository links are held to a commit and not to
    `main`: it cites the evidence as it stood when it was typeset, and the deploy builds
    it from the commit it deploys, which `main` keeps. So each citation, on the page and
    in its Markdown, names the expected commit, and every cited path is in that commit's
    tree. A citation on `main` or at another commit fails, as does a page with none and
    a cited path the tree lacks."""
    assert OPTIMALITY_PAPER_MARKDOWN == "papers/n11-optimality-review.md"
    assert OPTIMALITY_PAPER_MARKDOWN in OPTIMALITY_PAPER_FILES
    other = "f" * 40
    text = (
        f'<a href="{REPO_URL}/blob/{COMMIT}/packing/a.md#part">a</a>'
        f'<a href="{REPO_URL}/blob/{COMMIT}/packing/b.json?plain=1">b</a>'
        f'<a href="{REPO_URL}/blob/main/README.md">c</a>'
        f'<a href="{REPO_URL}/tree/{other}/packing">d</a>'
        f'<a href="{REPO_URL}">the repository itself is not a citation</a>'
    )
    assert paper_citations(text, COMMIT) == (
        {("blob", "packing/a.md"), ("blob", "packing/b.json")},
        ["blob/main/README.md", f"tree/{other}/packing"],
    )

    requested: list[str] = []
    assert failures(monkeypatch, fake_site(site_pages(), requested=requested)) == []
    assert f"https://example.org/{OPTIMALITY_PAPER_MARKDOWN}" in requested

    for name, made in (
        (OPTIMALITY_PAPER, optimality_paper),
        (OPTIMALITY_PAPER_MARKDOWN, optimality_markdown),
    ):
        stray = f"{name}: 1 repository links not pinned to {COMMIT[:12]}: "
        on_main = site_pages(**{name: made(ref=DEFAULT_BRANCH)})
        assert failures(monkeypatch, fake_site(on_main)) == [
            stray + "['blob/main/README.md#anchor']"
        ]
        elsewhere = site_pages(**{name: made(ref=other)})
        assert failures(monkeypatch, fake_site(elsewhere)) == [
            stray + f"['blob/{other}/README.md#anchor']"
        ]
        gone = site_pages(**{name: made(link="packing/gone.md")})
        assert failures(monkeypatch, fake_site(gone)) == [
            f"{name}: cited at {COMMIT[:12]} but not in its tree: ['blob/packing/gone.md']"
        ]
    uncited = site_pages(**{OPTIMALITY_PAPER_MARKDOWN: b"# A paper citing nothing\n"})
    assert failures(monkeypatch, fake_site(uncited)) == [
        f"{OPTIMALITY_PAPER_MARKDOWN}: 0 citations, each pinned to {COMMIT[:12]}"
    ]


def test_check_fails_when_the_commit_tree_cannot_be_read(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def unreadable(commit: str) -> RepositoryTree:
        raise SystemExit(f"git ls-tree {commit} failed")

    monkeypatch.setattr(check_published_site, "fetch", fake_site(site_pages()))
    monkeypatch.setattr(check_published_site, "repository_tree", unreadable)
    fixture_records(monkeypatch)
    found = [
        line
        for passed, line in check_published_site.check(
            "https://example.org", COMMIT, timeout=1, browser=False
        )
        if not passed
    ]
    assert found == [f"the tree of {COMMIT} cannot be read here: git ls-tree {COMMIT} failed"]


def test_check_rejects_a_deployed_pdf_that_crossed_a_page_boundary(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    found = failures(
        monkeypatch, fake_site(site_pages(), pdf_page_count=EXPECTED_PAGE_COUNT + 1)
    )
    assert len(found) == 1
    assert f"{EXPECTED_PAGE_COUNT + 1} pages (expected {EXPECTED_PAGE_COUNT})" in found[0]


def test_workbench_receipt_parses_exact_revision_and_project_relative_home() -> None:
    commit = "0123456789abcdef0123456789abcdef01234567"
    text = workbench_page(commit).decode()
    revision = WORKBENCH_REVISION.search(text)
    home = WORKBENCH_HOME.search(text)
    assert revision is not None
    assert revision.group(1) == commit
    assert home is not None
    assert home.group(1) == "../"


def test_check_rejects_a_stale_workbench_or_account_root_navigation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    found = failures(
        monkeypatch,
        fake_site(site_pages(), workbench=workbench_page("f" * 40, home="/")),
        site="https://example.org/squares",
    )
    assert len(found) == 2
    assert "workbench source revision" in found[0]
    assert "workbench home resolves" in found[1]


def test_check_requires_the_workbench_browser_api_to_start(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        check_published_site,
        "workbench_startup",
        lambda _url, _root, *, timeout: (False, f"API missing after {timeout}s"),
    )
    monkeypatch.setattr(check_published_site, "forwarders_followed", lambda _site, **_: [])
    assert failures(monkeypatch, fake_site(site_pages()), browser=True) == [
        "API missing after 1s"
    ]


def test_both_browser_checks_launch_the_chromium_the_environment_names(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The workbench startup and the forwarder visits launch the Chromium
    `SQPACK_CHROMIUM` names, and Playwright's own build where it names none. CI leaves the
    variable unset, so this is the only place the two launches are seen to agree."""
    launched: list[dict[str, object]] = []

    class Chromium:
        def launch(self, **options: object) -> NoReturn:
            launched.append(options)
            raise PlaywrightError("launched; stop here")

    @contextmanager
    def driver() -> Iterator[SimpleNamespace]:
        yield SimpleNamespace(chromium=Chromium())

    def both() -> list[tuple[bool, str]]:
        site = "https://example.org/"
        started = check_published_site.workbench_startup(site + "workbench/", site, timeout=1)
        return [started, *check_published_site.forwarders_followed(site, timeout=1)]

    monkeypatch.setattr(check_published_site, "sync_playwright", driver)
    monkeypatch.setenv(BROWSER_OVERRIDE, "/opt/chromium")
    assert both() == [
        (False, "workbench startup failed: launched; stop here"),
        (False, "the forwarders could not be visited: launched; stop here"),
    ]
    monkeypatch.delenv(BROWSER_OVERRIDE)
    both()
    assert (
        launched == [{"executable_path": "/opt/chromium"}] * 2 + [{"executable_path": None}] * 2
    )


@pytest.mark.parametrize(
    "receipt_kind",
    ["missing", "malformed", "wrong-source", "duplicate", "uppercase", "trailing-data"],
)
def test_check_rejects_a_pdf_without_the_deployed_html_source_receipt(
    monkeypatch: pytest.MonkeyPatch, receipt_kind: str
) -> None:
    pages = site_pages()
    explainer = pages[EXPLAINER]
    valid = source_receipt(explainer)
    receipt = {
        "missing": b"",
        "malformed": b"\n%sqpack-source-html-sha256: not-a-digest\n",
        "wrong-source": source_receipt(explainer + b"<!-- old source -->"),
        "duplicate": valid + valid,
        "uppercase": valid[: valid.index(b":") + 1] + valid[valid.index(b":") + 1 :].upper(),
        "trailing-data": valid + b"unbound suffix",
    }[receipt_kind]
    found = failures(monkeypatch, fake_site(pages, receipt=receipt))
    assert len(found) == 1
    assert "source HTML receipt" in found[0]


def test_check_compares_the_exact_fetched_html_bytes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    pages = site_pages(**{EXPLAINER: explainer_page() + b"<!-- byte-exact source: \xff -->"})
    assert failures(monkeypatch, fake_site(pages)) == []

    overview_receipt = source_receipt(pages["index.html"])
    (found,) = failures(monkeypatch, fake_site(pages, receipt=overview_receipt))
    assert "source HTML receipt" in found, "the receipt names the explainer, not the root"


def test_fetch_retries_a_transient_answer_before_reporting_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Pages can answer 404 or 5xx for a short while after a deploy reports success, and
    the check runs straight after it (#160 R26). A lasting answer is still reported."""
    answers = [(404, b""), (503, b""), (200, b"page")]
    pauses: list[float] = []
    monkeypatch.setattr(
        check_published_site, "fetch_once", lambda _url, **_kwargs: answers.pop(0)
    )
    status = check_published_site.fetch(
        "https://example.org/", timeout=1, delays=(1.0, 2.0, 4.0), sleep=pauses.append
    )
    assert status == (200, b"page")
    assert pauses == [1.0, 2.0]

    pauses.clear()
    monkeypatch.setattr(check_published_site, "fetch_once", lambda _url, **_kwargs: (0, b""))
    status = check_published_site.fetch(
        "https://example.org/", timeout=1, delays=(1.0, 2.0), sleep=pauses.append
    )
    assert status == (0, b"")
    assert pauses == [1.0, 2.0]

    pauses.clear()
    monkeypatch.setattr(check_published_site, "fetch_once", lambda _url, **_kwargs: (403, b""))
    status = check_published_site.fetch(
        "https://example.org/", timeout=1, delays=(1.0, 2.0), sleep=pauses.append
    )
    assert status == (403, b"")
    assert pauses == [], "a refusal is an answer, not a deploy still settling"


#: Every way the transport fails short of an answer: `urlopen` wraps a refused
#: connection in `URLError`, and raises the rest bare, from the connection or the read.
TRANSPORT_FAILURES = [
    pytest.param(urllib.error.URLError("connection refused"), id="refused"),
    pytest.param(TimeoutError("timed out"), id="stalled"),
    pytest.param(ConnectionResetError("reset by peer"), id="reset"),
    pytest.param(http.client.IncompleteRead(b"<!doctype"), id="cut-short"),
    pytest.param(http.client.RemoteDisconnected("closed without response"), id="dropped"),
]


@pytest.mark.parametrize("failure", TRANSPORT_FAILURES)
@pytest.mark.parametrize("where", ["open", "read"])
def test_fetch_retries_a_transport_failure_as_an_unreachable_answer(
    monkeypatch: pytest.MonkeyPatch, failure: Exception, where: str
) -> None:
    """A response that stalls or breaks is unreachable (0), which is transient, so it is
    asked again and reported through the retry callback; it used to escape `fetch_once`
    as the one exception the audit did not catch, and end it unretried (#496 F2)."""

    class Broken:
        status = 200

        def __enter__(self) -> Self:
            return self

        def __exit__(self, *_exc: object) -> None:
            return None

        def read(self) -> bytes:
            raise failure

    attempts: list[tuple[str, float]] = []

    def urlopen(request: urllib.request.Request, *, timeout: float) -> Broken:
        attempts.append((request.get_method(), timeout))
        if where == "open":
            raise failure
        return Broken()

    monkeypatch.setattr(check_published_site.urllib.request, "urlopen", urlopen)
    assert check_published_site.fetch_once("https://example.org/", timeout=1) == (0, b"")
    assert attempts == [("GET", 1)]
    pauses: list[float] = []
    retried: list[tuple[int, float]] = []
    answer = check_published_site.fetch(
        "https://example.org/",
        timeout=1,
        delays=(1.0, 2.0),
        sleep=pauses.append,
        on_retry=lambda status, delay: retried.append((status, delay)),
    )
    assert answer == (0, b"")
    assert pauses == [1.0, 2.0]
    assert retried == [(0, 1.0), (0, 2.0)]
    assert len(attempts) == 4


def test_fetch_once_reports_a_server_that_stalls_its_answer_as_unreachable() -> None:
    """The real transport, against a server on this machine that accepts the connection
    and sends nothing until the test lets it: the request ends at its timeout with the
    unreachable answer, not an exception, and well inside a second."""
    released = threading.Event()

    class Stalling(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            # Answer nothing: by the time this returns the client has gone.
            released.wait(5)

        def log_message(self, format: str, *args: object) -> None:  # noqa: A002
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Stalling)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        started = time.monotonic()
        answer = check_published_site.fetch_once(
            f"http://127.0.0.1:{server.server_port}/", timeout=0.1
        )
        elapsed = time.monotonic() - started
    finally:
        released.set()
        server.shutdown()
        server.server_close()
    assert answer == (0, b"")
    assert elapsed < 1.0


def test_check_requires_a_forwarder_at_every_address_a_page_used_to_have(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A page that moved or was withdrawn is still served at its old address, as a
    forwarder naming where a visit goes now (`render_overview.MOVED_PAGES`): the three
    repository documents that left the site, the papers, which moved under `papers/`,
    the one page of every case record, whose records moved under `cases/`, and the
    profile directory and every profile, which moved from `contributors/` to
    `profiles/`. A deploy without one 404s every link written before the change. It
    fails when an old address is gone, when the page there still is the old page, and
    when a forwarder leads anywhere but where a visit should go, in any one of the five
    places it says where that is."""
    moved = dict(render_overview.MOVED_PAGES)
    legacy = render_overview.LEGACY_PROFILES_DIR
    profiles = {
        f"{legacy}/index.html": "profiles/index.html",
        **{
            f"{legacy}/{old}.html": f"profiles/{new}.html"
            for old, new in render_overview.LEGACY_PROFILES.items()
        },
    }
    assert moved["downloads.html"] == "posters.html"
    assert set(moved) == {
        "downloads.html",
        "all-results.html",
        "recent-results.html",
        "status.html",
        "defects.html",
        "explainer.html",
        "n11-optimality/t-060-explainer.html",
        "n11-optimality/index.html",
        "cases.html",
        "cases/index.html",
        *dict(render_overview.LEGACY_SYNOPSIS_PAGES),
        *profiles,
    }
    assert {old: moved[old] for old in profiles} == profiles
    assert "frontier.html" in render_overview.SITE_PAGES
    assert not set(moved) & set(render_overview.SITE_PAGES)
    pages = site_pages()
    requested: list[str] = []
    assert failures(monkeypatch, fake_site(pages, requested=requested)) == []
    for old in moved:
        assert f"https://example.org/{old}" in requested, old

    # Each address has its own verdict. Exercise every address in each corruption batch,
    # keeping the complete production check without rebuilding and checking every
    # unrelated page once per address. Strict pairing rejects missing or extra failures.
    missing = failures(monkeypatch, fake_site(pages, lost=tuple(f"/{old}" for old in moved)))
    for old, failure in zip(moved, missing, strict=True):
        assert failure.startswith(f"forwarder {old}: HTTP 404, says "), failure

    # The page that was there before, still served in place of each forwarder.
    stale_page = explainer_page()
    stale = failures(monkeypatch, fake_site(pages | dict.fromkeys(moved, stale_page)))
    for old, failure in zip(moved, stale, strict=True):
        assert failure.startswith(f"forwarder {old}: HTTP 200, says "), failure
        assert "'script': None" in failure, "an old page is not a forwarder"

    wrong_pages: dict[str, dict[str, bytes]] = {}
    for old, new in moved.items():
        good = pages[old]
        expected = check_published_site.forwarder_expected(old, new)
        target, canonical = expected["script"], expected["canonical"]
        file_target = expected["file"]
        assert target is not None
        assert canonical is not None
        assert file_target is not None
        elsewhere = (file_target + "-elsewhere").encode()
        wrong = {
            "canonical": good.replace(
                b'rel="canonical" href="' + canonical.encode(),
                b'rel="canonical" href="https://example.org/',
            ),
            "script": good.replace(b'data-moved-to="' + target.encode(), b'data-moved="'),
            "file": good.replace(
                b'data-file-moved-to="' + file_target.encode(), b'data-file-moved="'
            ),
            "refresh": good.replace(b"0; url=" + file_target.encode(), b"0; url=" + elsewhere),
            "link": good.replace(b'<a href="' + file_target.encode(), b'<a href="' + elsewhere),
        }
        for place, body in wrong.items():
            assert body != good, place
            says = check_published_site.forwarder_says(body.decode())
            assert {name for name in says if says[name] != expected[name]} == {place}
            wrong_pages.setdefault(place, {})[old] = body

    for place, overrides in wrong_pages.items():
        wrong_failures = failures(monkeypatch, fake_site(pages | overrides))
        for old, failure in zip(moved, wrong_failures, strict=True):
            assert failure.startswith(f"forwarder {old}: HTTP 200, says "), (place, failure)

    # A page of the site is named relative to the old address, climbing out of its
    # directory; a page that left the site is named whole.
    says = check_published_site.forwarder_says(pages["n11-optimality/index.html"].decode())
    assert says["script"] == "../papers/n11-optimality-review.html"
    says = check_published_site.forwarder_says(pages["defects.html"].decode())
    assert says["script"] == says["canonical"] == f"{REPO_URL}/blob/{DEFAULT_BRANCH}/defects.md"
    # A directory's index is sent to the directory's own address by script, and to its
    # index file by file navigation, the refresh and the link.
    says = check_published_site.forwarder_says(
        site_pages()[f"{render_overview.LEGACY_PROFILES_DIR}/index.html"].decode()
    )
    assert says["script"] == "../profiles/"
    assert says["file"] == says["refresh"] == says["link"] == "../profiles/index.html"


def test_check_requires_each_moved_file_at_its_old_address_with_the_same_bytes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A paper's Markdown and PDF cannot forward, so each old address serves a copy of
    the file (`render_overview.MOVED_FILES`): a deploy fails when the old address is
    gone and when it serves anything but the bytes the new one serves."""
    moved = dict(render_overview.MOVED_FILES)
    assert set(moved) == {
        "t-018-explainer.md",
        "t-018-explainer.pdf",
        "n11-optimality/t-060-explainer.md",
        "n11-optimality/t-060-explainer.pdf",
        "known-best-1-100.pdf",
        "known-best-1-324.pdf",
        "square-packings-100-20261008.pdf",
        "square-packings-324-20261008.pdf",
    }
    requested: list[str] = []
    assert failures(monkeypatch, fake_site(site_pages(), requested=requested)) == []
    for old, new in moved.items():
        assert f"https://example.org/{old}" in requested, old
        assert f"https://example.org/{new}" in requested, new

        (failure,) = failures(monkeypatch, fake_site(site_pages(), lost=(f"/{old}",)))
        assert failure.startswith(f"moved file {old}: HTTP 404, "), failure
        assert f"not the bytes of {new}" in failure

    for old in ("t-018-explainer.md", "n11-optimality/t-060-explainer.md"):
        stale = site_pages(**{old: b"the edition before the move\n"})
        (failure,) = failures(monkeypatch, fake_site(stale))
        assert failure.startswith(f"moved file {old}: HTTP 200, "), failure
        assert f"not the bytes of {moved[old]}" in failure


def test_check_visits_the_forwarders_only_with_a_browser(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Whether a forwarder forwards is the browser's to say, so with a browser the check
    visits each old address and reports where it arrived; `tests/test_site_forwarders.py`
    runs that visit for real."""
    monkeypatch.setattr(
        check_published_site, "workbench_startup", lambda _url, _root, **_: (True, "ok")
    )
    visited: list[str] = []

    def followed(
        site: str, *, timeout: float, results: list[tuple[bool, str]], **_kwargs: object
    ) -> list[tuple[bool, str]]:
        visited.append(site)
        results.append((False, f"visiting {site}explainer.html arrives nowhere in {timeout}s"))
        return results

    monkeypatch.setattr(check_published_site, "forwarders_followed", followed)
    assert failures(monkeypatch, fake_site(site_pages())) == []
    assert visited == []
    assert failures(monkeypatch, fake_site(site_pages()), browser=True) == [
        "visiting https://example.org/explainer.html arrives nowhere in 1s"
    ]
    assert visited == ["https://example.org/"]
    assert check_published_site.visited_address("n11-optimality/index.html") == (
        "n11-optimality/"
    )
    assert check_published_site.visited_address("explainer.html") == "explainer.html"


def test_a_site_served_on_this_machine_may_be_asked_and_no_other_plain_http_one() -> None:
    """The check runs on a build before it is deployed, served locally as
    `preview_site --serve` serves one; any other address has to be https."""
    local = check_published_site.LOCAL_SITE
    for url in (
        "http://127.0.0.1:8765/",
        "http://localhost:8765/papers.html",
        "http://127.0.0.1/",
    ):
        assert local.match(url), url
    for url in (
        "http://example.org/",
        "http://127.0.0.1.example.org/",
        "http://localhost.example.org:8765/",
        "ftp://127.0.0.1/",
        "file:///tmp/site/index.html",
    ):
        assert not local.match(url), url
        with pytest.raises(ValueError, match="neither https nor local"):
            check_published_site.fetch_once(url)
    # Nothing listens on port 9: a local address is asked, and answers unreachable.
    assert check_published_site.fetch_once("http://127.0.0.1:9/", timeout=2) == (0, b"")


def test_check_holds_every_page_to_its_head_and_the_site_to_its_card(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Every page that can be shared is read for what it says of itself: the site's
    pages, the explainer, the optimality paper and the workbench, each at the address it
    is served at, and the sampled case records, in one line. The forwarders, the paper's
    landing address among them, are read by their rule: a preview of the page each leads
    to, or, for the one that leads off the site, a canonical link and no card. The card is
    fetched from the site under test. A good deploy passes, and the head checks cost one
    request, the card's: the pages are read from the text already fetched."""
    requested: list[str] = []
    fetch = fake_site(site_pages(), requested=requested)
    assert failures(monkeypatch, fetch, heads=True) == []
    assert requested.count(f"https://example.org/{render_overview.SOCIAL_CARD}") == 1
    landing = "n11-optimality/index.html"
    for name in (*SITE_PAGES[1:], EXPLAINER, *REVIEW_PAPERS, landing):
        assert requested.count(f"https://example.org/{name}") == 1, name

    monkeypatch.setattr(check_published_site, "fetch", fetch)
    # These fixtures test specialized assurance; the complete walk has its own fixtures.
    monkeypatch.setattr(
        check_published_site, "deployed_registry_checks", lambda *_args, **_kwargs: []
    )
    monkeypatch.setattr(check_published_site, "head_checks", HEAD_CHECKS)
    lines = [
        line
        for _, line in check_published_site.check(
            "https://example.org", COMMIT, timeout=1, browser=False
        )
    ]
    clean = "one of each identity and card tag, agreeing with its address"
    shared = check_published_site.shared_pages()
    assert shared == (*SITE_PAGES, EXPLAINER, *REVIEW_PAPERS, "workbench/index.html")
    assert REVIEW_PAPERS == (
        "papers/n11-threshold-bound-review.html",
        "papers/n11-optimality-review.html",
        "papers/square-packing-methods-survey.html",
    )
    # The record files the check samples are pages a reader shares too.
    records = [
        render_case_pages.case_url(n)
        for n in sorted(
            {1, check_published_site.RECORD_FILE_SAMPLE, CASE_COUNT, CASE_COUNT + 1, 1024}
        )
    ]
    for name in shared:
        assert f"{name}: {clean}" in lines, name
    assert f"case records: each of {len(records)} carries {clean}" in lines
    pages = len(shared) + len(records)
    assert f"each of {pages} pages has a description of its own" in lines
    # The address the paper's directory had is one of the renderer's forwarders now.
    assert dict(render_overview.MOVED_PAGES)[landing] == OPTIMALITY_PAPER
    paper_url = render_overview.canonical_url(OPTIMALITY_PAPER)
    assert paper_url == f"{render_overview.SITE_URL}papers/n11-optimality-review.html"
    assert f"forwarder {landing}: previews {paper_url} as that page's own head does" in lines
    defects = dict(render_overview.MOVED_PAGES)["defects.html"]
    assert f"forwarder defects.html: names {defects} as canonical, and carries no card" in lines
    verbs = ("names", "previews")
    for forwarder in render_overview.forwarder_pages():
        starts = tuple(f"forwarder {forwarder.name}: {verb} " for verb in verbs)
        assert any(line.startswith(starts) for line in lines), forwarder.name
    assert f"card {render_overview.SOCIAL_CARD}: a PNG of 1200x630, 29 bytes" in lines


def test_check_fails_a_page_whose_head_is_not_the_sites(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The heads as they were before the site wrote them from one definition: the
    optimality paper and the workbench with a title and no card, a page with the site's
    name after its preview's title and no image, two pages saying one thing."""

    def found(**overrides: bytes) -> list[str]:
        return failures(monkeypatch, fake_site(site_pages(**overrides)), heads=True)

    # A head with a title and a description and nothing else of the set, as the paper's
    # was: every other tag is named as missing.
    bare = '<html lang="en"><head><title>A Review</title><meta name="description" content="A.">'
    body = (
        f"</head>{PAPER_NAVIGATION}<p>({OPTIMALITY_REVIEW_EDITION})</p>"
        f'<a href="{REPO_URL}/blob/{COMMIT}/README.md">R</a>'
    )
    (failure,) = found(**{OPTIMALITY_PAPER: (bare + body).encode()})
    assert failure.startswith(
        f"{OPTIMALITY_PAPER}: head: 0 canonical links, not one; 0 og:type"
    )
    assert "the title 'A Review' does not end in ' · The Squares Project'" in failure
    assert "0 canonical links, not one" in failure
    assert "0 og:image tags, not one" in failure
    assert "0 twitter:card tags, not one" in failure

    good = page(render_overview.canonical_url("papers.html"))
    old = good.replace(
        b'og:title" content="Papers"',
        b'og:title" content="Papers \xc2\xb7 Square Packing"',
    )
    assert old != good
    (failure,) = found(**{"papers.html": old})
    assert failure.startswith("papers.html: head: og:title is 'Papers · Square Packing', not")

    said = "The site-wide sentence, on every page."
    same = {
        name: (head(name, description=said) + f"<p>({PUBLICATION_EDITION})</p>").encode()
        for name in ("papers.html", "visualize.html")
    }
    (failure,) = found(**same)
    assert (
        failure == f"descriptions shared between pages: papers.html, visualize.html: {said!r}"
    )


#: Where each forwarder to a page of the site leads, as an address in full.
FORWARDED_URLS = {
    old: render_overview.canonical_url(new)
    for old, new in render_overview.MOVED_PAGES
    if not new.startswith("https://")
}


def test_check_fails_a_forwarder_that_previews_its_page_by_another_name_or_kind(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A forwarder's preview is held to the head the deploy serves at the address it leads
    to. The old address of the frontier atlas previewing it by a name the page no longer
    has, and the explainer's previewing it as a website, as both did, each fail, though
    each forwarder's own set is whole."""
    forwarders = {moved.name: moved.html for moved in render_overview.forwarder_pages()}

    def found(name: str, text: str) -> list[str]:
        assert (
            check_published_site.head_problems(
                text, FORWARDED_URLS[name], page_url=render_overview.SITE_URL + name
            )
            == []
        )
        site = fake_site(site_pages(**{name: text.encode()}))
        return failures(monkeypatch, site, heads=True)

    renamed = forwarders["status.html"].replace(
        render_overview.ATLAS_META.name, "The Frontier Atlas"
    )
    assert renamed != forwarders["status.html"]
    (failure,) = found("status.html", renamed)
    assert failure == (
        "forwarder status.html: head: its og:title is ['The Frontier Atlas'], and the page's "
        f"own is {[render_overview.ATLAS_META.name]!r}"
    )
    dated = re.compile(r'<meta property="article:\w+" content="[^"]*">\n')
    website = dated.sub("", forwarders["explainer.html"]).replace(
        'og:type" content="article"', 'og:type" content="website"'
    )
    (failure,) = found("explainer.html", website)
    assert failure == (
        "forwarder explainer.html: head: its og:type is ['website'], and the page's own is "
        "['article']"
    )


def test_check_fails_a_card_that_is_missing_or_not_the_declared_size(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Every page names one image, so one missing file is a blank preview on every page,
    and one of another size is a preview that reflows or is dropped."""
    name = render_overview.SOCIAL_CARD
    (failure,) = failures(monkeypatch, fake_site(site_pages(), lost=(name,)), heads=True)
    assert failure == f"card {name}: not served"
    wrong = site_pages(**{name: card(2400, 1256)})
    (failure,) = failures(monkeypatch, fake_site(wrong), heads=True)
    assert failure == f"card {name}: it is 2400x1256, and every page declares 1200x630"
    (failure,) = failures(monkeypatch, fake_site(site_pages(**{name: b"<html>"})), heads=True)
    assert failure == f"card {name}: it is not a PNG"


def test_check_fails_a_forwarder_whose_canonical_link_is_not_its_targets_address(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The paper's landing address once named the paper by its file name alone, which a
    crawler has no base to resolve; a forwarder names its target's address in full. A
    relative one fails twice: where the forwarder says it sends a visit is not the address
    it should name, and its preview's canonical link is not the page it leads to."""
    name = "n11-optimality/index.html"
    landing = site_pages()[name].decode()
    target = render_overview.canonical_url(OPTIMALITY_PAPER)
    assert f'<link rel="canonical" href="{target}">' in landing
    relative = landing.replace(
        f'rel="canonical" href="{target}"',
        'rel="canonical" href="../papers/n11-optimality-review.html"',
    ).encode()
    says, heads = failures(monkeypatch, fake_site(site_pages(**{name: relative})), heads=True)
    assert says.startswith(f"forwarder {name}: HTTP 200, says ")
    assert heads.startswith(
        f"forwarder {name}: head: the canonical link is '../papers/n11-optimality-review"
    )


def test_issue_links_reads_the_served_pages_unquoted_attributes() -> None:
    """The deploy minifies its pages, which writes `href=https://...` with no quotes; the
    issue check of 26 October first read only quoted links and failed T-245's page."""
    issue = "https://github.com/jlevy/squares/issues/810"
    built = f'<dd><a href="{issue}" data-site-github-kind="issue">Issue #810</a></dd>'
    served = f"<dd><a href={issue} data-site-github-kind=issue>Issue #810</a></dd>"
    assert issue_links(built) == issue_links(served) == {issue}
    assert issue_links(f"<a href={issue}1>Issue #8101</a>") == {issue + "1"}
    assert issue_links(f'<a href="{issue}#issuecomment-1">a comment</a>') == {issue}
    assert issue_links("<a href=https://github.com/other/repo/issues/810>x</a>") == set()
