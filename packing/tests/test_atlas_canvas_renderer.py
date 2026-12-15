"""Live Chromium verification and 60fps benchmark for the Phase 4 Canvas 2D Atlas Renderer.

Exercises `packing/devtools/overview/atlas-canvas.js` against a real `SQPB` v1 binary pose
bundle compiled by `devtools.build_atlas_pose_bundle` (live corpus `1..324` plus `evand`
preview `325..1024` when present locally, or synthetic `325..1024` fallback in CI), served
over HTTP alongside the unmodified `atlas-view.js`, `article-loader.js`, and
`case-popover.js` scripts.

Verifies:
- Non-blank colored packing rendering with zero console errors or page exceptions.
- Strict viewport-sized DPR-aware `<canvas>` backing store even at `n = 1024` XL.
- Lazy loading of `poses-325-1024.bin` strictly on `324 -> 1024` expansion (never at `324`,
  never re-fetched after `1024 -> 324 -> 1024`).
- O(1) hit-test click opening exact case records (`n = 11`, `n = 324`, `n = 1024`) through
  the real `case-popover.js` overlay plus keyboard roving-focus navigation.
- Mode switches across `Regularized <-> Original`, `Grid <-> Triangle`, `S/M/L/XL`,
  `Row/Fixed/Global`, and scroll-follow.
- Live Chromium frame-time benchmark (avg/p95 ms) for scroll-follow and Grid<->Triangle
  FLIP transitions at both `n = 324` and `n = 1024`.
"""

from __future__ import annotations

import math
import shutil
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from devtools import build_atlas_pose_bundle as bundle_builder
from devtools import preview_site
from sqpack.probes import probe
from tests import site_browser

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
OVERVIEW_DIR = ROOT / "devtools" / "overview"
EVAND_PREVIEW_DIR = REPO / "attic" / "evand-square-packing" / "site" / "www" / "data"

PROBES = Path(__file__).resolve().parent / "probes"
MOUNT = probe(PROBES, "atlas_canvas_renderer/mount")
INSPECT = probe(PROBES, "atlas_canvas_renderer/inspect")
ACTION = probe(PROBES, "atlas_canvas_renderer/action")
BENCHMARK_FOLLOW = probe(PROBES, "atlas_canvas_renderer/benchmark_follow")
BENCHMARK_FLIP = probe(PROBES, "atlas_canvas_renderer/benchmark_flip")
FRAME_AUDIT = probe(PROBES, "atlas_canvas_renderer/frame_audit")

DESKTOP = {"width": 1280, "height": 900}
MOBILE = {"width": 390, "height": 844}
POPOVER_CASES = (11, 324, 1024)

HARNESS_HTML = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Atlas Canvas 2D Renderer Harness</title>
  <style>
    :root {
      --kpress-doc-bg: #ffffff;
      --kpress-doc-text: #17202a;
      --kpress-doc-muted: #5b6570;
      --kpress-doc-accent: #0b5fff;
      --kpress-font-sans: system-ui, -apple-system, "Segoe UI", sans-serif;
      --site-wash: rgba(15, 23, 42, 0.08);
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      padding: 0;
      background: var(--kpress-doc-bg);
      color: var(--kpress-doc-text);
      font-family: var(--kpress-font-sans);
    }
    .site-atlas-grid {
      --site-atlas-cell-min: 6.4rem;
      --site-atlas-reference-gap: 0.5rem;
      --site-atlas-cell-padding: 0.3rem;
      --site-atlas-reference-ink: #9ca3af;
      --site-atlas-scale-small: 0.667;
      --site-atlas-scale-medium: 1;
      --site-atlas-scale-large: 1.5;
      --site-atlas-scale-xlarge: 2.25;
      --site-atlas-follow-across: 0.333;
      --site-atlas-follow-number: 2.4rem;
      --site-atlas-follow-number-least: 0.65rem;
      --site-atlas-move-duration: 240ms;
      width: 100%;
      position: relative;
    }
    .site-atlas-controls {
      display: flex;
      flex-wrap: wrap;
      gap: 0.5rem 1.25rem;
      padding: 0.5rem 1rem;
    }
    .site-atlas-cells {
      width: 100%;
    }
    .site-popover {
      max-width: 32rem;
      padding: 1rem;
      border: 1px solid #cbd5e1;
      background: #ffffff;
      color: #17202a;
    }
  </style>
