#!/usr/bin/env python3
"""Compile the known-best packing corpus into quantized binary pose shards and `meta.json`.

Usage, from `packing/`:

    uv run --frozen --all-extras --group dev \
        python -m devtools.build_atlas_pose_bundle --output DIR [--max-n N] [--workers K]
    uv run --frozen --all-extras --group dev \
        python -m devtools.build_atlas_pose_bundle --output DIR \
        --witness-dir DIR [--regularized-dir DIR] [--max-n 1024] [--workers K]
    uv run --frozen --all-extras --group dev \
        python -m devtools.build_atlas_pose_bundle --output DIR \
        --preview-evand ../attic/evand-square-packing/site/www/data [--max-n 1024]
    uv run --frozen --all-extras --group dev \
        python -m devtools.build_atlas_pose_bundle --output DIR --check

Binary shard format (`poses-<first>-<last>.bin`, little-endian):
  - 16-byte header (`<4sHHII`):
      * `magic`: `b"SQPB"` (4 bytes)
      * `version`: `uint16` = 1
      * `record_bytes`: `uint16` = 8
      * `square_count`: `uint32`
      * `flags`: `uint32` = 0
  - Per-square record (8 bytes, `<HHHBB`):
      * `cx_q`: `uint16` = `round(clamp(cx / side, 0.0, 1.0) * 65535)` (y-up center x)
      * `cy_q`: `uint16` = `round(clamp(cy / side, 0.0, 1.0) * 65535)` (y-up center y)
      * `theta_q`: `uint16` = `round(((theta_rad % (pi/2)) / (pi/2)) * 65536) % 65536`
      * `color_idx`: `uint8` index into `meta.json`'s `palette`
      * `sq_flags`: `uint8` (bit 0 = 1 when axis-aligned, i.e., `theta_q == 0`)

Canonical grid rule (`grid_rule = "row-major-y-up"`):
  A case is marked `grid: true` (emitting zero bytes to the binary shard) only when its
  verified geometry and fill colors match the exact canonical grid rule: side
  `k = ceil(sqrt(n))`, squares `i = 0..n-1` axis-aligned at y-up centers
  `(i % k + 0.5, i // k + 0.5)`, shaded by full-side contact count
  `contacts = 2 + (col == k - 1 or i + 1 < n) + (row == k - 1 or i + k < n)` using
  `grid_shades[4 - contacts]` (hue 0 of the house palette).
"""

from __future__ import annotations

import argparse
import gzip
import html
import json
import math
import re
import struct
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from typing import Any, NamedTuple

from strif import atomic_output_file

from devtools import flip_regularization as flip
from devtools import render_frontier_page as frontier
from devtools.build_bound_citations import load_case
from devtools.build_known_best_atlas import frame_from_witness
from devtools.default_drawings import credit_line, regularized_defaults
from devtools.flip_regularization import IDENTITY, Pose, orient_polygon
from devtools.pictured_source import pictured_source_key
from devtools.regularize_axis_components import ADMITTED_CREDITS
from devtools.render_regularized_atlas import regularized_entries, view_witness
from sqpack.field import NumberField
from sqpack.known_best import KNOWN_BEST_CORPUS
from sqpack.render.color import SquareColor, assign_square_colors, square_fill_palette
from sqpack.render.model import PackingFrame, RenderSpec
from sqpack.render.numbers import scalar_from_decimal, scalar_from_fraction
from sqpack.yamlio import load_yaml

ROOT = Path(__file__).resolve().parent.parent
REPO = ROOT.parent
MANIFEST = ROOT / "atlas" / "known-best" / "manifest.json"
RENDERINGS = ROOT / "atlas" / "known-best" / "rendering"
REGULARIZED_RENDERINGS = ROOT / "atlas" / "known-best" / "regularized" / "rendering"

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

PRIMARY_SHARD_MAX_N = 324
EXTENDED_MAX_N = 1024
EVAND_PREVIEW_MAX_N = EXTENDED_MAX_N
GRID_RULE = "row-major-y-up"
MAX_PALETTE_SIZE = 255
DEFAULT_RENDER_SPEC = RenderSpec()

_SVG_OUTLINE = re.compile(
    r'<rect data-feature="container-outline" x="([\d.]+)" y="([\d.]+)" '
    r'width="([\d.]+)" height="([\d.]+)"'
)
_SVG_SQUARE = re.compile(
    r'<polygon data-feature="square-fill"[^>]*? points="([^"]+)" fill="(#[0-9a-fA-F]{6})"'
)
_HEX_COLOR = re.compile(r"^#[0-9a-f]{6}$")


class SquarePoseFill(NamedTuple):
    """One square in mathematical y-up container coordinates with its hex fill."""

    cx: float
    cy: float
    theta_rad: float
    fill: str


class QuantizedPose(NamedTuple):
    """One 8-byte quantized square record ready for binary shard serialization."""

    cx_q: int
    cy_q: int
    theta_q: int
    color_idx: int
    flags: int


class ShardHeader(NamedTuple):
    """Decoded 16-byte header of a binary pose shard."""

    version: int
    record_bytes: int
    square_count: int
    flags: int


@dataclass(frozen=True, slots=True)
class CaseGeometry:
    """Resolved default (and optional original) geometry and credits for one case `n`."""

    n: int
    side: float
    squares: tuple[SquarePoseFill, ...]
    credit: str
    has_original: bool = False
    orig_side: float | None = None
    orig_squares: tuple[SquarePoseFill, ...] | None = None
    orig_credit: str | None = None
    provisional: bool = False


@dataclass(frozen=True, slots=True)
class BuiltBundle:
    """Deterministic in-memory pose bundle: parsed `meta` plus exact output file bytes."""

    meta: dict[str, Any]
    files: dict[str, bytes]
    grid_cases: int
    non_grid_cases: int
    original_variant_cases: int
    provisional_cases: int


def house_palette_hexes(spec: RenderSpec = DEFAULT_RENDER_SPEC) -> tuple[str, ...]:
    """Return the deterministic house palette flattened in `(hue_index, shade_index)` order."""
    families = square_fill_palette(
        hue_count=spec.hue_count,
        shades_per_hue=spec.shades_per_hue,
        lightness_span=spec.shade_lightness_span,
    )
    return tuple(color.lower() for family in families for color in family)


def canonical_grid_shades(spec: RenderSpec = DEFAULT_RENDER_SPEC) -> tuple[str, ...]:
    """Return hue 0's contact-shade ramp (`4, 3, 2, 1, 0` contacts) as lowercase hex strings."""
    families = square_fill_palette(
        hue_count=spec.hue_count,
        shades_per_hue=spec.shades_per_hue,
        lightness_span=spec.shade_lightness_span,
    )
    return tuple(color.lower() for color in families[0])


def grid_side_for_n(n: int) -> int:
    """Return `k = ceil(sqrt(n))` for positive integer `n`."""
    if n < 1:
        raise ValueError(f"case count n must be positive, got {n}")
    return math.isqrt(n - 1) + 1


def canonical_grid_squares(
    n: int,
    *,
    shades: Sequence[str] | None = None,
) -> list[SquarePoseFill]:
    """Synthesize the canonical row-major y-up grid squares and contact shades for `n`."""
    k = grid_side_for_n(n)
    grid_shades = tuple(s.lower() for s in (shades or canonical_grid_shades()))
    if len(grid_shades) < 5:
        raise ValueError("canonical grid shades require at least 5 contact-shade entries")
    squares: list[SquarePoseFill] = []
    for index in range(n):
        col = index % k
        row = index // k
        contacts = 2 + int(col == k - 1 or index + 1 < n) + int(row == k - 1 or index + k < n)
        squares.append(
            SquarePoseFill(
                cx=col + 0.5,
                cy=row + 0.5,
                theta_rad=0.0,
                fill=grid_shades[4 - contacts],
            )
        )
    return squares


