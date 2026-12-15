"""Unit and integration tests for `devtools.measure_homepage_n1024`."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from devtools import measure_homepage_n1024 as bench


def _write_synthetic_site(root: Path, *, max_n: int = 1024, base_n: int = 324) -> None:
    """Create a minimal deterministic site directory for payload & comparison tests."""
    (root / "assets" / "css").mkdir(parents=True)
    (root / "assets" / "js").mkdir(parents=True)
    (root / "assets" / "fonts").mkdir(parents=True)
    (root / "assets" / "images").mkdir(parents=True)
    (root / "atlas" / "regularized").mkdir(parents=True)
    (root / "atlas-data").mkdir(parents=True)

    (root / "assets" / "css" / "site.css").write_text("body { margin: 0; }\n", encoding="utf-8")
    (root / "assets" / "js" / "theme.js").write_bytes(b"/* theme fixture */\n")
    (root / "assets" / "js" / "atlas-view.js").write_bytes(b"/* view fixture */\n")
    (root / "assets" / "js" / "atlas-canvas.js").write_bytes(b"/* canvas fixture */\n" * 50)
    (root / "assets" / "js" / "atlas-grid.js").write_bytes(b"/* grid fixture */\n")
    (root / "assets" / "fonts" / "prose.woff2").write_bytes(b"wOF2" + b"\x00" * 200)
    (root / "assets" / "images" / "poster.png").write_bytes(b"\x89PNG" + b"\x01" * 500)

    cases = []
    cells_html = []
    for n in range(1, max_n + 1):
        k = int((n - 1) ** 0.5) + 1
        is_grid = n >= (k - 1) ** 2 + max(1, k // 2)
        cases.append(
            {"n": n, "k": k, "side": float(k) if is_grid else k - 0.1, "grid": is_grid}
        )
        if n <= base_n:
            svg_body = (
                f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
                f'<path d="{"M0 0h1v1z" * n}"/></svg>'
            )
            (root / "atlas" / "regularized" / f"n-{n}.svg").write_text(
                svg_body, encoding="utf-8"
            )
            cells_html.append(
                f'<a class="site-atlas-cell" data-atlas-n="{n}" href="cases/{n}.html">'
                f'<img src="atlas/regularized/n-{n}.svg" loading="lazy">'
                f'<span class="site-atlas-n">{n}</span></a>'
            )

    meta = {
        "version": 1,
        "first_n": 1,
        "max_n": max_n,
        "shards": [
            {"id": "1-324", "first_n": 1, "last_n": base_n, "file": "poses-1-324.bin"},
            {
                "id": "325-1024",
                "first_n": base_n + 1,
                "last_n": max_n,
                "file": "poses-325-1024.bin",
            },
        ],
        "cases": cases,
    }
    (root / "atlas-data" / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
    (root / "atlas-data" / "poses-1-324.bin").write_bytes(b"SQPB" + b"\x11" * 4000)
    (root / "atlas-data" / "poses-325-1024.bin").write_bytes(b"SQPB" + b"\x22" * 40000)

    html = (
        "<!doctype html><html><head>"
        '<link rel="stylesheet" href="assets/css/site.css">'
        '<link href="assets/fonts/prose.woff2" as="font" type="font/woff2">'
        "</head><body>"
        '<div class="site-atlas-cells" data-atlas-pose-bundle="atlas-data/">'
        f'<div class="site-atlas-row">{"".join(cells_html)}</div>'
        "</div>"
        '<img src="assets/images/poster.png" loading="lazy">'
        '<script src="assets/js/theme.js"></script>'
        '<script src="assets/js/atlas-view.js"></script>'
        '<script src="assets/js/atlas-canvas.js"></script>'
        '<script src="assets/js/atlas-grid.js"></script>'
        "</body></html>"
    )
    (root / "index.html").write_text(html, encoding="utf-8")


def test_analyze_site_payload_and_svg_comparison(tmp_path: Path) -> None:
    _write_synthetic_site(tmp_path)
    report = bench.analyze_site_payload(tmp_path, page_name="index.html")

    assert report.page_name == "index.html"
    assert report.html.count == 1
    assert report.html_fallback_tile_count == 324
    assert report.html_fallback_atlas_rows_raw > 0
    assert report.css.count == 1
    assert report.js_shared.count == 1
    assert report.js_atlas.count == 3
    assert report.fonts.count == 1
    assert report.pose_meta.count == 1
    assert report.pose_shard_primary.count == 1
    assert report.pose_shard_extended.count == 1
    assert report.non_atlas_images.count == 1
    assert report.fallback_svgs_on_disk.count == 324

    assert report.initial_critical_raw_bytes < report.full_n1024_raw_bytes
    assert (
        report.full_n1024_raw_bytes
        == report.initial_critical_raw_bytes + report.pose_shard_extended.raw_bytes
    )

    comp = report.comparison
    assert comp is not None
    assert comp.cases_base == 324
    assert comp.cases_extended == 1024
    assert comp.squares_base == sum(range(1, 325))
    assert comp.squares_extended == sum(range(1, 1025))
    assert comp.canvas_http_requests == 3
    assert comp.svg_1024_http_requests == 1024
    assert comp.request_reduction_factor > 300
    assert comp.svg_1024_raw_bytes_est > comp.svg_324_raw_bytes
    assert comp.raw_ratio_svg_over_canvas > 1.0

    md = bench.format_markdown_report(report, live=None)
    assert "Stage 1 Critical Total" in md
    assert "Canvas 2D + `SQPB` vs SVG-Based `1..1024` Comparison" in md
    assert "524,800" in md


def test_classify_request_url_buckets() -> None:
    assert (
        bench.classify_request_url("http://127.0.0.1:8765/atlas/regularized/n-11.svg")
        == "atlas_fallback_svg"
    )
    assert (
        bench.classify_request_url("http://127.0.0.1:8765/atlas/house/n-324.svg")
        == "atlas_fallback_svg"
    )
    assert (
        bench.classify_request_url("http://127.0.0.1:8765/atlas-data/meta.json")
        == "pose_meta_json"
    )
    assert (
        bench.classify_request_url("http://127.0.0.1:8765/atlas-data/poses-1-324.bin")
        == "pose_shard_primary"
    )
    assert (
        bench.classify_request_url("http://127.0.0.1:8765/atlas-data/poses-325-1024.bin")
        == "pose_shard_extended"
    )
    assert (
        bench.classify_request_url("http://127.0.0.1:8765/assets/js/atlas-canvas.abc.js")
        == "js"
    )


def test_cli_skip_browser_json_output(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _write_synthetic_site(tmp_path)
    rc = bench.main(["--site-dir", str(tmp_path), "--skip-browser", "--json"])
    assert rc == 0
    captured = capsys.readouterr()
    parsed = json.loads(captured.out)
    assert parsed["live"] is None
    assert parsed["payload"]["comparison"]["cases_extended"] == 1024
