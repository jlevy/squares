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
import functools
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

from devtools import atlas_legend, atlas_print_font, poster_credits
from sqpack import release
from sqpack.known_best import RETRIEVED_DATE, display_bound_value, poster_pdf_name
from sqpack.render.color import hex_oklch, square_fill_palette
from sqpack.render.model import RenderSpec
from sqpack.render.style import FIRST_PARTY_ACCENT_COLOR, LABEL_MUTED_COLOR, PAPER_THEME
from sqpack.yamlio import safe_load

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
DEFAULT_ROW_SCALE_START = 2.8
DEFAULT_ROW_SCALE_END = 0.9
ROW_SCALE_SHIFT = 4.0
DEFAULT_FORMATS: tuple[str, ...] = ("pdf", "svg", "png")
VALID_FORMATS: frozenset[str] = frozenset(DEFAULT_FORMATS)

# Tightened `n = 1..1024` triangular poster geometry (derived from house card anatomy in
# `devtools/build_known_best_atlas.py`, with ~36% tighter horizontal outline gaps and ~38%
# tighter inter-row vertical whitespace, merging `n = 1` onto physical row 1 alongside
# `n = 2..4` for `max_n >= 2`, plus strictly monotonic shifted power-law per-row scaling
# from `2.8x` at physical row 1 down to `0.9x` at the final row while keeping typography fixed).
CSS_PIXELS_PER_INCH = 96.0
POINTS_PER_INCH = 72.0
POINTS_PER_UNIT = POINTS_PER_INCH / CSS_PIXELS_PER_INCH
PDF_MAX_DIMENSION_PT = 14400.0
PDF_TIME = "12:00:00Z"

POSTER_OUTER_MARGIN = 120.0
SUMMARY_SIDE_MARGIN = 60.0
POSTER_GRID_LEFT = POSTER_OUTER_MARGIN + SUMMARY_SIDE_MARGIN
SUMMARY_PACKING_SIZE = 158.0
SUMMARY_PACKING_INSET_X = 24.0
SUMMARY_PACKING_INSET_Y = 12.0
SUMMARY_HORIZONTAL_GAP = 29.0
SUMMARY_COLUMN_PITCH = SUMMARY_PACKING_SIZE + SUMMARY_HORIZONTAL_GAP
SUMMARY_LABEL_OFFSET = 30.0
SUMMARY_BOUND_OFFSET = 47.0
SUMMARY_LOWER_OFFSET = 64.0
SUMMARY_CAPTION_HEIGHT = 69.0
SUMMARY_VERTICAL_GAP = 35.0
SUMMARY_ROW_PITCH = SUMMARY_PACKING_SIZE + SUMMARY_CAPTION_HEIGHT + SUMMARY_VERTICAL_GAP
SUMMARY_CARD_WIDTH = 216.0
SUMMARY_CARD_RIGHT_INSET = SUMMARY_CARD_WIDTH - SUMMARY_PACKING_INSET_X - SUMMARY_PACKING_SIZE
SUMMARY_CARD_HEIGHT = SUMMARY_PACKING_INSET_Y + SUMMARY_PACKING_SIZE + SUMMARY_CAPTION_HEIGHT
SUMMARY_CONTAINER_STROKE = 1.15
SUMMARY_SQUARE_STROKE = 0.42
SUMMARY_OUTLINE_GAP = SUMMARY_COLUMN_PITCH - SUMMARY_PACKING_SIZE - SUMMARY_CONTAINER_STROKE
POSTER_GRID_GAP = 52.0
POSTER_GRID_MARKER_SIZE = 15.0
POSTER_GRID_MARKER_CLEARANCE_RATIO = 0.90
SUMMARY_LABEL_BASELINE = SUMMARY_PACKING_INSET_Y + SUMMARY_PACKING_SIZE + SUMMARY_LABEL_OFFSET
SUMMARY_BOUND_BASELINE = SUMMARY_PACKING_INSET_Y + SUMMARY_PACKING_SIZE + SUMMARY_BOUND_OFFSET
SUMMARY_LOWER_BASELINE = SUMMARY_PACKING_INSET_Y + SUMMARY_PACKING_SIZE + SUMMARY_LOWER_OFFSET
SUMMARY_BADGE_SIZE = 19.0
SUMMARY_BADGE_GAP = 4.0
SUMMARY_BADGE_FONT_SIZE = 15.0
SUMMARY_LABEL_CAP_RATIO = 0.70
SUMMARY_LABEL_SIZE = 29.0
SUMMARY_SMALL_SIZE = 14.0
POSTER_BOUND_DECIMAL_PLACES = 5
POSTER_BOUND_DEGREE_GAP = 5.0
SUMMARY_ITALIC_KERN = 0.055
#: Ratio of unit-square border width to drawn unit-square side at the 8x8 reference grid
#: (`0.42 / (158 / 8) = 42 / 1975 ~= 0.0212658`). Applied consistently across all rows,
#: thickening borders for larger unit squares and thinning them for denser grids while
#: capping at `SUMMARY_CONTAINER_STROKE` (`1.15`) so outer container boxes stay uniform.
SQUARE_STROKE_REFERENCE_GRID = 8.0
SQUARE_STROKE_RATIO = (
    SUMMARY_SQUARE_STROKE * SQUARE_STROKE_REFERENCE_GRID / SUMMARY_PACKING_SIZE
)

POSTER_TITLE_SIZE = 144.0
POSTER_TITLE_TRACKING = 4.5
POSTER_PROBLEM_SIZE = 66.0
POSTER_BODY_SIZE = 48.0
POSTER_BODY_LINE_PITCH = 72.0
POSTER_PROBLEM_LINE_PITCH = 99.0
POSTER_INFORMATION_WIDTH = 2600.0
POSTER_LEGEND_SWATCH_GAP = 20.0
POSTER_LEGEND_COLUMN_GAP = 130.0
POSTER_INFO_MAX_SCALE = 1.92
POSTER_INFO_CHANNEL_RATIO = 0.164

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
POSTER_WEBSITE = "squaremath.org"
POSTER_ROW_REFERENCE_LEGEND_RUNS: tuple[tuple[str, bool], ...] = (
    ("gray outline shows the ", False),
    ("k", True),
    (" \u00d7 ", False),
    ("k", True),
    (" grid square; each row shares one unit scale", False),
)
POSTER_REGULARIZATION_LINES: tuple[str, ...] = (
    "Drawn packings use Squares Project regularized views for cleaner display,",
    "based on Daniel\u2019s regularizer.",
)
POSTER_REGULARIZATION_LINE = " ".join(POSTER_REGULARIZATION_LINES)
DEFAULT_FIGURE_RECORD = ROOT / "atlas/known-best/composite-figure.json"

BACKGROUND_HEX = PAPER_THEME.background
BORDER_HEX = PAPER_THEME.container
#: Outer `k x k` row-reference square ink on white paper, matching the web atlas token
#: `--site-atlas-reference-ink` (`color-mix(in srgb, #5c6673 69%, #ffffff)` in light mode,
#: ~3.03:1 WCAG 1.4.11 graphic contrast on white, visibly distinct from both `#000000`
#: container outlines and `#47525f` muted labels).
REFERENCE_FRAME_HEX = "#8e959e"
INK_HEX = "#000000"
ACCENT_HEX = FIRST_PARTY_ACCENT_COLOR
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
PDF_DATA_REVISION_KEY = b"sqpack-poster-data-revision"
PNG_BUNDLE_RECEIPT_KEY = "sqpack-poster-bundle-sha256"
PNG_MAX_N_KEY = "sqpack-poster-max-n"
PNG_DATA_DATE_KEY = "sqpack-poster-data-date"
PNG_DATA_REVISION_KEY = "sqpack-poster-data-revision"

_HEX_COLOR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
_DATA_REVISION_RE = re.compile(r"^[0-9a-fA-F]{6,40}$")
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
_REFERENCE_FRAME_RGB = _hex_to_rgb(REFERENCE_FRAME_HEX)
_INK_RGB = _hex_to_rgb(INK_HEX)
_ACCENT_RGB = _hex_to_rgb(ACCENT_HEX)
_LABEL_MUTED_RGB = _hex_to_rgb(LABEL_MUTED_HEX)
_BADGE_MUTED_RGB = _hex_to_rgb(BADGE_MUTED_HEX)


def square_stroke_width(
    side: float,
    *,
    packing_size: float = SUMMARY_PACKING_SIZE,
) -> float:
    """Scale unit-square border proportionally to drawn unit-square size (8x8 ratio).

    Caps at `SUMMARY_CONTAINER_STROKE` (`1.15`) so unit-square borders never thicken
    the outer container outline on large low-n tiles.
    """
    unit = packing_size / side
    return min(SUMMARY_CONTAINER_STROKE, unit * SQUARE_STROKE_RATIO)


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


def format_side_caption(
    n: int,
    k: int,
    side: float,
    *,
    is_grid: bool,
    proved_optimal: bool,
    degree: int | None = None,
    explicit_display: str | None = None,
    max_width: float = SUMMARY_PACKING_SIZE,
) -> str:
    """Format the compact `s(n) = ...` or `s(n) <= ...` card caption.

    Shortens to 4 or 3 decimals when a long `deg ...` label on the same line needs room to
    keep at least `POSTER_BOUND_DEGREE_GAP` units of clearance inside `max_width`
    (matching `build_known_best_atlas`).
    """
    if explicit_display:
        return explicit_display
    relation = "=" if proved_optimal else "≤"
    if is_grid and abs(side - k) <= 1e-9:
        return f"s({n}) {relation} {k}"
    if abs(side - round(side)) <= 1e-12:
        return f"s({n}) {relation} {round(side)}"
    direction: Literal["exact", "upper"] = "exact" if proved_optimal else "upper"
    raw_side = f"{side:.15g}"
    if degree is None or degree < 2:
        value = display_bound_value(
            raw_side,
            decimal_places=POSTER_BOUND_DECIMAL_PLACES,
            direction=direction,
        )
        return f"s({n}) {relation} {value}"
    deg_width = _measure_print_text_width(f"deg {degree}", SUMMARY_SMALL_SIZE)
    italic_kern = SUMMARY_SMALL_SIZE * SUMMARY_ITALIC_KERN
    caption = ""
    for decimals in (POSTER_BOUND_DECIMAL_PLACES, POSTER_BOUND_DECIMAL_PLACES - 1, 3, 2):
        value = display_bound_value(raw_side, decimal_places=decimals, direction=direction)
        caption = f"s({n}) {relation} {value}"
        extent = _measure_print_text_width(caption, SUMMARY_SMALL_SIZE) + italic_kern
        if extent + POSTER_BOUND_DEGREE_GAP + deg_width <= max_width:
            return caption
    return caption


def _format_lower_caption(n: int, value: str) -> str:
    """Format the compact `s(n) >= ...` lower-bound card caption, floored at 5 decimals."""
    formatted = display_bound_value(
        value,
        decimal_places=POSTER_BOUND_DECIMAL_PLACES,
        direction="lower",
    )
    return f"s({n}) ≥ {formatted}"


def _matches_real_corpus(raw_cases: Sequence[Mapping[str, Any]], max_n: int) -> bool:
    """Return True when the bundle's early non-grid cases match the real known-best corpus."""
    for idx in range(min(max_n, 16)):
        credit = str(raw_cases[idx].get("credit") or "")
        if credit.startswith("Synthetic"):
            return False
    if max_n >= 5 and abs(float(raw_cases[4]["side"]) - (2.0 + math.sqrt(0.5))) > 1e-4:
        return False
    return not (max_n >= 11 and abs(float(raw_cases[10]["side"]) - 3.877083590022814) > 1e-3)


def _load_figure_entries(path: Path) -> dict[int, Mapping[str, Any]]:
    """Read `composite-figure.json` entries keyed by `n` (1..324)."""
    if not path.is_file():
        return {}
    document = json.loads(path.read_text(encoding="utf-8"))
    entries = document.get("figure", {}).get("entries", [])
    return {int(entry["n"]): entry for entry in entries if isinstance(entry, Mapping)}


