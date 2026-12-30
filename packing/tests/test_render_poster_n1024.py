"""Tests for `devtools.render_poster_n1024` direct PDF, grouped-path SVG, and PNG pipeline."""

from __future__ import annotations

import contextlib
import hashlib
import importlib
import json
import math
import re
import zlib
from decimal import Decimal
from io import BytesIO
from pathlib import Path
from xml.etree import ElementTree as ET

import pytest
from PIL import Image

from devtools import atlas_print_font, overview_sections, render_overview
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
    BORDER_HEX,
    DEFAULT_ROW_SCALE_END,
    DEFAULT_ROW_SCALE_START,
    PDF_MAX_DIMENSION_PT,
    PDF_SIGNATURE,
    PNG_SIGNATURE,
    POSTER_BODY_LINE_PITCH,
    POSTER_BODY_SIZE,
    POSTER_BOUND_DEGREE_GAP,
    POSTER_EXPLAINER_LINES,
    POSTER_GRID_MARKER_SIZE,
    POSTER_INFO_MAX_SCALE,
    POSTER_OUTER_MARGIN,
    POSTER_PROBLEM_LINE_PITCH,
    POSTER_PROBLEM_SIZE,
    POSTER_REGULARIZATION_LINE,
    POSTER_TITLE,
    POSTER_TITLE_SIZE,
    POSTER_TITLE_TRACKING,
    POSTER_WEBSITE,
    RECEIPT_CONTRACT,
    REFERENCE_FRAME_HEX,
    SUMMARY_BADGE_GAP,
    SUMMARY_BADGE_SIZE,
    SUMMARY_CARD_RIGHT_INSET,
    SUMMARY_CONTAINER_STROKE,
    SUMMARY_LABEL_SIZE,
    SUMMARY_OUTLINE_GAP,
    SUMMARY_PACKING_SIZE,
    SUMMARY_SMALL_SIZE,
    SUMMARY_SQUARE_STROKE,
    CairoUnavailableError,
    PoseBundle,
    build_info_block_plan,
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
    row_scale_factor,
    square_stroke_width,
)
from tests import site_renders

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
    """Verify monotonic power-law per-row scaling, merged top row, and PDF 1.7 fit."""
    layout_1024 = compute_poster_layout(1024)
    assert layout_1024.rows == 32
    assert layout_1024.physical_rows == 31
    assert layout_1024.columns == 63
    assert layout_1024.stem == "known-best-1-1024"
    assert layout_1024.row_scale_start == DEFAULT_ROW_SCALE_START == 2.8
    assert layout_1024.row_scale_end == DEFAULT_ROW_SCALE_END == 0.9
    assert layout_1024.widest_row == 32
    assert layout_1024.width_units == 10982
    assert layout_1024.height_units == 10827
    assert layout_1024.width_in == pytest.approx(114.40, abs=0.01)
    assert layout_1024.height_in == pytest.approx(112.78, abs=0.01)
    assert layout_1024.width_pt == pytest.approx(8236.50, abs=0.01)
    assert layout_1024.height_pt == pytest.approx(8120.25, abs=0.01)
    assert layout_1024.width_pt < PDF_MAX_DIMENSION_PT
    assert layout_1024.height_pt < PDF_MAX_DIMENSION_PT
    assert layout_1024.fits_pdf_17_limit is True
    assert layout_1024.info_scale == pytest.approx(POSTER_INFO_MAX_SCALE, abs=1e-6)
    assert len(layout_1024.tiles) == 1024
    assert len(layout_1024.grid_markers) == 32
    assert len(layout_1024.row_layouts) == 31

    # Strictly monotonic shifted power-law scaling from 2.8x (physical row 1) to 0.9x (row 31).
    assert layout_1024.row_layouts[0].physical_row == 1
    assert layout_1024.row_layouts[0].mathematical_rows == (1, 2)
    assert layout_1024.row_layouts[0].card_count == 4
    assert layout_1024.row_layouts[0].scale == pytest.approx(2.8, abs=1e-9)
    assert layout_1024.row_layouts[0].packing_size == pytest.approx(158.0 * 2.8, abs=1e-9)
    assert layout_1024.row_layouts[0].width == pytest.approx(2158.8, abs=1e-6)
    assert layout_1024.row_layouts[1].physical_row == 2
    assert layout_1024.row_layouts[1].row == 3
    assert layout_1024.row_layouts[1].width == pytest.approx(2411.79, abs=0.02)
    assert layout_1024.row_layouts[16].scale == pytest.approx(
        row_scale_factor(17, 31), abs=1e-9
    )
    assert layout_1024.row_layouts[30].physical_row == 31
    assert layout_1024.row_layouts[30].row == 32
    assert layout_1024.row_layouts[30].scale == pytest.approx(0.9, abs=1e-9)
    assert layout_1024.row_layouts[30].packing_size == pytest.approx(142.2, abs=1e-9)
    assert layout_1024.row_layouts[30].width == pytest.approx(
        layout_1024.max_row_width, abs=1e-9
    )
    row_widths = [row.width for row in layout_1024.row_layouts]
    assert all(row_widths[idx] > row_widths[idx - 1] for idx in range(1, len(row_widths)))

    # Every complete physical row ends on the exact common right edge (n = 4, 9, 16, ..., 1024).
    expected_right = layout_1024.width_units - POSTER_OUTER_MARGIN
    expected_packing_right = expected_right - SUMMARY_CARD_RIGHT_INSET
    for p in range(1, layout_1024.physical_rows + 1):
        k = p + 1
        last_tile = layout_1024.tiles[k * k - 1]
        assert last_tile.row == k
        assert last_tile.physical_row == p
        assert last_tile.card_x + last_tile.card_width == pytest.approx(
            expected_right, abs=1e-9
        )
        assert last_tile.packing_x + last_tile.packing_size == pytest.approx(
            expected_packing_right, abs=1e-9
        )

    # Single-case max_n=1 stays a single physical row at scale 1.0 with 1x1 GRID marker.
    layout_1 = compute_poster_layout(1)
    assert row_scale_factor(1, 1) == 1.0
    assert layout_1.rows == 1
    assert layout_1.physical_rows == 1
    assert len(layout_1.row_layouts) == 1
    assert layout_1.row_layouts[0].scale == 1.0
    assert layout_1.row_layouts[0].physical_row == 1
    assert layout_1.row_layouts[0].mathematical_rows == (1,)
    assert layout_1.tiles[0].row == 1
    assert layout_1.tiles[0].physical_row == 1
    assert layout_1.tiles[0].segment == "grid"
    assert layout_1.tiles[0].packing_size == pytest.approx(SUMMARY_PACKING_SIZE)
    assert len(layout_1.grid_markers) == 1
    assert layout_1.grid_markers[0].label == "1\u00d71 GRID"

    # Uniform row scale (1.0 -> 1.0) preserves tightened ~36% smaller horizontal gap (27.85 u).
    assert math.isclose(SUMMARY_OUTLINE_GAP, 27.85, abs_tol=1e-6)
    uniform_1024 = compute_poster_layout(1024, row_scale_start=1.0, row_scale_end=1.0)
    assert uniform_1024.physical_rows == 31
    assert (uniform_1024.width_units, uniform_1024.height_units) == (12162, 8339)
    assert uniform_1024.widest_row == 32
    assert all(
        row.packing_size == pytest.approx(SUMMARY_PACKING_SIZE)
        for row in uniform_1024.row_layouts
    )

    # Verify 18-row (17 physical rows) layout keeps 1.0 information scale.
    layout_324 = compute_poster_layout(324)
    assert (layout_324.rows, layout_324.physical_rows, layout_324.columns) == (18, 17, 35)
    assert (layout_324.width_units, layout_324.height_units) == (6270, 6280)
    assert layout_324.info_scale == 1.0