def angular_distance_quarter_turn(left: float, right: float) -> float:
    """Return the shortest angular distance between two angles modulo `pi / 2`."""
    diff = abs((left - right) % QUARTER_TURN)
    return min(diff, QUARTER_TURN - diff)


def _grid_cell_index(
    square: SquarePoseFill,
    *,
    n: int,
    k: int,
    tol: float,
    expected: Sequence[SquarePoseFill],
) -> int | None:
    if not (
        math.isfinite(square.cx)
        and math.isfinite(square.cy)
        and math.isfinite(square.theta_rad)
    ):
        return None
    col = round(square.cx - 0.5)
    row = round(square.cy - 0.5)
    index = row * k + col
    valid = (
        0 <= col < k
        and 0 <= row < k
        and index < n
        and abs(square.cx - (col + 0.5)) <= tol
        and abs(square.cy - (row + 0.5)) <= tol
        and angular_distance_quarter_turn(square.theta_rad, 0.0) <= tol
        and square.fill.lower() == expected[index].fill
    )
    return index if valid else None


def is_canonical_grid(
    n: int,
    side: float,
    squares: Sequence[SquarePoseFill],
    *,
    tol: float = 1e-6,
    side_tol: float = 1e-9,
    shades: Sequence[str] | None = None,
) -> bool:
    """Return True iff geometry and fills match the canonical row-major y-up grid."""
    if n < 1 or len(squares) != n or not math.isfinite(side):
        return False
    k = grid_side_for_n(n)
    if abs(side - k) > side_tol:
        return False
    expected = canonical_grid_squares(n, shades=shades)
    seen: set[int] = set()
    for square in squares:
        index = _grid_cell_index(square, n=n, k=k, tol=tol, expected=expected)
        if index is None or index in seen:
            return False
        seen.add(index)
    return len(seen) == n


def quantize_pose(
    cx: float,
    cy: float,
    theta_rad: float,
    side: float,
    color_idx: int,
) -> QuantizedPose:
    """Quantize one square pose `(cx, cy, theta_rad)` in `[0, side]^2` to 8-byte fields.

    Centers are normalized to `[0, 1]` and quantized over `0..65535` (max error
    `<= side / (2 * 65535)`). Rotations are periodic modulo `pi / 2` and quantized
    over `65536` uniform steps (`% 65536`), so angles near `pi / 2` wrap cleanly to `0`,
    `pi / 4` (45 degrees) is exact at `32768`, and `flags & 1` marks axis-aligned squares.
    """
    if not math.isfinite(side) or side <= 0.0:
        raise ValueError(f"container side must be finite and positive, got {side!r}")
    if not (math.isfinite(cx) and math.isfinite(cy) and math.isfinite(theta_rad)):
        raise ValueError(
            f"pose coordinates must be finite, got ({cx!r}, {cy!r}, {theta_rad!r})"
        )
    if (
        not isinstance(color_idx, int)
        or isinstance(color_idx, bool)
        or not 0 <= color_idx <= 255
    ):
        raise ValueError(f"color_idx must be an integer in 0..255, got {color_idx!r}")

    nx = min(1.0, max(0.0, cx / side))
    ny = min(1.0, max(0.0, cy / side))
    cx_q = round(nx * COORD_MAX)
    cy_q = round(ny * COORD_MAX)
    theta_mod = theta_rad % QUARTER_TURN
    theta_q = round((theta_mod / QUARTER_TURN) * ANGLE_STEPS) % ANGLE_STEPS
    flags = SQ_FLAG_AXIS_ALIGNED if theta_q == 0 else 0
    return QuantizedPose(
        cx_q=cx_q, cy_q=cy_q, theta_q=theta_q, color_idx=color_idx, flags=flags
    )


def dequantize_pose(pose: QuantizedPose, side: float) -> tuple[float, float, float]:
    """Dequantize a `QuantizedPose` back to mathematical y-up `(cx, cy, theta_rad)`."""
    if not math.isfinite(side) or side <= 0.0:
        raise ValueError(f"container side must be finite and positive, got {side!r}")
    if not (0 <= pose.cx_q <= COORD_MAX and 0 <= pose.cy_q <= COORD_MAX):
        raise ValueError(f"quantized centers out of range: ({pose.cx_q}, {pose.cy_q})")
    if not 0 <= pose.theta_q < ANGLE_STEPS:
        raise ValueError(f"quantized theta out of range: {pose.theta_q}")
    cx = (pose.cx_q / COORD_MAX) * side
    cy = (pose.cy_q / COORD_MAX) * side
    theta_rad = (pose.theta_q / ANGLE_STEPS) * QUARTER_TURN
    return cx, cy, theta_rad


def encode_shard(poses: Sequence[QuantizedPose], *, flags: int = 0) -> bytes:
    """Serialize quantized square poses into a little-endian `SQPB` binary shard."""
    if flags < 0 or flags > 0xFFFFFFFF:
        raise ValueError(f"shard flags must fit uint32, got {flags!r}")
    count = len(poses)
    if count > 0xFFFFFFFF:
        raise ValueError(f"square_count exceeds uint32: {count}")
    buf = bytearray(HEADER_BYTES + count * RECORD_BYTES)
    struct.pack_into(
        HEADER_FORMAT, buf, 0, SHARD_MAGIC, BUNDLE_VERSION, RECORD_BYTES, count, flags
    )
    pack_record = struct.Struct(RECORD_FORMAT).pack_into
    offset = HEADER_BYTES
    for pose in poses:
        pack_record(buf, offset, pose.cx_q, pose.cy_q, pose.theta_q, pose.color_idx, pose.flags)
        offset += RECORD_BYTES
    return bytes(buf)


def decode_shard(
    data: bytes | bytearray | memoryview,
) -> tuple[ShardHeader, list[QuantizedPose]]:
    """Decode and validate a little-endian `SQPB` binary pose shard."""
    view = memoryview(data)
    if len(view) < HEADER_BYTES:
        raise ValueError(
            f"pose shard truncated: expected at least {HEADER_BYTES} bytes, got {len(view)}"
        )
    magic, version, record_bytes, square_count, flags = struct.unpack_from(
        HEADER_FORMAT, view, 0
    )
    if magic != SHARD_MAGIC:
        raise ValueError(f"invalid pose shard magic {magic!r}, expected {SHARD_MAGIC!r}")
    if version != BUNDLE_VERSION:
        raise ValueError(f"unsupported pose shard version {version}, expected {BUNDLE_VERSION}")
    if record_bytes != RECORD_BYTES:
        raise ValueError(
            f"unsupported pose shard record_bytes {record_bytes}, expected {RECORD_BYTES}"
        )
    expected_bytes = HEADER_BYTES + square_count * RECORD_BYTES
    if len(view) != expected_bytes:
        raise ValueError(
            f"pose shard length mismatch: header declares {square_count} squares "
            f"({expected_bytes} bytes), got {len(view)} bytes"
        )
    header = ShardHeader(
        version=version,
        record_bytes=record_bytes,
        square_count=square_count,
        flags=flags,
    )
    poses = [
        QuantizedPose(
            cx_q=cx_q, cy_q=cy_q, theta_q=theta_q, color_idx=color_idx, flags=sq_flags
        )
        for cx_q, cy_q, theta_q, color_idx, sq_flags in struct.iter_unpack(
            RECORD_FORMAT, view[HEADER_BYTES:]
        )
    ]
    return header, poses