def _load_frontier_case_facts(frontier_dir: Path | None, n: int) -> Mapping[str, Any] | None:
    """Read `packing` frontmatter from an optional staged `SquarePackingCase/v2` file."""
    if frontier_dir is None:
        return None
    for candidate in (frontier_dir / f"n-{n:04d}.md", frontier_dir / f"n-{n:03d}.md"):
        if candidate.is_file():
            text = candidate.read_text(encoding="utf-8")
            if not text.startswith("---\n"):
                return None
            parts = text.split("---\n", 2)
            if len(parts) < 3:
                return None
            parsed = safe_load(parts[1])
            if isinstance(parsed, Mapping) and isinstance(parsed.get("packing"), Mapping):
                return parsed["packing"]
            return None
    return None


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


def _normalize_data_revision(raw: str) -> str:
    """Validate and normalize a short commit hash (`release.DATA_REVISION_LENGTH` hex chars)."""
    cleaned = raw.strip()
    if not _DATA_REVISION_RE.fullmatch(cleaned):
        raise ValueError(f"invalid data_revision {raw!r}: expected 6-40 hex characters")
    return cleaned[: release.DATA_REVISION_LENGTH].lower()


def _resolve_default_data_revision(meta: Mapping[str, Any]) -> str:
    """Resolve a deterministic short data revision from bundle metadata or `release.py`."""
    candidate = meta.get("data_revision")
    if isinstance(candidate, str) and candidate.strip():
        return _normalize_data_revision(candidate)
    return _normalize_data_revision(release.DATA_REVISION)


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
    only_numerical: bool = False
    known_rigid: bool = False
    degree: int | None = None
    lower_display: str | None = None
    recent_upper: bool = False
    recent_lower: bool = False
    explicit_side_display: str | None = None

    @property
    def badges(self) -> tuple[tuple[str, bool], ...]:
        """House print badge list `(glyph, solid)` in canonical left-to-right order."""
        items: list[tuple[str, bool]] = []
        if self.proved_optimal:
            items.append(("O", True))
        if self.exact_value:
            items.append(("=", True))
        elif self.only_numerical:
            items.append(("≈", False))
        if self.known_rigid:
            items.append(("R", True))
        return tuple(items)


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
    data_revision: str = release.DATA_REVISION[: release.DATA_REVISION_LENGTH]
    exact_value_cases: int = 0
    only_numerical_cases: int = 0
    known_rigid_cases: int = 0
    recent_result_cases: int = 0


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
    data_revision: str | None = None,
    figure_record_path: Path | None = DEFAULT_FIGURE_RECORD,
    frontier_dir: Path | None = None,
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

    resolved_revision = (
        _normalize_data_revision(data_revision)
        if data_revision is not None
        else _resolve_default_data_revision(meta)
    )

    shard_metas = meta.get("shards")
    if not isinstance(shard_metas, list):
        raise TypeError(f"{meta_path}: shards must be a list")

    real_corpus = _matches_real_corpus(raw_cases, max_n)
    figure_entries: dict[int, Mapping[str, Any]] = {}
    recent_by_case: Mapping[int, Any] = {}
    if real_corpus and figure_record_path is not None and figure_record_path.is_file():
        figure_entries = _load_figure_entries(figure_record_path)
        try:
            from devtools.result_status import recent_contributions_by_case  # noqa: PLC0415

            recent_by_case = recent_contributions_by_case()
        except OSError, RuntimeError, ValueError:
            recent_by_case = {}

    cases: list[BundleCase] = []
    referenced_shards: set[int] = set()
    grid_cases = 0
    non_grid_cases = 0
    proved_optimal_cases = 0
    exact_value_cases = 0
    only_numerical_cases = 0
    known_rigid_cases = 0
    recent_result_cases = 0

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

        is_exact_integer_grid = is_grid and abs(side - k) <= 1e-9
        cf_entry = figure_entries.get(n)
        frontier_facts = (
            _load_frontier_case_facts(frontier_dir, n) if cf_entry is None else None
        )

        degree: int | None = None
        lower_display: str | None = None
        recent_upper = False
        recent_lower = False
        known_rigid = False

        if cf_entry is not None:
            proved_optimal = cf_entry.get("optimality", {}).get("status") == "proved"
            cf_side = float(cf_entry["side"]["value"])
            side_matches = abs(side - cf_side) <= 1e-4
            if side_matches:
                badges = cf_entry.get("badges", ())
                exact_value = any(b.get("glyph") == "=" for b in badges)
                only_numerical = any(b.get("glyph") == "≈" for b in badges)
                known_rigid = bool(cf_entry.get("rigidity", {}).get("known_rigid", False))
                raw_deg = cf_entry.get("exactness", {}).get("degree")
                degree = int(raw_deg) if isinstance(raw_deg, int) and raw_deg >= 2 else None
            else:
                exact_value = is_exact_integer_grid
                only_numerical = not exact_value
                known_rigid = is_exact_integer_grid and n == k * k
            lower_info = cf_entry.get("lower")
            if (
                isinstance(lower_info, Mapping)
                and lower_info.get("shown")
                and not proved_optimal
                and lower_info.get("value") is not None
            ):
                lower_display = _format_lower_caption(n, str(lower_info["value"]))
            recent = recent_by_case.get(n)
            if recent is not None:
                recent_upper = bool(recent.upper and side_matches)
                recent_lower = bool(recent.lower and lower_display is not None)
        elif frontier_facts is not None:
            proved_optimal = frontier_facts.get("status") == "proved" or (
                is_exact_integer_grid and 0 <= (k * k - n) <= 3
            )
            ub = frontier_facts.get("reported_upper_bound") or {}
            if is_exact_integer_grid:
                exact_value = True
                only_numerical = False
                known_rigid = n == k * k
            elif isinstance(ub, Mapping) and ub.get("exact_form"):
                exact_value = True
                only_numerical = False
                raw_deg = ub.get("algebraic_degree")
                degree = int(raw_deg) if isinstance(raw_deg, int) and raw_deg >= 2 else None
            else:
                exact_value = False
                only_numerical = True
            vlb = frontier_facts.get("verified_lower_bound")
            if (
                not proved_optimal
                and isinstance(vlb, Mapping)
                and vlb.get("value") is not None
                and str(vlb["value"]).strip()
            ):
                lower_display = _format_lower_caption(n, str(vlb["value"]).strip())
        else:
            if "proved_optimal" in entry:
                proved_optimal = bool(entry["proved_optimal"])
            else:
                # Universal theorem across all k >= 1: s(k^2 - c) = k for c in {0, 1, 2, 3}
                # (trivial, T-084, T-086, T-064).
                proved_optimal = is_exact_integer_grid and 0 <= (k * k - n) <= 3

            if "exact_value" in entry:
                exact_value = bool(entry["exact_value"])
            else:
                exact_value = proved_optimal or is_exact_integer_grid

            only_numerical = not exact_value
            known_rigid = (
                bool(entry["known_rigid"])
                if "known_rigid" in entry
                else (is_exact_integer_grid and n == k * k)
            )
            raw_deg = entry.get("degree")
            if isinstance(raw_deg, int) and raw_deg >= 2:
                degree = raw_deg

        if proved_optimal:
            proved_optimal_cases += 1
        if exact_value:
            exact_value_cases += 1
        if only_numerical:
            only_numerical_cases += 1
        if known_rigid:
            known_rigid_cases += 1
        if recent_upper or recent_lower:
            recent_result_cases += 1

        explicit_display = entry.get("side_display")
        explicit_text = str(explicit_display) if isinstance(explicit_display, str) else None
        side_display = format_side_caption(
            n,
            k,
            side,
            is_grid=is_grid,
            proved_optimal=proved_optimal,
            degree=degree,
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
                only_numerical=only_numerical,
                known_rigid=known_rigid,
                degree=degree,
                lower_display=lower_display,
                recent_upper=recent_upper,
                recent_lower=recent_lower,
                explicit_side_display=explicit_text,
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
        data_revision=resolved_revision,
        bundle_sha256=hasher.hexdigest(),
        grid_cases=grid_cases,
        non_grid_cases=non_grid_cases,
        proved_optimal_cases=proved_optimal_cases,
        total_squares=max_n * (max_n + 1) // 2,
        exact_value_cases=exact_value_cases,
        only_numerical_cases=only_numerical_cases,
        known_rigid_cases=known_rigid_cases,
        recent_result_cases=recent_result_cases,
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
    physical_row: int = 1
    row_scale: float = 1.0
    card_width: float = SUMMARY_CARD_WIDTH
    card_height: float = SUMMARY_CARD_HEIGHT


@dataclass(frozen=True, slots=True)
class RowLayout:
    """Per-physical-row geometry summary under monotonic power-law per-row scaling."""

    row: int
    scale: float
    packing_size: float
    horizontal_gap: float
    grid_gap: float
    vertical_gap: float
    width: float
    left_packing_x: float
    top_packing_y: float
    card_count: int
    physical_row: int = 1
    mathematical_rows: tuple[int, ...] = ()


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
    physical_row: int = 1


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
    physical_rows: int = 1
    row_scale_start: float = DEFAULT_ROW_SCALE_START
    row_scale_end: float = DEFAULT_ROW_SCALE_END
    row_layouts: tuple[RowLayout, ...] = ()
    max_row_width: float = 0.0
    widest_row: int = 1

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


@dataclass(frozen=True, slots=True)
class TilePackingGeometry:
    """Bottom-left anchored packing geometry inside one card's packing slot."""

    reference_side: float
    ratio: float
    drawing_size: float
    offset_y: float
    show_reference: bool


def row_scale_factor(
    row: int,
    rows: int,
    *,
    scale_start: float = DEFAULT_ROW_SCALE_START,
    scale_end: float = DEFAULT_ROW_SCALE_END,
    shift: float = ROW_SCALE_SHIFT,
) -> float:
    """Return the monotonic shifted power-law scaling factor `s_k` for row `k` in `1..rows`.

    Uses `s_k = scale_start * ((k + shift) / (1 + shift)) ** (-alpha)` with
    `alpha = ln(scale_start / scale_end) / ln((rows + shift) / (1 + shift))` so row widths
    `W_k ~ (2k - 1) * s_k` increase strictly monotonically all the way to the final row
    (avoiding the parabolic bottom tuck-in of linear decay) while keeping a clean outward
    diagonal silhouette across all physical visual rows (31 at `n = 1024`).
    """
    if rows < 1 or not 1 <= row <= rows:
        raise ValueError(f"row={row} must be in 1..rows={rows}")
    if scale_start <= 0.0 or not math.isfinite(scale_start):
        raise ValueError(f"row_scale_start must be positive and finite, got {scale_start!r}")
    if scale_end <= 0.0 or not math.isfinite(scale_end):
        raise ValueError(f"row_scale_end must be positive and finite, got {scale_end!r}")
    if shift <= -1.0 or not math.isfinite(shift):
        raise ValueError(f"shift must be > -1 and finite, got {shift!r}")
    if rows == 1:
        return 1.0
    if abs(scale_start - scale_end) <= 1e-12:
        return scale_start
    alpha = math.log(scale_start / scale_end) / math.log((rows + shift) / (1.0 + shift))
    return scale_start * (((row + shift) / (1.0 + shift)) ** (-alpha))


def tile_packing_geometry(
    case: BundleCase,
    *,
    packing_size: float = SUMMARY_PACKING_SIZE,
    row_sizing: bool = True,
) -> TilePackingGeometry:
    """Compute row-sized (`k x k` reference) or fixed slot geometry for one case card."""
    reference_side = float(case.k) if row_sizing else case.side
    ratio = min(1.0, case.side / reference_side)
    drawing_size = packing_size * ratio
    offset_y = packing_size - drawing_size
    show_reference = row_sizing and case.side < float(case.k) - 1e-9
    return TilePackingGeometry(
        reference_side=reference_side,
        ratio=ratio,
        drawing_size=drawing_size,
        offset_y=offset_y,
        show_reference=show_reference,
    )


def _side_display_for_tile(case: BundleCase, packing_size: float) -> str:
    """Ensure `s(n)` + `deg d` fits cleanly inside `packing_size` on narrowed rows."""
    if (
        case.explicit_side_display is not None
        or case.degree is None
        or case.degree < 2
        or packing_size >= SUMMARY_PACKING_SIZE - 1e-9
    ):
        return case.side_display
    return format_side_caption(
        case.n,
        case.k,
        case.side,
        is_grid=case.grid,
        proved_optimal=case.proved_optimal,
        degree=case.degree,
        max_width=packing_size,
    )


@dataclass(frozen=True, slots=True)
class _PhysicalRowSpec:
    """Intermediate specification for one physical visual row prior to right-alignment."""

    physical_row: int
    row: int
    mathematical_rows: tuple[int, ...]
    row_first: int
    row_last: int
    scale: float
    packing_size: float
    horizontal_gap: float
    grid_gap: float
    vertical_gap: float
    gap_before_ns: tuple[int, ...]
    grid_ns: frozenset[int]
    marker_specs: tuple[tuple[int, int, bool], ...]
    width: float
    packing_y: float


def compute_poster_layout(
    max_n: int,
    *,
    grid_flags: Sequence[bool] | None = None,
    row_scale_start: float = DEFAULT_ROW_SCALE_START,
    row_scale_end: float = DEFAULT_ROW_SCALE_END,
) -> PosterLayout:
    """Compute right-aligned poster coordinates with tightened gaps and monotonic row scaling.

    For `max_n >= 2`, mathematical row 1 (`n = 1`, `1 x 1 GRID`) merges onto physical row 1
    alongside mathematical row 2 (`n = 2..min(4, max_n)`, `2 x 2 GRID`), separated by
    `hgap_1 + grid_gap_1` so both vertical grid labels sit cleanly beside their segments;
    each subsequent physical row `p >= 2` carries mathematical row `k = p + 1` (`31` visual
    rows for `max_n = 1024`). For `max_n == 1`, a single physical row renders `n = 1` at
    scale `1.0`.

    Each physical row `p` in `1..physical_rows` scales its packing slots and proportional
    horizontal/vertical gaps by `row_scale_factor(p, physical_rows)` (`2.8x` at physical
    row 1 down to `0.9x` at the final row) while keeping all card typography, badges, and
    caption vertical offsets fixed. Row widths increase strictly monotonically through the
    final row (`widest_row == rows` at `n = 324` and `n = 1024`), and every physical row is
    right-aligned against `max_row_width`.
    """
    if max_n < 1:
        raise ValueError(f"max_n must be positive, got {max_n}")
    if grid_flags is not None and len(grid_flags) < max_n:
        raise ValueError(f"grid_flags length {len(grid_flags)} is smaller than max_n={max_n}")
    if row_scale_start <= 0.0 or not math.isfinite(row_scale_start):
        raise ValueError(
            f"row_scale_start must be positive and finite, got {row_scale_start!r}"
        )
    if row_scale_end <= 0.0 or not math.isfinite(row_scale_end):
        raise ValueError(f"row_scale_end must be positive and finite, got {row_scale_end!r}")

    rows = math.isqrt(max_n - 1) + 1
    physical_rows = 1 if rows == 1 else rows - 1
    info_left = POSTER_GRID_LEFT + SUMMARY_PACKING_INSET_X
    info_top = POSTER_OUTER_MARGIN

    # Exact 1.0 house information scale for 15..18 rows (matching known-best-1-324),
    # scaling proportionally up to POSTER_INFO_MAX_SCALE on larger 32-row posters so
    # the upper-left header balances the full sheet, and scaling down on small fixtures.
    if rows < 15:
        info_scale = max(0.12, (rows - 1) / 14.0)
    elif rows <= 18:
        info_scale = 1.0
    else:
        info_scale = round(min(POSTER_INFO_MAX_SCALE, rows / 16.5), 4)

    # First pass: compute exact per-physical-row scales, widths, and cumulative vertical
    # positions so every visual row can be right-aligned against the true widest row.
    row_specs: list[_PhysicalRowSpec] = []
    y_cursor = POSTER_OUTER_MARGIN + SUMMARY_PACKING_INSET_Y
    for p in range(1, physical_rows + 1):
        sp = row_scale_factor(
            p, physical_rows, scale_start=row_scale_start, scale_end=row_scale_end
        )
        packing_size_p = SUMMARY_PACKING_SIZE * sp
        hgap_p = SUMMARY_HORIZONTAL_GAP * sp
        grid_gap_p = POSTER_GRID_GAP * sp
        vgap_p = SUMMARY_VERTICAL_GAP * sp

        if max_n == 1:
            math_row = 1
            mathematical_rows: tuple[int, ...] = (1,)
            row_first, row_last = 1, 1
            row1_is_grid = True if grid_flags is None else bool(grid_flags[0])
            grid_ns = frozenset((1,)) if row1_is_grid else frozenset()
            gap_before_ns: tuple[int, ...] = ()
            marker_specs: tuple[tuple[int, int, bool], ...] = (
                ((1, 1, False),) if row1_is_grid else ()
            )
        elif p == 1:
            math_row = 2
            mathematical_rows = (1, 2)
            row_first = 1
            row_last = min(max_n, 4)
            row1_is_grid = True if grid_flags is None else bool(grid_flags[0])
            row2_grid_first: int | None = None
            if grid_flags is None:
                row2_grid_first = 2
            else:
                cursor = row_last
                while cursor >= 2 and grid_flags[cursor - 1]:
                    row2_grid_first = cursor
                    cursor -= 1

            grid_set: set[int] = set()
            if row1_is_grid:
                grid_set.add(1)
            if row2_grid_first is not None:
                grid_set.update(range(row2_grid_first, row_last + 1))
            grid_ns = frozenset(grid_set)

            gap_list: list[int] = [2]
            if row2_grid_first is not None and row2_grid_first > 2:
                gap_list.append(row2_grid_first)
            gap_before_ns = tuple(gap_list)

            m_specs: list[tuple[int, int, bool]] = []
            if row1_is_grid:
                m_specs.append((1, 1, False))
            if row2_grid_first is not None:
                m_specs.append((2, row2_grid_first, row2_grid_first > 2))
            marker_specs = tuple(m_specs)
        else:
            k = p + 1
            math_row = k
            mathematical_rows = (k,)
            row_first = (k - 1) ** 2 + 1
            row_last = min(max_n, k * k)

            # Only the unbroken trailing canonical-grid suffix gets the inline separator gap.
            grid_first: int | None = None
            if grid_flags is None:
                if row_last == k * k:
                    grid_first = k * k
            else:
                cursor = row_last
                while cursor >= row_first and grid_flags[cursor - 1]:
                    grid_first = cursor
                    cursor -= 1

            grid_ns = (
                frozenset(range(grid_first, row_last + 1))
                if grid_first is not None
                else frozenset()
            )
            gap_before_ns = (
                (grid_first,) if (grid_first is not None and grid_first > row_first) else ()
            )
            marker_specs = (
                ((k, grid_first, grid_first > row_first),) if grid_first is not None else ()
            )

        row_count = row_last - row_first + 1
        extra_gap = grid_gap_p * len(gap_before_ns)
        row_width = row_count * packing_size_p + (row_count - 1) * hgap_p + extra_gap
        row_specs.append(
            _PhysicalRowSpec(
                physical_row=p,
                row=math_row,
                mathematical_rows=mathematical_rows,
                row_first=row_first,
                row_last=row_last,
                scale=sp,
                packing_size=packing_size_p,
                horizontal_gap=hgap_p,
                grid_gap=grid_gap_p,
                vertical_gap=vgap_p,
                gap_before_ns=gap_before_ns,
                grid_ns=grid_ns,
                marker_specs=marker_specs,
                width=row_width,
                packing_y=y_cursor,
            )
        )
        y_cursor += (
            packing_size_p + SUMMARY_CAPTION_HEIGHT + (vgap_p if p < physical_rows else 0.0)
        )

    widest_spec = max(row_specs, key=lambda spec: spec.width)
    widest_row = widest_spec.row
    max_row_width = widest_spec.width
    columns = max(2 * rows - 1, *(spec.row_last - spec.row_first + 1 for spec in row_specs))

    grid_right_packing = info_left + max_row_width
    width_units = math.ceil(grid_right_packing + SUMMARY_CARD_RIGHT_INSET + POSTER_OUTER_MARGIN)
    height_units = math.ceil(y_cursor + POSTER_OUTER_MARGIN)
    common_right_packing = float(width_units) - POSTER_OUTER_MARGIN - SUMMARY_CARD_RIGHT_INSET

    width_in = width_units / CSS_PIXELS_PER_INCH
    height_in = height_units / CSS_PIXELS_PER_INCH
    width_pt = width_units * POINTS_PER_UNIT
    height_pt = height_units * POINTS_PER_UNIT

    tiles: list[TilePlacement] = []
    markers: list[GridMarkerPlacement] = []
    row_layouts: list[RowLayout] = []

    for spec in row_specs:
        row_count = spec.row_last - spec.row_first + 1
        col_pitch_p = spec.packing_size + spec.horizontal_gap
        row_left_packing = common_right_packing - spec.width
        row_top = spec.packing_y - SUMMARY_PACKING_INSET_Y
        card_width_p = SUMMARY_PACKING_INSET_X + spec.packing_size + SUMMARY_CARD_RIGHT_INSET
        card_height_p = SUMMARY_PACKING_INSET_Y + spec.packing_size + SUMMARY_CAPTION_HEIGHT

        row_layouts.append(
            RowLayout(
                row=spec.row,
                scale=spec.scale,
                packing_size=spec.packing_size,
                horizontal_gap=spec.horizontal_gap,
                grid_gap=spec.grid_gap,
                vertical_gap=spec.vertical_gap,
                width=spec.width,
                left_packing_x=row_left_packing,
                top_packing_y=spec.packing_y,
                card_count=row_count,
                physical_row=spec.physical_row,
                mathematical_rows=spec.mathematical_rows,
            )
        )

        for n in range(spec.row_first, spec.row_last + 1):
            col = n - spec.row_first
            tile_math_row = _grid_side_for_n(n)
            is_grid_segment = n in spec.grid_ns
            gap_offset = spec.grid_gap * sum(
                1 for boundary_n in spec.gap_before_ns if n >= boundary_n
            )
            packing_x = row_left_packing + col_pitch_p * col + gap_offset
            card_x = packing_x - SUMMARY_PACKING_INSET_X
            tiles.append(
                TilePlacement(
                    n=n,
                    row=tile_math_row,
                    column=col,
                    segment="grid" if is_grid_segment else "non-grid",
                    card_x=card_x,
                    card_y=row_top,
                    packing_x=packing_x,
                    packing_y=spec.packing_y,
                    packing_size=spec.packing_size,
                    physical_row=spec.physical_row,
                    row_scale=spec.scale,
                    card_width=card_width_p,
                    card_height=card_height_p,
                )
            )

        outline_gap_p = max(0.0, spec.horizontal_gap - SUMMARY_CONTAINER_STROKE)
        clearance_p = outline_gap_p * POSTER_GRID_MARKER_CLEARANCE_RATIO
        for marker_row, first_grid_n, has_irregular_prefix in spec.marker_specs:
            first_grid_tile = tiles[first_grid_n - 1]
            label = f"{marker_row}\u00d7{marker_row} GRID"
            local_x, ink_left, ink_right, ink_bottom = _marker_font_metrics(
                label, POSTER_GRID_MARKER_SIZE
            )
            center_x = (
                first_grid_tile.packing_x
                - SUMMARY_CONTAINER_STROKE / 2.0
                - clearance_p
                - ink_bottom
            )
            center_y = (
                first_grid_tile.packing_y
                + spec.packing_size / 2.0
                + (ink_left + ink_right) / 2.0
            )
            markers.append(
                GridMarkerPlacement(
                    row=marker_row,
                    first_grid_n=first_grid_n,
                    label=label,
                    center_x=center_x,
                    center_y=center_y,
                    local_x=local_x,
                    font_size=POSTER_GRID_MARKER_SIZE,
                    has_irregular_prefix=has_irregular_prefix,
                    physical_row=spec.physical_row,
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
        physical_rows=physical_rows,
        row_scale_start=row_scale_start,
        row_scale_end=row_scale_end,
        row_layouts=tuple(row_layouts),
        max_row_width=max_row_width,
        widest_row=widest_row,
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
    try:
        dec_size = Decimal(str(round(font_size, 4)))
        g_left, g_top, g_right, g_bottom = (
            float(value) for value in atlas_print_font.ink_bounds(glyph, dec_size)
        )
        text_x = x + size / 2.0 - (g_left + g_right) / 2.0
        baseline = top + size / 2.0 - (g_top + g_bottom) / 2.0
        anchor = "start"
    except FileNotFoundError, ValueError:
        text_x = x + size / 2.0
        baseline = top + size * 0.78
        anchor = "middle"
    return (
        f'<rect data-feature="evidence-badge" x="{_fmt(x, decimals)}" '
        f'y="{_fmt(top, decimals)}" width="{_fmt(size, decimals)}" '
        f'height="{_fmt(size, decimals)}" rx="{_fmt(rx, decimals)}" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="{_fmt(sw, decimals)}"/>'
        f'<text x="{_fmt(text_x, decimals)}" y="{_fmt(baseline, decimals)}" '
        f'text-anchor="{anchor}" font-family="{SVG_FONT_STACK}" '
        f'font-size="{_fmt(font_size, decimals)}" font-weight="700" '
        f'fill="{glyph_fill}">{xml_escape(glyph)}</text>'
    )


def _split_function_display(display: str) -> tuple[str, str, str]:
    """Split `s(n) <= 3.87708` into `(func, mid, value)` for italic `s` and optional accent."""
    if len(display) >= 2 and display[0] == "s" and display[1] == "(":
        rest = display[1:]
        head, sep, value = rest.rpartition(" ")
        if sep:
            return "s", head + sep, value
        return "s", rest, ""
    return "", display, ""


def _svg_function_text(
    feature: str,
    display: str,
    *,
    x: str,
    y: str,
    font_size: float,
    accent: bool = False,
) -> str:
    """Emit `<text>` with italic `s`, house kerning, and optional crimson value accent."""
    func, mid, value = _split_function_display(display)
    kern = _fmt(font_size * SUMMARY_ITALIC_KERN)
    parts: list[str] = []
    if func:
        parts.append(
            f'<tspan font-style="italic" font-family="{SVG_ITALIC_FONT_STACK}">'
            f"{xml_escape(func)}</tspan>"
        )
        if accent and value:
            parts.append(f'<tspan dx="{kern}">{xml_escape(mid)}</tspan>')
            parts.append(f'<tspan fill="{ACCENT_HEX}">{xml_escape(value)}</tspan>')
        else:
            parts.append(f'<tspan dx="{kern}">{xml_escape(mid + value)}</tspan>')
    else:
        parts.append(xml_escape(display))
    return (
        f'<text data-feature="{feature}" x="{x}" y="{y}" '
        f'font-family="{SVG_FONT_STACK}" font-size="{_fmt(font_size, 1)}" '
        f'font-weight="700" fill="{INK_HEX}">{"".join(parts)}</text>'
    )


def _measure_print_text_width(text: str, size: float) -> float:
    try:
        return float(atlas_print_font.text_width(text, Decimal(str(round(size, 4)))))
    except FileNotFoundError, ValueError:
        return len(text) * size * 0.56


@functools.cache
def _load_default_poster_credits() -> poster_credits.PosterCreditsRegistry:
    return poster_credits.load_poster_credits()


@dataclass(frozen=True, slots=True)
class InfoTextLine:
    """One wrapped editorial or credit line inside the upper-left poster information block."""

    feature: str
    y: float
    text: str


@dataclass(frozen=True, slots=True)
class InfoBlockPlan:
    """Shared geometry for the upper-left title, swapped legend, credits, and colophon."""

    title_y: float
    explainer_y: float
    legend_top_y: float
    right_col_x: float
    legend_right: float
    legend_rows: int
    visual_rows: tuple[tuple[str, str], ...]
    status_rows: tuple[tuple[str, bool, str], ...]
    paragraph_lines: tuple[InfoTextLine, ...]
    bottom_y: float


def _legend_columns(
    bundle: PoseBundle,
) -> tuple[tuple[tuple[str, str], ...], tuple[tuple[str, bool, str], ...]]:
    """Return left visual/notation rows and right status-badge rows (swapped order)."""
    recent_suffix = atlas_legend.recent_label().removeprefix("recent result, ")
    visual_rows = (
        ("angles", "colors indicate distinct tilt angles"),
        ("shades", "shade indicates number of full-side contacts"),
        ("degree", "deg is the algebraic degree of that side length"),
        ("recent", f" ({recent_suffix})"),
    )
    status_rows = (
        ("O", True, f"proved optimal ({bundle.proved_optimal_cases:,} of {bundle.max_n:,})"),
        ("=", True, f"exact value known ({bundle.exact_value_cases:,} of {bundle.max_n:,})"),
        (
            "≈",
            False,
            f"only known numerically ({bundle.only_numerical_cases:,} of {bundle.max_n:,})",
        ),
        ("R", True, f"rigid ({bundle.known_rigid_cases:,} of {bundle.max_n:,})"),
    )
    return visual_rows, status_rows


def _provenance_sentence(bundle: PoseBundle) -> str:
    if bundle.max_n > 324:
        return (
            "Packings and bounds for 1\u2013324 from the Squares Project audited frontier; "
            f"cases 325\u2013{bundle.max_n:,} compiled and verified from community packings, "
            "including Kaggle notebooks via Daniel\u2019s catalog, GeiserX, and Couzo."
        )
    return "Bounds, proofs, and constructions from the Squares Project audited frontier."


def _triangle_frontier_x(layout: PosterLayout, y: float) -> float:
    """Piecewise-linear left diagonal frontier `x(y)` of the right-aligned packing triangle."""
    if not layout.row_layouts:
        return layout.width_units
    marker_margin = 110.0 if layout.grid_markers else 0.0
    tops: list[tuple[float, float]] = [
        (
            row.top_packing_y,
            row.left_packing_x - (marker_margin if row.physical_row == 1 else 0.0),
        )
        for row in layout.row_layouts
    ]
    if y <= tops[0][0]:
        return tops[0][1]
    for idx in range(1, len(tops)):
        y0, x0 = tops[idx - 1]
        y1, x1 = tops[idx]
        if y <= y1 and y1 > y0:
            t = (y - y0) / (y1 - y0)
            return x0 + t * (x1 - x0)
    return tops[-1][1]


def _wrap_diagonal_balanced(
    tokens: Sequence[str],
    *,
    size: float,
    left: float,
    y_start: float,
    pitch: float,
    layout: PosterLayout,
    channel: float,
    cap_right: float,
    min_width: float,
) -> tuple[list[tuple[float, str]], float]:
    """Wrap `tokens` so every line hugs `_triangle_frontier_x(y) - channel`.

    Uses a greedy pass to establish the minimal line count `k`, then dynamic programming over
    `k` lines so each line stays inside the shrinking diagonal measure without leaving an
    orphan last line.
    """
    if not tokens:
        return [], y_start

    def avail_at(line_idx: int) -> float:
        y = y_start + line_idx * pitch
        target = min(_triangle_frontier_x(layout, y) - channel, cap_right)
        return max(min_width, target - left)

    n = len(tokens)
    joined_w: dict[tuple[int, int], float] = {}
    for a in range(n):
        cur = ""
        for b in range(a + 1, n + 1):
            cur = tokens[a] if b == a + 1 else f"{cur} {tokens[b - 1]}"
            joined_w[(a, b)] = _measure_print_text_width(cur, size)

    line_count = 0
    pos = 0
    while pos < n:
        avail = avail_at(line_count)
        nxt = pos + 1
        while nxt < n and joined_w[(pos, nxt + 1)] <= avail:
            nxt += 1
        pos = nxt
        line_count += 1

    if line_count == 1:
        return [(y_start, " ".join(tokens))], y_start + pitch

    inf = 1e18
    dp: list[list[float]] = [[inf] * (n + 1) for _ in range(line_count + 1)]
    parent: list[list[int]] = [[-1] * (n + 1) for _ in range(line_count + 1)]
    dp[0][0] = 0.0
    for i in range(line_count):
        avail = avail_at(i)
        is_last = i == line_count - 1
        for a in range(i, n):
            base_cost = dp[i][a]
            if base_cost >= inf:
                continue
            max_b = n - (line_count - 1 - i)
            for b in range(a + 1, max_b + 1):
                width = joined_w[(a, b)]
                if width > avail and b > a + 1:
                    break
                fill = width / avail
                target_fill = 0.86 if is_last else 0.96
                shortfall = max(0.0, target_fill - fill)
                orphan_pen = 3.0 * max(0.0, 0.45 - fill) ** 2 if is_last else 0.0
                overflow_pen = 100.0 * max(0.0, fill - 1.0) ** 2
                cost = base_cost + shortfall * shortfall + orphan_pen + overflow_pen
                if cost < dp[i + 1][b]:
                    dp[i + 1][b] = cost
                    parent[i + 1][b] = a

    lines: list[tuple[float, str]] = []
    idx = n
    for i in range(line_count, 0, -1):
        a = parent[i][idx]
        if a < 0:
            # Fallback to single greedy pass if extreme narrow fixture prevents k-way DP.
            break
        lines.append((y_start + (i - 1) * pitch, " ".join(tokens[a:idx])))
        idx = a
    else:
        lines.reverse()
        return lines, y_start + line_count * pitch

    fallback_lines: list[tuple[float, str]] = []
    pos = 0
    li = 0
    while pos < n:
        avail = avail_at(li)
        nxt = pos + 1
        while nxt < n and joined_w[(pos, nxt + 1)] <= avail:
            nxt += 1
        fallback_lines.append((y_start + li * pitch, " ".join(tokens[pos:nxt])))
        pos = nxt
        li += 1
    return fallback_lines, y_start + li * pitch


def _credit_group_tokens(group: poster_credits.CreditGroup) -> list[str]:
    """Tokenize a credit group keeping each multi-word contributor name intact."""
    tokens = group.prefix.split()
    last_idx = len(group.names) - 1
    for idx, name in enumerate(group.names):
        tokens.append(f"{name}," if idx < last_idx else name)
    return tokens


def build_info_block_plan(
    bundle: PoseBundle,
    layout: PosterLayout,
    *,
    row_sizing: bool = True,
) -> InfoBlockPlan:
    """Compute exact shared SVG/Cairo layout for the upper-left editorial and credits block."""
    s = layout.info_scale
    left = layout.info_left
    top = layout.info_top
    title_size = POSTER_TITLE_SIZE * s
    problem_size = POSTER_PROBLEM_SIZE * s
    body_size = POSTER_BODY_SIZE * s
    body_pitch = POSTER_BODY_LINE_PITCH * s
    problem_pitch = POSTER_PROBLEM_LINE_PITCH * s
    section_gap = body_size * 1.85

    title_y = top + title_size
    explainer_y = title_y + section_gap + problem_size * 0.75
    legend_top_y = (
        explainer_y + len(POSTER_EXPLAINER_LINES) * problem_pitch + section_gap * 0.85
    )

    badge_size = body_size * 0.96
    swatch_size = body_size
    mark_gap = POSTER_LEGEND_SWATCH_GAP * s
    angles, shades = _legend_palette_swatches()
    visual_rows, status_rows = _legend_columns(bundle)

    def _visual_width(kind: str, label_text: str) -> float:
        if kind == "angles":
            return (
                len(angles) * swatch_size
                + mark_gap
                + _measure_print_text_width(label_text, body_size)
            )
        if kind == "shades":
            return (
                len(shades) * swatch_size
                + mark_gap
                + _measure_print_text_width(label_text, body_size)
            )
        if kind == "recent":
            return _measure_print_text_width(f"recent result{label_text}", body_size)
        return _measure_print_text_width(label_text, body_size)

    left_col_width = max(_visual_width(kind, text) for kind, text in visual_rows)
    right_col_x = left + left_col_width + POSTER_LEGEND_COLUMN_GAP * s
    right_col_width = max(
        badge_size + mark_gap + _measure_print_text_width(text, body_size)
        for _glyph, _solid, text in status_rows
    )
    legend_right = right_col_x + right_col_width
    legend_rows = len(visual_rows) + (1 if row_sizing else 0)

    # Categorized credits and editorial notes wrapped along the triangle's left diagonal.
    y = legend_top_y + legend_rows * body_pitch + section_gap * 0.85
    para_gap = section_gap * 0.62
    channel = layout.width_units * POSTER_INFO_CHANNEL_RATIO
    cap_right = legend_right + 120.0 * (s / POSTER_INFO_MAX_SCALE)
    min_width = max(420.0 * s, layout.width_units * 0.08)

    paragraph_lines: list[InfoTextLine] = []
    registry = _load_default_poster_credits()
    credit_groups = poster_credits.credits_for_horizon(registry, bundle.max_n)
    feature_by_key = {
        "packings": "credit-packings",
        "lower_bounds": "credit-lower-bounds",
        "optimality": "credit-optimality",
        "formalizations": "credit-formalizations",
    }
    first_para = True
    for group in credit_groups:
        if not first_para:
            y += para_gap
        first_para = False
        wrapped, y = _wrap_diagonal_balanced(
            _credit_group_tokens(group),
            size=body_size,
            left=left,
            y_start=y,
            pitch=body_pitch,
            layout=layout,
            channel=channel,
            cap_right=cap_right,
            min_width=min_width,
        )
        feat = feature_by_key.get(group.key, f"credit-{group.key}")
        for ly, text in wrapped:
            paragraph_lines.append(InfoTextLine(feature=feat, y=ly, text=text))

    for feature, prose in (
        ("regularization-credit-line", POSTER_REGULARIZATION_LINE),
        ("provenance-line", _provenance_sentence(bundle)),
    ):
        if not first_para:
            y += para_gap
        first_para = False
        wrapped, y = _wrap_diagonal_balanced(
            prose.split(),
            size=body_size,
            left=left,
            y_start=y,
            pitch=body_pitch,
            layout=layout,
            channel=channel,
            cap_right=cap_right,
            min_width=min_width,
        )
        for ly, text in wrapped:
            paragraph_lines.append(InfoTextLine(feature=feature, y=ly, text=text))

    stamp_text = f"{_format_human_date(bundle.data_date)} \u00b7 {bundle.data_revision}"
    fixed_paragraphs: tuple[tuple[tuple[str, str], ...], ...] = (
        (("credit", POSTER_DIAGRAM_CREDIT), ("release-stamp", stamp_text)),
        (
            ("citations", POSTER_PROJECT_NAME),
            ("repository", POSTER_REPOSITORY),
            ("website", POSTER_WEBSITE),
        ),
    )
    for fixed in fixed_paragraphs:
        if not first_para:
            y += para_gap
        first_para = False
        for feat, text in fixed:
            paragraph_lines.append(InfoTextLine(feature=feat, y=y, text=text))
            y += body_pitch

    return InfoBlockPlan(
        title_y=title_y,
        explainer_y=explainer_y,
        legend_top_y=legend_top_y,
        right_col_x=right_col_x,
        legend_right=legend_right,
        legend_rows=legend_rows,
        visual_rows=visual_rows,
        status_rows=status_rows,
        paragraph_lines=tuple(paragraph_lines),
        bottom_y=y,
    )


def _svg_information_block(
    bundle: PoseBundle,
    layout: PosterLayout,
    *,
    row_sizing: bool = True,
) -> str:
    """Render the upper-left title, explainer, swapped legend, credits, and stamp in SVG."""
    s = layout.info_scale
    left = layout.info_left
    title_size = POSTER_TITLE_SIZE * s
    problem_size = POSTER_PROBLEM_SIZE * s
    body_size = POSTER_BODY_SIZE * s
    body_pitch = POSTER_BODY_LINE_PITCH * s
    problem_pitch = POSTER_PROBLEM_LINE_PITCH * s
    plan = build_info_block_plan(bundle, layout, row_sizing=row_sizing)

    chunks: list[str] = [f'<g data-feature="poster-information" data-scale="{_fmt(s, 4)}">']

    # Monumental title matching known-best-1-324.
    chunks.append(
        f'<text data-feature="poster-title" x="{_fmt(left)}" y="{_fmt(plan.title_y)}" '
        f'font-family="{SVG_FONT_STACK}" font-size="{_fmt(title_size)}" '
        f'font-weight="700" letter-spacing="{_fmt(POSTER_TITLE_TRACKING * s)}" '
        f'fill="{INK_HEX}">{xml_escape(POSTER_TITLE)}</text>'
    )

    # Two-line problem explainer with italic s and n.
    y = plan.explainer_y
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

    # Swapped two-column 8-item legend: colors/angles/contacts/deg/recent on left,
    # O/=/approx/R status badges on right, plus row-reference key below when enabled.
    legend_top_y = plan.legend_top_y
    badge_size = body_size * 0.96
    swatch_size = body_size
    mark_gap = POSTER_LEGEND_SWATCH_GAP * s
    angles, shades = _legend_palette_swatches()

    chunks.append('<g data-feature="evidence-legend">')
    for idx, (kind, label_text) in enumerate(plan.visual_rows):
        row_y = legend_top_y + idx * body_pitch
        if kind in {"angles", "shades"}:
            swatch_list = angles if kind == "angles" else shades
            swatch_top = row_y - swatch_size * 0.78
            cursor = left
            label_ratio = 0.50 if kind == "angles" else 0.56
            for fill, swatch_label in swatch_list:
                chunks.append(
                    f'<rect data-feature="legend-swatch" x="{_fmt(cursor)}" '
                    f'y="{_fmt(swatch_top)}" width="{_fmt(swatch_size)}" '
                    f'height="{_fmt(swatch_size)}" fill="{fill}" '
                    f'stroke="{BORDER_HEX}" stroke-width="{_fmt(1.6 * s)}"/>'
                )
                if swatch_label:
                    text_fill = _swatch_text_hex(fill, swatch_label)
                    chunks.append(
                        f'<text x="{_fmt(cursor + swatch_size / 2.0)}" '
                        f'y="{_fmt(swatch_top + swatch_size * 0.70)}" text-anchor="middle" '
                        f'font-family="{SVG_FONT_STACK}" '
                        f'font-size="{_fmt(body_size * label_ratio)}" '
                        f'font-weight="700" fill="{text_fill}">'
                        f"{xml_escape(swatch_label)}</text>"
                    )
                cursor += swatch_size
            chunks.append(
                f'<text data-feature="legend-label" x="{_fmt(cursor + mark_gap)}" '
                f'y="{_fmt(row_y)}" font-family="{SVG_FONT_STACK}" '
                f'font-size="{_fmt(body_size)}" font-weight="700" fill="{INK_HEX}">'
                f"{xml_escape(label_text)}</text>"
            )
        elif kind == "recent":
            chunks.append(
                f'<text data-feature="legend-label" x="{_fmt(left)}" y="{_fmt(row_y)}" '
                f'font-family="{SVG_FONT_STACK}" font-size="{_fmt(body_size)}" '
                f'font-weight="700" fill="{INK_HEX}">'
                f'<tspan fill="{ACCENT_HEX}">recent result</tspan>'
                f"{xml_escape(label_text)}</text>"
            )
        else:
            chunks.append(
                f'<text data-feature="legend-label" x="{_fmt(left)}" y="{_fmt(row_y)}" '
                f'font-family="{SVG_FONT_STACK}" font-size="{_fmt(body_size)}" '
                f'font-weight="700" fill="{INK_HEX}">{xml_escape(label_text)}</text>'
            )

    for idx, (glyph, solid, label_text) in enumerate(plan.status_rows):
        row_y = legend_top_y + idx * body_pitch
        chunks.append(
            _svg_badge_markup(
                glyph,
                x=plan.right_col_x,
                top=row_y - badge_size * 0.82,
                size=badge_size,
                solid=solid,
            )
        )
        label_x = _fmt(plan.right_col_x + badge_size + mark_gap)
        chunks.append(
            f'<text data-feature="legend-label" x="{label_x}" '
            f'y="{_fmt(row_y)}" font-family="{SVG_FONT_STACK}" font-size="{_fmt(body_size)}" '
            f'font-weight="700" fill="{INK_HEX}">{xml_escape(label_text)}</text>'
        )

    if row_sizing:
        ref_row_y = legend_top_y + len(plan.visual_rows) * body_pitch
        ref_top = ref_row_y - badge_size * 0.82
        ref_inner = badge_size * 0.72
        ref_stroke = _fmt(1.6 * s)
        chunks.append(
            f'<g data-feature="row-reference-legend">'
            f'<rect x="{_fmt(left)}" y="{_fmt(ref_top)}" width="{_fmt(badge_size)}" '
            f'height="{_fmt(badge_size)}" fill="none" stroke="{REFERENCE_FRAME_HEX}" '
            f'stroke-width="{ref_stroke}"/>'
            f'<rect x="{_fmt(left)}" y="{_fmt(ref_top + badge_size - ref_inner)}" '
            f'width="{_fmt(ref_inner)}" height="{_fmt(ref_inner)}" fill="{BACKGROUND_HEX}" '
            f'stroke="{BORDER_HEX}" stroke-width="{ref_stroke}"/>'
        )
        body_kern = _fmt(body_size * SUMMARY_ITALIC_KERN)
        ref_spans: list[str] = []
        prev_italic = False
        for text, italic in POSTER_ROW_REFERENCE_LEGEND_RUNS:
            attrs = []
            if italic:
                attrs.append('font-style="italic"')
                attrs.append(f'font-family="{SVG_ITALIC_FONT_STACK}"')
            elif prev_italic:
                attrs.append(f'dx="{body_kern}"')
            attr_text = f" {' '.join(attrs)}" if attrs else ""
            ref_spans.append(f"<tspan{attr_text}>{xml_escape(text)}</tspan>")
            prev_italic = italic
        chunks.append(
            f'<text data-feature="legend-label" x="{_fmt(left + badge_size + mark_gap)}" '
            f'y="{_fmt(ref_row_y)}" font-family="{SVG_FONT_STACK}" '
            f'font-size="{_fmt(body_size)}" font-weight="700" fill="{INK_HEX}">'
            f"{''.join(ref_spans)}</text></g>"
        )
    chunks.append("</g>")

    # Diagonal-contour categorized credits, editorial notes, and colophon.
    chunks.extend(
        f'<text data-feature="{line.feature}" x="{_fmt(left)}" y="{_fmt(line.y)}" '
        f'font-family="{SVG_FONT_STACK}" font-size="{_fmt(body_size)}" '
        f'font-weight="700" fill="{INK_HEX}">{xml_escape(line.text)}</text>'
        for line in plan.paragraph_lines
    )

    chunks.append("</g>")
    return "".join(chunks)


def render_grouped_svg(
    bundle: PoseBundle,
    layout: PosterLayout,
    output_path: Path,
    *,
    decimals: int = DEFAULT_SVG_DECIMALS,
    row_sizing: bool = True,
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
    sizing_mode = "row" if row_sizing else "fixed"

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
        row_scale_attr = f"{_fmt(layout.row_scale_start, 3)}:{_fmt(layout.row_scale_end, 3)}"
        emit(
            f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'width="{layout.width_units}" height="{layout.height_units}" '
            f'viewBox="0 0 {layout.width_units} {layout.height_units}" '
            f'data-date="{xml_escape(bundle.data_date)}" '
            f'data-revision="{xml_escape(bundle.data_revision)}" '
            f'data-max-n="{bundle.max_n}" '
            f'data-bundle-sha256="{bundle.bundle_sha256}" '
            f'data-packing-sizing="{sizing_mode}" '
            f'data-row-scale="{row_scale_attr}" '
            f'role="img" aria-labelledby="figure-title figure-description">'
        )
        emit(f'<title id="figure-title">{xml_escape(layout.title)}</title>')
        sizing_desc = (
            "In row k, each packing is scaled to the k-by-k reference square and anchored "
            "bottom-left, leaving a gray outer reference frame wherever s(n) < k."
            if row_sizing
            else "Each packing is scaled independently to fill its tile slot."
        )
        row_summary = (
            f"{layout.physical_rows} visual rows covering k = 1..{layout.rows}, "
            f"up to {layout.columns} columns"
            if layout.physical_rows != layout.rows
            else f"{layout.rows} row by {layout.columns} column"
        )
        emit(
            '<desc id="figure-description">'
            f"Right-aligned triangular poster of the best known unit-square packings "
            f"for n = 1 through {bundle.max_n} ({row_summary}, "
            f"{bundle.total_squares:,} unit squares). {xml_escape(sizing_desc)}"
            "</desc>"
        )
        metadata_items: list[tuple[str, str]] = [
            ("bundle-sha256", bundle.bundle_sha256),
            ("columns", str(layout.columns)),
            ("data-date", bundle.data_date),
            ("data-revision", bundle.data_revision),
            ("encoding", "color-grouped-paths"),
            ("generated-by", GENERATOR),
            ("grid-cases", str(bundle.grid_cases)),
            ("height-inches", f"{layout.height_in:.2f}"),
            ("height-points", f"{layout.height_pt:.2f}"),
            ("height-units", str(layout.height_units)),
            ("max-n", str(bundle.max_n)),
            ("non-grid-cases", str(bundle.non_grid_cases)),
            ("packing-alignment", "bottom-left" if row_sizing else "fill"),
            ("packing-sizing", sizing_mode),
            ("physical-rows", str(layout.physical_rows)),
        ]
        if row_sizing:
            metadata_items.append(("reference-frame-color", REFERENCE_FRAME_HEX))
        metadata_items.extend(
            (
                ("row-scale-end", _fmt(layout.row_scale_end, 4)),
                ("row-scale-start", _fmt(layout.row_scale_start, 4)),
                ("rows", str(layout.rows)),
                ("square-count", str(bundle.total_squares)),
                ("widest-row", str(layout.widest_row)),
                ("width-inches", f"{layout.width_in:.2f}"),
                ("width-points", f"{layout.width_pt:.2f}"),
                ("width-units", str(layout.width_units)),
            )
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
        emit(_svg_information_block(bundle, layout, row_sizing=row_sizing))
        emit('<g data-feature="packing-tiles">')

        px_local = _fmt(SUMMARY_PACKING_INSET_X, decimals)
        py_local = _fmt(SUMMARY_PACKING_INSET_Y, decimals)
        stroke_box = _fmt(SUMMARY_CONTAINER_STROKE, decimals)

        for case, tile in zip(bundle.cases, layout.tiles, strict=True):
            slot_size_svg = round(tile.packing_size, decimals)
            size_local = _fmt(slot_size_svg, decimals)
            geom = tile_packing_geometry(
                case,
                packing_size=tile.packing_size,
                row_sizing=row_sizing,
            )
            draw_size_svg = min(slot_size_svg, round(geom.drawing_size, decimals))
            draw_y_svg = SUMMARY_PACKING_INSET_Y + slot_size_svg - draw_size_svg
            draw_y_local = _fmt(draw_y_svg, decimals)
            draw_size_local = _fmt(draw_size_svg, decimals)
            stroke_sq = _fmt(
                square_stroke_width(geom.reference_side, packing_size=tile.packing_size),
                4,
            )
            packing_bottom_svg = SUMMARY_PACKING_INSET_Y + slot_size_svg
            label_y_val = packing_bottom_svg + SUMMARY_LABEL_OFFSET
            bound_y_val = packing_bottom_svg + SUMMARY_BOUND_OFFSET
            lower_y_val = packing_bottom_svg + SUMMARY_LOWER_OFFSET
            label_y = _fmt(label_y_val, decimals)
            bound_y = _fmt(bound_y_val, decimals)
            lower_y = _fmt(lower_y_val, decimals)
            badge_top = label_y_val - SUMMARY_LABEL_SIZE * SUMMARY_LABEL_CAP_RATIO
            badge_right = SUMMARY_PACKING_INSET_X + slot_size_svg
            right_local = _fmt(badge_right, decimals)
            side_caption = _side_display_for_tile(case, tile.packing_size)
            emit(
                f'<g data-feature="packing-card" data-n="{case.n}" data-row="{tile.row}" '
                f'data-physical-row="{tile.physical_row}" '
                f'data-segment="{tile.segment}" '
                f'transform="translate({_fmt(tile.card_x, decimals)},'
                f'{_fmt(tile.card_y, decimals)})">'
            )
            emit(
                f'<rect x="{px_local}" y="{draw_y_local}" width="{draw_size_local}" '
                f'height="{draw_size_local}" fill="{BACKGROUND_HEX}"/>'
            )
            if geom.show_reference:
                emit(
                    f'<rect data-feature="row-reference-frame" x="{px_local}" y="{py_local}" '
                    f'width="{size_local}" height="{size_local}" fill="none" '
                    f'stroke="{REFERENCE_FRAME_HEX}" stroke-width="{stroke_box}"/>'
                )

            if case.grid:
                emit(
                    f'<g data-feature="square-fills" '
                    f'transform="translate({px_local},{draw_y_local})">'
                )
                rects_by_shade = canonical_grid_shade_rects(case.n, case.k, draw_size_svg)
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
                    case.n, case.k, draw_size_svg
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
                    packing_size=draw_size_svg,
                    decimals=decimals,
                )
                emit(
                    f'<g data-feature="square-fills" '
                    f'transform="translate({px_local},{draw_y_local})" '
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
                f'<rect data-feature="container-outline" x="{px_local}" y="{draw_y_local}" '
                f'width="{draw_size_local}" height="{draw_size_local}" fill="none" '
                f'stroke="{BORDER_HEX}" stroke-width="{stroke_box}"/>'
            )
            emit(
                f'<text data-feature="packing-label" x="{px_local}" y="{label_y}" '
                f'font-family="{SVG_FONT_STACK}" font-size="{_fmt(SUMMARY_LABEL_SIZE, 1)}" '
                f'font-weight="700" letter-spacing="-0.5" fill="{LABEL_MUTED_HEX}">'
                f"{case.n}</text>"
            )
            badge_x = badge_right - SUMMARY_BADGE_SIZE
            for glyph, solid in reversed(case.badges):
                emit(
                    _svg_badge_markup(
                        glyph,
                        x=badge_x,
                        top=badge_top,
                        size=SUMMARY_BADGE_SIZE,
                        solid=solid,
                        decimals=decimals,
                    )
                )
                badge_x -= SUMMARY_BADGE_SIZE + SUMMARY_BADGE_GAP
            emit(
                _svg_function_text(
                    "side-bound",
                    side_caption,
                    x=px_local,
                    y=bound_y,
                    font_size=SUMMARY_SMALL_SIZE,
                    accent=case.recent_upper,
                )
            )
            if case.degree is not None and case.degree >= 2:
                emit(
                    f'<text data-feature="algebraic-degree" x="{right_local}" y="{bound_y}" '
                    f'text-anchor="end" font-family="{SVG_FONT_STACK}" '
                    f'font-size="{_fmt(SUMMARY_SMALL_SIZE, 1)}" font-weight="700" '
                    f'fill="{INK_HEX}">deg {case.degree}</text>'
                )
            if case.lower_display is not None:
                emit(
                    _svg_function_text(
                        "lower-bound",
                        case.lower_display,
                        x=px_local,
                        y=lower_y,
                        font_size=SUMMARY_SMALL_SIZE,
                        accent=case.recent_lower,
                    )
                )
            emit("</g>")

        emit("</g>")

        if layout.grid_markers:
            emit('<g data-feature="grid-transitions">')
            for marker in layout.grid_markers:
                emit(
                    f'<g data-feature="grid-transition" data-row="{marker.row - 1}" '
                    f'data-physical-row="{marker.physical_row}" '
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


def _cairo_show_tracked_text(
    ctx: Any, text: str, *, x: float, y: float, tracking: float
) -> None:
    """Render text with explicit positive letter-spacing matching SVG `letter-spacing`."""
    cursor = x
    for char in text:
        ctx.move_to(cursor, y)
        ctx.show_text(char)
        cursor += ctx.text_extents(char)[4] + tracking


def _cairo_show_function_text(
    ctx: Any,
    cairo: Any,
    display: str,
    *,
    x: float,
    y: float,
    size: float,
    accent: bool,
    use_retained_font: bool,
) -> None:
    """Render `s(n) ...` with italic `s`, house kerning, and optional crimson value accent."""
    func, mid, value = _split_function_display(display)
    cursor = x
    if func:
        _select_cairo_font(
            ctx, cairo, size=size, italic=True, use_retained_font=use_retained_font
        )
        ctx.set_source_rgb(*_INK_RGB)
        ctx.move_to(cursor, y)
        ctx.show_text(func)
        cursor += ctx.text_extents(func)[4] + size * SUMMARY_ITALIC_KERN
        _select_cairo_font(
            ctx, cairo, size=size, italic=False, use_retained_font=use_retained_font
        )
        if accent and value:
            ctx.set_source_rgb(*_INK_RGB)
            ctx.move_to(cursor, y)
            ctx.show_text(mid)
            cursor += ctx.text_extents(mid)[4]
            ctx.set_source_rgb(*_ACCENT_RGB)
            ctx.move_to(cursor, y)
            ctx.show_text(value)
        else:
            ctx.set_source_rgb(*_INK_RGB)
            ctx.move_to(cursor, y)
            ctx.show_text(mid + value)
    else:
        _select_cairo_font(
            ctx, cairo, size=size, italic=False, use_retained_font=use_retained_font
        )
        ctx.set_source_rgb(*_INK_RGB)
        ctx.move_to(cursor, y)
        ctx.show_text(display)


def _cairo_draw_information_block(
    ctx: Any,
    cairo: Any,
    bundle: PoseBundle,
    layout: PosterLayout,
    *,
    use_retained_font: bool,
    row_sizing: bool = True,
) -> None:
    s = layout.info_scale
    left = layout.info_left
    title_size = POSTER_TITLE_SIZE * s
    problem_size = POSTER_PROBLEM_SIZE * s
    body_size = POSTER_BODY_SIZE * s
    body_pitch = POSTER_BODY_LINE_PITCH * s
    problem_pitch = POSTER_PROBLEM_LINE_PITCH * s
    plan = build_info_block_plan(bundle, layout, row_sizing=row_sizing)

    # Monumental tracked title matching known-best-1-324.
    _select_cairo_font(ctx, cairo, size=title_size, use_retained_font=use_retained_font)
    ctx.set_source_rgb(*_INK_RGB)
    _cairo_show_tracked_text(
        ctx, POSTER_TITLE, x=left, y=plan.title_y, tracking=POSTER_TITLE_TRACKING * s
    )

    # Problem explainer with italic s and n.
    y = plan.explainer_y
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

    # Swapped two-column 8-item legend: visual/notation on left, status badges on right.
    legend_top_y = plan.legend_top_y
    badge_size = body_size * 0.96
    swatch_size = body_size
    mark_gap = POSTER_LEGEND_SWATCH_GAP * s
    angles, shades = _legend_palette_swatches()

    ctx.set_line_join(cairo.LINE_JOIN_MITER)
    for idx, (kind, label_text) in enumerate(plan.visual_rows):
        row_y = legend_top_y + idx * body_pitch
        if kind in {"angles", "shades"}:
            swatch_list = angles if kind == "angles" else shades
            swatch_top = row_y - swatch_size * 0.78
            cursor = left
            label_ratio = 0.50 if kind == "angles" else 0.56
            for fill_hex, swatch_label in swatch_list:
                ctx.set_source_rgb(*_hex_to_rgb(fill_hex))
                ctx.rectangle(cursor, swatch_top, swatch_size, swatch_size)
                ctx.fill_preserve()
                ctx.set_source_rgb(*_BORDER_RGB)
                ctx.set_line_width(1.6 * s)
                ctx.stroke()
                if swatch_label:
                    _select_cairo_font(
                        ctx,
                        cairo,
                        size=body_size * label_ratio,
                        use_retained_font=use_retained_font,
                    )
                    xb, yb, tw, th, _xa, _ya = ctx.text_extents(swatch_label)
                    ctx.set_source_rgb(*_hex_to_rgb(_swatch_text_hex(fill_hex, swatch_label)))
                    ctx.move_to(
                        cursor + (swatch_size - tw) / 2.0 - xb,
                        swatch_top + (swatch_size - th) / 2.0 - yb,
                    )
                    ctx.show_text(swatch_label)
                cursor += swatch_size
            _select_cairo_font(ctx, cairo, size=body_size, use_retained_font=use_retained_font)
            ctx.set_source_rgb(*_INK_RGB)
            ctx.move_to(cursor + mark_gap, row_y)
            ctx.show_text(label_text)
        elif kind == "recent":
            _select_cairo_font(ctx, cairo, size=body_size, use_retained_font=use_retained_font)
            ctx.set_source_rgb(*_ACCENT_RGB)
            ctx.move_to(left, row_y)
            ctx.show_text("recent result")
            recent_advance = ctx.text_extents("recent result")[4]
            ctx.set_source_rgb(*_INK_RGB)
            ctx.move_to(left + recent_advance, row_y)
            ctx.show_text(label_text)
        else:
            _select_cairo_font(ctx, cairo, size=body_size, use_retained_font=use_retained_font)
            ctx.set_source_rgb(*_INK_RGB)
            ctx.move_to(left, row_y)
            ctx.show_text(label_text)

    for idx, (glyph, solid, label_text) in enumerate(plan.status_rows):
        row_y = legend_top_y + idx * body_pitch
        _cairo_draw_badge(
            ctx,
            cairo,
            glyph,
            x=plan.right_col_x,
            top=row_y - badge_size * 0.82,
            size=badge_size,
            solid=solid,
            use_retained_font=use_retained_font,
        )
        _select_cairo_font(ctx, cairo, size=body_size, use_retained_font=use_retained_font)
        ctx.set_source_rgb(*_INK_RGB)
        ctx.move_to(plan.right_col_x + badge_size + mark_gap, row_y)
        ctx.show_text(label_text)

    if row_sizing:
        ref_row_y = legend_top_y + len(plan.visual_rows) * body_pitch
        ref_top = ref_row_y - badge_size * 0.82
        ref_inner = badge_size * 0.72
        ctx.set_line_width(1.6 * s)
        ctx.set_line_join(cairo.LINE_JOIN_MITER)
        ctx.set_source_rgb(*_REFERENCE_FRAME_RGB)
        ctx.rectangle(left, ref_top, badge_size, badge_size)
        ctx.stroke()
        ctx.set_source_rgb(*_BACKGROUND_RGB)
        ctx.rectangle(left, ref_top + badge_size - ref_inner, ref_inner, ref_inner)
        ctx.fill_preserve()
        ctx.set_source_rgb(*_BORDER_RGB)
        ctx.stroke()

        body_kern = body_size * SUMMARY_ITALIC_KERN
        cursor_x = left + badge_size + mark_gap
        prev_italic = False
        ctx.set_source_rgb(*_INK_RGB)
        for text, italic in POSTER_ROW_REFERENCE_LEGEND_RUNS:
            if prev_italic and not italic:
                cursor_x += body_kern
            _select_cairo_font(
                ctx,
                cairo,
                size=body_size,
                italic=italic,
                use_retained_font=use_retained_font,
            )
            ctx.move_to(cursor_x, ref_row_y)
            ctx.show_text(text)
            cursor_x += ctx.text_extents(text)[4]
            prev_italic = italic

    # Diagonal-contour categorized credits, editorial notes, and colophon.
    _select_cairo_font(ctx, cairo, size=body_size, use_retained_font=use_retained_font)
    ctx.set_source_rgb(*_INK_RGB)
    for line in plan.paragraph_lines:
        ctx.move_to(left, line.y)
        ctx.show_text(line.text)


def _draw_poster_cairo(
    ctx: Any,
    cairo: Any,
    bundle: PoseBundle,
    layout: PosterLayout,
    *,
    scale_px_per_unit: float,
    is_vector: bool,
    row_sizing: bool = True,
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
        ctx,
        cairo,
        bundle,
        layout,
        use_retained_font=use_retained_font,
        row_sizing=row_sizing,
    )

    container_stroke = (
        SUMMARY_CONTAINER_STROKE
        if is_vector
        else max(SUMMARY_CONTAINER_STROKE, 0.75 / scale_px_per_unit)
    )
    draw_card_n_label = is_vector or (SUMMARY_LABEL_SIZE * scale_px_per_unit >= 3.0)
    draw_card_bound = is_vector or (SUMMARY_SMALL_SIZE * scale_px_per_unit >= 3.0)
    draw_markers = is_vector or (POSTER_GRID_MARKER_SIZE * scale_px_per_unit >= 3.0)
    angle_scale = QUARTER_TURN / ANGLE_STEPS
    badge_cap_offset = SUMMARY_LABEL_SIZE * SUMMARY_LABEL_CAP_RATIO

    # Stream tiles one by one with color-batched fills and single-pass strokes.
    for case, tile in zip(bundle.cases, layout.tiles, strict=True):
        px = tile.packing_x
        py = tile.packing_y
        slot_size = tile.packing_size
        geom = tile_packing_geometry(case, packing_size=slot_size, row_sizing=row_sizing)
        drawing_size = geom.drawing_size
        draw_x = px
        draw_y = py + geom.offset_y
        unit = drawing_size / case.side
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

        # Tile white container background inside the actual packing container.
        ctx.set_source_rgb(*_BACKGROUND_RGB)
        ctx.rectangle(draw_x, draw_y, drawing_size, drawing_size)
        ctx.fill()

        # Outer gray k x k row-reference frame at the exact same line width as container_stroke.
        if geom.show_reference:
            ctx.set_source_rgb(*_REFERENCE_FRAME_RGB)
            ctx.set_line_width(container_stroke)
            ctx.set_line_join(cairo.LINE_JOIN_MITER)
            ctx.rectangle(px, py, slot_size, slot_size)
            ctx.stroke()

        sq_stroke = square_stroke_width(geom.reference_side, packing_size=slot_size)

        if case.grid:
            rects_by_shade = canonical_grid_shade_rects(case.n, case.k, drawing_size)
            for shade_idx in sorted(rects_by_shade):
                ctx.set_source_rgb(*bundle.grid_shades_rgb[shade_idx])
                for rx, ry, rw, rh in rects_by_shade[shade_idx]:
                    ctx.rectangle(draw_x + rx, draw_y + ry, rw, rh)
                ctx.fill()

            if draw_square_stroke and stroke_alpha > 0.02:
                horizontals, verticals = canonical_grid_stroke_segments(
                    case.n, case.k, drawing_size
                )
                if horizontals or verticals:
                    if stroke_alpha >= 0.999:
                        ctx.set_source_rgb(*_BORDER_RGB)
                    else:
                        ctx.set_source_rgba(*_BORDER_RGB, stroke_alpha)
                    ctx.set_line_width(sq_stroke)
                    for y, x0, length in horizontals:
                        ctx.move_to(draw_x + x0, draw_y + y)
                        ctx.line_to(draw_x + x0 + length, draw_y + y)
                    for x, y0, length in verticals:
                        ctx.move_to(draw_x + x, draw_y + y0)
                        ctx.line_to(draw_x + x, draw_y + y0 + length)
                    ctx.stroke()
        else:
            assert case.shard is not None
            shard = bundle.shards[case.shard]
            assert shard is not None
            half = 0.5 * unit
            inv_coord = drawing_size / COORD_MAX

            # Collect geometry per color for one tile only (<= 1024 squares in flight).
            rects_by_color: dict[int, list[tuple[float, float]]] = {}
            polys_by_color: dict[
                int, list[tuple[float, float, float, float, float, float]]
            ] = {}

            for cx_q, cy_q, theta_q, color_idx, sq_flags in shard.iter_case_records(
                case.offset or 0, case.n
            ):
                tx = draw_x + cx_q * inv_coord
                ty = draw_y + drawing_size - cy_q * inv_coord
                if (sq_flags & SQ_FLAG_AXIS_ALIGNED) != 0 or theta_q == 0:
                    rects_by_color.setdefault(color_idx, []).append((tx - half, ty - half))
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
                    polys_by_color.setdefault(color_idx, []).append((x0, y0, ux, uy, vx, vy))

            stroke_this_tile = draw_square_stroke and stroke_alpha > 0.02
            if stroke_this_tile:
                ctx.set_line_width(sq_stroke)
                ctx.set_line_join(cairo.LINE_JOIN_ROUND)

            color_indices = sorted(set(rects_by_color) | set(polys_by_color))
            for color_idx in color_indices:
                rgb = (
                    bundle.palette_rgb[color_idx]
                    if color_idx < len(bundle.palette_rgb)
                    else bundle.grid_shades_rgb[0]
                )
                for rx, ry in rects_by_color.get(color_idx, ()):
                    ctx.rectangle(rx, ry, unit, unit)
                for x0, y0, ux, uy, vx, vy in polys_by_color.get(color_idx, ()):
                    ctx.move_to(x0, y0)
                    ctx.rel_line_to(ux, uy)
                    ctx.rel_line_to(vx, vy)
                    ctx.rel_line_to(-ux, -uy)
                    ctx.close_path()
                ctx.set_source_rgb(*rgb)
                if stroke_this_tile:
                    ctx.fill_preserve()
                    if stroke_alpha >= 0.999:
                        ctx.set_source_rgb(*_BORDER_RGB)
                    else:
                        ctx.set_source_rgba(*_BORDER_RGB, stroke_alpha)
                    ctx.stroke()
                else:
                    ctx.fill()

        # Crisp black container outline (drawn after gray reference frame at identical width).
        ctx.set_source_rgb(*_BORDER_RGB)
        ctx.set_line_width(container_stroke)
        ctx.set_line_join(cairo.LINE_JOIN_MITER)
        ctx.rectangle(draw_x, draw_y, drawing_size, drawing_size)
        ctx.stroke()

        packing_bottom = py + slot_size
        label_y = packing_bottom + SUMMARY_LABEL_OFFSET
        bound_y = packing_bottom + SUMMARY_BOUND_OFFSET
        lower_y = packing_bottom + SUMMARY_LOWER_OFFSET

        if draw_card_n_label:
            _select_cairo_font(
                ctx, cairo, size=SUMMARY_LABEL_SIZE, use_retained_font=use_retained_font
            )
            ctx.set_source_rgb(*_LABEL_MUTED_RGB)
            ctx.move_to(px, label_y)
            ctx.show_text(str(case.n))
            badge_x = px + slot_size - SUMMARY_BADGE_SIZE
            for glyph, solid in reversed(case.badges):
                _cairo_draw_badge(
                    ctx,
                    cairo,
                    glyph,
                    x=badge_x,
                    top=label_y - badge_cap_offset,
                    size=SUMMARY_BADGE_SIZE,
                    solid=solid,
                    use_retained_font=use_retained_font,
                )
                badge_x -= SUMMARY_BADGE_SIZE + SUMMARY_BADGE_GAP

        if draw_card_bound:
            _cairo_show_function_text(
                ctx,
                cairo,
                _side_display_for_tile(case, slot_size),
                x=px,
                y=bound_y,
                size=SUMMARY_SMALL_SIZE,
                accent=case.recent_upper,
                use_retained_font=use_retained_font,
            )
            if case.degree is not None and case.degree >= 2:
                deg_text = f"deg {case.degree}"
                _select_cairo_font(
                    ctx, cairo, size=SUMMARY_SMALL_SIZE, use_retained_font=use_retained_font
                )
                ctx.set_source_rgb(*_INK_RGB)
                deg_advance = ctx.text_extents(deg_text)[4]
                ctx.move_to(px + slot_size - deg_advance, bound_y)
                ctx.show_text(deg_text)
            if case.lower_display is not None:
                _cairo_show_function_text(
                    ctx,
                    cairo,
                    case.lower_display,
                    x=px,
                    y=lower_y,
                    size=SUMMARY_SMALL_SIZE,
                    accent=case.recent_lower,
                    use_retained_font=use_retained_font,
                )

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
        + b"\n%"
        + PDF_DATA_REVISION_KEY
        + b": "
        + bundle.data_revision.encode("ascii")
        + b"\n"
    )


def render_pdf(
    bundle: PoseBundle,
    layout: PosterLayout,
    output_path: Path,
    *,
    row_sizing: bool = True,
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
                row_sizing=row_sizing,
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
    row_sizing: bool = True,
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
            row_sizing=row_sizing,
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
    png_info.add_text(PNG_DATA_REVISION_KEY, bundle.data_revision)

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
    data_revision: str | None = None,
    formats: Sequence[str] = DEFAULT_FORMATS,
    png_width: int = DEFAULT_PNG_WIDTH,
    receipt_path: Path | None = None,
    svg_decimals: int = DEFAULT_SVG_DECIMALS,
    frontier_dir: Path | None = None,
    row_sizing: bool = True,
    row_scale_start: float = DEFAULT_ROW_SCALE_START,
    row_scale_end: float = DEFAULT_ROW_SCALE_END,
) -> dict[str, Any]:
    """Render requested poster formats from `bundle_dir` into `output_dir` and write receipt."""
    selected = tuple(dict.fromkeys(fmt.lower() for fmt in formats))
    unknown = sorted(set(selected) - VALID_FORMATS)
    if unknown:
        raise ValueError(f"unsupported poster format(s): {', '.join(unknown)}")

    bundle = load_pose_bundle(
        bundle_dir,
        max_n=max_n,
        data_date=data_date,
        data_revision=data_revision,
        frontier_dir=frontier_dir,
    )
    layout = compute_poster_layout(
        bundle.max_n,
        grid_flags=[case.grid for case in bundle.cases],
        row_scale_start=row_scale_start,
        row_scale_end=row_scale_end,
    )
    output_dir.mkdir(parents=True, exist_ok=True)

    outputs: dict[str, Any] = {}
    pdf_file_name = poster_pdf_name(
        bundle.max_n,
        data_date=bundle.data_date,
        revision=bundle.data_revision,
    )
    if "pdf" in selected:
        pdf_stats = render_pdf(
            bundle, layout, output_dir / pdf_file_name, row_sizing=row_sizing
        )
        outputs["pdf"] = {
            "file": pdf_stats.path.name,
            "bytes": pdf_stats.bytes,
            "sha256": pdf_stats.sha256,
            "width_pt": pdf_stats.width_pt,
            "height_pt": pdf_stats.height_pt,
        }
    if "svg" in selected:
        svg_stats = render_grouped_svg(
            bundle,
            layout,
            output_dir / f"{layout.stem}.svg",
            decimals=svg_decimals,
            row_sizing=row_sizing,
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
            bundle,
            layout,
            output_dir / f"{layout.stem}.png",
            width_px=png_width,
            row_sizing=row_sizing,
        )
        outputs["png"] = {
            "file": png_stats.path.name,
            "bytes": png_stats.bytes,
            "sha256": png_stats.sha256,
            "width_px": png_stats.width_px,
            "height_px": png_stats.height_px,
            "colors": png_stats.colors,
        }

    reference_frame_cases = sum(
        1
        for case, tile in zip(bundle.cases, layout.tiles, strict=True)
        if tile_packing_geometry(
            case, packing_size=tile.packing_size, row_sizing=row_sizing
        ).show_reference
    )
    receipt: dict[str, Any] = {
        "contract": RECEIPT_CONTRACT,
        "generator": GENERATOR,
        "stem": layout.stem,
        "max_n": bundle.max_n,
        "rows": layout.rows,
        "physical_rows": layout.physical_rows,
        "columns": layout.columns,
        "total_squares": bundle.total_squares,
        "grid_cases": bundle.grid_cases,
        "non_grid_cases": bundle.non_grid_cases,
        "packing_sizing": "row" if row_sizing else "fixed",
        "packing_alignment": "bottom-left" if row_sizing else "fill",
        "reference_frame_cases": reference_frame_cases,
        "reference_frame_color": REFERENCE_FRAME_HEX if row_sizing else None,
        "row_scale_start": layout.row_scale_start,
        "row_scale_end": layout.row_scale_end,
        "widest_row": layout.widest_row,
        "max_row_width": round(layout.max_row_width, 4),
        "proved_optimal_cases": bundle.proved_optimal_cases,
        "exact_value_cases": bundle.exact_value_cases,
        "only_numerical_cases": bundle.only_numerical_cases,
        "known_rigid_cases": bundle.known_rigid_cases,
        "recent_result_cases": bundle.recent_result_cases,
        "data_date": bundle.data_date,
        "data_revision": bundle.data_revision,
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
    data_revision: str | None = None,
    formats: Sequence[str] = DEFAULT_FORMATS,
    png_width: int = DEFAULT_PNG_WIDTH,
    receipt_path: Path | None = None,
    frontier_dir: Path | None = None,
    row_sizing: bool = True,
    row_scale_start: float = DEFAULT_ROW_SCALE_START,
    row_scale_end: float = DEFAULT_ROW_SCALE_END,
) -> list[str]:
    """Verify existing poster outputs and `poster-receipt.json` against `bundle_dir`."""
    problems: list[str] = []
    expected_sizing = "row" if row_sizing else "fixed"
    bundle = load_pose_bundle(
        bundle_dir,
        max_n=max_n,
        data_date=data_date,
        data_revision=data_revision,
        frontier_dir=frontier_dir,
    )
    layout = compute_poster_layout(
        bundle.max_n,
        grid_flags=[case.grid for case in bundle.cases],
        row_scale_start=row_scale_start,
        row_scale_end=row_scale_end,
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
    if receipt.get("data_revision") != bundle.data_revision:
        problems.append(
            f"receipt data_revision mismatch: expected {bundle.data_revision!r}, "
            f"got {receipt.get('data_revision')!r}"
        )
    if receipt.get("bundle_sha256") != bundle.bundle_sha256:
        problems.append("receipt bundle_sha256 does not match current pose bundle")
    if receipt.get("packing_sizing") != expected_sizing:
        problems.append(
            f"receipt packing_sizing mismatch: expected {expected_sizing!r}, "
            f"got {receipt.get('packing_sizing')!r}"
        )
    if receipt.get("row_scale_start") != layout.row_scale_start:
        problems.append(
            f"receipt row_scale_start mismatch: expected {layout.row_scale_start!r}, "
            f"got {receipt.get('row_scale_start')!r}"
        )
    if receipt.get("row_scale_end") != layout.row_scale_end:
        problems.append(
            f"receipt row_scale_end mismatch: expected {layout.row_scale_end!r}, "
            f"got {receipt.get('row_scale_end')!r}"
        )
    if receipt.get("physical_rows") != layout.physical_rows:
        problems.append(
            f"receipt physical_rows mismatch: expected {layout.physical_rows!r}, "
            f"got {receipt.get('physical_rows')!r}"
        )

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
            expected_pdf_name = poster_pdf_name(
                bundle.max_n,
                data_date=bundle.data_date,
                revision=bundle.data_revision,
            )
            if file_name != expected_pdf_name:
                problems.append(
                    f"receipt pdf file mismatch: expected {expected_pdf_name!r}, "
                    f"got {file_name!r}"
                )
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
                    if root_attrib.get("data-revision") != bundle.data_revision:
                        problems.append(f"{file_name}: data-revision mismatch")
                    if root_attrib.get("data-packing-sizing") != expected_sizing:
                        problems.append(f"{file_name}: data-packing-sizing mismatch")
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
        "--revision",
        type=str,
        default=None,
        help=(
            "short hex git data revision (6-40 hex chars, printed as 6 chars next to date; "
            "defaults to bundle metadata or sqpack.release.DATA_REVISION)"
        ),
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
        "--frontier-dir",
        type=Path,
        default=None,
        help="optional staged frontier-325-1024 directory for exactness and lower bounds",
    )
    command.add_argument(
        "--receipt",
        type=Path,
        default=None,
        help="optional explicit JSON receipt path (default <output-dir>/poster-receipt.json)",
    )
    command.add_argument(
        "--fixed-sizing",
        action="store_true",
        help=(
            "scale each packing independently to fill its slot "
            "(omit k x k gray reference frame)"
        ),
    )
    command.add_argument(
        "--row-scale-start",
        type=float,
        default=DEFAULT_ROW_SCALE_START,
        help=(
            f"square & gap scaling factor for row 1 (default {DEFAULT_ROW_SCALE_START}, "
            "monotonically interpolated via shifted power-law to --row-scale-end)"
        ),
    )
    command.add_argument(
        "--row-scale-end",
        type=float,
        default=DEFAULT_ROW_SCALE_END,
        help=(
            f"square & gap scaling factor for the final row (default {DEFAULT_ROW_SCALE_END}, "
            "monotonically interpolated via shifted power-law from --row-scale-start)"
        ),
    )
    command.add_argument(
        "--uniform-row-scale",
        action="store_true",
        help="keep every row at uniform 1.0x packing scale (overrides --row-scale-start/end)",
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
    row_sizing = not args.fixed_sizing
    row_scale_start = 1.0 if args.uniform_row_scale else args.row_scale_start
    row_scale_end = 1.0 if args.uniform_row_scale else args.row_scale_end
    try:
        formats = parse_formats(args.formats)
        if args.check:
            problems = check_poster(
                args.bundle_dir,
                args.output_dir,
                max_n=args.max_n,
                data_date=args.data_date,
                data_revision=args.revision,
                formats=formats,
                png_width=args.png_width,
                receipt_path=args.receipt,
                frontier_dir=args.frontier_dir,
                row_sizing=row_sizing,
                row_scale_start=row_scale_start,
                row_scale_end=row_scale_end,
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
            data_revision=args.revision,
            formats=formats,
            png_width=args.png_width,
            receipt_path=args.receipt,
            frontier_dir=args.frontier_dir,
            row_sizing=row_sizing,
            row_scale_start=row_scale_start,
            row_scale_end=row_scale_end,
        )
        dims = receipt["dimensions"]
        print(
            f"rendered {receipt['stem']} ({receipt['physical_rows']} visual rows / "
            f"{receipt['rows']}x{receipt['columns']}, "
            f"{dims['width_units']}x{dims['height_units']} units = "
            f"{dims['width_in']:.2f}x{dims['height_in']:.2f} in = "
            f"{dims['width_pt']:.2f}x{dims['height_pt']:.2f} pt, "
            f"date={receipt['data_date']} rev={receipt['data_revision']}):"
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
