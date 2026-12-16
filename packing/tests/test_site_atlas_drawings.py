"""Both atlas surfaces compare policy-selected drawings with the current originals.

Regularized mode draws every case's default picture in its canonical pose
(`atlas/regularized/`, regularization policy, sections 12 and 13), and Original every
case's house drawing as published, in its source's pose (`atlas/house/`)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from devtools import check_site_rendering, preview_site, render_frontier_page
from sqpack.probes import probe
from tests import site_browser, site_renders

STATE = probe(Path(__file__).parent / "probes", "site_atlas_drawings/state")


@pytest.fixture(scope="module")
def site(tmp_path_factory: pytest.TempPathFactory) -> Iterator[str]:
    root = tmp_path_factory.mktemp("drawing-choice")
    site_renders.write(root, "index.html", "atlas.html")
    server = preview_site.serve(root, 0)
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    with site_browser.api().sync_playwright() as driver:
        instance = site_browser.launch(driver)
        yield instance
        instance.close()


@pytest.mark.parametrize("name", ["index.html", "atlas.html"])
def test_original_round_trip_preserves_tiles_and_uses_current_house_drawings(
    browser: Any, site: str, name: str
) -> None:
    page = browser.new_page(viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    try:
        page.goto(f"{site}/{name}?size=large&scale=row", wait_until="load")
        before = page.evaluate(STATE)
        assert before["mode"] == "regularized"
        assert [tab["label"] for tab in before["tabs"]] == ["Regularized", "Original"]
        assert [tab["selected"] for tab in before["tabs"]] == ["true", "false"]
        assert len(before["tiles"]) == 324
        for tile in before["tiles"]:
            assert tile["src"] == render_frontier_page.drawing_path(tile["n"], regularized=True)
            assert tile["alt"].startswith("Regularized packing")
        image = page.locator('[data-atlas-n="88"] img')
        image.scroll_into_view_if_needed()
        regularized_pixels = image.screenshot()
        assert "Regularized" in image.get_attribute("alt")
        assert "Daniel" in image.get_attribute("title")
        address = page.url
        page.get_by_role("tab", name="Original", exact=True).click()
        original = page.evaluate(STATE)
        assert original["mode"] == "original"
        assert page.url == address
        assert [tile["href"] for tile in original["tiles"]] == [
            tile["href"] for tile in before["tiles"]
        ]
        for tile in original["tiles"]:
            assert tile["src"] == render_frontier_page.drawing_path(tile["n"])
            assert tile["alt"].startswith("Original packing")
            assert "Regularized by" not in tile["title"]
        image.scroll_into_view_if_needed()
        assert image.screenshot() != regularized_pixels
        assert (
            page.request.get(f"{site}/{image.get_attribute('src')}").body()
            == (render_frontier_page.drawing_files()["atlas/house/n-88.svg"])
        )
        # A tile far down the triangle takes the chosen source too.
        later = page.locator('[data-atlas-n="180"] img')
        later.scroll_into_view_if_needed()
        assert later.get_attribute("src") == "atlas/house/n-180.svg"
        page.get_by_role("tab", name="Regularized", exact=True).click()
        after = page.evaluate(STATE)
        assert after["mode"] == "regularized"
        assert [tile["src"] for tile in after["tiles"]] == [
            tile["src"] for tile in before["tiles"]
        ]
        assert [tile["side"] for tile in after["tiles"]] == [
            tile["side"] for tile in before["tiles"]
        ]
        assert len({tile["number_color"] for tile in after["tiles"]}) == 1
        # A case drawn from its house drawing switches too: its canonical picture is
        # the house drawing turned by its pose, here the first such case the flip
        # regularization record turns.
        turned = next(
            n
            for n in range(1, 325)
            if n not in render_frontier_page.drawn_regularized()
            and not render_frontier_page.default_pose(n).identity
        )
        canonical = render_frontier_page.drawing_path(turned, regularized=True)
        house = render_frontier_page.drawing_path(turned)
        assert after["tiles"][turned - 1]["src"] == canonical
        assert after["tiles"][turned - 1]["alt"].startswith("Regularized packing")
        assert original["tiles"][turned - 1]["src"] == house
        files = render_frontier_page.drawing_files()
        assert (
            page.request.get(f"{site}/{canonical}").body() == files[canonical] != files[house]
        )
        # Repeated changes can overtake pending decodes, including a return to the
        # same URL. Only the active generation may mark an image prepared.
        for label in ("Original", "Regularized", "Original", "Regularized"):
            page.get_by_role("tab", name=label, exact=True).click()
        page.locator('[data-atlas-images-ready="324"]').wait_for(state="attached")
        assert page.locator('img[data-atlas-image-state="failed"]').count() == 0
        page.get_by_role("tab", name="Original", exact=True).click()
        page.reload(wait_until="load")
        assert page.evaluate(STATE)["mode"] == "regularized"
    finally:
        page.close()


@pytest.mark.parametrize("name", ["index.html", "atlas.html"])
def test_drawing_chooser_keyboard_and_unscripted_default(
    browser: Any, site: str, name: str
) -> None:
    context = browser.new_context(java_script_enabled=False)
    try:
        page = context.new_page()
        page.goto(f"{site}/{name}", wait_until="load")
        for n in (88, 70):
            assert page.locator(f'[data-atlas-n="{n}"] img').get_attribute("src") == (
                f"atlas/regularized/n-{n}.svg"
            )
        assert not page.locator("[data-atlas-drawings]").is_visible()
    finally:
        context.close()
    page = browser.new_page(reduced_motion="reduce")
    try:
        page.goto(f"{site}/{name}", wait_until="load")
        page.get_by_role("tab", name="Regularized", exact=True).focus()
        for key, selected in (("ArrowRight", 1), ("Home", 0), ("End", 1), ("ArrowRight", 0)):
            page.keyboard.press(key)
            state = page.evaluate(STATE)
            assert state["tabs"][selected]["selected"] == "true"
            assert state["tabs"][selected]["focused"]
            assert state["tabs"][selected]["tabindex"] == "0"
            assert state["tabs"][1 - selected]["tabindex"] == "-1"
            assert page.locator(f"#{state['tabs'][selected]['controls']}").count() == 1
            panel = page.locator(f"#{state['tabs'][selected]['controls']}")
            assert f"atlas-drawing-{'original' if selected else 'regularized'}" in (
                panel.get_attribute("aria-labelledby").split()
            )
    finally:
        page.close()


def _control_boxes(browser: Any, address: str, width: int, *, atlas_scripts: bool) -> Any:
    """Where the atlas's controls box and each strip in it stand at `width`, with the
    atlas's own scripts run or refused; scripting itself stays on either way."""
    context = browser.new_context(viewport={"width": width, "height": 900})
    try:
        if not atlas_scripts:
            context.route("**/atlas-*.js", lambda route: route.abort())
        page = context.new_page()
        page.goto(address, wait_until="load")
        check_site_rendering.wait_for_fonts(page)
        controls = page.locator("[data-atlas-controls]")
        strips = controls.locator(":scope > *")
        assert page.locator("[data-atlas-drawings]").is_visible()
        return [controls.bounding_box(), *(strip.bounding_box() for strip in strips.all())]
    finally:
        context.close()


@pytest.mark.parametrize("width", [390, 1280])
@pytest.mark.parametrize("name", ["index.html", "atlas.html"])
def test_the_controls_stand_where_the_atlas_scripts_leave_them(
    browser: Any, site: str, name: str, width: int
) -> None:
    """The first response lays the controls out as the scripts leave them (think-pusk).

    The drawings strip arrived `hidden` and `atlas-view.js` revealed it. A frame painted
    before that script ran showed Scale and Range on one line at 390 px; the reveal put
    three strips on three lines and moved the key and the tiles down 67 px, one of the
    two moves in the layout shift of 0.392 that the rendering gate read whenever the
    paint won the race: alone it reads 0.019, the tiles' empty box alone 0.209, and the
    two in one frame 0.392. Refusing the atlas's scripts holds the page at that first
    frame, so the comparison does not depend on which came first.
    """
    address = f"{site}/{name}"
    first = _control_boxes(browser, address, width, atlas_scripts=False)
    settled = _control_boxes(browser, address, width, atlas_scripts=True)
    assert None not in first
    assert first == settled
