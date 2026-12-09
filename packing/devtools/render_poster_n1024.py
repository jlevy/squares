#!/usr/bin/env python3
"""Direct `cairocffi` vector PDF, color-grouped `<path>` SVG, and preview PNG poster renderer.

Renders the right-aligned square-bound triangular poster for `n = 1..max_n` (default `1024`)
directly from a compiled `SQPB` binary pose bundle (`meta.json` + `poses-*.bin`), without
re-loading per-case YAML witnesses or constructing an intermediate XML DOM for vector PDF or
raster PNG exports.

Usage, from `packing/`:

    DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib uv run --frozen --all-extras --group dev \
        python -m devtools.render_poster_n1024 \
        --bundle-dir storage/local/staging/pose-bundles-1-1024 \
        --output-dir storage/local/staging/poster-1-1024 \
        --max-n 1024 --formats pdf,svg,png

    DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib uv run --frozen --all-extras --group dev \
        python -m devtools.render_poster_n1024 \
        --bundle-dir storage/local/staging/pose-bundles-1-1024 \
        --output-dir storage/local/staging/poster-1-1024 \
        --check
"""

from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import math
import os
import re
import struct
import sys
import zlib
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from html import escape as xml_escape
from pathlib import Path
from typing import Any, Literal, NamedTuple
from xml.etree import ElementTree as ET

from strif import atomic_output_file

from devtools import atlas_print_font
from sqpack import release
from sqpack.known_best import RETRIEVED_DATE, display_bound_value
from sqpack.render.color import hex_oklch, square_fill_palette
from sqpack.render.model import RenderSpec
from sqpack.render.style import LABEL_MUTED_COLOR, PAPER_THEME

ROOT = Path(__file__).resolve().parent.parent
REPO = ROOT.parent

# `SQPB` v1 binary pose shard wire constants (mirrors `devtools.build_atlas_pose_bundle`
# without importing heavy witness/atlas builders at runtime).
SHARD_MAGIC = b"SQPB"
BUNDLE_VERSION = 1
HEADER_FORMAT = "<4sHHII"
HEADER_BYTES = struct.calcsize(HEADER_FORMAT)
RECORD_FORMAT = "<HHHBB"
RECORD_BYTES = struct.calcsize(RECORD_FORMAT)
SQ_FLAG_AXIS_ALIGNED = 1
COORD_MAX = 65535
ANGLE_STEPS = 65536
QUARTER_TURN = math.pi / 2.0


class ShardHeader(NamedTuple):
    """Decoded 16-byte header of an `SQPB` binary pose shard."""

    version: int
    record_bytes: int
    square_count: int
    flags: int


def _grid_side_for_n(n: int) -> int:
    if n < 1:
        raise ValueError(f"case count n must be positive, got {n}")
    return math.isqrt(n - 1) + 1


def _canonical_grid_shades(spec: RenderSpec) -> tuple[str, ...]:
    families = square_fill_palette(
        hue_count=spec.hue_count,
        shades_per_hue=spec.shades_per_hue,
        lightness_span=spec.shade_lightness_span,
    )
    return tuple(color.lower() for color in families[0])


def _sha256_and_size(path: Path) -> tuple[int, str]:
    hasher = hashlib.sha256()
    total = 0
    with path.open("rb") as handle:
        while chunk := handle.read(65536):
            hasher.update(chunk)
            total += len(chunk)
    return total, hasher.hexdigest()


GENERATOR = "python -m devtools.render_poster_n1024"
RECEIPT_CONTRACT = "packing.squares:PosterRenderReceipt/v1"
DEFAULT_MAX_N = 1024
DEFAULT_PNG_WIDTH = 2400
DEFAULT_PNG_MAX_COLORS = 256
DEFAULT_SVG_DECIMALS = 2
DEFAULT_FORMATS: tuple[str, ...] = ("pdf", "svg", "png")
VALID_FORMATS: frozenset[str] = frozenset(DEFAULT_FORMATS)

# Exact house composite geometry from `devtools/build_known_best_atlas.py`.
CSS_PIXELS_PER_INCH = 96.0
POINTS_PER_INCH = 72.0
POINTS_PER_UNIT = POINTS_PER_INCH / CSS_PIXELS_PER_INCH
PDF_MAX_DIMENSION_PT = 14400.0
PDF_TIME = "12:00:00Z"

POSTER_OUTER_MARGIN = 120.0
SUMMARY_SIDE_MARGIN = 60.0
POSTER_GRID_LEFT = POSTER_OUTER_MARGIN + SUMMARY_SIDE_MARGIN
SUMMARY_COLUMN_PITCH = 203.0
SUMMARY_ROW_PITCH = 287.0
SUMMARY_CARD_WIDTH = 216.0
SUMMARY_CARD_HEIGHT = 242.0
SUMMARY_PACKING_SIZE = 158.0
SUMMARY_PACKING_INSET_X = 24.0
SUMMARY_PACKING_INSET_Y = 12.0
SUMMARY_CONTAINER_STROKE = 1.15
SUMMARY_SQUARE_STROKE = 0.42
SUMMARY_OUTLINE_GAP = SUMMARY_COLUMN_PITCH - SUMMARY_PACKING_SIZE - SUMMARY_CONTAINER_STROKE
POSTER_GRID_GAP = SUMMARY_PACKING_SIZE / 2.0
POSTER_GRID_MARKER_SIZE = 15.0
POSTER_GRID_MARKER_CLEARANCE_RATIO = 0.90
SUMMARY_LABEL_BASELINE = 203.0
SUMMARY_BOUND_BASELINE = 220.0
SUMMARY_BADGE_SIZE = 19.0
SUMMARY_BADGE_FONT_SIZE = 15.0
SUMMARY_LABEL_CAP_RATIO = 0.70
SUMMARY_LABEL_SIZE = 29.0
SUMMARY_SMALL_SIZE = 14.0
POSTER_BOUND_DECIMAL_PLACES = 5
SUMMARY_ITALIC_KERN = 0.055

POSTER_TITLE_SIZE = 144.0
POSTER_PROBLEM_SIZE = 66.0
POSTER_BODY_SIZE = 48.0
POSTER_BODY_LINE_PITCH = 72.0
POSTER_PROBLEM_LINE_PITCH = 99.0
POSTER_INFORMATION_WIDTH = 2600.0
POSTER_LEGEND_SWATCH_GAP = 16.0
POSTER_LEGEND_COLUMN_GAP = 160.0

POSTER_TITLE = "BEST KNOWN SQUARE PACKINGS"
POSTER_EXPLAINER_LINES: tuple[tuple[tuple[str, bool], ...], ...] = (
    (
        ("The square packing problem asks for the side ", False),
        ("s", True),
        ("(", False),
        ("n", True),
        (") of the smallest square that can", False),
    ),
    (
        ("hold ", False),
        ("n", True),
        (" unit squares, where the squares are free to rotate but cannot overlap", False),
    ),
)
POSTER_DIAGRAM_CREDIT = "Diagram by Joshua Levy"
POSTER_PROJECT_NAME = "The Squares Project"
POSTER_REPOSITORY = "github.com/jlevy/squares"
POSTER_REGULARIZATION_LINE = (
    "Default drawings include canonical orientation and regularized views from the SQPB bundle"
)

BACKGROUND_HEX = PAPER_THEME.background
BORDER_HEX = PAPER_THEME.container
INK_HEX = "#000000"
LABEL_MUTED_HEX = LABEL_MUTED_COLOR
BADGE_MUTED_HEX = PAPER_THEME.muted
SVG_FONT_STACK = f"{atlas_print_font.FAMILY}, 'Liberation Sans', Arial, Helvetica, sans-serif"
SVG_ITALIC_FONT_STACK = (
    f"{atlas_print_font.ITALIC_FAMILY}, {atlas_print_font.FAMILY}, "
    "'Liberation Sans', Arial, Helvetica, sans-serif"
)

PDF_SIGNATURE = b"%PDF-1."
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
PDF_BUNDLE_RECEIPT_KEY = b"sqpack-poster-bundle-sha256"
PDF_MAX_N_KEY = b"sqpack-poster-max-n"
PDF_DATA_DATE_KEY = b"sqpack-poster-data-date"
PNG_BUNDLE_RECEIPT_KEY = "sqpack-poster-bundle-sha256"
PNG_MAX_N_KEY = "sqpack-poster-max-n"
PNG_DATA_DATE_KEY = "sqpack-poster-data-date"

_HEX_COLOR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
_PDF_MEDIABOX_RE = re.compile(
    rb"/MediaBox\s*\[\s*([-+]?\d+(?:\.\d+)?)\s+([-+]?\d+(?:\.\d+)?)\s+"
    rb"([-+]?\d+(?:\.\d+)?)\s+([-+]?\d+(?:\.\d+)?)\s*\]"
)
_PDF_STREAM_RE = re.compile(rb"stream\r?\n")
_RECORD_UNPACK = struct.Struct(RECORD_FORMAT).iter_unpack
_MACOS_CAIRO_LIB_DIRS = (Path("/opt/homebrew/lib"), Path("/usr/local/lib"))
_RENDER_SPEC = RenderSpec()


class CairoUnavailableError(RuntimeError):
    """Raised when `cairocffi` or the native `libcairo` shared library cannot be loaded."""


def load_cairocffi() -> Any:
    """Import and return `cairocffi`, cleanly probing Homebrew paths on macOS if needed.

    Restores `DYLD_FALLBACK_LIBRARY_PATH` immediately after import so process environment
    state is never mutated permanently. Raises `CairoUnavailableError` when `libcairo`
    is genuinely unavailable.
    """
    try:
        return importlib.import_module("cairocffi")
    except ImportError as error:
        raise CairoUnavailableError(
            "cairocffi Python package is not installed; install the dev dependency group"
        ) from error
    except OSError as initial_error:
        if sys.platform == "darwin":
            for lib_dir in _MACOS_CAIRO_LIB_DIRS:
                if not (lib_dir / "libcairo.2.dylib").is_file():
                    continue
                previous = os.environ.get("DYLD_FALLBACK_LIBRARY_PATH")
                os.environ["DYLD_FALLBACK_LIBRARY_PATH"] = (
                    f"{lib_dir}:{previous}" if previous else str(lib_dir)
                )
                try:
                    return importlib.import_module("cairocffi")
                except OSError:
                    pass
                finally:
                    if previous is None:
                        os.environ.pop("DYLD_FALLBACK_LIBRARY_PATH", None)
                    else:
                        os.environ["DYLD_FALLBACK_LIBRARY_PATH"] = previous
        raise CairoUnavailableError(
            "unable to load native libcairo for cairocffi; on macOS Apple Silicon install "
            "cairo via Homebrew and run with DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib "
            f"(original error: {initial_error})"
        ) from initial_error


def cairo_available() -> bool:
    """Return True iff `cairocffi` and native `libcairo` can be loaded."""
    try:
        load_cairocffi()
    except CairoUnavailableError:
        return False
    return True


def _hex_to_rgb(color: str) -> tuple[float, float, float]:
    if not _HEX_COLOR_RE.match(color):
        raise ValueError(f"invalid RGB hex color {color!r}")
    return (
        int(color[1:3], 16) / 255.0,
        int(color[3:5], 16) / 255.0,
        int(color[5:7], 16) / 255.0,
    )


_BACKGROUND_RGB = _hex_to_rgb(BACKGROUND_HEX)
_BORDER_RGB = _hex_to_rgb(BORDER_HEX)
_INK_RGB = _hex_to_rgb(INK_HEX)
_LABEL_MUTED_RGB = _hex_to_rgb(LABEL_MUTED_HEX)
_BADGE_MUTED_RGB = _hex_to_rgb(BADGE_MUTED_HEX)


def _fmt(value: float, decimals: int = DEFAULT_SVG_DECIMALS) -> str:
    """Format a float compactly with fixed decimal ceiling and no trailing zeros."""
    rounded = round(value, decimals)
    if rounded == 0.0:
        return "0"
    if decimals == 0:
        return str(int(rounded))
    text = f"{rounded:.{decimals}f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return "0" if text == "-0" else text


