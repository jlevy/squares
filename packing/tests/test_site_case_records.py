"""Complete canonical case pages and fetched overlays behave as the published site.

Frontier rows and atlas cells open the same prepared article in a popover, with
stepping and focus restoration. Each case URL serves its full article before scripts
run; ordinary links navigate between canonical pages, including without JavaScript.
Legacy case selectors resolve known records and unknown counts leave the index safe.
"""

from __future__ import annotations

import contextlib
import os
import re
import socket
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from devtools import render_case_pages, render_frontier_page, render_overview, result_overview
from devtools.preview_site import serve
from sqpack.probes import probe
from tests import site_browser, site_renders

PROBES = Path(__file__).resolve().parent / "probes"
FIGURE = probe(PROBES, "case_popover_figure/figure")
CROSS = probe(PROBES, "case_popover_head/cross")
TABLE_DOM = probe(PROBES, "case_pages/table_dom")
LAYOUT = probe(PROBES, "case_layout/read")
LINE = probe(PROBES, "case_title_line/read")
OVERFLOW = probe(PROBES, "case_layout/overflow")
NAVIGATION = probe(PROBES, "case_navigation/read")
EXERCISED_CASES = (1, 5, 10, 11, 12, 13, 14, 15, 16, 17, 29, 32, 53, 54, 291, 324)


def _free_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return int(probe.getsockname()[1])


@pytest.fixture(scope="module")
def served(tmp_path_factory: pytest.TempPathFactory) -> Iterator[str]:
    """Use a live local preview, or publish only the case files these tests exercise."""
    if live := os.environ.get("SQPACK_SITE_PREVIEW_URL"):
        yield live.rstrip("/") + "/"
        return
    root = Path(tmp_path_factory.mktemp("cases"))
    files = [
        site_renders.page("index.html"),
        site_renders.page("atlas.html"),
        site_renders.page("frontier.html"),
        *(
            render_overview.Page(
                render_case_pages.case_url(n),
                site_renders.case_records(EXERCISED_CASES)[render_case_pages.case_url(n)],
            )
            for n in EXERCISED_CASES
        ),
        *render_overview.forwarder_pages(),
    ]
    render_overview.write_site(root, files)
    server = serve(root, _free_port())
    try:
        yield f"http://127.0.0.1:{server.server_port}/"
    finally:
        server.shutdown()
        server.server_close()


def test_a_case_page_prints_its_regularization_note_and_nothing_without_one() -> None:
    """The case page prints the record's generated `regularization` note
    (`devtools.regularized_drawings`) as one labelled line: for a drawn count who
    regularized the drawing, with its source's regularization of the house after it where
    one exists, labelled a regularized drawing where the page draws the view (its default
    picture, regularization policy section 12) and a regularization where the view ties
    its house drawing and the page draws the house; for a count the layer does not draw
    whose regularization a result registers, the credit to the Squares Project and the
    result, and where an earlier certificate first stated that side, that certificate;
    and nothing at all for a record without the field."""
    cases = {case["n"]: case for case in render_frontier_page.frontier_cases()}
    regularization = render_case_pages._regularization  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]

    drawn = regularization(cases[152])
    assert drawn.startswith(
        '<div class="site-case-note"><span class="site-card-label">Regularized drawing</span>'
    )
    assert (
        "Regularized by the Squares Project with "
        '<a href="profiles/evan-daniel.html">Daniel</a>' in drawn
    )
    assert "retry rung force-kkt" in drawn
    assert "a pure regularization, which proves no new bound, so not a result" in drawn

    # 84, T-174's rational certificate, whose view is held; 70 was the example until
    # the adoption of 23 October 2026 gave it an algebraic house no view is held of
    # (think-ot5c).
    housed = regularization(cases[84])
    drawn_here = 84 in render_frontier_page.drawn_regularized()
    assert ("Regularized drawing" in housed) == drawn_here
    assert ('<span class="site-card-label">Regularization</span>' in housed) != drawn_here
    assert "The house is itself its source" in housed
    # Where the view is held but not drawn, the note opens by saying the page draws the
    # house and why, rather than "Regularized by" (n = 176, think-gvke), and says it once.
    held = "does not improve on the packing as published"
    assert (held in housed) != drawn_here
    assert ("<p>Drawn as published: " in housed) != drawn_here
    assert housed.count(held) <= 1
    assert held not in drawn

    registered = regularization(cases[53])
    assert '<span class="site-card-label">Regularization</span>' in registered
    assert "Regularized by the Squares Project" in registered
    assert "not drawn here; its exact side is registered as T-155, the upper bound" in (
        registered
    )

    # Where the side is that of Evan Daniel's earlier certificate, the page says so and
    # claims no new bound (PR #585, review B1).
    earlier = regularization(cases[28])
    assert "Regularized by the Squares Project" in earlier
    assert (
        "registered in T-155, and the same side was first certified by "
        '<a href="profiles/evan-daniel.html">Daniel</a>' in earlier
    )
    assert "(T-101), so it proves no new bound" in earlier
    assert "the upper bound it proves" not in earlier

    # n = 127 moved to T-430 (#1277, 19 December 2026) with a regularize_grid_slack/3
    # drawing, keeping the pure-regularization note for T-430 alongside T-341's earlier note.
    grid_slack_127 = regularization(cases[127])
    assert grid_slack_127.startswith(
        '<div class="site-case-note"><span class="site-card-label">Regularized drawing</span>'
        "<p>Regularized by the Squares Project"
    )
    assert "regularize_grid_slack/3" in grid_slack_127
    assert "A drawing of T-430" in grid_slack_127
    assert "a pure regularization, which proves no new bound" in grid_slack_127
    assert "registered as T-341" in grid_slack_127
    assert "owed" not in grid_slack_127

    # n = 259 was upgraded from local placement to regularize_grid_slack/3 and keeps T-337.
    grid_slack_v3 = regularization(cases[259])
    assert "regularize_grid_slack/3" in grid_slack_v3
    assert "A drawing of T-337" in grid_slack_v3
    assert "a pure regularization, which proves no new bound" in grid_slack_v3
    assert "owed" not in grid_slack_v3

    # PR 574's exact solve of PingYou's own packing at 153 (T-174) is labelled
    # as an exact solve (review B1 of #756).
    refined = regularization(cases[153])
    assert "Regularized drawing" in refined
    assert "regularization of T-148" not in refined
    assert "is not a regularization" in refined
    assert "owed" not in refined

    assert "regularization" not in cases[1]
    assert regularization(cases[1]) == ""


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    sync_api = site_browser.api()
    with sync_api.sync_playwright() as driver:
        launched = site_browser.launch(driver)
        yield launched
        launched.close()