</head>
<body class="site-page">
  <section
    class="site-atlas-grid"
    data-atlas-grid
    data-atlas-view="triangle"
    data-atlas-size="medium"
    data-atlas-scale="row"
    data-atlas-drawing="regularized"
    data-atlas-max-n="324"
  >
    <div class="site-atlas-controls">
      <div role="tablist" data-atlas-views>
        <button role="tab" type="button" data-atlas-tab="triangle" aria-selected="true">
          Triangle
        </button>
        <button role="tab" type="button" data-atlas-tab="grid" aria-selected="false">
          Grid
        </button>
      </div>
      <div role="tablist" data-atlas-sizes>
        <button role="tab" type="button" data-atlas-size-tab="small" aria-selected="false">
          S
        </button>
        <button role="tab" type="button" data-atlas-size-tab="medium" aria-selected="true">
          M
        </button>
        <button role="tab" type="button" data-atlas-size-tab="large" aria-selected="false">
          L
        </button>
        <button role="tab" type="button" data-atlas-size-tab="xlarge" aria-selected="false">
          XL
        </button>
      </div>
      <div role="tablist" data-atlas-scales>
        <button role="tab" type="button" data-atlas-scale-tab="row" aria-selected="true">
          Row
        </button>
        <button role="tab" type="button" data-atlas-scale-tab="fixed" aria-selected="false">
          Fixed
        </button>
        <button role="tab" type="button" data-atlas-scale-tab="global" aria-selected="false">
          Global
        </button>
      </div>
      <div role="tablist" data-atlas-drawings>
        <button
          role="tab"
          type="button"
          data-atlas-drawing-tab="regularized"
          aria-selected="true"
        >
          Regularized
        </button>
        <button
          role="tab"
          type="button"
          data-atlas-drawing-tab="original"
          aria-selected="false"
        >
          Original
        </button>
      </div>
      <div role="tablist" data-atlas-ranges>
        <button role="tab" type="button" data-atlas-range-tab="324" aria-selected="true">
          1-324
        </button>
        <button role="tab" type="button" data-atlas-range-tab="1024" aria-selected="false">
          1-1024
        </button>
      </div>
    </div>
    <div class="site-atlas-cells" data-atlas-max-n="324"></div>
  </section>

  <div id="pop-case" class="site-popover" data-case-popover popover="auto">
    <button
      type="button"
      class="site-popover-close"
      popovertarget="pop-case"
      popovertargetaction="hide"
    >
      Close
    </button>
    <a data-case-open href="#">Open case</a>
    <a data-case-frontier href="#">Frontier</a>
    <a data-case-atlas href="#">Atlas</a>
    <div data-case-body></div>
  </div>

  <script src="js/article-loader.js"></script>
  <script src="js/case-popover.js"></script>
  <script src="js/atlas-view.js"></script>
  <script src="js/atlas-canvas.js"></script>