def _fmt_pair(x: float, y: float, decimals: int = DEFAULT_SVG_DECIMALS) -> str:
    """Format an SVG coordinate pair, omitting the space before a leading minus sign."""
    sx = _fmt(x, decimals)
    sy = _fmt(y, decimals)
    return f"{sx}{sy}" if sy.startswith("-") else f"{sx} {sy}"


def _format_human_date(iso_date: str) -> str:
    day = date.fromisoformat(iso_date)
    return f"{day:%B} {day.day}, {day.year}"


def _format_side_caption(
    n: int,
    k: int,
    side: float,
    *,
    is_grid: bool,
    proved_optimal: bool,
    explicit_display: str | None = None,
) -> str:
    """Format the compact `s(n) = ...` or `s(n) <= ...` card caption."""
    if explicit_display:
        return explicit_display
    relation = "=" if proved_optimal else "≤"
    if is_grid and abs(side - k) <= 1e-9:
        value = str(k)
    elif abs(side - round(side)) <= 1e-12:
        value = str(round(side))
    else:
        direction: Literal["exact", "upper"] = "exact" if proved_optimal else "upper"
        value = display_bound_value(
            f"{side:.15g}",
            decimal_places=POSTER_BOUND_DECIMAL_PLACES,
            direction=direction,
        )
    return f"s({n}) {relation} {value}"


def _resolve_default_data_date(meta: Mapping[str, Any]) -> str:
    """Resolve a deterministic ISO date from bundle metadata or repository release pin."""
    for key in ("data_date", "date", "generated_date"):
        candidate = meta.get(key)
        if isinstance(candidate, str) and candidate.strip():
            date.fromisoformat(candidate.strip())
            return candidate.strip()
    try:
        commit_day = release.commit_date(REPO, release.DATA_REVISION)
        date.fromisoformat(commit_day)
    except OSError, RuntimeError, ValueError:
        return RETRIEVED_DATE
    else:
        return commit_day


@dataclass(frozen=True, slots=True)
class BundleCase:
    """Per-case metadata and shard indexing decoded from `meta.json`."""

    n: int
    k: int
    side: float
    grid: bool
    shard: int | None
    offset: int | None
    credit: str
    provisional: bool
    proved_optimal: bool
    exact_value: bool
    side_display: str


@dataclass(frozen=True, slots=True)
class LoadedShard:
    """Validated binary `SQPB` v1 pose shard kept as raw bytes for zero-copy streaming."""

    shard_id: str
    filename: str
    first_n: int
    last_n: int
    header: ShardHeader
    data: bytes

    def iter_case_records(
        self, offset: int, count: int
    ) -> Iterator[tuple[int, int, int, int, int]]:
        """Yield `(cx_q, cy_q, theta_q, color_idx, sq_flags)` tuples for one case."""
        if offset < 0 or count < 0 or offset + count > self.header.square_count:
            raise ValueError(
                f"shard {self.filename}: slice {offset}..{offset + count} exceeds "
                f"{self.header.square_count} squares"
            )
        start = HEADER_BYTES + offset * RECORD_BYTES
        end = start + count * RECORD_BYTES
        return _RECORD_UNPACK(memoryview(self.data)[start:end])


@dataclass(frozen=True, slots=True)
class PoseBundle:
    """Loaded `SQPB` pose bundle covering `1..max_n` with deterministic digest and palette."""

    bundle_dir: Path
    max_n: int
    meta: dict[str, Any]
    cases: tuple[BundleCase, ...]
    shards: tuple[LoadedShard | None, ...]
    palette: tuple[str, ...]
    palette_rgb: tuple[tuple[float, float, float], ...]
    grid_shades: tuple[str, ...]
    grid_shades_rgb: tuple[tuple[float, float, float], ...]
    grid_fill: str
    data_date: str
    bundle_sha256: str
    grid_cases: int
    non_grid_cases: int
    proved_optimal_cases: int
    total_squares: int


def _validate_shard_header(data: bytes, filename: str) -> ShardHeader:
    if len(data) < HEADER_BYTES:
        raise ValueError(
            f"{filename}: pose shard truncated (expected at least {HEADER_BYTES} bytes, "
            f"got {len(data)})"
        )
    magic, version, record_bytes, square_count, flags = struct.unpack_from(
        HEADER_FORMAT, data, 0
    )
    if magic != SHARD_MAGIC:
        raise ValueError(f"{filename}: invalid magic {magic!r}, expected {SHARD_MAGIC!r}")
    if version != BUNDLE_VERSION:
        raise ValueError(
            f"{filename}: unsupported version {version}, expected {BUNDLE_VERSION}"
        )
    if record_bytes != RECORD_BYTES:
        raise ValueError(
            f"{filename}: unsupported record_bytes {record_bytes}, expected {RECORD_BYTES}"
        )
    expected_bytes = HEADER_BYTES + square_count * RECORD_BYTES
    if len(data) != expected_bytes:
        raise ValueError(
            f"{filename}: byte length mismatch (header declares {square_count} squares / "
            f"{expected_bytes} bytes, got {len(data)})"
        )
    return ShardHeader(
        version=version,
        record_bytes=record_bytes,
        square_count=square_count,
        flags=flags,
    )


def load_pose_bundle(
    bundle_dir: Path,
    *,
    max_n: int = DEFAULT_MAX_N,
    data_date: str | None = None,
) -> PoseBundle:
    """Load and validate a compiled `SQPB` pose bundle for cases `1..max_n`."""
    if max_n < 1:
        raise ValueError(f"max_n must be a positive integer, got {max_n}")
    meta_path = bundle_dir / "meta.json"
    if not meta_path.is_file():
        raise FileNotFoundError(f"pose bundle metadata not found: {meta_path}")
    meta_bytes = meta_path.read_bytes()
    meta = json.loads(meta_bytes.decode("utf-8"))
    if int(meta.get("version", -1)) != BUNDLE_VERSION:
        raise ValueError(
            f"{meta_path}: unsupported bundle version {meta.get('version')!r}, "
            f"expected {BUNDLE_VERSION}"
        )
    first_n = int(meta.get("first_n", 0))
    bundle_max_n = int(meta.get("max_n", 0))
    if first_n != 1:
        raise ValueError(f"{meta_path}: bundle must start at n=1, got first_n={first_n}")
    if max_n > bundle_max_n:
        raise ValueError(
            f"{meta_path}: requested max_n={max_n} exceeds bundle max_n={bundle_max_n}"
        )

    raw_cases = meta.get("cases")
    if not isinstance(raw_cases, list) or len(raw_cases) < max_n:
        raise ValueError(f"{meta_path}: cases list shorter than max_n={max_n}")

    raw_palette = meta.get("palette")
    if not isinstance(raw_palette, list) or not raw_palette:
        raise ValueError(f"{meta_path}: palette must be a non-empty list of hex colors")
    palette = tuple(str(color).lower() for color in raw_palette)
    palette_rgb = tuple(_hex_to_rgb(color) for color in palette)

    raw_shades = meta.get("grid_shades")
    if isinstance(raw_shades, list) and len(raw_shades) >= 5:
        grid_shades = tuple(str(color).lower() for color in raw_shades[:5])
    else:
        grid_shades = _canonical_grid_shades(_RENDER_SPEC)
    grid_shades_rgb = tuple(_hex_to_rgb(color) for color in grid_shades)
    grid_fill = str(meta.get("grid_fill") or grid_shades[0]).lower()
    _hex_to_rgb(grid_fill)

    if data_date is not None:
        date.fromisoformat(data_date)
        resolved_date = data_date
    else:
        resolved_date = _resolve_default_data_date(meta)

    shard_metas = meta.get("shards")
    if not isinstance(shard_metas, list):
        raise TypeError(f"{meta_path}: shards must be a list")

    cases: list[BundleCase] = []
    referenced_shards: set[int] = set()
    grid_cases = 0
    non_grid_cases = 0
    proved_optimal_cases = 0

    for expected_n in range(1, max_n + 1):
        entry = raw_cases[expected_n - 1]
        if not isinstance(entry, Mapping):
            raise TypeError(f"{meta_path}: case entry at index {expected_n - 1} is not a map")
        n = int(entry["n"])
        if n != expected_n:
            raise ValueError(
                f"{meta_path}: non-contiguous cases at index {expected_n - 1} (got n={n})"
            )
        k = int(entry.get("k") or _grid_side_for_n(n))
        side = float(entry["side"])
        if not math.isfinite(side) or side <= 0.0:
            raise ValueError(f"{meta_path}: n={n} has invalid side {side!r}")
        is_grid = bool(entry.get("grid", False))
        shard_idx: int | None = None
        offset: int | None = None
        if is_grid:
            grid_cases += 1
        else:
            non_grid_cases += 1
            if "shard" not in entry or "offset" not in entry:
                raise ValueError(f"{meta_path}: non-grid case n={n} missing shard/offset")
            shard_idx = int(entry["shard"])
            offset = int(entry["offset"])
            if not 0 <= shard_idx < len(shard_metas):
                raise ValueError(
                    f"{meta_path}: n={n} references out-of-range shard index {shard_idx}"
                )
            referenced_shards.add(shard_idx)

        if "proved_optimal" in entry:
            proved_optimal = bool(entry["proved_optimal"])
        else:
            # Universal theorem across all k >= 1: s(k^2 - c) = k for c in {0, 1, 2, 3}
            # (trivial, T-084, T-086, T-064).
            proved_optimal = is_grid and abs(side - k) <= 1e-9 and 0 <= (k * k - n) <= 3

        if "exact_value" in entry:
            exact_value = bool(entry["exact_value"])
        else:
            exact_value = proved_optimal or (is_grid and abs(side - k) <= 1e-9)

        if proved_optimal:
            proved_optimal_cases += 1

        explicit_display = entry.get("side_display")
        explicit_text = str(explicit_display) if isinstance(explicit_display, str) else None
        side_display = _format_side_caption(
            n,
            k,
            side,
            is_grid=is_grid,
            proved_optimal=proved_optimal,
            explicit_display=explicit_text,
        )
        cases.append(
            BundleCase(
                n=n,
                k=k,
                side=side,
                grid=is_grid,
                shard=shard_idx,
                offset=offset,
                credit=str(entry.get("credit") or ""),
                provisional=bool(entry.get("provisional", False)),
                proved_optimal=proved_optimal,
                exact_value=exact_value,
                side_display=side_display,
            )
        )

    loaded_shards: list[LoadedShard | None] = [None] * len(shard_metas)
    digest_files: list[tuple[str, bytes]] = [("meta.json", meta_bytes)]
    for shard_idx in sorted(referenced_shards):
        shard_meta = shard_metas[shard_idx]
        filename = str(shard_meta["file"])
        shard_path = bundle_dir / filename
        if not shard_path.is_file():
            raise FileNotFoundError(f"referenced pose shard not found: {shard_path}")
        blob = shard_path.read_bytes()
        header = _validate_shard_header(blob, filename)
        declared_squares = shard_meta.get("squares")
        if declared_squares is not None and int(declared_squares) != header.square_count:
            raise ValueError(
                f"{filename}: meta.json declares {declared_squares} squares, "
                f"shard header declares {header.square_count}"
            )
        loaded_shards[shard_idx] = LoadedShard(
            shard_id=str(shard_meta.get("id") or filename),
            filename=filename,
            first_n=int(shard_meta.get("first_n", 1)),
            last_n=int(shard_meta.get("last_n", max_n)),
            header=header,
            data=blob,
        )
        digest_files.append((filename, blob))

    # Validate every non-grid case's shard offset and slice bounds upfront.
    for case in cases:
        if not case.grid:
            assert case.shard is not None
            assert case.offset is not None
            shard = loaded_shards[case.shard]
            assert shard is not None
            if case.offset < 0 or case.offset + case.n > shard.header.square_count:
                raise ValueError(
                    f"n={case.n}: shard {shard.filename} slice "
                    f"{case.offset}..{case.offset + case.n} exceeds {shard.header.square_count}"
                )

    hasher = hashlib.sha256()
    for name, content in sorted(digest_files, key=lambda pair: pair[0]):
        hasher.update(name.encode("utf-8"))
        hasher.update(b"\0")
        hasher.update(str(len(content)).encode("ascii"))
        hasher.update(b"\0")
        hasher.update(content)

    return PoseBundle(
        bundle_dir=bundle_dir,
        max_n=max_n,
        meta=meta,
        cases=tuple(cases),
        shards=tuple(loaded_shards),
        palette=palette,
        palette_rgb=palette_rgb,
        grid_shades=grid_shades,
        grid_shades_rgb=grid_shades_rgb,
        grid_fill=grid_fill,
        data_date=resolved_date,
        bundle_sha256=hasher.hexdigest(),
        grid_cases=grid_cases,
        non_grid_cases=non_grid_cases,
        proved_optimal_cases=proved_optimal_cases,
        total_squares=max_n * (max_n + 1) // 2,
    )