@contextlib.contextmanager
def _page(browser: Any, *, scripts: bool = True, width: int = 1280) -> Iterator[Any]:
    context = browser.new_context(
        java_script_enabled=scripts, viewport={"width": width, "height": 900}
    )
    try:
        yield context.new_page()
    finally:
        context.close()


def _shown_case(popover: Any) -> str | None:
    """The case the popover's record is, by its article."""
    return popover.locator("[data-case-body] article.site-case").get_attribute("data-case")


def test_case_table_compaction_preserves_the_browser_dom(browser: Any) -> None:
    """The native parser restores omitted table ends with every case node intact."""
    overview = site_renders.overview()
    result = next(result for result in overview.results if result.id == "T-124")
    body = result_overview.result_popover_html(result, overview)
    reference = body + '<table class="other"><tr><td>untouched</td></tr></table>'
    compact = result_overview.compact_case_tables(reference)
    assert len(compact) < len(reference)
    with _page(browser, scripts=False) as page:
        assert page.evaluate(TABLE_DOM, compact) == page.evaluate(TABLE_DOM, reference)


def _case_actions(popover: Any, served: str, n: int) -> None:
    assert popover.locator("[data-case-open]").get_attribute("href") == (
        f"{served}cases/{n}.html"
    )
    assert popover.locator("[data-case-frontier]").get_attribute("href") == (
        f"{served}frontier.html#n-{n}"
    )
    assert popover.locator("[data-case-atlas]").get_attribute("href") == (
        f"{served}atlas.html#atlas-n-{n}"
    )


def _revealed_diagram(page: Any, n: int, *, scripts: bool = True) -> None:
    site_browser.api().expect(page.locator(f"#atlas-n-{n}")).to_be_in_viewport()
    state = page.evaluate(NAVIGATION, n)
    assert state["shown"] == 324, state
    assert 0 <= state["top"] < state["bottom"] <= state["viewportHeight"], state
    assert state["outlineWidth"] == "2px", state
    assert state["targeted"], state
    if scripts:
        assert state["focused"], state


def test_a_frontier_row_opens_its_record_and_steps_to_the_next(
    browser: Any, served: str
) -> None:
    """Pressing a row anywhere opens the case popover on its record, the visual summary
    first, with the action to the record's own address; the right arrow key and the
    record's own step move it to the next case in place, and the row of the case shown
    reads as expanded; Escape closes it, every row reads as collapsed, and focus is back
    on the row that opened it. Enter on a row opens it too."""
    sync_api = site_browser.api()
    with _page(browser) as page:
        page.goto(f"{served}frontier.html", wait_until="load")
        row = page.locator("#n-12")
        row.scroll_into_view_if_needed()
        row.locator("td.site-thumb img").click()
        popover = page.locator("#pop-case")
        popover.locator("[data-case-body] article.site-case").wait_for()
        assert popover.is_visible()
        assert (
            popover.locator("[data-case-body]").get_attribute("data-kpress-prose-font")
            == "sans"
        )
        assert _shown_case(popover) == "12"
        assert row.get_attribute("aria-expanded") == "true"
        assert popover.locator(".site-case-head > figure.site-case-figure > svg").count() == 1
        assert popover.locator(".site-case-summary .site-atlas-gap").count() == 1
        _case_actions(popover, served, 12)
        # The record's links were written from its own directory and are rebased here.
        frontier_link = popover.locator('.site-case-links a:has-text("In the Finite Frontier")')
        assert (frontier_link.get_attribute("href") or "").endswith("frontier.html#n-12")
        page.keyboard.press("ArrowRight")
        popover.locator('[data-case-body] article.site-case[data-case="13"]').wait_for()
        _case_actions(popover, served, 13)
        assert row.get_attribute("aria-expanded") == "false"
        assert page.locator("#n-13").get_attribute("aria-expanded") == "true"
        popover.locator('[data-case-body] a[data-case-step="14"]').click()
        popover.locator('[data-case-body] article.site-case[data-case="14"]').wait_for()
        _case_actions(popover, served, 14)
        page.keyboard.press("ArrowLeft")
        popover.locator('[data-case-body] article.site-case[data-case="13"]').wait_for()
        _case_actions(popover, served, 13)
        assert popover.is_visible()
        page.keyboard.press("Escape")
        assert not popover.is_visible()
        assert page.locator('tr[data-case-row][aria-expanded="true"]').count() == 0
        sync_api.expect(row).to_be_focused()
        page.keyboard.press("Enter")
        popover.locator('[data-case-body] article.site-case[data-case="12"]').wait_for()
        assert popover.is_visible()