def test_merged_physical_row_one_geometry_markers_and_svg(tmp_path: Path) -> None:
    """n=1 joins n=2..4 on physical row 1 with clear 1x1 GRID and 2x2 GRID labels."""
    layout = compute_poster_layout(1024)
    row1 = layout.row_layouts[0]
    t1, t2, t3, t4, t5 = layout.tiles[:5]

    # n=1..4 share physical row 1 and identical packing_y / packing_size, preserving math row k.
    assert [t.physical_row for t in (t1, t2, t3, t4)] == [1, 1, 1, 1]
    assert [t.row for t in (t1, t2, t3, t4)] == [1, 2, 2, 2]
    assert [t.segment for t in (t1, t2, t3, t4)] == ["grid", "grid", "grid", "grid"]
    assert t1.packing_y == pytest.approx(t2.packing_y, abs=1e-9)
    assert t2.packing_y == pytest.approx(t3.packing_y, abs=1e-9)
    assert t3.packing_y == pytest.approx(t4.packing_y, abs=1e-9)
    assert all(
        t.packing_size == pytest.approx(row1.packing_size, abs=1e-9) for t in (t1, t2, t3, t4)
    )
    assert (t5.row, t5.physical_row) == (3, 2)
    assert t5.packing_y > t1.packing_y + row1.packing_size

    # Gap between n=1 and n=2 equals hgap_1 + grid_gap_1; gaps within 2..4 equal hgap_1.
    gap_1_2 = t2.packing_x - (t1.packing_x + t1.packing_size)
    assert gap_1_2 == pytest.approx(row1.horizontal_gap + row1.grid_gap, abs=1e-9)
    assert t3.packing_x - (t2.packing_x + t2.packing_size) == pytest.approx(
        row1.horizontal_gap, abs=1e-9
    )
    assert t4.packing_x - (t3.packing_x + t3.packing_size) == pytest.approx(
        row1.horizontal_gap, abs=1e-9
    )

    # Both 1x1 GRID and 2x2 GRID markers sit on physical row 1 with generous clearance.
    row1_markers = [m for m in layout.grid_markers if m.physical_row == 1]
    assert [(m.row, m.first_grid_n, m.label) for m in row1_markers] == [
        (1, 1, "1\u00d71 GRID"),
        (2, 2, "2\u00d72 GRID"),
    ]
    m1, m2 = row1_markers
    dec_size = Decimal(str(POSTER_GRID_MARKER_SIZE))
    _l1, top1, _r1, bot1 = (float(v) for v in atlas_print_font.ink_bounds(m1.label, dec_size))
    _l2, top2, _r2, bot2 = (float(v) for v in atlas_print_font.ink_bounds(m2.label, dec_size))

    # For rotate(-90) in y-down coords, ink x-span is [center_x + ink_top, center_x + bottom].
    m1_left_x, m1_right_x = m1.center_x + top1, m1.center_x + bot1
    m2_left_x, m2_right_x = m2.center_x + top2, m2.center_x + bot2
    n1_left_stroke = t1.packing_x - SUMMARY_CONTAINER_STROKE / 2.0
    n1_right_stroke = t1.packing_x + t1.packing_size + SUMMARY_CONTAINER_STROKE / 2.0
    n2_left_stroke = t2.packing_x - SUMMARY_CONTAINER_STROKE / 2.0

    assert m1_left_x > 0.0
    assert n1_left_stroke - m1_right_x > 50.0
    assert m2_left_x - n1_right_stroke > 100.0
    assert n2_left_stroke - m2_right_x > 50.0

    # Small max_n=2 and max_n=4 merge onto 1 physical row at scale 1.0 with clear markers.
    for small_n in (2, 4):
        small = compute_poster_layout(small_n)
        assert (small.rows, small.physical_rows) == (2, 1)
        assert small.row_layouts[0].scale == 1.0
        assert len(small.grid_markers) == 2
        sm1, sm2 = small.grid_markers
        st1, st2 = small.tiles[0], small.tiles[1]
        st1_right_stroke = st1.packing_x + st1.packing_size + SUMMARY_CONTAINER_STROKE / 2.0
        st2_left_stroke = st2.packing_x - SUMMARY_CONTAINER_STROKE / 2.0
        assert sm1.center_x + top1 > 0.0
        assert (sm2.center_x + top2) - st1_right_stroke > 20.0
        assert st2_left_stroke - (sm2.center_x + bot2) > 20.0

    # SVG output emits both data-row and data-physical-row on cards and grid-transition markers.
    bundle_dir = _build_fixture_bundle(tmp_path / "bundle", max_n=36, primary_shard_max_n=16)
    bundle = load_pose_bundle(bundle_dir, max_n=36)
    fx_layout = compute_poster_layout(bundle.max_n, grid_flags=[c.grid for c in bundle.cases])
    svg_path = tmp_path / "merged-row1.svg"
    render_grouped_svg(bundle, fx_layout, svg_path)
    root = ET.fromstring(svg_path.read_text(encoding="utf-8"))

    for n_val, expected_row, expected_phys in (
        (1, "1", "1"),
        (2, "2", "1"),
        (3, "2", "1"),
        (4, "2", "1"),
        (5, "3", "2"),
        (6, "3", "2"),
    ):
        card = root.find(f".//{SVG_NS}g[@data-n='{n_val}']")
        assert card is not None
        assert card.attrib["data-row"] == expected_row
        assert card.attrib["data-physical-row"] == expected_phys
        if n_val <= 4:
            assert card.attrib["data-segment"] == "grid"

    svg_row1_markers = root.findall(
        f".//{SVG_NS}g[@data-feature='grid-transition'][@data-physical-row='1']"
    )
    assert len(svg_row1_markers) == 2
    marker_labels: list[tuple[str, str | None]] = []
    for node in svg_row1_markers:
        text_node = node.find(f"{SVG_NS}text")
        assert text_node is not None
        marker_labels.append((node.attrib["data-first-grid-n"], text_node.text))
    assert marker_labels == [("1", "1\u00d71 GRID"), ("2", "2\u00d72 GRID")]
    sq_ns = "{https://squaremath.org/ns/sqpack}"
    meta_map = {node.attrib["name"]: node.text for node in root.findall(f".//{sq_ns}value")}
    assert meta_map["rows"] == "6"
    assert meta_map["physical-rows"] == "5"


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
    assert receipt["rows"] == 4
    assert receipt["physical_rows"] == 3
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

    # Unit-square border scales proportionally to drawn unit-square size using the
    # 8x8 reference grid ratio (`0.42 / (158 / 8)`), capped at SUMMARY_CONTAINER_STROKE.
    assert square_stroke_width(8.0) == pytest.approx(SUMMARY_SQUARE_STROKE)
    assert square_stroke_width(4.0) == pytest.approx(SUMMARY_SQUARE_STROKE * 2.0)
    assert square_stroke_width(1.0) == pytest.approx(SUMMARY_CONTAINER_STROKE)
    assert square_stroke_width(18.0) == pytest.approx(SUMMARY_SQUARE_STROKE * (8.0 / 18.0))
    assert square_stroke_width(32.0) == pytest.approx(SUMMARY_SQUARE_STROKE * (8.0 / 32.0))
    assert square_stroke_width(32.0, packing_size=SUMMARY_PACKING_SIZE * 0.9) == pytest.approx(
        SUMMARY_SQUARE_STROKE * (8.0 / 32.0) * 0.9
    )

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
    svg_root = ET.fromstring(svg_text)
    flat_text = " ".join("".join(el.itertext()) for el in svg_root.findall(f".//{SVG_NS}text"))

    assert "Squares Project regularized views" in flat_text
    assert "SQPB bundle" not in svg_text
    assert "proved optimal" in flat_text
    assert "exact value known" in flat_text
    assert "only known numerically" in flat_text
    assert "rigid (" in flat_text
    assert 'font-style="italic"' in svg_text
    assert POSTER_WEBSITE == "squaremath.org"
    assert 'data-feature="website"' in svg_text
    assert POSTER_WEBSITE in flat_text
    assert 'data-feature="poster-subtitle"' not in svg_text
    assert "= 1 to " not in flat_text
    assert 'data-feature="credit-packings"' in svg_text
    assert 'data-feature="credit-lower-bounds"' in svg_text
    assert 'data-feature="credit-optimality"' in svg_text
    assert 'data-feature="credit-formalizations"' in svg_text
    assert "Best packings due to" in flat_text
    assert "Lower bounds due to" in flat_text
    assert "Optimality proofs due to" in flat_text
    assert "Formalizations (" in flat_text
    assert "Vlasenko" in flat_text
    assert "chelokot" not in flat_text
    # Case 16 is a perfect 4x4 square tiling: O, =, and R badges.
    assert bundle.cases[15].badges == (("O", True), ("=", True), ("R", True))
    # Case 5 in the synthetic non-grid fixture has only_numerical badge `≈`.
    assert bundle.cases[4].badges == (("≈", False),)