@dataclass(frozen=True, slots=True)
class TilePlacement:
    """Absolute poster coordinates for one case card (`n`) in SVG drawing units."""

    n: int
    row: int
    column: int
    segment: Literal["non-grid", "grid"]
    card_x: float
    card_y: float
    packing_x: float
    packing_y: float
    packing_size: float


@dataclass(frozen=True, slots=True)
class GridMarkerPlacement:
    """Placement of one rotated `-90 deg` `k x k GRID` transition label."""

    row: int
    first_grid_n: int
    label: str
    center_x: float
    center_y: float
    local_x: float
    font_size: float
    has_irregular_prefix: bool


@dataclass(frozen=True, slots=True)
class PosterLayout:
    """Pure geometry for the right-aligned square-bound triangular poster `1..max_n`."""

    max_n: int
    rows: int
    columns: int
    stem: str
    title: str
    width_units: int
    height_units: int
    width_in: float
    height_in: float
    width_pt: float
    height_pt: float
    info_left: float
    info_top: float
    info_scale: float
    tiles: tuple[TilePlacement, ...]
    grid_markers: tuple[GridMarkerPlacement, ...]

    @property
    def fits_pdf_17_limit(self) -> bool:
        """Return True iff both page dimensions fit inside PDF 1.7's 14,400 pt ceiling."""
        return self.width_pt <= PDF_MAX_DIMENSION_PT and self.height_pt <= PDF_MAX_DIMENSION_PT


def _marker_font_metrics(label: str, size: float) -> tuple[float, float, float, float]:
    """Return `(local_x, ink_left, ink_right, ink_bottom)` for a rotated grid marker."""
    try:
        dec_size = Decimal(str(size))
        width = float(atlas_print_font.text_width(label, dec_size))
        left, _top, right, bottom = (
            float(value) for value in atlas_print_font.ink_bounds(label, dec_size)
        )
        local_x = -width / 2.0
    except FileNotFoundError, ValueError:
        width = len(label) * size * 0.62
        local_x = -width / 2.0
        return local_x, local_x, width / 2.0, size * 0.02
    else:
        return local_x, local_x + left, local_x + right, bottom


def compute_poster_layout(
    max_n: int,
    *,
    grid_flags: Sequence[bool] | None = None,
) -> PosterLayout:
    """Compute exact right-aligned triangular poster coordinates matching house proportions.

    At `max_n = 1024`:
    - `rows = 32`, `columns = 63`
    - `width_units = 13,181`, `height_units = 9,379`
    - `137.30 x 97.70 in` (`9,885.75 x 7,034.25 pt`, inside PDF 1.7's `14,400 pt` limit).
    """
    if max_n < 1:
        raise ValueError(f"max_n must be positive, got {max_n}")
    if grid_flags is not None and len(grid_flags) < max_n:
        raise ValueError(f"grid_flags length {len(grid_flags)} is smaller than max_n={max_n}")

    rows = math.isqrt(max_n - 1) + 1
    columns = 2 * rows - 1
    width_units = round(
        POSTER_GRID_LEFT
        + SUMMARY_COLUMN_PITCH * (columns - 1)
        + POSTER_GRID_GAP
        + SUMMARY_CARD_WIDTH
        + POSTER_OUTER_MARGIN
    )
    height_units = round(
        POSTER_OUTER_MARGIN
        + SUMMARY_ROW_PITCH * (rows - 1)
        + SUMMARY_CARD_HEIGHT
        + POSTER_OUTER_MARGIN
    )
    width_in = width_units / CSS_PIXELS_PER_INCH
    height_in = height_units / CSS_PIXELS_PER_INCH
    width_pt = width_units * POINTS_PER_UNIT
    height_pt = height_units * POINTS_PER_UNIT

    info_left = POSTER_GRID_LEFT + SUMMARY_PACKING_INSET_X
    info_top = POSTER_OUTER_MARGIN
    # Full 1.0 house information scale for >= 15 rows (including 1..324 and 1..1024),
    # scaling down proportionally on tiny test fixtures so text never touches tiles.
    info_scale = 1.0 if rows >= 15 else max(0.12, (rows - 1) / 14.0)

    tiles: list[TilePlacement] = []
    markers: list[GridMarkerPlacement] = []
    clearance = SUMMARY_OUTLINE_GAP * POSTER_GRID_MARKER_CLEARANCE_RATIO

    for k in range(1, rows + 1):
        row_first = (k - 1) ** 2 + 1
        row_last = min(max_n, k * k)
        row_count = row_last - row_first + 1

        # Only the unbroken trailing canonical-grid suffix receives the inline separator gap.
        grid_first: int | None = None
        if grid_flags is None:
            if row_last == k * k:
                grid_first = k * k
        else:
            cursor = row_last
            while cursor >= row_first and grid_flags[cursor - 1]:
                grid_first = cursor
                cursor -= 1

        if grid_first is None:
            non_grid_count = row_count
            grid_count = 0
        else:
            non_grid_count = grid_first - row_first
            grid_count = row_last - grid_first + 1

        extra_gap = POSTER_GRID_GAP if (non_grid_count > 0 and grid_count > 0) else 0.0
        row_left = (
            float(width_units)
            - POSTER_OUTER_MARGIN
            - SUMMARY_CARD_WIDTH
            - SUMMARY_COLUMN_PITCH * (row_count - 1)
            - extra_gap
        )
        row_top = POSTER_OUTER_MARGIN + SUMMARY_ROW_PITCH * (k - 1)

        for n in range(row_first, row_last + 1):
            col = n - row_first
            is_grid_segment = grid_first is not None and n >= grid_first
            gap_offset = extra_gap if is_grid_segment else 0.0
            card_x = row_left + SUMMARY_COLUMN_PITCH * col + gap_offset
            tiles.append(
                TilePlacement(
                    n=n,
                    row=k,
                    column=col,
                    segment="grid" if is_grid_segment else "non-grid",
                    card_x=card_x,
                    card_y=row_top,
                    packing_x=card_x + SUMMARY_PACKING_INSET_X,
                    packing_y=row_top + SUMMARY_PACKING_INSET_Y,
                    packing_size=SUMMARY_PACKING_SIZE,
                )
            )

        if grid_first is not None:
            first_grid_tile = tiles[grid_first - 1]
            label = f"{k}\u00d7{k} GRID"
            local_x, ink_left, ink_right, ink_bottom = _marker_font_metrics(
                label, POSTER_GRID_MARKER_SIZE
            )
            center_x = (
                first_grid_tile.packing_x
                - SUMMARY_CONTAINER_STROKE / 2.0
                - clearance
                - ink_bottom
            )
            center_y = (
                first_grid_tile.packing_y
                + SUMMARY_PACKING_SIZE / 2.0
                + (ink_left + ink_right) / 2.0
            )
            markers.append(
                GridMarkerPlacement(
                    row=k,
                    first_grid_n=grid_first,
                    label=label,
                    center_x=center_x,
                    center_y=center_y,
                    local_x=local_x,
                    font_size=POSTER_GRID_MARKER_SIZE,
                    has_irregular_prefix=non_grid_count > 0,
                )
            )

    return PosterLayout(
        max_n=max_n,
        rows=rows,
        columns=columns,
        stem=f"known-best-1-{max_n}",
        title=f"Best known packings of 1 through {max_n} unit squares",
        width_units=width_units,
        height_units=height_units,
        width_in=width_in,
        height_in=height_in,
        width_pt=width_pt,
        height_pt=height_pt,
        info_left=info_left,
        info_top=info_top,
        info_scale=info_scale,
        tiles=tuple(tiles),
        grid_markers=tuple(markers),
    )


def canonical_grid_shade_rects(
    n: int, k: int, packing_size: float
) -> dict[int, list[tuple[float, float, float, float]]]:
    """Decompose a canonical `k x k` grid of `n` squares into `<= 5` shade-grouped rectangles.

    Every occupied cell `(col, row)` with `0 <= row * k + col < n` is covered by exactly one
    rectangle whose shade index matches `4 - contacts` from
    `build_atlas_pose_bundle.canonical_grid_squares(n)`. Coordinates are local SVG/Cairo
    y-down `(x, y, width, height)` inside `[0, packing_size]^2`.
    """
    if n < 1 or k < 1 or n > k * k:
        raise ValueError(f"invalid canonical grid parameters n={n}, k={k}")
    unit = packing_size / k
    full_rows, rem = divmod(n, k)
    by_shade: dict[int, list[tuple[float, float, float, float]]] = {}

    def add(shade_idx: int, x: float, y: float, w: float, h: float) -> None:
        if w > 0.0 and h > 0.0:
            by_shade.setdefault(shade_idx, []).append((x, y, w, h))

    if rem == 0 and full_rows == k:
        add(0, 0.0, 0.0, packing_size, packing_size)
        return by_shade

    if rem == 0:
        # Rows 0 .. full_rows - 2 have 4 contacts; row full_rows - 1 has 3 contacts.
        if full_rows >= 2:
            interior_rows = full_rows - 1
            add(0, 0.0, (k - interior_rows) * unit, packing_size, interior_rows * unit)
        add(1, 0.0, (k - full_rows) * unit, packing_size, unit)
        return by_shade

    # rem > 0 and full_rows < k.
    if full_rows >= 2:
        interior_rows = full_rows - 1
        add(0, 0.0, (k - interior_rows) * unit, packing_size, interior_rows * unit)

    if full_rows >= 1:
        y_prev = (k - full_rows) * unit
        add(0, 0.0, y_prev, rem * unit, unit)
        add(1, rem * unit, y_prev, (k - rem) * unit, unit)

    y_top = (k - full_rows - 1) * unit
    top_wall_contact = 1 if full_rows == k - 1 else 0
    if rem >= 2:
        # Left cells of the partial row touch left/bottom/right (+ top if full_rows == k - 1).
        add(1 - top_wall_contact, 0.0, y_top, (rem - 1) * unit, unit)
    # Rightmost cell of the partial row has no right contact.
    add(2 - top_wall_contact, (rem - 1) * unit, y_top, unit, unit)
    return by_shade


def canonical_grid_stroke_segments(
    n: int, k: int, packing_size: float
) -> tuple[list[tuple[float, float, float]], list[tuple[float, float, float]]]:
    """Return interior/exposed `(y, x0, length)` horizontal and `(x, y0, length)` vertical
    grid border segments for `n` squares in a `k x k` container (excluding container walls)."""
    unit = packing_size / k
    full_rows, rem = divmod(n, k)
    horizontals = [
        ((k - r) * unit, 0.0, packing_size) for r in range(1, full_rows + 1) if r < k
    ]
    if rem > 0 and full_rows + 1 < k:
        horizontals.append(((k - full_rows - 1) * unit, 0.0, rem * unit))

    verticals: list[tuple[float, float, float]] = []
    for c in range(1, k):
        height_rows = full_rows + (1 if c <= rem else 0)
        if height_rows > 0:
            verticals.append((c * unit, (k - height_rows) * unit, height_rows * unit))

    return horizontals, verticals


def _legend_palette_swatches() -> tuple[
    tuple[tuple[str, str], ...],
    tuple[tuple[str, str], ...],
]:
    """Return `(angle_swatches, shade_swatches)` matching the Squares Project house palette."""
    families = square_fill_palette(
        hue_count=_RENDER_SPEC.hue_count,
        shades_per_hue=_RENDER_SPEC.shades_per_hue,
        lightness_span=_RENDER_SPEC.shade_lightness_span,
    )
    middle = _RENDER_SPEC.shades_per_hue // 2
    angles = (
        (families[0][middle].lower(), "90°"),
        (families[1][middle].lower(), "45°"),
        (families[2][middle].lower(), ""),
        (families[3][middle].lower(), ""),
    )
    shades = tuple((families[1][index].lower(), str(4 - index)) for index in range(5))
    return angles, shades