def test_a_record_opens_a_case_its_prose_links_in_place(browser: Any, served: str) -> None:
    """A case file's link to another case file is marked for the case popover
    (`mark_case_links`): in the popover it loads that case in place, and the page stays
    where it is."""
    with _page(browser) as page:
        page.goto(f"{served}frontier.html", wait_until="load")
        page.locator("#n-13 td.site-col-n a").click()
        popover = page.locator("#pop-case")
        popover.locator('[data-case-body] article.site-case[data-case="13"]').wait_for()
        prose = popover.locator('[data-case-body] .site-case-prose a[data-case="32"]').first
        prose.scroll_into_view_if_needed()
        prose.click()
        popover.locator('[data-case-body] article.site-case[data-case="32"]').wait_for()
        assert page.url == f"{served}frontier.html"


def test_an_atlas_cell_opens_the_same_record(browser: Any, served: str) -> None:
    """A tile opens the case popover on its record; Escape closes it and focus is back
    on the tile."""
    sync_api = site_browser.api()
    with _page(browser) as page:
        page.goto(f"{served}atlas.html", wait_until="load")
        page.locator("[data-atlas-grid]").scroll_into_view_if_needed()
        cell = page.locator('.site-atlas-cell[data-case="11"]')
        cell.wait_for()
        cell.click()
        popover = page.locator("#pop-case")
        popover.locator('[data-case-body] article.site-case[data-case="11"]').wait_for()
        assert popover.is_visible()
        assert popover.locator(".site-case-head > figure.site-case-figure > svg").count() == 1
        page.keyboard.press("Escape")
        assert not popover.is_visible()
        sync_api.expect(cell).to_be_focused()


@pytest.mark.parametrize("scripts", [True, False])
def test_the_homepage_hero_opens_its_case_with_a_canonical_fallback(
    browser: Any, served: str, *, scripts: bool
) -> None:
    with _page(browser, scripts=scripts, width=390) as page:
        page.goto(served, wait_until="load")
        page.locator('.site-hero-figure a[data-case="53"]').click()
        if not scripts:
            page.wait_for_url(f"{served}cases/53.html", wait_until="load")
            _canonical_case(page, 53)
            return
        popover = page.locator("#pop-case")
        popover.locator('[data-case-body] article.site-case[data-case="53"]').wait_for()
        _case_actions(popover, served, 53)
        popover.locator("[data-case-atlas]").click()
        page.wait_for_url(f"{served}atlas.html#atlas-n-53", wait_until="load")
        _revealed_diagram(page, 53)


def test_case_page_survey_links_resolve_from_the_site_root_and_distinguish_rows_from_tiles(
    browser: Any, served: str
) -> None:
    with _page(browser) as page:
        page.goto(f"{served}cases/13.html", wait_until="load")
        link = page.locator('.site-case-links a:has-text("In the Finite Frontier")')
        assert link.get_attribute("href") == "../frontier.html#n-13"
        link.click()
        page.wait_for_url(f"{served}frontier.html#n-13", wait_until="load")
        site_browser.api().expect(page.locator("#n-13")).to_be_in_viewport()
        assert page.locator("[data-atlas-grid]").count() == 0
        page.locator("#n-13 td.site-col-n a").click()
        popover = page.locator("#pop-case")
        popover.locator('[data-case-body] article.site-case[data-case="13"]').wait_for()
        _case_actions(popover, served, 13)
        popover.locator("[data-case-atlas]").click()
        page.wait_for_url(f"{served}atlas.html#atlas-n-13")
        _revealed_diagram(page, 13)


@pytest.mark.parametrize("n", [53, 291, 324])
@pytest.mark.parametrize("scripts", [True, False])
def test_atlas_diagram_fragments_reveal_the_complete_atlas(
    browser: Any, served: str, n: int, *, scripts: bool
) -> None:
    with _page(browser, scripts=scripts, width=390) as page:
        page.goto(f"{served}atlas.html#atlas-n-{n}", wait_until="load")
        _revealed_diagram(page, n, scripts=scripts)


def test_atlas_diagram_fragments_survive_same_fragment_clicks_and_history(
    browser: Any, served: str
) -> None:
    with _page(browser, width=390) as page:
        page.goto(f"{served}atlas.html#atlas-n-53", wait_until="load")
        _revealed_diagram(page, 53)
        page.locator("#atlas-n-53").click()
        popover = page.locator("#pop-case")
        popover.locator('[data-case-body] article.site-case[data-case="53"]').wait_for()
        popover.locator("[data-case-atlas]").click()
        assert not popover.is_visible()
        assert page.url == f"{served}atlas.html#atlas-n-53"
        _revealed_diagram(page, 53)

        # A different same-page action updates the browser's :target, not just the URL.
        page.locator("#atlas-n-12").click()
        popover.locator('[data-case-body] article.site-case[data-case="12"]').wait_for()
        popover.locator("[data-case-atlas]").click()
        page.wait_for_url(f"{served}atlas.html#atlas-n-12")
        _revealed_diagram(page, 12)

        page.goto(
            f"{served}atlas.html?atlas=triangle&size=large#atlas-n-291", wait_until="load"
        )
        _revealed_diagram(page, 291)
        page.goto(
            f"{served}atlas.html?atlas=triangle&size=large#atlas-n-324", wait_until="load"
        )
        _revealed_diagram(page, 324)
        page.go_back(wait_until="load")
        page.wait_for_url(f"{served}atlas.html?atlas=triangle&size=large#atlas-n-291")
        _revealed_diagram(page, 291)
        page.go_forward(wait_until="load")
        page.wait_for_url(f"{served}atlas.html?atlas=triangle&size=large#atlas-n-324")
        _revealed_diagram(page, 324)