def test_row_reference_frames_stroke_parity_fixed_opt_out_and_fixed_typography(
    tmp_path: Path,
) -> None:
    """Verify outer k x k reference frames, stroke parity, bottom-left flush, and CLI."""
    bundle_dir = _build_fixture_bundle(tmp_path / "bundle", max_n=36, primary_shard_max_n=16)
    bundle = load_pose_bundle(bundle_dir, max_n=36)
    layout = compute_poster_layout(bundle.max_n, grid_flags=[c.grid for c in bundle.cases])

    row_svg = tmp_path / "row-sized.svg"
    render_grouped_svg(bundle, layout, row_svg, row_sizing=True)
    root = ET.fromstring(row_svg.read_text(encoding="utf-8"))

    assert root.attrib["data-packing-sizing"] == "row"
    assert root.attrib["data-row-scale"] == "2.8:0.9"
    assert root.attrib["data-revision"] == bundle.data_revision
    assert re.fullmatch(r"[0-9a-f]{6}", bundle.data_revision)
    assert root.find(f".//{SVG_NS}g[@data-feature='row-reference-legend']") is not None
    website_node = root.find(f".//{SVG_NS}text[@data-feature='website']")
    assert website_node is not None
    assert website_node.text == "squaremath.org"
    assert root.find(f".//{SVG_NS}text[@data-feature='poster-subtitle']") is None
    stamp_node = root.find(f".//{SVG_NS}text[@data-feature='release-stamp']")
    assert stamp_node is not None
    assert stamp_node.text is not None
    assert " in" not in stamp_node.text
    assert "\u00d7" not in stamp_node.text
    assert stamp_node.text.endswith(f" \u00b7 {bundle.data_revision}")

    # Explicit --revision CLI override normalizes to 6 lowercase hex chars in stamp & receipt.
    rev_out = tmp_path / "rev_out"
    assert (
        main(
            [
                "--bundle-dir",
                str(bundle_dir),
                "--output-dir",
                str(rev_out),
                "--max-n",
                "36",
                "--data-date",
                "2026-12-13",
                "--revision",
                "DEADBEEF1234",
                "--formats",
                "svg",
            ]
        )
        == 0
    )
    rev_root = ET.fromstring((rev_out / "known-best-1-36.svg").read_text(encoding="utf-8"))
    assert rev_root.attrib["data-revision"] == "deadbe"
    rev_stamp = rev_root.find(f".//{SVG_NS}text[@data-feature='release-stamp']")
    assert rev_stamp is not None
    assert rev_stamp.text == "December 13, 2026 \u00b7 deadbe"
    rev_receipt = json.loads((rev_out / "poster-receipt.json").read_text(encoding="utf-8"))
    assert rev_receipt["data_revision"] == "deadbe"
    assert (
        main(
            [
                "--bundle-dir",
                str(bundle_dir),
                "--output-dir",
                str(rev_out),
                "--max-n",
                "36",
                "--data-date",
                "2026-12-13",
                "--revision",
                "deadbe",
                "--formats",
                "svg",
                "--check",
            ]
        )
        == 0
    )

    # Swapped legend columns: visual/color/notation on the left, status badges on the right.
    legend_group = root.find(f".//{SVG_NS}g[@data-feature='evidence-legend']")
    assert legend_group is not None
    legend_x_by_text: dict[str, float] = {}
    for node in legend_group.findall(f"{SVG_NS}text[@data-feature='legend-label']"):
        full_text = "".join(node.itertext())
        legend_x_by_text[full_text] = float(node.attrib["x"])
    left_visual_labels = [
        x
        for text, x in legend_x_by_text.items()
        if any(
            marker in text
            for marker in (
                "distinct tilt angles",
                "full-side contacts",
                "algebraic degree",
                "recent result",
            )
        )
    ]
    right_status_labels = [
        x
        for text, x in legend_x_by_text.items()
        if any(
            marker in text
            for marker in (
                "proved optimal",
                "exact value known",
                "only known numerically",
                "rigid (",
            )
        )
    ]
    assert len(left_visual_labels) == 4
    assert len(right_status_labels) == 4
    assert max(left_visual_labels) < min(right_status_labels)

    expected_stroke = f"{SUMMARY_CONTAINER_STROKE:g}"
    grid_ns = {1, 4, 9, 16, 25, 36}
    non_grid_ns = {5, 10, 11, 17, 18, 19, 26, 27, 28, 29, 30}

    for case, tile in zip(bundle.cases, layout.tiles, strict=True):
        card = root.find(f".//{SVG_NS}g[@data-n='{case.n}']")
        assert card is not None
        ref = card.find(f"{SVG_NS}rect[@data-feature='row-reference-frame']")
        box = card.find(f"{SVG_NS}rect[@data-feature='container-outline']")
        assert box is not None
        assert box.attrib["stroke"] == BORDER_HEX
        assert box.attrib["stroke-width"] == expected_stroke

        # Typography stays fixed across all rows despite 2.0x -> 0.9x square scaling.
        label = card.find(f"{SVG_NS}text[@data-feature='packing-label']")
        bound = card.find(f"{SVG_NS}text[@data-feature='side-bound']")
        assert label is not None
        assert label.attrib["font-size"] == f"{SUMMARY_LABEL_SIZE:g}"
        assert bound is not None
        assert bound.attrib["font-size"] == f"{SUMMARY_SMALL_SIZE:g}"

        if case.n in grid_ns:
            assert ref is None
            assert float(box.attrib["width"]) == pytest.approx(tile.packing_size, abs=0.02)
        elif case.n in non_grid_ns:
            assert ref is not None
            # Outer gray frame precedes black container, with distinct color and equal width.
            children = list(card)
            assert children.index(ref) < children.index(box)
            assert ref.attrib["stroke"] == REFERENCE_FRAME_HEX
            assert ref.attrib["stroke"] != box.attrib["stroke"]
            assert ref.attrib["stroke-width"] == box.attrib["stroke-width"] == expected_stroke
            # Flush bottom-left alignment: draw_x == ref_x and draw_y + draw_h == ref_y + ref_h.
            ref_x, ref_y = float(ref.attrib["x"]), float(ref.attrib["y"])
            ref_w, ref_h = float(ref.attrib["width"]), float(ref.attrib["height"])
            box_x, box_y = float(box.attrib["x"]), float(box.attrib["y"])
            box_w, box_h = float(box.attrib["width"]), float(box.attrib["height"])
            assert ref_w == pytest.approx(tile.packing_size, abs=0.02)
            assert box_x == pytest.approx(ref_x, abs=1e-9)
            assert box_y + box_h == pytest.approx(ref_y + ref_h, abs=1e-9)
            assert box_w == pytest.approx(ref_w * (case.side / case.k), abs=0.02)

    # --fixed-sizing opt-out omits all reference frames and passes --check --fixed-sizing.
    fixed_out = tmp_path / "fixed-out"
    assert (
        main(
            [
                "--bundle-dir",
                str(bundle_dir),
                "--output-dir",
                str(fixed_out),
                "--max-n",
                "36",
                "--formats",
                "svg",
                "--fixed-sizing",
            ]
        )
        == 0
    )
    fixed_root = ET.fromstring((fixed_out / "known-best-1-36.svg").read_text(encoding="utf-8"))
    assert fixed_root.attrib["data-packing-sizing"] == "fixed"
    assert fixed_root.findall(f".//{SVG_NS}rect[@data-feature='row-reference-frame']") == []
    assert fixed_root.find(f".//{SVG_NS}g[@data-feature='row-reference-legend']") is None
    assert (
        main(
            [
                "--bundle-dir",
                str(bundle_dir),
                "--output-dir",
                str(fixed_out),
                "--max-n",
                "36",
                "--formats",
                "svg",
                "--fixed-sizing",
                "--check",
            ]
        )
        == 0
    )
    # Checking without --fixed-sizing detects sizing mismatch.
    assert (
        main(
            [
                "--bundle-dir",
                str(bundle_dir),
                "--output-dir",
                str(fixed_out),
                "--max-n",
                "36",
                "--formats",
                "svg",
                "--check",
            ]
        )
        == 1
    )

    # --uniform-row-scale CLI roundtrip works cleanly and detects scale drift.
    uniform_out = tmp_path / "uniform-out"
    assert (
        main(
            [
                "--bundle-dir",
                str(bundle_dir),
                "--output-dir",
                str(uniform_out),
                "--max-n",
                "36",
                "--formats",
                "svg",
                "--uniform-row-scale",
            ]
        )
        == 0
    )
    assert (
        main(
            [
                "--bundle-dir",
                str(bundle_dir),
                "--output-dir",
                str(uniform_out),
                "--max-n",
                "36",
                "--formats",
                "svg",
                "--uniform-row-scale",
                "--check",
            ]
        )
        == 0
    )
    assert (
        main(
            [
                "--bundle-dir",
                str(bundle_dir),
                "--output-dir",
                str(uniform_out),
                "--max-n",
                "36",
                "--formats",
                "svg",
                "--check",
            ]
        )
        == 1
    )


