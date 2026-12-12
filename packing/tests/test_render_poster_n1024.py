"""Tests for `devtools.render_poster_n1024` direct PDF, grouped-path SVG, and PNG pipeline."""

from __future__ import annotations

import contextlib
import hashlib
import importlib
import json
import math
import zlib
from io import BytesIO
from pathlib import Path
from xml.etree import ElementTree as ET

import pytest
from PIL import Image

from devtools import overview_sections, render_overview
from devtools.build_atlas_pose_bundle import (
    CaseGeometry,
    SquarePoseFill,
    canonical_grid_shades,
    canonical_grid_squares,
    compile_cases_to_bundle,
    grid_side_for_n,
    house_palette_hexes,
    write_pose_bundle,
)
from devtools.render_poster_n1024 import (
    PDF_MAX_DIMENSION_PT,
    PDF_SIGNATURE,
    PNG_SIGNATURE,
    POSTER_OUTER_MARGIN,
    POSTER_REGULARIZATION_LINE,
    RECEIPT_CONTRACT,
    SUMMARY_CARD_WIDTH,
    SUMMARY_SQUARE_STROKE,
    CairoUnavailableError,
    cairo_available,
    canonical_grid_shade_rects,
    canonical_grid_stroke_segments,
    check_poster,
    compute_poster_layout,
    format_side_caption,
    load_cairocffi,
    load_pose_bundle,
    main,
    parse_pdf_bundle_receipt,
    parse_pdf_mediabox,
    parse_png_bundle_receipt,
    render_grouped_svg,
    render_pdf,
    render_png,
    render_poster,
    square_stroke_width,
)

SVG_NS = "{http://www.w3.org/2000/svg}"
REQUIRES_CAIRO = pytest.mark.skipif(
    not cairo_available(),
    reason="native libcairo is unavailable in this environment",
)


def _synthetic_non_grid_squares(n: int) -> tuple[float, tuple[SquarePoseFill, ...]]:
    """Build a deterministic non-grid packing with rotated & axis-aligned house colors."""
    palette = house_palette_hexes()
    k = grid_side_for_n(n)
    side = float(k) - 0.125
    squares: list[SquarePoseFill] = []
    # Mix pinned right-angle (hue 0), 45-degree diagonal (hue 1), and rotated hue 2/3 fills.
    color_cycle = (palette[0], palette[5], palette[10], palette[15], palette[2])
    for idx in range(n):
        col = idx % k
        row = idx // k
        cx = min(side - 0.5, max(0.5, (col + 0.5) * (side / k)))
        cy = min(side - 0.5, max(0.5, (row + 0.5) * (side / k)))
        if idx % 3 == 0:
            theta = 0.0
            fill = color_cycle[0]
        elif idx % 3 == 1:
            theta = math.pi / 4.0
            fill = color_cycle[1]
        else:
            theta = 0.37
            fill = color_cycle[2 + (idx % 3)]
        squares.append(SquarePoseFill(cx=cx, cy=cy, theta_rad=theta, fill=fill))
    return side, tuple(squares)