def _parse_hex_rgb(color: str) -> tuple[int, int, int]:
    normalized = color.lower()
    if not _HEX_COLOR.match(normalized):
        raise ValueError(f"invalid hex fill color {color!r}")
    return int(normalized[1:3], 16), int(normalized[3:5], 16), int(normalized[5:7], 16)


def _nearest_palette_index(
    color: str,
    palette_rgbs: Sequence[tuple[int, int, int]],
) -> int:
    red, green, blue = _parse_hex_rgb(color)
    best_index = 0
    best_dist = 1 << 30
    for index, (pr, pg, pb) in enumerate(palette_rgbs):
        dist = (red - pr) ** 2 + (green - pg) ** 2 + (blue - pb) ** 2
        if dist < best_dist:
            best_dist = dist
            best_index = index
    return best_index


def build_palette(
    colors: Iterable[str],
    *,
    max_colors: int = MAX_PALETTE_SIZE,
    spec: RenderSpec = DEFAULT_RENDER_SPEC,
) -> tuple[list[str], dict[str, int]]:
    """Build a deterministic `<= max_colors` hex palette and color-to-index map.

    Colors belonging to the house palette appear first in canonical `(hue, shade)` order,
    followed by any non-house colors (for example from `--preview-evand`) sorted
    lexicographically. If total distinct colors ever exceed `max_colors`, overflow colors
    map cleanly to their nearest Euclidean RGB entry in the retained palette.
    """
    if not 1 <= max_colors <= 256:
        raise ValueError(f"max_colors must be between 1 and 256, got {max_colors}")
    counts: Counter[str] = Counter()
    for raw in colors:
        normalized = raw.lower()
        _parse_hex_rgb(normalized)
        counts[normalized] += 1

    house = house_palette_hexes(spec)
    house_set = set(house)
    grid_shades = canonical_grid_shades(spec)

    # Always keep the canonical grid fill first when present, and order all used house
    # fills canonically.
    used_house = [c for c in house if c in counts or c == grid_shades[0]]
    used_extra = sorted(c for c in counts if c not in house_set)

    if len(used_house) + len(used_extra) <= max_colors:
        palette = used_house + used_extra
        return palette, {color: idx for idx, color in enumerate(palette)}

    if len(used_house) >= max_colors:
        ranked_house = sorted(used_house, key=lambda c: (-counts[c], house.index(c)))
        kept_set = set(ranked_house[:max_colors])
        palette = [c for c in used_house if c in kept_set]
    else:
        remaining = max_colors - len(used_house)
        ranked_extra = sorted(used_extra, key=lambda c: (-counts[c], c))
        kept_extra = sorted(ranked_extra[:remaining])
        palette = used_house + kept_extra

    mapping = {color: idx for idx, color in enumerate(palette)}
    palette_rgbs = [_parse_hex_rgb(color) for color in palette]
    for color in sorted(counts):
        if color not in mapping:
            mapping[color] = _nearest_palette_index(color, palette_rgbs)
    return palette, mapping