@pytest.mark.parametrize("width", [1280, 390])
@pytest.mark.parametrize("opener", ["frontier", "atlas"])
def test_the_popovers_compact_drawing_keeps_its_own_line_weight(
    browser: Any, served: str, opener: str, width: int
) -> None:
    """Fetched drawings fill their content track without scaling up line weight.

    The caption's radical stays visible at desktop and mobile widths.
    """
    with _page(browser, width=width) as page:
        if opener == "frontier":
            page.goto(f"{served}frontier.html", wait_until="load")
            row = page.locator("#n-10")
            row.scroll_into_view_if_needed()
            row.locator("td.site-thumb img").click()
        else:
            # A named size: this reads the popover, not a triangle following the scroll.
            page.goto(f"{served}atlas.html?size=small", wait_until="load")
            page.locator("[data-atlas-grid]").scroll_into_view_if_needed()
            cell = page.locator('.site-atlas-cell[data-case="10"]')
            cell.wait_for()
            cell.scroll_into_view_if_needed()
            cell.click()
        popover = page.locator("#pop-case")
        popover.locator('[data-case-body] article.site-case[data-case="10"]').wait_for()
        popover.locator(".site-case-figure > figcaption .katex svg").first.wait_for()
        drawn = page.evaluate(FIGURE)
        assert drawn is not None
        assert drawn["caption_math"], drawn
        assert min(drawn["caption_math"]) > 0.5 * drawn["rem"], drawn
        article = popover.locator("article.site-case").bounding_box()
        assert article is not None
        assert drawn["width"] == pytest.approx(article["width"], abs=1)
        assert drawn["width"] == pytest.approx(drawn["body"], abs=1)
        assert drawn["height"] == pytest.approx(drawn["width"], abs=0.5), drawn
        assert drawn["frame_effect"] == drawn["outline_effect"] == "non-scaling-stroke"
        lines = min(drawn["width"], 12 * drawn["rem"])
        assert drawn["frame"] == pytest.approx(lines * 1.2 / 102, abs=0.01), drawn
        assert drawn["outline"] == pytest.approx(lines * 0.6 / 102, abs=0.01), drawn
        assert drawn["page_width"] <= drawn["window_width"], drawn
        assert drawn["popover_right"] <= drawn["window_width"], drawn


@pytest.mark.parametrize("width", [1280, 390, 320])
def test_the_popovers_cross_stands_in_its_corner_above_the_record(
    browser: Any, served: str, width: int
) -> None:
    """On a laptop's window and a phone's, the case popover's close cross stands inside
    the panel at its corner, and the record starts below its icons: the record's label
    shares their line, and its drawing, its count and the steps beside the count stand
    under them. The steps were once the record's first line, beside the cross, and the
    next case's link ended under it, which the card's horizontal inset, read by the
    sticky cross as a second limit, had set a padding's width in from the corner
    (`think-0dxa`); since 2026-10-23 they flank the count (the owner)."""
    with _page(browser, width=width) as page:
        # A named size: this reads the popover, not a triangle following the scroll.
        page.goto(f"{served}atlas.html?size=small", wait_until="load")
        row = page.locator('.site-atlas-cell[data-case="5"]')
        row.click()
        popover = page.locator("#pop-case")
        popover.locator('[data-case-body] article.site-case[data-case="5"]').wait_for()
        head = page.evaluate(CROSS)
        assert head is not None
        assert head["cross_right"] <= head["panel_right"] + 0.5, head
        assert head["panel_right"] - head["cross_right"] <= 16, head
        assert head["controls_top"] == pytest.approx(
            head["panel_top"] + head["panel_right"] - head["cross_right"] + 1, abs=0.5
        ), head
        assert head["expand_right"] <= head["cross_left"] + 0.5, head
        assert head["cross_width"] == head["cross_height"] >= 44, head
        assert head["hit"], head
        line = page.evaluate(LINE)
        assert line is not None
        controls = line["controls"]
        assert line["figure"]["top"] >= controls["bottom"] - 0.5, line
        assert line["line"]["top"] >= controls["bottom"], line
        assert all(line[rel]["top"] >= controls["bottom"] for rel in ("prev", "next")), line
        drawn = page.evaluate(FIGURE)
        assert drawn["width"] == pytest.approx(drawn["body"], abs=1), drawn
        assert drawn["height"] == pytest.approx(drawn["width"], abs=0.5), drawn
        assert drawn["page_width"] <= width, drawn
        assert drawn["popover_right"] <= width, drawn
        popover.hover()
        page.mouse.wheel(0, 1200)
        site_browser.api().expect(popover.locator(".site-case-eyebrow")).not_to_be_in_viewport()
        scrolled = page.evaluate(CROSS)
        assert scrolled["scroll_top"] > 0, scrolled
        assert scrolled["panel_top"] <= scrolled["cross_top"], scrolled
        assert scrolled["cross_bottom"] <= scrolled["panel_bottom"], scrolled
        assert scrolled["hit"], scrolled
        popover.locator(".site-popover-close").click()
        assert not popover.is_visible()
        site_browser.api().expect(row).to_be_focused()