def _build_fixture_bundle(
    target_dir: Path,
    *,
    max_n: int = 36,
    primary_shard_max_n: int = 16,
    data_date: str | None = "2026-12-09",
) -> Path:
    """Compile a deterministic two-shard SQPB fixture bundle mixing grid and non-grid cases."""
    non_grid_ns = {5, 10, 11, 17, 18, 19, 26, 27, 28, 29, 30}
    cases: list[CaseGeometry] = []
    for n in range(1, max_n + 1):
        k = grid_side_for_n(n)
        if n in non_grid_ns:
            side, squares = _synthetic_non_grid_squares(n)
            credit = f"Synthetic non-grid fixture n={n}"
        else:
            side = float(k)
            squares = tuple(canonical_grid_squares(n))
            credit = f"Canonical {k}x{k} grid"
        cases.append(CaseGeometry(n=n, side=side, squares=squares, credit=credit))

    bundle = compile_cases_to_bundle(cases, primary_shard_max_n=primary_shard_max_n)
    write_pose_bundle(bundle, target_dir)
    if data_date is not None:
        meta_path = target_dir / "meta.json"
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        meta["data_date"] = data_date
        meta_path.write_text(
            json.dumps(meta, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    return target_dir


def test_layout_math_at_n1024_and_n324() -> None:
    """Verify exact house dimensions and PDF 1.7 compliance at n=1024 and n=324."""
    layout_1024 = compute_poster_layout(1024)
    assert layout_1024.rows == 32
    assert layout_1024.columns == 63
    assert layout_1024.stem == "known-best-1-1024"
    assert layout_1024.width_units == 13181
    assert layout_1024.height_units == 9379
    assert layout_1024.width_in == pytest.approx(137.30, abs=0.01)
    assert layout_1024.height_in == pytest.approx(97.70, abs=0.01)
    assert layout_1024.width_pt == pytest.approx(9885.75, abs=0.01)
    assert layout_1024.height_pt == pytest.approx(7034.25, abs=0.01)
    assert layout_1024.width_pt < PDF_MAX_DIMENSION_PT
    assert layout_1024.height_pt < PDF_MAX_DIMENSION_PT
    assert layout_1024.fits_pdf_17_limit is True
    assert layout_1024.info_scale == pytest.approx(1.75, abs=1e-6)
    assert len(layout_1024.tiles) == 1024
    assert len(layout_1024.grid_markers) == 32

    # Every complete row k ends on the exact common right edge.
    expected_right = layout_1024.width_units - POSTER_OUTER_MARGIN
    for k in range(1, 33):
        last_tile = layout_1024.tiles[k * k - 1]
        assert last_tile.row == k
        assert last_tile.card_x + SUMMARY_CARD_WIDTH == pytest.approx(expected_right, abs=1e-9)

    # Verify parity with existing known-best-1-324 house composite canvas (7497 x 5361).
    layout_324 = compute_poster_layout(324)
    assert (layout_324.rows, layout_324.columns) == (18, 35)
    assert (layout_324.width_units, layout_324.height_units) == (7497, 5361)
    assert layout_324.info_scale == 1.0


def test_canonical_grid_shade_decomposition_matches_per_cell_rule() -> None:
    """O(1) <=5-rectangle shade decomposition matches per-cell canonical grid shading."""
    shades = canonical_grid_shades()
    checked_ns = [*range(1, 105), 323, 324, 999, 1000, 1023, 1024]
    packing_size = 158.0

    for n in checked_ns:
        k = grid_side_for_n(n)
        unit = packing_size / k
        rects_by_shade = canonical_grid_shade_rects(n, k, packing_size)
        total_rects = sum(len(rects) for rects in rects_by_shade.values())
        assert 1 <= total_rects <= 5

        expected_squares = canonical_grid_squares(n, shades=shades)
        expected_shade_at: dict[tuple[int, int], int] = {}
        for sq in expected_squares:
            col = round(sq.cx - 0.5)
            row = round(sq.cy - 0.5)
            expected_shade_at[(col, row)] = shades.index(sq.fill)

        for row in range(k):
            for col in range(k):
                center_x = (col + 0.5) * unit
                center_y = (k - 1 - row + 0.5) * unit
                hits = [
                    shade_idx
                    for shade_idx, rects in rects_by_shade.items()
                    for rx, ry, rw, rh in rects
                    if rx <= center_x <= rx + rw and ry <= center_y <= ry + rh
                ]
                if (col, row) in expected_shade_at:
                    expected_shade = expected_shade_at[(col, row)]
                    assert hits == [expected_shade], f"mismatch at n={n} ({col},{row})"
                else:
                    assert hits == [], f"unoccupied cell covered at n={n} ({col},{row})"

        horizontals, verticals = canonical_grid_stroke_segments(n, k, packing_size)
        for y, _x0, length in horizontals:
            assert 0.0 < y < packing_size
            assert 0.0 < length <= packing_size + 1e-9
        for x, _y0, length in verticals:
            assert 0.0 < x < packing_size
            assert 0.0 < length <= packing_size + 1e-9


def test_render_grouped_svg_valid_compact_and_deterministic(tmp_path: Path) -> None:
    """Grouped-path SVG is valid XML, strongly compressed, and deterministic byte-for-byte."""
    bundle_dir = _build_fixture_bundle(tmp_path / "bundle", max_n=36, primary_shard_max_n=16)
    bundle = load_pose_bundle(bundle_dir, max_n=36)
    layout = compute_poster_layout(bundle.max_n, grid_flags=[c.grid for c in bundle.cases])

    svg_a = tmp_path / "run-a" / "poster.svg"
    svg_b = tmp_path / "run-b" / "poster.svg"
    stats_a = render_grouped_svg(bundle, layout, svg_a)
    stats_b = render_grouped_svg(bundle, layout, svg_b)

    bytes_a = svg_a.read_bytes()
    bytes_b = svg_b.read_bytes()
    assert bytes_a == bytes_b
    assert stats_a.sha256 == stats_b.sha256 == hashlib.sha256(bytes_a).hexdigest()
    assert stats_a.bytes == len(bytes_a)

    root = ET.fromstring(bytes_a.decode("utf-8"))
    assert root.tag == f"{SVG_NS}svg"
    assert root.attrib["viewBox"] == f"0 0 {layout.width_units} {layout.height_units}"
    assert root.attrib["data-date"] == "2026-12-09"
    assert root.attrib["data-max-n"] == "36"
    assert root.attrib["data-bundle-sha256"] == bundle.bundle_sha256

    polygons = root.findall(f".//{SVG_NS}polygon")
    paths = root.findall(f".//{SVG_NS}path")
    assert polygons == []
    assert len(paths) == stats_a.path_elements
    # Total unit squares for n=1..36 is 666; color-grouped <path> count is far smaller.
    assert stats_a.square_count == 666
    assert stats_a.path_elements < stats_a.square_count // 4
    assert stats_a.compression_ratio > 4.0

    # Verify rotated non-grid path commands and canonical grid markers both rendered.
    non_grid_card = root.find(f".//{SVG_NS}g[@data-n='17']")
    assert non_grid_card is not None
    non_grid_paths = non_grid_card.findall(f".//{SVG_NS}path")
    assert len(non_grid_paths) >= 2
    assert any("l" in (node.attrib.get("d") or "") for node in non_grid_paths)
    assert root.findall(f".//{SVG_NS}g[@data-feature='grid-transition']")


def test_load_pose_bundle_subset_and_date_override(tmp_path: Path) -> None:
    """Loading a smaller --max-n subset reads only needed shards and honors date overrides."""
    bundle_dir = _build_fixture_bundle(tmp_path / "bundle", max_n=36, primary_shard_max_n=16)
    subset = load_pose_bundle(bundle_dir, max_n=16, data_date="2026-12-10")
    assert subset.max_n == 16
    assert subset.data_date == "2026-12-10"
    assert subset.total_squares == 136
    assert subset.shards[0] is not None
    assert subset.shards[1] is None


@REQUIRES_CAIRO
def test_render_pdf_and_png_contracts(tmp_path: Path) -> None:
    """Direct cairocffi PDF and PNG satisfy MediaBox, date, size, and receipt rules."""
    bundle_dir = _build_fixture_bundle(tmp_path / "bundle", max_n=36, primary_shard_max_n=16)
    bundle = load_pose_bundle(bundle_dir, max_n=36)
    layout = compute_poster_layout(bundle.max_n, grid_flags=[c.grid for c in bundle.cases])

    pdf_path = tmp_path / "known-best-1-36.pdf"
    pdf_stats = render_pdf(bundle, layout, pdf_path)
    pdf_bytes = pdf_path.read_bytes()
    assert pdf_bytes.startswith(PDF_SIGNATURE)
    assert pdf_stats.bytes == len(pdf_bytes)
    assert pdf_stats.sha256 == hashlib.sha256(pdf_bytes).hexdigest()

    x0, y0, x1, y1 = parse_pdf_mediabox(pdf_bytes)
    assert (x0, y0) == pytest.approx((0.0, 0.0), abs=0.1)
    assert x1 == pytest.approx(layout.width_pt, abs=0.1)
    assert y1 == pytest.approx(layout.height_pt, abs=0.1)
    assert parse_pdf_bundle_receipt(pdf_bytes) == bundle.bundle_sha256

    # Verify deterministic CreationDate / ModDate stamped from bundle.data_date (2026-12-09).
    pdf_streams = [pdf_bytes]
    pos = 0
    while True:
        start = pdf_bytes.find(b"stream\n", pos)
        if start == -1:
            break
        end = pdf_bytes.find(b"endstream", start + 7)
        if end == -1:
            break
        with contextlib.suppress(zlib.error):
            pdf_streams.append(zlib.decompress(pdf_bytes[start + 7 : end]))
        pos = end + 9
    combined_pdf_text = b"\n".join(pdf_streams)
    assert b"20261209120000Z" in combined_pdf_text

    png_path = tmp_path / "known-best-1-36.png"
    png_stats = render_png(bundle, layout, png_path, width_px=1200)
    png_bytes = png_path.read_bytes()
    assert png_bytes.startswith(PNG_SIGNATURE)
    assert png_stats.bytes == len(png_bytes)
    assert png_stats.bytes < 1_000_000
    assert png_stats.sha256 == hashlib.sha256(png_bytes).hexdigest()

    width_px, height_px, embedded_sha = parse_png_bundle_receipt(png_bytes)
    expected_height = round(1200 * layout.height_units / layout.width_units)
    assert (width_px, height_px) == (1200, expected_height)
    assert embedded_sha == bundle.bundle_sha256

    with Image.open(BytesIO(png_bytes)) as img:
        assert img.mode == "P"
        assert img.size == (1200, expected_height)


@REQUIRES_CAIRO
def test_cli_render_receipt_and_check_roundtrip(tmp_path: Path) -> None:
    """CLI emits all three formats + poster-receipt.json, passes --check, and catches drift."""
    bundle_dir = _build_fixture_bundle(tmp_path / "bundle", max_n=16, primary_shard_max_n=16)
    out_dir = tmp_path / "out"

    exit_code = main(
        [
            "--bundle-dir",
            str(bundle_dir),
            "--output-dir",
            str(out_dir),
            "--max-n",
            "16",
            "--data-date",
            "2026-12-09",
            "--formats",
            "pdf,svg,png",
            "--png-width",
            "800",
        ]
    )
    assert exit_code == 0

    receipt_path = out_dir / "poster-receipt.json"
    assert receipt_path.is_file()
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    assert receipt["contract"] == RECEIPT_CONTRACT
    assert receipt["max_n"] == 16
    assert receipt["data_date"] == "2026-12-09"
    assert set(receipt["outputs"]) == {"pdf", "svg", "png"}

    for info in receipt["outputs"].values():
        file_path = out_dir / info["file"]
        raw = file_path.read_bytes()
        assert len(raw) == info["bytes"]
        assert hashlib.sha256(raw).hexdigest() == info["sha256"]

    assert (
        check_poster(
            bundle_dir,
            out_dir,
            max_n=16,
            data_date="2026-12-09",
            formats=("pdf", "svg", "png"),
            png_width=800,
        )
        == []
    )
    assert (
        main(
            [
                "--bundle-dir",
                str(bundle_dir),
                "--output-dir",
                str(out_dir),
                "--max-n",
                "16",
                "--data-date",
                "2026-12-09",
                "--formats",
                "pdf,svg,png",
                "--png-width",
                "800",
                "--check",
            ]
        )
        == 0
    )

    # Negative control: corrupt one byte in SVG and verify --check detects the SHA-256 mismatch.
    svg_file = out_dir / receipt["outputs"]["svg"]["file"]
    svg_file.write_bytes(svg_file.read_bytes() + b" ")
    problems = check_poster(
        bundle_dir,
        out_dir,
        max_n=16,
        data_date="2026-12-09",
        formats=("pdf", "svg", "png"),
        png_width=800,
    )
    assert any("sha256" in problem or "size" in problem for problem in problems)
    assert (
        main(
            [
                "--bundle-dir",
                str(bundle_dir),
                "--output-dir",
                str(out_dir),
                "--max-n",
                "16",
                "--data-date",
                "2026-12-09",
                "--formats",
                "pdf,svg,png",
                "--png-width",
                "800",
                "--check",
            ]
        )
        == 1
    )


def test_render_poster_svg_only_without_cairo(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """SVG-only rendering succeeds cleanly even when native libcairo is unavailable."""
    bundle_dir = _build_fixture_bundle(tmp_path / "bundle", max_n=16, primary_shard_max_n=16)
    out_dir = tmp_path / "svg-only"

    def _fail_import(name: str, package: str | None = None) -> object:
        if name == "cairocffi":
            raise OSError("simulated missing libcairo")
        return importlib.import_module(name, package)

    monkeypatch.setattr("devtools.render_poster_n1024.importlib.import_module", _fail_import)
    with pytest.raises(CairoUnavailableError, match="libcairo"):
        load_cairocffi()

    receipt = render_poster(
        bundle_dir,
        out_dir,
        max_n=16,
        formats=("svg",),
    )
    assert set(receipt["outputs"]) == {"svg"}
    assert check_poster(bundle_dir, out_dir, max_n=16, formats=("svg",)) == []


def test_polished_poster_typography_badges_and_stroke_tapering(tmp_path: Path) -> None:
    """Verify house legend copy, italic `s`, badges, deg-gap shortening, and stroke tapering."""
    assert "Squares Project regularized views" in POSTER_REGULARIZATION_LINE
    assert "SQPB" not in POSTER_REGULARIZATION_LINE

    # Stroke stays exact 0.42 through side=18 (n<=324) and tapers proportionally at side=32.
    assert square_stroke_width(4.0) == pytest.approx(SUMMARY_SQUARE_STROKE)
    assert square_stroke_width(18.0) == pytest.approx(SUMMARY_SQUARE_STROKE)
    assert 0.20 < square_stroke_width(32.0) < SUMMARY_SQUARE_STROKE

    # Long degree captions step down from 5 to 4 decimals without weakening the upper bound.
    caption_128 = format_side_caption(
        128, 12, 11.8250612, is_grid=False, proved_optimal=False, degree=40
    )
    assert caption_128 == "s(128) ≤ 11.8251"
    caption_11 = format_side_caption(
        11, 4, 3.87708359, is_grid=False, proved_optimal=True, degree=8
    )
    assert caption_11 == "s(11) = 3.87708"

    # SVG carries clean house attribution, two-column legend, italic s, and all badge types.
    bundle_dir = _build_fixture_bundle(tmp_path / "bundle", max_n=16, primary_shard_max_n=16)
    bundle = load_pose_bundle(bundle_dir, max_n=16)
    layout = compute_poster_layout(bundle.max_n, grid_flags=[c.grid for c in bundle.cases])
    svg_path = tmp_path / "polished.svg"
    render_grouped_svg(bundle, layout, svg_path)
    svg_text = svg_path.read_text(encoding="utf-8")

    assert "Squares Project regularized views" in svg_text
    assert "SQPB bundle" not in svg_text
    assert "proved optimal" in svg_text
    assert "exact value known" in svg_text
    assert "only known numerically" in svg_text
    assert "rigid (" in svg_text
    assert 'font-style="italic"' in svg_text
    # Case 16 is a perfect 4x4 square tiling: O, =, and R badges.
    assert bundle.cases[15].badges == (("O", True), ("=", True), ("R", True))
    # Case 5 in the synthetic non-grid fixture has only_numerical badge `≈`.
    assert bundle.cases[4].badges == (("≈", False),)


def test_site_posters_three_card_wiring_and_default_invariance(tmp_path: Path) -> None:
    """`--poster-1024-dir` wires the 3rd poster while default builds stay byte-identical."""
    # Default posters.html and overview_page stay 100% identical to the 2-poster 1..324 build.
    default_posters = render_overview.posters_page()
    explicit_false_posters = render_overview.posters_page(include_1024=False)
    assert default_posters.html == explicit_false_posters.html
    assert "known-best-1-1024" not in default_posters.html
    assert default_posters.html.count('type="application/pdf"') == 2
    assert "square-packings-100-20261008.pdf" in default_posters.html
    assert "square-packings-324-20261008.pdf" in default_posters.html
    assert overview_sections.pdf_note() == overview_sections.pdf_note(include_1024=False)
    assert "known-best-1-1024.svg" not in overview_sections.pdf_note()

    # Create a staged 1..1024 poster directory with a valid PNG preview.
    staged = tmp_path / "posters-1-1024"
    staged.mkdir()
    (staged / "known-best-1-1024.pdf").write_bytes(b"%PDF-1.7\n%%EOF\n")
    (staged / "known-best-1-1024.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"/>\n', encoding="utf-8"
    )
    Image.new("RGB", (2400, 1708), color=(255, 255, 255)).save(
        staged / "known-best-1-1024.png", format="PNG"
    )

    loaded = render_overview.load_poster_1024_files(staged)
    assert set(loaded) == set(render_overview.POSTER_1024_FILES)

    # Enabling include_1024 adds the 3rd PDF card and SVG link on posters.html.
    three_posters = render_overview.posters_page(include_1024=True, poster_1024_dir=staged)
    assert three_posters.html.count('type="application/pdf"') == 3
    assert 'href="square-packings-100-20261008.pdf"' in three_posters.html
    assert 'href="square-packings-324-20261008.pdf"' in three_posters.html
    assert 'href="known-best-1-1024.pdf"' in three_posters.html
    assert 'src="known-best-1-1024.png"' in three_posters.html
    assert 'width="2400" height="1708"' in three_posters.html
    assert 'href="known-best-1-1024.svg">1 to 1,024</a>' in three_posters.html

    # Homepage Download PDF and Visuals card switch cleanly when include_1024=True,
    # while default overview_page keeps the 324-case poster unchanged.
    default_home = render_overview.overview_page()
    home_1024 = render_overview.overview_page(include_1024=True, poster_1024_dir=staged)
    assert "known-best-1-1024.pdf" not in default_home.html
    assert 'href="square-packings-324-20261008.pdf"' in default_home.html
    assert 'href="known-best-1-1024.pdf"' in home_1024.html
    assert 'src="known-best-1-1024.png"' in home_1024.html

    # Site file copy & staleness roundtrip.
    out_site = tmp_path / "site"
    out_site.mkdir()
    assert sorted(render_overview.stale_poster_1024_files(out_site, loaded)) == sorted(
        render_overview.POSTER_1024_FILES
    )
    render_overview.write_poster_1024_files(out_site, loaded)
    assert render_overview.stale_poster_1024_files(out_site, loaded) == []
    for name in render_overview.POSTER_1024_FILES:
        assert (out_site / name).read_bytes() == loaded[name]

    # Missing staged file raises cleanly.
    (staged / "known-best-1-1024.svg").unlink()
    with pytest.raises(FileNotFoundError, match=r"known-best-1-1024\.svg"):
        render_overview.load_poster_1024_files(staged)