def _swatch_text_hex(fill: str, label: str) -> str:
    if label in {"90°", "45°"}:
        return INK_HEX
    return BACKGROUND_HEX if hex_oklch(fill)[0] < 0.62 else PAPER_THEME.ink


@dataclass(frozen=True, slots=True)
class SvgRenderStats:
    """Summary metrics returned by `render_grouped_svg`."""

    path: Path
    bytes: int
    sha256: str
    path_elements: int
    square_count: int
    compression_ratio: float


@dataclass(frozen=True, slots=True)
class PdfRenderStats:
    """Summary metrics returned by `render_pdf`."""

    path: Path
    bytes: int
    sha256: str
    width_pt: float
    height_pt: float


@dataclass(frozen=True, slots=True)
class PngRenderStats:
    """Summary metrics returned by `render_png`."""

    path: Path
    bytes: int
    sha256: str
    width_px: int
    height_px: int
    colors: int


def _encode_non_grid_color_paths(
    case: BundleCase,
    shard: LoadedShard,
    *,
    packing_size: float,
    decimals: int,
) -> dict[int, str]:
    """Group all squares of a non-grid case by `color_idx` into compact SVG path `d` strings."""
    unit = packing_size / case.side
    half = 0.5 * unit
    u_str = _fmt(unit, decimals)
    neg_u_str = f"-{u_str}"
    inv_coord = packing_size / COORD_MAX
    angle_scale = QUARTER_TURN / ANGLE_STEPS
    parts_by_color: dict[int, list[str]] = {}

    for cx_q, cy_q, theta_q, color_idx, sq_flags in shard.iter_case_records(
        case.offset or 0, case.n
    ):
        tx = cx_q * inv_coord
        ty = packing_size - cy_q * inv_coord
        bucket = parts_by_color.get(color_idx)
        if bucket is None:
            bucket = []
            parts_by_color[color_idx] = bucket
        if (sq_flags & SQ_FLAG_AXIS_ALIGNED) != 0 or theta_q == 0:
            x0 = tx - half
            y0 = ty - half
            bucket.append(f"M{_fmt_pair(x0, y0, decimals)}h{u_str}v{u_str}h{neg_u_str}z")
        else:
            theta = theta_q * angle_scale
            c = math.cos(theta)
            s = math.sin(theta)
            ux = c * unit
            uy = -s * unit
            vx = s * unit
            vy = c * unit
            x0 = tx - 0.5 * (ux + vx)
            y0 = ty - 0.5 * (uy + vy)
            bucket.append(
                f"M{_fmt_pair(x0, y0, decimals)}"
                f"l{_fmt_pair(ux, uy, decimals)}"
                f"l{_fmt_pair(vx, vy, decimals)}"
                f"l{_fmt_pair(-ux, -uy, decimals)}z"
            )

    return {
        color_idx: "".join(parts_by_color[color_idx]) for color_idx in sorted(parts_by_color)
    }


def _svg_badge_markup(
    glyph: str,
    *,
    x: float,
    top: float,
    size: float,
    solid: bool,
    decimals: int = 2,
) -> str:
    fill = BADGE_MUTED_HEX if solid else "none"
    stroke = "none" if solid else BADGE_MUTED_HEX
    glyph_fill = BACKGROUND_HEX if solid else BADGE_MUTED_HEX
    font_size = size * (SUMMARY_BADGE_FONT_SIZE / SUMMARY_BADGE_SIZE)
    rx = size * (4.5 / SUMMARY_BADGE_SIZE)
    sw = size * (1.2 / SUMMARY_BADGE_SIZE)
    baseline = top + size * 0.78
    return (
        f'<rect data-feature="evidence-badge" x="{_fmt(x, decimals)}" '
        f'y="{_fmt(top, decimals)}" width="{_fmt(size, decimals)}" '
        f'height="{_fmt(size, decimals)}" rx="{_fmt(rx, decimals)}" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="{_fmt(sw, decimals)}"/>'
        f'<text x="{_fmt(x + size / 2.0, decimals)}" y="{_fmt(baseline, decimals)}" '
        f'text-anchor="middle" font-family="{SVG_FONT_STACK}" '
        f'font-size="{_fmt(font_size, decimals)}" font-weight="700" '
        f'fill="{glyph_fill}">{xml_escape(glyph)}</text>'
    )


def _svg_information_block(bundle: PoseBundle, layout: PosterLayout) -> str:
    """Render the upper-left title, subtitle, legend, and edition stamp in SVG."""
    s = layout.info_scale
    left = layout.info_left
    top = layout.info_top
    title_size = POSTER_TITLE_SIZE * s
    problem_size = POSTER_PROBLEM_SIZE * s
    body_size = POSTER_BODY_SIZE * s
    body_pitch = POSTER_BODY_LINE_PITCH * s
    problem_pitch = POSTER_PROBLEM_LINE_PITCH * s
    section_gap = body_size * 2.2

    chunks: list[str] = [f'<g data-feature="poster-information" data-scale="{_fmt(s, 4)}">']

    # Title + range subtitle.
    title_y = top + title_size
    chunks.append(
        f'<text data-feature="poster-title" x="{_fmt(left)}" y="{_fmt(title_y)}" '
        f'font-family="{SVG_FONT_STACK}" font-size="{_fmt(title_size)}" '
        f'font-weight="700" letter-spacing="{_fmt(4.5 * s)}" fill="{INK_HEX}">'
        f"{xml_escape(POSTER_TITLE)}</text>"
    )

    subtitle_y = title_y + body_pitch * 1.15
    subtitle = (
        f"n = 1\u2013{bundle.max_n} ({layout.rows}\u00d7{layout.columns} triangle, "
        f"{bundle.total_squares:,} unit squares; {bundle.non_grid_cases} non-grid, "
        f"{bundle.grid_cases} canonical grid)"
    )
    chunks.append(
        f'<text data-feature="poster-subtitle" x="{_fmt(left)}" y="{_fmt(subtitle_y)}" '
        f'font-family="{SVG_FONT_STACK}" font-size="{_fmt(body_size)}" '
        f'font-weight="700" fill="{LABEL_MUTED_HEX}">{xml_escape(subtitle)}</text>'
    )

    # Two-line problem explainer with italic s and n.
    y = subtitle_y + section_gap
    kern_dx = _fmt(problem_size * SUMMARY_ITALIC_KERN)
    for line_idx, runs in enumerate(POSTER_EXPLAINER_LINES):
        feature = "explainer" if line_idx == 0 else "problem-explainer"
        spans: list[str] = []
        prev_italic = False
        for text, italic in runs:
            attrs: list[str] = []
            if italic:
                attrs.append('font-style="italic"')
                attrs.append(f'font-family="{SVG_ITALIC_FONT_STACK}"')
            elif prev_italic:
                attrs.append(f'dx="{kern_dx}"')
            attr_text = f" {' '.join(attrs)}" if attrs else ""
            spans.append(f"<tspan{attr_text}>{xml_escape(text)}</tspan>")
            prev_italic = italic
        chunks.append(
            f'<text data-feature="{feature}" x="{_fmt(left)}" y="{_fmt(y)}" '
            f'font-family="{SVG_FONT_STACK}" font-size="{_fmt(problem_size)}" '
            f'font-weight="700" fill="{INK_HEX}">{"".join(spans)}</text>'
        )
        y += problem_pitch

    # Legend (badges + angle hues + contact shades).
    y += section_gap * 0.65
    badge_size = body_size * 0.96
    swatch_size = body_size * 0.96
    mark_gap = POSTER_LEGEND_SWATCH_GAP * s
    angles, shades = _legend_palette_swatches()

    chunks.append('<g data-feature="evidence-legend">')
    # Row 1: proved optimal badge.
    chunks.append(
        _svg_badge_markup("O", x=left, top=y - badge_size * 0.82, size=badge_size, solid=True)
    )
    chunks.append(
        f'<text x="{_fmt(left + badge_size + mark_gap)}" y="{_fmt(y)}" '
        f'font-family="{SVG_FONT_STACK}" font-size="{_fmt(body_size)}" '
        f'font-weight="700" fill="{INK_HEX}">'
        f"proved optimal ({bundle.proved_optimal_cases} of {bundle.max_n})</text>"
    )
    y += body_pitch

    # Row 2: canonical grid count.
    chunks.append(
        _svg_badge_markup("=", x=left, top=y - badge_size * 0.82, size=badge_size, solid=False)
    )
    chunks.append(
        f'<text x="{_fmt(left + badge_size + mark_gap)}" y="{_fmt(y)}" '
        f'font-family="{SVG_FONT_STACK}" font-size="{_fmt(body_size)}" '
        f'font-weight="700" fill="{INK_HEX}">'
        f"canonical integer grid ({bundle.grid_cases} of {bundle.max_n})</text>"
    )
    y += body_pitch

    # Row 3: angle hue swatches.
    swatch_top = y - swatch_size * 0.82
    cursor = left
    for fill, label in angles:
        chunks.append(
            f'<rect data-feature="legend-swatch" x="{_fmt(cursor)}" y="{_fmt(swatch_top)}" '
            f'width="{_fmt(swatch_size)}" height="{_fmt(swatch_size)}" fill="{fill}" '
            f'stroke="{BORDER_HEX}" stroke-width="{_fmt(1.6 * s)}"/>'
        )
        if label:
            text_fill = _swatch_text_hex(fill, label)
            chunks.append(
                f'<text x="{_fmt(cursor + swatch_size / 2.0)}" '
                f'y="{_fmt(swatch_top + swatch_size * 0.72)}" text-anchor="middle" '
                f'font-family="{SVG_FONT_STACK}" font-size="{_fmt(body_size * 0.52)}" '
                f'font-weight="700" fill="{text_fill}">{xml_escape(label)}</text>'
            )
        cursor += swatch_size
    chunks.append(
        f'<text x="{_fmt(cursor + mark_gap)}" y="{_fmt(y)}" '
        f'font-family="{SVG_FONT_STACK}" font-size="{_fmt(body_size)}" '
        f'font-weight="700" fill="{INK_HEX}">colors indicate distinct tilt angles</text>'
    )
    y += body_pitch

    # Row 4: contact shade swatches.
    swatch_top = y - swatch_size * 0.82
    cursor = left
    for fill, label in shades:
        chunks.append(
            f'<rect data-feature="legend-swatch" x="{_fmt(cursor)}" y="{_fmt(swatch_top)}" '
            f'width="{_fmt(swatch_size)}" height="{_fmt(swatch_size)}" fill="{fill}" '
            f'stroke="{BORDER_HEX}" stroke-width="{_fmt(1.6 * s)}"/>'
        )
        text_fill = _swatch_text_hex(fill, label)
        chunks.append(
            f'<text x="{_fmt(cursor + swatch_size / 2.0)}" '
            f'y="{_fmt(swatch_top + swatch_size * 0.72)}" text-anchor="middle" '
            f'font-family="{SVG_FONT_STACK}" font-size="{_fmt(body_size * 0.56)}" '
            f'font-weight="700" fill="{text_fill}">{xml_escape(label)}</text>'
        )
        cursor += swatch_size
    chunks.append(
        f'<text x="{_fmt(cursor + mark_gap)}" y="{_fmt(y)}" '
        f'font-family="{SVG_FONT_STACK}" font-size="{_fmt(body_size)}" '
        f'font-weight="700" fill="{INK_HEX}">'
        "shade indicates number of full-side contacts</text>"
    )
    chunks.append("</g>")

    # Regularization note, credit, data-date stamp, and project URL.
    y += section_gap
    stamp_text = (
        f"{_format_human_date(bundle.data_date)} \u00b7 "
        f"{layout.width_in:.2f} \u00d7 {layout.height_in:.2f} in"
    )
    stamp_lines = (
        ("regularization-note", POSTER_REGULARIZATION_LINE, LABEL_MUTED_HEX),
        ("credit", POSTER_DIAGRAM_CREDIT, INK_HEX),
        ("release-stamp", stamp_text, INK_HEX),
        ("citations", f"{POSTER_PROJECT_NAME} \u00b7 {POSTER_REPOSITORY}", INK_HEX),
    )
    for feature, content, fill in stamp_lines:
        chunks.append(
            f'<text data-feature="{feature}" x="{_fmt(left)}" y="{_fmt(y)}" '
            f'font-family="{SVG_FONT_STACK}" font-size="{_fmt(body_size)}" '
            f'font-weight="700" fill="{fill}">{xml_escape(content)}</text>'
        )
        y += body_pitch

    chunks.append("</g>")
    return "".join(chunks)