def test_per_row_scaling_no_caption_or_info_block_collisions() -> None:
    """Verify row 32 captions/badges fit inside 0.9x width and info block clears all rows."""

    def text_width(text: str, size: float) -> float:
        return float(atlas_print_font.text_width(text, Decimal(str(round(size, 4)))))

    layout = compute_poster_layout(1024)
    row32_size = layout.row_layouts[30].packing_size
    assert layout.row_layouts[30].row == 32
    assert row32_size == pytest.approx(142.2, abs=1e-6)

    # Row 32 worst-case n=1024 with all 3 badges [O][=][R] fits strictly inside 142.2 u.
    n1024_width = text_width("1024", SUMMARY_LABEL_SIZE)
    three_badges_width = 3 * SUMMARY_BADGE_SIZE + 2 * SUMMARY_BADGE_GAP
    assert n1024_width + three_badges_width < row32_size - 8.0

    # Long high-degree caption on a 0.9x row shortens cleanly without weakening the upper bound.
    caption_tight = format_side_caption(
        999,
        32,
        31.825043,
        is_grid=False,
        proved_optimal=False,
        degree=42,
        max_width=row32_size,
    )
    assert caption_tight == "s(999) ≤ 31.83"
    cap_width = text_width(caption_tight, SUMMARY_SMALL_SIZE)
    deg_width = text_width("deg 42", SUMMARY_SMALL_SIZE)
    assert cap_width + POSTER_BOUND_DEGREE_GAP + deg_width <= row32_size

    # Moderate deg 2 on row 32 keeps 3 decimals and clears POSTER_BOUND_DEGREE_GAP.
    caption_deg2 = format_side_caption(
        999,
        32,
        31.825043,
        is_grid=False,
        proved_optimal=False,
        degree=2,
        max_width=row32_size,
    )
    assert caption_deg2 == "s(999) ≤ 31.826"
    assert (
        text_width(caption_deg2, SUMMARY_SMALL_SIZE)
        + POSTER_BOUND_DEGREE_GAP
        + text_width("deg 2", SUMMARY_SMALL_SIZE)
        <= row32_size
    )

    # Corner info block (swapped legend + categorized credits + colophon) mirrors the
    # triangle diagonal cleanly and clears every row by > 1,500 units.
    stub_bundle = PoseBundle(
        bundle_dir=Path(),
        max_n=1024,
        meta={},
        cases=(),
        shards=(),
        palette=(),
        palette_rgb=(),
        grid_shades=(),
        grid_shades_rgb=(),
        grid_fill="#26735d",
        data_date="2026-12-12",
        bundle_sha256="0" * 64,
        grid_cases=466,
        non_grid_cases=558,
        proved_optimal_cases=138,
        total_squares=524_800,
        exact_value_cases=621,
        only_numerical_cases=403,
        known_rigid_cases=36,
    )
    plan = build_info_block_plan(stub_bundle, layout, row_sizing=True)
    s = layout.info_scale
    left = layout.info_left
    top = layout.info_top
    body_size = POSTER_BODY_SIZE * s

    title_right = (
        left
        + text_width(POSTER_TITLE, POSTER_TITLE_SIZE * s)
        + len(POSTER_TITLE) * POSTER_TITLE_TRACKING * s
    )
    exp_right = max(
        left + text_width("".join(t for t, _ in line), POSTER_PROBLEM_SIZE * s)
        for line in POSTER_EXPLAINER_LINES
    )
    dec_marker = Decimal(str(POSTER_GRID_MARKER_SIZE))
    _ml, marker1_top, _mr, _mb = (
        float(v) for v in atlas_print_font.ink_bounds(layout.grid_markers[0].label, dec_marker)
    )
    marker1_left_x = layout.grid_markers[0].center_x + marker1_top

    spans: list[tuple[float, float, float, str]] = [
        (top, plan.title_y + 20.0, title_right, "title"),
        (
            plan.explainer_y - POSTER_PROBLEM_SIZE * s,
            plan.explainer_y + POSTER_PROBLEM_LINE_PITCH * s + 20.0,
            exp_right,
            "explainer",
        ),
        (
            plan.legend_top_y - body_size,
            plan.legend_top_y + plan.legend_rows * POSTER_BODY_LINE_PITCH * s,
            plan.legend_right,
            "legend",
        ),
    ]
    spans.extend(
        (
            line.y - body_size,
            line.y + 16.0,
            left + text_width(line.text, body_size),
            f"{line.feature}:{line.text[:24]}",
        )
        for line in plan.paragraph_lines
    )

    for span_top, span_bot, span_right, desc in spans:
        for row in layout.row_layouts:
            row_top = row.top_packing_y - 12.0
            row_bot = row.top_packing_y + row.packing_size + 69.0
            if row_bot >= span_top and row_top <= span_bot:
                row_left_extent = (
                    min(row.left_packing_x, marker1_left_x)
                    if row.physical_row == 1
                    else row.left_packing_x
                )
                assert row_left_extent - span_right > 1500.0, (
                    f"{desc} too close to row {row.row} (physical {row.physical_row}): "
                    f"clearance={row_left_extent - span_right:.1f}"
                )

    def _group_max_right(feat: str) -> float:
        return max(
            left + text_width(line.text, body_size)
            for line in plan.paragraph_lines
            if line.feature == feat
        )

    assert title_right > _group_max_right("credit-packings")
    assert _group_max_right("credit-packings") > _group_max_right("credit-lower-bounds")
    assert _group_max_right("credit-lower-bounds") > _group_max_right("credit-optimality")
    assert _group_max_right("credit-optimality") > _group_max_right("credit-formalizations")
    assert _group_max_right("credit-formalizations") > _group_max_right("repository")


