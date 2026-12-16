"""End-to-end wiring tests for `n = 1..1024` pose bundles, `atlas-canvas.js`, and Range toggle.

Verifies:
- Default `render_overview` (no `--pose-bundle-dir` / `--available-max-n`) preserves the
  exact `1..324` baseline without `atlas-canvas.js`, `Range` tabs, or `atlas-data/`.
- Extended `render_overview` (`--pose-bundle-dir` + `--available-max-n 1024`) writes
  `<out>/atlas-data/{meta.json,poses-1-324.bin,poses-325-1024.bin}`, links
  `atlas-view.<hash>.js`, `atlas-canvas.<hash>.js`, and `atlas-grid.<hash>.js` in order on
  both `index.html` and `atlas.html`, renders the `Range` (`1-324` / `1-1024`) tablist and
  `data-atlas-pose-bundle="atlas-data/"`, and passes `devtools.check_site_scripts`.
- `devtools.preview_site` forwards pose-bundle/horizon flags cleanly and serves `.bin`
  shards as `application/octet-stream` and `.json` as `application/json`.
- Live headless Chromium (Playwright) mounts `SiteAtlasCanvas` cleanly on rendered
  `index.html` and `atlas.html` with zero console/page errors, shows the `Range` toggle,
  and lazily switches between `1-324` and `1-1024` without re-fetching shards.
"""

from __future__ import annotations

import json
import math
import re
import urllib.request
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from devtools import (
    build_atlas_pose_bundle as bundle_builder,
)
from devtools import (
    check_site_scripts,
    measure_homepage_n1024,
    preview_site,
    render_overview,
)
from sqpack.probes import probe
from tests import site_browser

PROBES = Path(__file__).resolve().parent / "probes"
INSPECT = probe(PROBES, "atlas_canvas_renderer/inspect")
ACTION = probe(PROBES, "atlas_canvas_renderer/action")
BENCHMARK_FOLLOW = probe(PROBES, "atlas_canvas_renderer/benchmark_follow")
FRAME_AUDIT = probe(PROBES, "atlas_canvas_renderer/frame_audit")
DESKTOP = {"width": 1280, "height": 900}
MOBILE = {"width": 390, "height": 844}