def render_grouped_svg(
    bundle: PoseBundle,
    layout: PosterLayout,
    output_path: Path,
    *,
    decimals: int = DEFAULT_SVG_DECIMALS,
) -> SvgRenderStats:
    """Stream a compact color-grouped `<path>` SVG directly to `output_path`.

    Groups all unit squares sharing the same RGB fill color per tile into one `<path>`
    element (and compacts canonical grid tiles into at most 5 shade rectangles plus grid
    stroke segments), keeping raw output compact (~10-15 MB raw, ~2-3 MB gzipped at
    `n = 1024`) with bounded memory and deterministic bytes.
    """
    if decimals < 1:
        raise ValueError(f"decimals must be >= 1, got {decimals}")

    hasher = hashlib.sha256()
    byte_count = 0
    path_elements = 0

    with (
        atomic_output_file(output_path, make_parents=True) as temporary,
        temporary.open("wb") as stream,
    ):

        def emit(text: str) -> None:
            nonlocal byte_count
            encoded = text.encode("utf-8")
            hasher.update(encoded)
            stream.write(encoded)
            byte_count += len(encoded)

        emit('<?xml version="1.0" encoding="UTF-8"?>\n')
        emit(
            f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'width="{layout.width_units}" height="{layout.height_units}" '
            f'viewBox="0 0 {layout.width_units} {layout.height_units}" '
            f'data-date="{xml_escape(bundle.data_date)}" '
            f'data-max-n="{bundle.max_n}" '
            f'data-bundle-sha256="{bundle.bundle_sha256}" '
            f'role="img" aria-labelledby="figure-title figure-description">'
        )
        emit(f'<title id="figure-title">{xml_escape(layout.title)}</title>')
        emit(
            '<desc id="figure-description">'
            f"Right-aligned triangular poster of the best known unit-square packings "
            f"for n = 1 through {bundle.max_n} ({layout.rows} rows by {layout.columns} "
            f"columns, {bundle.total_squares:,} unit squares), rendered directly from "
            f"a compiled SQPB pose bundle using color-grouped SVG paths."
            "</desc>"
        )
        metadata_items = (
            ("bundle-sha256", bundle.bundle_sha256),
            ("columns", str(layout.columns)),
            ("data-date", bundle.data_date),
            ("encoding", "color-grouped-paths"),
            ("generated-by", GENERATOR),
            ("grid-cases", str(bundle.grid_cases)),
            ("height-inches", f"{layout.height_in:.2f}"),
            ("height-points", f"{layout.height_pt:.2f}"),
            ("height-units", str(layout.height_units)),
            ("max-n", str(bundle.max_n)),
            ("non-grid-cases", str(bundle.non_grid_cases)),
            ("rows", str(layout.rows)),
            ("square-count", str(bundle.total_squares)),
            ("width-inches", f"{layout.width_in:.2f}"),
            ("width-points", f"{layout.width_pt:.2f}"),
            ("width-units", str(layout.width_units)),
        )
        meta_xml = "".join(
            f'<sqpack:value name="{name}">{xml_escape(value)}</sqpack:value>'
            for name, value in metadata_items
        )
        emit(
            '<metadata><sqpack:metadata xmlns:sqpack="https://squaremath.org/ns/sqpack">'
            f"{meta_xml}</sqpack:metadata></metadata>"
        )
        emit(
            f'<rect width="{layout.width_units}" height="{layout.height_units}" '
            f'fill="{BACKGROUND_HEX}"/>'
        )
        emit(_svg_information_block(bundle, layout))
        emit('<g data-feature="packing-tiles">')

        px_local = _fmt(SUMMARY_PACKING_INSET_X, decimals)
        py_local = _fmt(SUMMARY_PACKING_INSET_Y, decimals)
        size_local = _fmt(SUMMARY_PACKING_SIZE, decimals)
        stroke_sq = _fmt(SUMMARY_SQUARE_STROKE, decimals)
        stroke_box = _fmt(SUMMARY_CONTAINER_STROKE, decimals)
        label_y = _fmt(SUMMARY_LABEL_BASELINE, decimals)
        bound_y = _fmt(SUMMARY_BOUND_BASELINE, decimals)
        badge_top = SUMMARY_LABEL_BASELINE - SUMMARY_LABEL_SIZE * SUMMARY_LABEL_CAP_RATIO
        badge_right = SUMMARY_PACKING_INSET_X + SUMMARY_PACKING_SIZE

        for case, tile in zip(bundle.cases, layout.tiles, strict=True):
            emit(
                f'<g data-feature="packing-card" data-n="{case.n}" data-row="{tile.row}" '
                f'data-segment="{tile.segment}" '
                f'transform="translate({_fmt(tile.card_x, decimals)},'
                f'{_fmt(tile.card_y, decimals)})">'
            )
            emit(
                f'<rect x="{px_local}" y="{py_local}" width="{size_local}" '
                f'height="{size_local}" fill="{BACKGROUND_HEX}"/>'
            )

            if case.grid:
                emit(
                    f'<g data-feature="square-fills" '
                    f'transform="translate({px_local},{py_local})">'
                )
                rects_by_shade = canonical_grid_shade_rects(
                    case.n, case.k, SUMMARY_PACKING_SIZE
                )
                for shade_idx in sorted(rects_by_shade):
                    fill_hex = bundle.grid_shades[shade_idx]
                    d_parts = [
                        f"M{_fmt_pair(x, y, decimals)}"
                        f"h{_fmt(w, decimals)}v{_fmt(h, decimals)}h-{_fmt(w, decimals)}z"
                        for x, y, w, h in rects_by_shade[shade_idx]
                    ]
                    emit(f'<path fill="{fill_hex}" d="{"".join(d_parts)}"/>')
                    path_elements += 1

                horizontals, verticals = canonical_grid_stroke_segments(
                    case.n, case.k, SUMMARY_PACKING_SIZE
                )
                if horizontals or verticals:
                    seg_parts = [
                        f"M{_fmt_pair(x0, y, decimals)}h{_fmt(length, decimals)}"
                        for y, x0, length in horizontals
                    ]
                    seg_parts.extend(
                        f"M{_fmt_pair(x, y0, decimals)}v{_fmt(length, decimals)}"
                        for x, y0, length in verticals
                    )
                    emit(
                        f'<path fill="none" stroke="{BORDER_HEX}" '
                        f'stroke-width="{stroke_sq}" d="{"".join(seg_parts)}"/>'
                    )
                    path_elements += 1
                emit("</g>")
            else:
                assert case.shard is not None
                shard = bundle.shards[case.shard]
                assert shard is not None
                grouped = _encode_non_grid_color_paths(
                    case,
                    shard,
                    packing_size=SUMMARY_PACKING_SIZE,
                    decimals=decimals,
                )
                emit(
                    f'<g data-feature="square-fills" '
                    f'transform="translate({px_local},{py_local})" '
                    f'stroke="{BORDER_HEX}" stroke-width="{stroke_sq}" '
                    f'stroke-linejoin="round">'
                )
                for color_idx, d_attr in grouped.items():
                    fill_hex = (
                        bundle.palette[color_idx]
                        if color_idx < len(bundle.palette)
                        else bundle.grid_fill
                    )
                    emit(f'<path fill="{fill_hex}" d="{d_attr}"/>')
                    path_elements += 1
                emit("</g>")

            emit(
                f'<rect data-feature="container-outline" x="{px_local}" y="{py_local}" '
                f'width="{size_local}" height="{size_local}" fill="none" '
                f'stroke="{BORDER_HEX}" stroke-width="{stroke_box}"/>'
            )
            emit(
                f'<text data-feature="packing-label" x="{px_local}" y="{label_y}" '
                f'font-family="{SVG_FONT_STACK}" font-size="{_fmt(SUMMARY_LABEL_SIZE, 1)}" '
                f'font-weight="700" letter-spacing="-0.5" fill="{LABEL_MUTED_HEX}">'
                f"{case.n}</text>"
            )
            if case.proved_optimal:
                emit(
                    _svg_badge_markup(
                        "O",
                        x=badge_right - SUMMARY_BADGE_SIZE,
                        top=badge_top,
                        size=SUMMARY_BADGE_SIZE,
                        solid=True,
                        decimals=decimals,
                    )
                )
            emit(
                f'<text data-feature="side-bound" x="{px_local}" y="{bound_y}" '
                f'font-family="{SVG_FONT_STACK}" font-size="{_fmt(SUMMARY_SMALL_SIZE, 1)}" '
                f'font-weight="700" fill="{INK_HEX}">'
                f"{xml_escape(case.side_display)}</text>"
            )
            emit("</g>")

        emit("</g>")

        if layout.grid_markers:
            emit('<g data-feature="grid-transitions">')
            for marker in layout.grid_markers:
                emit(
                    f'<g data-feature="grid-transition" data-row="{marker.row - 1}" '
                    f'data-first-grid-n="{marker.first_grid_n}" '
                    f'transform="translate({_fmt(marker.center_x, decimals)} '
                    f'{_fmt(marker.center_y, decimals)}) rotate(-90)">'
                    f'<text x="{_fmt(marker.local_x, decimals)}" y="0" '
                    f'text-anchor="start" font-family="{SVG_FONT_STACK}" '
                    f'font-size="{_fmt(marker.font_size, 1)}" font-weight="700" '
                    f'fill="{INK_HEX}">{xml_escape(marker.label)}</text></g>'
                )
            emit("</g>")

        emit("</svg>\n")

    compression_ratio = bundle.total_squares / path_elements if path_elements > 0 else 0.0
    return SvgRenderStats(
        path=output_path,
        bytes=byte_count,
        sha256=hasher.hexdigest(),
        path_elements=path_elements,
        square_count=bundle.total_squares,
        compression_ratio=compression_ratio,
    )


def _select_cairo_font(
    ctx: Any,
    cairo: Any,
    *,
    size: float,
    italic: bool = False,
    use_retained_font: bool = True,
) -> None:
    if use_retained_font:
        family = atlas_print_font.ITALIC_FAMILY if italic else atlas_print_font.FAMILY
    else:
        family = "Sans"
    slant = cairo.FONT_SLANT_ITALIC if italic else cairo.FONT_SLANT_NORMAL
    ctx.select_font_face(family, slant, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)