def _staged_poster_1024(tmp_path: Path) -> Path:
    """A staged 1..1024 poster directory with a valid PNG preview and dated+hashed PDF."""
    pdf_1024 = overview_sections.PDF_1024_CARD_SPEC[0]
    assert pdf_1024 == "square-packings-1024-2026-12-14-7477d6.pdf"
    staged = tmp_path / "posters-1-1024"
    staged.mkdir()
    (staged / pdf_1024).write_bytes(b"%PDF-1.7\n%%EOF\n")
    (staged / "known-best-1-1024.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"/>\n', encoding="utf-8"
    )
    Image.new("RGB", (2400, 1708), color=(255, 255, 255)).save(
        staged / "known-best-1-1024.png", format="PNG"
    )
    return staged


def test_site_posters_three_card_wiring_and_default_invariance(tmp_path: Path) -> None:
    """`--poster-1024-dir` wires the 3rd poster while default builds stay byte-identical.

    The homepage halves are the two tests after this one. Each renders the whole
    homepage once, which took this test past the 45 s call backstop on hosted runners
    when it rendered both (47.56 s on 2026-12-25)."""
    # Default posters.html and overview_page stay 100% identical to the 2-poster 1..324 build.
    default_posters = render_overview.posters_page()
    explicit_false_posters = render_overview.posters_page(include_1024=False)
    assert default_posters.html == explicit_false_posters.html
    assert "known-best-1-1024" not in default_posters.html
    assert default_posters.html.count('type="application/pdf"') == 2
    assert "square-packings-100-2026-12-14-7477d6.pdf" in default_posters.html
    assert "square-packings-324-2026-12-14-7477d6.pdf" in default_posters.html
    assert overview_sections.pdf_note() == overview_sections.pdf_note(include_1024=False)
    assert "known-best-1-1024.svg" not in overview_sections.pdf_note()

    staged = _staged_poster_1024(tmp_path)
    pdf_1024 = overview_sections.PDF_1024_CARD_SPEC[0]
    loaded = render_overview.load_poster_1024_files(staged)
    assert set(loaded) == set(render_overview.POSTER_1024_FILES)

    # Enabling include_1024 adds the 3rd PDF card and SVG link on posters.html.
    three_posters = render_overview.posters_page(include_1024=True, poster_1024_dir=staged)
    assert three_posters.html.count('type="application/pdf"') == 3
    assert 'href="square-packings-100-2026-12-14-7477d6.pdf"' in three_posters.html
    assert 'href="square-packings-324-2026-12-14-7477d6.pdf"' in three_posters.html
    assert f'href="{pdf_1024}"' in three_posters.html
    assert 'src="known-best-1-1024.png"' in three_posters.html
    assert 'width="2400" height="1708"' in three_posters.html
    assert 'href="known-best-1-1024.svg">1 to 1,024</a>' in three_posters.html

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