#: The arrow icon's ink stands 1.7 of its 16 units in from each side of its box.
ARROW_INSET = 1.7 / 16


def _title_line(line: dict[str, Any] | None, n: int) -> None:
    """Case `n`'s title line holds its count centred on the record and on the drawing's
    frame, with an arrow step to each neighbour that exists, its ink meeting the frame's
    left or right edge."""
    assert line is not None
    count, title, frame = line["count"], line["title"], line["frame"]
    centre = (line["article"]["left"] + line["article"]["right"]) / 2
    assert (count["left"] + count["right"]) / 2 == pytest.approx(centre, abs=0.5), line
    assert (frame["left"] + frame["right"]) / 2 == pytest.approx(centre, abs=0.5), line
    assert line["titleHit"], line
    middle = (title["top"] + title["bottom"]) / 2
    for rel, neighbour, word in (("prev", n - 1, "Previous"), ("next", n + 1, "Next")):
        step = line[rel]
        if not 1 <= neighbour <= 324:
            assert step is None, line
            continue
        assert step is not None, line
        assert step["label"] == f"{word} case, n = {neighbour}", step
        assert step["tooltip"] == f"n = {neighbour}", step
        assert step["text"] == "", step
        assert step["color"] == line["ink"], (step, line["ink"])
        assert step["width"] == step["height"] >= 2.25 * line["rem"], step
        assert (step["top"] + step["bottom"]) / 2 == pytest.approx(middle, abs=0.5), step
        assert step["hit"], step
        arrow = step["arrow"]
        inset = arrow["width"] * ARROW_INSET
        if rel == "prev":
            assert arrow["left"] + inset == pytest.approx(frame["left"], abs=0.5), step
            assert arrow["right"] < count["left"], step
        else:
            assert arrow["right"] - inset == pytest.approx(frame["right"], abs=0.5), step
            assert arrow["left"] > count["right"], step


@pytest.mark.parametrize("width", [1280, 390, 320])
def test_a_records_count_stands_between_its_two_steps(
    browser: Any, served: str, width: int
) -> None:
    """A record's steps are on its title's line, an arrow alone at either end, each
    meeting the left or right edge of the drawing's frame below (the owner, 2026-10-23).
    Each arrow is in the link ink, a target of at least 2.25rem on the count's middle,
    and names the case it loads in its accessible name and its tooltip; the count, which
    the steps lie over, still takes a press. The count stays centred on the record with
    two neighbours or one, on the record's own page and in the case popover."""
    with _page(browser, width=width) as page:
        for n in (17, 1, 324):
            page.goto(f"{served}cases/{n}.html", wait_until="load")
            page.locator(".site-case-title-line").scroll_into_view_if_needed()
            _title_line(page.evaluate(LINE), n)
        # A named size: this reads the popover, not a triangle following the scroll.
        page.goto(f"{served}atlas.html?size=small", wait_until="load")
        page.locator('.site-atlas-cell[data-case="17"]').click()
        popover = page.locator("#pop-case")
        popover.locator('[data-case-body] article.site-case[data-case="17"]').wait_for()
        # Off the panel, so no arrow is nudged by the pointer the tile's press left there.
        page.mouse.move(0, 0)
        popover.locator(".site-case-title-line").scroll_into_view_if_needed()
        _title_line(page.evaluate(LINE), 17)


def _canonical_case(page: Any, n: int) -> None:
    """The complete article, prepared math and identity at a case's own URL."""
    article = page.locator(f'article.site-case[data-case="{n}"]')
    article.wait_for(state="visible")
    assert page.locator("h1").count() == 1
    assert (
        article.locator("h1#case-title .kpress-math-semantic math").text_content() == f"n={n}"
    )
    assert page.title() == render_overview.page_title(
        f"{n} Unit Squares in a Square: Bounds and Best Packing"
    )
    assert page.locator('link[rel="canonical"]').get_attribute("href") == (
        render_overview.canonical_url(render_case_pages.case_url(n))
    )
    assert article.locator('[data-kpress-math-prepared="true"] .katex-html').count() > 0
    assert article.locator(".kpress-math-semantic math").count() > 0


@pytest.mark.parametrize("scripts", [True, False])
@pytest.mark.parametrize("width", [1280, 390])
def test_a_record_file_serves_its_complete_page_and_navigates_ordinary_links(
    browser: Any, served: str, *, scripts: bool, width: int
) -> None:
    """Canonical articles are present in the initial response; next/back/Atlas
    navigation works on desktop and phone with and without JavaScript."""
    with _page(browser, scripts=scripts, width=width) as page:
        documents: list[str] = []
        page.on(
            "request",
            lambda request: (
                documents.append(request.url) if request.resource_type == "document" else None
            ),
        )
        address = f"{served}cases/11.html"
        response = page.goto(address, wait_until="load")
        assert response is not None
        assert response.status == 200
        initial = response.text()
        assert re.search(r'<article\b[^>]*\bdata-case="11"', initial)
        assert 'data-kpress-math-prepared="true"' in initial
        assert documents == [address]
        assert page.url == address
        _canonical_case(page, 11)
        page.locator('article.site-case a[data-case-step="12"]').click()
        page.wait_for_url(f"{served}cases/12.html", wait_until="load")
        assert documents[-1] == f"{served}cases/12.html"
        _canonical_case(page, 12)
        page.go_back(wait_until="load")
        assert page.url == address
        _canonical_case(page, 11)
        assert page.locator("article.site-case a[data-case-index]").count() == 0
        page.locator('.site-case-links a:has-text("In the Finite Frontier")').click()
        page.wait_for_url(f"{served}frontier.html#n-11", wait_until="load")
        assert page.locator("tr[data-case-row]").count() == 324
        assert page.locator('link[rel="canonical"]').get_attribute("href") == (
            render_overview.canonical_url("frontier.html")
        )