def _cairo_rounded_rect(
    ctx: Any, *, x: float, y: float, width: float, height: float, radius: float
) -> None:
    r = min(radius, width / 2.0, height / 2.0)
    ctx.new_sub_path()
    ctx.arc(x + width - r, y + r, r, -math.pi / 2.0, 0.0)
    ctx.arc(x + width - r, y + height - r, r, 0.0, math.pi / 2.0)
    ctx.arc(x + r, y + height - r, r, math.pi / 2.0, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def _cairo_draw_badge(
    ctx: Any,
    cairo: Any,
    glyph: str,
    *,
    x: float,
    top: float,
    size: float,
    solid: bool,
    use_retained_font: bool,
) -> None:
    radius = size * (4.5 / SUMMARY_BADGE_SIZE)
    stroke_w = size * (1.2 / SUMMARY_BADGE_SIZE)
    _cairo_rounded_rect(ctx, x=x, y=top, width=size, height=size, radius=radius)
    if solid:
        ctx.set_source_rgb(*_BADGE_MUTED_RGB)
        ctx.fill()
        glyph_rgb = _BACKGROUND_RGB
    else:
        ctx.set_source_rgb(*_BADGE_MUTED_RGB)
        ctx.set_line_width(stroke_w)
        ctx.stroke()
        glyph_rgb = _BADGE_MUTED_RGB

    font_size = size * (SUMMARY_BADGE_FONT_SIZE / SUMMARY_BADGE_SIZE)
    _select_cairo_font(ctx, cairo, size=font_size, use_retained_font=use_retained_font)
    xb, yb, tw, th, _xa, _ya = ctx.text_extents(glyph)
    ctx.set_source_rgb(*glyph_rgb)
    ctx.move_to(x + (size - tw) / 2.0 - xb, top + (size - th) / 2.0 - yb)
    ctx.show_text(glyph)


def _cairo_draw_information_block(
    ctx: Any,
    cairo: Any,
    bundle: PoseBundle,
    layout: PosterLayout,
    *,
    use_retained_font: bool,
) -> None:
    s = layout.info_scale
    left = layout.info_left
    top = layout.info_top
    title_size = POSTER_TITLE_SIZE * s
    problem_size = POSTER_PROBLEM_SIZE * s
    body_size = POSTER_BODY_SIZE * s
    body_pitch = POSTER_BODY_LINE_PITCH * s
    problem_pitch = POSTER_PROBLEM_LINE_PITCH * s
    section_gap = body_size * 2.2

    # Title.
    title_y = top + title_size
    _select_cairo_font(ctx, cairo, size=title_size, use_retained_font=use_retained_font)
    ctx.set_source_rgb(*_INK_RGB)
    ctx.move_to(left, title_y)
    ctx.show_text(POSTER_TITLE)

    # Subtitle.
    subtitle_y = title_y + body_pitch * 1.15
    subtitle = (
        f"n = 1\u2013{bundle.max_n} ({layout.rows}\u00d7{layout.columns} triangle, "
        f"{bundle.total_squares:,} unit squares; {bundle.non_grid_cases} non-grid, "
        f"{bundle.grid_cases} canonical grid)"
    )
    _select_cairo_font(ctx, cairo, size=body_size, use_retained_font=use_retained_font)
    ctx.set_source_rgb(*_LABEL_MUTED_RGB)
    ctx.move_to(left, subtitle_y)
    ctx.show_text(subtitle)

    # Problem explainer with italic s and n.
    y = subtitle_y + section_gap
    kern = problem_size * SUMMARY_ITALIC_KERN
    ctx.set_source_rgb(*_INK_RGB)
    for runs in POSTER_EXPLAINER_LINES:
        cursor_x = left
        prev_italic = False
        for text, italic in runs:
            if prev_italic and not italic:
                cursor_x += kern
            _select_cairo_font(
                ctx,
                cairo,
                size=problem_size,
                italic=italic,
                use_retained_font=use_retained_font,
            )
            ctx.move_to(cursor_x, y)
            ctx.show_text(text)
            cursor_x += ctx.text_extents(text)[4]
            prev_italic = italic
        y += problem_pitch

    # Legend.
    y += section_gap * 0.65
    badge_size = body_size * 0.96
    swatch_size = body_size * 0.96
    mark_gap = POSTER_LEGEND_SWATCH_GAP * s
    angles, shades = _legend_palette_swatches()

    _cairo_draw_badge(
        ctx,
        cairo,
        "O",
        x=left,
        top=y - badge_size * 0.82,
        size=badge_size,
        solid=True,
        use_retained_font=use_retained_font,
    )
    _select_cairo_font(ctx, cairo, size=body_size, use_retained_font=use_retained_font)
    ctx.set_source_rgb(*_INK_RGB)
    ctx.move_to(left + badge_size + mark_gap, y)
    ctx.show_text(f"proved optimal ({bundle.proved_optimal_cases} of {bundle.max_n})")
    y += body_pitch

    _cairo_draw_badge(
        ctx,
        cairo,
        "=",
        x=left,
        top=y - badge_size * 0.82,
        size=badge_size,
        solid=False,
        use_retained_font=use_retained_font,
    )
    _select_cairo_font(ctx, cairo, size=body_size, use_retained_font=use_retained_font)
    ctx.set_source_rgb(*_INK_RGB)
    ctx.move_to(left + badge_size + mark_gap, y)
    ctx.show_text(f"canonical integer grid ({bundle.grid_cases} of {bundle.max_n})")
    y += body_pitch

    # Angle hue swatches.
    swatch_top = y - swatch_size * 0.82
    cursor = left
    for fill_hex, label in angles:
        ctx.set_source_rgb(*_hex_to_rgb(fill_hex))
        ctx.rectangle(cursor, swatch_top, swatch_size, swatch_size)
        ctx.fill()
        ctx.set_source_rgb(*_BORDER_RGB)
        ctx.set_line_width(1.6 * s)
        ctx.rectangle(cursor, swatch_top, swatch_size, swatch_size)
        ctx.stroke()
        if label:
            _select_cairo_font(
                ctx, cairo, size=body_size * 0.52, use_retained_font=use_retained_font
            )
            xb, yb, tw, th, _xa, _ya = ctx.text_extents(label)
            ctx.set_source_rgb(*_hex_to_rgb(_swatch_text_hex(fill_hex, label)))
            ctx.move_to(
                cursor + (swatch_size - tw) / 2.0 - xb,
                swatch_top + (swatch_size - th) / 2.0 - yb,
            )
            ctx.show_text(label)
        cursor += swatch_size
    _select_cairo_font(ctx, cairo, size=body_size, use_retained_font=use_retained_font)
    ctx.set_source_rgb(*_INK_RGB)
    ctx.move_to(cursor + mark_gap, y)
    ctx.show_text("colors indicate distinct tilt angles")
    y += body_pitch

    # Contact shade swatches.
    swatch_top = y - swatch_size * 0.82
    cursor = left
    for fill_hex, label in shades:
        ctx.set_source_rgb(*_hex_to_rgb(fill_hex))
        ctx.rectangle(cursor, swatch_top, swatch_size, swatch_size)
        ctx.fill()
        ctx.set_source_rgb(*_BORDER_RGB)
        ctx.set_line_width(1.6 * s)
        ctx.rectangle(cursor, swatch_top, swatch_size, swatch_size)
        ctx.stroke()
        _select_cairo_font(
            ctx, cairo, size=body_size * 0.56, use_retained_font=use_retained_font
        )
        xb, yb, tw, th, _xa, _ya = ctx.text_extents(label)
        ctx.set_source_rgb(*_hex_to_rgb(_swatch_text_hex(fill_hex, label)))
        ctx.move_to(
            cursor + (swatch_size - tw) / 2.0 - xb,
            swatch_top + (swatch_size - th) / 2.0 - yb,
        )
        ctx.show_text(label)
        cursor += swatch_size
    _select_cairo_font(ctx, cairo, size=body_size, use_retained_font=use_retained_font)
    ctx.set_source_rgb(*_INK_RGB)
    ctx.move_to(cursor + mark_gap, y)
    ctx.show_text("shade indicates number of full-side contacts")

    # Credits, data date, dimensions, project link.
    y += section_gap
    stamp_text = (
        f"{_format_human_date(bundle.data_date)} \u00b7 "
        f"{layout.width_in:.2f} \u00d7 {layout.height_in:.2f} in"
    )
    footer_lines = (
        (POSTER_REGULARIZATION_LINE, _LABEL_MUTED_RGB),
        (POSTER_DIAGRAM_CREDIT, _INK_RGB),
        (stamp_text, _INK_RGB),
        (f"{POSTER_PROJECT_NAME} \u00b7 {POSTER_REPOSITORY}", _INK_RGB),
    )
    _select_cairo_font(ctx, cairo, size=body_size, use_retained_font=use_retained_font)
    for text, rgb in footer_lines:
        ctx.set_source_rgb(*rgb)
        ctx.move_to(left, y)
        ctx.show_text(text)
        y += body_pitch


def _draw_poster_cairo(
    ctx: Any,
    cairo: Any,
    bundle: PoseBundle,
    layout: PosterLayout,
    *,
    scale_px_per_unit: float,
    is_vector: bool,
) -> None:
    """Stream the entire poster directly onto a Cairo context in drawing units."""
    use_retained_font = False
    try:
        atlas_print_font.register_print_fonts()
        use_retained_font = True
    except FileNotFoundError, RuntimeError:
        use_retained_font = False

    font_options = cairo.FontOptions()
    font_options.set_hint_metrics(cairo.HINT_METRICS_OFF)
    ctx.set_font_options(font_options)
    ctx.scale(scale_px_per_unit, scale_px_per_unit)

    # White background.
    ctx.set_source_rgb(*_BACKGROUND_RGB)
    ctx.rectangle(0.0, 0.0, layout.width_units, layout.height_units)
    ctx.fill()

    # Upper-left information block.
    _cairo_draw_information_block(
        ctx, cairo, bundle, layout, use_retained_font=use_retained_font
    )

    container_stroke = (
        SUMMARY_CONTAINER_STROKE
        if is_vector
        else max(SUMMARY_CONTAINER_STROKE, 0.75 / scale_px_per_unit)
    )
    draw_card_n_label = is_vector or (SUMMARY_LABEL_SIZE * scale_px_per_unit >= 3.0)
    draw_card_bound = is_vector or (SUMMARY_SMALL_SIZE * scale_px_per_unit >= 3.0)
    draw_markers = is_vector or (POSTER_GRID_MARKER_SIZE * scale_px_per_unit >= 3.0)
    inv_coord_base = SUMMARY_PACKING_SIZE / COORD_MAX
    angle_scale = QUARTER_TURN / ANGLE_STEPS
    badge_offset_y = SUMMARY_LABEL_BASELINE - SUMMARY_LABEL_SIZE * SUMMARY_LABEL_CAP_RATIO

    # Stream tiles one by one with color-batched fills and single-pass strokes.
    for case, tile in zip(bundle.cases, layout.tiles, strict=True):
        px = tile.packing_x
        py = tile.packing_y
        unit = SUMMARY_PACKING_SIZE / case.side
        px_per_unit = unit * scale_px_per_unit

        if is_vector or px_per_unit >= 10.0:
            draw_square_stroke = True
            stroke_alpha = 1.0
        elif px_per_unit >= 3.5:
            draw_square_stroke = True
            stroke_alpha = (px_per_unit - 3.5) / 6.5
        else:
            draw_square_stroke = False
            stroke_alpha = 0.0

        # Tile white container background.
        ctx.set_source_rgb(*_BACKGROUND_RGB)
        ctx.rectangle(px, py, SUMMARY_PACKING_SIZE, SUMMARY_PACKING_SIZE)
        ctx.fill()

        if case.grid:
            rects_by_shade = canonical_grid_shade_rects(case.n, case.k, SUMMARY_PACKING_SIZE)
            for shade_idx in sorted(rects_by_shade):
                ctx.set_source_rgb(*bundle.grid_shades_rgb[shade_idx])
                for rx, ry, rw, rh in rects_by_shade[shade_idx]:
                    ctx.rectangle(px + rx, py + ry, rw, rh)
                ctx.fill()

            if draw_square_stroke and stroke_alpha > 0.02:
                horizontals, verticals = canonical_grid_stroke_segments(
                    case.n, case.k, SUMMARY_PACKING_SIZE
                )
                if horizontals or verticals:
                    ctx.set_source_rgba(*_BORDER_RGB, stroke_alpha)
                    ctx.set_line_width(SUMMARY_SQUARE_STROKE)
                    for y, x0, length in horizontals:
                        ctx.move_to(px + x0, py + y)
                        ctx.line_to(px + x0 + length, py + y)
                    for x, y0, length in verticals:
                        ctx.move_to(px + x, py + y0)
                        ctx.line_to(px + x, py + y0 + length)
                    ctx.stroke()
        else:
            assert case.shard is not None
            shard = bundle.shards[case.shard]
            assert shard is not None
            half = 0.5 * unit

            # Collect geometry per color for one tile only (<= 1024 squares in flight).
            rects_by_color: dict[int, list[tuple[float, float]]] = {}
            polys_by_color: dict[
                int, list[tuple[float, float, float, float, float, float]]
            ] = {}
            all_rects: list[tuple[float, float]] = []
            all_polys: list[tuple[float, float, float, float, float, float]] = []

            for cx_q, cy_q, theta_q, color_idx, sq_flags in shard.iter_case_records(
                case.offset or 0, case.n
            ):
                tx = px + cx_q * inv_coord_base
                ty = py + SUMMARY_PACKING_SIZE - cy_q * inv_coord_base
                if (sq_flags & SQ_FLAG_AXIS_ALIGNED) != 0 or theta_q == 0:
                    entry_r = (tx - half, ty - half)
                    rects_by_color.setdefault(color_idx, []).append(entry_r)
                    if draw_square_stroke:
                        all_rects.append(entry_r)
                else:
                    theta = theta_q * angle_scale
                    c = math.cos(theta)
                    s = math.sin(theta)
                    ux = c * unit
                    uy = -s * unit
                    vx = s * unit
                    vy = c * unit
                    x0 = tx - 0.5 * (ux + vx)
                    y0 = ty - 0.5 * (uy + vy)
                    entry_p = (x0, y0, ux, uy, vx, vy)
                    polys_by_color.setdefault(color_idx, []).append(entry_p)
                    if draw_square_stroke:
                        all_polys.append(entry_p)

            color_indices = sorted(set(rects_by_color) | set(polys_by_color))
            for color_idx in color_indices:
                rgb = (
                    bundle.palette_rgb[color_idx]
                    if color_idx < len(bundle.palette_rgb)
                    else bundle.grid_shades_rgb[0]
                )
                ctx.set_source_rgb(*rgb)
                for rx, ry in rects_by_color.get(color_idx, ()):
                    ctx.rectangle(rx, ry, unit, unit)
                for x0, y0, ux, uy, vx, vy in polys_by_color.get(color_idx, ()):
                    ctx.move_to(x0, y0)
                    ctx.rel_line_to(ux, uy)
                    ctx.rel_line_to(vx, vy)
                    ctx.rel_line_to(-ux, -uy)
                    ctx.close_path()
                ctx.fill()

            if draw_square_stroke and stroke_alpha > 0.02:
                ctx.set_source_rgba(*_BORDER_RGB, stroke_alpha)
                ctx.set_line_width(SUMMARY_SQUARE_STROKE)
                ctx.set_line_join(cairo.LINE_JOIN_ROUND)
                for rx, ry in all_rects:
                    ctx.rectangle(rx, ry, unit, unit)
                for x0, y0, ux, uy, vx, vy in all_polys:
                    ctx.move_to(x0, y0)
                    ctx.rel_line_to(ux, uy)
                    ctx.rel_line_to(vx, vy)
                    ctx.rel_line_to(-ux, -uy)
                    ctx.close_path()
                ctx.stroke()

        # Crisp container outline.
        ctx.set_source_rgb(*_BORDER_RGB)
        ctx.set_line_width(container_stroke)
        ctx.set_line_join(cairo.LINE_JOIN_MITER)
        ctx.rectangle(px, py, SUMMARY_PACKING_SIZE, SUMMARY_PACKING_SIZE)
        ctx.stroke()

        if draw_card_n_label:
            _select_cairo_font(
                ctx, cairo, size=SUMMARY_LABEL_SIZE, use_retained_font=use_retained_font
            )
            ctx.set_source_rgb(*_LABEL_MUTED_RGB)
            ctx.move_to(px, tile.card_y + SUMMARY_LABEL_BASELINE)
            ctx.show_text(str(case.n))
            if case.proved_optimal:
                _cairo_draw_badge(
                    ctx,
                    cairo,
                    "O",
                    x=px + SUMMARY_PACKING_SIZE - SUMMARY_BADGE_SIZE,
                    top=tile.card_y + badge_offset_y,
                    size=SUMMARY_BADGE_SIZE,
                    solid=True,
                    use_retained_font=use_retained_font,
                )

        if draw_card_bound:
            _select_cairo_font(
                ctx, cairo, size=SUMMARY_SMALL_SIZE, use_retained_font=use_retained_font
            )
            ctx.set_source_rgb(*_INK_RGB)
            ctx.move_to(px, tile.card_y + SUMMARY_BOUND_BASELINE)
            ctx.show_text(case.side_display)

    if draw_markers and layout.grid_markers:
        _select_cairo_font(
            ctx, cairo, size=POSTER_GRID_MARKER_SIZE, use_retained_font=use_retained_font
        )
        ctx.set_source_rgb(*_INK_RGB)
        for marker in layout.grid_markers:
            ctx.save()
            ctx.translate(marker.center_x, marker.center_y)
            ctx.rotate(-math.pi / 2.0)
            ctx.move_to(marker.local_x, 0.0)
            ctx.show_text(marker.label)
            ctx.restore()


def _pdf_receipt_trailer(bundle: PoseBundle) -> bytes:
    return (
        b"\n%"
        + PDF_BUNDLE_RECEIPT_KEY
        + b": "
        + bundle.bundle_sha256.encode("ascii")
        + b"\n%"
        + PDF_MAX_N_KEY
        + b": "
        + str(bundle.max_n).encode("ascii")
        + b"\n%"
        + PDF_DATA_DATE_KEY
        + b": "
        + bundle.data_date.encode("ascii")
        + b"\n"
    )


def render_pdf(
    bundle: PoseBundle,
    layout: PosterLayout,
    output_path: Path,
) -> PdfRenderStats:
    """Stream vector poster geometry directly onto `cairocffi.PDFSurface`."""
    if not layout.fits_pdf_17_limit:
        raise ValueError(
            f"poster dimensions {layout.width_pt:.2f} x {layout.height_pt:.2f} pt exceed "
            f"PDF 1.7's {PDF_MAX_DIMENSION_PT:.0f} pt limit"
        )
    cairo = load_cairocffi()
    stated_iso = f"{bundle.data_date}T{PDF_TIME}"

    with atomic_output_file(output_path, make_parents=True) as temporary:
        surface = cairo.PDFSurface(str(temporary), layout.width_pt, layout.height_pt)
        try:
            surface.set_metadata(cairo.PDF_METADATA_TITLE, layout.title)
            surface.set_metadata(cairo.PDF_METADATA_AUTHOR, POSTER_DIAGRAM_CREDIT)
            surface.set_metadata(
                cairo.PDF_METADATA_SUBJECT,
                f"Best known square packings for n=1..{bundle.max_n}",
            )
            surface.set_metadata(cairo.PDF_METADATA_CREATOR, GENERATOR)
            surface.set_metadata(cairo.PDF_METADATA_CREATE_DATE, stated_iso)
            surface.set_metadata(cairo.PDF_METADATA_MOD_DATE, stated_iso)

            ctx = cairo.Context(surface)
            _draw_poster_cairo(
                ctx,
                cairo,
                bundle,
                layout,
                scale_px_per_unit=POINTS_PER_UNIT,
                is_vector=True,
            )
            surface.show_page()
        finally:
            surface.finish()

        with temporary.open("ab") as handle:
            handle.write(_pdf_receipt_trailer(bundle))

        pdf_size, pdf_sha256 = _sha256_and_size(temporary)

    return PdfRenderStats(
        path=output_path,
        bytes=pdf_size,
        sha256=pdf_sha256,
        width_pt=layout.width_pt,
        height_pt=layout.height_pt,
    )


def render_png(
    bundle: PoseBundle,
    layout: PosterLayout,
    output_path: Path,
    *,
    width_px: int = DEFAULT_PNG_WIDTH,
    max_colors: int = DEFAULT_PNG_MAX_COLORS,
) -> PngRenderStats:
    """Render a direct `cairocffi.ImageSurface` preview PNG and quantize it via Pillow."""
    if width_px < 16:
        raise ValueError(f"png width must be >= 16 px, got {width_px}")
    if not 2 <= max_colors <= 256:
        raise ValueError(f"max_colors must be in 2..256, got {max_colors}")

    cairo = load_cairocffi()
    from PIL import Image, PngImagePlugin  # noqa: PLC0415

    height_px = max(1, round(width_px * layout.height_units / layout.width_units))
    scale = width_px / layout.width_units

    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width_px, height_px)
    try:
        ctx = cairo.Context(surface)
        _draw_poster_cairo(
            ctx,
            cairo,
            bundle,
            layout,
            scale_px_per_unit=scale,
            is_vector=False,
        )
        surface.flush()
        stride = surface.get_stride()
        raw_mode = "BGRX" if sys.byteorder == "little" else "XRGB"
        rgb_image = Image.frombuffer(
            "RGB",
            (width_px, height_px),
            surface.get_data(),
            "raw",
            raw_mode,
            stride,
            1,
        )
        quantized = rgb_image.quantize(
            colors=max_colors,
            method=Image.Quantize.FASTOCTREE,
            dither=Image.Dither.NONE,
        )
    finally:
        surface.finish()

    png_info = PngImagePlugin.PngInfo()
    png_info.add_text(PNG_BUNDLE_RECEIPT_KEY, bundle.bundle_sha256)
    png_info.add_text(PNG_MAX_N_KEY, str(bundle.max_n))
    png_info.add_text(PNG_DATA_DATE_KEY, bundle.data_date)

    with atomic_output_file(output_path, make_parents=True) as temporary:
        quantized.save(
            temporary,
            format="PNG",
            optimize=True,
            compress_level=9,
            pnginfo=png_info,
        )
        png_size, png_sha256 = _sha256_and_size(temporary)

    return PngRenderStats(
        path=output_path,
        bytes=png_size,
        sha256=png_sha256,
        width_px=width_px,
        height_px=height_px,
        colors=max_colors,
    )