@pytest.fixture(scope="module")
def default_home() -> render_overview.Page:
    """The run's one shared render of `PAGES["index.html"]`, which is `overview_page()`.

    It is a module-scoped fixture, as `site_renders` asks, so the render is setup time
    and no test here carries it in its own call time (18.5 s locally and 23.3 s on hosted
    shard C when the test took it in its body, 2026-12-25)."""
    return site_renders.page("index.html")


def test_default_homepage_keeps_the_324_case_poster(default_home: render_overview.Page) -> None:
    """The default homepage's Download PDF and Visuals card keep the 324-case poster."""
    assert overview_sections.PDF_1024_CARD_SPEC[0] not in default_home.html
    assert 'href="square-packings-324-2026-12-14-7477d6.pdf"' in default_home.html


def test_homepage_poster_card_switches_with_include_1024(tmp_path: Path) -> None:
    """With include_1024 the homepage's Download PDF and Visuals card switch cleanly to the
    staged 1..1024 poster."""
    staged = _staged_poster_1024(tmp_path)
    home_1024 = render_overview.overview_page(include_1024=True, poster_1024_dir=staged)
    assert f'href="{overview_sections.PDF_1024_CARD_SPEC[0]}"' in home_1024.html
    assert 'src="known-best-1-1024.png"' in home_1024.html
