#!/usr/bin/env python3
"""Benchmark homepage (`index.html`) payload weight and live browser performance at `n=1..1024`.

Quantifies:
1. Exact static page weight (raw and gzipped) broken down by HTML (including static fallback
   atlas row markup), CSS, JS (atlas vs shared site), fonts, `SQPB` binary pose shards,
   metadata JSON, and images.
2. Quantitative comparison between the Canvas 2D + `SQPB` binary pose bundle architecture and
   an SVG-based `1..1024` homepage (bytes raw/gzipped, HTTP requests, DOM nodes, vector
   square primitives, and critical-path Stage 1 vs full `1..1024` weight).
3. Live Chromium browser measurements via checked probes (`probes/measure_homepage_n1024/`):
   - Navigation timing, FCP, LCP, CLS, Long Tasks, TBT, CDP JS/Layout/Style durations, DOM
     node count, JS heap memory, and primary-stage vs full-ready canvas milestones.
   - Network request audit verifying whether the 324 lazy `<noscript>` / static fallback SVG
     `<img>` elements are ever fetched when the Canvas renderer runs.
   - Full-page scroll sweep from Hero through all 32 sticky Canvas rows (`n = 1..1024`) into
     below-atlas sections (News, Changelog, Results, Learn, Visuals): FPS, per-frame JS work,
     sticky pinning continuity, row 32 reachability, and zero overlap with News.
   - Interactive verification: Light <-> Dark theme repaint, case popover clicks at extended
     cases (`n = 848, 902, 1024`), and Range toggle (`1..1024` <-> `1..324` <-> `1..1024`)
     with zero duplicate shard fetches.

Usage, from `packing/`:
    SQPACK_CHROMIUM="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
    uv run --frozen --all-extras --group dev python -m devtools.measure_homepage_n1024 \
        --site-dir storage/local/preview-n1024 \
        --url http://127.0.0.1:8765/index.html
"""

from __future__ import annotations

import argparse
import gzip
import json
import re
import time
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

from devtools.preview_site import launch_chromium, serve
from sqpack.probes import applied, probe

PROBES = Path(__file__).resolve().parent / "probes"
_INSTRUMENT = applied(probe(PROBES, "measure_homepage_n1024/instrument"))
_LOAD_REPORT = probe(PROBES, "measure_homepage_n1024/load_report")
_SCROLL_AND_LAYOUT = probe(PROBES, "measure_homepage_n1024/scroll_and_layout")
_CASE_TARGET = probe(PROBES, "measure_homepage_n1024/case_target")
_THEME_PIXELS = probe(PROBES, "measure_homepage_n1024/theme_pixels")


def evaluate_scroll_and_layout(page: Any, *, steps: int = 36) -> dict[str, Any]:
    """Run the checked `scroll_and_layout` probe on a loaded Playwright page."""
    result: dict[str, Any] = page.evaluate(_SCROLL_AND_LAYOUT, {"steps": steps})
    return result


#: Default desktop viewport for live measurements.
DEFAULT_VIEWPORT = (1280, 900)
#: Extended cases verified via live Canvas hit-test + popover open.
POPOVER_VERIFY_CASES: tuple[int, ...] = (848, 902, 1024)
#: Optional Chromium CDP network throttling profiles (bytes/sec and ms RTT).
NETWORK_PROFILES: dict[str, dict[str, float]] = {
    "slow-4g": {
        "downloadThroughput": 1.6e6 / 8,
        "uploadThroughput": 750e3 / 8,
        "latency": 150.0,
    },
    "fast-4g": {
        "downloadThroughput": 9.0e6 / 8,
        "uploadThroughput": 1.5e6 / 8,
        "latency": 60.0,
    },
    "cable": {
        "downloadThroughput": 50.0e6 / 8,
        "uploadThroughput": 10.0e6 / 8,
        "latency": 20.0,
    },
}

_FALLBACK_SVG_RE = re.compile(r"/atlas/(?:regularized|house)/n-\d+\.svg(?:$|\?)")
_ATLAS_ROW_RE = re.compile(
    r'<div class="site-atlas-row"[^>]*>.*?</div>(?=\s*(?:<div class="site-atlas-row"|</div>))',
    re.DOTALL,
)
_ATLAS_CELL_RE = re.compile(r'<a class="site-atlas-cell"[^>]*>.*?</a>', re.DOTALL)


@dataclass(frozen=True)
class AssetBucket:
    """Raw and gzipped byte totals for one category of site assets."""

    count: int
    raw_bytes: int
    gzip_bytes: int
    files: tuple[str, ...] = ()


@dataclass(frozen=True)
class SvgVsCanvasComparison:
    """Quantitative comparison between Canvas 2D + `SQPB` and SVG-based `1..1024` delivery."""

    cases_base: int
    cases_extended: int
    squares_base: int
    squares_extended: int
    nongrid_cases_extended: int
    grid_cases_extended: int
    # Canvas + SQPB architecture (measured from real bundle & scripts).
    canvas_stage1_raw_bytes: int
    canvas_stage1_gzip_bytes: int
    canvas_full_raw_bytes: int
    canvas_full_gzip_bytes: int
    canvas_http_requests: int
    canvas_atlas_dom_nodes: int
    # Measured 1..324 SVG corpus (regularized).
    svg_324_raw_bytes: int
    svg_324_gzip_bytes: int
    svg_324_html_tiles_raw_bytes: int
    svg_324_html_tiles_gzip_bytes: int
    # Projected 1..1024 SVG homepage (calibrated from real per-case 1..324 SVGs).
    svg_1024_raw_bytes_est: int
    svg_1024_gzip_bytes_est: int
    svg_1024_html_tiles_raw_bytes_est: int
    svg_1024_html_tiles_gzip_bytes_est: int
    svg_1024_http_requests: int
    svg_1024_atlas_dom_nodes_est: int
    # Ratios (SVG / Canvas).
    raw_ratio_svg_over_canvas: float
    gzip_ratio_svg_over_canvas: float
    request_reduction_factor: float