def _synthetic_extension_cases(first_n: int, max_n: int) -> list[bundle_builder.CaseGeometry]:
    """Build deterministic `first_n..max_n` cases (mixed non-grid + canonical grid)."""
    shades = bundle_builder.canonical_grid_shades()
    house = bundle_builder.house_palette_hexes()
    tilted_color = house[14] if len(house) > 14 else "#dd87b8"
    cases: list[bundle_builder.CaseGeometry] = []
    for n in range(first_n, max_n + 1):
        k = bundle_builder.grid_side_for_n(n)
        row_first = (k - 1) * (k - 1) + 1
        if n < row_first + max(1, k // 2):
            side = k - 0.14
            squares = tuple(
                bundle_builder.SquarePoseFill(
                    cx=((i % k) + 0.5) * (side / k),
                    cy=((i // k) + 0.5) * (side / k),
                    theta_rad=(0.28 if i % 5 == 0 else 0.0),
                    fill=(tilted_color if i % 5 == 0 else shades[2]),
                )
                for i in range(n)
            )
            cases.append(
                bundle_builder.CaseGeometry(
                    n=n,
                    side=side,
                    squares=squares,
                    credit=f"Verified test packing n={n}",
                    has_original=False,
                    provisional=False,
                )
            )
        else:
            cases.append(
                bundle_builder.CaseGeometry(
                    n=n,
                    side=float(k),
                    squares=tuple(bundle_builder.canonical_grid_squares(n, shades=shades)),
                    credit=f"Grid packing n={n}",
                    has_original=False,
                    provisional=False,
                )
            )
    return cases


@pytest.fixture(scope="module")
def rendered_n1024_site(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Any]:
    """Build a complete `1..1024` pose bundle and rendered `index.html` + `atlas.html` site."""
    root = Path(tmp_path_factory.mktemp("site-n1024-wiring"))
    bundle_dir = root / "staged-bundle"
    site_dir = root / "site"

    corpus_cases = bundle_builder.load_corpus_cases(max_n=324, workers=1)
    extension_cases = _synthetic_extension_cases(325, 1024)
    built = bundle_builder.compile_cases_to_bundle(
        [*corpus_cases, *extension_cases],
        primary_shard_max_n=324,
    )
    bundle_builder.write_pose_bundle(built, bundle_dir)

    resolved = render_overview.resolve_pose_bundle(
        pose_bundle_dir=bundle_dir,
        available_max_n=1024,
    )
    assert resolved.available_max_n == 1024
    assert resolved.default_max_n is None
    assert resolved.pose_bundle_url == "atlas-data/"
    assert resolved.files is not None

    index = render_overview.overview_page(
        available_max_n=resolved.available_max_n,
        default_max_n=resolved.default_max_n,
        pose_bundle=resolved.pose_bundle_url,
    )
    atlas = render_overview.atlas_page(
        available_max_n=resolved.available_max_n,
        default_max_n=resolved.default_max_n,
        pose_bundle=resolved.pose_bundle_url,
    )
    render_overview.write_site(site_dir, [index, atlas], pose_bundle_files=resolved.files)

    return {
        "bundle_dir": bundle_dir,
        "site_dir": site_dir,
        "bundle": built,
        "index_html": (site_dir / "index.html").read_text(encoding="utf-8"),
        "atlas_html": (site_dir / "atlas.html").read_text(encoding="utf-8"),
    }


@pytest.fixture(scope="module")
def wiring_browser() -> Iterator[Any]:
    """Shared headless Chromium browser via `SQPACK_CHROMIUM` discovery."""
    with site_browser.api().sync_playwright() as driver:
        browser = site_browser.launch(driver)
        try:
            yield browser
        finally:
            browser.close()


def test_default_render_overview_preserves_324_baseline() -> None:
    """Omitting pose-bundle/horizon flags preserves exact `1..324` HTML and scripts."""
    resolved = render_overview.resolve_pose_bundle()
    assert resolved == render_overview.ResolvedPoseBundle(
        available_max_n=None,
        default_max_n=None,
        pose_bundle_url=None,
        files=None,
    )

    for page in (render_overview.overview_page(), render_overview.atlas_page()):
        assert "atlas-canvas." not in page.html
        assert "data-atlas-pose-bundle" not in page.html
        assert "data-atlas-ranges" not in page.html
        assert "data-atlas-available-max-n" not in page.html
        assert 'data-atlas-max-n="324"' in page.html
        assert re.search(r'src="assets/js/atlas-view\.[0-9a-f]{16}\.js"', page.html)
        assert re.search(r'src="assets/js/atlas-grid\.[0-9a-f]{16}\.js"', page.html)


def test_render_overview_n1024_wiring_assets_markup_and_script_inventory(
    rendered_n1024_site: dict[str, Any],
    tmp_path: Path,
) -> None:
    site_dir: Path = rendered_n1024_site["site_dir"]
    bundle_dir: Path = rendered_n1024_site["bundle_dir"]
    built: bundle_builder.BuiltBundle = rendered_n1024_site["bundle"]

    # 1. `atlas-data/` receives byte-identical meta.json and both split binary shards.
    atlas_data = site_dir / "atlas-data"
    expected_files = ("meta.json", "poses-1-324.bin", "poses-325-1024.bin")
    for name in expected_files:
        target = atlas_data / name
        assert target.is_file(), f"missing {target}"
        assert target.read_bytes() == built.files[name]
    assert render_overview.stale_pose_bundle_files(site_dir, built.files) == []

    # 2. Both index.html and atlas.html link atlas-view -> atlas-canvas -> atlas-grid in order
    #    and carry Range (1-324 | 1-1024) controls + `data-atlas-pose-bundle="atlas-data/"`.
    for page_name, html_text in (
        ("index.html", rendered_n1024_site["index_html"]),
        ("atlas.html", rendered_n1024_site["atlas_html"]),
    ):
        view_m = re.search(r'src="assets/js/atlas-view\.[0-9a-f]{16}\.js"', html_text)
        canvas_m = re.search(r'src="assets/js/atlas-canvas\.[0-9a-f]{16}\.js"', html_text)
        grid_m = re.search(r'src="assets/js/atlas-grid\.[0-9a-f]{16}\.js"', html_text)
        assert view_m is not None, f"{page_name}: missing atlas-view script"
        assert canvas_m is not None, f"{page_name}: missing atlas-canvas script"
        assert grid_m is not None, f"{page_name}: missing atlas-grid script"
        assert view_m.start() < canvas_m.start() < grid_m.start(), (
            f"{page_name}: script order must be atlas-view -> atlas-canvas -> atlas-grid"
        )

        assert 'data-atlas-pose-bundle="atlas-data/"' in html_text, page_name
        assert 'data-atlas-max-n="1024"' in html_text, page_name
        assert 'data-atlas-default-max-n="1024"' in html_text, page_name
        assert 'data-atlas-available-max-n="1024"' in html_text, page_name
        assert "data-atlas-ranges" in html_text, page_name
        assert 'data-atlas-range-tab="324" aria-selected="false"' in html_text, page_name
        assert 'data-atlas-range-tab="1024" aria-selected="true"' in html_text, page_name
        assert ">1\u2013324</button>" in html_text, page_name
        assert ">1\u20131024</button>" in html_text, page_name

    # 3. `check_site_scripts` passes cleanly with zero failures and classifies `atlas-canvas`.
    declarations, failures = check_site_scripts.inventory(site_dir)
    assert failures == []
    assert any(
        "atlas-canvas." in record.source and record.category == "input-response"
        for record in declarations
    )

    # 4. `--default-max-n 324` selects `1-324` initially while keeping `1-1024` selectable.
    flipped_atlas = render_overview.atlas_page(
        available_max_n=1024,
        default_max_n=324,
        pose_bundle="atlas-data/",
    )
    assert 'data-atlas-max-n="324"' in flipped_atlas.html
    assert 'data-atlas-range-tab="324" aria-selected="true"' in flipped_atlas.html
    assert 'data-atlas-range-tab="1024" aria-selected="false"' in flipped_atlas.html

    # 5. `resolve_pose_bundle` infers available_max_n from meta.json and rejects invalid combos.
    inferred = render_overview.resolve_pose_bundle(pose_bundle_dir=bundle_dir)
    assert inferred.available_max_n == 1024
    assert inferred.pose_bundle_url == "atlas-data/"

    with pytest.raises(ValueError, match="exceeds pose bundle max_n"):
        render_overview.resolve_pose_bundle(pose_bundle_dir=bundle_dir, available_max_n=2048)
    with pytest.raises(ValueError, match="cannot combine"):
        render_overview.resolve_pose_bundle(pose_bundle_dir=bundle_dir, build_pose_bundle=True)

    # 6. `write_site` with `pose_bundle_dir=` copies cleanly and prunes stale shard files.
    copy_dir = tmp_path / "copied-site"
    stale_dir = copy_dir / "atlas-data"
    stale_dir.mkdir(parents=True)
    stale_shard = stale_dir / "poses-999-1000.bin"
    stale_shard.write_bytes(b"stale")
    render_overview.write_site(copy_dir, [flipped_atlas], pose_bundle_dir=bundle_dir)
    assert not stale_shard.exists()
    assert (stale_dir / "meta.json").read_bytes() == built.files["meta.json"]
    assert (stale_dir / "poses-325-1024.bin").read_bytes() == built.files["poses-325-1024.bin"]


@pytest.mark.parametrize("as_pages", [False, True])
def test_preview_site_serves_atlas_pose_bundle_mime_types(
    rendered_n1024_site: dict[str, Any],
    *,
    as_pages: bool,
) -> None:
    """`preview_site.serve` serves `.bin` as `application/octet-stream` and `.json` cleanly."""
    site_dir: Path = rendered_n1024_site["site_dir"]
    built: bundle_builder.BuiltBundle = rendered_n1024_site["bundle"]
    server = preview_site.serve(site_dir, 0, as_pages=as_pages)
    try:
        base = f"http://127.0.0.1:{server.server_port}"
        with urllib.request.urlopen(f"{base}/atlas-data/meta.json") as resp:
            assert resp.status == 200
            assert resp.headers.get_content_type() == "application/json"
            payload = resp.read()
            parsed = json.loads(payload.decode("utf-8"))
            assert parsed["max_n"] == 1024

        for shard_name in ("poses-1-324.bin", "poses-325-1024.bin"):
            with urllib.request.urlopen(f"{base}/atlas-data/{shard_name}") as resp:
                assert resp.status == 200
                assert resp.headers.get_content_type() == "application/octet-stream"
                assert resp.read() == built.files[shard_name]
    finally:
        server.shutdown()
        server.server_close()


@pytest.mark.parametrize("page_name", ["index.html", "atlas.html"])
def test_live_chromium_rendered_pages_mount_canvas_and_toggle_range(
    rendered_n1024_site: dict[str, Any],
    wiring_browser: Any,
    page_name: str,
) -> None:
    """Rendered `index.html` and `atlas.html` mount `SiteAtlasCanvas` and switch ranges."""
    site_dir: Path = rendered_n1024_site["site_dir"]
    server = preview_site.serve(site_dir, 0)
    try:
        url = f"http://127.0.0.1:{server.server_port}/{page_name}"
        page = wiring_browser.new_page(viewport=DESKTOP)
        errors: list[str] = []
        shard_requests: list[str] = []
        fallback_svg_requests: list[str] = []

        def on_console(msg: Any) -> None:
            if msg.type == "error":
                errors.append(f"console.error: {msg.text}")

        def on_pageerror(err: Any) -> None:
            errors.append(f"pageerror: {err}")

        def on_request(req: Any) -> None:
            req_url = str(req.url)
            if "/atlas-data/poses-" in req_url and req_url.endswith(".bin"):
                shard_requests.append(req_url.rsplit("/", 1)[-1])
            elif re.search(r"/atlas/(?:regularized|house)/n-\d+\.svg(?:$|\?)", req_url):
                fallback_svg_requests.append(req_url)

        page.on("console", on_console)
        page.on("pageerror", on_pageerror)
        page.on("request", on_request)

        try:
            page.goto(url, wait_until="load")
            ready_grid = page.locator('[data-atlas-grid][data-atlas-canvas-ready="true"]')
            ready_grid.wait_for(state="attached", timeout=15_000)

            canvas = page.locator("canvas.site-atlas-canvas")
            canvas.scroll_into_view_if_needed()
            assert canvas.is_visible()

            ranges = page.locator("[data-atlas-ranges]")
            assert ranges.is_visible()
            tab_324 = page.locator('[data-atlas-range-tab="324"]')
            tab_1024 = page.locator('[data-atlas-range-tab="1024"]')
            assert tab_1024.get_attribute("aria-selected") == "true"
            assert tab_324.get_attribute("aria-selected") == "false"

            page.wait_for_timeout(150)
            info_1024 = page.evaluate(INSPECT)
            assert info_1024 is not None
            assert info_1024["state"]["maxN"] == 1024
            assert info_1024["state"]["availableMaxN"] == 1024
            assert info_1024["state"]["loadedShards"] == [0, 1]
            assert "poses-1-324.bin" in shard_requests
            assert shard_requests.count("poses-325-1024.bin") == 1
            assert fallback_svg_requests == [], (
                f"{page_name} unexpectedly fetched fallback SVGs: {fallback_svg_requests[:5]}"
            )
            assert info_1024["nonBlankPixels"] > 0
            assert info_1024["coloredPixels"] > 0

            # Switch to `1-324` via the Range tab button.
            tab_324.click()
            page.locator('[data-atlas-grid][data-atlas-max-n="324"]').wait_for(
                state="attached", timeout=10_000
            )
            page.wait_for_timeout(200)

            assert tab_324.get_attribute("aria-selected") == "true"
            assert tab_1024.get_attribute("aria-selected") == "false"
            if page_name == "atlas.html":
                assert "max-n=324" in page.url

            info_324 = page.evaluate(INSPECT)
            assert info_324 is not None
            assert info_324["state"]["maxN"] == 324
            assert info_324["nonBlankPixels"] > 0
            assert info_324["coloredPixels"] > 0

            # Switch back to `1-1024` and verify cached shard 1 is not re-fetched.
            tab_1024.click()
            page.locator('[data-atlas-grid][data-atlas-max-n="1024"]').wait_for(
                state="attached", timeout=10_000
            )
            page.wait_for_timeout(150)

            assert tab_1024.get_attribute("aria-selected") == "true"
            assert tab_324.get_attribute("aria-selected") == "false"
            if page_name == "atlas.html":
                assert "max-n=" not in page.url
            info_back = page.evaluate(INSPECT)
            assert info_back is not None
            assert info_back["state"]["maxN"] == 1024
            assert shard_requests.count("poses-325-1024.bin") == 1
            assert fallback_svg_requests == []

            assert errors == [], f"{page_name} reported browser errors: {errors}"
        finally:
            page.close()
    finally:
        server.shutdown()
        server.server_close()


def test_atlas_canvas_sticky_scroll_and_dark_to_light_repaint(
    rendered_n1024_site: dict[str, Any],
    wiring_browser: Any,
) -> None:
    """Scrolling through `atlas.html?max-n=1024` keeps the sticky canvas pinned to the viewport
    past row 40 all the way to the bottom, and switching Dark -> Light immediately repaints
    cached tiles with pure white backgrounds instead of stale dark fills."""
    theme_scroll = probe(PROBES, "atlas_canvas_renderer/theme_scroll_check")
    site_dir: Path = rendered_n1024_site["site_dir"]
    server = preview_site.serve(site_dir, 0)
    try:
        url = f"http://127.0.0.1:{server.server_port}/atlas.html?max-n=1024"
        ctx = wiring_browser.new_context(viewport=DESKTOP, color_scheme="dark")
        try:
            page = ctx.new_page()
            errors: list[str] = []
            page.on("pageerror", lambda err: errors.append(f"pageerror: {err}"))
            page.on(
                "console",
                lambda msg: (
                    errors.append(f"console.error: {msg.text}") if msg.type == "error" else None
                ),
            )
            page.goto(url, wait_until="load")
            page.locator('[data-atlas-grid][data-atlas-canvas-ready="true"]').wait_for(
                state="attached", timeout=15_000
            )
            page.wait_for_timeout(300)

            # Switch from dark OS theme to explicit light theme via the site theme menu.
            page.locator(".site-theme-button").click()
            page.locator('[data-theme-choice="light"]').click()
            page.wait_for_timeout(300)
            at_top = page.evaluate(theme_scroll, 0)
            assert at_top is not None
            assert at_top["resolvedTheme"] == "light"
            assert at_top["whitePx"] > 1000
            assert at_top["darkPx"] < at_top["whitePx"] * 0.1

            # Scroll deep into the 1..1024 triangle runway; sticky stage must stay pinned.
            for scroll_y in (1500, 3000):
                # Trigger scroll & give the 6ms/frame raster pump a moment to finish
                # rasterizing newly visible tiles before sampling white vs dark pixels.
                page.evaluate(theme_scroll, scroll_y)
                page.wait_for_timeout(200)
                mid = page.evaluate(theme_scroll, scroll_y)
                assert mid is not None
                assert mid["stageTop"] == 0, f"sticky stage unpinned at scrollY={scroll_y}"
                assert mid["canvasBottom"] >= 850
                assert mid["visibleCount"] > 10
                assert mid["whitePx"] > 500
                assert mid["darkPx"] < mid["whitePx"] * 0.2, (scroll_y, mid)

            assert errors == [], f"browser errors during scroll/theme check: {errors}"
        finally:
            ctx.close()
    finally:
        server.shutdown()
        server.server_close()


def test_homepage_n1024_progressive_two_stage_load_and_sticky_scroll(
    rendered_n1024_site: dict[str, Any],
    wiring_browser: Any,
) -> None:
    """Homepage `index.html` paints rows 1..18 crisply from shard 0 before shard 1 arrives,
    fetches zero fallback SVG `<img>` files, and scrolls cleanly past row 32 into News."""
    site_dir: Path = rendered_n1024_site["site_dir"]
    server = preview_site.serve(site_dir, 0, as_pages=True)
    try:
        url = f"http://127.0.0.1:{server.server_port}/index.html"
        page = wiring_browser.new_page(viewport=DESKTOP)
        errors: list[str] = []
        fallback_svgs: list[str] = []
        held_routes: list[Any] = []

        page.on("pageerror", lambda err: errors.append(f"pageerror: {err}"))
        page.on(
            "console",
            lambda msg: (
                errors.append(f"console.error: {msg.text}") if msg.type == "error" else None
            ),
        )
        page.on(
            "request",
            lambda req: (
                fallback_svgs.append(str(req.url))
                if re.search(r"/atlas/(?:regularized|house)/n-\d+\.svg(?:$|\?)", str(req.url))
                else None
            ),
        )

        def hold_route(route: Any) -> None:
            held_routes.append(route)

        # Hold extended shard 1 (`poses-325-1024.bin`) until after Stage 1 paint is verified.
        page.route("**/poses-325-1024.bin", hold_route)

        try:
            page.goto(url, wait_until="domcontentloaded")
            page.locator('[data-atlas-grid][data-atlas-canvas-stage="primary"]').wait_for(
                state="attached", timeout=15_000
            )
            page.wait_for_timeout(150)

            stage1 = page.evaluate(INSPECT)
            assert stage1 is not None
            assert stage1["state"]["maxN"] == 1024
            assert stage1["state"]["loadedShards"] == [0]
            assert stage1["nonBlankPixels"] > 0
            assert stage1["coloredPixels"] > 0
            assert fallback_svgs == [], f"fallback SVGs fetched during Stage 1: {fallback_svgs}"

            # Release shard 1 and verify Stage 2 completes cleanly.
            assert len(held_routes) == 1
            held_routes.pop().continue_()
            page.locator('[data-atlas-grid][data-atlas-canvas-ready="true"]').wait_for(
                state="attached", timeout=15_000
            )
            page.wait_for_timeout(150)
            stage2 = page.evaluate(INSPECT)
            assert stage2 is not None
            assert stage2["state"]["loadedShards"] == [0, 1]
            assert fallback_svgs == []

            # Sweep the full homepage runway from Hero through row 32 into News below.
            scroll = measure_homepage_n1024.evaluate_scroll_and_layout(page, steps=36)
            assert scroll["unpinnedInRunwayCount"] == 0, scroll["unpinnedExamples"]
            assert scroll["reachedCase1024"] is True
            assert scroll["anyOverlapBelowAtlas"] is False
            assert scroll["newsVisibleAtScroll"] is True
            assert scroll["stageUnpinnedBelowAtlas"] is True
            assert scroll["p95WorkMs"] < 50.0, scroll

            assert errors == [], f"homepage n=1024 browser errors: {errors}"
        finally:
            page.close()
    finally:
        server.shutdown()
        server.server_close()


def test_mobile_n1024_follow_arc_and_light_dark_frame_parity(
    rendered_n1024_site: dict[str, Any],
    wiring_browser: Any,
) -> None:
    """Rendered `atlas.html?max-n=1024` renders equal gray/container outer frame stroke
    widths flush at bottom-left in both Light and Dark themes (DPR 2), and mobile 390x844
    scroll-follow reaches the extra XS zoom-out tier cleanly."""
    site_dir: Path = rendered_n1024_site["site_dir"]
    server = preview_site.serve(site_dir, 0)
    side_5 = 2.0 + math.sqrt(0.5)
    try:
        base = f"http://127.0.0.1:{server.server_port}"

        # 1. Verify equal frame stroke width & flush bottom-left alignment in Light & Dark.
        for scheme in ("light", "dark"):
            ctx = wiring_browser.new_context(
                viewport=DESKTOP,
                color_scheme=scheme,
                device_scale_factor=2.0,
            )
            try:
                page = ctx.new_page()
                errors: list[str] = []

                def on_pageerror(err: Any, bucket: list[str] = errors) -> None:
                    bucket.append(f"pageerror: {err}")

                def on_console(msg: Any, bucket: list[str] = errors) -> None:
                    if msg.type == "error":
                        bucket.append(f"console.error: {msg.text}")

                page.on("pageerror", on_pageerror)
                page.on("console", on_console)
                page.goto(
                    f"{base}/atlas.html?max-n=1024&size=large&scale=row",
                    wait_until="load",
                )
                page.locator('[data-atlas-grid][data-atlas-canvas-ready="true"]').wait_for(
                    state="attached", timeout=15_000
                )
                page.evaluate(ACTION, {"kind": "scrollToCase", "n": 5})
                audit = page.evaluate(FRAME_AUDIT, {"n": 5, "side": side_5})
                assert audit is not None
                assert audit["topWidthDiffCss"] < 0.2, (scheme, audit)
                assert audit["leftWidthDiffCss"] < 0.2, (scheme, audit)
                assert audit["bottomWidthDiffCss"] < 0.2, (scheme, audit)
                assert audit["leftEdgeAlignDiffCss"] < 0.25, (scheme, audit)
                assert audit["bottomEdgeAlignDiffCss"] < 0.25, (scheme, audit)
                assert errors == [], (scheme, errors)
            finally:
                ctx.close()

        # 2. Verify real rendered mobile 390x844 follow arc zooms to extra XS tier at n=1024.
        mobile_page = wiring_browser.new_page(viewport=MOBILE)
        mobile_errors: list[str] = []

        def on_mobile_pageerror(err: Any) -> None:
            mobile_errors.append(f"pageerror: {err}")

        def on_mobile_console(msg: Any) -> None:
            if msg.type == "error":
                mobile_errors.append(f"console.error: {msg.text}")

        mobile_page.on("pageerror", on_mobile_pageerror)
        mobile_page.on("console", on_mobile_console)
        try:
            mobile_page.goto(f"{base}/atlas.html?max-n=1024", wait_until="load")
            mobile_page.locator('[data-atlas-grid][data-atlas-canvas-ready="true"]').wait_for(
                state="attached", timeout=15_000
            )
            bench = mobile_page.evaluate(BENCHMARK_FOLLOW, {"steps": 36})
            assert bench["minZoom"] < 0.22, bench
            assert bench["maxZoom"] > 0.85, bench
            assert bench["canvasWidth"] <= MOBILE["width"] * 2 + 4
            assert bench["canvasHeight"] <= MOBILE["height"] * 2 + 4
            assert mobile_errors == [], mobile_errors
        finally:
            mobile_page.close()
    finally:
        server.shutdown()
        server.server_close()


@pytest.mark.parametrize("width", [390, 1280])
def test_the_tiles_keep_a_window_of_room_before_the_canvas_is_mounted(
    rendered_n1024_site: dict[str, Any], wiring_browser: Any, width: int
) -> None:
    """Nothing after the atlas stands in the window before its canvas does (think-pusk).

    With scripting on and a pose bundle declared the static rows are out of layout, so
    the tiles' box was empty until `atlas-canvas.js` mounted its stage: a frame painted
    before that showed the footer under the controls, and the mount pushed it out of
    the window. Refusing the atlas's scripts holds the page at that first frame. Once
    the canvas has drawn, the box is exactly as tall as the canvas makes it.
    """
    server = preview_site.serve(rendered_n1024_site["site_dir"], 0, as_pages=True)
    try:
        address = f"http://127.0.0.1:{server.server_port}/atlas.html"
        context = wiring_browser.new_context(viewport={"width": width, "height": 900})
        try:
            context.route("**/atlas-*.js", lambda route: route.abort())
            page = context.new_page()
            page.goto(address, wait_until="load")
            assert page.locator(".site-atlas-canvas-host").count() == 0
            cells = page.locator(".site-atlas-cells").bounding_box()
            footer = page.locator("footer.kpress-site-footer").bounding_box()
            assert cells is not None
            assert footer is not None
            assert cells["height"] >= 900
            assert footer["y"] >= 900
        finally:
            context.close()
        page = wiring_browser.new_page(viewport={"width": width, "height": 900})
        try:
            page.goto(address, wait_until="load")
            page.locator("[data-atlas-grid][data-atlas-canvas-ready]").wait_for(
                state="attached", timeout=15_000
            )
            cells = page.locator(".site-atlas-cells").bounding_box()
            host = page.locator(".site-atlas-canvas-host").bounding_box()
            assert cells is not None
            assert host is not None
            assert cells["height"] == host["height"]
        finally:
            page.close()
    finally:
        server.shutdown()
        server.server_close()