def parse_pdf_mediabox(pdf_bytes: bytes) -> tuple[float, float, float, float]:
    """Extract the first `/MediaBox [x0 y0 x1 y1]` rectangle from raw or compressed PDF."""
    if not pdf_bytes.startswith(PDF_SIGNATURE):
        raise ValueError("not a PDF 1.x document")
    direct = _PDF_MEDIABOX_RE.search(pdf_bytes)
    if direct is not None:
        return (
            float(direct.group(1)),
            float(direct.group(2)),
            float(direct.group(3)),
            float(direct.group(4)),
        )
    # Inspect small compressed object streams first so checking a huge vector PDF never
    # inflates a multi-megabyte page content stream before reading the tiny page dictionary.
    spans: list[tuple[int, int]] = []
    for match in _PDF_STREAM_RE.finditer(pdf_bytes):
        end = pdf_bytes.find(b"endstream", match.end())
        if end != -1:
            spans.append((match.end(), end))
    spans.sort(key=lambda span: span[1] - span[0])
    for start, end in spans:
        try:
            inflated = zlib.decompress(pdf_bytes[start:end])
        except zlib.error:
            continue
        found = _PDF_MEDIABOX_RE.search(inflated)
        if found is not None:
            return (
                float(found.group(1)),
                float(found.group(2)),
                float(found.group(3)),
                float(found.group(4)),
            )
    raise ValueError("PDF carries no readable /MediaBox")


def parse_pdf_bundle_receipt(pdf_bytes: bytes) -> str | None:
    """Read the appended `%sqpack-poster-bundle-sha256` receipt from a rendered PDF."""
    if not pdf_bytes.startswith(PDF_SIGNATURE):
        raise ValueError("not a PDF 1.x document")
    found = re.search(b"%" + PDF_BUNDLE_RECEIPT_KEY + rb": ([0-9a-f]{64})\r?\n?", pdf_bytes)
    return found.group(1).decode("ascii") if found else None


def parse_png_bundle_receipt(png_bytes: bytes) -> tuple[int, int, str | None]:
    """Read `(width, height, bundle_sha256)` directly from PNG IHDR and tEXt chunks."""
    if not png_bytes.startswith(PNG_SIGNATURE):
        raise ValueError("not a PNG file")
    offset = len(PNG_SIGNATURE)
    width = 0
    height = 0
    receipt: str | None = None
    key_bytes = PNG_BUNDLE_RECEIPT_KEY.encode("latin-1")
    while offset + 12 <= len(png_bytes):
        length = int.from_bytes(png_bytes[offset : offset + 4], "big")
        chunk_type = png_bytes[offset + 4 : offset + 8]
        end = offset + 12 + length
        if end > len(png_bytes):
            raise ValueError("truncated PNG chunk")
        payload = png_bytes[offset + 8 : offset + 8 + length]
        if chunk_type == b"IHDR" and len(payload) == 13:
            width, height = struct.unpack(">II", payload[:8])
        elif chunk_type == b"tEXt":
            key, sep, value = payload.partition(b"\0")
            if sep and key == key_bytes:
                receipt = value.decode("ascii")
        offset = end
        if chunk_type == b"IEND":
            break
    if width <= 0 or height <= 0:
        raise ValueError("PNG carries no valid IHDR dimensions")
    return width, height, receipt