@dataclass(frozen=True)
class PayloadReport:
    """Complete static payload inventory for `index.html` at `n = 1..1024`."""

    page_name: str
    html: AssetBucket
    html_fallback_atlas_rows_raw: int
    html_fallback_atlas_rows_gzip: int
    html_fallback_tile_count: int
    css: AssetBucket
    js_shared: AssetBucket
    js_atlas: AssetBucket
    fonts: AssetBucket
    pose_meta: AssetBucket
    pose_shard_primary: AssetBucket
    pose_shard_extended: AssetBucket
    non_atlas_images: AssetBucket
    fallback_svgs_on_disk: AssetBucket
    # Totals for Canvas-powered homepage.
    initial_critical_raw_bytes: int
    initial_critical_gzip_bytes: int
    full_n1024_raw_bytes: int
    full_n1024_gzip_bytes: int
    comparison: SvgVsCanvasComparison | None


class _PageAssetExtractor(HTMLParser):
    """Extract linked stylesheets, scripts, font preloads, pose bundle URL, and images."""

    def __init__(self) -> None:
        super().__init__()
        self.stylesheets: list[str] = []
        self.scripts: list[str] = []
        self.fonts: list[str] = []
        self.non_atlas_images: list[str] = []
        self.atlas_images: list[str] = []
        self.pose_bundle: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        mapping = dict(attrs)
        if tag == "link":
            rel = (mapping.get("rel") or "").lower()
            href = mapping.get("href") or ""
            if not href:
                return
            if "stylesheet" in rel:
                self.stylesheets.append(href)
            elif (mapping.get("as") or "").lower() == "font":
                self.fonts.append(href)
        elif tag == "script":
            src = mapping.get("src") or ""
            if src:
                self.scripts.append(src)
        elif tag == "img":
            src = mapping.get("src") or ""
            if not src:
                return
            if src.startswith("atlas/") or "/atlas/" in src:
                self.atlas_images.append(src)
            else:
                self.non_atlas_images.append(src)
        elif tag == "div":
            bundle = mapping.get("data-atlas-pose-bundle")
            if bundle:
                self.pose_bundle = bundle


def gzip_size(data: bytes, level: int = 6) -> int:
    """Return gzip-compressed length of `data` at standard CDN compression level 6."""
    return len(gzip.compress(data, compresslevel=level))


def _bucket_for_files(site_dir: Path, rel_paths: Sequence[str]) -> AssetBucket:
    seen: list[str] = []
    raw_total = 0
    gz_total = 0
    for rel in rel_paths:
        clean = rel.split("#", 1)[0].split("?", 1)[0]
        if clean in seen or clean.startswith(("http://", "https://", "//", "data:")):
            continue
        target = site_dir / clean
        if not target.is_file():
            continue
        seen.append(clean)
        payload = target.read_bytes()
        raw_total += len(payload)
        gz_total += gzip_size(payload)
    return AssetBucket(
        count=len(seen),
        raw_bytes=raw_total,
        gzip_bytes=gz_total,
        files=tuple(seen),
    )


def _linear_fit(xs: Sequence[float], ys: Sequence[float]) -> tuple[float, float]:
    """Ordinary least-squares fit `y ~ a + b * x` with safe fallback for small samples."""
    if not xs or len(xs) != len(ys):
        return (0.0, 0.0)
    if len(xs) == 1:
        return (float(ys[0]), 0.0)
    n = float(len(xs))
    mean_x = sum(xs) / n
    mean_y = sum(ys) / n
    var_x = sum((x - mean_x) ** 2 for x in xs)
    if var_x <= 1e-12:
        return (mean_y, 0.0)
    cov_xy = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys, strict=True))
    slope = max(0.0, cov_xy / var_x)
    intercept = max(0.0, mean_y - slope * mean_x)
    return (intercept, slope)