def test_old_one_page_address_arrives_at_the_frontier_row(browser: Any, served: str) -> None:
    with _page(browser) as page:
        page.goto(f"{served}cases.html#n-17", wait_until="load")
        page.wait_for_url(f"{served}frontier.html#n-17", wait_until="load")
        site_browser.api().expect(page.locator("#n-17")).to_be_in_viewport()


@pytest.mark.parametrize("scripts", [True, False])
def test_unknown_cases_leave_a_readable_atlas_or_404_and_do_not_trap_back(
    browser: Any, served: str, *, scripts: bool
) -> None:
    """An unknown selector forwards to Atlas; a missing record returns
    HTTP 404 at its own address. Both preserve ordinary Back navigation."""
    with _page(browser, scripts=scripts) as page:
        page.goto(f"{served}atlas.html", wait_until="load")
        unknown = f"{served}cases/?n=999"
        response = page.goto(unknown, wait_until="load")
        assert response is not None
        assert response.status == 200
        destination = f"{served}atlas.html" + ("?n=999" if scripts else "")
        page.wait_for_url(destination, wait_until="load")
        assert page.locator(".site-atlas-cell[data-case]").count() == 324
        assert page.locator("article.site-case").count() == 0
        page.go_back(wait_until="load")
        assert page.url == f"{served}atlas.html"
        missing = f"{served}cases/999.html"
        response = page.goto(missing, wait_until="load")
        assert response is not None
        assert response.status == 404
        assert page.url == missing
        page.go_back(wait_until="load")
        assert page.url == f"{served}atlas.html"


def test_without_scripts_a_record_file_is_read_where_it_is(browser: Any, served: str) -> None:
    with _page(browser, scripts=False) as page:
        response = page.goto(f"{served}cases/29.html", wait_until="load")
        assert response is not None
        assert response.status == 200
        assert re.search(r'<article\b[^>]*\bdata-case="29"', response.text())
        assert page.url == f"{served}cases/29.html"
        _canonical_case(page, 29)
        assert page.locator("article.site-case .site-case-head > figure svg").count() == 1
        # Where the default picture is the regularized view, or its pose turns it, the
        # house drawing waits in a closed disclosure, as published (regularization
        # policy, sections 12 and 13).
        published = page.locator("article.site-case details.site-case-published")
        expected = int(
            29 in render_frontier_page.drawn_regularized()
            or not render_frontier_page.default_pose(29).identity
        )
        assert published.count() == expected
        if expected:
            assert published.get_attribute("open") is None
            assert published.locator("summary").inner_text() == "As published"
            assert published.locator("figure svg").count() == 1
            assert not published.locator("figure svg").is_visible()
            published.locator("summary").click()
            published.locator("figure svg").wait_for(state="visible")
            assert published.get_attribute("open") is not None
            assert "The packing as published" in published.locator("figcaption").inner_text()


def _centered_case_bounds(layout: dict[str, Any]) -> None:
    """The five bound panels form one or two columns, with the last panel centred."""
    bounds = layout["bounds"]
    assert bounds["count"] == 5, layout
    columns = 2 if layout["articleWidth"] >= 35 * layout["rem"] else 1
    assert bounds["columns"] == columns, layout
    assert bounds["lastWidth"] == pytest.approx(bounds["firstWidth"], abs=0.1), layout
    assert bounds["lastCenter"] == pytest.approx(bounds["center"], abs=0.1), layout
    assert bounds["lastTop"] > bounds["precedingTop"], layout


def test_case_layout_keeps_overflow_diagnostics_with_fewer_ancestor_style_reads(
    browser: Any, served: str
) -> None:
    """A cached reading retains self/ancestor clipping, DOM order and all diagnostics."""
    with _page(browser) as page:
        page.goto(f"{served}frontier.html", wait_until="load")
        page.locator("#n-53 td.site-col-n a").click()
        page.locator('#pop-case article.site-case[data-case="53"]').wait_for(state="visible")
        page.evaluate(OVERFLOW, {"mode": "install"})
        try:
            actual = page.evaluate(LAYOUT)
            original = page.evaluate(OVERFLOW, {"mode": "read"})
            assert actual["overflowing"] == original["overflowing"]
            assert len(actual["overflowing"]) == 30
            classes = [entry["classes"] for entry in actual["overflowing"]]
            for value in ("visible", "auto", "scroll", "hidden", "clip"):
                assert f"case-overflow-fixture host-{value}" in classes
                assert (f"case-overflow-fixture child-{value}" in classes) == (
                    value == "visible"
                )
            assert "case-overflow-fixture threshold" not in classes
            assert "case-overflow-fixture nested-hidden" in classes
            assert "case-overflow-fixture intermediary-visible" not in classes
            assert "case-overflow-fixture nested-grandchild" not in classes
            assert "case-overflow-fixture outside-sibling" in classes
            assert original["actualStyleReads"] < original["legacyStyleReads"]
        finally:
            page.evaluate(OVERFLOW, {"mode": "restore"})