def parse_formats(raw: str) -> tuple[str, ...]:
    """Parse and validate a comma-separated `--formats` list in canonical order."""
    parts = [item.strip().lower() for item in raw.split(",") if item.strip()]
    if not parts:
        raise ValueError("--formats must select at least one of pdf, svg, png")
    unknown = sorted(set(parts) - VALID_FORMATS)
    if unknown:
        raise ValueError(
            f"unsupported poster format(s): {', '.join(unknown)} (expected pdf, svg, png)"
        )
    return tuple(dict.fromkeys(parts))


def render_poster(
    bundle_dir: Path,
    output_dir: Path,
    *,
    max_n: int = DEFAULT_MAX_N,
    data_date: str | None = None,
    formats: Sequence[str] = DEFAULT_FORMATS,
    png_width: int = DEFAULT_PNG_WIDTH,
    receipt_path: Path | None = None,
    svg_decimals: int = DEFAULT_SVG_DECIMALS,
) -> dict[str, Any]:
    """Render requested poster formats from `bundle_dir` into `output_dir` and write receipt."""
    selected = tuple(dict.fromkeys(fmt.lower() for fmt in formats))
    unknown = sorted(set(selected) - VALID_FORMATS)
    if unknown:
        raise ValueError(f"unsupported poster format(s): {', '.join(unknown)}")

    bundle = load_pose_bundle(bundle_dir, max_n=max_n, data_date=data_date)
    layout = compute_poster_layout(
        bundle.max_n,
        grid_flags=[case.grid for case in bundle.cases],
    )
    output_dir.mkdir(parents=True, exist_ok=True)

    outputs: dict[str, Any] = {}
    if "pdf" in selected:
        pdf_stats = render_pdf(bundle, layout, output_dir / f"{layout.stem}.pdf")
        outputs["pdf"] = {
            "file": pdf_stats.path.name,
            "bytes": pdf_stats.bytes,
            "sha256": pdf_stats.sha256,
            "width_pt": pdf_stats.width_pt,
            "height_pt": pdf_stats.height_pt,
        }
    if "svg" in selected:
        svg_stats = render_grouped_svg(
            bundle, layout, output_dir / f"{layout.stem}.svg", decimals=svg_decimals
        )
        outputs["svg"] = {
            "file": svg_stats.path.name,
            "bytes": svg_stats.bytes,
            "sha256": svg_stats.sha256,
            "path_elements": svg_stats.path_elements,
            "compression_ratio": round(svg_stats.compression_ratio, 2),
        }
    if "png" in selected:
        png_stats = render_png(
            bundle, layout, output_dir / f"{layout.stem}.png", width_px=png_width
        )
        outputs["png"] = {
            "file": png_stats.path.name,
            "bytes": png_stats.bytes,
            "sha256": png_stats.sha256,
            "width_px": png_stats.width_px,
            "height_px": png_stats.height_px,
            "colors": png_stats.colors,
        }

    receipt: dict[str, Any] = {
        "contract": RECEIPT_CONTRACT,
        "generator": GENERATOR,
        "stem": layout.stem,
        "max_n": bundle.max_n,
        "rows": layout.rows,
        "columns": layout.columns,
        "total_squares": bundle.total_squares,
        "grid_cases": bundle.grid_cases,
        "non_grid_cases": bundle.non_grid_cases,
        "proved_optimal_cases": bundle.proved_optimal_cases,
        "data_date": bundle.data_date,
        "bundle_sha256": bundle.bundle_sha256,
        "dimensions": {
            "width_units": layout.width_units,
            "height_units": layout.height_units,
            "width_in": round(layout.width_in, 6),
            "height_in": round(layout.height_in, 6),
            "width_pt": layout.width_pt,
            "height_pt": layout.height_pt,
            "pdf_limit_pt": PDF_MAX_DIMENSION_PT,
        },
        "outputs": outputs,
    }

    target_receipt = receipt_path or (output_dir / "poster-receipt.json")
    receipt_text = json.dumps(receipt, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    with atomic_output_file(target_receipt, make_parents=True) as temporary:
        temporary.write_text(receipt_text, encoding="utf-8")
    return receipt


def check_poster(
    bundle_dir: Path,
    output_dir: Path,
    *,
    max_n: int = DEFAULT_MAX_N,
    data_date: str | None = None,
    formats: Sequence[str] = DEFAULT_FORMATS,
    png_width: int = DEFAULT_PNG_WIDTH,
    receipt_path: Path | None = None,
) -> list[str]:
    """Verify existing poster outputs and `poster-receipt.json` against `bundle_dir`."""
    problems: list[str] = []
    bundle = load_pose_bundle(bundle_dir, max_n=max_n, data_date=data_date)
    layout = compute_poster_layout(
        bundle.max_n,
        grid_flags=[case.grid for case in bundle.cases],
    )
    target_receipt = receipt_path or (output_dir / "poster-receipt.json")
    if not target_receipt.is_file():
        return [f"missing poster receipt: {target_receipt}"]

    try:
        receipt = json.loads(target_receipt.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        return [f"invalid poster receipt JSON: {error}"]

    if receipt.get("contract") != RECEIPT_CONTRACT:
        problems.append(
            f"receipt contract mismatch: expected {RECEIPT_CONTRACT!r}, "
            f"got {receipt.get('contract')!r}"
        )
    if receipt.get("max_n") != bundle.max_n:
        problems.append(
            f"receipt max_n mismatch: expected {bundle.max_n}, got {receipt.get('max_n')!r}"
        )
    if receipt.get("data_date") != bundle.data_date:
        problems.append(
            f"receipt data_date mismatch: expected {bundle.data_date!r}, "
            f"got {receipt.get('data_date')!r}"
        )
    if receipt.get("bundle_sha256") != bundle.bundle_sha256:
        problems.append("receipt bundle_sha256 does not match current pose bundle")

    dims = receipt.get("dimensions")
    if not isinstance(dims, Mapping) or (
        dims.get("width_units") != layout.width_units
        or dims.get("height_units") != layout.height_units
        or dims.get("width_pt") != layout.width_pt
        or dims.get("height_pt") != layout.height_pt
    ):
        problems.append("receipt dimensions do not match PosterLayout")

    outputs = receipt.get("outputs")
    if not isinstance(outputs, Mapping):
        problems.append("receipt missing outputs mapping")
        return problems

    for fmt in formats:
        record = outputs.get(fmt)
        if not isinstance(record, Mapping):
            problems.append(f"receipt missing output entry for format {fmt!r}")
            continue
        file_name = str(record.get("file") or "")
        path = output_dir / file_name
        if not file_name or not path.is_file():
            problems.append(f"missing rendered {fmt} file: {path}")
            continue
        actual_size, actual_sha = _sha256_and_size(path)
        if actual_size != record.get("bytes"):
            problems.append(
                f"{file_name}: size {actual_size} does not match receipt {record.get('bytes')}"
            )
        if actual_sha != record.get("sha256"):
            problems.append(f"{file_name}: sha256 does not match receipt")

        if fmt == "pdf":
            raw = path.read_bytes()
            try:
                _x0, _y0, x1, y1 = parse_pdf_mediabox(raw)
                if abs(x1 - layout.width_pt) > 0.5 or abs(y1 - layout.height_pt) > 0.5:
                    problems.append(
                        f"{file_name}: MediaBox {x1}x{y1} pt does not match "
                        f"{layout.width_pt}x{layout.height_pt} pt"
                    )
                if parse_pdf_bundle_receipt(raw) != bundle.bundle_sha256:
                    problems.append(f"{file_name}: embedded bundle receipt mismatch")
            except ValueError as error:
                problems.append(f"{file_name}: {error}")
        elif fmt == "svg":
            try:
                root_attrib: dict[str, str] | None = None
                for event, elem in ET.iterparse(path, events=("start", "end")):
                    if event == "start" and root_attrib is None:
                        root_attrib = dict(elem.attrib)
                    elif event == "end":
                        elem.clear()
                if root_attrib is None:
                    problems.append(f"{file_name}: empty SVG document")
                else:
                    expected_vb = f"0 0 {layout.width_units} {layout.height_units}"
                    actual_vb = root_attrib.get("viewBox")
                    if actual_vb != expected_vb:
                        problems.append(
                            f"{file_name}: viewBox {actual_vb!r} != {expected_vb!r}"
                        )
                    if root_attrib.get("data-date") != bundle.data_date:
                        problems.append(f"{file_name}: data-date mismatch")
            except (ET.ParseError, UnicodeDecodeError) as error:
                problems.append(f"{file_name}: invalid SVG XML: {error}")
        elif fmt == "png":
            raw = path.read_bytes()
            try:
                w, h, embedded_sha = parse_png_bundle_receipt(raw)
                expected_h = max(1, round(png_width * layout.height_units / layout.width_units))
                if (w, h) != (png_width, expected_h):
                    problems.append(
                        f"{file_name}: dimensions {w}x{h} != expected {png_width}x{expected_h}"
                    )
                if embedded_sha != bundle.bundle_sha256:
                    problems.append(f"{file_name}: embedded bundle receipt mismatch")
            except ValueError as error:
                problems.append(f"{file_name}: {error}")

    return problems


def parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser."""
    command = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    command.add_argument(
        "--bundle-dir",
        type=Path,
        required=True,
        help="directory containing compiled SQPB meta.json and poses-*.bin shards",
    )
    command.add_argument(
        "--output-dir",
        type=Path,
        required=True,
        help="directory where poster outputs and poster-receipt.json are written or checked",
    )
    command.add_argument(
        "--max-n",
        type=int,
        default=DEFAULT_MAX_N,
        help=f"highest case n to render (default {DEFAULT_MAX_N})",
    )
    command.add_argument(
        "--data-date",
        type=str,
        default=None,
        help="ISO data date YYYY-MM-DD (defaults to bundle metadata or release pin date)",
    )
    command.add_argument(
        "--formats",
        type=str,
        default=",".join(DEFAULT_FORMATS),
        help="comma-separated formats to emit or verify: pdf,svg,png (default pdf,svg,png)",
    )
    command.add_argument(
        "--png-width",
        type=int,
        default=DEFAULT_PNG_WIDTH,
        help=f"target width in pixels for the preview PNG (default {DEFAULT_PNG_WIDTH})",
    )
    command.add_argument(
        "--receipt",
        type=Path,
        default=None,
        help="optional explicit JSON receipt path (default <output-dir>/poster-receipt.json)",
    )
    command.add_argument(
        "--check",
        action="store_true",
        help="verify existing poster outputs and receipt against bundle without writing",
    )
    return command


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point for direct poster rendering and receipt verification."""
    args = parser().parse_args(argv)
    try:
        formats = parse_formats(args.formats)
        if args.check:
            problems = check_poster(
                args.bundle_dir,
                args.output_dir,
                max_n=args.max_n,
                data_date=args.data_date,
                formats=formats,
                png_width=args.png_width,
                receipt_path=args.receipt,
            )
            if problems:
                for item in problems:
                    print(f"FAIL: {item}", file=sys.stderr)
                return 1
            print(
                f"poster check passed: n=1..{args.max_n} ({', '.join(formats)}) in "
                f"{args.output_dir}"
            )
            return 0

        receipt = render_poster(
            args.bundle_dir,
            args.output_dir,
            max_n=args.max_n,
            data_date=args.data_date,
            formats=formats,
            png_width=args.png_width,
            receipt_path=args.receipt,
        )
        dims = receipt["dimensions"]
        print(
            f"rendered {receipt['stem']} ({receipt['rows']}x{receipt['columns']}, "
            f"{dims['width_units']}x{dims['height_units']} units = "
            f"{dims['width_in']:.2f}x{dims['height_in']:.2f} in = "
            f"{dims['width_pt']:.2f}x{dims['height_pt']:.2f} pt, "
            f"date={receipt['data_date']}):"
        )
        for fmt, info in receipt["outputs"].items():
            extra = ""
            if fmt == "svg":
                ratio = info["compression_ratio"]
                total_sq = receipt["total_squares"]
                extra = (
                    f", {info['path_elements']:,} <path> elements "
                    f"({ratio:.1f}x vs {total_sq:,} squares)"
                )
            elif fmt == "png":
                extra = f", {info['width_px']}x{info['height_px']} px"
            print(f"  {fmt}: {info['file']} ({info['bytes']:,} bytes{extra})")
    except (CairoUnavailableError, FileNotFoundError, OSError, ValueError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    else:
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