def build_svg_vs_canvas_comparison(
    *,
    site_dir: Path,
    meta: dict[str, Any],
    pose_meta: AssetBucket,
    pose_primary: AssetBucket,
    pose_extended: AssetBucket,
    js_atlas: AssetBucket,
    html_fallback_raw: int,
    html_fallback_gzip: int,
    html_fallback_tiles: int,
) -> SvgVsCanvasComparison | None:
    """Model SVG-based `1..1024` delivery against the real Canvas 2D + `SQPB` bundle.

    Calibrates exact grid and non-grid per-case SVG byte curves `(intercept + slope * n)`
    directly from the rendered `atlas/regularized/n-1..324.svg` files in `site_dir`, then
    evaluates them over all 1,024 cases in `meta.json`.
    """
    cases = meta.get("cases")
    if not isinstance(cases, list) or not cases:
        return None

    svg_dir = site_dir / "atlas" / "regularized"
    if not svg_dir.is_dir():
        return None

    grid_x: list[float] = []
    grid_raw: list[float] = []
    grid_gz: list[float] = []
    nongrid_x: list[float] = []
    nongrid_raw: list[float] = []
    nongrid_gz: list[float] = []

    svg_324_raw = 0
    svg_324_gz = 0
    measured_324 = 0

    for entry in cases:
        n = int(entry["n"])
        if n > 324:
            continue
        svg_path = svg_dir / f"n-{n}.svg"
        if not svg_path.is_file():
            continue
        data = svg_path.read_bytes()
        r_len = len(data)
        g_len = gzip_size(data)
        svg_324_raw += r_len
        svg_324_gz += g_len
        measured_324 += 1
        if entry.get("grid"):
            grid_x.append(float(n))
            grid_raw.append(float(r_len))
            grid_gz.append(float(g_len))
        else:
            nongrid_x.append(float(n))
            nongrid_raw.append(float(r_len))
            nongrid_gz.append(float(g_len))

    if measured_324 == 0:
        return None

    g_raw_a, g_raw_b = _linear_fit(grid_x, grid_raw)
    g_gz_a, g_gz_b = _linear_fit(grid_x, grid_gz)
    ng_raw_a, ng_raw_b = _linear_fit(nongrid_x, nongrid_raw)
    ng_gz_a, ng_gz_b = _linear_fit(nongrid_x, nongrid_gz)

    svg_1024_raw = svg_324_raw
    svg_1024_gz = svg_324_gz
    squares_base = 0
    squares_ext = 0
    nongrid_ext = 0
    grid_ext = 0

    for entry in cases:
        n = int(entry["n"])
        is_grid = bool(entry.get("grid"))
        squares_ext += n
        if n <= 324:
            squares_base += n
        if is_grid:
            grid_ext += 1
        else:
            nongrid_ext += 1
        if n > 324:
            if is_grid:
                svg_1024_raw += round(g_raw_a + g_raw_b * n)
                svg_1024_gz += round(g_gz_a + g_gz_b * n)
            else:
                svg_1024_raw += round(ng_raw_a + ng_raw_b * n)
                svg_1024_gz += round(ng_gz_a + ng_gz_b * n)

    max_n = len(cases)
    scale_tiles = (max_n / html_fallback_tiles) if html_fallback_tiles > 0 else (max_n / 324.0)
    html_1024_raw = round(html_fallback_raw * scale_tiles)
    html_1024_gz = round(html_fallback_gzip * scale_tiles)

    # Canvas atlas cost = atlas JS (`atlas-canvas` + `atlas-view` + `atlas-grid`) + pose bundle.
    canvas_stage1_raw = js_atlas.raw_bytes + pose_meta.raw_bytes + pose_primary.raw_bytes
    canvas_stage1_gz = js_atlas.gzip_bytes + pose_meta.gzip_bytes + pose_primary.gzip_bytes
    canvas_full_raw = canvas_stage1_raw + pose_extended.raw_bytes
    canvas_full_gz = canvas_stage1_gz + pose_extended.gzip_bytes

    svg_total_raw = svg_1024_raw + html_1024_raw
    svg_total_gz = svg_1024_gz + html_1024_gz

    # Atlas DOM nodes: Canvas mounts 6 nodes (host, stage, canvas, status, proxy, runway).
    # SVG tiles emit ~4.5 DOM nodes per case (`<a>`, `<img>`, caption, optional ref `<svg>`),
    # plus 32 row divs + ~60 segment divs.
    svg_dom_nodes_est = round(max_n * 4.5) + 32 + 60
    canvas_requests = 1 + (1 if pose_primary.count else 0) + (1 if pose_extended.count else 0)

    return SvgVsCanvasComparison(
        cases_base=min(324, max_n),
        cases_extended=max_n,
        squares_base=squares_base,
        squares_extended=squares_ext,
        nongrid_cases_extended=nongrid_ext,
        grid_cases_extended=grid_ext,
        canvas_stage1_raw_bytes=canvas_stage1_raw,
        canvas_stage1_gzip_bytes=canvas_stage1_gz,
        canvas_full_raw_bytes=canvas_full_raw,
        canvas_full_gzip_bytes=canvas_full_gz,
        canvas_http_requests=canvas_requests,
        canvas_atlas_dom_nodes=6,
        svg_324_raw_bytes=svg_324_raw,
        svg_324_gzip_bytes=svg_324_gz,
        svg_324_html_tiles_raw_bytes=html_fallback_raw,
        svg_324_html_tiles_gzip_bytes=html_fallback_gzip,
        svg_1024_raw_bytes_est=svg_1024_raw,
        svg_1024_gzip_bytes_est=svg_1024_gz,
        svg_1024_html_tiles_raw_bytes_est=html_1024_raw,
        svg_1024_html_tiles_gzip_bytes_est=html_1024_gz,
        svg_1024_http_requests=max_n,
        svg_1024_atlas_dom_nodes_est=svg_dom_nodes_est,
        raw_ratio_svg_over_canvas=svg_total_raw / max(1, canvas_full_raw),
        gzip_ratio_svg_over_canvas=svg_total_gz / max(1, canvas_full_gz),
        request_reduction_factor=max_n / max(1, canvas_requests),
    )