</body>
</html>
"""


def _case_article_html(n: int) -> str:
    """Minimal canonical case document matching `case-popover.js` selector."""
    return (
        "<!doctype html>\n"
        '<html lang="en"><head><meta charset="utf-8">'
        f"<title>Case n = {n}</title></head><body>"
        f'<article class="site-case" data-case="{n}">'
        f"<h1>Packing of {n} unit squares</h1>"
        f"<p>Test case fixture for n = {n}.</p>"
        "</article></body></html>\n"
    )


def _synthetic_extension_cases(first_n: int, max_n: int) -> list[bundle_builder.CaseGeometry]:
    """Build synthetic `first_n..max_n` cases when `attic/evand-square-packing` is absent."""
    shades = bundle_builder.canonical_grid_shades()
    house = bundle_builder.house_palette_hexes()
    tilted_color = house[14] if len(house) > 14 else "#dd87b8"
    cases: list[bundle_builder.CaseGeometry] = []
    for n in range(first_n, max_n + 1):
        k = bundle_builder.grid_side_for_n(n)
        row_first = (k - 1) * (k - 1) + 1
        # First ~35% of each row uses non-grid tilted poses; tail uses canonical grid.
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
                    credit=f"Synthetic CI preview n={n}",
                    has_original=False,
                    provisional=True,
                )
            )
        else:
            grid_squares = tuple(bundle_builder.canonical_grid_squares(n, shades=shades))
            cases.append(
                bundle_builder.CaseGeometry(
                    n=n,
                    side=float(k),
                    squares=grid_squares,
                    credit=f"Synthetic CI grid n={n}",
                    has_original=False,
                    provisional=True,
                )
            )
    return cases


def _build_test_bundle() -> tuple[bundle_builder.BuiltBundle, str]:
    """Compile a 1..1024 bundle using live corpus plus evand preview or synthetic fallback."""
    if (EVAND_PREVIEW_DIR / "frontier.json").is_file():
        bundle = bundle_builder.build_pose_bundle(
            max_n=1024,
            preview_evand=EVAND_PREVIEW_DIR,
            workers=1,
        )
        return bundle, "evand-preview"
    corpus_cases = bundle_builder.load_corpus_cases(max_n=324, workers=1)
    extension = _synthetic_extension_cases(325, 1024)
    bundle = bundle_builder.compile_cases_to_bundle(
        [*corpus_cases, *extension],
        primary_shard_max_n=324,
    )
    return bundle, "synthetic-ci"


@pytest.fixture(scope="module")
def canvas_browser() -> Iterator[Any]:
    """Shared headless Chromium browser for the Canvas 2D renderer suite."""
    with site_browser.api().sync_playwright() as driver:
        browser = site_browser.launch(driver)
        try:
            yield browser
        finally:
            browser.close()


@pytest.fixture(scope="module")
def harness_site(tmp_path_factory: pytest.TempPathFactory) -> Iterator[dict[str, Any]]:
    """Serve the 1..1024 pose bundle, JS modules, popover fixtures, and harness page."""
    root = Path(tmp_path_factory.mktemp("atlas-canvas-harness"))
    bundle, source_kind = _build_test_bundle()
    poses_dir = root / "poses"
    bundle_builder.write_pose_bundle(bundle, poses_dir)

    js_dir = root / "js"
    js_dir.mkdir(parents=True, exist_ok=True)
    for name in ("article-loader.js", "case-popover.js", "atlas-view.js", "atlas-canvas.js"):
        shutil.copyfile(OVERVIEW_DIR / name, js_dir / name)

    cases_dir = root / "cases"
    cases_dir.mkdir(parents=True, exist_ok=True)
    for n in POPOVER_CASES:
        (cases_dir / f"{n}.html").write_text(_case_article_html(n), encoding="utf-8")

    (root / "index.html").write_text(HARNESS_HTML, encoding="utf-8")

    server = preview_site.serve(root, 0)
    try:
        yield {
            "url": f"http://127.0.0.1:{server.server_port}/",
            "bundle_meta": bundle.meta,
            "source_kind": source_kind,
            "shard0_bytes": len(bundle.files["poses-1-324.bin"]),
            "shard1_bytes": len(bundle.files["poses-325-1024.bin"]),
        }
    finally:
        server.shutdown()
        server.server_close()


def _open_harness(
    browser: Any,
    base_url: str,
    mount_options: dict[str, Any],
    *,
    viewport: dict[str, int] | None = None,
    device_scale_factor: float = 1.0,
) -> tuple[Any, list[str], list[str]]:
    """Open a harness page, attach error/request listeners, and mount the canvas."""
    page = browser.new_page(
        viewport=viewport or DESKTOP,
        device_scale_factor=device_scale_factor,
    )
    errors: list[str] = []
    shard_requests: list[str] = []

    def on_console(msg: Any) -> None:
        if msg.type == "error":
            errors.append(f"console.error: {msg.text}")

    def on_pageerror(err: Any) -> None:
        errors.append(f"pageerror: {err}")

    def on_request(req: Any) -> None:
        url = str(req.url)
        if "/poses/poses-" in url and url.endswith(".bin"):
            shard_requests.append(url.rsplit("/", 1)[-1])

    page.on("console", on_console)
    page.on("pageerror", on_pageerror)
    page.on("request", on_request)

    page.goto(base_url, wait_until="load")
    page.evaluate(MOUNT, {"bundleUrl": "poses/", **mount_options})
    return page, errors, shard_requests


def test_canvas_renders_non_blank_packing_and_caps_backing_store_at_viewport(
    canvas_browser: Any,
    harness_site: dict[str, Any],
) -> None:
    """Canvas draws colored packings and stays viewport-sized even at n=1024 XL."""
    page, errors, _ = _open_harness(
        canvas_browser,
        harness_site["url"],
        {
            "initialMaxN": 324,
            "initialView": "triangle",
            "initialSize": "xlarge",
            "follow": False,
        },
    )
    try:
        report_324 = page.evaluate(INSPECT)
        assert report_324 is not None
        assert report_324["nonBlankPixels"] > 80
        assert report_324["coloredPixels"] > 30
        assert report_324["distinctColorBuckets"] >= 2

        vp = report_324["viewport"]
        dpr = vp["dpr"]
        assert report_324["state"]["canvasWidth"] <= math.ceil(vp["innerWidth"] * dpr) + 2
        assert report_324["state"]["canvasHeight"] <= math.ceil(vp["innerHeight"] * dpr) + 2

        # Expand to worst-case n = 1024 at XL (63 cols x 32 rows, >13,000px virtual world).
        page.evaluate(ACTION, {"kind": "setMaxN", "maxN": 1024})
        page.evaluate(ACTION, {"kind": "scrollToCase", "n": 1000})
        report_1024 = page.evaluate(INSPECT)
        assert report_1024 is not None
        assert report_1024["state"]["maxN"] == 1024
        assert report_1024["state"]["size"] == "xlarge"
        assert report_1024["state"]["canvasWidth"] <= math.ceil(vp["innerWidth"] * dpr) + 2
        assert report_1024["state"]["canvasHeight"] <= math.ceil(vp["innerHeight"] * dpr) + 2
        assert report_1024["nonBlankPixels"] > 80
        assert report_1024["coloredPixels"] > 30
    finally:
        page.close()
    assert errors == []


def test_lazy_shard_loading_and_range_toggle_324_1024_324(
    canvas_browser: Any,
    harness_site: dict[str, Any],
) -> None:
    """Shard 1 (`poses-325-1024.bin`) fetches only on expansion past 324 and stays cached."""
    page, errors, shard_requests = _open_harness(
        canvas_browser,
        harness_site["url"],
        {
            "initialMaxN": 324,
            "initialView": "triangle",
            "initialSize": "medium",
            "follow": False,
        },
    )
    try:
        initial = page.evaluate(INSPECT)
        assert initial["state"]["maxN"] == 324
        assert initial["state"]["loadedShards"] == [0]
        assert shard_requests == ["poses-1-324.bin"]

        # Expand 324 -> 1024: lazily fetches poses-325-1024.bin once.
        page.evaluate(ACTION, {"kind": "setMaxN", "maxN": 1024})
        expanded = page.evaluate(INSPECT)
        assert expanded["state"]["maxN"] == 1024
        assert expanded["state"]["loadedShards"] == [0, 1]
        assert shard_requests == ["poses-1-324.bin", "poses-325-1024.bin"]

        # Collapse 1024 -> 324 restores exact 324 state without extra network traffic.
        page.evaluate(ACTION, {"kind": "setMaxN", "maxN": 324})
        collapsed = page.evaluate(INSPECT)
        assert collapsed["state"]["maxN"] == 324
        assert collapsed["nonBlankPixels"] > 80

        # Re-expand 324 -> 1024 reuses already-loaded shard 1 (zero duplicate fetch).
        page.evaluate(ACTION, {"kind": "setMaxN", "maxN": 1024})
        reexpanded = page.evaluate(INSPECT)
        assert reexpanded["state"]["maxN"] == 1024
        assert shard_requests == ["poses-1-324.bin", "poses-325-1024.bin"]
    finally:
        page.close()
    assert errors == []


def test_hit_test_click_opens_exact_case_popover_and_keyboard_navigation(
    canvas_browser: Any,
    harness_site: dict[str, Any],
) -> None:
    """Clicking tiles n=11, 324, and 1024 opens exact case popovers via `case-popover.js`."""
    page, errors, _ = _open_harness(
        canvas_browser,
        harness_site["url"],
        {
            "initialMaxN": 324,
            "initialView": "triangle",
            "initialSize": "medium",
            "follow": False,
            "moveDurationMs": 0,
        },
    )
    try:
        # Verify merged top row in live Chromium Canvas: n = 1 joins n = 2, 3, 4 across the
        # half-tile grid separator, right-aligned with row 3's square n = 9 below it.
        page.evaluate(ACTION, {"kind": "scrollToCase", "n": 4})
        rects = {
            n: page.evaluate(ACTION, {"kind": "screenRectForCase", "n": n})["rect"]
            for n in (1, 2, 3, 4, 5, 9)
        }
        for n in (1, 2, 3, 4, 5, 9):
            assert rects[n] is not None, n
        for n in (2, 3, 4):
            assert rects[n]["top"] == pytest.approx(rects[1]["top"], abs=0.5), rects
        assert rects[4]["right"] == pytest.approx(rects[9]["right"], abs=0.5), rects
        assert rects[5]["top"] > rects[1]["bottom"], rects
        gap_1_2 = rects[2]["left"] - rects[1]["right"]
        gap_2_3 = rects[3]["left"] - rects[2]["right"]
        assert gap_1_2 - gap_2_3 > rects[1]["width"] * 0.4, (gap_1_2, gap_2_3, rects[1])

        for target_n in (11, 324):
            page.evaluate(ACTION, {"kind": "scrollToCase", "n": target_n})
            info = page.evaluate(ACTION, {"kind": "screenRectForCase", "n": target_n})
            rect = info["rect"]
            assert rect is not None
            page.mouse.click(
                rect["left"] + rect["width"] / 2,
                rect["top"] + rect["height"] / 2,
            )
            article = page.locator(f'#pop-case article.site-case[data-case="{target_n}"]')
            site_browser.api().expect(article).to_be_visible()
            state = page.evaluate(INSPECT)
            assert state["popoverOpen"] is True
            assert state["popoverCase"] == str(target_n)
            assert state["selectedCases"][-1]["n"] == target_n
            page.keyboard.press("Escape")

        # Expand to 1024 and click n = 1024.
        page.evaluate(ACTION, {"kind": "setMaxN", "maxN": 1024})
        page.evaluate(ACTION, {"kind": "scrollToCase", "n": 1024})
        info_1024 = page.evaluate(ACTION, {"kind": "screenRectForCase", "n": 1024})
        rect_1024 = info_1024["rect"]
        assert rect_1024 is not None
        page.mouse.click(
            rect_1024["left"] + rect_1024["width"] / 2,
            rect_1024["top"] + rect_1024["height"] / 2,
        )
        article_1024 = page.locator('#pop-case article.site-case[data-case="1024"]')
        site_browser.api().expect(article_1024).to_be_visible()
        page.keyboard.press("Escape")

        # Verify keyboard roving focus (`Home`, `ArrowRight`, `Enter`) on `<canvas>`.
        page.evaluate(ACTION, {"kind": "focusCanvas"})
        page.keyboard.press("Home")
        for _ in range(10):
            page.keyboard.press("ArrowRight")
        page.keyboard.press("Enter")
        article_kb = page.locator('#pop-case article.site-case[data-case="11"]')
        site_browser.api().expect(article_kb).to_be_visible()
        kb_state = page.evaluate(INSPECT)
        assert kb_state["state"]["focusedN"] == 11
    finally:
        page.close()
    assert errors == []


def test_mode_switches_regularized_original_grid_triangle_sizes_scales_and_follow(
    canvas_browser: Any,
    harness_site: dict[str, Any],
) -> None:
    """Switching drawing, view, size, scale, and scroll-follow renders cleanly with 0 errors."""
    page, errors, _ = _open_harness(
        canvas_browser,
        harness_site["url"],
        {
            "initialMaxN": 324,
            "initialView": "triangle",
            "initialSize": "medium",
            "follow": True,
            "moveDurationMs": 80,
        },
    )
    try:
        # Scroll-follow sweep.
        page.evaluate(ACTION, {"kind": "scrollPage", "scrollY": 800})
        follow_state = page.evaluate(INSPECT)
        assert follow_state["state"]["follow"] is True
        assert follow_state["state"]["followReading"] is not None
        assert follow_state["state"]["followReading"]["zoom"] < 1.0
        assert follow_state["nonBlankPixels"] > 60

        # Grid <-> Triangle, Sizes, Scales, Regularized <-> Original.
        for req in (
            {"kind": "setView", "view": "grid"},
            {"kind": "setSize", "size": "small"},
            {"kind": "setSize", "size": "large"},
            {"kind": "setSize", "size": "xlarge"},
            {"kind": "setSize", "size": "medium"},
            {"kind": "setScale", "scale": "fixed"},
            {"kind": "setScale", "scale": "global"},
            {"kind": "setScale", "scale": "row"},
            {"kind": "setDrawing", "drawing": "original"},
            {"kind": "setDrawing", "drawing": "regularized"},
            {"kind": "setView", "view": "triangle"},
        ):
            page.evaluate(ACTION, req)
            snap = page.evaluate(INSPECT)
            assert snap["nonBlankPixels"] > 40, req
            assert snap["coloredPixels"] > 15, req
    finally:
        page.close()
    assert errors == []


def test_live_chromium_60fps_benchmark_n324_and_n1024(
    canvas_browser: Any,
    harness_site: dict[str, Any],
) -> None:
    """Measure live Chromium frame times and memory for scroll-follow and FLIP at 324 & 1024."""
    results: dict[int, dict[str, Any]] = {}
    for max_n in (324, 1024):
        page, errors, _ = _open_harness(
            canvas_browser,
            harness_site["url"],
            {
                "initialMaxN": max_n,
                "initialView": "triangle",
                "initialSize": "xlarge",
                "follow": True,
                "moveDurationMs": 240,
            },
        )
        try:
            follow_bench = page.evaluate(BENCHMARK_FOLLOW, {"steps": 45})
            flip_bench = page.evaluate(BENCHMARK_FLIP, {"cycles": 2})
        finally:
            page.close()
        assert errors == []
        results[max_n] = {"follow": follow_bench, "flip": flip_bench}

        # Backing store stays strictly viewport-sized (<= 1280*900*4*dpr^2 + margin).
        assert follow_bench["canvasWidth"] <= DESKTOP["width"] * 2 + 4
        assert follow_bench["canvasHeight"] <= DESKTOP["height"] * 2 + 4
        assert follow_bench["minZoom"] < follow_bench["maxZoom"]
        assert flip_bench["frames"] >= 4
        # Generous CI-safe upper guard while recording exact live measurements below.
        assert follow_bench["p95WorkMs"] < 50.0, follow_bench
        assert flip_bench["p95WorkMs"] < 50.0, flip_bench

    print(
        f"\n[atlas-canvas benchmark] source={harness_site['source_kind']} "
        f"shard0={harness_site['shard0_bytes']:,}B shard1={harness_site['shard1_bytes']:,}B"
    )
    for max_n in (324, 1024):
        fb = results[max_n]["follow"]
        fl = results[max_n]["flip"]
        follow_mb = fb["backingBytes"] / (1024 * 1024)
        cache_mb = fb["cacheBytes"] / (1024 * 1024)
        flip_mb = fl["backingBytes"] / (1024 * 1024)
        print(
            f"  n={max_n:4d} FOLLOW: work avg={fb['avgWorkMs']:.2f}ms "
            f"p95={fb['p95WorkMs']:.2f}ms "
            f"| rAF avg={fb['avgFrameMs']:.2f}ms p95={fb['p95FrameMs']:.2f}ms "
            f"| vis={fb['avgVisibleTiles']:.1f} (max {fb['maxVisibleTiles']}) "
            f"| canvas={fb['canvasWidth']}x{fb['canvasHeight']} ({follow_mb:.2f}MB) "
            f"| cache={fb['cacheEntries']} tiles ({cache_mb:.2f}MB)"
        )
        print(
            f"  n={max_n:4d} FLIP  : work avg={fl['avgWorkMs']:.2f}ms "
            f"p95={fl['p95WorkMs']:.2f}ms "
            f"| rAF avg={fl['avgFrameMs']:.2f}ms p95={fl['p95FrameMs']:.2f}ms "
            f"| frames={fl['frames']} vis={fl['avgVisibleTiles']:.1f} "
            f"| canvas={fl['canvasWidth']}x{fl['canvasHeight']} ({flip_mb:.2f}MB)"
        )


def test_row_reference_and_container_frames_share_stroke_width_and_flush_edges(
    canvas_browser: Any,
    harness_site: dict[str, Any],
) -> None:
    """Outer gray reference frame and outer container frame render at equal CSS stroke
    width on Retina (DPR 2) and sit flush along the shared bottom-left corner."""
    side_5 = 2.0 + math.sqrt(0.5)
    for size_name in ("medium", "xlarge"):
        page, errors, _ = _open_harness(
            canvas_browser,
            harness_site["url"],
            {
                "initialMaxN": 324,
                "initialView": "triangle",
                "initialSize": size_name,
                "initialScale": "row",
                "follow": False,
                "moveDurationMs": 0,
            },
            device_scale_factor=2.0,
        )
        try:
            page.evaluate(ACTION, {"kind": "scrollToCase", "n": 5})
            audit = page.evaluate(FRAME_AUDIT, {"n": 5, "side": side_5})
            assert audit is not None
            assert audit["dpr"] == pytest.approx(2.0, abs=0.05)
            expected = audit["expectedStrokeCss"]
            for edge_name in ("top", "left", "right", "bottom"):
                gray_w = audit["gray"][edge_name]["widthCss"]
                black_w = audit["black"][edge_name]["widthCss"]
                assert gray_w == pytest.approx(expected, abs=0.18), (
                    f"{size_name} gray {edge_name}: {audit}"
                )
                assert black_w == pytest.approx(expected, abs=0.18), (
                    f"{size_name} black {edge_name}: {audit}"
                )
            assert audit["topWidthDiffCss"] < 0.18, audit
            assert audit["leftWidthDiffCss"] < 0.18, audit
            assert audit["bottomWidthDiffCss"] < 0.18, audit
            assert audit["leftEdgeAlignDiffCss"] < 0.25, audit
            assert audit["bottomEdgeAlignDiffCss"] < 0.25, audit
            # Colors differ (muted gray vs dark ink) while line widths match.
            gray_luma = sum(audit["gray"]["top"]["peakRgb"]) / 3.0
            black_luma = sum(audit["black"]["top"]["peakRgb"]) / 3.0
            assert gray_luma - black_luma > 40.0, audit
        finally:
            page.close()
        assert errors == []


def test_mobile_follow_zooms_to_extra_xs_tier_at_n1024_while_n324_unchanged(
    canvas_browser: Any,
    harness_site: dict[str, Any],
) -> None:
    """At mobile 390x844, `n = 1024` scroll-follow adds one extra 2/3 zoom-out tier toward
    the bottom while `n = 324` retains its exact baseline floor."""
    min_zooms: dict[int, float] = {}
    for max_n in (324, 1024):
        page, errors, _ = _open_harness(
            canvas_browser,
            harness_site["url"],
            {
                "initialMaxN": max_n,
                "initialView": "triangle",
                "initialSize": "xlarge",
                "follow": True,
                "moveDurationMs": 0,
            },
            viewport=MOBILE,
        )
        try:
            bench = page.evaluate(BENCHMARK_FOLLOW, {"steps": 36})
            snap = page.evaluate(INSPECT)
            assert bench["canvasWidth"] <= MOBILE["width"] * 2 + 4
            assert bench["canvasHeight"] <= MOBILE["height"] * 2 + 4
            assert bench["minZoom"] < bench["maxZoom"]
            assert snap is not None
            assert snap["nonBlankPixels"] > 60
            assert snap["coloredPixels"] > 20
            min_zooms[max_n] = bench["minZoom"]
        finally:
            page.close()
        assert errors == []

    assert min_zooms[324] >= 0.265, min_zooms
    assert min_zooms[1024] < 0.22, min_zooms
    assert min_zooms[1024] < min_zooms[324] * 0.72, min_zooms