def compile_cases_to_bundle(
    cases: Sequence[CaseGeometry],
    *,
    primary_shard_max_n: int = PRIMARY_SHARD_MAX_N,
    spec: RenderSpec = DEFAULT_RENDER_SPEC,
) -> BuiltBundle:
    """Compile ordered `CaseGeometry` entries into split binary shards and `meta.json`."""
    if not cases:
        raise ValueError("cannot compile an empty case sequence")
    first_n = cases[0].n
    max_n = cases[-1].n
    expected_ns = list(range(first_n, max_n + 1))
    actual_ns = [case.n for case in cases]
    if first_n != 1 or actual_ns != expected_ns:
        raise ValueError(
            f"cases must be contiguous from n=1 in ascending order (got {actual_ns[:5]}..)"
        )

    grid_shades = canonical_grid_shades(spec)

    # First pass: classify canonical grids and collect all colors needed for binary records.
    default_grids: list[bool] = []
    orig_grids: list[bool] = []
    used_colors: list[str] = []
    for case in cases:
        is_grid = is_canonical_grid(case.n, case.side, case.squares, shades=grid_shades)
        default_grids.append(is_grid)
        if not is_grid:
            used_colors.extend(sq.fill for sq in case.squares)
        if case.has_original:
            if case.orig_side is None or case.orig_squares is None:
                raise ValueError(
                    f"n={case.n}: has_original=True requires orig_side and orig_squares"
                )
            orig_is_grid = is_canonical_grid(
                case.n, case.orig_side, case.orig_squares, shades=grid_shades
            )
            orig_grids.append(orig_is_grid)
            if not orig_is_grid:
                used_colors.extend(sq.fill for sq in case.orig_squares)
        else:
            orig_grids.append(False)

    palette, color_index = build_palette(used_colors, spec=spec)

    # Define shard ranges: shard 0 covers 1..min(max_n, primary_shard_max_n),
    # shard 1 (only when max_n > primary_shard_max_n) covers (primary_shard_max_n + 1)..max_n.
    primary_last = min(max_n, primary_shard_max_n)
    shard_ranges: list[tuple[int, int]] = [(1, primary_last)]
    if max_n > primary_shard_max_n:
        shard_ranges.append((primary_shard_max_n + 1, max_n))
    shard_poses: list[list[QuantizedPose]] = [[] for _ in shard_ranges]

    case_metas: list[dict[str, Any]] = []
    grid_count = 0
    non_grid_count = 0
    original_variant_count = 0
    provisional_count = 0

    for case, is_grid, orig_is_grid in zip(cases, default_grids, orig_grids, strict=True):
        shard_idx = 0 if case.n <= primary_shard_max_n else 1
        bucket = shard_poses[shard_idx]

        entry: dict[str, Any] = {
            "n": case.n,
            "k": grid_side_for_n(case.n),
            "side": case.side,
            "grid": is_grid,
            "has_original": case.has_original,
            "credit": case.credit,
        }
        if is_grid:
            grid_count += 1
        else:
            non_grid_count += 1
            offset = len(bucket)
            for sq in case.squares:
                bucket.append(
                    quantize_pose(
                        sq.cx,
                        sq.cy,
                        sq.theta_rad,
                        case.side,
                        color_index[sq.fill.lower()],
                    )
                )
            entry["shard"] = shard_idx
            entry["offset"] = offset

        if case.has_original:
            original_variant_count += 1
            if case.orig_side is None or case.orig_squares is None:
                raise ValueError(
                    f"n={case.n}: has_original=True requires orig_side and orig_squares"
                )
            entry["orig_side"] = case.orig_side
            if orig_is_grid:
                entry["orig_grid"] = True
            else:
                orig_offset = len(bucket)
                for sq in case.orig_squares:
                    bucket.append(
                        quantize_pose(
                            sq.cx,
                            sq.cy,
                            sq.theta_rad,
                            case.orig_side,
                            color_index[sq.fill.lower()],
                        )
                    )
                entry["orig_shard"] = shard_idx
                entry["orig_offset"] = orig_offset
            if case.orig_credit is not None and case.orig_credit != case.credit:
                entry["orig_credit"] = case.orig_credit

        if case.provisional:
            provisional_count += 1
            entry["provisional"] = True

        case_metas.append(entry)

    files: dict[str, bytes] = {}
    shard_metas: list[dict[str, Any]] = []
    for (shard_first, shard_last), poses in zip(shard_ranges, shard_poses, strict=True):
        shard_id = f"{shard_first}-{shard_last}"
        filename = f"poses-{shard_id}.bin"
        blob = encode_shard(poses)
        files[filename] = blob
        shard_metas.append(
            {
                "id": shard_id,
                "first_n": shard_first,
                "last_n": shard_last,
                "file": filename,
                "bytes": len(blob),
                "squares": len(poses),
            }
        )

    meta: dict[str, Any] = {
        "version": BUNDLE_VERSION,
        "first_n": first_n,
        "max_n": max_n,
        "palette": palette,
        "grid_fill": grid_shades[0],
        "grid_shades": list(grid_shades),
        "grid_rule": GRID_RULE,
        "quantization": {
            "coord_max": COORD_MAX,
            "angle_steps": ANGLE_STEPS,
            "header_bytes": HEADER_BYTES,
            "record_bytes": RECORD_BYTES,
            "axis_aligned_flag": SQ_FLAG_AXIS_ALIGNED,
        },
        "shards": shard_metas,
        "cases": case_metas,
    }
    meta_bytes = (
        json.dumps(meta, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n"
    ).encode("utf-8")
    files["meta.json"] = meta_bytes

    return BuiltBundle(
        meta=meta,
        files=files,
        grid_cases=grid_count,
        non_grid_cases=non_grid_count,
        original_variant_cases=original_variant_count,
        provisional_cases=provisional_count,
    )


def project_witness_side(witness_path: Path) -> float:
    """Project a witness's `side` to binary64 exactly as `frame_from_witness` does.

    Reads only the header before `squares:`, avoiding full-witness deserialization while
    matching `float(frame_from_witness(witness).container_side.projected)` bit-for-bit.
    """
    head_lines: list[str] = []
    if witness_path.suffix == ".gz":
        with gzip.open(witness_path, "rt", encoding="utf-8") as handle:
            for line in handle:
                if line.startswith("  squares:"):
                    break
                head_lines.append(line)
    else:
        with witness_path.open("r", encoding="utf-8") as handle:
            for line in handle:
                if line.startswith("  squares:"):
                    break
                head_lines.append(line)
    witness = load_yaml("".join(head_lines))["witness"]
    return _project_scalar_side(witness["side"], witness["scalar"])


def _project_scalar_side(side_value: Any, scalar: Mapping[str, Any]) -> float:
    kind = str(scalar["kind"])
    if kind == "rational":
        return float(scalar_from_fraction(Fraction(str(side_value))).projected)
    if kind == "decimal":
        return float(scalar_from_decimal(str(side_value)).projected)
    if kind == "algebraic-number-field":
        field = NumberField(
            [Fraction(str(coeff)) for coeff in scalar["minimal_polynomial"]],
            (
                Fraction(str(scalar["isolating_interval"][0])),
                Fraction(str(scalar["isolating_interval"][1])),
            ),
        )
        if isinstance(side_value, list):
            element = field.element([Fraction(str(coeff)) for coeff in side_value])
        else:
            element = field.rational(Fraction(str(side_value)))
        return float(Decimal(field.decimal(element, 40)))
    raise ValueError(f"unsupported witness scalar kind {kind!r}")


def parse_retained_svg_squares(
    svg_path: Path,
    *,
    expected_n: int,
    side: float,
    pose: Pose = IDENTITY,
) -> tuple[SquarePoseFill, ...]:
    """Extract mathematical y-up square poses and hex fills from a retained house/view SVG."""
    text = svg_path.read_text(encoding="utf-8")
    outline = _SVG_OUTLINE.search(text)
    if outline is None:
        raise ValueError(f"{svg_path}: retained rendering has no container outline")
    left, top, width, height = (float(group) for group in outline.groups())
    if width <= 0.0 or height <= 0.0:
        raise ValueError(f"{svg_path}: invalid container dimensions ({width}, {height})")
    bottom = top + height
    scale = side / width
    matches = _SVG_SQUARE.findall(text)
    if len(matches) != expected_n:
        raise ValueError(f"{svg_path}: expected {expected_n} squares, found {len(matches)}")

    squares: list[SquarePoseFill] = []
    for points_text, fill in matches:
        corners = [
            ((float(x_text) - left) * scale, (bottom - float(y_text)) * scale)
            for x_text, y_text in (pair.split(",") for pair in points_text.split())
        ]
        if len(corners) != 4:
            raise ValueError(f"{svg_path}: square polygon has {len(corners)} corners, not 4")
        if not pose.identity:
            corners = orient_polygon(pose, corners, side)
        cx = sum(x for x, _y in corners) / 4.0
        cy = sum(y for _x, y in corners) / 4.0
        dx = corners[1][0] - corners[0][0]
        dy = corners[1][1] - corners[0][1]
        theta_rad = math.atan2(dy, dx) % QUARTER_TURN
        squares.append(SquarePoseFill(cx=cx, cy=cy, theta_rad=theta_rad, fill=fill.lower()))
    return tuple(squares)


def _extract_squares_from_frame(
    frame: PackingFrame,
    colors: Mapping[str, SquareColor],
    *,
    pose: Pose = IDENTITY,
) -> tuple[SquarePoseFill, ...]:
    """Extract mathematical y-up poses and lowercase hex fills from a colored `PackingFrame`."""
    side = float(frame.container_side.projected)
    squares: list[SquarePoseFill] = []
    for square in frame.squares:
        corners = [(float(pt.x.projected), float(pt.y.projected)) for pt in square.corners]
        if not pose.identity:
            corners = orient_polygon(pose, corners, side)
        cx = sum(x for x, _y in corners) / 4.0
        cy = sum(y for _x, y in corners) / 4.0
        dx = corners[1][0] - corners[0][0]
        dy = corners[1][1] - corners[0][1]
        theta_rad = math.atan2(dy, dx) % QUARTER_TURN
        squares.append(
            SquarePoseFill(
                cx=cx,
                cy=cy,
                theta_rad=theta_rad,
                fill=colors[square.square_id].fill.lower(),
            )
        )
    return tuple(squares)


def squares_from_witness(
    witness: Mapping[str, Any],
    *,
    pose: Pose = IDENTITY,
    spec: RenderSpec = DEFAULT_RENDER_SPEC,
) -> tuple[float, tuple[SquarePoseFill, ...]]:
    """Compute exact projected side, y-up poses, and fills directly from a witness."""
    frame = frame_from_witness(dict(witness), pose=IDENTITY)
    colors = assign_square_colors(frame, spec)
    side = float(frame.container_side.projected)
    return side, _extract_squares_from_frame(frame, colors, pose=pose)


def _case_credits(
    n: int,
    *,
    is_regularized: bool,
    same_side: bool,
    pose: Pose,
) -> tuple[str, str]:
    """Build `(default_credit, orig_credit)` matching `overview_sections._atlas_drawing`."""
    upper = load_case(n)["reported_upper_bound"]
    who_when = html.unescape(frontier.credit(upper.get("found_by"), upper.get("found_year")))
    source = pictured_source_key(n, str(upper.get("source_key") or ""))
    attribution = [part for part in (who_when, source) if part]
    orig_credit = ", ".join(["Packing as published", *attribution])
    turned = [] if pose.identity else ["turned to its canonical pose"]
    label = "Packing as published"
    if is_regularized:
        label = "Regularized drawing"
        if same_side:
            label += " at the published side"
    shown = ", ".join([label, *turned, *attribution])
    default_credit = f"{shown}. {credit_line(n)}" if is_regularized else shown
    return default_credit, orig_credit


@dataclass(frozen=True, slots=True)
class _CorpusTask:
    n: int
    house_witness_path: Path
    house_svg_path: Path
    reg_entry: dict[str, Any] | None
    reg_svg_path: Path | None
    pose_rotate: int
    pose_flip: bool
    same_side: bool
    from_witnesses: bool


def _load_one_corpus_case(task: _CorpusTask) -> CaseGeometry:
    n = task.n
    pose = Pose(rotate=task.pose_rotate, flip=task.pose_flip)
    is_reg = task.reg_entry is not None
    has_original = is_reg or not pose.identity

    # Default drawing geometry and side.
    if is_reg:
        assert task.reg_entry is not None
        view_path = REPO / str(task.reg_entry["view"]["path"])
        use_svg = (
            not task.from_witnesses
            and task.reg_svg_path is not None
            and task.reg_svg_path.is_file()
        )
        if use_svg:
            assert task.reg_svg_path is not None
            default_side = project_witness_side(view_path)
            default_squares = parse_retained_svg_squares(
                task.reg_svg_path, expected_n=n, side=default_side, pose=pose
            )
        else:
            default_side, default_squares = squares_from_witness(
                view_witness(task.reg_entry), pose=pose
            )
    else:
        use_svg = not task.from_witnesses and task.house_svg_path.is_file()
        if use_svg:
            default_side = project_witness_side(task.house_witness_path)
            default_squares = parse_retained_svg_squares(
                task.house_svg_path, expected_n=n, side=default_side, pose=pose
            )
        else:
            house_witness = load_yaml(task.house_witness_path.read_text(encoding="utf-8"))[
                "witness"
            ]
            default_side, default_squares = squares_from_witness(house_witness, pose=pose)

    # Original house drawing in source (IDENTITY) pose when default differs.
    orig_side: float | None = None
    orig_squares: tuple[SquarePoseFill, ...] | None = None
    if has_original:
        use_house_svg = not task.from_witnesses and task.house_svg_path.is_file()
        if use_house_svg:
            orig_side = project_witness_side(task.house_witness_path)
            orig_squares = parse_retained_svg_squares(
                task.house_svg_path, expected_n=n, side=orig_side, pose=IDENTITY
            )
        else:
            house_witness = load_yaml(task.house_witness_path.read_text(encoding="utf-8"))[
                "witness"
            ]
            orig_side, orig_squares = squares_from_witness(house_witness, pose=IDENTITY)

    default_credit, orig_credit = _case_credits(
        n, is_regularized=is_reg, same_side=task.same_side, pose=pose
    )
    return CaseGeometry(
        n=n,
        side=default_side,
        squares=default_squares,
        credit=default_credit,
        has_original=has_original,
        orig_side=orig_side,
        orig_squares=orig_squares,
        orig_credit=orig_credit if has_original else None,
        provisional=False,
    )


def load_corpus_cases(
    *,
    max_n: int,
    workers: int = 1,
    from_witnesses: bool = False,
) -> list[CaseGeometry]:
    """Load cases `1..max_n` from the live known-best corpus with deterministic ordering."""
    if not 1 <= max_n <= KNOWN_BEST_CORPUS.last_n:
        raise ValueError(f"corpus max_n must be in 1..{KNOWN_BEST_CORPUS.last_n}, got {max_n}")
    if workers < 1:
        raise ValueError(f"workers must be at least 1, got {workers}")

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    manifest_by_n = {int(entry["n"]): entry for entry in manifest["atlas"]["entries"]}
    poses = flip.poses()
    reg_defs = regularized_defaults()
    reg_entries = {int(entry["n"]): entry for entry in regularized_entries()}

    tasks: list[_CorpusTask] = []
    for n in range(1, max_n + 1):
        entry = manifest_by_n[n]
        house_witness_path = ROOT / str(entry["witness"]["path"])
        house_svg_path = RENDERINGS / f"n-{n:03d}.svg"
        is_reg = n in reg_defs
        reg_entry = reg_entries[n] if is_reg else None
        reg_svg_path = REGULARIZED_RENDERINGS / f"n-{n:03d}.svg" if is_reg else None
        pose = poses.get(n, IDENTITY)
        same_side = is_reg and reg_defs[n]["side"]["against_house"] == "same"
        tasks.append(
            _CorpusTask(
                n=n,
                house_witness_path=house_witness_path,
                house_svg_path=house_svg_path,
                reg_entry=reg_entry,
                reg_svg_path=reg_svg_path,
                pose_rotate=pose.rotate,
                pose_flip=pose.flip,
                same_side=same_side,
                from_witnesses=from_witnesses,
            )
        )

    if workers > 1 and len(tasks) > 1:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            loaded = list(pool.map(_load_one_corpus_case, tasks))
    else:
        loaded = [_load_one_corpus_case(task) for task in tasks]
    loaded.sort(key=lambda case: case.n)
    return loaded


def _format_evand_credit(cell: Mapping[str, Any]) -> str:
    """Format a concise provisional attribution line for an `evand/square-packing` cell."""
    cr = cell.get("cr")
    if isinstance(cr, Mapping):
        who = str(cr.get("who") or "").strip()
        date_text = str(cr.get("date") or "").strip()
        src = str(cr.get("src") or "").strip()
        lead = " ".join(part for part in (who, date_text) if part)
        parts = [part for part in (lead, src) if part]
        if parts:
            return f"Provisional preview (evand/square-packing): {', '.join(parts)}"
    if cell.get("st") == "claim-only":
        return (
            "Provisional preview (evand/square-packing): "
            "grid packing (unverified claim below grid)"
        )
    return "Provisional preview (evand/square-packing): grid packing"


def load_evand_preview_cases(
    evand_dir: Path,
    *,
    first_n: int,
    max_n: int,
) -> list[CaseGeometry]:
    """Load provisional `first_n..max_n` cases from `evand` `frontier.{json,bin}`."""
    if first_n > max_n:
        return []
    json_path = evand_dir / "frontier.json"
    if not json_path.is_file():
        raise FileNotFoundError(f"evand preview metadata not found: {json_path}")
    document = json.loads(json_path.read_text(encoding="utf-8"))
    meta = document["meta"]
    bin_meta = meta["bin"]
    bin_path = evand_dir / str(bin_meta["file"])
    if not bin_path.is_file():
        raise FileNotFoundError(f"evand preview binary not found: {bin_path}")
    total_squares = int(bin_meta["squares"])
    bin_bytes = bin_path.read_bytes()
    expected_bytes = 15 * total_squares
    if len(bin_bytes) != expected_bytes:
        raise ValueError(
            f"{bin_path}: expected {expected_bytes} bytes for {total_squares} squares, "
            f"got {len(bin_bytes)}"
        )
    rgb_start = 12 * total_squares
    grid_rgb_raw = meta.get("grid_rgb") or [[37, 114, 96], [54, 129, 110]]
    grid_rgb_hex = [f"#{r:02x}{g:02x}{b:02x}" for r, g, b in grid_rgb_raw]

    cells_by_n = {int(cell["n"]): cell for cell in document["cells"]}
    cases: list[CaseGeometry] = []
    unpack_pose = struct.Struct("<fff").unpack_from

    for n in range(first_n, max_n + 1):
        cell = cells_by_n.get(n)
        if cell is None:
            raise ValueError(f"{json_path}: missing case n={n}")
        side = float(cell["s"])
        k = grid_side_for_n(n)
        credit = _format_evand_credit(cell)

        if "off" not in cell:
            # Synthesize from evand's explicit row-major rule and `lt` indices so
            # `is_canonical_grid` verifies both positions and colors rather than trusting
            # metadata blindly.
            light_indices = set(cell.get("lt") or ())
            squares_list: list[SquarePoseFill] = []
            for index in range(n):
                col = index % k
                row = index // k
                fill = grid_rgb_hex[1] if index in light_indices else grid_rgb_hex[0]
                squares_list.append(
                    SquarePoseFill(cx=col + 0.5, cy=row + 0.5, theta_rad=0.0, fill=fill)
                )
            # If evand's grid matches our canonical grid rule, `compile_cases_to_bundle`
            # emits 0 bytes; otherwise it preserves exact poses in the binary shard.
            squares = tuple(squares_list)
        else:
            off = int(cell["off"])
            if off < 0 or off + n > total_squares:
                raise ValueError(
                    f"{json_path}: n={n} offset {off}..{off + n} exceeds {total_squares}"
                )
            squares_list = []
            for index in range(n):
                sq_idx = off + index
                x, y, ang_deg = unpack_pose(bin_bytes, 12 * sq_idx)
                rgb_off = rgb_start + 3 * sq_idx
                fill = (
                    f"#{bin_bytes[rgb_off]:02x}"
                    f"{bin_bytes[rgb_off + 1]:02x}"
                    f"{bin_bytes[rgb_off + 2]:02x}"
                )
                squares_list.append(
                    SquarePoseFill(
                        cx=float(x),
                        cy=float(y),
                        theta_rad=math.radians(float(ang_deg)) % QUARTER_TURN,
                        fill=fill,
                    )
                )
            squares = tuple(squares_list)

        cases.append(
            CaseGeometry(
                n=n,
                side=side,
                squares=squares,
                credit=credit,
                has_original=False,
                provisional=True,
            )
        )
    return cases


def _load_witness_file(path: Path) -> dict[str, Any]:
    """Read a `Witness/v2` YAML or gzipped YAML file and return its `witness` mapping."""
    if path.suffix == ".gz":
        with gzip.open(path, "rt", encoding="utf-8") as handle:
            document = load_yaml(handle.read())
    else:
        document = load_yaml(path.read_text(encoding="utf-8"))
    if isinstance(document, Mapping) and isinstance(document.get("witness"), Mapping):
        return dict(document["witness"])
    if isinstance(document, Mapping) and "squares" in document and "side" in document:
        return dict(document)
    raise ValueError(f"{path}: expected a Witness/v2 document with a witness mapping")


def _extract_entries_by_n(
    container: Any,
    *,
    keys: Sequence[str],
) -> dict[int, Mapping[str, Any]]:
    """Index per-case metadata mappings by positive integer `n` across common JSON shapes."""
    if not isinstance(container, Mapping):
        return {}
    candidate: Any = None
    for key in keys:
        if key in container:
            candidate = container[key]
            break
    if candidate is None and isinstance(container.get("atlas"), Mapping):
        candidate = container["atlas"].get("entries")
    if candidate is None:
        candidate = container

    by_n: dict[int, Mapping[str, Any]] = {}
    if isinstance(candidate, list):
        for item in candidate:
            if isinstance(item, Mapping) and "n" in item:
                by_n[int(item["n"])] = item
    elif isinstance(candidate, Mapping):
        for raw_key, value in candidate.items():
            if isinstance(raw_key, str) and raw_key.isdigit() and isinstance(value, Mapping):
                by_n[int(raw_key)] = value
    return by_n


def _load_staged_manifest(witness_dir: Path) -> dict[int, Mapping[str, Any]]:
    """Read optional `manifest.json` (or `index.json`) inside a staged witness directory."""
    for name in ("manifest.json", "index.json"):
        manifest_path = witness_dir / name
        if manifest_path.is_file():
            document = json.loads(manifest_path.read_text(encoding="utf-8"))
            return _extract_entries_by_n(
                document,
                keys=("entries", "cases", "witnesses"),
            )
    return {}


def _resolve_relative_path(base_dir: Path, raw_path: str) -> Path | None:
    candidate = Path(raw_path)
    if candidate.is_absolute():
        return candidate if candidate.is_file() else None
    for root in (base_dir, REPO):
        resolved = root / candidate
        if resolved.is_file():
            return resolved
    return None


def _resolve_staged_witness_path(
    witness_dir: Path,
    n: int,
    entry: Mapping[str, Any] | None,
) -> Path:
    """Locate the exact-verified `Witness/v2` file for case `n` inside `witness_dir`."""
    if entry is not None:
        raw_paths: list[str] = []
        for field in ("witness_file", "witness_path", "path", "file"):
            value = entry.get(field)
            if isinstance(value, str) and value:
                raw_paths.append(value)
        witness_field = entry.get("witness")
        if isinstance(witness_field, str) and witness_field:
            raw_paths.append(witness_field)
        elif isinstance(witness_field, Mapping):
            sub_path = witness_field.get("path")
            if isinstance(sub_path, str) and sub_path:
                raw_paths.append(sub_path)
        for raw in raw_paths:
            found = _resolve_relative_path(witness_dir, raw)
            if found is not None:
                return found

    for parent in (witness_dir, witness_dir / "witnesses"):
        for stem in (f"n-{n:04d}", f"n-{n:03d}"):
            for suffix in (".yaml", ".yaml.gz"):
                candidate = parent / f"{stem}{suffix}"
                if candidate.is_file():
                    return candidate
    raise FileNotFoundError(f"{witness_dir}: missing Witness/v2 file for n={n}")


def _resolve_staged_view_path(
    regularized_dir: Path,
    n: int,
    entry: Mapping[str, Any],
) -> Path:
    """Locate the admitted regularized view file for case `n` inside `regularized_dir`."""
    raw_paths: list[str] = []
    for field in ("view_path", "path", "file"):
        value = entry.get(field)
        if isinstance(value, str) and value:
            raw_paths.append(value)
    view_field = entry.get("view")
    if isinstance(view_field, str) and view_field:
        raw_paths.append(view_field)
    elif isinstance(view_field, Mapping):
        sub_path = view_field.get("path")
        if isinstance(sub_path, str) and sub_path:
            raw_paths.append(sub_path)
    for raw in raw_paths:
        found = _resolve_relative_path(regularized_dir, raw)
        if found is not None:
            return found

    for parent in (regularized_dir / "views", regularized_dir):
        for stem in (f"n-{n:04d}-regularized", f"n-{n:03d}-regularized"):
            for suffix in (".yaml.gz", ".yaml"):
                candidate = parent / f"{stem}{suffix}"
                if candidate.is_file():
                    return candidate
    raise FileNotFoundError(f"{regularized_dir}: missing regularized view file for n={n}")


def _load_staged_regularization_manifest(
    regularized_dir: Path,
) -> dict[int, Mapping[str, Any]]:
    """Read `regularization-manifest.json` and return entries whose `state == 'regularized'`."""
    manifest_path = regularized_dir / "regularization-manifest.json"
    if not manifest_path.is_file():
        return {}
    document = json.loads(manifest_path.read_text(encoding="utf-8"))
    by_n = _extract_entries_by_n(document, keys=("entries", "cases", "states"))
    admitted: dict[int, Mapping[str, Any]] = {}
    for n, entry in by_n.items():
        state = str(entry.get("state") or entry.get("status") or "").strip()
        if state == "regularized":
            admitted[n] = entry
    return admitted


def _parse_pose_value(raw: Any) -> Pose:
    """Parse a D4 `Pose` from a `{rotate, flip}` mapping or `[rotate, flip]` pair."""
    if isinstance(raw, Mapping):
        if "rotate" in raw and "flip" in raw:
            return Pose.from_record(raw)
        nested = raw.get("pose")
        if nested is not None:
            return _parse_pose_value(nested)
    if isinstance(raw, (list, tuple)) and len(raw) == 2:
        return Pose(rotate=int(raw[0]), flip=bool(raw[1]))
    raise ValueError(f"invalid D4 flip pose entry: {raw!r}")


def _load_staged_flip_poses(regularized_dir: Path) -> dict[int, Pose]:
    """Read canonical D4 flip poses from `flip-poses-325-1024.json` (when present)."""
    poses_path = regularized_dir / "flip-poses-325-1024.json"
    if not poses_path.is_file():
        fallback = regularized_dir / "flip-regularization.json"
        if not fallback.is_file():
            return {}
        poses_path = fallback
    document = json.loads(poses_path.read_text(encoding="utf-8"))
    poses: dict[int, Pose] = {}
    candidate: Any = None
    if isinstance(document, Mapping):
        for key in ("entries", "poses", "cases"):
            if key in document:
                candidate = document[key]
                break
        if candidate is None:
            candidate = document
    if isinstance(candidate, list):
        for item in candidate:
            if isinstance(item, Mapping) and "n" in item:
                poses[int(item["n"])] = _parse_pose_value(item)
    elif isinstance(candidate, Mapping):
        for raw_key, value in candidate.items():
            if isinstance(raw_key, str) and raw_key.isdigit():
                poses[int(raw_key)] = _parse_pose_value(value)
    return poses


def _staged_attribution(
    entry: Mapping[str, Any] | None,
    witness: Mapping[str, Any],
) -> list[str]:
    """Extract attribution pieces from a staged manifest entry or witness metadata."""
    if entry is not None:
        direct = str(entry.get("credit") or "").strip()
        if direct:
            return [direct]
        cr = entry.get("cr")
        if isinstance(cr, Mapping):
            who = str(cr.get("who") or "").strip()
            date_text = str(cr.get("date") or "").strip()
            src = str(cr.get("src") or "").strip()
            lead = " ".join(part for part in (who, date_text) if part)
            parts = [part for part in (lead, src) if part]
            if parts:
                return parts
        who = str(
            entry.get("found_by")
            or entry.get("who")
            or entry.get("author")
            or entry.get("credit_who")
            or ""
        ).strip()
        year = str(
            entry.get("found_year")
            or entry.get("year")
            or entry.get("source_date")
            or entry.get("date")
            or ""
        ).strip()
        source = str(
            entry.get("source_key")
            or entry.get("source_name")
            or entry.get("source")
            or entry.get("src")
            or entry.get("category")
            or entry.get("family")
            or ""
        ).strip()
        lead = " ".join(part for part in (who, year) if part)
        parts = [part for part in (lead, source) if part]
        if parts:
            return parts
        evand_credit = str(entry.get("evand_credit") or "").strip()
        if evand_credit:
            return [evand_credit]

    source_meta = witness.get("source")
    if isinstance(source_meta, Mapping):
        who = str(source_meta.get("author") or source_meta.get("credit") or "").strip()
        year = str(source_meta.get("year") or source_meta.get("date") or "").strip()
        key = str(source_meta.get("key") or source_meta.get("label") or "").strip()
        lead = " ".join(part for part in (who, year) if part)
        parts = [part for part in (lead, key) if part]
        if parts:
            return parts
    witness_id = str(witness.get("id") or "").strip()
    return [witness_id] if witness_id else []


def _format_staged_credits(
    *,
    attribution: Sequence[str],
    is_regularized: bool,
    same_side: bool,
    pose: Pose,
    reg_credit_line: str = "",
) -> tuple[str, str]:
    """Build `(default_credit, orig_credit)` for a verified staged `325..1024` case."""
    orig_credit = ", ".join(["Packing as published", *attribution])
    turned = [] if pose.identity else ["turned to its canonical pose"]
    label = "Packing as published"
    if is_regularized:
        label = "Regularized drawing"
        if same_side:
            label += " at the published side"
    shown = ", ".join([label, *turned, *attribution])
    default_credit = (
        f"{shown}. {reg_credit_line}" if (is_regularized and reg_credit_line) else shown
    )
    return default_credit, orig_credit


@dataclass(frozen=True, slots=True)
class _StagedTask:
    n: int
    house_witness_path: Path
    reg_view_path: Path | None
    pose_rotate: int
    pose_flip: bool
    manifest_entry: Mapping[str, Any] | None
    same_side_hint: bool | None
    reg_credit_line: str


def _load_one_staged_case(task: _StagedTask) -> CaseGeometry:
    pose = Pose(rotate=task.pose_rotate, flip=task.pose_flip)
    house_witness = _load_witness_file(task.house_witness_path)
    is_reg = task.reg_view_path is not None
    has_original = is_reg or not pose.identity

    house_frame = frame_from_witness(dict(house_witness), pose=IDENTITY)
    house_colors = assign_square_colors(house_frame, DEFAULT_RENDER_SPEC)
    house_side = float(house_frame.container_side.projected)

    orig_side: float | None = None
    orig_squares: tuple[SquarePoseFill, ...] | None = None
    same_side = False

    if is_reg:
        assert task.reg_view_path is not None
        view_wit = _load_witness_file(task.reg_view_path)
        default_side, default_squares = squares_from_witness(view_wit, pose=pose)
        orig_side = house_side
        orig_squares = _extract_squares_from_frame(house_frame, house_colors, pose=IDENTITY)
        if task.same_side_hint is not None:
            same_side = task.same_side_hint
        else:
            same_side = abs(default_side - house_side) <= 1e-12
    else:
        default_side = house_side
        default_squares = _extract_squares_from_frame(house_frame, house_colors, pose=pose)
        if has_original:
            orig_side = house_side
            orig_squares = _extract_squares_from_frame(house_frame, house_colors, pose=IDENTITY)

    attribution = _staged_attribution(task.manifest_entry, house_witness)
    default_credit, orig_credit = _format_staged_credits(
        attribution=attribution,
        is_regularized=is_reg,
        same_side=same_side,
        pose=pose,
        reg_credit_line=task.reg_credit_line,
    )
    return CaseGeometry(
        n=task.n,
        side=default_side,
        squares=default_squares,
        credit=default_credit,
        has_original=has_original,
        orig_side=orig_side,
        orig_squares=orig_squares,
        orig_credit=orig_credit if has_original else None,
        provisional=False,
    )


def _same_side_hint(reg_entry: Mapping[str, Any]) -> bool | None:
    if isinstance(reg_entry.get("same_side"), bool):
        return bool(reg_entry["same_side"])
    side_info = reg_entry.get("side")
    if isinstance(side_info, Mapping) and "against_house" in side_info:
        return side_info["against_house"] == "same"
    return None


def _reg_credit_line(reg_entry: Mapping[str, Any]) -> str:
    explicit = str(reg_entry.get("credit_line") or "").strip()
    if explicit:
        return explicit
    generator = str(reg_entry.get("generator") or "").strip()
    return ADMITTED_CREDITS.get(generator, "")


def load_staged_witness_cases(
    witness_dir: Path,
    *,
    first_n: int,
    max_n: int,
    regularized_dir: Path | None = None,
    workers: int = 1,
) -> list[CaseGeometry]:
    """Load verified `first_n..max_n` cases from `--witness-dir` (+ `--regularized-dir`)."""
    if first_n > max_n:
        return []
    if not witness_dir.is_dir():
        raise FileNotFoundError(f"witness directory not found: {witness_dir}")
    if workers < 1:
        raise ValueError(f"workers must be at least 1, got {workers}")

    manifest_by_n = _load_staged_manifest(witness_dir)
    reg_by_n: dict[int, Mapping[str, Any]] = {}
    flip_poses: dict[int, Pose] = {}
    if regularized_dir is not None:
        if not regularized_dir.is_dir():
            raise FileNotFoundError(f"regularized directory not found: {regularized_dir}")
        reg_by_n = _load_staged_regularization_manifest(regularized_dir)
        flip_poses = _load_staged_flip_poses(regularized_dir)

    tasks: list[_StagedTask] = []
    for n in range(first_n, max_n + 1):
        entry = manifest_by_n.get(n)
        house_path = _resolve_staged_witness_path(witness_dir, n, entry)
        reg_entry = reg_by_n.get(n)
        reg_view_path = (
            _resolve_staged_view_path(regularized_dir, n, reg_entry)
            if (regularized_dir is not None and reg_entry is not None)
            else None
        )
        pose = flip_poses.get(n, IDENTITY)
        tasks.append(
            _StagedTask(
                n=n,
                house_witness_path=house_path,
                reg_view_path=reg_view_path,
                pose_rotate=pose.rotate,
                pose_flip=pose.flip,
                manifest_entry=entry,
                same_side_hint=_same_side_hint(reg_entry) if reg_entry is not None else None,
                reg_credit_line=_reg_credit_line(reg_entry) if reg_entry is not None else "",
            )
        )

    if workers > 1 and len(tasks) > 1:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            loaded = list(pool.map(_load_one_staged_case, tasks))
    else:
        loaded = [_load_one_staged_case(task) for task in tasks]
    loaded.sort(key=lambda case: case.n)
    return loaded


def build_pose_bundle(
    *,
    max_n: int | None = None,
    preview_evand: Path | None = None,
    witness_dir: Path | None = None,
    regularized_dir: Path | None = None,
    workers: int = 1,
    from_witnesses: bool = False,
    primary_shard_max_n: int = PRIMARY_SHARD_MAX_N,
) -> BuiltBundle:
    """Build the full deterministic pose bundle for `1..max_n`."""
    if witness_dir is not None and preview_evand is not None:
        raise ValueError("cannot combine --witness-dir and --preview-evand")
    if regularized_dir is not None and witness_dir is None:
        raise ValueError("--regularized-dir requires --witness-dir")

    corpus_limit = KNOWN_BEST_CORPUS.last_n
    if max_n is None:
        effective_max_n = (
            EXTENDED_MAX_N
            if (witness_dir is not None or preview_evand is not None)
            else corpus_limit
        )
    else:
        effective_max_n = max_n
    if effective_max_n < 1:
        raise ValueError(f"max_n must be positive, got {effective_max_n}")
    if effective_max_n > corpus_limit and witness_dir is None and preview_evand is None:
        raise ValueError(
            f"max_n={effective_max_n} exceeds live corpus limit {corpus_limit}; "
            "pass --witness-dir DIR or --preview-evand DIR to append cases above the corpus"
        )

    corpus_end = min(effective_max_n, corpus_limit)
    cases = load_corpus_cases(max_n=corpus_end, workers=workers, from_witnesses=from_witnesses)
    if effective_max_n > corpus_limit:
        if witness_dir is not None:
            cases.extend(
                load_staged_witness_cases(
                    witness_dir,
                    first_n=corpus_limit + 1,
                    max_n=effective_max_n,
                    regularized_dir=regularized_dir,
                    workers=workers,
                )
            )
        else:
            assert preview_evand is not None
            cases.extend(
                load_evand_preview_cases(
                    preview_evand,
                    first_n=corpus_limit + 1,
                    max_n=effective_max_n,
                )
            )
    return compile_cases_to_bundle(cases, primary_shard_max_n=primary_shard_max_n)


def write_pose_bundle(bundle: BuiltBundle, output_dir: Path) -> list[Path]:
    """Write `meta.json` and `poses-*.bin` atomically, pruning stale pose shards."""
    output_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for name in sorted(bundle.files):
        target = output_dir / name
        data = bundle.files[name]
        if not target.is_file() or target.read_bytes() != data:
            with atomic_output_file(target) as temporary:
                temporary.write_bytes(data)
        written.append(target)
    for stale in sorted(output_dir.glob("poses-*.bin")):
        if stale.name not in bundle.files:
            stale.unlink()
    return written


def check_pose_bundle(bundle: BuiltBundle, output_dir: Path) -> list[str]:
    """Return drift descriptions if `output_dir` differs byte-for-byte from `bundle`."""
    if not output_dir.is_dir():
        return [f"output directory does not exist: {output_dir}"]
    problems: list[str] = []
    for name in sorted(bundle.files):
        target = output_dir / name
        expected = bundle.files[name]
        if not target.is_file():
            problems.append(f"missing bundle file: {name}")
            continue
        actual = target.read_bytes()
        if actual != expected:
            problems.append(
                f"bundle file drifted: {name} (expected {len(expected)} bytes, "
                f"found {len(actual)} bytes)"
            )
    problems.extend(
        f"unexpected extra pose shard: {extra.name}"
        for extra in sorted(output_dir.glob("poses-*.bin"))
        if extra.name not in bundle.files
    )
    return problems


def _summary_lines(bundle: BuiltBundle) -> list[str]:
    meta = bundle.meta
    lines = [
        (
            f"atlas pose bundle v{meta['version']}: n={meta['first_n']}..{meta['max_n']} "
            f"({bundle.grid_cases} grid, {bundle.non_grid_cases} non-grid, "
            f"{bundle.original_variant_cases} with original variant, "
            f"{bundle.provisional_cases} provisional; "
            f"palette={len(meta['palette'])} colors, grid_rule={meta['grid_rule']})"
        )
    ]
    lines.extend(
        f"  {name}: {len(bundle.files[name]):,} bytes" for name in sorted(bundle.files)
    )
    return lines


def parser() -> argparse.ArgumentParser:
    """Construct the CLI argument parser."""
    command = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    command.add_argument(
        "--output",
        type=Path,
        required=True,
        help="directory where meta.json and poses-*.bin are written or checked",
    )
    command.add_argument(
        "--max-n",
        type=int,
        default=None,
        help=(
            f"highest case n to include (default {KNOWN_BEST_CORPUS.last_n}, "
            f"or {EXTENDED_MAX_N} when --witness-dir or --preview-evand is supplied)"
        ),
    )
    command.add_argument(
        "--witness-dir",
        type=Path,
        default=None,
        metavar="DIR",
        help=(
            "optional directory of exact-verified Witness/v2 files (n-0325.yaml..n-1024.yaml) "
            "and optional manifest.json for verified 325..1024 compilation (provisional=False)"
        ),
    )
    command.add_argument(
        "--regularized-dir",
        type=Path,
        default=None,
        metavar="DIR",
        help=(
            "optional directory matching regularize_n1024_batch.py output "
            "(views/n-NNNN-regularized.yaml.gz, regularization-manifest.json, "
            "flip-poses-325-1024.json); requires --witness-dir"
        ),
    )
    command.add_argument(
        "--preview-evand",
        type=Path,
        default=None,
        metavar="DIR",
        help=(
            "optional directory containing evand/square-packing frontier.json and frontier.bin "
            "for provisional 325..1024 prototyping"
        ),
    )
    command.add_argument(
        "--workers",
        type=int,
        default=1,
        help="worker processes for corpus loading (default 1; deterministic output order)",
    )
    command.add_argument(
        "--from-witnesses",
        action="store_true",
        help="compute poses and fills directly from Witness/v2 files instead of retained SVGs",
    )
    command.add_argument(
        "--check",
        action="store_true",
        help="verify byte-for-byte identity against existing files in --output without writing",
    )
    return command


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point for `python -m devtools.build_atlas_pose_bundle`."""
    args = parser().parse_args(argv)
    bundle = build_pose_bundle(
        max_n=args.max_n,
        preview_evand=args.preview_evand,
        witness_dir=args.witness_dir,
        regularized_dir=args.regularized_dir,
        workers=args.workers,
        from_witnesses=args.from_witnesses,
    )
    if args.check:
        problems = check_pose_bundle(bundle, args.output)
        if problems:
            for problem in problems:
                print(f"pose bundle check failed: {problem}")
            return 1
        print("pose bundle check passed:")
        for line in _summary_lines(bundle):
            print(line)
        return 0

    write_pose_bundle(bundle, args.output)
    print("pose bundle written:")
    for line in _summary_lines(bundle):
        print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