def analyze_site_payload(site_dir: Path, page_name: str = "index.html") -> PayloadReport:
    """Compute exact raw and gzipped asset payload weights for `site_dir / page_name`."""
    html_path = site_dir / page_name
    html_bytes = html_path.read_bytes()
    html_text = html_bytes.decode("utf-8")

    parser = _PageAssetExtractor()
    parser.feed(html_text)
    parser.close()

    # Measure fallback static atlas row HTML inside index.html.
    cells = _ATLAS_CELL_RE.findall(html_text)
    rows_html = "".join(_ATLAS_ROW_RE.findall(html_text)).encode("utf-8")
    if not rows_html and cells:
        rows_html = "".join(cells).encode("utf-8")
    fallback_rows_raw = len(rows_html)
    fallback_rows_gz = gzip_size(rows_html) if rows_html else 0

    html_bucket = AssetBucket(
        count=1,
        raw_bytes=len(html_bytes),
        gzip_bytes=gzip_size(html_bytes),
        files=(page_name,),
    )
    css_bucket = _bucket_for_files(site_dir, parser.stylesheets)

    atlas_js_paths = [
        src
        for src in parser.scripts
        if any(token in src for token in ("atlas-view", "atlas-canvas", "atlas-grid"))
    ]
    shared_js_paths = [src for src in parser.scripts if src not in atlas_js_paths]
    js_atlas_bucket = _bucket_for_files(site_dir, atlas_js_paths)
    js_shared_bucket = _bucket_for_files(site_dir, shared_js_paths)
    fonts_bucket = _bucket_for_files(site_dir, parser.fonts)
    non_atlas_img_bucket = _bucket_for_files(site_dir, parser.non_atlas_images)
    fallback_svgs_bucket = _bucket_for_files(site_dir, parser.atlas_images)

    bundle_rel = (parser.pose_bundle or "atlas-data/").rstrip("/")
    pose_meta_bucket = _bucket_for_files(site_dir, [f"{bundle_rel}/meta.json"])

    meta_obj: dict[str, Any] | None = None
    primary_files: list[str] = []
    extended_files: list[str] = []
    meta_file = site_dir / bundle_rel / "meta.json"
    if meta_file.is_file():
        meta_obj = json.loads(meta_file.read_text(encoding="utf-8"))
        shards = meta_obj.get("shards", []) if isinstance(meta_obj, dict) else []
        if shards:
            primary_files.append(f"{bundle_rel}/{shards[0]['file']}")
            extended_files.extend(f"{bundle_rel}/{shard['file']}" for shard in shards[1:])

    pose_primary_bucket = _bucket_for_files(site_dir, primary_files)
    pose_extended_bucket = _bucket_for_files(site_dir, extended_files)

    # Critical path (Stage 1: page shell + rows 1..18 crisp Canvas paint).
    # Note: non-atlas images (poster card far below the fold) are `loading="lazy"` and
    # excluded from Stage 1 critical bytes, though reported separately above.
    critical_raw = (
        html_bucket.raw_bytes
        + css_bucket.raw_bytes
        + js_shared_bucket.raw_bytes
        + js_atlas_bucket.raw_bytes
        + fonts_bucket.raw_bytes
        + pose_meta_bucket.raw_bytes
        + pose_primary_bucket.raw_bytes
    )
    critical_gz = (
        html_bucket.gzip_bytes
        + css_bucket.gzip_bytes
        + js_shared_bucket.gzip_bytes
        + js_atlas_bucket.gzip_bytes
        + fonts_bucket.gzip_bytes
        + pose_meta_bucket.gzip_bytes
        + pose_primary_bucket.gzip_bytes
    )
    full_raw = critical_raw + pose_extended_bucket.raw_bytes
    full_gz = critical_gz + pose_extended_bucket.gzip_bytes

    comparison = (
        build_svg_vs_canvas_comparison(
            site_dir=site_dir,
            meta=meta_obj,
            pose_meta=pose_meta_bucket,
            pose_primary=pose_primary_bucket,
            pose_extended=pose_extended_bucket,
            js_atlas=js_atlas_bucket,
            html_fallback_raw=fallback_rows_raw,
            html_fallback_gzip=fallback_rows_gz,
            html_fallback_tiles=len(cells),
        )
        if meta_obj is not None
        else None
    )

    return PayloadReport(
        page_name=page_name,
        html=html_bucket,
        html_fallback_atlas_rows_raw=fallback_rows_raw,
        html_fallback_atlas_rows_gzip=fallback_rows_gz,
        html_fallback_tile_count=len(cells),
        css=css_bucket,
        js_shared=js_shared_bucket,
        js_atlas=js_atlas_bucket,
        fonts=fonts_bucket,
        pose_meta=pose_meta_bucket,
        pose_shard_primary=pose_primary_bucket,
        pose_shard_extended=pose_extended_bucket,
        non_atlas_images=non_atlas_img_bucket,
        fallback_svgs_on_disk=fallback_svgs_bucket,
        initial_critical_raw_bytes=critical_raw,
        initial_critical_gzip_bytes=critical_gz,
        full_n1024_raw_bytes=full_raw,
        full_n1024_gzip_bytes=full_gz,
        comparison=comparison,
    )


def classify_request_url(url: str) -> str:
    """Bucket a fetched URL for wire-request accounting."""
    clean = url.split("#", 1)[0].split("?", 1)[0]
    category = "other"
    if _FALLBACK_SVG_RE.search(url):
        category = "atlas_fallback_svg"
    elif clean.endswith("/meta.json"):
        category = "pose_meta_json"
    elif "/poses-1-324.bin" in clean:
        category = "pose_shard_primary"
    elif "/poses-" in clean and clean.endswith(".bin"):
        category = "pose_shard_extended"
    elif clean.endswith(".css"):
        category = "css"
    elif clean.endswith(".js"):
        category = "js"
    elif clean.endswith((".woff2", ".woff")):
        category = "font"
    elif clean.endswith((".svg", ".png", ".jpg", ".jpeg", ".webp", ".ico")):
        category = "other_image"
    elif clean.endswith((".html", "/")):
        category = "html"
    return category