@pytest.mark.parametrize("width", [1280, 390, 320])
@pytest.mark.parametrize("theme", ["light", "dark"])
def test_case_headers_keep_the_prominent_math_count_and_shared_action_arrows(
    browser: Any, served: str, tmp_path: Path, width: int, theme: str
) -> None:
    """The header stack stays coherent on direct pages and sequential Atlas records."""
    context = browser.new_context(
        viewport={"width": width, "height": 900},
        color_scheme=theme,
        reduced_motion="reduce",
    )
    try:
        direct_page = context.new_page()
        page = context.new_page()
        page.goto(f"{served}frontier.html", wait_until="load")
        for n in (15, 53, 291, 324):
            direct_page.goto(f"{served}cases/{n}.html", wait_until="load")
            direct = direct_page.evaluate(LAYOUT)
            assert direct_page.locator("article.site-case [data-case-index]").count() == 0
            opener = page.locator(f"#n-{n} td.site-col-n a")
            opener.click()
            popover = page.locator("#pop-case")
            popover.locator(f'article.site-case[data-case="{n}"]').wait_for(state="visible")
            fetched = page.evaluate(LAYOUT)
            if n == 15 and theme == "light":
                page.screenshot(path=tmp_path / f"n15-popover-{width}.png")
            _case_actions(popover, served, n)
            for layout in (direct, fetched):
                assert layout["titleMathText"] == f"n={n}", layout
                assert layout["titlePrepared"] == 1, layout
                assert "KPress Math Text" in layout["titleMathFamily"], layout
                assert "Sans" not in layout["titleMathFamily"], layout
                assert layout["titleSize"] == pytest.approx(
                    layout["sansBase"] * layout["titleScale"], abs=0.01
                ), layout
                assert layout["titleMathSize"] >= layout["sansBase"] * 1.5, layout
                assert layout["eyebrow"]["text"] == "Case record", layout
                assert layout["eyebrow"]["center"] == pytest.approx(
                    layout["titleCenter"], abs=1
                ), layout
                assert layout["eyebrow"]["bottom"] < layout["titleTop"], layout
                assert layout["titleBottom"] < layout["statusTop"], layout
                assert layout["statusClasses"][0] == "site-case-badges", layout
                assert layout["statusClasses"][-1] == "site-chip", layout
                assert layout["pageWidth"] <= width, layout
                assert layout["articleScrollWidth"] <= layout["articleWidth"] + 1, layout
                assert not layout["gapValuesOverlap"], layout
                assert layout["errors"] == layout["unprepared"] == 0, layout
            assert direct["semantics"] == fetched["semantics"]
            assert fetched["articleCenter"] == pytest.approx(fetched["panelCenter"], abs=1), (
                fetched
            )
            assert fetched["titleCenter"] == pytest.approx(fetched["panelCenter"], abs=1), (
                fetched
            )
            assert len(fetched["actions"]) == 3, fetched
            assert all(action == fetched["actions"][0] for action in fetched["actions"]), (
                fetched
            )
            assert fetched["actions"][0]["destination"] == "page", fetched
            assert fetched["actions"][0]["content"] == '""', fetched
            assert fetched["actions"][0]["mask"] != "none", fetched
            if n == 15 and width == 1280 and theme == "light":
                for key, following in (
                    ("ArrowRight", 16),
                    ("ArrowLeft", 15),
                    ("ArrowLeft", 14),
                ):
                    page.keyboard.press(key)
                    popover.locator(f'article.site-case[data-case="{following}"]').wait_for()
                    assert page.evaluate(LAYOUT)["titleMathText"] == f"n={following}"
                    _case_actions(popover, served, following)
            page.keyboard.press("Escape")
            site_browser.api().expect(opener).to_be_focused()
    finally:
        context.close()


def _case_bounds_at_the_two_column_boundary(page: Any) -> None:
    """Exercise the actual case width on either side of the inclusive 35rem query."""
    page.set_viewport_size({"width": 600, "height": 900})
    layout = page.evaluate(LAYOUT)
    boundary = 35 * layout["rem"]
    viewport = 600 + round(boundary - layout["articleWidth"])
    for offset in (-1, 0, 1):
        page.set_viewport_size({"width": viewport + offset, "height": 900})
        measured = page.evaluate(LAYOUT)
        # KPress's reduced-motion transition still completes on the next paint.
        site_browser.api().expect(page.locator(".site-case-bounds > :last-child")).to_have_css(
            "inline-size", f"{measured['bounds']['firstWidth']:g}px"
        )
        measured = page.evaluate(LAYOUT)
        assert measured["articleWidth"] == pytest.approx(boundary + offset, abs=0.01)
        _centered_case_bounds(measured)