def measure_live_homepage(
    url: str,
    *,
    viewport: tuple[int, int] = DEFAULT_VIEWPORT,
    network: str | None = None,
    scroll_steps: int = 64,
    verify_interactions: bool = True,
) -> dict[str, Any]:
    """Run live Chromium measurements against `url` (load, network, scroll, interactions)."""
    from playwright.sync_api import Error as PlaywrightError  # noqa: PLC0415
    from playwright.sync_api import sync_playwright  # noqa: PLC0415

    width, height = viewport
    console_errors: list[str] = []
    page_errors: list[str] = []
    requests_by_category: dict[str, int] = {}
    fallback_svg_urls: list[str] = []
    shard_request_log: list[dict[str, Any]] = []
    shard_finish_ms: dict[str, float] = {}

    with sync_playwright() as driver:
        browser = launch_chromium(driver)
        try:
            context = browser.new_context(
                viewport={"width": width, "height": height},
                color_scheme="light",
            )
            context.add_init_script(_INSTRUMENT)
            page = context.new_page()
            cdp = context.new_cdp_session(page)
            cdp.send("Performance.enable")
            if network is not None:
                cdp.send("Network.enable")
                cdp.send(
                    "Network.emulateNetworkConditions",
                    {"offline": False, **NETWORK_PROFILES[network]},
                )

            nav_t0 = time.perf_counter()

            def on_console(msg: Any) -> None:
                if msg.type == "error":
                    console_errors.append(str(msg.text))

            def on_pageerror(err: Any) -> None:
                page_errors.append(str(err))

            def on_request(req: Any) -> None:
                req_url = str(req.url)
                cat = classify_request_url(req_url)
                requests_by_category[cat] = requests_by_category.get(cat, 0) + 1
                if cat == "atlas_fallback_svg":
                    fallback_svg_urls.append(req_url)
                if cat in ("pose_meta_json", "pose_shard_primary", "pose_shard_extended"):
                    shard_request_log.append(
                        {
                            "category": cat,
                            "file": req_url.rsplit("/", 1)[-1],
                            "t_ms": round((time.perf_counter() - nav_t0) * 1000.0, 1),
                        }
                    )

            def on_request_finished(req: Any) -> None:
                req_url = str(req.url)
                cat = classify_request_url(req_url)
                if cat in ("pose_meta_json", "pose_shard_primary", "pose_shard_extended"):
                    name = req_url.rsplit("/", 1)[-1]
                    shard_finish_ms[name] = round((time.perf_counter() - nav_t0) * 1000.0, 1)

            page.on("console", on_console)
            page.on("pageerror", on_pageerror)
            page.on("request", on_request)
            page.on("requestfinished", on_request_finished)

            page.goto(url, wait_until="load", timeout=60_000)
            page.locator('[data-atlas-grid][data-atlas-canvas-ready="true"]').wait_for(
                state="attached",
                timeout=45_000,
            )
            page.wait_for_timeout(250)

            load_metrics: dict[str, Any] = page.evaluate(_LOAD_REPORT)
            cdp_raw = cdp.send("Performance.getMetrics").get("metrics", [])
            cdp_metrics = {item["name"]: item["value"] for item in cdp_raw}

            scroll_metrics: dict[str, Any] = page.evaluate(
                _SCROLL_AND_LAYOUT,
                {"steps": scroll_steps},
            )

            interactions: dict[str, Any] = {}
            if verify_interactions:
                # 1. Theme repaint check (light -> dark -> light).
                theme_btn = page.locator(".site-theme-button")
                if theme_btn.count() > 0:
                    page.evaluate(_CASE_TARGET, 11)
                    theme_btn.first.click()
                    page.locator('[data-theme-choice="dark"]').click()
                    dark_snap = page.evaluate(_THEME_PIXELS)
                    theme_btn.first.click()
                    page.locator('[data-theme-choice="light"]').click()
                    light_snap = page.evaluate(_THEME_PIXELS)
                    interactions["themeRepaint"] = {
                        "dark": dark_snap,
                        "light": light_snap,
                        "darkRepainted": bool(
                            dark_snap is not None
                            and dark_snap["resolvedTheme"] == "dark"
                            and dark_snap["darkPx"] > 500
                        ),
                        "lightRepainted": bool(
                            light_snap is not None
                            and light_snap["resolvedTheme"] == "light"
                            and light_snap["whitePx"] > 500
                            and light_snap["darkPx"] < light_snap["whitePx"] * 0.2
                        ),
                    }

                # 2. Popover clicks at extended cases (848, 902, 1024).
                popover_results: list[dict[str, Any]] = []
                for target_n in POPOVER_VERIFY_CASES:
                    target = page.evaluate(_CASE_TARGET, target_n)
                    rect = target.get("rect")
                    opened = False
                    if rect is not None and rect["width"] > 0 and rect["height"] > 0:
                        page.mouse.click(
                            rect["left"] + rect["width"] / 2.0,
                            rect["top"] + rect["height"] / 2.0,
                        )
                        article = page.locator(
                            f'#pop-case article.site-case[data-case="{target_n}"]'
                        )
                        try:
                            article.wait_for(state="visible", timeout=5_000)
                            opened = True
                        except PlaywrightError:
                            opened = False
                        page.keyboard.press("Escape")
                        page.wait_for_timeout(80)
                    popover_results.append({"n": target_n, "opened": opened, "rect": rect})
                interactions["popovers"] = popover_results

                # 3. Range toggle (`1..1024` -> `1..324` -> `1..1024`), verifying zero re-fetch.
                tab_324 = page.locator('[data-atlas-range-tab="324"]')
                tab_1024 = page.locator('[data-atlas-range-tab="1024"]')
                if tab_324.count() > 0 and tab_1024.count() > 0:
                    before_ext_fetches = requests_by_category.get("pose_shard_extended", 0)
                    tab_324.click()
                    page.locator('[data-atlas-grid][data-atlas-max-n="324"]').wait_for(
                        state="attached", timeout=10_000
                    )
                    snap_324 = page.evaluate(_THEME_PIXELS)
                    tab_1024.click()
                    page.locator('[data-atlas-grid][data-atlas-max-n="1024"]').wait_for(
                        state="attached", timeout=10_000
                    )
                    snap_1024 = page.evaluate(_THEME_PIXELS)
                    after_ext_fetches = requests_by_category.get("pose_shard_extended", 0)
                    interactions["rangeToggle"] = {
                        "switchedTo324": bool(
                            snap_324 is not None and snap_324["state"]["maxN"] == 324
                        ),
                        "switchedBackTo1024": bool(
                            snap_1024 is not None and snap_1024["state"]["maxN"] == 1024
                        ),
                        "duplicateExtendedShardFetch": after_ext_fetches > before_ext_fetches,
                        "coloredPxAt324": snap_324["coloredPx"] if snap_324 else 0,
                        "coloredPxAt1024": snap_1024["coloredPx"] if snap_1024 else 0,
                    }

            context.close()
        finally:
            browser.close()

    return {
        "url": url,
        "viewport": {"width": width, "height": height},
        "network": network or "unthrottled",
        "consoleErrors": console_errors,
        "pageErrors": page_errors,
        "requestsByCategory": requests_by_category,
        "atlasFallbackSvgFetchCount": len(fallback_svg_urls),
        "atlasFallbackSvgSamples": fallback_svg_urls[:10],
        "shardRequestLog": shard_request_log,
        "shardFinishMs": shard_finish_ms,
        "load": load_metrics,
        "cdp": {
            "scriptDurationMs": round(cdp_metrics.get("ScriptDuration", 0.0) * 1000.0, 1),
            "layoutDurationMs": round(cdp_metrics.get("LayoutDuration", 0.0) * 1000.0, 1),
            "recalcStyleDurationMs": round(
                cdp_metrics.get("RecalcStyleDuration", 0.0) * 1000.0, 1
            ),
            "taskDurationMs": round(cdp_metrics.get("TaskDuration", 0.0) * 1000.0, 1),
            "jsHeapUsedBytes": int(cdp_metrics.get("JSHeapUsedSize", 0)),
            "jsHeapTotalBytes": int(cdp_metrics.get("JSHeapTotalSize", 0)),
            "nodes": int(cdp_metrics.get("Nodes", 0)),
        },
        "scroll": scroll_metrics,
        "interactions": interactions,
    }