@pytest.mark.parametrize("width", [1280, 390])
def test_the_case_diagram_precedes_its_number_line_with_balanced_footer_padding(
    browser: Any, served: str, tmp_path: Path, width: int
) -> None:
    """The diagram and number line use the same vertical layout in both readers."""
    with _page(browser, width=width) as page:
        for n in (15, 291):
            page.goto(f"{served}cases/{n}.html", wait_until="load")
            direct = page.evaluate(LAYOUT)
            page.goto(f"{served}frontier.html", wait_until="load")
            page.locator(f"#n-{n} td.site-col-n a").click()
            popover = page.locator("#pop-case")
            popover.locator(f'article.site-case[data-case="{n}"]').wait_for(state="visible")
            fetched = page.evaluate(LAYOUT)
            page.screenshot(path=tmp_path / f"n{n}-vertical-popover-{width}.png")
            for layout in (direct, fetched):
                assert layout["figureBottom"] < layout["gapTop"], layout
                assert layout["drawingCenter"] == pytest.approx(layout["articleCenter"], abs=1)
                assert layout["pageWidth"] <= width, layout
                assert not layout["gapValuesOverlap"], layout
            assert fetched["footerPadding"]["top"] == fetched["footerPadding"]["bottom"]
            assert fetched["footerPadding"]["top"] != "0px"
            assert fetched["articleCenter"] == pytest.approx(fetched["panelCenter"], abs=1)
            assert fetched["semantics"] == direct["semantics"]
            page.keyboard.press("Escape")


@pytest.mark.parametrize("width", [1280, 390, 320])
@pytest.mark.parametrize("theme", ["light", "dark"])
def test_case_summaries_keep_math_and_layout_when_fetched(
    browser: Any, served: str, tmp_path: Path, width: int, theme: str
) -> None:
    """Long exact intervals stay readable in their own scroll line; fetching the same
    article preserves its math and drawing with the prominent case heading scale on
    both themes and widths. A final unpaired bound card stays centred.
    """
    context = browser.new_context(
        viewport={"width": width, "height": 900},
        color_scheme=theme,
        reduced_motion="reduce",
    )
    try:
        direct_page = context.new_page()
        page = context.new_page()
        page.goto(f"{served}frontier.html", wait_until="load")
        for n in (291, 54, 5, 11, 17, 324):
            direct_page.goto(f"{served}cases/{n}.html", wait_until="load")
            direct_page.locator(f'article.site-case[data-case="{n}"]').wait_for(state="visible")
            if n == 291 and width == 1280 and theme == "light":
                desktop_drawing_width = direct_page.evaluate(LAYOUT)["drawingWidth"]
                _case_bounds_at_the_two_column_boundary(direct_page)
                direct_page.set_viewport_size({"width": width, "height": 900})
                # The article can resize before its drawing leaves the narrow query.
                site_browser.api().expect(
                    direct_page.locator(".site-case-head > figure.site-case-figure > svg")
                ).to_have_css("width", f"{desktop_drawing_width:g}px")
            direct = direct_page.evaluate(LAYOUT)
            if n == 291:
                direct_page.screenshot(path=tmp_path / f"n291-direct-{width}-{theme}.png")
            opener = page.locator(f"#n-{n} td.site-col-n a")
            opener.click()
            popover = page.locator("#pop-case")
            popover.locator(f'article.site-case[data-case="{n}"]').wait_for(state="visible")
            fetched = page.evaluate(LAYOUT)
            if n == 291:
                page.screenshot(path=tmp_path / f"n291-popover-{width}-{theme}.png")
            for layout in (direct, fetched):
                assert layout["pageWidth"] <= width, (n, layout)
                assert layout["articleScrollWidth"] <= layout["articleWidth"] + 1, (n, layout)
                assert layout["articleLeft"] >= 0, (n, layout)
                assert layout["articleRight"] <= width + 1, (n, layout)
                assert layout["errors"] == layout["unprepared"] == 0, (n, layout)
                assert layout["formulas"] > 0, (n, layout)
                assert layout["drawingHeight"] == pytest.approx(layout["drawingWidth"], abs=1)
                assert not layout["gapValuesOverlap"], (n, layout)
                assert layout["figureBottom"] < layout["gapTop"] < layout["provenTop"], (
                    n,
                    layout,
                )
                assert layout["glyphTop"] >= layout["intervalTop"] - 1, (n, layout)
                assert layout["glyphBottom"] <= layout["intervalBottom"] + 1, (n, layout)
                _centered_case_bounds(layout)
            assert fetched["panelScrollWidth"] <= fetched["panelWidth"] + 1, (n, fetched)
            assert fetched["semantics"] == direct["semantics"], n
            assert fetched["titleFamily"] == direct["titleFamily"], n
            for layout in (direct, fetched):
                assert layout["titleSize"] == pytest.approx(
                    layout["titleScale"] * layout["sansBase"], abs=0.01
                ), n
            assert direct["drawingWidth"] <= 20 * direct["rem"] + 1, (n, direct)
            assert fetched["drawingWidth"] == pytest.approx(fetched["articleWidth"], abs=1)
            if n == 291:
                assert "data-kpress-math-rendered" in direct["generalBound"]
                assert "sqrt(" not in direct["generalBound"]
                assert fetched["generalBound"] == direct["generalBound"]
            # Long exact intervals stay scrollable on 390px viewports. n = 291 carried
            # Green's long radical lower bound until 15 December 2026 (T-403, #1246);
            # n = 54 carries 7696873/1000000 < s(54) <= 7 - (1/2)sqrt(2) + sqrt(1 + sqrt(2)).
            if n == 54 and width <= 390:
                assert direct["intervalScrollWidth"] > direct["intervalWidth"]
                assert fetched["intervalScrollWidth"] > fetched["intervalWidth"]
                assert direct["intervalOverflow"] == fetched["intervalOverflow"] == "auto"
            assert (popover.locator("[data-case-open]").get_attribute("href") or "").endswith(
                f"cases/{n}.html"
            )
            page.keyboard.press("Escape")
            site_browser.api().expect(opener).to_be_focused()
    finally:
        context.close()