def _fmt_kb(num_bytes: int) -> str:
    if num_bytes >= 1024 * 1024:
        return f"{num_bytes / (1024 * 1024):.2f} MiB"
    return f"{num_bytes / 1024:.1f} KiB"


def format_markdown_report(payload: PayloadReport, live: dict[str, Any] | None) -> str:
    """Format a concise Markdown report summarizing payload weights and live metrics."""
    lines: list[str] = []
    lines.append(
        f"# Homepage `n = 1..1024` Viability & Performance Report (`{payload.page_name}`)"
    )
    lines.append("")
    lines.append("## 1. Static Payload Breakdown (Raw vs Gzipped)")
    lines.append("")
    lines.append("| Asset Category | Files | Raw | Gzip (lvl 6) | Notes |")
    lines.append("| --- | ---: | ---: | ---: | --- |")

    rows = [
        (
            "HTML document",
            payload.html.count,
            payload.html.raw_bytes,
            payload.html.gzip_bytes,
            (
                f"includes {payload.html_fallback_tile_count} static fallback tiles "
                f"({_fmt_kb(payload.html_fallback_atlas_rows_raw)} raw / "
                f"{_fmt_kb(payload.html_fallback_atlas_rows_gzip)} gz)"
            ),
        ),
        (
            "CSS stylesheets",
            payload.css.count,
            payload.css.raw_bytes,
            payload.css.gzip_bytes,
            "",
        ),
        (
            "JS (shared site)",
            payload.js_shared.count,
            payload.js_shared.raw_bytes,
            payload.js_shared.gzip_bytes,
            "",
        ),
        (
            "JS (atlas: view+canvas+grid)",
            payload.js_atlas.count,
            payload.js_atlas.raw_bytes,
            payload.js_atlas.gzip_bytes,
            "Canvas 2D renderer + view/grid controllers",
        ),
        (
            "Fonts (WOFF2 preloads)",
            payload.fonts.count,
            payload.fonts.raw_bytes,
            payload.fonts.gzip_bytes,
            "already Brotli-compressed",
        ),
        (
            "Pose bundle `meta.json`",
            payload.pose_meta.count,
            payload.pose_meta.raw_bytes,
            payload.pose_meta.gzip_bytes,
            "all 1,024 case headers + palette",
        ),
        (
            "Pose shard 0 (`1..324`)",
            payload.pose_shard_primary.count,
            payload.pose_shard_primary.raw_bytes,
            payload.pose_shard_primary.gzip_bytes,
            "Stage 1 critical path (rows 1-18)",
        ),
        (
            "Pose shard 1 (`325..1024`)",
            payload.pose_shard_extended.count,
            payload.pose_shard_extended.raw_bytes,
            payload.pose_shard_extended.gzip_bytes,
            "Stage 2 extended packings (rows 19-32)",
        ),
        (
            "**Stage 1 Critical Total**",
            payload.html.count
            + payload.css.count
            + payload.js_shared.count
            + payload.js_atlas.count
            + payload.fonts.count
            + payload.pose_meta.count
            + payload.pose_shard_primary.count,
            payload.initial_critical_raw_bytes,
            payload.initial_critical_gzip_bytes,
            "everything needed to paint crisp rows 1-18",
        ),
        (
            "**Full `1..1024` Total**",
            payload.html.count
            + payload.css.count
            + payload.js_shared.count
            + payload.js_atlas.count
            + payload.fonts.count
            + payload.pose_meta.count
            + payload.pose_shard_primary.count
            + payload.pose_shard_extended.count,
            payload.full_n1024_raw_bytes,
            payload.full_n1024_gzip_bytes,
            "Stage 1 + background `poses-325-1024.bin`",
        ),
        (
            "Lazy below-fold images (poster)",
            payload.non_atlas_images.count,
            payload.non_atlas_images.raw_bytes,
            payload.non_atlas_images.gzip_bytes,
            "only fetched when scrolled to Visuals",
        ),
        (
            "Fallback SVGs on disk (`1..324`)",
            payload.fallback_svgs_on_disk.count,
            payload.fallback_svgs_on_disk.raw_bytes,
            payload.fallback_svgs_on_disk.gzip_bytes,
            "no-JS fallback only; 0 fetched when Canvas active",
        ),
    ]
    for label, count, raw_b, gz_b, note in rows:
        lines.append(f"| {label} | {count} | {_fmt_kb(raw_b)} | {_fmt_kb(gz_b)} | {note} |")

    if payload.comparison is not None:
        c = payload.comparison
        lines.append("")
        lines.append("## 2. Canvas 2D + `SQPB` vs SVG-Based `1..1024` Comparison")
        lines.append("")
        lines.append(
            "| Metric | Canvas 2D + `SQPB` (`1..1024`) | SVG-Based (`1..1024` est.) | Factor |"
        )
        lines.append("| --- | ---: | ---: | ---: |")
        lines.append(
            f"| Atlas payload (raw) | {_fmt_kb(c.canvas_full_raw_bytes)} | "
            f"{_fmt_kb(c.svg_1024_raw_bytes_est + c.svg_1024_html_tiles_raw_bytes_est)} | "
            f"{c.raw_ratio_svg_over_canvas:.1f}x smaller |"
        )
        lines.append(
            f"| Atlas payload (gzip) | {_fmt_kb(c.canvas_full_gzip_bytes)} | "
            f"{_fmt_kb(c.svg_1024_gzip_bytes_est + c.svg_1024_html_tiles_gzip_bytes_est)} | "
            f"{c.gzip_ratio_svg_over_canvas:.1f}x smaller |"
        )
        svg_324_gz_total = c.svg_324_gzip_bytes + c.svg_324_html_tiles_gzip_bytes
        stage1_ratio = svg_324_gz_total / max(1, c.canvas_stage1_gzip_bytes)
        lines.append(
            f"| Stage 1 critical payload (gzip) | {_fmt_kb(c.canvas_stage1_gzip_bytes)} | "
            f"{_fmt_kb(svg_324_gz_total)} (1..324 only) | "
            f"{stage1_ratio:.1f}x smaller |"
        )
        lines.append(
            f"| Atlas data HTTP requests | {c.canvas_http_requests} | "
            f"{c.svg_1024_http_requests} | {c.request_reduction_factor:.0f}x fewer |"
        )
        lines.append(
            f"| Active atlas DOM nodes | {c.canvas_atlas_dom_nodes} | "
            f"~{c.svg_1024_atlas_dom_nodes_est:,} | "
            f"{c.svg_1024_atlas_dom_nodes_est / max(1, c.canvas_atlas_dom_nodes):.0f}x fewer |"
        )
        lines.append(
            f"| Unit squares covered | {c.squares_extended:,} "
            f"({c.nongrid_cases_extended} non-grid + "
            f"{c.grid_cases_extended} procedural grid) | "
            f"{c.squares_extended:,} SVG paths | procedural grids = 0 B |"
        )

    if live is not None:
        load = live["load"]
        cdp = live["cdp"]
        scroll = live["scroll"]
        lines.append("")
        lines.append(
            f"## 3. Live Chromium Benchmark (`{live['url']}`, {live['viewport']['width']}x"
            f"{live['viewport']['height']}, network={live['network']})"
        )
        lines.append("")
        lines.append("| Metric | Measured Value |")
        lines.append("| --- | --- |")
        lines.append(
            f"| Console / Page errors | "
            f"{len(live['consoleErrors'])} / {len(live['pageErrors'])} |"
        )
        fcp_str = f"{load['fcpMs']:.1f} ms" if load["fcpMs"] is not None else "n/a"
        lcp_str = (
            f"{load['lcpMs']:.1f} ms ({load['lcpElement']})"
            if load["lcpMs"] is not None
            else "n/a"
        )
        primary_str = (
            f"{load['primaryStageMs']:.1f} ms" if load["primaryStageMs"] is not None else "n/a"
        )
        ready_str = f"{load['readyMs']:.1f} ms" if load["readyMs"] is not None else "n/a"
        lines.append(f"| FCP / LCP | {fcp_str} / {lcp_str} |")
        lines.append(f"| Primary Canvas Paint / Full Ready | {primary_str} / {ready_str} |")
        lines.append(f"| CLS | {load['cls']:.4f} ({load['clsEntries']} shifts) |")
        lines.append(
            f"| Long Tasks / TBT | {load['longTaskCount']} tasks "
            f"(longest {load['longestTaskMs']:.1f} ms, TBT {load['tbtMs']:.1f} ms) |"
        )
        lines.append(
            f"| CDP Script / Layout / RecalcStyle | {cdp['scriptDurationMs']:.1f} ms / "
            f"{cdp['layoutDurationMs']:.1f} ms / {cdp['recalcStyleDurationMs']:.1f} ms |"
        )
        lines.append(
            f"| DOM nodes / JS Heap Used | {load['domNodes']:,} (CDP {cdp['nodes']:,}) / "
            f"{_fmt_kb(cdp['jsHeapUsedBytes'])} |"
        )
        lines.append(
            f"| Fallback SVG `<img>` fetches | {live['atlasFallbackSvgFetchCount']} "
            f"(loaded imgs in DOM: {load['loadedFallbackImgs']}/{load['fallbackImgs']}) |"
        )
        lines.append(
            f"| Scroll FPS / JS Work ({scroll['steps']} steps) | "
            f"{scroll['effectiveFps']:.1f} FPS (rAF avg {scroll['avgFrameMs']:.2f} ms, "
            f"p95 {scroll['p95FrameMs']:.2f} ms) | "
            f"JS work avg {scroll['avgWorkMs']:.2f} ms, p95 {scroll['p95WorkMs']:.2f} ms |"
        )
        lines.append(
            f"| Sticky Runway & Row 32 Reachability | runway={scroll['runwayHeightPx']} px, "
            f"unpinned={scroll['unpinnedInRunwayCount']}/{scroll['pinnedSampleCount']}, "
            f"reached n=1024={scroll['reachedCase1024']}, "
            f"overlap below={scroll['anyOverlapBelowAtlas']} |"
        )
        if live.get("interactions"):
            inter = live["interactions"]
            if "themeRepaint" in inter:
                tr = inter["themeRepaint"]
                lines.append(
                    f"| Theme Repaint (Dark / Light) | "
                    f"dark={tr['darkRepainted']} / light={tr['lightRepainted']} |"
                )
            if "popovers" in inter:
                pop_str = ", ".join(
                    f"n={item['n']}:{'ok' if item['opened'] else 'FAIL'}"
                    for item in inter["popovers"]
                )
                lines.append(f"| Popover Clicks | {pop_str} |")
            if "rangeToggle" in inter:
                rt = inter["rangeToggle"]
                lines.append(
                    f"| Range Toggle (`1024->324->1024`) | "
                    f"to324={rt['switchedTo324']}, back1024={rt['switchedBackTo1024']}, "
                    f"dupFetch={rt['duplicateExtendedShardFetch']} |"
                )
    return "\n".join(lines)


def _parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Measure homepage n = 1..1024 payload weight and live Chromium performance."
    )
    parser.add_argument(
        "--site-dir",
        type=Path,
        default=Path("storage/local/preview-n1024"),
        help="Built site directory containing index.html and atlas-data/.",
    )
    parser.add_argument(
        "--page",
        default="index.html",
        help="Page filename relative to --site-dir (default: index.html).",
    )
    parser.add_argument(
        "--url",
        default=None,
        help="Live HTTP URL to benchmark. When omitted, serves --site-dir locally.",
    )
    parser.add_argument("--width", type=int, default=DEFAULT_VIEWPORT[0])
    parser.add_argument("--height", type=int, default=DEFAULT_VIEWPORT[1])
    parser.add_argument(
        "--network",
        choices=("none", "cable", "fast-4g", "slow-4g"),
        default="none",
        help="Optional Chromium network throttling profile.",
    )
    parser.add_argument("--scroll-steps", type=int, default=64)
    parser.add_argument("--skip-browser", action="store_true")
    parser.add_argument("--skip-interactions", action="store_true")
    parser.add_argument("--json", action="store_true", dest="as_json")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = _parse_args(argv)
    site_dir: Path = args.site_dir
    if not site_dir.is_dir():
        raise SystemExit(f"site directory does not exist: {site_dir}")

    payload = analyze_site_payload(site_dir, page_name=args.page)
    live: dict[str, Any] | None = None

    if not args.skip_browser:
        net = None if args.network == "none" else args.network
        if args.url:
            live = measure_live_homepage(
                args.url,
                viewport=(args.width, args.height),
                network=net,
                scroll_steps=args.scroll_steps,
                verify_interactions=not args.skip_interactions,
            )
        else:
            server = serve(site_dir, 0, as_pages=True)
            try:
                local_url = f"http://127.0.0.1:{server.server_port}/{args.page}"
                live = measure_live_homepage(
                    local_url,
                    viewport=(args.width, args.height),
                    network=net,
                    scroll_steps=args.scroll_steps,
                    verify_interactions=not args.skip_interactions,
                )
            finally:
                server.shutdown()
                server.server_close()

    if args.as_json:
        output = {"payload": asdict(payload), "live": live}
        print(json.dumps(output, indent=2))
    else:
        print(format_markdown_report(payload, live))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
