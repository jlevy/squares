#!/usr/bin/env python3
"""Acquire, normalize, validate, and render the known-best atlas and its composites.

Usage:
    uv run --frozen python -m devtools.build_known_best_atlas --update
    uv run --frozen python -m devtools.build_known_best_atlas --update-composite-records
    uv run --frozen python -m devtools.build_known_best_atlas --update-composites
    uv run --frozen python -m devtools.build_known_best_atlas --check
    uv run --frozen python -m devtools.build_known_best_atlas --check --jobs 4
    uv run --frozen python -m devtools.build_known_best_atlas --check --sample
    uv run --frozen python -m devtools.build_known_best_atlas --check-composites
    uv run --frozen python -m devtools.build_known_best_atlas --row-comparison-svg PATH

Two layers, updated apart. `--update` rewrites the data: the witnesses, the house
renderings, the manifest and the frontier links, all text. `--update-composites` redraws
the two posters and their PNG and PDF exports from the retained witnesses, and is run at
a version bump or on demand, never because the data moved: a poster states the data
commit it was drawn from (`CompositeIdentity`) and may trail the pin until the next
version (`sqpack.release`, rules 4 and 5). `--check-composites` holds the retained
posters to that record without rebuilding anything. A layout change first uses
`--update-composite-records` to refresh only the composite geometry in the manifest and
figure record, refusing changed case facts; commit and re-pin those records before
redrawing the posters.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
import shutil
import struct
import subprocess
import time
import urllib.error
import urllib.request
import zlib
from collections.abc import Callable, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
from datetime import date
from decimal import (
    MAX_EMAX,
    MAX_PREC,
    MIN_EMIN,
    ROUND_CEILING,
    ROUND_HALF_EVEN,
    Decimal,
    localcontext,
)
from fractions import Fraction
from functools import cache
from io import BytesIO
from itertools import combinations, pairwise
from math import isqrt
from pathlib import Path
from tempfile import TemporaryDirectory, mkdtemp
from typing import Any, Literal
from xml.etree import ElementTree as ET

import mpmath as mp
from strif import atomic_output_file

from devtools import (
    atlas_credit_attributions,
    atlas_print_font,
    build_bound_citations,
    build_composite_figure_data,
    poster_credits,
    render_composite_pdf,
)
from devtools import evand_arrangement_houses as evand_houses
from devtools import evand_arrangement_reports as evand_reports
from devtools import flip_regularization as flip
from devtools import gupta_house_links as gupta_houses
from devtools import pictured_source as pictured
from devtools import refinement_house_links as refinement_houses
from devtools import refinement_packets as refinements
from devtools import ryxu_house_links as ryxu_houses
from devtools import squish_followup_packets as squish_followup
from devtools import squish_second_update_house_links as squish_house
from devtools import squish_second_update_packets as squish_second
from devtools import squish_upper_bound_packets as squish_packets
from devtools import upper_bound_houses as adopted_houses
from devtools import upper_bound_packets as packets
from devtools.atlas_legend import AtlasLegendCounts, LegendItem, atlas_legend
from devtools.atlas_orientation import orient_atlas_witness
from devtools.build_composite_figure_data import load_record as load_figure_record
from devtools.flip_regularization import IDENTITY, Pose, orient_polygon
from devtools.result_status import RecentContributions, recent_contributions_by_case
from devtools.rigidity_status import load_context as load_rigidity_context
from sqpack import release, retained_json
from sqpack.field import FieldElement
from sqpack.known_best import (
    ATLAS_SAMPLE_STRIDE,
    KINGBIRD_ATTRIBUTION,
    KINGBIRD_BASE_URL,
    KINGBIRD_LICENSE_STATUS,
    KINGBIRD_RETENTION_POLICY,
    KNOWN_BEST_COMPOSITES,
    KNOWN_BEST_CORPUS,
    RETRIEVED_DATE,
    UNITSQUARE_BASE_URL,
    CompositePlacement,
    CompositeSpec,
    CorpusRange,
    GridTransition,
    PackingSegment,
    catalogue_source_map,
    display_bound_value,
    exact_grid_witness,
    grid_transitions,
    kingbird_derived_witness,
    packet_derived_witness,
    parse_unitsquare_svg,
    rational_integer,
    sampled_numbers,
    unitsquare_witness,
)
from sqpack.release import (
    COMPOSITES_MAY_TRAIL,
    DATA_REVISION,
    INFOGRAPHIC_VERSION,
    commit_date,
    component_version,
    data_pathspec,
    data_revision,
    infographic_edition_at,
    parsed_version,
    validate_release_impacts,
)
from sqpack.render import render_packing_svg
from sqpack.render.color import (
    ANGLE_CLASS_CONTRACT,
    assign_square_colors,
    hex_oklch,
    square_fill_palette,
)
from sqpack.render.model import (
    CheckKind,
    CheckSummary,
    EvidenceTier,
    PackingFrame,
    Point2,
    RenderSpec,
    ScalarSource,
    SquareGeometry,
)
from sqpack.render.numbers import (
    SVG_EMISSION_PRECISION,
    emission_precision,
    format_svg_number,
    scalar_from_decimal,
    scalar_from_exact,
    scalar_from_fraction,
)
from sqpack.render.style import FIRST_PARTY_ACCENT_COLOR, LABEL_MUTED_COLOR, PAPER_THEME
from sqpack.render.svg import (
    PRINT_FONT_MARKER,
    append_metadata,
    append_title_desc,
    element,
    serialize_svg,
    sub,
    svg_tag,
)
from sqpack.witness import (
    check_witness_semantics,
    exact_verify,
    load_witness,
    materialize_exact_witness,
    materialize_witness,
    witness_document,
)
from sqpack.workers import worker_count
from sqpack.yamlio import safe_load

ROOT = Path(__file__).resolve().parent.parent
REPOSITORY_ROOT = ROOT.parent
FRONTIER = ROOT / "frontier"
CATALOGUE = ROOT / "resources/web/kingbird-squares-in-squares.html"
SOURCE_ROOT = ROOT / "resources/web/known-best-packings"
UNITSQUARE_ROOT = SOURCE_ROOT / "unitsquare"
#: The other place a retained UnitSquare rendering lives. The prospective collection
#: retained `n = 103, 105, 110, 131` when it audited `101..324`, and those bytes are not
#: moved into the known-best collection as the corpus widens: they are the same
#: upstream files under the same digest declaration, and moving them would break the
#: prospective builder that also reads them. Which root holds a case is therefore a
#: fact about where it was retained, not about which range it falls in.
PROSPECTIVE_UNITSQUARE_ROOT = ROOT / "resources/web/prospective-packings/unitsquare"
UNITSQUARE_RESULTS = ROOT / "resources/web/unitsquare-release1-2026/results.json"
SOURCE_MANIFEST = SOURCE_ROOT / "sources.json"
WITNESS_ROOT = ROOT / "witnesses/known-best"
KINGBIRD_RAW_ROOT = SOURCE_ROOT / "kingbird"
WITNESS_SCHEMA = ROOT / "witnesses/witness.schema.yaml"
ATLAS_ROOT = ROOT / "atlas/known-best"
RENDER_ROOT = ATLAS_ROOT / "rendering"
MANIFEST = ATLAS_ROOT / "manifest.json"
GENERATOR = "python -m devtools.build_known_best_atlas"
USER_AGENT = "thinking-scratchpad-known-best-atlas/1.0"
#: How a frontier record names the UnitSquare release in `reported_upper_bound`. The
#: record is what selects the source layer, so a case moves onto a UnitSquare rendering
#: by having its bound sourced there, never by being listed in a set of case numbers.
UNITSQUARE_SOURCE_KEY = "[UnitSquare 2026]"
#: The source packets that keep derived facts for a case in place of upstream bytes, by
#: the source key a record's reported upper bound names: a case moves onto a packet's
#: facts, as onto a UnitSquare rendering, by having its bound sourced there.
PACKET_SOURCES = {source.key: source for source in packets.CERTIFIED}
PACKET_KIND = "packet-derived-facts"
SQUISH_SOURCE_KEYS = frozenset(squish_packets.source_key(n) for n in squish_packets.NUMBERS)
#: The report that solved 48 known-best packings to their exact optima (T-098). It moves
#: a case's side by at most 5e-11 and keeps its packing, so the atlas pictures the
#: packing from the source that held the count before (`devtools.pictured_source`, the
#: rule the case pages' "as published" credit reads too).
EXACT_OPTIMA_SOURCE_KEY = pictured.EXACT_OPTIMA_SOURCE_KEY

#: The cases this build covers, end to end: sources, witnesses, house renderings,
#: frontier back-links and manifest entries.
CORPUS: CorpusRange = KNOWN_BEST_CORPUS
#: Every composite drawn from that corpus. One today; the geometry below is computed
#: from each specification rather than written down, so a second is a second entry.
COMPOSITE_SPECS: tuple[CompositeSpec, ...] = KNOWN_BEST_COMPOSITES

SUMMARY_GRID_LEFT = Decimal(60)
SUMMARY_GRID_TOP = Decimal(174)
#: Both arrangements preserve drawing scale while reducing the actual ink gaps.
#: Whole-unit pitches give 43.85 units between outlines (0.8 of 54.85), and
#: 58.5197 units from the deepest caption to the next outline (0.75 of 78.5197).
SUMMARY_COLUMN_PITCH = Decimal(203)
SUMMARY_ROW_PITCH = Decimal(287)
#: The margin either side of the grid. One column pitch is a card plus its gutter, so
#: the trailing gutter falls into the right margin and the two read the same.
SUMMARY_SIDE_MARGIN = SUMMARY_GRID_LEFT
SUMMARY_CARD_WIDTH = Decimal(216)
SUMMARY_CARD_HEIGHT = Decimal(242)
SUMMARY_PACKING_SIZE = Decimal(158)
#: Outline strokes contribute half their width on either side of a box edge.
SUMMARY_CONTAINER_STROKE = Decimal("1.15")
#: Print/PDF unit-square border width at the 8x8 reference grid (`158 / 8 = 19.75` u).
SUMMARY_SQUARE_STROKE = Decimal("0.42")
SUMMARY_SQUARE_STROKE_REFERENCE_GRID = Decimal(8)
#: Ratio of unit-square border width to drawn unit-square side at the 8x8 grid (`42 / 1975`).
SUMMARY_SQUARE_STROKE_RATIO = (
    SUMMARY_SQUARE_STROKE * SUMMARY_SQUARE_STROKE_REFERENCE_GRID / SUMMARY_PACKING_SIZE
)
SUMMARY_OUTLINE_GAP = SUMMARY_COLUMN_PITCH - SUMMARY_PACKING_SIZE - SUMMARY_CONTAINER_STROKE
#: Additional horizontal separation before an inline regular-grid suffix, in drawing units.
POSTER_GRID_GAP = SUMMARY_PACKING_SIZE / 2
#: Outside air surrounds the cards and the all-grid labels, without scaling either.
POSTER_OUTER_MARGIN = Decimal(120)
POSTER_GRID_LEFT = POSTER_OUTER_MARGIN + SUMMARY_SIDE_MARGIN
POSTER_GRID_MARKER_SIZE = "15"
#: Marker ink sits slightly nearer its box than two neighboring box outlines.
POSTER_GRID_MARKER_CLEARANCE_RATIO = Decimal("0.90")
#: One fewer decimal digit in triangle captions, leaving space beside the degree.
POSTER_BOUND_DECIMAL_PLACES = 5
POSTER_BOUND_DEGREE_GAP = Decimal(5)
SUMMARY_PACKING_INSET_X = Decimal(24)
SUMMARY_PACKING_INSET_Y = Decimal(12)
SUMMARY_LABEL_BASELINE = Decimal(203)
SUMMARY_BOUND_BASELINE = Decimal(220)
# The certified floor, one line of house leading under the upper bound. The row pitch
# above carries the extra 17px, so the whitespace between a caption and the packing
# below it is what it always was.
SUMMARY_LOWER_BASELINE = Decimal(237)
SUMMARY_BADGE_SIZE = Decimal(19)
#: Color keys match the adjacent font size, as the square web legend swatches do.
SUMMARY_LEGEND_SWATCH_LEADING = Decimal(1)
#: Air between the bottom of the grid and the first legend row's baseline.
SUMMARY_LEGEND_GAP = Decimal(30)
#: Air between the last legend row and the explainer, which opens the footer block.
SUMMARY_FOOTER_GAP = Decimal(38)
#: Leading inside the footer block: explainer, citations, credit, edition stamp.
SUMMARY_FOOTER_LINE_PITCH = Decimal(27)
#: Air under the last footer line, which is where the canvas ends.
#:
#: These four were 38, 44, 30 and 32 for a three-line footer. The citations line
#: (2026-09-28) was fitted by taking its 27 units out of that air rather than growing the
#: canvas: the canvas size is pinned in `manifest.json` and its schema, which are data
#: under `sqpack.release.DATA_PATHS`, so a taller canvas would have been a data commit
#: and moved the version every artifact prints.
SUMMARY_BOTTOM_MARGIN = Decimal(45)
#: The footer gloss, as runs of (text, italic). The variables are set in italic like
#: the ones on the cards; the shared legend defines `deg` separately.
SUMMARY_EXPLAINER_RUNS = (
    ("s", True),
    ("(", False),
    ("n", True),
    (") is the side of the smallest square holding ", False),
    ("n", True),
    (" unit squares", False),
)
SUMMARY_EXPLAINER = "".join(text for text, _italic in SUMMARY_EXPLAINER_RUNS)
# Cap height as a fraction of font size, used to sit the badges flush with the
# top of the card number rather than on its baseline.
SUMMARY_LABEL_CAP_RATIO = Decimal("0.70")
# One size for every small grey label: the bound, the degree, the legend and the
# credit line, so they cannot drift apart.
SUMMARY_SMALL_SIZE = "14"
# The footer block -- legend, explainer, credit -- reads at arm's length rather
# than beside a packing, so it sits larger than the card labels and takes bold.
# Helvetica has no semibold, so bold is the only heavier face available.
SUMMARY_FOOTER_SIZE = "19"


def _text_width(text: str, size: str) -> Decimal:
    """Advance width in the retained Arial-compatible bold print face."""
    return atlas_print_font.text_width(text, Decimal(size))


def _print_ink_bounds(content: str, size: str) -> tuple[Decimal, Decimal]:
    _left, top, _right, bottom = atlas_print_font.ink_bounds(content, Decimal(size))
    return top, bottom


def _information_text_style(size: str) -> dict[str, str]:
    return {
        "font-family": POSTER_BODY_FONT,
        "font-size": size,
        "font-weight": POSTER_BODY_WEIGHT,
        "fill": "#000000",
    }


SUMMARY_FOOTER_WEIGHT = "700"
SUMMARY_LEGEND_ROW_PITCH = Decimal(28)
# Helvetica offers regular and bold and nothing between, so there is no semibold
# to ask for: the card labels take bold, the only heavier face available, over a
# darker grey. The footer block stays regular so the two do not compete.
SUMMARY_SMALL_WEIGHT = "700"
SUMMARY_SMALL_FILL = "#000000"
# Letters sit on their cap height, math symbols on the math axis, so a single
# baseline cannot center both inside the badge box. Offsets are from the box top.
SUMMARY_BADGE_FONT_SIZE = Decimal(15)
#: Where a math symbol sits in a badge. `=` and `≈` centre on the math axis rather than
#: on the cap line, so they are placed by measurement rather than by the rule below.
SUMMARY_MATH_GLYPH_BASELINE = Decimal(14)
SUMMARY_CREDIT = "Diagram by Joshua Levy with assistance from Claude and Codex"
SUMMARY_REPOSITORY = "github.com/jlevy/squares"
SUMMARY_WEBSITE = "squaremath.org"
#: Where the bounds on the cards are cited, under the explainer and above the credit.
#: The cards print numbers and no sources, so the footer says where the sources are
#: (the owner, 2026-09-28).
SUMMARY_CITATIONS = (
    f"Citations for all results are available in the Squares Project: {SUMMARY_REPOSITORY}"
)
POSTER_CITATIONS = "The Squares Project"
POSTER_DIAGRAM_CREDIT = "Diagram by Joshua Levy"
#: Inline single-line project reference for the minimal 1-100 header and social card.
SUMMARY_PROJECT_REFERENCE = f"{POSTER_CITATIONS} · {SUMMARY_REPOSITORY} · {SUMMARY_WEBSITE}"
#: Centered measure of the minimal 1-100 two-column footer (legend + compact credits).
SUMMARY_FOOTER_WIDTH = Decimal(910)
# Set a step above the other small labels so the URL reads as part of the
# heading block rather than as another footnote.
#: One size for the two lines under the title: the release line and the repository.
SUMMARY_SUBTITLE_SIZE = "26"
SUMMARY_REPOSITORY_SIZE = SUMMARY_SUBTITLE_SIZE
SUMMARY_RELEASE_BASELINE = Decimal(114)
SUMMARY_RELEASE_SIZE = SUMMARY_SUBTITLE_SIZE
SUMMARY_RELEASE_GAP = Decimal(11)
SUMMARY_SUBTITLE_BASELINE = Decimal(148)

#: The title and problem keep their enlarged type. Documentation below the problem
#: uses one smaller type step, preserving card scale and the spacious baselines.
POSTER_INFORMATION_TYPE_SCALE = Decimal(3)
POSTER_TITLE_SIZE = "144"
POSTER_BODY_FONT = atlas_print_font.FAMILY
POSTER_BODY_SIZE = "48"
POSTER_BODY_WEIGHT = "700"
POSTER_BODY_LINE_HEIGHT_RATIO = Decimal("1.50")
POSTER_BODY_LINE_PITCH = Decimal(POSTER_BODY_SIZE) * POSTER_BODY_LINE_HEIGHT_RATIO
# Finite scale keeps the two column edges and their explicit gap exact in Decimal.
POSTER_LEGEND_TYPE_SCALE = (Decimal(POSTER_BODY_SIZE) / Decimal(SUMMARY_FOOTER_SIZE)).quantize(
    Decimal("0.000001"), rounding=ROUND_HALF_EVEN
)
POSTER_PROBLEM_SIZE = "66"
POSTER_PROBLEM_LINE_PITCH = Decimal(POSTER_PROBLEM_SIZE) * POSTER_BODY_LINE_HEIGHT_RATIO
POSTER_INFORMATION_WIDTH = Decimal(2600)
POSTER_INFORMATION_TOP = POSTER_OUTER_MARGIN
POSTER_TITLE_BASELINE = POSTER_INFORMATION_TOP + Decimal(144)
POSTER_LEGEND_BASELINE = POSTER_INFORMATION_TOP + Decimal(660)
POSTER_LEGEND_COLUMN_GAP = Decimal(180)
POSTER_EXPLAINER_BASELINE = POSTER_INFORMATION_TOP + Decimal(360)
POSTER_PACKING_CREDITS_BASELINE = POSTER_INFORMATION_TOP + Decimal(1206)
POSTER_PACKING_CREDITS_LINE_COUNT = 3
POSTER_PACKING_CREDITS_PREFIX = "Best packings due to"
POSTER_PACKING_CREDITS_SECTION_GAP = Decimal(180)
POSTER_PROBLEM = (
    "The square packing problem asks for the side s(n) of the smallest square that can "
    "hold n unit squares, where the squares are free to rotate but cannot overlap"
)
POSTER_EXPLAINER_LINES = (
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
#: The retained italic companion is named explicitly for Quartz's face lookup.
POSTER_ITALIC_FONT = atlas_print_font.ITALIC_FAMILY
# All composite annotations use the retained family. Its bytes are embedded in
# standalone SVGs and provisioned in-process for native PDF/PNG exports.
SUMMARY_FONT = atlas_print_font.FAMILY
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
# The one failure this catches: the committed PNG was exported from an older SVG.
# --check rebuilds the SVG and compares it in full, but nothing otherwise ties the
# export to it, and re-rendering a 25x26in page on every gate run to compare bytes
# costs far more than reading a tEXt chunk. Not a tamper check; a staleness link.
PNG_SOURCE_KEY = b"sqpack-source-svg-sha256"
PNG_RENDER_TIMEOUT_SECONDS = 120


#: The two facts a composite records about itself, as its metadata names them.
IDENTITY_REVISION_KEY = "data-revision"
IDENTITY_DATE_KEY = "data-date"
IDENTITY_VERSION_KEY = render_composite_pdf.SVG_VERSION_KEY
#: Existing baseline drawings predate an explicit semantic-version metadata field.
LEGACY_INFOGRAPHIC_VERSION = render_composite_pdf.LEGACY_INFOGRAPHIC_VERSION


@dataclass(frozen=True)
class CompositeIdentity:
    """What one composite was drawn from: the data commit, and that commit's date.

    A poster is stamped once, when it is drawn, and is not re-stamped when the data
    moves (`sqpack.release`, rule 4). Its visible edition and date are held to this
    record, which the drawing carries in its own metadata, and not to the pin: the
    edition is as it read at this revision, and the date is the day of the data the
    cards show. A poster that travels alone can be traced to its data by
    either. The record is a git revision and a date, nothing a second file has to keep
    in step (`OR-16`).

    It used to be the pin and the release's date. The pin made every data commit rewrite
    eight binaries, and the release's date stood still while the drawing took in results
    registered after it: on 2026-09-30 the posters said "September 28" over cards
    redrawn that morning.
    """

    data_revision: str
    data_date: str
    version: str = LEGACY_INFOGRAPHIC_VERSION

    @property
    def stamp(self) -> str:
        """The footer's last line: the edition as it read at this data revision."""
        return infographic_edition_at(self.data_revision, self.version)

    @property
    def formatted_date(self) -> str:
        """The data's date, written as a reader reads it."""
        day = date.fromisoformat(self.data_date)
        return f"{day:%B} {day.day}, {day.year}"

    @property
    def dateline(self) -> str:
        """The row-major figure's line under the title, dated by its data."""
        return f"Including new results ({self.formatted_date})"

    @property
    def poster_stamp(self) -> str:
        """The triangle's closing line, joining its edition and authoritative data date."""
        return f"{self.formatted_date} · {self.stamp}"

    @property
    def current(self) -> bool:
        """Whether this is the data every page now prints: the pin has not moved on."""
        return self.data_revision == DATA_REVISION

    def problems(self) -> list[str]:
        """What is wrong with the record as written, before git is asked anything."""
        found = []
        try:
            parsed_version(self.version)
        except ValueError as error:
            found.append(str(error))
        if re.fullmatch(r"[0-9a-f]{40}", self.data_revision) is None:
            found.append(f"{IDENTITY_REVISION_KEY} {self.data_revision!r} is not a full commit")
        try:
            date.fromisoformat(self.data_date)
        except ValueError:
            found.append(f"{IDENTITY_DATE_KEY} {self.data_date!r} is not an ISO date")
        return found


@dataclass(frozen=True)
class FrontierCase:
    n: int
    side: str
    path: Path
    text: str
    #: `reported_upper_bound.source_key`, which is how the record says where its number
    #: came from and so which source layer this build has to read.
    reported_source_key: str


@dataclass(frozen=True)
class SourcePlan:
    kind: str
    path: Path
    url: str
    source_n: int
    listed_n: tuple[int, ...]
    upstream_declared_sha256: str | None = None


@dataclass(frozen=True)
class BuiltCase:
    frontier: FrontierCase
    source: SourcePlan
    witness: dict
    witness_text: str
    rendering_text: str


@dataclass(frozen=True)
class RasterExport:
    """One PNG export of a composite, at a whole multiple of the drawing's units.

    ``width`` and ``height`` are computed from the canvas this export was made for
    rather than stored, so a resized canvas moves every export with it and cannot
    leave one behind at the old size.
    """

    path: Path
    scale: int
    role: str
    #: What the manifest calls this export. Named alongside the role rather than
    #: derived from the scale, so two exports of one composite cannot collide on a key.
    manifest_key: str
    #: The composite's canvas, in drawing units. Carried on the export because the
    #: receipt written into the PNG names the size, which is what refuses a raster
    #: drawn against a canvas that has since moved.
    canvas_width: int
    canvas_height: int
    #: Drawing units kept from the top, or None for the whole canvas. A cropped
    #: export keeps the full raster's pixels: shortening the SVG viewport can change
    #: text rasterisation at the crop boundary.
    crop_units: int | None = None

    @property
    def width(self) -> int:
        return self.canvas_width * self.scale

    @property
    def height(self) -> int:
        return (self.crop_units or self.canvas_height) * self.scale

    @property
    def name(self) -> str:
        return f"atlas/known-best/{self.path.name}"


# What each whole-number scale is called, in a drift report and in the manifest. The
# scales themselves are a property of the composite; these are the names, and a
# composite that publishes a third scale names it here rather than being given a
# derived one that could collide with another export's key.
#
# The scales are whole numbers on purpose, and the reason is measured rather than
# aesthetic: a fractional scale puts every edge in the drawing on a fractional pixel
# boundary, so the rasteriser invents an antialiasing shade for each one and PNG loses
# the flat runs it compresses. Rendered from the 1-100 composite, a 4096-pixel-wide
# export (a scale of 4096/2400) carries 48,456 distinct colours in 1,440,555 bytes,
# while its 2x export carries 32,201 in 1,294,115 -- 37% more pixels for 10% fewer
# bytes. The obvious round number is the more expensive one, so it is not used.
#
# 2x rather than 3x because 3x costs 2,150,682 bytes for detail past what the
# 1x preview already resolves, and this is a binary paid for on every clone.
SUMMARY_RASTER_NAMES: dict[int, tuple[str, str]] = {
    1: ("preview", "png_preview"),
    2: ("high-resolution export", "png_high_resolution"),
}
#: The crop is its own export rather than another scale: it is the top of the same
#: drawing, at 1x, and what makes it a card is the viewport rather than the size.
SUMMARY_CARD_NAMES = ("link-preview card", "png_link_preview_card")


def _whole_units(value: Decimal, what: str) -> int:
    """A canvas dimension, refused unless it lands on a whole drawing unit."""
    if value != value.to_integral_value():
        raise ValueError(f"{what} is {value}, which is not a whole number of units")
    return int(value)


@dataclass(frozen=True)
class CompositeSegmentLine:
    """One explicit packing segment on a physical line of a logical square-bound row."""

    numbers: PackingSegment
    kind: Literal["non-grid", "grid"]
    physical_row: int
    left: Decimal
    top: Decimal


@dataclass(frozen=True)
class CompositeCardPosition:
    """Logical identity and physical placement, kept separate when a row wraps."""

    row: int
    column: int
    physical_row: int
    left: Decimal
    top: Decimal
    segment: Literal["non-grid", "grid", "unsegmented"]


@dataclass(frozen=True)
class CompositeCanvas:
    """Place the retained card scale and the common annotation blocks.

    The row-major figure reserves a title band and a bottom information block. The
    triangle places the same annotations in its upper-left whitespace, so only the
    grid's page height includes the information block's content-aware extent.
    """

    spec: CompositeSpec
    #: Resolved only at the triangle renderer boundary. Geometry remains pure; a
    #: partial crop can carry full-row thresholds without reading a canonical file.
    transitions: tuple[GridTransition, ...] = ()

    def with_transitions(self, transitions: Sequence[GridTransition]) -> CompositeCanvas:
        """Bind canonical row segments to this pure placement calculation."""
        rows = [transition.row for transition in transitions]
        if len(set(rows)) != len(rows):
            raise ValueError("a composite cannot have duplicate grid-transition rows")
        selected = tuple(
            transition
            for transition in transitions
            if transition.first_n <= self.spec.last_n and transition.last_n >= self.spec.first_n
        )
        return replace(self, transitions=selected)

    @property
    def physical_columns(self) -> int:
        """Every logical row fits within the complete triangle envelope."""
        return self.spec.columns

    @property
    def row_pitch(self) -> Decimal:
        return SUMMARY_ROW_PITCH

    def _transition(self, row: int) -> GridTransition | None:
        return next(
            (transition for transition in self.transitions if transition.row == row), None
        )

    def _selected_segments(
        self, transition: GridTransition
    ) -> tuple[PackingSegment, PackingSegment]:
        stop = min(transition.last_n, self.spec.last_n) + 1
        first = max(transition.first_n, self.spec.first_n)
        boundary = min(max(transition.grid.first_n, first), stop)
        return PackingSegment(first, boundary), PackingSegment(boundary, stop)

    def _row_origin(self, row: int) -> tuple[int, Decimal]:
        physical_row = row - 1
        return physical_row, self.grid_top + self.row_pitch * physical_row

    @property
    def physical_rows(self) -> int:
        return self.spec.rows

    def segment_lines(self, transition: GridTransition) -> tuple[CompositeSegmentLine, ...]:
        """Keep both selected segments inline, with a common right edge for every row."""
        if not self.information_in_corner:
            raise ValueError("square-bound segments require a triangle composite")
        non_grid, grid = self._selected_segments(transition)
        count = non_grid.count + grid.count
        if not count:
            return ()
        physical_row, top = self._row_origin(transition.row)
        gap = POSTER_GRID_GAP if not non_grid.empty and not grid.empty else Decimal(0)
        left = (
            Decimal(self.width)
            - POSTER_OUTER_MARGIN
            - SUMMARY_CARD_WIDTH
            - SUMMARY_COLUMN_PITCH * (count - 1)
            - gap
        )
        lines = []
        if not non_grid.empty:
            lines.append(CompositeSegmentLine(non_grid, "non-grid", physical_row, left, top))
        if not grid.empty:
            lines.append(
                CompositeSegmentLine(
                    grid,
                    "grid",
                    physical_row,
                    left + SUMMARY_COLUMN_PITCH * non_grid.count + gap,
                    top,
                )
            )
        return tuple(lines)

    def card_position(
        self, n: int, transition: GridTransition | None = None
    ) -> CompositeCardPosition:
        """Resolve one card from explicit segments, retaining its logical coordinates."""
        row, column = self.spec.card_position(n)
        transition = transition or self._transition(row + 1)
        if transition is not None and transition.row != row + 1:
            raise ValueError("a grid transition must belong to the card's square-bound row")
        if self.information_in_corner and transition is not None:
            line = next(
                line for line in self.segment_lines(transition) if n in line.numbers.numbers
            )
            return CompositeCardPosition(
                row,
                column,
                line.physical_row,
                line.left + SUMMARY_COLUMN_PITCH * (n - line.numbers.first_n),
                line.top,
                line.kind,
            )
        left = self.grid_left
        if self.information_in_corner:
            # Synthetic/direct helpers remain file-free. Without retained transitions
            # the selected logical row is right aligned, with no inferred separator.
            row_count = min((row + 1) ** 2, self.spec.last_n) - row**2
            left = (
                Decimal(self.width)
                - POSTER_OUTER_MARGIN
                - SUMMARY_CARD_WIDTH
                - SUMMARY_COLUMN_PITCH * (row_count - 1)
            )
        return CompositeCardPosition(
            row,
            column,
            row,
            left + SUMMARY_COLUMN_PITCH * column,
            self.grid_top + self.row_pitch * row,
            "unsegmented",
        )

    @property
    def width(self) -> int:
        """Outside air around the actual cards, or the legacy row-major pitches."""
        width = (
            self.grid_left
            + SUMMARY_COLUMN_PITCH * (self.physical_columns - 1)
            + POSTER_GRID_GAP
            + SUMMARY_CARD_WIDTH
            + POSTER_OUTER_MARGIN
            if self.information_in_corner
            else SUMMARY_SIDE_MARGIN * 2 + SUMMARY_COLUMN_PITCH * self.spec.columns
        )
        return _whole_units(width, f"{self.spec.stem} width")

    @property
    def information_in_corner(self) -> bool:
        return self.spec.placement == CompositePlacement.square_bound_triangle

    @property
    def grid_left(self) -> Decimal:
        return POSTER_GRID_LEFT if self.information_in_corner else SUMMARY_GRID_LEFT

    @property
    def grid_top(self) -> Decimal:
        return POSTER_OUTER_MARGIN if self.information_in_corner else SUMMARY_GRID_TOP

    def card_left(self, n: int, transition: GridTransition | None = None) -> Decimal:
        """A cell's left edge, with a gap only in a triangle's regular-grid suffix."""
        return self.card_position(n, transition).left

    @property
    def information_right(self) -> Decimal:
        if self.information_in_corner:
            return self.information_left + POSTER_INFORMATION_WIDTH
        return Decimal(self.width) - SUMMARY_SIDE_MARGIN

    @property
    def information_left(self) -> Decimal:
        """Align the corner text with the first drawing of the final, complete row."""
        if self.information_in_corner:
            return self.grid_left + SUMMARY_PACKING_INSET_X
        return self.information_right - POSTER_INFORMATION_WIDTH

    @property
    def grid_bottom(self) -> Decimal:
        """One row pitch below the last row's top."""
        return self.grid_top + self.row_pitch * self.physical_rows

    @property
    def legend_baseline(self) -> Decimal:
        return _information_layout(self).legend_baseline

    @property
    def explainer_baseline(self) -> Decimal | None:
        baselines = _information_layout(self).problem_baselines
        return baselines[0] if baselines else None

    @property
    def header_reference_baseline(self) -> Decimal | None:
        return _information_layout(self).header_reference_baseline

    @property
    def citations_baseline(self) -> Decimal:
        return _information_layout(self).project_baseline

    @property
    def credit_baseline(self) -> Decimal:
        return _information_layout(self).diagram_baseline

    @property
    def stamp_baseline(self) -> Decimal:
        return _information_layout(self).stamp_baseline

    @property
    def website_baseline(self) -> Decimal:
        return _information_layout(self).website_baseline

    @property
    def height(self) -> int:
        bottom = (
            self.grid_top
            + self.row_pitch * (self.physical_rows - 1)
            + SUMMARY_CARD_HEIGHT
            + POSTER_OUTER_MARGIN
            if self.information_in_corner
            else _information_layout(self).bottom + SUMMARY_BOTTOM_MARGIN
        )
        return int(bottom.to_integral_value(rounding=ROUND_CEILING))

    @property
    def svg_path(self) -> Path:
        return ATLAS_ROOT / self.spec.svg_name

    @property
    def rasters(self) -> tuple[RasterExport, ...]:
        """Every PNG of this composite, drawn in one run and from one SVG."""
        exports = [
            RasterExport(
                path=ATLAS_ROOT / self.spec.raster_name(scale),
                scale=scale,
                role=SUMMARY_RASTER_NAMES[scale][0],
                manifest_key=SUMMARY_RASTER_NAMES[scale][1],
                canvas_width=self.width,
                canvas_height=self.height,
            )
            for scale in self.spec.raster_scales
        ]
        if self.spec.card_units is not None:
            role, key = SUMMARY_CARD_NAMES
            exports.append(
                RasterExport(
                    path=ATLAS_ROOT / self.spec.card_png_name,
                    scale=1,
                    role=role,
                    manifest_key=key,
                    canvas_width=self.width,
                    canvas_height=self.height,
                    crop_units=self.spec.card_units,
                )
            )
        return tuple(exports)


#: Every composite this build draws, laid out.
COMPOSITES: tuple[CompositeCanvas, ...] = tuple(
    CompositeCanvas(spec) for spec in COMPOSITE_SPECS
)
#: The published figure, which the explainer names by path and which several tests
#: compare byte for byte. Every composite, this one included, is reached through
#: `COMPOSITES`; a caller that means "the drawings this corpus publishes" reads that,
#: because a set built from this one called the poster an artifact nobody owned.
PRIMARY_COMPOSITE = COMPOSITES[0]

#: What both composites' descriptions say of the drawings their tiles show: the
#: regularization policy's default picture (section 12), credited as its section 7 and
#: section 9, question 16 say, by the credit paragraph `_regularization_lines` writes.
POSTER_REGULARIZATION_PROSE = (
    "A tile draws its packing's regularized view, an exact redrawing of the same packing "
    "at the same side, where that view improves on the packing as published, and the "
    "packing as published elsewhere. The information block gives the compact credit; "
    "metadata records the regularized cases and their complete generator attribution."
)

#: The accessible title and description, per composite. Prose about a particular range
#: is written rather than computed -- nothing spells "one through one hundred" from two
#: integers -- so it is recorded per stem, and a composite with no entry here cannot be
#: rendered rather than being given another figure's words.
SUMMARY_PROSE: dict[str, tuple[str, str]] = {
    "known-best-1-100": (
        "Best known packings of one through one hundred unit squares",
        (
            "A ten-by-ten atlas of the retained best known unit-square packings for "
            "n equals 1 through 100. Each tile is normalized to its own container and "
            "labeled with n, the best known upper bound on the container side and, where "
            "the value is not yet settled, the best proved lower bound beneath it. "
            f"{POSTER_REGULARIZATION_PROSE} "
            "Crimson marks the numeric value of a recent upper or lower bound since "
            "August 2026. Badges mark "
            "which side lengths are proved optimal, and whether a side length is pinned "
            "exactly by a radical or a minimal polynomial rather than only by a decimal. "
            "The black title and inline project reference sit above the grid. "
            "The shared eight-item legend sits below it, followed by the diagram credit, "
            "dated edition, and project reference with repository and website addresses. "
            "Every counted legend item includes the depicted total. "
            "Case numbers are gray; ordinary bounds, relation signs and annotations are "
            "black. Optimality badges keep their usual styling. "
            f"{POSTER_CITATIONS}: {SUMMARY_REPOSITORY} · {SUMMARY_WEBSITE}."
        ),
    ),
    "known-best-1-324": (
        "Best known packings of one through three hundred twenty-four unit squares",
        (
            "A right-aligned triangular poster of the retained best known unit-square "
            "packings for n equals 1 through 324, the whole audited corpus. Row k holds "
            "n equals (k minus 1) squared plus 1 through k squared, ending at the "
            "common right edge. Eighteen complete logical rows end at 324, occupying "
            "eighteen physical lines within a thirty-five-column envelope. "
            "A single-line bottom-to-top k by k GRID label sits nearly one ordinary box gap "
            "left of the first retained regular grid packing "
            "in each row; an extra half-drawing width separates an irregular prefix "
            "from its grid suffix horizontally. All rows retain the same vertical pitch. "
            f"{POSTER_PROBLEM} "
            "A left-aligned information block in the "
            "upper-left corner "
            "contains the title, complete legend and publication details. Each tile is "
            "normalized to its own container and labeled with n, the best known upper "
            "bound on the container side and, where the value is not yet settled, the "
            "best proved lower bound beneath it. "
            f"{POSTER_REGULARIZATION_PROSE} "
            "Crimson marks the numeric value of a recent upper or lower bound since August "
            "2026. Badges mark which side lengths are proved "
            "optimal, and whether a side length is pinned exactly by a radical or a "
            f"minimal polynomial rather than only by a decimal. "
            "Case numbers are gray; the title, "
            "two-line definition, other explanatory "
            "text, relation signs and ordinary bound captions are black. Optimality badges "
            "keep their usual styling. Every counted legend item "
            "includes the depicted total. The same corpus-wide construction, lower-bound "
            "and optimality credit paragraphs name contributors oldest first, "
            "with formalization, verification infrastructure included, credited in one "
            "clause. A compact regularization paragraph credits Squares Project rules "
            "based on Daniel\u2019s regularizer; the regularized case list is retained "
            "in metadata. "
            "Full source and per-case attribution is retained in the SVG metadata. "
            "The diagram credit and dated edition follow. "
            "A blank line precedes the plain project reference, repository and "
            "website addresses. "
            f"{POSTER_CITATIONS}: {SUMMARY_REPOSITORY} · {SUMMARY_WEBSITE}."
        ),
    ),
}


def _encoding_metadata(composite: CompositeSpec) -> dict[str, str]:
    """What this composite does differently from the house encoding, and why.

    Empty for a figure drawn the house way, which is what keeps the published 1-100
    figure's metadata -- and so its bytes -- exactly what it has always been. A
    composite that departs says so in its own drawing rather than only in a document
    beside it, because the drawing is what travels.
    """
    squares = composite.square_count
    records: dict[str, str] = {}
    if not composite.square_data_attributes:
        records["square-data-attributes"] = (
            f"omitted at {squares} squares, about 153 bytes each; every square's hue "
            "index, shade index, full-side contact count, orientation and angle class "
            "is carried per case by atlas/known-best/rendering/n-NNN.svg and by "
            "atlas/known-best/composite-figure.json"
        )
    if composite.square_stroke_shared:
        records["square-stroke"] = (
            f"set once on each card's square group rather than on all {squares} polygons"
        )
    if composite.coordinate_decimals is not None:
        records["square-coordinate-decimals"] = str(composite.coordinate_decimals)
    return records


def _json_text(value: object) -> str:
    return json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def _manifest_text(manifest: object) -> str:
    """The atlas manifest in the retained layout. The source index keeps `_json_text`: it
    lives under `resources/web/`, where an archive's bytes are not re-laid."""
    return retained_json.dumps(manifest, sort_keys=True, ensure_ascii=False)


def _plural(count: int) -> str:
    """The `s` a count of one does not take, so a report reads for either count."""
    return "" if count == 1 else "s"


def _frontier_case(n: int) -> FrontierCase:
    path = FRONTIER / f"n-{n:03d}.md"
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise ValueError(f"{path.name}: missing frontmatter")
    metadata = safe_load(text.split("---\n", 2)[1])
    packing = metadata["packing"]
    if packing["n"] != n:
        raise ValueError(f"{path.name}: frontier identity mismatch")
    reported = packing["reported_upper_bound"]
    return FrontierCase(
        n, str(reported["value"]), path, text, str(reported.get("source_key") or "")
    )


def _unitsquare_source_path(n: int) -> Path:
    """Where one UnitSquare case's rendering is retained, or would be fetched to.

    Resolved by looking rather than by range, so widening the corpus moves no bytes and
    re-spells no boundary. Two roots holding the same file is a refusal, because which
    copy is authoritative would otherwise be settled by the order they are listed in.
    Neither holding it is not: `--fetch` acquires an unretained rendering, and this
    collection's own root is where it lands.
    """
    filename = f"n{n:03d}.svg"
    found = [
        root / filename
        for root in (UNITSQUARE_ROOT, PROSPECTIVE_UNITSQUARE_ROOT)
        if (root / filename).is_file()
    ]
    if len(found) > 1:
        where = " and ".join(_relative(path) for path in found)
        raise ValueError(f"n={n}: retained UnitSquare rendering is ambiguous, in {where}")
    return found[0] if found else UNITSQUARE_ROOT / filename


def pictured_source_key(case: FrontierCase) -> str:
    """The source whose geometry the atlas reads for a case (`devtools.pictured_source`):
    the record's own, except where an exact optimum of a packing reports the side and its
    finder's source holds the pose."""
    return pictured.pictured_source_key(case.n, case.reported_source_key)


def _source_plan(
    case: FrontierCase,
    catalogue: dict[int, tuple[str, int, tuple[int, ...]]],
    unitsquare_svg_digests: dict[int, str],
) -> SourcePlan:
    integer_side = rational_integer(case.side)
    if integer_side is not None and integer_side * integer_side >= case.n:
        return SourcePlan("exact-grid", case.path, "", case.n, (case.n,))
    if pictured_source_key(case) == UNITSQUARE_SOURCE_KEY:
        # A record naming the release that the release does not carry is a refusal
        # rather than a fall-through to the catalogue: falling through would quietly
        # source a case from Kingbird whose own record says it came from elsewhere.
        upstream_digest = unitsquare_svg_digests.get(case.n)
        if upstream_digest is None:
            raise ValueError(f"n={case.n}: UnitSquare release omits its SVG digest")
        path = _unitsquare_source_path(case.n)
        return SourcePlan(
            "unitsquare-rendering",
            path,
            f"{UNITSQUARE_BASE_URL}/{path.name}",
            case.n,
            (case.n,),
            upstream_digest,
        )
    pictured = pictured_source_key(case)
    modern = _adopted_plan(case, pictured) or _modern_packet_plan(case, pictured)
    if modern is not None:
        return modern
    if pictured in SQUISH_SOURCE_KEYS:
        path = squish_packets.fact_path(case.n)
        if (
            case.n not in squish_packets.NUMBERS
            or pictured != squish_packets.source_key(case.n)
            or not path.is_file()
        ):
            raise ValueError(f"n={case.n}: {pictured} retains no facts for this case")
        return SourcePlan(
            PACKET_KIND, path, squish_packets.source_url(case.n), case.n, (case.n,)
        )
    packet = PACKET_SOURCES.get(pictured)
    if packet is not None:
        # As for the release: a record naming a packet that holds no facts for its `n`
        # is a refusal, never a fall-through to the catalogue.
        upstream = packets.cases(packet).get(case.n)
        if upstream is None or not packet.fact(case.n).is_file():
            raise ValueError(f"n={case.n}: {packet.key} retains no facts for this case")
        return SourcePlan(
            PACKET_KIND,
            packet.fact(case.n),
            packet.blob_url(str(upstream["file"])),
            case.n,
            (case.n,),
        )
    return _catalogue_source_plan(case, catalogue)


def _adopted(case: FrontierCase, pictured: str) -> bool:
    """Whether the case's house is one `upper_bound_houses` adopted and draws."""
    return (
        case.n in adopted_houses.ADOPTED and pictured == adopted_houses.source_for(case.n).key
    )


def _adopted_plan(case: FrontierCase, pictured: str) -> SourcePlan | None:
    """The plan of a house `upper_bound_houses` adopted: its certificate's retained file."""
    if not _adopted(case, pictured):
        return None
    origin = adopted_houses.source_for(case.n).origin(case.n)
    return SourcePlan(PACKET_KIND, origin.path, origin.url, case.n, (case.n,))


def _modern_packet_plan(case: FrontierCase, pictured: str) -> SourcePlan | None:
    if pictured == gupta_houses.reports.SOURCE_KEY:
        if case.n not in gupta_houses.NUMBERS:
            raise ValueError("Gupta source selected outside its improving roster")
        gupta_houses.reports.read_fact(case.n)
        source = gupta_houses.reports.source_pins()[case.n]["certificate"]
        return SourcePlan(
            PACKET_KIND,
            gupta_houses.reports.fact_path(),
            f"{gupta_houses.reports.SOURCE}/blob/{gupta_houses.reports.REVISION}/{source}",
            case.n,
            (case.n,),
        )
    if pictured == ryxu_houses.SOURCE_KEY:
        if case.n not in ryxu_houses.NUMBERS:
            raise ValueError("ry-xu source selected outside its improving roster")
        path = (
            ryxu_houses.radical.fact_path() if case.n == 51 else ryxu_houses.reports.fact_path()
        )
        if not path.is_file():
            raise ValueError("selected ry-xu source facts are absent")
        return SourcePlan(PACKET_KIND, path, ryxu_houses.source_url(case.n), case.n, (case.n,))
    if pictured == evand_reports.SOURCE_KEY:
        evand_reports.read_fact(case.n)
        return SourcePlan(
            PACKET_KIND,
            evand_reports.fact_path(),
            f"{evand_reports.SOURCE}/blob/{evand_reports.REVISION}/{evand_reports.source_path(case.n)}",
            case.n,
            (case.n,),
        )
    for source in refinements.SOURCES.values():
        if pictured == source.key:
            path = refinements.fact_path(source, case.n)
            if not path.is_file():
                raise ValueError(f"n={case.n}: refinement source facts are missing")
            return SourcePlan(PACKET_KIND, path, source.url(case.n), case.n, (case.n,))
    for update in (squish_second, squish_followup):
        if pictured == update.SOURCE_KEY:
            if case.n not in update.NUMBERS or (update is squish_followup and case.n == 153):
                raise ValueError(f"n={case.n}: {pictured} retains no new packing for this case")
            path = update.fact_path(case.n)
            if not path.is_file():
                raise ValueError(f"n={case.n}: {pictured} retains no facts for this case")
            return SourcePlan(PACKET_KIND, path, update.source_url(case.n), case.n, (case.n,))
    return None


def _catalogue_source_plan(
    case: FrontierCase, catalogue: dict[int, tuple[str, int, tuple[int, ...]]]
) -> SourcePlan:
    if case.n not in catalogue:
        raise ValueError(f"n={case.n}: non-grid frontier value has no catalogue geometry")
    filename, source_n, listed_n = catalogue[case.n]
    return SourcePlan(
        "kingbird-derived-facts",
        WITNESS_ROOT / f"n-{case.n:03d}.yaml",
        f"{KINGBIRD_BASE_URL}/{filename}",
        source_n,
        listed_n,
    )


def clear_build_caches() -> None:
    """Drop the memoized source plans and built cases.

    source_plans() reads the module-level source roots, so a caller that repoints
    one -- the negative controls do, to corrupt a retained SVG on purpose -- would
    otherwise read or leave a plan set built against the other root. _BUILT is keyed
    on worker count and n, and _expected_outputs on worker count; neither is keyed
    on the plan, so both are cleared with it. _build_case() is keyed on the plan itself, which
    carries the source path and its declared digest, so a corrupted source is a
    different key and cannot collide with the real one.
    """
    source_plans.cache_clear()
    _BUILT.clear()
    _expected_outputs.cache_clear()
    _regularized_tiles.cache_clear()


@cache
def source_plans() -> dict[int, SourcePlan]:
    catalogue = catalogue_source_map(CATALOGUE, first_n=CORPUS.first_n, last_n=CORPUS.last_n)
    release = json.loads(UNITSQUARE_RESULTS.read_text(encoding="utf-8"))
    unitsquare_svg_digests = {
        int(record["n"]): str(record["svg_sha256"]) for record in release["results"]
    }
    return {
        n: _source_plan(_frontier_case(n), catalogue, unitsquare_svg_digests)
        for n in CORPUS.numbers
    }


def _check_upstream_svg_digest(plan: SourcePlan, content: bytes) -> None:
    expected = plan.upstream_declared_sha256
    if plan.kind != "unitsquare-rendering" or expected is None:
        raise ValueError(f"n={plan.source_n}: UnitSquare SVG digest declaration is missing")
    if hashlib.sha256(content).hexdigest() != expected:
        raise ValueError(
            f"n={plan.source_n}: retained UnitSquare SVG differs from the "
            "upstream-declared SVG SHA-256"
        )


def _fetch_one(plan: SourcePlan, *, refresh: bool) -> str:
    if plan.kind == "exact-grid":
        return "grid"
    if plan.kind in {"kingbird-derived-facts", PACKET_KIND}:
        if not plan.path.is_file():
            raise FileNotFoundError(
                f"retained derived facts are missing: {_relative(plan.path)}"
            )
        return "derived"
    if plan.path.is_file() and not refresh:
        _check_upstream_svg_digest(plan, plan.path.read_bytes())
        return "retained"
    request = urllib.request.Request(plan.url, headers={"User-Agent": USER_AGENT})
    last_error: Exception | None = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                content = response.read()
        except (OSError, urllib.error.HTTPError, urllib.error.URLError) as error:
            last_error = error
            if attempt < 2:
                time.sleep(2**attempt)
        else:
            if b"<svg" not in content[:100_000]:
                raise ValueError(f"upstream response is not SVG: {plan.url}")
            _check_upstream_svg_digest(plan, content)
            plan.path.parent.mkdir(parents=True, exist_ok=True)
            with atomic_output_file(plan.path) as temporary:
                temporary.write_bytes(content)
            return "fetched"
    raise RuntimeError(f"failed to fetch {plan.url}: {last_error}")


def fetch_sources(*, refresh: bool) -> None:
    plans = source_plans()
    unique = {plan.path: plan for plan in plans.values() if plan.kind == "unitsquare-rendering"}
    counts = {"fetched": 0, "retained": 0}
    for index, plan in enumerate(sorted(unique.values(), key=lambda item: item.url), start=1):
        result = _fetch_one(plan, refresh=refresh)
        counts[result] += 1
        print(f"  [{index:02d}/{len(unique):02d}] {result:8} {plan.path.name}")
        if result == "fetched":
            time.sleep(0.15)
    print(f"sources ready: {counts['fetched']} fetched, {counts['retained']} retained")


def _relative(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def _adopted_source_row(n: int, plan: SourcePlan) -> dict | None:
    """The source-index row of a house `upper_bound_houses` adopted, as its origin states it."""
    if n not in adopted_houses.ADOPTED:
        return None
    origin = adopted_houses.source_for(n).origin(n)
    if (origin.path, origin.url) != (plan.path, plan.url):
        return None
    return {
        "attribution": f"{origin.author}, {plan.url} at {origin.revision}",
        "kind": plan.kind,
        "license_status": origin.licence_status,
        "listed_n": list(plan.listed_n),
        "n": n,
        "path": _relative(plan.path),
        "raw_asset_retained": origin.raw_asset_retained,
        "retention_policy": origin.retention_policy,
        "retrieved": origin.retrieved,
        "source_n": plan.source_n,
        "url": plan.url,
    }


def _source_index(plans: dict[int, SourcePlan]) -> dict:
    sources = []
    for n, plan in sorted(plans.items()):
        if plan.kind == "exact-grid":
            continue
        if plan.kind == "kingbird-derived-facts":
            retained = load_witness(plan.path, fallback_schema=WITNESS_SCHEMA)
            revision = _retained_revision(retained)
            sources.append(
                {
                    "attribution": KINGBIRD_ATTRIBUTION,
                    "kind": plan.kind,
                    "license_status": KINGBIRD_LICENSE_STATUS,
                    "listed_n": list(plan.listed_n),
                    "n": n,
                    "raw_asset_retained": False,
                    "retention_policy": KINGBIRD_RETENTION_POLICY,
                    "retrieved": _retained_retrieval(retained),
                    **({"revision": revision} if revision is not None else {}),
                    "source_n": plan.source_n,
                    "url": plan.url,
                }
            )
            continue
        if plan.kind == PACKET_KIND:
            adopted = _adopted_source_row(n, plan)
            if adopted is not None:
                sources.append(adopted)
                continue
            refinement = _refinement_source(n, plan.path)
            layer = _squish_layer(n, plan.path)
            if plan.path == gupta_houses.reports.fact_path():
                attribution = (
                    f"Siddharth Gupta after Nate Chaoweeraprasit and Evan Daniel, "
                    f"{plan.url} at {gupta_houses.reports.REVISION}"
                )
                retrieved = "2026-10-08"
            elif n in ryxu_houses.NUMBERS and plan.url == ryxu_houses.source_url(n):
                attribution = f"ry-xu, {plan.url} at {ryxu_houses.reports.REVISION}"
                retrieved = ryxu_houses.RETRIEVED
            elif plan.path == evand_reports.fact_path() and n in evand_reports.NUMBERS:
                attribution = f"Evan Daniel, {plan.url} at {evand_reports.REVISION}"
                retrieved = "2026-10-07"
            elif refinement is not None:
                attribution = (
                    f"Seth Rehwaldt after Francisco Couzo, {plan.url} at {refinement.revision}"
                )
                retrieved = "2026-10-08"
            elif layer is not None:
                author = squish_packets.AUTHOR
                revision = (
                    "issuecomment-6031977107"
                    if layer is squish_packets and n == 153
                    else layer.REVISION
                )
                attribution = f"{author}, {plan.url} at {revision}"
                retrieved = layer.RETRIEVED
            else:
                packet = next(
                    item for item in packets.CERTIFIED if plan.path.is_relative_to(item.facts)
                )
                attribution = f"{packet.author}, {packet.url} at {packet.revision}"
                retrieved = packet.retrieved
            sources.append(
                {
                    "attribution": attribution,
                    "kind": plan.kind,
                    "license_status": (
                        "MIT"
                        if plan.path == evand_reports.fact_path()
                        else "no-licence-published"
                    ),
                    "listed_n": list(plan.listed_n),
                    "n": n,
                    "path": _relative(plan.path),
                    # True where the row's `path` holds the upstream file named by `url`
                    # byte for byte, as Xu's complete certificate texts are; Xu's
                    # n = 51 record is a canonical extraction, so it stays derived.
                    "raw_asset_retained": plan.path
                    in (
                        evand_reports.fact_path(),
                        ryxu_houses.reports.fact_path(),
                        gupta_houses.reports.fact_path(),
                    ),
                    "retention_policy": (
                        "Complete source certificates and MIT licences retained unchanged."
                        if plan.path == evand_reports.fact_path()
                        else (
                            "Complete factual certificate text retained losslessly; "
                            "no upstream program or prose is copied."
                            if plan.path == ryxu_houses.reports.fact_path()
                            else (
                                "Complete factual certificates/comparators retained "
                                "losslessly; unlicensed programs/prose are hash-pinned."
                                if plan.path == gupta_houses.reports.fact_path()
                                else KINGBIRD_RETENTION_POLICY
                            )
                        )
                    ),
                    "retrieved": retrieved,
                    "source_n": plan.source_n,
                    "url": plan.url,
                }
            )
            continue
        if not plan.path.is_file():
            raise FileNotFoundError(f"retained source is missing: {_relative(plan.path)}")
        content = plan.path.read_bytes()
        _check_upstream_svg_digest(plan, content)
        sources.append(
            {
                "bytes": len(content),
                "kind": plan.kind,
                "listed_n": list(plan.listed_n),
                "n": n,
                "path": _relative(plan.path),
                "raw_asset_retained": True,
                "retrieved": RETRIEVED_DATE,
                "source_n": plan.source_n,
                "upstream_declared_sha256": plan.upstream_declared_sha256,
                "url": plan.url,
            }
        )
    return {
        "contract": "packing.squares:KnownBestSourceInventory/v1",
        "retrieved": RETRIEVED_DATE,
        "sources": sources,
    }


def _side_text(witness: Mapping[str, Any]) -> str:
    """The witness's side as a number `_assert_side_matches` reads: its rational literal, or
    an algebraic house's side in its field, as a 60-place decimal (`upper_bound_houses`)."""
    if witness["scalar"]["kind"] != "algebraic-number-field":
        return str(witness["side"])
    _squares, side = materialize_exact_witness(witness)
    return side.field.decimal(side, 60)


def _assert_side_matches(case: FrontierCase, actual: str) -> None:
    with mp.workdps(120):
        difference = abs(mp.mpf(case.side) - mp.mpf(actual))
        tolerance = max(mp.mpf("1e-8"), abs(mp.mpf(case.side)) * mp.mpf("1e-12"))
    if difference > tolerance:
        raise ValueError(
            f"n={case.n}: source side {actual} disagrees with frontier {case.side}"
        )


def _retained_retrieval(retained: Mapping[str, Any]) -> str:
    """When the retained derived facts were read from the catalogue.

    `devtools.derive_kingbird_facts` dates each witness by the pass that read its SVG, so
    a count refreshed from a later capture keeps that later date; the corpus-wide
    `RETRIEVED_DATE` is only the fallback for a witness that records none.
    """
    source = retained.get("source")
    recorded = source.get("retrieved") if isinstance(source, Mapping) else None
    return str(recorded) if recorded else RETRIEVED_DATE


def _retained_revision(retained: Mapping[str, Any], field: str = "revision") -> str | None:
    """The third party's pinned parse the retained facts were read from, if any.

    `devtools.derive_kingbird_facts --from-parse` records it for a count whose SVG this
    repository could not fetch, with the parse file's digest as `revision_sha256`; a
    witness read from the SVG itself records neither, and a rebuild keeps whatever the
    retained witness says.
    """
    source = retained.get("source")
    recorded = source.get(field) if isinstance(source, Mapping) else None
    return str(recorded) if recorded else None


def _squish_layer(n: int, path: Path) -> Any | None:
    """Choose an immutable revision by its canonical fact path and exact roster."""
    for layer in (squish_second, squish_followup, squish_packets):
        if n in layer.NUMBERS and path == layer.fact_path(n):
            return layer
    return None


def _refinement_source(n: int, path: Path) -> refinements.Source | None:
    for source in refinements.SOURCES.values():
        if n in source.numbers and path == refinements.fact_path(source, n):
            return source
    return None


def _build_witness(case: FrontierCase, plan: SourcePlan) -> dict:
    frontier_path = _relative(case.path)
    if plan.kind == "exact-grid":
        side = rational_integer(case.side)
        if side is None:
            raise ValueError(f"n={case.n}: grid plan has noninteger side")
        return exact_grid_witness(case.n, side, frontier_path=frontier_path)
    try:
        if plan.kind == "kingbird-derived-facts":
            retained = load_witness(plan.path, fallback_schema=WITNESS_SCHEMA)
            _assert_side_matches(case, str(retained["side"]))
            return kingbird_derived_witness(
                case.n,
                retained,
                source_n=plan.source_n,
                source_path=_relative(SOURCE_MANIFEST),
                source_url=plan.url,
                retrieved=_retained_retrieval(retained),
                revision=_retained_revision(retained),
                revision_sha256=_retained_revision(retained, "revision_sha256"),
            )
        if plan.kind == PACKET_KIND:
            refinement = _refinement_source(case.n, plan.path)
            if _adopted(case, pictured_source_key(case)):
                witness = adopted_houses.build_witness(case.n)
                _assert_side_matches(case, _side_text(witness))
            elif pictured_source_key(case) == gupta_houses.reports.SOURCE_KEY:
                witness = _gupta_derived_witness(case)
            elif pictured_source_key(case) == ryxu_houses.SOURCE_KEY:
                witness = _ryxu_derived_witness(case)
            elif plan.path == evand_reports.fact_path() and case.n in evand_reports.NUMBERS:
                witness = evand_houses.build_witness(case.n)
                _assert_side_matches(case, str(witness["side"]))
            elif refinement is not None:
                witness = _refinement_derived_witness(case, refinement)
            else:
                witness = None
            if witness is not None:
                return witness
            if _squish_layer(case.n, plan.path) is not None:
                return _squish_derived_witness(case, plan)
            retained = load_witness(plan.path, fallback_schema=WITNESS_SCHEMA)
            _assert_side_matches(case, str(retained["side"]))
            pictured = pictured_source_key(case)
            return packet_derived_witness(
                case.n,
                retained,
                source_key=pictured,
                source_path=_relative(plan.path),
                retrieved=PACKET_SOURCES[pictured].retrieved,
            )
        source_text = plan.path.read_text(encoding="utf-8")
        source_path = _relative(plan.path)
        geometry = parse_unitsquare_svg(source_text, expected_n=case.n)
        _assert_side_matches(case, geometry.side)
        return unitsquare_witness(
            case.n,
            geometry,
            source_path=source_path,
            source_url=plan.url,
        )
    except (ValueError, TypeError) as error:
        raise ValueError(f"n={case.n} from {_relative(plan.path)}: {error}") from error


def _gupta_derived_witness(case: FrontierCase) -> dict:
    certificate = gupta_houses.reports.read_fact(case.n)
    if case.side != gupta_houses.reports.legacy.ceiling_decimal(certificate.side, 16):
        raise ValueError("current Gupta side differs from complete source bound")
    return gupta_houses.build_witness(case.n)


def _ryxu_derived_witness(case: FrontierCase) -> dict:
    if case.side != ryxu_houses.bound(case.n)["value"]:
        raise ValueError("current ry-xu side differs from complete source bound")
    return ryxu_houses.expected_witness(case.n)


def _refinement_derived_witness(case: FrontierCase, source: refinements.Source) -> dict:
    facts = refinements.read_fact(source, case.n)
    if Fraction(case.side) != Fraction(facts["side"]):
        raise ValueError("refinement exact side differs from its current case")
    witness = refinements.to_witness(source, case.n)
    witness["id"] = f"W-known-best-n{case.n:03d}"
    result, report = exact_verify(witness)
    if not report.valid or result["verification_passed"] is not True:
        raise ValueError("refinement drawing failed complete exact feasibility")
    witness["claim"]["coordinate_provenance"] = "verified"
    witness["claim"]["limitations"] = (
        "Exact rational corners from the retained centered source, checked "
        "with exact predicates at the full rational side. Drawing feasibility "
        "does not assign the imported result's confirmation rung. No optimality, "
        "rigidity or human oversight claim."
    )
    witness["certificate"] = {
        "kind": "exact-rational-sat",
        "replay": (
            f"uv run --frozen packing-witness verify witnesses/known-best/n-{case.n:03d}.yaml"
        ),
        "result": result,
    }
    return witness


def _squish_derived_witness(case: FrontierCase, plan: SourcePlan) -> dict:
    """Check exact half-angle facts before the atlas asserts coordinate feasibility.

    The source's finite decimal is a display value; the exact side and corners decide
    feasibility. This check establishes the drawing's geometry, while confirmation of
    the imported result remains the frontier record's separate evidence lane.
    """
    layer = _squish_layer(case.n, plan.path)
    if layer is None:
        raise ValueError("source plan names no retained SQUISH revision")
    fact = layer.read_fact(case.n)
    if layer is not squish_packets:
        if case.side != squish_followup.display(fact["side"]):
            raise ValueError("source display disagrees with the prescribed update ceiling")
    else:
        normalized_side = squish_packets.verified_value(
            Fraction(fact["side"]), fact["printed_side"]
        )
        if Fraction(case.side) not in {
            Fraction(fact["printed_side"]),
            Fraction(normalized_side),
        }:
            raise ValueError("source display disagrees with the reported frontier side")
    if fact["n"] != case.n or len(fact["squares"]) != case.n:
        raise ValueError("derived facts do not contain the requested square count")
    witness = squish_packets.to_witness(fact)
    witness["id"] = f"W-known-best-n{case.n:03d}"
    result, report = exact_verify(witness)
    if not report.valid or not result["verification_passed"]:
        detail = report.failures[0] if report.failures else "unknown failure"
        raise ValueError(f"exact feasibility check failed: {detail}")
    witness["claim"]["limitations"] = (
        "Exact rational corners derived from retained SQUISH center/half-angle facts, "
        "checked with exact predicates at the source's exact rational side. The SVG "
        "rounds only for visualization. Verifies this upper-bound construction, not "
        "optimality or confirmation of the imported result in the frontier register. "
        "The source publishes no licence, so only derived geometry and attributed "
        "metadata are retained; this conservative retention policy is not a legal "
        "conclusion."
    )
    witness["source"] = {
        "key": pictured_source_key(case),
        "path": _relative(plan.path),
        "url": plan.url,
        "retrieved": layer.RETRIEVED,
        "revision": (
            "issuecomment-6031977107"
            if layer is squish_packets and case.n == 153
            else layer.REVISION
        ),
    }
    witness["certificate"] = {
        "kind": "exact-rational-sat",
        "replay": (
            f"uv run --frozen packing-witness verify witnesses/known-best/n-{case.n:03d}.yaml"
        ),
        "result": result,
    }
    return witness


def _projection_text(value: object, digits: int = 70) -> str:
    return str(
        mp.nstr(
            value,
            digits,
            strip_zeros=True,
            min_fixed=-10_000,
            max_fixed=10_000,
        )
    )


def _scalar(value: str, *, rational: bool):
    return scalar_from_fraction(Fraction(value)) if rational else scalar_from_decimal(value)


def _exact_frame_geometry(witness: dict, pose: Pose = IDENTITY):
    corners, side = materialize_exact_witness(witness)
    if not pose.identity:
        corners = [orient_polygon(pose, square, side) for square in corners]

    def scalar(value):
        if isinstance(value, Fraction):
            return scalar_from_fraction(value)
        if not isinstance(value, FieldElement):
            raise TypeError("exact presentation requires a rational or field scalar")
        source = json.dumps(
            {"field": witness["scalar"], "coefficients": [str(c) for c in value.coeffs]},
            sort_keys=True,
            separators=(",", ":"),
        )
        # This decimal is a drawing projection. The source identity retains the entire
        # field/root declaration and reduced exact coefficients, including the side.
        return scalar_from_exact(source, value.field.decimal(value, 40))

    return scalar(side), [[(scalar(x), scalar(y)) for x, y in square] for square in corners]


@dataclass(frozen=True, slots=True)
class _DecimalText:
    """A decimal coordinate as its frame spells it, for `Pose.point`. `side - v` is exact
    and spelled as `_projection_text` spells a projection; a coordinate a pose only moves
    comes back as the same object, so it keeps the spelling an unposed frame gives it."""

    text: str

    def __sub__(self, other: _DecimalText) -> _DecimalText:
        # A difference of two decimals is a decimal, so this precision never rounds it;
        # it is the decimal module's documented setting for unrounded arithmetic.
        with localcontext(prec=MAX_PREC, Emax=MAX_EMAX, Emin=MIN_EMIN):
            difference = Decimal(self.text) - Decimal(other.text)
        return _DecimalText(_fixed_point_text(difference))


def _fixed_point_text(value: Decimal) -> str:
    """Fixed point with trailing zeros dropped and at least one fractional digit, the
    spelling `_projection_text` gives a projection."""
    if value.is_zero():
        return "0.0"
    text = format(value, "f")
    if "." not in text:
        return f"{text}.0"
    text = text.rstrip("0")
    return f"{text}0" if text.endswith(".") else text


def _decimal_frame_texts(witness: dict, pose: Pose) -> tuple[str, list[list[tuple[str, str]]]]:
    """A decimal witness's side and corners as the frame spells them: a corners witness's
    own decimals, else the 80-digit projection of its representation. A pose maps them
    exactly (`_DecimalText`)."""
    side = str(witness["side"])
    if witness["representation"] == "corners":
        squares = [
            [(str(x), str(y)) for x, y in square["corners"]] for square in witness["squares"]
        ]
    else:
        projected, _projected_side = materialize_witness(witness, digits=80)
        squares = [
            [(_projection_text(x), _projection_text(y)) for x, y in square]
            for square in projected
        ]
    if pose.identity:
        return side, squares
    bound = _DecimalText(side)
    return side, [
        [
            (x.text, y.text)
            for x, y in orient_polygon(
                pose, [(_DecimalText(x), _DecimalText(y)) for x, y in square], bound
            )
        ]
        for square in squares
    ]


def frame_from_witness(witness: dict, *, pose: Pose = IDENTITY) -> PackingFrame:
    """A witness's house frame. `pose`, a composite card's flip regularization
    (`tile_frame`), maps the corners exactly, each in its own arithmetic, before any
    scalar is made; every other reader keeps the witness in its source's pose, the
    default, `IDENTITY`."""
    if witness["scalar"]["kind"] in {"rational", "algebraic-number-field"}:
        side, source_squares = _exact_frame_geometry(witness, pose)
    else:
        side_text, texts = _decimal_frame_texts(witness, pose)
        side = scalar_from_decimal(side_text)
        source_squares = [
            [(scalar_from_decimal(x), scalar_from_decimal(y)) for x, y in square]
            for square in texts
        ]
    squares = tuple(
        SquareGeometry(
            square_id=f"square-{index:03d}",
            corners=tuple(Point2(x, y) for x, y in corners),
            label=str(index),
        )
        for index, corners in enumerate(source_squares, start=1)
    )
    claim = witness["claim"]
    # The tier states what this drawn packing establishes, which is exactly what
    # coordinate_provenance answers: exact coordinates make the frame a certified
    # upper bound, checked decimals make it numerically checked. Optimality is not
    # on this ladder and is not readable from a witness; a figure that wants to say
    # "proved" reads packing.status from frontier/n-NNN.md instead.
    if claim["coordinate_provenance"] == "verified":
        evidence = EvidenceTier.CERTIFIED_UPPER_BOUND
        check = CheckSummary(
            passed=True,
            kind=CheckKind.FORMAL,
            method=str(claim["method"]),
            detail=str(claim["limitations"]),
        )
    else:
        result = witness.get("certificate", {}).get("result", {})
        if not result.get("check_passed"):
            raise ValueError(f"{witness['id']}: numerical receipt is absent or failed")
        precision = claim["precision"]
        evidence = EvidenceTier.NUMERICALLY_CHECKED
        check = CheckSummary(
            passed=True,
            kind=CheckKind.NUMERICAL,
            method=str(claim["method"]),
            arithmetic="mpmath arbitrary precision",
            precision=f"{precision['decimal_digits']} decimal digits",
            rounding=str(precision["rounding"]),
            tolerance=str(claim["tolerance"]),
            detail=str(claim["limitations"]),
        )
    source = witness.get("source", {})
    return PackingFrame(
        container_side=side,
        squares=squares,
        evidence=evidence,
        check=check,
        label=f"n={witness['n']} known best",
        source_id=str(witness["id"]),
        source_url=str(source.get("url", "")),
    )


def side_from_witness(witness: dict) -> ScalarSource:
    """The enclosing side `frame_from_witness` gives a witness's frame, for a reader
    that wants no square: the same reading of the scalar declaration, the side and the
    claim, with no corner made. A frame's side is read from the witness's `side` and
    `scalar` alone, so this is that frame's `container_side`, without the tens of
    milliseconds a witness's corners cost to materialize and project."""
    return frame_from_witness({**witness, "squares": []}).container_side


def _render(witness: dict) -> str:
    n = witness["n"]
    return render_packing_svg(
        frame_from_witness(witness),
        spec=RenderSpec(
            overlays=frozenset(),
            title=f"Known-best packing of {n} unit squares",
            description=(
                f"The retained known-best n={n} construction, normalized to Witness/v2 "
                "and rendered with the repository's deterministic house renderer."
            ),
        ),
    )


def _summary_coordinate(value: Decimal, decimals: int | None) -> str:
    """One emitted coordinate, at the composite's declared rounding.

    `decimals` is None for the house encoding, which emits whatever the projection and
    the pinned `SVG_EMISSION_PRECISION` produce -- 28 significant digits for a source
    that carries them. A composite that declares a rounding gets it here, explicitly and
    from its own specification: `D-359` is about a precision that came from wherever the
    process had been left, and a figure that rounds on purpose is the opposite of that.
    """
    if decimals is not None:
        value = value.quantize(Decimal(1).scaleb(-decimals), rounding=ROUND_HALF_EVEN)
    return format_svg_number(value)


def _summary_points(
    square: SquareGeometry,
    *,
    container_side: Decimal,
    x: Decimal,
    y: Decimal,
    scale: Decimal,
    decimals: int | None = None,
) -> str:
    return " ".join(
        (
            f"{_summary_coordinate(x + point.x.projected * scale, decimals)},"
            f"{_summary_coordinate(y + (container_side - point.y.projected) * scale, decimals)}"
        )
        for point in square.corners
    )


def _poster_grid_transitions(canvas: CompositeCanvas) -> tuple[GridTransition, ...]:
    """Resolve the full retained corpus before selecting a triangle, including a crop.

    The shared contract requires complete square-bound rows. A partial drawing must
    therefore resolve against the complete canonical manifest, not its selected cases.
    Row-major figures and generic geometry readers never enter this preflight.
    """
    if not canvas.information_in_corner:
        return ()
    if canvas.transitions:
        return canvas.transitions
    entries = json.loads(MANIFEST.read_text(encoding="utf-8"))["atlas"]["entries"]
    return tuple(
        transition
        for transition in grid_transitions(entries)
        if transition.first_n <= canvas.spec.last_n and transition.last_n >= canvas.spec.first_n
    )


def resolved_composites(
    entries: Sequence[Mapping[str, Any]] | None = None,
) -> tuple[CompositeCanvas, ...]:
    """Bind triangle segment plans at a production boundary, leaving generic geometry pure.

    Data producers pass their complete entry sequence; retained export consumers read
    the canonical manifest through the existing triangle preflight. Neither path asks
    the strict row contract to classify a synthetic row-major or a cropped sequence.
    """
    transitions = (
        grid_transitions(entries)
        if entries is not None and any(canvas.information_in_corner for canvas in COMPOSITES)
        else None
    )
    return tuple(
        canvas.with_transitions(
            tuple(
                transition
                for transition in transitions
                if transition.first_n <= canvas.spec.last_n
                and transition.last_n >= canvas.spec.first_n
            )
            if transitions is not None
            else _poster_grid_transitions(canvas)
        )
        if canvas.information_in_corner
        else canvas
        for canvas in COMPOSITES
    )


def _append_grid_transition_marker(
    root: ET.Element, transition: GridTransition, *, canvas: CompositeCanvas
) -> None:
    """Place bottom-to-top grid dimensions beside the first grid drawing's ink."""
    grid_position = canvas.card_position(transition.grid.first_n, transition)
    lines = canvas.segment_lines(transition)
    extra_gap = (
        POSTER_GRID_GAP
        if len(lines) == 2 and lines[0].physical_row == lines[1].physical_row
        else Decimal(0)
    )
    dimensions = f"{transition.row}\u00d7{transition.row}"
    label = f"{dimensions} GRID"
    size = Decimal(POSTER_GRID_MARKER_SIZE)
    x = -_text_width(label, POSTER_GRID_MARKER_SIZE) / 2
    left, ink_top, right, ink_bottom = atlas_print_font.ink_bounds(label, size)
    ink_left, ink_right = x + left, x + right
    drawing_left = grid_position.left + SUMMARY_PACKING_INSET_X
    drawing_top = grid_position.top + SUMMARY_PACKING_INSET_Y
    clearance = SUMMARY_OUTLINE_GAP * POSTER_GRID_MARKER_CLEARANCE_RATIO
    # A -90-degree rotation maps local (x, y) to (y, -x). Center the single
    # line's ink vertically and measure its clearance from the stroked outline.
    center_x = drawing_left - SUMMARY_CONTAINER_STROKE / 2 - clearance - ink_bottom
    center_y = drawing_top + SUMMARY_PACKING_SIZE / 2 + (ink_left + ink_right) / 2
    bounds = (
        center_x + ink_top,
        center_y - ink_right,
        center_x + ink_bottom,
        center_y - ink_left,
    )
    available_left = grid_position.left - (
        POSTER_GRID_GAP if transition.has_irregular_prefix else SUMMARY_SIDE_MARGIN
    )
    if not (
        max(POSTER_OUTER_MARGIN, available_left) <= bounds[0] < bounds[2] < drawing_left
        and drawing_top <= bounds[1] < bounds[3] <= drawing_top + SUMMARY_PACKING_SIZE
    ):
        raise ValueError("a rotated grid transition marker exceeds its separator space")
    marker = sub(
        root,
        "g",
        {
            "data-feature": "grid-transition",
            "data-row": str(transition.row - 1),
            "data-physical-row": str(grid_position.physical_row),
            "data-gap-axis": "horizontal" if extra_gap else "none",
            "data-first-grid-n": str(transition.first_grid_n),
            "data-grid-side": str(transition.row),
            "data-extra-gap": format_svg_number(extra_gap),
            "data-rotation": "-90",
            "data-left": format_svg_number(bounds[0]),
            "data-top": format_svg_number(bounds[1]),
            "data-right": format_svg_number(bounds[2]),
            "data-bottom": format_svg_number(bounds[3]),
            "data-drawing-clearance": format_svg_number(clearance),
            "transform": (
                f"translate({format_svg_number(center_x)} {format_svg_number(center_y)}) "
                "rotate(-90)"
            ),
            "aria-label": f"{dimensions} grid packings begin at n={transition.first_grid_n}",
        },
    )
    sub(
        marker,
        "text",
        {
            "data-feature": "grid-transition-label",
            "x": format_svg_number(x),
            "y": "0",
            "text-anchor": "start",
            "font-family": SUMMARY_FONT,
            "font-size": POSTER_GRID_MARKER_SIZE,
            "font-weight": "700",
            "fill": SUMMARY_SMALL_FILL,
        },
    ).text = label


def _composite_bound_display(
    display: str, canvas: CompositeCanvas, *, degree: int | None = None
) -> str:
    """Shorten triangle captions without strengthening a stored inequality.

    Five decimals ordinarily fit. A longer degree label can need one fewer digit;
    measure the two captions with their italic kern before accepting either precision.
    """
    if not canvas.information_in_corner:
        return display
    head, separator, numeral = display.rpartition(" ")
    direction: Literal["lower", "upper", "exact"]
    if head.endswith("≥"):
        direction = "lower"
    elif head.endswith("≤"):
        direction = "upper"
    elif head.endswith("="):
        direction = "exact"
    else:
        raise ValueError("a composite bound display lacks a supported relation")
    for decimals in (POSTER_BOUND_DECIMAL_PLACES, POSTER_BOUND_DECIMAL_PLACES - 1):
        caption = (
            head
            + separator
            + display_bound_value(numeral, decimal_places=decimals, direction=direction)
        )
        if degree is None or degree < 2:
            return caption
        extent = (
            _text_width(caption, SUMMARY_SMALL_SIZE)
            + Decimal(SUMMARY_SMALL_SIZE) * SUMMARY_ITALIC_KERN
            + _text_width(f"deg {degree}", SUMMARY_SMALL_SIZE)
        )
        if extent + POSTER_BOUND_DEGREE_GAP <= SUMMARY_PACKING_SIZE:
            return caption
    raise ValueError("a triangle bound caption collides with its algebraic degree")


@cache
def _regularized_tiles() -> dict[int, dict[str, Any]]:
    """The layer's index entries of the cases whose default picture is their regularized
    view (regularization policy, section 12): the record `devtools.default_drawings`
    writes and the records tier checks, refused where it is not the index's."""
    from devtools.default_drawings import regularized_defaults  # noqa: PLC0415
    from devtools.render_regularized_atlas import regularized_entries  # noqa: PLC0415

    drawn = regularized_defaults()
    return {entry["n"]: entry for entry in regularized_entries() if entry["n"] in drawn}


def tile_frame(built: BuiltCase) -> PackingFrame:
    """The frame a composite's card draws: the case's default picture in its canonical
    pose. The picture is its regularized view where the view improves on the house
    drawing, read as the homepage's regularized drawings read it
    (`render_regularized_atlas.regularized_frame`: the view's squares and certified side
    under the record's own evidence tier and check, with the view's source id), and its
    retained witness everywhere else. The pose is the case's flip regularization, from
    its own record (`flip_regularization.poses`), mapped onto the exact corners as the
    frame is built (`frame_from_witness(pose=)`) and only for the card, so the card's
    colours and square data are the oriented picture's while every other reader of
    `frame_from_witness` and `regularized_frame` keeps the source's pose. The card's
    labels and badges are the record's either way."""
    n = built.frontier.n
    pose = flip.poses()[n]
    entry = _regularized_tiles().get(n)
    if entry is None:
        return frame_from_witness(built.witness, pose=pose)
    from devtools.render_regularized_atlas import regularized_frame  # noqa: PLC0415

    return regularized_frame(entry, pose=pose)


def summary_square_stroke_width(unit_size: Decimal) -> Decimal:
    """Scale print/PDF unit-square border width proportionally to drawn unit-square size.

    Anchors the border-to-unit ratio at the 8x8 reference grid (`0.42 / (158 / 8)`),
    thickening unit borders for smaller `n` and thinning them for denser grids while
    capping at `SUMMARY_CONTAINER_STROKE` (`1.15`) so outer container boxes keep a
    constant line weight across all sizes.
    """
    proportional = (
        unit_size
        * SUMMARY_SQUARE_STROKE
        * SUMMARY_SQUARE_STROKE_REFERENCE_GRID
        / SUMMARY_PACKING_SIZE
    )
    return min(SUMMARY_CONTAINER_STROKE, proportional).quantize(
        Decimal("0.0001"), rounding=ROUND_HALF_EVEN
    )


def _append_summary_card(
    root: ET.Element,
    built: BuiltCase,
    *,
    spec: RenderSpec,
    canvas: CompositeCanvas,
    grid_transition: GridTransition | None = None,
    recent: RecentContributions | None = None,
    row_sizing: bool = False,
) -> None:
    n = built.frontier.n
    position = canvas.card_position(n, grid_transition)
    row, column = position.row, position.column
    card_x, card_y = position.left, position.top
    packing_x = card_x + SUMMARY_PACKING_INSET_X
    packing_y = card_y + SUMMARY_PACKING_INSET_Y
    frame = tile_frame(built)
    side = frame.container_side.projected
    reference_side = Decimal(isqrt(n - 1) + 1) if row_sizing else side
    scale = SUMMARY_PACKING_SIZE / reference_side
    drawing_size = side * scale if row_sizing else SUMMARY_PACKING_SIZE
    ratio = side / reference_side
    square_stroke = format_svg_number(summary_square_stroke_width(scale))
    reference_y = packing_y
    packing_y += SUMMARY_PACKING_SIZE - drawing_size
    colors = assign_square_colors(frame, spec)

    card = sub(
        root,
        "g",
        {
            "data-feature": "packing-card",
            "data-n": str(n),
            "data-row": str(row),
            "data-column": str(column),
            **(
                {
                    "data-physical-row": str(position.physical_row),
                    "data-segment": position.segment,
                }
                if canvas.information_in_corner
                else {}
            ),
            "data-source-id": frame.source_id,
            "data-known-rigid": str(_figure_entries()[n]["rigidity"]["known_rigid"]).lower(),
            "data-rigidity": json.dumps(
                _figure_entries()[n]["rigidity"], ensure_ascii=False, separators=(",", ":")
            ),
        },
    )
    if row_sizing and drawing_size < SUMMARY_PACKING_SIZE:
        sub(
            card,
            "rect",
            {
                "data-feature": "row-reference-frame",
                "x": format_svg_number(packing_x),
                "y": format_svg_number(reference_y),
                "width": format_svg_number(SUMMARY_PACKING_SIZE),
                "height": format_svg_number(SUMMARY_PACKING_SIZE),
                "fill": "none",
                "stroke": PAPER_THEME.muted,
                "stroke-width": format_svg_number(SUMMARY_CONTAINER_STROKE * ratio),
            },
        )
    sub(
        card,
        "rect",
        {
            "data-feature": "container-outline",
            "x": format_svg_number(packing_x),
            "y": format_svg_number(packing_y),
            "width": format_svg_number(drawing_size),
            "height": format_svg_number(drawing_size),
            "fill": PAPER_THEME.background,
            # Stroke widths here are in user units and scale with the drawing, deliberately.
            # `vector-effect="non-scaling-stroke"` used to be set on both this outline and the
            # square fills below, and it was doing nothing useful and one bad thing. cairosvg
            # ignores the attribute outright -- measured at scale 1, 2 and 4, the rendered
            # stroke is identical with it and without -- so no PNG or PDF this repository
            # builds has ever been affected by it. Chromium does honour it, and resolves it
            # against the size the figure is displayed at rather than the size it was drawn at.
            # The explainer shows this 2400-unit figure in a column about 620px wide, so the
            # 1.15 stayed 1.15 device pixels instead of shrinking with everything around it:
            # the container box printed about 3.8 times heavier, relative to its own cell, than
            # the same file rendered standalone. One artifact, two line weights, depending on
            # who drew it.
            "stroke": PAPER_THEME.container,
            "stroke-width": format_svg_number(SUMMARY_CONTAINER_STROKE * ratio),
        },
    )
    encoding = canvas.spec
    squares = card
    if encoding.square_stroke_shared:
        # The stroke every square shares, stated once. On a group of its own rather than
        # on the card, because the card also holds text and text that inherits a stroke
        # is drawn outlined; and the group is what names the squares once the polygons
        # inside it no longer carry `data-feature` of their own.
        squares = sub(
            card,
            "g",
            {
                "data-feature": "square-fills",
                "stroke": PAPER_THEME.container,
                "stroke-width": square_stroke,
                "stroke-linejoin": "round",
            },
        )
    for square in frame.squares:
        color = colors[square.square_id]
        attributes: dict[str, str] = {}
        if encoding.square_data_attributes:
            attributes |= {
                "data-feature": "square-fill",
                "data-square": f"n-{n:03d}-{square.square_id}",
                "data-hue-index": str(color.hue_index),
                "data-shade-index": str(color.shade_index),
                "data-contact-sides": str(color.contact_sides),
                "data-orientation-radians": str(color.orientation_radians),
            }
        attributes["points"] = _summary_points(
            square,
            container_side=side,
            x=packing_x,
            y=packing_y,
            scale=scale,
            decimals=encoding.coordinate_decimals,
        )
        attributes["fill"] = color.fill
        if not encoding.square_stroke_shared:
            attributes |= {
                "stroke": PAPER_THEME.container,
                "stroke-width": square_stroke,
                "stroke-linejoin": "round",
            }
        polygon = sub(squares, "polygon", attributes)
        if encoding.square_data_attributes and color.angle_class is not None:
            polygon.set("data-angle-class", str(color.angle_class))

    sub(
        card,
        "text",
        {
            "data-feature": "packing-label",
            "x": format_svg_number(packing_x),
            "y": format_svg_number(card_y + SUMMARY_LABEL_BASELINE),
            "font-family": SUMMARY_FONT,
            "font-size": "29",
            "font-weight": "700",
            "letter-spacing": "-0.5",
            "fill": LABEL_MUTED_COLOR,
        },
    ).text = str(n)

    badges = _case_badges(built)
    left = packing_x
    right = packing_x + SUMMARY_PACKING_SIZE
    top_row = card_y + SUMMARY_LABEL_BASELINE
    bottom_row = card_y + SUMMARY_BOUND_BASELINE

    badge_top = top_row - Decimal(29) * SUMMARY_LABEL_CAP_RATIO
    cursor = right - SUMMARY_BADGE_SIZE
    for glyph, style, label in reversed(badges):
        _append_badge(
            card,
            glyph,
            style,
            label,
            x=cursor,
            top=badge_top,
            accent=None,
        )
        cursor -= SUMMARY_BADGE_SIZE + Decimal(4)
    bound = sub(
        card,
        "text",
        {
            "data-feature": "side-bound",
            "x": format_svg_number(left),
            "y": format_svg_number(bottom_row),
            "font-family": SUMMARY_FONT,
            "font-size": SUMMARY_SMALL_SIZE,
            "font-weight": SUMMARY_SMALL_WEIGHT,
            "fill": SUMMARY_SMALL_FILL,
        },
    )
    # Only the function name is italic, as in ordinary mathematical setting: the
    # parentheses, the argument, the relation and the numeral stay upright.
    _append_function_text(
        bound,
        _composite_bound_display(
            _figure_entries()[n]["side"]["display"],
            canvas,
            degree=_figure_entries()[n]["exactness"]["degree"],
        ),
        SUMMARY_SMALL_SIZE,
        accent=FIRST_PARTY_ACCENT_COLOR if recent is not None and recent.upper else None,
    )

    # The record carries a degree for all 95 known cases, but printing "deg 1"
    # on the 65 integer sides is noise: a whole number is self-evidently
    # rational. Show the degree only where it says something.
    degree = _figure_entries()[n]["exactness"]["degree"]
    if degree is not None and degree >= 2:
        sub(
            card,
            "text",
            {
                "data-feature": "algebraic-degree",
                "x": format_svg_number(right),
                "y": format_svg_number(bottom_row),
                "text-anchor": "end",
                "font-family": SUMMARY_FONT,
                "font-size": SUMMARY_SMALL_SIZE,
                "font-weight": SUMMARY_SMALL_WEIGHT,
                "fill": SUMMARY_SMALL_FILL,
            },
        ).text = f"deg {degree}"

    _append_lower_bound(
        card,
        n,
        left=left,
        baseline=card_y + SUMMARY_LOWER_BASELINE,
        recent=None if recent is None else recent.lower,
        canvas=canvas,
    )


def _append_lower_bound(
    card: ET.Element,
    n: int,
    *,
    left: Decimal,
    baseline: Decimal,
    recent: bool | None = None,
    canvas: CompositeCanvas | None = None,
) -> None:
    """The certified floor, under the best known side.

    A proved case says `s(n) = ...` on the line above and gets nothing here. Where the
    floor is a recent result, the accent falls on the value alone, matching the
    case numeral. The `s(n) >=` prefix keeps the ordinary caption colour.
    """
    entry = _figure_entries()[n]["lower"]
    if not entry["shown"]:
        return
    lower = sub(
        card,
        "text",
        {
            "data-feature": "lower-bound",
            "x": format_svg_number(left),
            "y": format_svg_number(baseline),
            "font-family": SUMMARY_FONT,
            "font-size": SUMMARY_SMALL_SIZE,
            "font-weight": SUMMARY_SMALL_WEIGHT,
            "fill": SUMMARY_SMALL_FILL,
        },
    )
    _append_function_text(
        lower,
        entry["display"]
        if canvas is None
        else _composite_bound_display(entry["display"], canvas),
        SUMMARY_SMALL_SIZE,
        accent=FIRST_PARTY_ACCENT_COLOR
        if (entry["recent_result"] if recent is None else recent)
        else None,
    )


@cache
def _figure_entries() -> dict[int, dict]:
    """The figure record, keyed by n.

    Every claim the figure states is decided in
    devtools/build_composite_figure_data.py and validated against
    composite-figure.schema.yaml. These numeric claims and badge meanings come from
    that record; both composites separately receive contribution-recency flags from
    the canonical status helper.
    """
    return {entry["n"]: entry for entry in load_figure_record()["entries"]}


def _case_badges(built: BuiltCase) -> tuple[tuple[str, str, str], ...]:
    """The print card's status badges, with one R and no recency indicator."""
    entry = _figure_entries()[built.frontier.n]
    badges = [
        (badge["glyph"], badge["style"], badge["meaning"])
        for badge in entry["badges"]
        if badge["glyph"] != "R"
    ]
    if entry["rigidity"]["known_rigid"]:
        badges.append(("R", "solid", "known rigid"))
    return tuple(badges)


#: How far to push the text after an italic `s`, as a fraction of the font size. An
#: italic letter leans into whatever follows it, and `s(` sets the parenthesis against
#: the terminal of the s; a thin space is the typesetter's answer, expressed here as an
#: offset so it does not depend on a font carrying U+2009.
SUMMARY_ITALIC_KERN = Decimal("0.055")


def _append_function_text(
    parent: ET.Element, display: str, size: str, *, accent: str | None = None
) -> None:
    """Set `s(n) ...`: the function name italic, the rest upright, kerned apart.

    Only the function name is italic, as in ordinary mathematical setting: the
    parentheses, the argument, the relation and the numeral stay upright.

    `accent` colours the value alone -- the run after the last space -- and leaves the
    function, its argument and the relation in the parent's fill.

    The separating space stays in the text, at the end of the run before the value.
    Carrying it as a `dx` advance instead would draw the same picture and cost the
    space in everything that reads the text rather than the ink: selection, copy, and
    a screen reader. Measured on 2026-09-05 in both renderers this figure passes
    through, cairosvg and Chromium: against the unsplit line, the split places the
    value at the same x to within a hundredth of a unit and sets the same total width,
    so neither trims the space at the seam.
    """
    sub(
        parent,
        "tspan",
        {"font-style": "italic", "font-family": atlas_print_font.ITALIC_FAMILY},
    ).text = display[0]
    kern = {"dx": format_svg_number(Decimal(size) * SUMMARY_ITALIC_KERN)}
    rest = display[1:]
    head, separator, value = rest.rpartition(" ")
    if accent is None or not separator:
        sub(parent, "tspan", kern).text = rest
        return
    sub(parent, "tspan", kern).text = head + separator
    sub(parent, "tspan", {"fill": accent}).text = value


def _badge_baseline(glyph: str) -> Decimal:
    top, bottom = _print_ink_bounds(glyph, str(SUMMARY_BADGE_FONT_SIZE))
    return SUMMARY_BADGE_SIZE / 2 - (top + bottom) / 2


def _append_badge(
    parent: ET.Element,
    glyph: str,
    style: str,
    label: str,
    *,
    x: Decimal,
    top: Decimal,
    type_scale: Decimal = Decimal(1),
    font_family: str = POSTER_BODY_FONT,
    font_weight: str = "650",
    accent: str | None = None,
) -> None:
    """Draw one badge at an explicit box top.

    Callers position the box rather than passing a text baseline, so the card can
    sit its badges flush with the top of the big number.
    """
    size = SUMMARY_BADGE_SIZE * type_scale
    glyph_left, _glyph_top, glyph_right, _glyph_bottom = atlas_print_font.ink_bounds(
        glyph, SUMMARY_BADGE_FONT_SIZE * type_scale
    )
    fill, stroke, glyph_fill = {
        "solid": (PAPER_THEME.muted, "none", PAPER_THEME.background),
        "ink": ("none", PAPER_THEME.muted, PAPER_THEME.muted),
        "muted": ("none", PAPER_THEME.muted, PAPER_THEME.muted),
    }[style]
    if accent is not None:
        if style == "solid":
            fill = accent
        else:
            stroke = glyph_fill = accent
    sub(
        parent,
        "rect",
        {
            "data-feature": "evidence-badge",
            "data-evidence": label,
            "x": format_svg_number(x),
            "y": format_svg_number(top),
            "width": format_svg_number(size),
            "height": format_svg_number(size),
            "rx": format_svg_number(Decimal("4.5") * type_scale),
            "fill": fill,
            "stroke": stroke,
            "stroke-width": format_svg_number(Decimal("1.2") * type_scale),
        },
    )
    sub(
        parent,
        "text",
        {
            "x": format_svg_number(x + size / 2 - (glyph_left + glyph_right) / 2),
            "y": format_svg_number(top + _badge_baseline(glyph) * type_scale),
            "text-anchor": "start",
            "font-family": font_family,
            "font-size": format_svg_number(SUMMARY_BADGE_FONT_SIZE * type_scale),
            "font-weight": font_weight,
            "fill": glyph_fill,
        },
    ).text = glyph


def _legend_row(
    legend: ET.Element,
    entries: list[tuple[object, str]],
    *,
    baseline: Decimal,
    canvas_width: int,
    right_edge: Decimal | None = None,
    left_edge: Decimal | None = None,
    type_scale: Decimal = Decimal(1),
    label_size: str | None = None,
    font_family: str = SUMMARY_FONT,
    font_weight: str = SUMMARY_FOOTER_WEIGHT,
    mark_font_weight: str = "650",
    label_fill: str = SUMMARY_SMALL_FILL,
) -> None:
    """Lay one legend row centered on the canvas or ending at a right edge.

    Each entry is (mark, label), where mark is a badge triple, a run of
    swatches or None for an unbadged definition. Widths come from the Helvetica
    advance table, because the renderer holds no font metrics.
    """
    badge_size = SUMMARY_BADGE_SIZE * type_scale
    footer_size = label_size or format_svg_number(Decimal(SUMMARY_FOOTER_SIZE) * type_scale)
    mark_gap = Decimal(8) * type_scale
    swatch_size = Decimal(footer_size) * SUMMARY_LEGEND_SWATCH_LEADING
    top = baseline - badge_size + Decimal(4) * type_scale

    def mark_width(mark: object) -> Decimal:
        if mark is None:
            return Decimal(0)
        if isinstance(mark, tuple):
            return badge_size
        return swatch_size * Decimal(len(mark))  # pyright: ignore[reportArgumentType]

    gap = Decimal(34) * type_scale
    widths = [
        mark_width(mark)
        + (mark_gap if mark is not None else 0)
        + _text_width(label, footer_size)
        for mark, label in entries
    ]
    row_width = sum(widths, Decimal(0)) + gap * Decimal(len(entries) - 1)
    if (
        right_edge is not None or left_edge is not None
    ) and row_width > POSTER_INFORMATION_WIDTH:
        raise ValueError("a poster legend line exceeds its information block")
    cursor = (
        left_edge
        if left_edge is not None
        else (
            (Decimal(canvas_width) - row_width) / 2
            if right_edge is None
            else right_edge - row_width
        )
    )
    for (mark, label), width in zip(entries, widths, strict=True):
        if mark is None:
            run_end = cursor
        elif isinstance(mark, tuple):
            glyph, style, name = mark
            _append_badge(
                legend,
                glyph,
                style,
                name,
                x=cursor,
                top=top,
                type_scale=type_scale,
                font_family=font_family,
                font_weight=mark_font_weight,
            )
            run_end = cursor + badge_size
        else:
            label_top, label_bottom = _print_ink_bounds(label, footer_size)
            swatch_top = baseline + (label_top + label_bottom - swatch_size) / 2
            run_end = cursor
            for fill, numeral in mark:  # pyright: ignore[reportGeneralTypeIssues]
                sub(
                    legend,
                    "rect",
                    {
                        "data-feature": "legend-swatch",
                        "x": format_svg_number(run_end),
                        "y": format_svg_number(swatch_top),
                        "width": format_svg_number(swatch_size),
                        "height": format_svg_number(swatch_size),
                        "fill": fill,
                        "stroke": PAPER_THEME.container,
                        "stroke-width": format_svg_number(Decimal("0.8") * type_scale),
                    },
                )
                if numeral:
                    numeral_size = format_svg_number(Decimal(footer_size) * Decimal("0.6"))
                    if _text_width(numeral, numeral_size) > swatch_size - type_scale:
                        raise ValueError("a legend swatch label exceeds its square")
                    numeral_top, numeral_bottom = _print_ink_bounds(numeral, numeral_size)
                    sub(
                        legend,
                        "text",
                        {
                            "data-swatch-label": numeral,
                            "x": format_svg_number(run_end + swatch_size / 2),
                            "y": format_svg_number(
                                swatch_top + (swatch_size - numeral_top - numeral_bottom) / 2
                            ),
                            "text-anchor": "middle",
                            "font-family": font_family,
                            "font-size": numeral_size,
                            "font-weight": mark_font_weight,
                            "fill": "#000000"
                            if numeral in {"90°", "45°"}
                            else PAPER_THEME.background
                            if hex_oklch(fill)[0] < 0.62
                            else PAPER_THEME.ink,
                        },
                    ).text = numeral
                run_end += swatch_size
        sub(
            legend,
            "text",
            {
                "x": format_svg_number(
                    run_end + (mark_gap if mark is not None else 0)
                    if right_edge is None
                    else cursor + width
                ),
                "y": format_svg_number(baseline),
                **(
                    {"text-anchor": "start", "data-feature": "legend-label"}
                    if left_edge is not None
                    else {"text-anchor": "end", "data-feature": "legend-label"}
                    if right_edge is not None
                    else {}
                ),
                "font-family": font_family,
                "font-size": footer_size,
                "font-weight": font_weight,
                "fill": label_fill,
            },
        ).text = label
        cursor += width + gap


def _append_summary_legend(
    root: ET.Element,
    *,
    spec: RenderSpec,
    canvas: CompositeCanvas,
    contributions: Mapping[int, RecentContributions] | None = None,
) -> tuple[Decimal, Decimal]:
    """The eight print meanings, with renderer-specific marks and positioning.

    Returns the left x-coordinates of the two rendered legend columns.
    """
    record = load_figure_record()
    totals = next(
        composite["totals"]
        for composite in record["composites"]
        if composite["stem"] == canvas.spec.stem
    )
    recent_count = (
        totals["lower_bound_recent_result"]
        if contributions is None
        else sum(contributions[n].any for n in canvas.spec.numbers)
    )
    descriptor = atlas_legend(
        AtlasLegendCounts(
            proved_optimal=totals["proved_optimal"],
            exact_value_known=totals["exact_value_known"],
            only_known_numerically=totals["only_known_numerically"],
            known_rigid=totals["rigidity_known"],
            recent_results=recent_count,
            depicted_total=canvas.spec.count,
        )
    )
    palette = square_fill_palette(
        hue_count=spec.hue_count,
        shades_per_hue=spec.shades_per_hue,
        lightness_span=spec.shade_lightness_span,
    )
    middle = spec.shades_per_hue // 2

    # Print puts recency after the degree definition and omits its count; the
    # shared semantic descriptor retains the web order, wording and counts.
    columns = (descriptor.left, (*descriptor.right[1:], descriptor.right[0]))

    def label(item: LegendItem) -> str:
        if item.key == "recent":
            return f"recent result ({item.label.removeprefix('recent result, ')})"
        return item.formatted_text(count_style="words")

    def entry(item: LegendItem) -> tuple[object, str]:
        mark: object
        if item.marker is None or item.key == "recent":
            mark = None
        elif item.marker == "angles":
            labels = item.marker_labels or ("",) * len(item.marker_values)
            mark = [
                (palette[index][middle], label)
                for index, label in zip(item.marker_values, labels, strict=True)
            ]
        elif item.marker == "shades":
            mark = [
                (palette[1][index], str(value))
                for index, value in enumerate(item.marker_values)
            ]
        else:
            mark = (
                item.marker,
                "muted" if item.marker == "≈" else "solid",
                item.label,
            )
        return mark, label(item)

    layout = _information_layout(canvas)
    body_size = POSTER_BODY_SIZE if canvas.information_in_corner else SUMMARY_FOOTER_SIZE
    scale = POSTER_LEGEND_TYPE_SCALE if canvas.information_in_corner else Decimal(1)
    badge_size = SUMMARY_BADGE_SIZE * scale
    mark_gap = Decimal(8) * scale

    def row_width(item: LegendItem) -> Decimal:
        if item.marker is None or item.key == "recent":
            return _text_width(label(item), body_size)
        return (
            (
                Decimal(body_size) * SUMMARY_LEGEND_SWATCH_LEADING * len(item.marker_values)
                if item.marker_values
                else badge_size
            )
            + mark_gap
            + _text_width(label(item), body_size)
        )

    widths = [max(row_width(item) for item in column) for column in columns]
    gap = POSTER_LEGEND_COLUMN_GAP * layout.scale
    if sum(widths, Decimal(0)) + gap > layout.right - layout.left:
        raise ValueError("the poster legend columns exceed their information block")
    legend = sub(root, "g", {"data-feature": "evidence-legend"})
    cursor = layout.left
    column_lefts: list[Decimal] = []
    for name, items, width in zip(("left", "right"), columns, widths, strict=True):
        column_lefts.append(cursor)
        column = sub(
            legend,
            "g",
            {
                "data-feature": "legend-column",
                "data-column": name,
                "data-left": format_svg_number(cursor),
                "data-width": format_svg_number(width),
            },
        )
        for index, item in enumerate(items):
            _legend_row(
                column,
                [entry(item)],
                baseline=layout.legend_baseline + layout.line_pitch * index,
                canvas_width=canvas.width,
                left_edge=cursor,
                type_scale=scale,
                label_size=body_size,
                font_family=POSTER_BODY_FONT,
                font_weight=POSTER_BODY_WEIGHT,
                mark_font_weight=POSTER_BODY_WEIGHT,
                label_fill=SUMMARY_SMALL_FILL,
            )
            if item.key == "recent":
                recent = column[-1]
                recent.text = "recent result"
                sub(recent, "tspan", {"fill": SUMMARY_SMALL_FILL}).text = label(item)[
                    len(recent.text) :
                ]
        cursor += width + gap
    return (column_lefts[0], column_lefts[1])


def _append_summary_explainer(
    root: ET.Element,
    *,
    baseline: Decimal,
    canvas_width: int,
    right_edge: Decimal | None = None,
    left_edge: Decimal | None = None,
    type_scale: Decimal = Decimal(1),
    runs: Sequence[tuple[str, bool]] = SUMMARY_EXPLAINER_RUNS,
    feature: str = "explainer",
    italic_font_family: str | None = None,
    font_size: str | None = None,
) -> None:
    font_size = font_size or format_svg_number(Decimal(SUMMARY_FOOTER_SIZE) * type_scale)
    kern_width = Decimal(font_size) * SUMMARY_ITALIC_KERN
    kern = format_svg_number(kern_width)
    line_width = sum(
        (_text_width(text, font_size) for text, _italic in runs),
        Decimal(0),
    ) + kern_width * Decimal(
        sum(
            1
            for index, (_text, italic) in enumerate(runs)
            if index and not italic and runs[index - 1][1]
        )
    )
    if left_edge is not None and right_edge is not None:
        raise ValueError("an explainer has one horizontal alignment")
    if (
        left_edge is not None or right_edge is not None
    ) and line_width > POSTER_INFORMATION_WIDTH:
        raise ValueError("the poster explainer exceeds its information block")
    explainer = sub(
        root,
        "text",
        {
            "data-feature": feature,
            # Anchored from the left rather than centred: a centred run made of several
            # tspans is not laid out as one chunk by every renderer, and the parts stack
            # on the same centre. Measuring the line and starting it is unambiguous.
            "x": format_svg_number(
                left_edge
                if left_edge is not None
                else right_edge - line_width
                if right_edge is not None
                else (Decimal(canvas_width) - line_width) / 2
            ),
            "y": format_svg_number(baseline),
            **_information_text_style(font_size),
        },
    )
    previous_italic = False
    for text, italic in runs:
        attributes: dict[str, str] = {"font-style": "italic"} if italic else {}
        if italic and italic_font_family is not None:
            attributes["font-family"] = italic_font_family
        # An upright run following an italic one needs the same thin space the cards use.
        if previous_italic and not italic:
            attributes["dx"] = kern
        sub(explainer, "tspan", attributes).text = text
        previous_italic = italic


@dataclass(frozen=True, slots=True)
class PackingCredit:
    """Every named contributor to displayed constructions, grouped by source family."""

    names: tuple[str, ...]
    source_keys: tuple[str, ...]
    citation: str
    #: Supported author-attribution dates; an integer retains year-only precision.
    dates: tuple[tuple[str, date | int], ...] = ()


def _credit_date_key(value: date | int | None) -> tuple[int, int, int, int]:
    if isinstance(value, date):
        return value.year, 1, value.month, value.day
    return (value, 0, 0, 0) if value is not None else (0, 0, 0, 0)


#: Construction credits the posters' "Best packings due to" block holds back until the
#: next infographics cut, by count, as the case records name them. A new name rebalances
#: the block's lines and can change the 1-100 canvas, which redraws both posters, and the
#: posters are drawn only at a deliberate component revision (development.md, "Release
#: assets are drawn at their component's version bump"). `_poster_packing_credits` alone
#: reads the hold, and what it feeds is what is held: the block's three lines, the line
#: measure the attribution paragraphs share (`_print_attribution_lines`), the block's
#: `data-credited-names` and `data-source-keys`, the metadata's `source_groups` and the
#: canvas height. The metadata's `cases` list reads the case records directly and stays
#: the truthful record, `improved_by` included. The case records, the case pages, the bound
#: citations and the site credit every name. Doğa Özden improved Evan Daniel's packing at
#: 299 (T-263), adopted on 4 November 2026 (think-tj4o). The hold held him at 204 too
#: (T-264), and Kaelan Yim at 260 (T-265, think-hgpg, now moot), until Evan Daniel's own
#: packings took 204 on 5 November 2026 and 260 on 6 November 2026 (T-268, T-269),
#: crediting neither name there. Measured on 6 November 2026, the block fits Özden's name
#: in its three lines and the 1-100 canvas keeps its height whether the hold stands or is
#: emptied. The adoption of 9 November 2026 (think-463r) credits him as an improver at 232,
#: 268, 303 and 307 too, and at 299 again (T-275 to T-279), so the hold holds him there
#: alike: no other name enters or leaves the block. The same day's later pass (think-he66)
#: credits him as an improver at 172 and 270 (T-282, T-283), held the same way, and its last
#: pass (think-1goz) at 199 (T-284, T-282's packing with one L step), held alike. The
#: adoption of 11 November 2026 (think-xq4o) credits him as the finder at 156, 180, 268 and
#: 269 (T-287 to T-290), held the same way; 268 was already held for T-276. The same
#: day's lane L100 (think-f65n) credits him as the finder at 179 (T-291), held alike, and
#: its lane L107 (think-89i7) again at 179 for his further arrangement of it (T-294); the
#: same day's lane L110 (think-my76) credits him as the finder at 237 (T-295), held alike.
#: Lane L120 of 12 November (think-s418) credits him as the finder at 269 again (T-296),
#: already held for T-290, and lane L132 (think-n73d) a third time there (T-297, in the pass
#: of 13 November), held alike. Lane L160 of 14 November (think-14i2) credits him as the
#: finder at 228 (T-300, in the pass of 14 November), held alike. Lane L164 (think-17ex)
#: credits Roberto Ono, a new name, as the finder at 228 (T-301) in place of Özden and at 147
#: (T-302), in the pass of 15 November, so the hold holds Ono at both and Özden no longer at
#: 228, where no case record names him now. Lane L170 (think-i8y9) credits jazivxt, a new
#: name, as the finder at 90 (T-303), in the same pass, where the grid credited no one, so
#: the hold holds jazivxt there. Lane L181 (think-32cl) credits Joost de Winter as the
#: improver at 90 (T-304, in the pass of 16 November), a name the block already prints, so
#: the hold still holds jazivxt alone there. Lane L187 (think-0y9m) credits Tomáš Kodaj as
#: the finder and JoeGun as the improver at 127, 204, 232, 264 and 305 (T-305 to T-309, in
#: the same pass), two new names, so the hold holds both there, and Özden no longer at 232,
#: where no case record names him now. The pass of 20 November 2026 (think-zqot) adopts
#: Joost de Winter's packing at 127 (T-330), crediting him alone there, a name the block
#: already prints, so the hold holds Kodaj and JoeGun at the other four only. The pass
#: of 21 November 2026 (think-91fu) adopts T-334 at 228 with its finder and order relative
#: to T-301 unresolved pending evidence; jazivxt's public notebook and Doğa Özden's
#: certificate are named in prose. No finder or improver is asserted there, so the hold
#: holds Özden alone as the certificate source author used by the poster's fallback.
#: The same day's adoption of T-335 credits Samanyu-dev as finder at 109. The current
#: case, site and citations credit Samanyu-dev, and the next print edition adds the name.
#: T-337 credits Sergio Fernández Rubio at 259 and T-344 credits him at 202 and 263.
#: The cases credit him now and the poster adds his name at its next cut.
#: T-343 adds Özden as a further improver at 264. The case, site and citations credit
#: him now and the print hold keeps the existing edition until the next cut.
#: T-346 (7 December 2026, think-5wwa) added Kaelan Yim as a further improver at 264;
#: T-355 (7 December 2026, think-g2jf) supersedes T-346 at 264 with Joost de Winter's
#: refinement of the Kodaj-JoeGun-Özden arrangement. De Winter is already in the printed
#: credit block, so the print hold at 264 holds Kodaj, JoeGun and Özden.
#: T-368 (7 December 2026, think-d4b0) replaces T-334 at 228 and credits Joost de Winter
#: as improver, a name the block already prints, so 228 no longer falls back to Doğa
#: Özden and leaves the hold.
#: T-390 (11 December 2026, think-79k7) replaces T-355 at 264 and T-101 at 298 with new
#: arrangements credited to Joost de Winter alone (a name already printed), so 264 leaves
#: the hold and 298 needs none.
#: T-399 (14 December 2026, think-8u9i) replaces T-285 at 199 with a new arrangement
#: credited to Joost de Winter alone; T-398 (think-ujbp) credits jazivxt alongside
#: Sergio Fernández Rubio at 210 (all names already printed on the v0.8.0 posters via
#: `PosterCredits/v1`, so `PRINT_CREDIT_HELD` stays empty).
#: T-341 and T-342 credit Levy for the certificates in case prose, outside the poster
#: construction credit block.
PRINT_CREDIT_HELD: Mapping[int, tuple[str, ...]] = {}
#: The infographic edition a non-empty print-credit hold was set under. Emptied at v0.8.0
#: when the posters moved onto the consolidated `PosterCredits/v1` registry (think-pl2h).
#: While a hold is non-empty, a version bump or a poster drawn for any other edition fails
#: (`print_credit_hold_problems`, held by test_known_best_atlas). A version, not a commit
#: (OR-18).
PRINT_CREDIT_HELD_FOR = "v0.8.0"


def print_credit_hold_problems(versions: Sequence[str]) -> list[str]:
    """Why the print-credit hold may not stand beside posters of `versions`: none while
    the hold is empty, and one for each version other than the one it was set under."""
    if not PRINT_CREDIT_HELD:
        return []
    return [
        f"the print-credit hold (PRINT_CREDIT_HELD, think-tj4o) was set for the "
        f"{PRINT_CREDIT_HELD_FOR} posters; posters of {version} credit every name, so the "
        "cut that draws them empties the hold and lays the credit block out again with "
        "every name it held"
        for version in sorted(set(versions))
        if version != PRINT_CREDIT_HELD_FOR
    ]


@cache
def _poster_packing_credits(first_n: int, last_n: int) -> tuple[PackingCredit, ...]:
    """Read construction credits from typed case fields and the canonical bibliography.

    The ordinary citation can shorten three authors to ``et al.``; this list retains
    every finder and improver but those `PRINT_CREDIT_HELD` holds back for the count.
    Source families group the metadata, with every complete source key retained in the SVG.
    """
    register = build_bound_citations.load_register()
    groups: dict[str, tuple[list[str], list[str], dict[str, date | int]]] = {}
    for n in range(first_n, last_n + 1):
        case = build_bound_citations.load_case(n)
        citation = build_bound_citations.upper_citation(n, case, register)
        if citation is None:
            continue
        reported = case["reported_upper_bound"]
        held = {register.names[name] for name in PRINT_CREDIT_HELD.get(n, ())}
        credited = [*(reported.get("found_by") or []), *(reported.get("improved_by") or [])]
        names = [
            register.names[name]
            for name in dict.fromkeys(credited)
            if register.names[name] not in held
        ]
        source_key = citation["source_key"]
        source: build_bound_citations.Source | None = None
        if source_key is None:
            reference = citation["text"]
            names = names or [build_bound_citations.PROJECT_NAME]
            source_keys = []
        else:
            source = register.sources[source_key]
            # Repository handles identify the retained packet, while the bibliography
            # names its author. Group these sources by their canonical author names.
            family = (
                ", ".join(source.authors)
                if source.venue == "GitHub"
                else source.key.removeprefix("[").removesuffix("]").split()[0]
            )
            reference = f"[{family}{f' {source.year}' if source.year is not None else ''}]"
            names = names or [name for name in source.authors if name not in held]
            source_keys = [source.key]
        group_names, group_sources, group_dates = groups.setdefault(reference, ([], [], {}))
        group_names.extend(name for name in names if name not in group_names)
        group_sources.extend(key for key in source_keys if key not in group_sources)
        found_year = reported.get("found_year")
        dated_names: list[tuple[str, date | int]] = (
            [
                (register.names[name], found_year)
                for name in (reported.get("found_by") or [])
                if register.names[name] not in held
            ]
            if isinstance(found_year, int)
            else []
        )
        if source is not None:
            source_date = source.dated or source.year
            if source_date is not None:
                # An improver's publication does not redate inherited finders.
                dated_names.extend(
                    (name, source_date) for name in names if name in source.authors
                )
        for name, supported in dated_names:
            if name not in group_dates or _credit_date_key(supported) < _credit_date_key(
                group_dates[name]
            ):
                group_dates[name] = supported
    return tuple(
        PackingCredit(tuple(names), tuple(keys), reference, tuple(dates.items()))
        for reference, (names, keys, dates) in groups.items()
    )


def _balanced_credit_lines(
    paragraph: atlas_credit_attributions.CreditParagraph,
    *,
    line_count: int | None = None,
    measure: Decimal = POSTER_INFORMATION_WIDTH,
) -> tuple[str, ...]:
    """Balance consecutive whole-name runs within one measured paragraph width."""
    atoms = paragraph.atoms
    if not atoms:
        return (paragraph.clauses[0].prefix,)
    failure = (
        "poster packing credits exceed their three-line information block"
        if line_count is not None
        else "poster attribution credits exceed their information block"
    )
    return _balanced_atoms(atoms, line_count=line_count, measure=measure, failure=failure)


def _balanced_atoms(
    atoms: Sequence[str],
    *,
    line_count: int | None = None,
    measure: Decimal = POSTER_INFORMATION_WIDTH,
    failure: str,
) -> tuple[str, ...]:
    """Consecutive runs of `atoms`, each kept whole, as the fewest lines within `measure`
    (or exactly `line_count` of them), balanced in width."""
    # The retained face measures unkerned advances, so span widths are exactly additive.
    # Measure each indivisible role-prefix/name atom once, even in a four-line search.
    atom_widths = tuple(_text_width(atom, POSTER_BODY_SIZE) for atom in atoms)
    if max(atom_widths) > measure:
        raise ValueError(failure)
    space = _text_width(" ", POSTER_BODY_SIZE)
    prefix_widths = [Decimal(0)]
    for width in atom_widths:
        prefix_widths.append(prefix_widths[-1] + width)
    counts = (
        (min(line_count, len(atoms)),) if line_count is not None else range(1, len(atoms) + 1)
    )
    for count in counts:
        best_lines: tuple[str, ...] = ()
        best_score: Decimal | None = None
        for breaks in combinations(range(1, len(atoms)), count - 1):
            boundaries = (0, *breaks, len(atoms))
            widths = tuple(
                prefix_widths[last] - prefix_widths[first] + space * (last - first - 1)
                for first, last in pairwise(boundaries)
            )
            if max(widths) > measure:
                continue
            mean = sum(widths, Decimal(0)) / count
            score = sum(((width - mean) ** 2 for width in widths), Decimal(0))
            if best_score is None or score < best_score:
                best_lines = tuple(
                    " ".join(atoms[first:last]) for first, last in pairwise(boundaries)
                )
                best_score = score
        if best_score is not None:
            return best_lines
    raise ValueError(failure)


@cache
def _print_attributions() -> atlas_credit_attributions.CreditAttributions:
    return atlas_credit_attributions.parse(
        json.loads((ATLAS_ROOT / "credit-attributions.json").read_text())
    )


def _poster_credit_lines(packing_credits: Sequence[PackingCredit]) -> tuple[str, ...]:
    """Unique normalized names, oldest first by their earliest supported attribution.

    Year-only dates preserve their precision; unknown intra-year priority uses
    alphabetical ties. Full original names and sources remain in the SVG metadata.
    """
    normalize = _print_attributions().normalize_name
    earliest: dict[str, date | int | None] = {
        normalize(name): None for credit in packing_credits for name in credit.names
    }
    for credit in packing_credits:
        for original_name, supported in credit.dates:
            name = normalize(original_name)
            previous = earliest[name]
            if previous is None or _credit_date_key(supported) < _credit_date_key(previous):
                earliest[name] = supported
    names = atlas_credit_attributions.chronological_names(earliest)
    return _balanced_credit_lines(
        atlas_credit_attributions.CreditParagraph(
            "packing",
            (atlas_credit_attributions.CreditClause(POSTER_PACKING_CREDITS_PREFIX, names),),
        ),
        line_count=POSTER_PACKING_CREDITS_LINE_COUNT,
    )


@dataclass(frozen=True, slots=True)
class InformationLayout:
    scale: Decimal
    left: Decimal
    right: Decimal
    line_pitch: Decimal
    title_baseline: Decimal
    problem_baselines: tuple[Decimal, ...]
    legend_baseline: Decimal
    credit_baselines: tuple[Decimal, ...]
    attribution_baselines: tuple[tuple[Decimal, ...], ...]
    regularization_baselines: tuple[Decimal, ...]
    diagram_baseline: Decimal
    stamp_baseline: Decimal
    project_baseline: Decimal
    repository_baseline: Decimal
    website_baseline: Decimal
    header_reference_baseline: Decimal | None
    bottom: Decimal


def consolidated_credit_paragraphs(
    max_n: int = CORPUS.last_n,
    *,
    combined_optimality_clause: bool = True,
) -> tuple[atlas_credit_attributions.CreditParagraph, ...]:
    """Assemble poster credit paragraphs from the shared `PosterCredits/v1` registry."""
    registry = poster_credits.load_poster_credits(ATLAS_ROOT / "poster-credits.yaml")
    return poster_credits.credit_paragraphs_for_atlas(
        registry,
        max_n,
        combined_optimality_clause=combined_optimality_clause,
    )


def _use_consolidated_poster_credits() -> bool:
    """Use the shared `PosterCredits/v1` registry whenever no print hold is active."""
    return not PRINT_CREDIT_HELD and (ATLAS_ROOT / "poster-credits.yaml").is_file()


@cache
def _print_credit_lines() -> tuple[str, ...]:
    if _use_consolidated_poster_credits():
        paragraphs = consolidated_credit_paragraphs(CORPUS.last_n)
        packing = next(p for p in paragraphs if p.key == "packing")
        return _balanced_credit_lines(packing)
    return _poster_credit_lines(_poster_packing_credits(CORPUS.first_n, CORPUS.last_n))


#: Diagonal clearance between the 1..324 triangle's left packing edge and the tapered
#: right edge of attribution/regularization paragraphs below `Best packings`.
POSTER_DIAGONAL_CHANNEL = Decimal(2650)
POSTER_DIAGONAL_MIN_WIDTH = Decimal(500)


def _poster_triangle_edges(canvas: CompositeCanvas) -> tuple[tuple[float, float], ...]:
    """`(top_y, left_x)` of the first packing card on every triangle row."""
    return tuple(
        (
            float(canvas.card_position((row - 1) ** 2 + 1).top),
            float(canvas.card_position((row - 1) ** 2 + 1).left),
        )
        for row in range(1, canvas.spec.rows + 1)
    )


def _poster_triangle_left_x(edges: Sequence[tuple[float, float]], y: float) -> float:
    """Piecewise-linear x-coordinate of the triangle's left edge at vertical position `y`."""
    if not edges:
        return float(POSTER_INFORMATION_WIDTH)
    if y <= edges[0][0]:
        return edges[0][1]
    for (y0, x0), (y1, x1) in pairwise(edges):
        if y <= y1 and y1 > y0:
            return x0 + (y - y0) / (y1 - y0) * (x1 - x0)
    return edges[-1][1]


def _tapered_atoms(
    atoms: Sequence[str],
    *,
    y_start: float,
    left: float,
    pitch: float,
    edges: Sequence[tuple[float, float]],
    channel: float,
    max_measure: float,
    failure: str,
) -> tuple[str, ...]:
    """Wrap indivisible `atoms` into minimal lines with a clean monotonic diagonal taper.

    Keeps every line inside both `max_measure` and `_poster_triangle_left_x(y) - channel`,
    and strongly prefers non-increasing line widths so paragraphs echo the triangle slope
    without bulging back out between lines.
    """
    atom_widths = [float(_text_width(atom, POSTER_BODY_SIZE)) for atom in atoms]
    if max(atom_widths) > max_measure:
        raise ValueError(failure)
    space = float(_text_width(" ", POSTER_BODY_SIZE))
    prefix = [0.0]
    for width in atom_widths:
        prefix.append(prefix[-1] + width)

    def span_width(first: int, last: int) -> float:
        return prefix[last] - prefix[first] + space * (last - first - 1)

    def avail(line_index: int) -> float:
        y = y_start + line_index * pitch
        diagonal = _poster_triangle_left_x(edges, y) - channel - left
        return max(float(POSTER_DIAGONAL_MIN_WIDTH), min(max_measure, diagonal))

    n = len(atoms)
    line_count = 0
    pos = 0
    while pos < n:
        limit = avail(line_count)
        nxt = pos + 1
        while nxt < n and span_width(pos, nxt + 1) <= limit:
            nxt += 1
        pos = nxt
        line_count += 1
    if line_count == 1:
        return (" ".join(atoms),)

    layers: list[dict[tuple[int, int], tuple[float, tuple[int, int] | None]]] = []
    limit0 = avail(0)
    layer0: dict[tuple[int, int], tuple[float, tuple[int, int] | None]] = {}
    for end in range(1, n - (line_count - 1) + 1):
        width = span_width(0, end)
        if width > limit0 and end > 1:
            break
        fill = width / limit0
        cost = (0.97 - fill) ** 2 + 200.0 * max(0.0, fill - 1.0) ** 2
        layer0[(0, end)] = (cost, None)
    layers.append(layer0)

    for idx in range(1, line_count):
        limit = avail(idx)
        is_last = idx == line_count - 1
        by_end: dict[int, list[tuple[int, float]]] = {}
        for (prev_start, prev_end), (prev_cost, _prev) in layers[-1].items():
            by_end.setdefault(prev_end, []).append((prev_start, prev_cost))
        current: dict[tuple[int, int], tuple[float, tuple[int, int] | None]] = {}
        for start, prevs in by_end.items():
            ends = (n,) if is_last else range(start + 1, n - (line_count - 1 - idx) + 1)
            for end in ends:
                if end <= start:
                    continue
                width = span_width(start, end)
                if width > limit and end > start + 1:
                    break
                fill = width / limit
                target_fill = 0.85 if is_last else 0.96
                base = (
                    (max(0.0, target_fill - fill) ** 2)
                    if is_last
                    else (target_fill - fill) ** 2
                )
                orphan = 4.0 * max(0.0, 0.50 - fill) ** 2 if is_last else 0.0
                overflow = 200.0 * max(0.0, fill - 1.0) ** 2
                best_cost = float("inf")
                best_prev: tuple[int, int] | None = None
                for prev_start, prev_cost in prevs:
                    prev_width = span_width(prev_start, start)
                    jut = max(0.0, (width - (prev_width - 25.0)) / limit)
                    total = prev_cost + base + orphan + overflow + 16.0 * jut * jut
                    if total < best_cost:
                        best_cost = total
                        best_prev = (prev_start, start)
                if best_prev is not None:
                    current[(start, end)] = (best_cost, best_prev)
        layers.append(current)

    key = min(layers[-1].items(), key=lambda item: item[1][0])[0]
    lines: list[str] = []
    for idx in range(line_count - 1, -1, -1):
        lines.append(" ".join(atoms[key[0] : key[1]]))
        prev = layers[idx][key][1]
        if prev is not None:
            key = prev
    lines.reverse()
    return tuple(lines)


def _corner_credit_bottom(credit_lines: Sequence[str]) -> Decimal:
    """Exact ink bottom of the first credit paragraph on the 1..324 corner poster."""
    body_size = POSTER_BODY_SIZE
    problem_size = format_svg_number(Decimal(POSTER_PROBLEM_SIZE))
    pitch = POSTER_BODY_LINE_PITCH
    gap = Decimal(body_size) * 3
    legend_top = -Decimal(15) * POSTER_LEGEND_TYPE_SCALE
    legend_bottom = max(
        Decimal(4) * POSTER_LEGEND_TYPE_SCALE, _print_ink_bounds("gjpqy", body_size)[1]
    )
    first_problem = "".join(text for text, _italic in POSTER_EXPLAINER_LINES[0])
    top, _bottom = _print_ink_bounds(first_problem, problem_size)
    title_bottom = (
        POSTER_TITLE_BASELINE
        + _print_ink_bounds("BEST KNOWN SQUARE PACKINGS", POSTER_TITLE_SIZE)[1]
    )
    first_baseline = title_bottom + gap - top
    problem_baselines = tuple(
        first_baseline + POSTER_PROBLEM_LINE_PITCH * index
        for index in range(len(POSTER_EXPLAINER_LINES))
    )
    last_problem = "".join(text for text, _italic in POSTER_EXPLAINER_LINES[-1])
    problem_bottom = problem_baselines[-1] + _print_ink_bounds(last_problem, problem_size)[1]
    legend_baseline = problem_bottom + gap - legend_top
    credit_first = (
        legend_baseline
        + pitch * 3
        + legend_bottom
        + gap
        - _print_ink_bounds(credit_lines[0], body_size)[0]
    )
    credit_last = credit_first + pitch * (len(credit_lines) - 1)
    return credit_last + _print_ink_bounds(credit_lines[-1], body_size)[1]


@cache
def _print_attribution_lines() -> tuple[tuple[str, ...], ...]:
    # Construction credits retain their balanced lines; the following paragraphs taper
    # smoothly along the 1..324 triangle's left frontier inside that measure.
    credit_lines = _print_credit_lines()
    measure = max(_text_width(line, POSTER_BODY_SIZE) for line in credit_lines)
    paragraphs = (
        tuple(p for p in consolidated_credit_paragraphs(CORPUS.last_n) if p.key != "packing")
        if _use_consolidated_poster_credits()
        else _print_attributions().paragraphs
    )
    poster = COMPOSITES[1]
    edges = _poster_triangle_edges(poster)
    left = float(poster.information_left)
    pitch = float(POSTER_BODY_LINE_PITCH)
    gap = Decimal(POSTER_BODY_SIZE) * 3
    credit_bottom = _corner_credit_bottom(credit_lines)
    wrapped: list[tuple[str, ...]] = []
    for paragraph in paragraphs:
        atoms = paragraph.atoms
        if not atoms:
            lines: tuple[str, ...] = (paragraph.clauses[0].prefix,)
        else:
            first_y = float(
                credit_bottom + gap - _print_ink_bounds(atoms[0], POSTER_BODY_SIZE)[0]
            )
            lines = _tapered_atoms(
                atoms,
                y_start=first_y,
                left=left,
                pitch=pitch,
                edges=edges,
                channel=float(POSTER_DIAGONAL_CHANNEL),
                max_measure=float(measure),
                failure="poster attribution credits exceed their information block",
            )
        wrapped.append(lines)
        first_baseline = credit_bottom + gap - _print_ink_bounds(lines[0], POSTER_BODY_SIZE)[0]
        last_baseline = first_baseline + POSTER_BODY_LINE_PITCH * (len(lines) - 1)
        credit_bottom = last_baseline + _print_ink_bounds(lines[-1], POSTER_BODY_SIZE)[1]
    return tuple(wrapped)


#: The owner's compact print credit; detailed generator attribution stays in metadata.
POSTER_REGULARIZATION_LINES = (
    "Drawn packings are regularized for",
    "cleaner display using Squares",
    "Project rules, based on",
    "Daniel\u2019s regularizer",
)
POSTER_REGULARIZATION_CREDIT = " ".join(POSTER_REGULARIZATION_LINES)


@cache
def _full_names() -> tuple[tuple[str, str], ...]:
    """Every full personal name the print credits know and the name they print it as:
    each alias of several words in `credit-attributions.json` that begins or ends with
    the name it normalizes to, longest first. A project's or a handle's alias ("Squares
    Project" for Levy) is not a full name and is left alone."""
    aliases = json.loads(_print_attributions().metadata)["name_aliases"]
    found = {
        (alias, name)
        for alias, name in aliases.items()
        if " " in alias
        and alias != name
        and (alias.endswith(f" {name}") or alias.startswith(f"{name} "))
    }
    return tuple(sorted(found, key=lambda pair: (-len(pair[0]), pair[0])))


def regularization_sentences(
    numbers: Sequence[int], _count: int
) -> tuple[tuple[str, ...], ...]:
    """The compact print credit, with detailed attribution in the poster's metadata."""
    return (tuple(POSTER_REGULARIZATION_CREDIT.split()),) if numbers else ()


def _regularization_generator_credits(numbers: Sequence[int]) -> tuple[str, ...]:
    """Full generator credit for every pictured regularization, retained as metadata."""
    from devtools.default_drawings import credit_line  # noqa: PLC0415

    return tuple(dict.fromkeys(credit_line(n) for n in numbers))


def _regularized_numbers(canvas: CompositeCanvas) -> tuple[int, ...]:
    """The cases a composite draws from their regularized views."""
    return tuple(n for n in canvas.spec.numbers if n in _regularized_tiles())


@cache
def _regularization_lines_for(numbers: tuple[int, ...], _count: int) -> tuple[str, ...]:
    return POSTER_REGULARIZATION_LINES if numbers else ()


def _regularization_lines(canvas: CompositeCanvas) -> tuple[str, ...]:
    """The owner's two-line print credit for regularized default pictures."""
    return _regularization_lines_for(_regularized_numbers(canvas), canvas.spec.count)


@cache
def _print_credit_metadata() -> str:
    document = json.loads(_print_attributions().metadata)
    packing_credits = _poster_packing_credits(CORPUS.first_n, CORPUS.last_n)
    keys = {key for credit in packing_credits for key in credit.source_keys}
    document["construction"] = {
        "credit_scope": [CORPUS.first_n, CORPUS.last_n],
        "source_groups": [
            {
                "names": credit.names,
                "source_keys": credit.source_keys,
                "citation": credit.citation,
                "earliest_dates": {
                    name: supported.isoformat() if isinstance(supported, date) else supported
                    for name, supported in credit.dates
                },
            }
            for credit in packing_credits
        ],
        "sources": [
            entry
            for entry in safe_load(build_bound_citations.BIBLIOGRAPHY.read_text())["sources"]
            if entry["key"] in keys
        ],
        "cases": [
            {
                "n": n,
                **{
                    key: value
                    for key, value in build_bound_citations.load_case(n)[
                        "reported_upper_bound"
                    ].items()
                    if key in {"found_by", "found_year", "improved_by", "source_key"}
                },
            }
            for n in CORPUS.numbers
        ],
    }
    return json.dumps(document, ensure_ascii=False, separators=(",", ":"), default=str)


def _information_layout(
    canvas: CompositeCanvas, identity: CompositeIdentity | None = None
) -> InformationLayout:
    corner = canvas.information_in_corner
    scale = Decimal(1) if corner else Decimal(SUMMARY_FOOTER_SIZE) / Decimal(POSTER_BODY_SIZE)
    body_size = POSTER_BODY_SIZE if corner else SUMMARY_FOOTER_SIZE
    problem_size = format_svg_number(Decimal(POSTER_PROBLEM_SIZE) * scale)
    pitch = POSTER_BODY_LINE_PITCH * scale
    gap = Decimal(body_size) * 3
    width = (
        POSTER_INFORMATION_WIDTH
        if corner
        else min(SUMMARY_FOOTER_WIDTH, Decimal(canvas.width) - SUMMARY_SIDE_MARGIN * 2)
    )
    left = canvas.information_left if corner else (Decimal(canvas.width) - width) / 2
    title_baseline = POSTER_TITLE_BASELINE if corner else Decimal(76)
    legend_scale = POSTER_LEGEND_TYPE_SCALE if corner else Decimal(1)
    legend_top = -Decimal(15) * legend_scale
    legend_bottom = max(Decimal(4) * legend_scale, _print_ink_bounds("gjpqy", body_size)[1])
    # Page geometry reserves the deepest possible date descender. A drawn edition
    # supplies its actual text so the project's visible gap is exact for every month.
    stamp_descent = (
        _print_ink_bounds(identity.poster_stamp, body_size)[1]
        if identity is not None
        else _print_ink_bounds("gjpqy", body_size)[1]
    )
    if not corner:
        # Row-major 1..100 diagram stays minimal: centered legend and compact two-column
        # closing credits directly below the grid, without long explanation paragraphs.
        legend_baseline = canvas.grid_bottom + SUMMARY_LEGEND_GAP - legend_top
        legend_block_bottom = legend_baseline + pitch * 3 + legend_bottom
        diagram_baseline = (
            legend_block_bottom + gap - _print_ink_bounds(POSTER_DIAGRAM_CREDIT, body_size)[0]
        )
        stamp_baseline = diagram_baseline + pitch
        stamp_bottom = stamp_baseline + stamp_descent
        project_baseline = (
            legend_block_bottom + gap - _print_ink_bounds(POSTER_CITATIONS, body_size)[0]
        )
        repository_baseline = project_baseline + pitch
        website_baseline = repository_baseline + pitch
        website_bottom = website_baseline + _print_ink_bounds(SUMMARY_WEBSITE, body_size)[1]
        return InformationLayout(
            scale,
            left,
            left + width,
            pitch,
            title_baseline,
            (),
            legend_baseline,
            (),
            (),
            (),
            diagram_baseline,
            stamp_baseline,
            project_baseline,
            repository_baseline,
            website_baseline,
            Decimal(114),
            max(stamp_bottom, website_bottom),
        )

    first_problem = "".join(text for text, _italic in POSTER_EXPLAINER_LINES[0])
    top, _bottom = _print_ink_bounds(first_problem, problem_size)
    title_bottom = (
        title_baseline + _print_ink_bounds("BEST KNOWN SQUARE PACKINGS", POSTER_TITLE_SIZE)[1]
    )
    first_baseline = title_bottom + gap - top
    problem_baselines = tuple(
        first_baseline + POSTER_PROBLEM_LINE_PITCH * scale * index
        for index in range(len(POSTER_EXPLAINER_LINES))
    )
    last_problem = "".join(text for text, _italic in POSTER_EXPLAINER_LINES[-1])
    problem_bottom = problem_baselines[-1] + _print_ink_bounds(last_problem, problem_size)[1]
    legend_baseline = problem_bottom + gap - legend_top
    credit_lines = _print_credit_lines()
    credit_first = (
        legend_baseline
        + pitch * 3
        + legend_bottom
        + gap
        - _print_ink_bounds(credit_lines[0], body_size)[0]
    )
    credit_baselines = tuple(credit_first + pitch * index for index in range(len(credit_lines)))
    credit_bottom = credit_baselines[-1] + _print_ink_bounds(credit_lines[-1], body_size)[1]
    attribution_baselines = []
    for lines in _print_attribution_lines():
        first = credit_bottom + gap - _print_ink_bounds(lines[0], body_size)[0]
        baselines = tuple(first + pitch * index for index in range(len(lines)))
        attribution_baselines.append(baselines)
        credit_bottom = baselines[-1] + _print_ink_bounds(lines[-1], body_size)[1]
    regularization = _regularization_lines(canvas)
    regularization_baselines: tuple[Decimal, ...] = ()
    if regularization:
        first = credit_bottom + gap - _print_ink_bounds(regularization[0], body_size)[0]
        regularization_baselines = tuple(
            first + pitch * index for index in range(len(regularization))
        )
        credit_bottom = (
            regularization_baselines[-1] + _print_ink_bounds(regularization[-1], body_size)[1]
        )
    diagram_baseline = (
        credit_bottom + gap - _print_ink_bounds(POSTER_DIAGRAM_CREDIT, body_size)[0]
    )
    stamp_baseline = diagram_baseline + pitch
    stamp_bottom = stamp_baseline + stamp_descent
    project_baseline = stamp_bottom + gap - _print_ink_bounds(POSTER_CITATIONS, body_size)[0]
    repository_baseline = project_baseline + pitch
    website_baseline = repository_baseline + pitch
    bottom = website_baseline + _print_ink_bounds(SUMMARY_WEBSITE, body_size)[1]
    return InformationLayout(
        scale,
        left,
        left + width,
        pitch,
        title_baseline,
        problem_baselines,
        legend_baseline,
        credit_baselines,
        tuple(attribution_baselines),
        regularization_baselines,
        diagram_baseline,
        stamp_baseline,
        project_baseline,
        repository_baseline,
        website_baseline,
        None,
        bottom,
    )


def _append_composite_information(
    root: ET.Element,
    *,
    spec: RenderSpec,
    canvas: CompositeCanvas,
    identity: CompositeIdentity,
    contributions: Mapping[int, RecentContributions] | None = None,
) -> None:
    layout = _information_layout(canvas, identity)
    corner = canvas.information_in_corner
    size = POSTER_BODY_SIZE if corner else SUMMARY_FOOTER_SIZE
    block = sub(
        root,
        "g",
        {
            "data-feature": "poster-information",
            "data-placement": "corner" if corner else "footer",
            "data-credit-scope": CORPUS.label,
            "data-depicted-range": canvas.spec.cases.label,
            "data-left": format_svg_number(layout.left),
            "data-right": format_svg_number(layout.right),
            "data-top": format_svg_number(
                POSTER_INFORMATION_TOP if corner else canvas.grid_bottom + SUMMARY_LEGEND_GAP
            ),
            "data-bottom": format_svg_number(layout.bottom),
        },
    )
    positions = tuple(canvas.card_position(n) for n in canvas.spec.numbers)

    def text_line(
        feature: str,
        content: str,
        baseline: Decimal,
        font_size: str = size,
        *,
        parent: ET.Element | None = None,
        centered: bool = False,
        x_origin: Decimal | None = None,
    ) -> ET.Element:
        spacing = Decimal("4.5") if feature == "poster-title" and corner else Decimal(0)
        extent = _text_width(content, font_size) + spacing * max(len(content) - 1, 0)
        room = (
            POSTER_INFORMATION_WIDTH
            if corner
            else Decimal(canvas.width) - SUMMARY_SIDE_MARGIN * 2
        )
        if extent > room:
            raise ValueError(f"the poster {feature} line exceeds its information block")
        top, bottom = _print_ink_bounds(content, font_size)
        anchor_x = layout.left if x_origin is None else x_origin
        text_left = (Decimal(canvas.width) - extent) / 2 if centered else anchor_x
        text_right = text_left + extent
        if any(
            text_left < position.left + SUMMARY_CARD_WIDTH
            and text_right > position.left
            and baseline + top < position.top + SUMMARY_CARD_HEIGHT
            and baseline + bottom > position.top
            for position in positions
        ):
            raise ValueError(f"the poster {feature} line overlaps a packing card")
        if corner and (
            baseline + top < POSTER_INFORMATION_TOP or baseline + bottom > layout.bottom
        ):
            raise ValueError(f"the poster {feature} line lies outside its information block")
        node = sub(
            block if parent is None else parent,
            "text",
            {
                "data-feature": feature,
                "x": format_svg_number(Decimal(canvas.width) / 2 if centered else anchor_x),
                "y": format_svg_number(baseline),
                "text-anchor": "middle" if centered else "start",
                **_information_text_style(font_size),
            },
        )
        if spacing:
            node.set("letter-spacing", format_svg_number(spacing))
        node.text = content
        return node

    heading = (
        "BEST KNOWN SQUARE PACKINGS"
        if corner
        else f"{canvas.spec.count} BEST KNOWN SQUARE PACKINGS"
    )
    text_line(
        "poster-title",
        heading,
        layout.title_baseline,
        POSTER_TITLE_SIZE if corner else "48",
        parent=block if corner else root,
        centered=not corner,
    )
    if not corner and layout.header_reference_baseline is not None:
        text_line(
            "project-reference",
            SUMMARY_PROJECT_REFERENCE,
            layout.header_reference_baseline,
            parent=root,
            centered=True,
        )
    for index, runs in enumerate(POSTER_EXPLAINER_LINES[: len(layout.problem_baselines)]):
        _append_summary_explainer(
            block,
            baseline=layout.problem_baselines[index],
            canvas_width=canvas.width,
            left_edge=layout.left,
            font_size=format_svg_number(Decimal(POSTER_PROBLEM_SIZE) * layout.scale),
            runs=runs,
            feature=("explainer", "problem-explainer")[index],
            italic_font_family=POSTER_ITALIC_FONT,
        )
    legend_left_x, legend_right_x = _append_summary_legend(
        block, spec=spec, canvas=canvas, contributions=contributions
    )
    credit_block: ET.Element | None = None
    attribution_blocks: list[ET.Element] = []
    regularization_lines: list[ET.Element] = []
    if corner:
        packing_credits = _poster_packing_credits(CORPUS.first_n, CORPUS.last_n)
        if _use_consolidated_poster_credits():
            consolidated = consolidated_credit_paragraphs(CORPUS.last_n)
            packing_paragraph = next(p for p in consolidated if p.key == "packing")
            credited_packing_names = list(packing_paragraph.names)
            attribution_paragraphs = tuple(p for p in consolidated if p.key != "packing")
        else:
            credited_packing_names = list(
                dict.fromkeys(name for credit in packing_credits for name in credit.names)
            )
            attribution_paragraphs = _print_attributions().paragraphs
        credit_block = sub(
            block,
            "g",
            {
                "data-feature": "packing-credits",
                "data-credit-scope": CORPUS.label,
                "data-credited-names": json.dumps(credited_packing_names, ensure_ascii=False),
                "data-source-keys": json.dumps(
                    list(
                        dict.fromkeys(
                            key for credit in packing_credits for key in credit.source_keys
                        )
                    ),
                    ensure_ascii=False,
                ),
            },
        )
        for content, baseline in zip(
            _print_credit_lines(), layout.credit_baselines, strict=True
        ):
            text_line("packing-credit-line", content, baseline, parent=credit_block)
        sub(
            block, "metadata", {"data-feature": "credit-attributions"}
        ).text = _print_credit_metadata()
        for paragraph, lines, baselines in zip(
            attribution_paragraphs,
            _print_attribution_lines(),
            layout.attribution_baselines,
            strict=True,
        ):
            attribution_block = sub(
                block,
                "g",
                {
                    "data-feature": f"{paragraph.key}-credits",
                    "data-credit-scope": CORPUS.label,
                    "data-credited-names": json.dumps(
                        list(paragraph.names), ensure_ascii=False
                    ),
                },
            )
            attribution_blocks.append(attribution_block)
            for content, baseline in zip(lines, baselines, strict=True):
                text_line(
                    f"{paragraph.key}-credit-line", content, baseline, parent=attribution_block
                )
        if layout.regularization_baselines:
            regularization_block = sub(
                block,
                "g",
                {
                    "data-feature": "regularization-credits",
                    "data-depicted-range": canvas.spec.cases.label,
                    "data-regularized-cases": json.dumps(list(_regularized_numbers(canvas))),
                    "data-generator-credits": json.dumps(
                        _regularization_generator_credits(_regularized_numbers(canvas)),
                        ensure_ascii=False,
                    ),
                },
            )
            regularization_lines = [
                text_line(
                    "regularization-credit-line", content, baseline, parent=regularization_block
                )
                for content, baseline in zip(
                    _regularization_lines(canvas), layout.regularization_baselines, strict=True
                )
            ]
        text_line("credit", POSTER_DIAGRAM_CREDIT, layout.diagram_baseline)
        text_line("release-stamp", identity.poster_stamp, layout.stamp_baseline)
        text_line("citations", POSTER_CITATIONS, layout.project_baseline)
        text_line("repository", SUMMARY_REPOSITORY, layout.repository_baseline)
        text_line("website", SUMMARY_WEBSITE, layout.website_baseline)
    else:
        diagram_line = text_line(
            "credit", POSTER_DIAGRAM_CREDIT, layout.diagram_baseline, x_origin=legend_left_x
        )
        stamp_line = text_line(
            "release-stamp",
            identity.poster_stamp,
            layout.stamp_baseline,
            x_origin=legend_left_x,
        )
        for left_node in (diagram_line, stamp_line):
            left_right = legend_left_x + _text_width(left_node.text or "", size)
            if left_right >= legend_right_x:
                raise ValueError("the poster closing columns overlap horizontally")
        text_line(
            "citations", POSTER_CITATIONS, layout.project_baseline, x_origin=legend_right_x
        )
        text_line(
            "repository",
            SUMMARY_REPOSITORY,
            layout.repository_baseline,
            x_origin=legend_right_x,
        )
        text_line("website", SUMMARY_WEBSITE, layout.website_baseline, x_origin=legend_right_x)

    groups = [
        [
            block.find(
                f"svg:text[@data-feature='{feature}']", {"svg": "http://www.w3.org/2000/svg"}
            )
            for feature in ("explainer", "problem-explainer")
        ],
        *[
            [
                node
                for node in column.findall(svg_tag("text"))
                if node.attrib.get("data-feature") == "legend-label"
            ]
            for column in block.iter(svg_tag("g"))
            if column.attrib.get("data-feature") == "legend-column"
        ],
        list(credit_block.findall(svg_tag("text"))) if credit_block is not None else [],
        *(list(paragraph.findall(svg_tag("text"))) for paragraph in attribution_blocks),
        regularization_lines,
        [
            node
            for node in block.findall(svg_tag("text"))
            if node.attrib.get("data-feature") in {"credit", "release-stamp"}
        ],
        [
            node
            for node in block.findall(svg_tag("text"))
            if node.attrib.get("data-feature") in {"citations", "repository", "website"}
        ],
    ]
    for lines in groups:
        bounds = [
            (Decimal(node.attrib["y"]) + top, Decimal(node.attrib["y"]) + bottom)
            for node in lines
            if node is not None
            for top, bottom in [
                _print_ink_bounds("".join(node.itertext()), node.attrib["font-size"])
            ]
        ]
        if any(above[1] > below[0] for above, below in pairwise(bounds)):
            raise ValueError("poster documentation lines overlap")


@emission_precision()
def render_known_best_summary_svg(
    built: Sequence[BuiltCase],
    canvas: CompositeCanvas,
    identity: CompositeIdentity,
    *,
    row_sizing: bool = False,
) -> str:
    """Render a complete, zoomable overview of one composite's range of cases.

    `identity` is what the drawing says of itself: the data commit it shows, in its
    metadata and its footer, and that commit's date, in its visible date. The caller says
    which: `drawable_identity` for a new drawing, the retained one to check an old one.

    The pin covers the per-card scale and corner arithmetic in `_append_summary_card`
    and `_summary_points`, which is its own Decimal work rather than the house
    renderer's, and so would otherwise track whatever precision the process was left in.
    """
    composite = canvas.spec
    numbers = [item.frontier.n for item in built]
    if numbers != list(composite.numbers):
        raise ValueError(
            f"the {composite.stem} composite requires exactly {composite.cases.label} in order"
        )
    transitions = _poster_grid_transitions(canvas)
    if canvas.information_in_corner:
        canvas = canvas.with_transitions(transitions)
    accessible_title, accessible_description = SUMMARY_PROSE[composite.stem]
    if row_sizing:
        accessible_title += ": Row-sized bottom-left comparison"
        accessible_description = (
            f"An Atlas comparison of cases {composite.first_n} through {composite.last_n}. "
            "In mathematical row k, packing geometry is scaled to the k-by-k reference "
            "square. Each packing shares that frame's bottom-left corner; smaller "
            "packings leave the gray reference outline above and to the right. "
            "Original angle colors, contact shades, case counts, bounds, evidence "
            "marks and source credits are retained."
        )
    width, height = canvas.width, canvas.height
    spec = RenderSpec(overlays=frozenset())
    root = element(
        "svg",
        {
            "width": str(width),
            "height": str(height),
            "viewBox": f"0 0 {width} {height}",
            "role": "img",
            "aria-labelledby": "figure-title figure-description",
        },
    )
    append_title_desc(root, accessible_title, accessible_description)
    sub(
        root,
        "style",
        {"data-feature": "retained-print-fonts", "data-sqpack-style": PRINT_FONT_MARKER},
    ).text = atlas_print_font.embedded_css()
    append_metadata(
        root,
        {
            "angle-class-contract": ANGLE_CLASS_CONTRACT,
            "color-angle-tolerance-radians": str(spec.angle_tolerance_radians),
            "color-full-side-contact-tolerance": str(spec.full_side_contact_tolerance),
            "color-hue-count": str(spec.hue_count),
            "color-hue-scheme": spec.hue_scheme.value,
            "color-shade-lightness-span": str(spec.shade_lightness_span),
            "color-shade-scheme": spec.shade_scheme.value,
            "color-shades-per-hue": str(spec.shades_per_hue),
            "columns": str(composite.columns),
            "first-n": str(composite.first_n),
            IDENTITY_DATE_KEY: identity.data_date,
            IDENTITY_REVISION_KEY: identity.data_revision,
            **(
                {IDENTITY_VERSION_KEY: identity.version}
                if identity.version != LEGACY_INFOGRAPHIC_VERSION
                else {}
            ),
            "generated-by": GENERATOR,
            "last-n": str(composite.last_n),
            "rows": str(composite.rows),
            "physical-column-pitch": format_svg_number(SUMMARY_COLUMN_PITCH),
            "physical-row-pitch": format_svg_number(canvas.row_pitch),
            "square-count": str(composite.square_count),
            **(
                {
                    "layout": composite.layout,
                    "regular-grid-extra-gap": format_svg_number(POSTER_GRID_GAP),
                    "physical-columns": str(canvas.physical_columns),
                    "physical-rows": str(canvas.physical_rows),
                    "grid-suffix-layout": "inline",
                    "grid-transition-label-layout": "single-line",
                    "grid-transition-marker-clearance-ratio": format_svg_number(
                        POSTER_GRID_MARKER_CLEARANCE_RATIO
                    ),
                    "grid-transition-marker-outline-gap": format_svg_number(
                        SUMMARY_OUTLINE_GAP * POSTER_GRID_MARKER_CLEARANCE_RATIO
                    ),
                }
                if composite.placement == CompositePlacement.square_bound_triangle
                else {}
            ),
            **(
                {"packing-sizing": "row", "packing-alignment": "bottom-left"}
                if row_sizing
                else {}
            ),
            **_encoding_metadata(composite),
        },
    )
    sub(
        root,
        "rect",
        {
            "width": str(width),
            "height": str(height),
            "fill": PAPER_THEME.background,
        },
    )
    contributions = recent_contributions_by_case()
    _append_composite_information(
        root, spec=spec, canvas=canvas, identity=identity, contributions=contributions
    )
    by_row = {transition.row: transition for transition in transitions}
    for item in built:
        row, _column = composite.card_position(item.frontier.n)
        _append_summary_card(
            root,
            item,
            spec=spec,
            canvas=canvas,
            grid_transition=by_row.get(row + 1),
            recent=contributions.get(item.frontier.n),
            row_sizing=row_sizing,
        )
    for transition in transitions:
        if transition.grid.first_n in composite.numbers:
            _append_grid_transition_marker(root, transition, canvas=canvas)
    return serialize_svg(
        root, embedded_print_fonts=atlas_print_font.embedded_css(), compact=True
    )


def write_row_comparison_svg(destination: Path) -> None:
    """Draw a separate full Atlas with Row sizing, leaving publication files alone."""
    if destination.suffix.lower() != ".svg":
        raise ValueError("a Row comparison requires an .svg destination")
    canvases = resolved_composites()
    canvas = next(item for item in canvases if item.spec.last_n == CORPUS.last_n)
    if destination.resolve() in {item.svg_path.resolve() for item in canvases}:
        raise ValueError("a Row comparison must not overwrite a published composite")
    identity = drawable_identity()
    drawing = render_known_best_summary_svg(
        retained_cases(tuple(canvas.spec.numbers)), canvas, identity, row_sizing=True
    )
    with atomic_output_file(destination, make_parents=True) as temporary:
        temporary.write_text(drawing, encoding="utf-8")
    print(f"Row-sized bottom-left comparison: {canvas.spec.cases.label} → {destination}")


def _png_chunks(content: bytes) -> list[tuple[bytes, bytes]]:
    if not content.startswith(PNG_SIGNATURE):
        raise ValueError("known-best composite preview is not a PNG")
    chunks: list[tuple[bytes, bytes]] = []
    offset = len(PNG_SIGNATURE)
    while offset < len(content):
        if offset + 12 > len(content):
            raise ValueError("known-best composite PNG has a truncated chunk")
        length = int.from_bytes(content[offset : offset + 4], "big")
        chunk_type = content[offset + 4 : offset + 8]
        end = offset + 12 + length
        if end > len(content):
            raise ValueError("known-best composite PNG has a truncated payload")
        payload = content[offset + 8 : offset + 8 + length]
        expected_crc = int.from_bytes(content[offset + 8 + length : end], "big")
        actual_crc = zlib.crc32(chunk_type + payload) & 0xFFFFFFFF
        if actual_crc != expected_crc:
            raise ValueError("known-best composite PNG has a corrupt chunk")
        chunks.append((chunk_type, payload))
        offset = end
        if chunk_type == b"IEND":
            break
    if not chunks or chunks[-1][0] != b"IEND" or offset != len(content):
        raise ValueError("known-best composite PNG has an invalid ending")
    return chunks


def _png_chunk(chunk_type: bytes, payload: bytes) -> bytes:
    return (
        struct.pack(">I", len(payload))
        + chunk_type
        + payload
        + struct.pack(">I", zlib.crc32(chunk_type + payload) & 0xFFFFFFFF)
    )


def _png_with_summary_source(content: bytes, svg_sha256: str) -> bytes:
    chunks = [
        (chunk_type, payload)
        for chunk_type, payload in _png_chunks(content)
        if not (chunk_type == b"tEXt" and payload.partition(b"\0")[0] == PNG_SOURCE_KEY)
    ]
    tagged: list[tuple[bytes, bytes]] = []
    for chunk_type, payload in chunks:
        tagged.append((chunk_type, payload))
        if chunk_type == b"IHDR":
            tagged.append((b"tEXt", PNG_SOURCE_KEY + b"\0" + svg_sha256.encode("ascii")))
    return PNG_SIGNATURE + b"".join(
        _png_chunk(chunk_type, payload) for chunk_type, payload in tagged
    )


def png_summary_receipt(content: bytes) -> tuple[int, int, str | None]:
    chunks = _png_chunks(content)
    ihdr = next((payload for chunk_type, payload in chunks if chunk_type == b"IHDR"), None)
    if ihdr is None or len(ihdr) != 13:
        raise ValueError("known-best composite PNG has no valid IHDR")
    width, height = struct.unpack(">II", ihdr[:8])
    source_sha256 = next(
        (
            payload.partition(b"\0")[2].decode("ascii")
            for chunk_type, payload in chunks
            if chunk_type == b"tEXt" and payload.partition(b"\0")[0] == PNG_SOURCE_KEY
        ),
        None,
    )
    return width, height, source_sha256


def _png_matches_summary(export: RasterExport, svg_text: str) -> bool:
    if not export.path.is_file():
        return False
    try:
        width, height, source_sha256 = png_summary_receipt(export.path.read_bytes())
    except UnicodeDecodeError, ValueError:
        return False
    expected_sha256 = hashlib.sha256(svg_text.encode("utf-8")).hexdigest()
    return (width, height, source_sha256) == (
        export.width,
        export.height,
        expected_sha256,
    )


def _update_png_export(
    export: RasterExport,
    svg_text: str,
    *,
    full_png: bytes | None = None,
    preserve_edition: bool = False,
) -> None:
    """Draw one raster from the SVG, with the same rasteriser that draws the PDF.

    ImageMagick used to draw the preview, and its own SVG renderer restarts each
    `tspan` at its parent's `x`, which set the italic `s` on top of the `(` in every
    bound line. The SVG and the PDF were always right; only the preview carried it.
    cairosvg is a declared dependency and already draws the PDF in this same command,
    so every raster of one drawing now agrees, and no external tool has to be
    installed.

    The size guard is what stops a resized canvas from leaving a stale export behind:
    the receipt names the canvas, so a raster drawn at another size is refused rather
    than written. Crops are always derived again, since a matching size and receipt
    cannot distinguish an old shortened-viewport render from the full raster's pixels.
    """
    stamped = prepared_png_export(
        export, svg_text, full_png=full_png, preserve_edition=preserve_edition
    )
    if export.path.is_file() and export.path.read_bytes() == stamped:
        return
    with atomic_output_file(export.path, make_parents=True) as temporary:
        temporary.write_bytes(stamped)


def prepared_png_export(
    export: RasterExport,
    svg_text: str,
    *,
    full_png: bytes | None = None,
    preserve_edition: bool = False,
) -> bytes:
    """Produce one guarded export candidate without publishing it."""
    if export.crop_units is None and _png_matches_summary(export, svg_text):
        return export.path.read_bytes()
    stamped = png_export_bytes(export, svg_text, full_png=full_png)
    if preserve_edition and export.path.is_file() and export.path.read_bytes() != stamped:
        raise ValueError(
            f"{export.path.name} would change under its existing infographic version; "
            "cut a patch or minor successor before correcting the export"
        )
    return stamped


def png_export_bytes(
    export: RasterExport, svg_text: str, *, full_png: bytes | None = None
) -> bytes:
    """One raster of the SVG, with its receipt, as bytes and without writing it.

    Apart from `_update_png_export` so the cost of drawing an export can be measured
    (`devtools.measure_release_assets`) by the code that draws it, without touching the
    retained file. A crop reuses a validated full raster at the same scale when supplied;
    otherwise it draws the complete SVG before retaining the requested pixels.
    """
    source_sha256 = hashlib.sha256(svg_text.encode("utf-8")).hexdigest()
    if export.crop_units is not None:
        from PIL import Image  # noqa: PLC0415

        if not 0 < export.crop_units <= export.canvas_height:
            raise ValueError(f"PNG {export.role} crop falls outside its full canvas")
        if full_png is None:
            full_png = png_export_bytes(replace(export, crop_units=None), svg_text)
        full_receipt = png_summary_receipt(full_png)
        expected_receipt = (
            export.width,
            export.canvas_height * export.scale,
            source_sha256,
        )
        if full_receipt != expected_receipt:
            raise ValueError(
                f"PNG {export.role} crop source dimensions or SVG receipt do not "
                "match its full canvas"
            )
        with Image.open(BytesIO(full_png)) as full, BytesIO() as output:
            full.crop((0, 0, export.width, export.height)).save(output, format="PNG")
            content = output.getvalue()
    else:
        # SVG construction and receipt checks do not need the native Cairo library.
        import cairosvg  # noqa: PLC0415

        atlas_print_font.register_print_fonts()
        content = cairosvg.svg2png(
            bytestring=svg_text.encode("utf-8"),
            output_width=export.width,
            output_height=export.height,
            background_color="white",
        )
        if not isinstance(content, bytes):  # pragma: no cover - cairosvg returns bytes here
            raise TypeError("cairosvg returned no PNG bytes")
    stamped = _png_with_summary_source(content, source_sha256)
    width, height, _source_sha256 = png_summary_receipt(stamped)
    if (width, height) != (export.width, export.height):
        raise ValueError(
            f"PNG {export.role} dimensions are {width}x{height}; expected "
            f"{export.width}x{export.height}"
        )
    return stamped


def _update_png_exports(
    canvas: CompositeCanvas, svg_text: str, *, preserve_edition: bool = False
) -> None:
    """Redraw every raster of one composite from the SVG this run produced."""
    full_exports: dict[int, RasterExport] = {}
    for export in canvas.rasters:
        full_export = full_exports.get(export.scale) if export.crop_units is not None else None
        _update_png_export(
            export,
            svg_text,
            full_png=full_export.path.read_bytes() if full_export is not None else None,
            preserve_edition=preserve_edition,
        )
        if export.crop_units is None:
            full_exports[export.scale] = export


def _composite_pdf_problems(
    canvas: CompositeCanvas, svg_text: str, *, pdf_path: Path | None = None
) -> list[str]:
    """Report one composite's PDF export against the SVG this build produced.

    The PDF is written by `render_composite_pdf`, which owns the page geometry and
    keeps its own `--check`. This reads the receipt that module writes so the atlas
    check reports the whole family, rather than passing three of four exports and
    leaving the reader to run a second command to learn about the fourth.
    """
    pdf = pdf_path or render_composite_pdf.composite_pdf(canvas.spec.stem)
    name = f"atlas/known-best/{pdf.name}"
    if not pdf.is_file():
        return [f"missing {name}"]
    try:
        recorded = render_composite_pdf.pdf_receipt(pdf.read_bytes())
    except ValueError:
        return [f"{name} is not a readable PDF"]
    if recorded != hashlib.sha256(svg_text.encode("utf-8")).hexdigest():
        return [f"missing or stale {name} export receipt"]
    expected_version = render_composite_pdf.svg_metadata(svg_text).get(
        IDENTITY_VERSION_KEY, LEGACY_INFOGRAPHIC_VERSION
    )
    try:
        version = render_composite_pdf.pdf_version(pdf.read_bytes())
    except ValueError as error:
        return [f"{name} has an invalid infographic edition: {error}"]
    if version != expected_version:
        return [f"{name} carries another infographic edition than {expected_version}"]
    return []


@cache
def _build_case(n: int, plan: SourcePlan) -> BuiltCase:
    case = _frontier_case(n)
    witness = _build_witness(case, plan)
    if not _adopted(case, pictured_source_key(case)):
        # An adopted house is drawn as its certificate states it (`upper_bound_houses`);
        # the registered n = 211 orientation belongs to de Winter's parent, which the
        # adoption of 11 October 2026 replaced there.
        witness = orient_atlas_witness(witness)
    problems = check_witness_semantics(witness)
    if problems:
        raise ValueError(f"{witness['id']}: {problems[0]}")
    witness_text = witness_document(witness, schema="../witness.schema.yaml")
    return BuiltCase(case, plan, witness, witness_text, _render(witness))


def _build_case_unit(unit: tuple[int, SourcePlan]) -> BuiltCase:
    """One case, addressed by value, so `pool.map` can carry the work to a worker.

    `_build_case` takes two arguments and `pool.map` passes one; a lambda or a `partial`
    over a memoized function is not picklable, and a named module-level adapter is.
    """
    return _build_case(*unit)


def built_cases(numbers: Sequence[int], workers: int) -> list[BuiltCase]:
    """Every named case, built in the order given, serially or through a process pool.

    The per-case work is embarrassingly parallel and it is nearly all of this module's
    cost: each case reads its own source, normalizes one witness, checks that witness's
    semantics and renders one house SVG, and no case reads another's output. Measured on
    2026-09-07 at `n=1..324`, `build_known_best_atlas --check` was 691.19s of the 703.28s
    validation step that carries it and of which the other seven subcommands were 12.09s,
    so this loop is the step. The corpus divides well, too: 52,650 squares over 324 units
    whose largest is one 324-square rendering, so no single unit can hold the wall up.

    `workers` is the pool size, and `1` runs in this process rather than through a pool,
    because a one-worker pool is a subprocess and a protocol for no concurrency at all.
    Who chooses the count matters more than the count: the CLI asks
    `sqpack.workers.worker_count`, which reads the `PACK_JOBS` cap the gate exports to
    every step -- the same contract `screen_translation_escape`, `check_golden_basins`
    and `check_soundness_perimeter` use -- while every in-process caller takes the serial
    default, which is what `expected_outputs` exists to keep.

    Order is the corpus's, whichever way it ran. `pool.map` yields by submission index
    rather than by completion, so the outputs are built in the order the serial loop
    built them in, which is what lets `check` compare them byte for byte.
    """
    plans = source_plans()
    units = [(n, plans[n]) for n in numbers]
    count = max(1, min(workers, len(units)))
    if count == 1:
        return [_build_case(n, plan) for n, plan in units]
    with ProcessPoolExecutor(max_workers=count) as pool:
        return list(pool.map(_build_case_unit, units))


def _frontier_with_witness(case: FrontierCase, witness_id: str) -> str:
    prefix, frontmatter, body = case.text.split("---\n", 2)
    del prefix
    lines = frontmatter.splitlines()
    start = next(
        (index for index, line in enumerate(lines) if line.startswith("    witnesses:")), None
    )
    if start is None:
        raise ValueError(f"{case.path.name}: reported upper bound has no witnesses field")
    end = start + 1
    while end < len(lines):
        line = lines[end]
        indent = len(line) - len(line.lstrip())
        if line.strip() and indent <= 4 and not line.startswith("    - "):
            break
        end += 1
    existing = safe_load("\n".join(lines[start:end]))["witnesses"] or []
    if not isinstance(existing, list) or not all(isinstance(item, str) for item in existing):
        raise ValueError(f"{case.path.name}: witnesses must be a list of identifiers")
    witnesses = [*existing]
    if witness_id not in witnesses:
        witnesses.append(witness_id)
    lines[start:end] = ["    witnesses:", *(f"    - {item}" for item in witnesses)]
    return "---\n" + "\n".join(lines) + "\n---\n" + body


def _manifest_entry(built: BuiltCase) -> dict:
    n = built.frontier.n
    plan = built.source
    if plan.kind == "exact-grid":
        derivation = "canonical row-major subset of an exact integer grid"
    elif plan.kind == "kingbird-derived-facts":
        derivation = "deterministic reuse of retained Witness/v2 numerical center/angle facts"
    elif plan.kind == PACKET_KIND:
        if pictured_source_key(built.frontier) == gupta_houses.reports.SOURCE_KEY:
            derivation = (
                "complete exact rational source geometry and retained dual native results"
            )
        elif pictured_source_key(built.frontier) == ryxu_houses.SOURCE_KEY:
            derivation = (
                "complete undilated Q(sqrt2) geometry and retained dual exact results"
                if n == 51
                else "exact rational half-angle geometry and retained dual exact results"
            )
        else:
            derivation = (
                "exact rational half-angle conversion of retained source facts, checked "
                "with exact predicates"
                if plan.path == evand_reports.fact_path()
                or _squish_layer(n, plan.path) is not None
                or _refinement_source(n, plan.path) is not None
                else "deterministic reuse of a source packet's retained Witness/v2 facts"
            )
    elif n == plan.source_n:
        derivation = "direct normalization of complete source geometry"
    else:
        derivation = (
            f"documented subpacking of n={plan.source_n}; retained the first {n} "
            "source-order squares"
        )
    claim = built.witness["claim"]
    source = {
        "kind": plan.kind,
        "path": _relative(
            SOURCE_MANIFEST if plan.kind == "kingbird-derived-facts" else plan.path
        ),
        "source_n": plan.source_n,
        "listed_n": list(plan.listed_n),
        "derivation": derivation,
    }
    if plan.url:
        source["url"] = plan.url
    return {
        "n": n,
        "frontier_path": _relative(built.frontier.path),
        "reported_side": built.frontier.side,
        "source": source,
        "witness": {
            "id": built.witness["id"],
            "path": f"witnesses/known-best/n-{n:03d}.yaml",
            "coordinate_provenance": claim["coordinate_provenance"],
            "method": claim["method"],
            **({"tolerance": claim["tolerance"]} if "tolerance" in claim else {}),
        },
        "rendering": {
            "path": f"atlas/known-best/rendering/n-{n:03d}.svg",
            "renderer": "sqpack deterministic house renderer",
        },
        "chunk_annotation": {
            "status": "calibration",
            "path": "atlas/known-best/chunk-partitions.json",
            "note": (
                "Derived bounded lattice-partition calibration; no H-044 verdict. "
                "Recompute after the complete grammar and prospective split are frozen."
            ),
        },
    }


def expected_outputs(workers: int = 1) -> tuple[dict[Path, str], dict]:
    """Every derived artifact of the data layer, and the manifest describing them.

    The composites are not among them: a composite is drawn under an identity
    (`expected_composite`), on demand, and its retained copy may trail these.

    Callers get copies so the memo cannot be mutated underneath them.

    `workers` defaults to 1 rather than to the shared worker policy, and that is the
    safety property rather than a missing wire-up. A pool worker is a fresh process that
    re-imports this module, so it does not see a module-level source root a caller has
    repointed -- which is exactly what
    `test_known_best_rejects_corrupted_retained_unitsquare_svg` does when it points
    `UNITSQUARE_ROOT` at a corrupted copy and expects the digest check to refuse it. Every
    in-process caller therefore gets the serial build, and only `main` resolves a count
    from `PACK_JOBS`.
    """
    outputs, manifest = _expected_outputs(workers)
    return dict(outputs), copy.deepcopy(manifest)


def _manifest_document(entries: list[dict], composites: list[dict]) -> dict:
    """The manifest, given the per-case entries and the composite records.

    Factored out of `_expected_outputs` so a sampled check can re-derive everything a
    manifest says about itself -- its contract, its declared range, its policy, its
    generator and its composites -- from the retained entries, without rebuilding the 324
    cases those entries describe.
    """
    return {
        "softschema": {
            "contract": "packing.squares:KnownBestAtlas/v1",
            "schema": "known-best-atlas.schema.yaml",
            "envelope": "atlas",
            "status": "enforced",
        },
        "atlas": {
            "range": range_record(CORPUS),
            "generated_by": GENERATOR,
            "policy": {
                "source_layer": (
                    "exact canonical grids, retained Kingbird derived numerical facts, "
                    "source packets' retained derived facts, or immutable UnitSquare "
                    "renderings"
                ),
                "witness_layer": "lossless where possible; limitations explicit otherwise",
                "rendering_layer": "repository deterministic house renderer",
                "annotation_layer": "derived and excluded from grammar validation until frozen",
            },
            # A list rather than a single record: the corpus publishes one composite
            # today and the geometry of a second is a second specification, so the shape
            # that describes them does not change when one is added.
            "composites": composites,
            "entries": entries,
        },
    }


def range_record(cases: CorpusRange) -> dict:
    """A closed range, as the records state it.

    `count` is written out rather than left to the reader because it is what a consumer
    checks against the number of entries; it is derived here, so the two cannot drift.
    """
    return {"first_n": cases.first_n, "last_n": cases.last_n, "count": cases.count}


def _raster_record(export: RasterExport, derived_from: str) -> dict:
    record = {
        "derived_from": derived_from,
        "height": export.height,
        "path": export.name,
        "scale": export.scale,
        "width": export.width,
    }
    if export.crop_units is not None:
        record["top_crop"] = True
    return record


def _composite_record(canvas: CompositeCanvas) -> dict:
    """One composite, as the manifest describes it.

    Logical rows and columns come from the specification; canvas dimensions come from
    its bound segment plan. Production callers resolve that plan before recording it,
    so the record cannot claim an export size the drawing does not have.
    """
    composite = canvas.spec
    svg_path = f"atlas/known-best/{composite.svg_name}"
    record = {
        "stem": composite.stem,
        "range": range_record(composite.cases),
        "columns": composite.columns,
        "rows": composite.rows,
        "layout": composite.layout,
        "renderer": "sqpack deterministic composite renderer",
        "square_count": composite.square_count,
        "svg": {
            "height": canvas.height,
            "path": svg_path,
            "width": canvas.width,
        },
    }
    for export in canvas.rasters:
        record[export.manifest_key] = _raster_record(export, svg_path)
    return record


#: Every case built in this process, by worker count and `n`. `clear_build_caches` empties
#: it with the other memos.
_BUILT: dict[tuple[int, int], BuiltCase] = {}


def _built(numbers: Sequence[int], workers: int) -> tuple[BuiltCase, ...]:
    """The named cases, each built at most once per worker count, in the order named.

    The data layer and the composite comparison both read built cases, and each would
    otherwise pay for its own build. Memoizing case by case rather than corpus by corpus
    lets a composite be drawn from its own cases alone: the `n = 1..100` poster's cases
    were 43 of the 2,880 seconds the 324 cases took to build on 2026-10-19 (four workers,
    a loaded four-cpu host, before that day's economy in `sqpack.witness._margin_summary`),
    because the adopted houses' exact replays sit above n = 100. The whole `--check`
    builds the corpus first, so its composites are drawn from the memo.
    """
    missing = [n for n in numbers if (workers, n) not in _BUILT]
    for item in built_cases(missing, workers):
        _BUILT[workers, item.frontier.n] = item
    return tuple(_BUILT[workers, n] for n in numbers)


def _built_corpus(workers: int) -> tuple[BuiltCase, ...]:
    """Every case, built once for a worker count."""
    return _built(CORPUS.numbers, workers)


@cache
def _expected_outputs(workers: int) -> tuple[dict[Path, str], dict]:
    plans = source_plans()
    source_index = _source_index(plans)
    built = _built_corpus(workers)
    outputs: dict[Path, str] = {SOURCE_MANIFEST: _json_text(source_index)}
    for item in built:
        n = item.frontier.n
        outputs[WITNESS_ROOT / f"n-{n:03d}.yaml"] = item.witness_text
        outputs[RENDER_ROOT / f"n-{n:03d}.svg"] = item.rendering_text
        outputs[item.frontier.path] = _frontier_with_witness(
            item.frontier, str(item.witness["id"])
        )
    entries = [_manifest_entry(item) for item in built]
    manifest = _manifest_document(
        entries,
        [_composite_record(canvas) for canvas in resolved_composites(entries)],
    )
    outputs[MANIFEST] = _manifest_text(manifest)
    return outputs, manifest


def _cards(built: Sequence[BuiltCase], canvas: CompositeCanvas) -> list[BuiltCase]:
    """The cases one composite draws, in its order."""
    wanted = set(canvas.spec.numbers)
    return [item for item in built if item.frontier.n in wanted]


def expected_composite(
    canvas: CompositeCanvas, identity: CompositeIdentity, workers: int = 1
) -> str:
    """One composite drawn from freshly built cases, under `identity`.

    This is the expensive drawing, from cases re-derived from their sources, and it is
    what the whole `--check` compares a retained composite with. `workers` is as
    `expected_outputs` has it, and the case builds are shared with it: only the cases the
    composite draws are built, and none that `expected_outputs` has built already.
    """
    wanted = set(canvas.spec.numbers)
    return render_known_best_summary_svg(
        list(_built([n for n in CORPUS.numbers if n in wanted], workers)), canvas, identity
    )


def retained_cases(numbers: Sequence[int]) -> list[BuiltCase]:
    """The named cases as the retained records state them, without rebuilding one.

    What a composite is drawn from. The drawing reads a case's number and its witness
    and nothing else, and re-deriving 324 witnesses from their sources was 397 of the
    415 seconds a redraw took (`devtools.measure_release_assets --timings`, 2026-10-01),
    all of it spent proving again what `--check` proves already. Both composites drawn
    from these are byte for byte what the whole rebuild draws, which
    `test_known_best_composite_contains_every_case_and_square` holds.
    """
    scoped = [
        n
        for n in numbers
        if n in squish_second.NUMBERS
        and pictured_source_key(_frontier_case(n)) == squish_second.SOURCE_KEY
    ]
    if scoped:
        squish_house.check_houses(scoped)
    ryxu = [
        n
        for n in numbers
        if n in ryxu_houses.NUMBERS
        and pictured_source_key(_frontier_case(n)) == ryxu_houses.SOURCE_KEY
    ]
    if ryxu:
        ryxu_houses.check_houses(ryxu)
    gupta = [
        n
        for n in numbers
        if n in gupta_houses.NUMBERS
        and pictured_source_key(_frontier_case(n)) == gupta_houses.reports.SOURCE_KEY
    ]
    if gupta:
        gupta_houses.check_houses(gupta)
    evand_scoped = [
        n
        for n in numbers
        if n in evand_reports.NUMBERS
        and pictured_source_key(_frontier_case(n)) == evand_reports.SOURCE_KEY
    ]
    if evand_scoped:
        evand_houses.check_houses(evand_scoped)
    adopted = [
        n
        for n in numbers
        if _adopted(_frontier_case(n), pictured_source_key(_frontier_case(n)))
    ]
    if adopted:
        adopted_houses.check_houses(adopted)
    plans = source_plans()
    cases = []
    for n in numbers:
        witness_path = WITNESS_ROOT / f"n-{n:03d}.yaml"
        cases.append(
            BuiltCase(
                _frontier_case(n),
                plans[n],
                dict(load_witness(witness_path, fallback_schema=WITNESS_SCHEMA)),
                witness_path.read_text(encoding="utf-8"),
                (RENDER_ROOT / f"n-{n:03d}.svg").read_text(encoding="utf-8"),
            )
        )
    return cases


def update(workers: int = 1) -> None:
    """Rewrite the data layer: witnesses, renderings, manifest and frontier links.

    The composites are left alone. They are redrawn by `update_composites`, at a
    version bump or on demand, and until then say which data they show; a data change
    that rewrote them was eight binaries and several megabytes a commit.
    """
    squish_house.guard_house_outputs(list(CORPUS.numbers))
    refinement_houses.guard_house_outputs(list(CORPUS.numbers))
    ryxu_houses.guard_house_outputs(list(CORPUS.numbers))
    gupta_houses.guard_house_outputs(list(CORPUS.numbers))
    evand_houses.guard_house_outputs(list(CORPUS.numbers))
    adopted_houses.guard_house_outputs(list(CORPUS.numbers))
    clear_build_caches()
    outputs, manifest = expected_outputs(workers)
    # Derive the figure from the geometry being published, not the old manifest.
    # Finish both producers and serialization before the first retained-file write.
    figure = build_composite_figure_data.build_record(
        atlas_entries={entry["n"]: entry for entry in manifest["atlas"]["entries"]}
    )
    outputs = {
        **outputs,
        build_composite_figure_data.RECORD: retained_json.dumps(
            figure, sort_keys=True, ensure_ascii=False
        ),
    }
    for path, content in sorted(outputs.items(), key=lambda item: item[0].as_posix()):
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.is_file() and path.read_text(encoding="utf-8") == content:
            continue
        with atomic_output_file(path) as temporary:
            temporary.write_text(content, encoding="utf-8")
    _figure_entries.cache_clear()
    load_rigidity_context.cache_clear()
    print(
        f"known-best atlas updated: {CORPUS.count} witnesses, {CORPUS.count} house "
        f"renderings, {CORPUS.count} frontier links; the {len(COMPOSITES)} "
        f"composite{_plural(len(COMPOSITES))} are redrawn by --update-composites"
    )
    for note in composite_findings().notes:
        print(note)


def update_selected(numbers: Sequence[int], workers: int = 1) -> None:
    """Refresh selected geometry, refusing any change in the retained remainder.

    Source selection and displayed side must agree with the old manifest outside the
    requested scope. Each selected witness is rebuilt through the ordinary strict
    producer; all other manifest and figure entries and geometry files are preserved.
    Derivation and serialization finish before publishing any file, so a refused scope
    or failed selected build leaves every retained output unchanged.
    """
    squish_house.guard_house_outputs(list(numbers))
    refinement_houses.guard_house_outputs(list(numbers))
    ryxu_houses.guard_house_outputs(list(numbers))
    gupta_houses.guard_house_outputs(list(numbers))
    evand_houses.guard_house_outputs(list(numbers))
    adopted_houses.guard_house_outputs(list(numbers))
    selected = set(numbers)
    if not selected or len(selected) != len(numbers) or not selected <= set(CORPUS.numbers):
        raise ValueError("selected atlas refresh requires unique corpus counts")
    clear_build_caches()
    retained: list[dict] = json.loads(MANIFEST.read_text())["atlas"]["entries"]
    if [row["n"] for row in retained] != list(CORPUS.numbers):
        raise ValueError("selected atlas refresh requires a complete retained corpus")
    plans = source_plans()
    for row in retained:
        n = row["n"]
        if n in selected:
            continue
        plan = plans[n]
        expected_path = SOURCE_MANIFEST if plan.kind == "kingbird-derived-facts" else plan.path
        if (
            row["reported_side"] != _frontier_case(n).side
            or row["source"]["kind"] != plan.kind
            or row["source"]["path"]
            != expected_path.relative_to(REPOSITORY_ROOT / "packing").as_posix()
            or row["source"].get("url", "") != plan.url
        ):
            raise ValueError(f"unselected n={n} changed; use the complete atlas producer")
    built = built_cases(numbers, workers)
    replacement: dict[int, dict] = {item.frontier.n: _manifest_entry(item) for item in built}
    entries = [replacement.get(row["n"], row) for row in retained]
    prospective_figure = build_composite_figure_data.build_record(
        atlas_entries={entry["n"]: entry for entry in entries}
    )
    retained_figure = load_figure_record()
    figure_entries = {}
    for name, figure in (
        ("retained", retained_figure),
        ("derived", prospective_figure["figure"]),
    ):
        rows = figure["entries"]
        if [row["n"] for row in rows] != list(CORPUS.numbers):
            raise ValueError(f"selected atlas refresh requires a complete {name} figure corpus")
        figure_entries[name] = {row["n"]: row for row in rows}
    for n in CORPUS.numbers:
        if n not in selected and figure_entries["retained"][n] != figure_entries["derived"][n]:
            raise ValueError(
                f"unselected figure n={n} changed; use the complete atlas producer"
            )
    manifest = _manifest_document(
        entries, [_composite_record(canvas) for canvas in resolved_composites(entries)]
    )
    outputs = {
        build_composite_figure_data.RECORD: retained_json.dumps(
            prospective_figure, sort_keys=True, ensure_ascii=False
        ),
        MANIFEST: _manifest_text(manifest),
        SOURCE_MANIFEST: _json_text(_source_index(plans)),
    }
    for item in built:
        n = item.frontier.n
        outputs[WITNESS_ROOT / f"n-{n:03d}.yaml"] = item.witness_text
        outputs[RENDER_ROOT / f"n-{n:03d}.svg"] = item.rendering_text
        outputs[item.frontier.path] = _frontier_with_witness(
            item.frontier, str(item.witness["id"])
        )
    for path, text in outputs.items():
        if path.is_file() and path.read_text(encoding="utf-8") == text:
            continue
        with atomic_output_file(path, make_parents=True) as temporary:
            temporary.write_text(text, encoding="utf-8")
    _figure_entries.cache_clear()
    load_rigidity_context.cache_clear()
    print(
        f"Selected atlas refreshed: {len(selected)} geometries; "
        f"{CORPUS.count - len(selected)} entries preserved"
    )


def _git_result(*arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(REPOSITORY_ROOT), *arguments],
        capture_output=True,
        text=True,
        check=False,
    )


def drawable_identity() -> CompositeIdentity:
    """What a composite drawn now says of itself, or a refusal to draw one.

    The drawing is stamped with the pinned data revision, so the pin has to be the data
    the working tree holds: git's last data commit, with nothing uncommitted on top of
    it. Otherwise the stamp would name data the cards do not show, which is the one
    thing the stamp is for. Drawing therefore needs a repository, which rendering a page
    never does; a composite is drawn by a person at a desk, not by the deploy.
    """
    try:
        live = data_revision(REPOSITORY_ROOT)
        day = commit_date(REPOSITORY_ROOT, DATA_REVISION)
    except RuntimeError as error:
        raise ValueError(
            f"a composite is stamped with the data commit it shows, and {error}"
        ) from error
    if live != DATA_REVISION:
        raise ValueError(
            f"the data changed at {live[:12]} and release.py still pins "
            f"{DATA_REVISION[:12]}: run `python -m devtools.release_pin --update`, "
            "commit it, then draw"
        )
    dirty = _git_result("status", "--porcelain", "--", *data_pathspec())
    if dirty.returncode or dirty.stdout.strip():
        raise ValueError(
            "the data has uncommitted changes, so a composite drawn now would show data "
            "its stamp does not name; commit them and re-pin first:\n"
            + (dirty.stdout.rstrip() or dirty.stderr.strip())
        )
    return CompositeIdentity(DATA_REVISION, day, INFOGRAPHIC_VERSION)


def retained_identity(svg_text: str) -> CompositeIdentity:
    """The record a retained composite carries of what it was drawn from."""
    values = render_composite_pdf.svg_metadata(svg_text)
    missing = [key for key in (IDENTITY_REVISION_KEY, IDENTITY_DATE_KEY) if key not in values]
    if missing:
        raise ValueError(
            f"records no {' or '.join(missing)}: it does not say what data it was drawn "
            "from; redraw it with --update-composites"
        )
    return CompositeIdentity(
        values[IDENTITY_REVISION_KEY],
        values[IDENTITY_DATE_KEY],
        values.get(IDENTITY_VERSION_KEY, LEGACY_INFOGRAPHIC_VERSION),
    )


def _without_composite_geometry(document: dict, envelope: str) -> dict:
    unchanged = copy.deepcopy(document)
    for composite in unchanged[envelope]["composites"]:
        for key in ("columns", "rows", "layout"):
            composite.pop(key, None)
        for key in ("svg", "png_preview", "png_high_resolution", "png_link_preview_card"):
            if key in composite:
                composite[key].pop("width", None)
                composite[key].pop("height", None)
    return unchanged


def update_composite_records() -> None:
    """Refresh layout facts, refusing changes to cases, sources, or legend totals.

    Read retained witnesses instead of re-deriving their feasibility receipts. Both
    documents pass preflight before either is written, so a layout refresh cannot
    silently import a data change or repair unrelated record drift.
    """
    figure_path = build_composite_figure_data.RECORD
    retained_figure = json.loads(figure_path.read_text(encoding="utf-8"))
    retained_manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    problems, entries = _retained_problems(
        composite_records=retained_manifest["atlas"]["composites"]
    )
    if problems or entries is None:
        raise ValueError(
            "unrelated retained atlas discrepancies prevent a layout refresh:\n  "
            + "\n  ".join(problems[:20])
        )
    expected_figure = build_composite_figure_data.build_record()
    expected_entries = [_manifest_entry(case) for case in retained_cases(CORPUS.numbers)]
    expected_manifest = _manifest_document(
        expected_entries,
        [_composite_record(canvas) for canvas in resolved_composites(expected_entries)],
    )
    for envelope, retained, expected in (
        ("figure", retained_figure, expected_figure),
        ("atlas", retained_manifest, expected_manifest),
    ):
        if _without_composite_geometry(retained, envelope) != _without_composite_geometry(
            expected, envelope
        ):
            raise ValueError(
                f"unrelated {envelope} facts differ; a layout refresh changes only geometry"
            )
    outputs = (
        (figure_path, retained_json.dumps(expected_figure, sort_keys=True, ensure_ascii=False)),
        (MANIFEST, _manifest_text(expected_manifest)),
    )
    for path, content in outputs:
        if path.read_text(encoding="utf-8") != content:
            with atomic_output_file(path) as temporary:
                temporary.write_text(content, encoding="utf-8")
    _figure_entries.cache_clear()
    print("known-best composite records refreshed: layout only; case facts preserved")


def _published_composite_text(path: Path) -> str:
    """The immutable main drawing, separate from a retained review candidate."""
    relative = path.relative_to(REPOSITORY_ROOT).as_posix()
    result = _git_result("show", f"origin/main:{relative}")
    if result.returncode:
        raise ValueError(f"the published main drawing is unavailable: {relative}")
    return result.stdout


def validate_composite_redraws(
    drawings: Sequence[tuple[CompositeCanvas, str]], identity: CompositeIdentity
) -> None:
    """Keep the published edition immutable and a selected successor fixed in review."""
    validate_release_impacts()
    if identity.version != component_version("infographics"):
        raise ValueError("the infographic redraw must use its current owning edition")
    expected_paths = {canvas.svg_path for canvas in resolved_composites()}
    if (
        len(drawings) != len(expected_paths)
        or {canvas.svg_path for canvas, _svg_text in drawings} != expected_paths
    ):
        raise ValueError("the infographic redraw requires the complete pair")
    published = release.published_infographic_version(REPOSITORY_ROOT)
    if identity.version != published:
        validate_release_impacts(
            externally_changed=("infographics",),
            previous_versions={"infographics": published},
        )
    for canvas, svg_text in drawings:
        if retained_identity(svg_text) != identity:
            raise ValueError(
                f"{_relative(canvas.svg_path)} has a mixed infographic redraw identity"
            )
        retained = canvas.svg_path
        if retained.is_file():
            previous_identity = retained_identity(retained.read_text(encoding="utf-8"))
            if previous_identity.version not in {published, identity.version}:
                raise ValueError(
                    "the retained infographic version is neither main "
                    "nor its selected successor"
                )
        if identity.version == published and svg_text != _published_composite_text(retained):
            raise ValueError(
                f"{_relative(retained)} would change under existing infographic version "
                f"{identity.version}; cut its patch or minor successor first"
            )


class CompositePromotionError(RuntimeError):
    """Publication rollback failed; external staging backups must be retained."""


def staged_composite_family(
    drawings: Sequence[tuple[CompositeCanvas, str]], identity: CompositeIdentity, stage: Path
) -> dict[Path, Path]:
    """Stage every vector and export and verify the whole family before promotion."""
    validate_composite_redraws(drawings, identity)
    stage.mkdir(parents=True, exist_ok=True)
    outputs: dict[Path, Path] = {}
    for canvas, svg_text in drawings:
        staged = stage / canvas.svg_path.name
        staged.write_text(svg_text, encoding="utf-8")
        outputs[canvas.svg_path] = staged
    for canvas, svg_text in drawings:
        preserve_edition = identity.version == release.published_infographic_version(
            REPOSITORY_ROOT
        )
        full_pngs: dict[int, bytes] = {}
        for export in canvas.rasters:
            content = prepared_png_export(
                export,
                svg_text,
                full_png=full_pngs.get(export.scale) if export.crop_units is not None else None,
                preserve_edition=preserve_edition,
            )
            staged = stage / export.path.name
            staged.write_bytes(content)
            outputs[export.path] = staged
            if export.crop_units is None:
                full_pngs[export.scale] = content
        pdf = render_composite_pdf.composite_pdf(canvas.spec.stem)
        content = render_composite_pdf.prepared_pdf(
            svg_text, pdf.read_bytes() if pdf.is_file() else None
        )
        staged = stage / pdf.name
        staged.write_bytes(content)
        outputs[pdf] = staged
    _require_valid_composite_family(outputs)
    return outputs


def _require_valid_composite_family(outputs: Mapping[Path, Path] | None = None) -> None:
    if outputs is not None:
        expected: set[Path] = set()
        for canvas in resolved_composites():
            expected.add(canvas.svg_path)
            expected.update(export.path for export in canvas.rasters)
            expected.add(render_composite_pdf.composite_pdf(canvas.spec.stem))
        if set(outputs) != expected:
            raise ValueError("staging requires every configured SVG, PNG and PDF")
    findings = composite_findings(outputs=outputs)
    if findings.problems:
        raise ValueError(
            "composite family failed validation:\n  " + "\n  ".join(findings.problems[:20])
        )
    if outputs is not None:
        for canvas in resolved_composites():
            svg_text = outputs[canvas.svg_path].read_text(encoding="utf-8")
            stated = render_composite_pdf.pdf_date_text(
                render_composite_pdf.svg_data_date(svg_text)
            )
            pdf = render_composite_pdf.composite_pdf(canvas.spec.stem)
            if render_composite_pdf.pdf_dates(outputs[pdf].read_bytes()) != {
                "CreationDate": stated,
                "ModDate": stated,
            }:
                raise ValueError(
                    f"staged {pdf.name} has PDF dates other than its SVG's data date"
                )


def _promote_composite_file(destination: Path, staged: Path) -> None:
    with atomic_output_file(destination, make_parents=True) as temporary:
        shutil.copy2(staged, temporary)


def promote_composite_family(outputs: Mapping[Path, Path], stage: Path) -> None:
    """Promote validated candidates; restore all old finals if promotion fails."""
    _require_valid_composite_family(outputs)
    backups = stage / "backups"
    backups.mkdir(exist_ok=True)
    previous: dict[Path, Path | None] = {}
    for index, destination in enumerate(outputs):
        if destination.is_file():
            backup = backups / str(index)
            shutil.copy2(destination, backup)
            previous[destination] = backup
        else:
            previous[destination] = None
    attempted: list[Path] = []
    try:
        for destination, candidate in outputs.items():
            if destination.is_file() and destination.read_bytes() == candidate.read_bytes():
                continue
            attempted.append(destination)
            _promote_composite_file(destination, candidate)
        _require_valid_composite_family()
    except BaseException as error:
        failures = []
        for destination in reversed(attempted):
            try:
                backup = previous[destination]
                if backup is None:
                    destination.unlink(missing_ok=True)
                else:
                    _promote_composite_file(destination, backup)
            # Any rollback failure must retain recovery evidence, including cancellation.
            except BaseException as rollback_error:  # noqa: BLE001
                failures.append(f"{destination.name}: {rollback_error}")
        if failures:
            raise CompositePromotionError(
                f"composite promotion failed and rollback was incomplete; keep backups at "
                f"{backups}: {'; '.join(failures)}"
            ) from error
        raise


def update_composites() -> None:
    """Redraw both composites and every export, from the retained witnesses.

    Run at a version bump and on demand, never because the data moved. The drawing is
    made from the retained records, so they are held to their own cheap checks first:
    a composite drawn from a manifest or a figure record that is stale would be stale
    the same way. Whether the retained witnesses are what their sources give is the
    whole `--check`, which is not repeated here.
    """
    identity = drawable_identity()
    build_composite_figure_data.check()
    _figure_entries.cache_clear()
    problems, _entries = _retained_problems()
    if problems:
        raise ValueError(
            "the retained atlas records disagree with each other, so a composite drawn "
            "from them would too; run --update first:\n  " + "\n  ".join(problems[:20])
        )
    cases = retained_cases(CORPUS.numbers)
    drawings = [
        (canvas, render_known_best_summary_svg(_cards(cases, canvas), canvas, identity))
        for canvas in resolved_composites()
    ]
    stage = Path(mkdtemp(prefix="sqpack-infographic-family-"))
    retain_backups = False
    try:
        outputs = staged_composite_family(drawings, identity, stage)
        promote_composite_family(outputs, stage)
    except CompositePromotionError:
        retain_backups = True
        raise
    finally:
        if not retain_backups:
            shutil.rmtree(stage)
    rasters = sum(len(canvas.rasters) for canvas, _svg_text in drawings)
    print(
        f"known-best composites redrawn from {identity.stamp}, data of "
        f"{identity.data_date}: {len(COMPOSITES)} SVG, {rasters} PNG rasters, "
        f"{len(COMPOSITES)} PDF"
    )


def _composite_write_problems(outputs: Mapping[Path, str]) -> list[str]:
    """One problem for each composite the data layer would write.

    The composites are not part of the data layer `--update` writes: they are drawn
    apart, under the record of the data each was drawn from, and redrawn on demand.
    """
    return [
        f"the data layer would write the composite {_relative(canvas.svg_path)}"
        for canvas in COMPOSITES
        if canvas.svg_path in outputs
    ]


def check(workers: int = 1) -> None:
    outputs, manifest = expected_outputs(workers)
    # Held here, where the whole data layer is built anyway, rather than by building it
    # again.
    problems = _composite_write_problems(outputs)
    for path, expected in sorted(outputs.items(), key=lambda item: item[0].as_posix()):
        if not path.is_file():
            problems.append(f"missing {_relative(path)}")
        elif path.read_text(encoding="utf-8") != expected:
            problems.append(f"stale {_relative(path)}")
    expected_witnesses = {f"n-{n:03d}.yaml" for n in CORPUS.numbers}
    expected_renderings = {f"n-{n:03d}.svg" for n in CORPUS.numbers}
    if WITNESS_ROOT.is_dir():
        unexpected = {path.name for path in WITNESS_ROOT.glob("*.yaml")} - expected_witnesses
        problems.extend(
            f"unexpected witnesses/known-best/{name}" for name in sorted(unexpected)
        )
    if RENDER_ROOT.is_dir():
        unexpected = {path.name for path in RENDER_ROOT.glob("*.svg")} - expected_renderings
        problems.extend(
            f"unexpected atlas/known-best/rendering/{name}" for name in sorted(unexpected)
        )
    if KINGBIRD_RAW_ROOT.exists():
        problems.append("raw Kingbird source directory must not be retained")
    # One --check covers every composite family, not just the vectors: each retained
    # composite is redrawn from the rebuilt corpus under its own record and compared,
    # and the rasters and the PDF are exports of one SVG each, each carrying a receipt
    # naming the SVG it was drawn from. Reading four receipts costs nothing next to
    # redrawing a 25-by-30-inch page, and a report that lists every stale export at once
    # beats finding them one command at a time.
    findings = composite_findings(
        lambda canvas, identity: expected_composite(canvas, identity, workers)
    )
    problems.extend(findings.problems)
    atlas = manifest["atlas"]
    # The count the schema no longer pins as a constant is pinned here instead, against
    # the range the same record states: a case that went missing between the frontier
    # and the manifest cannot leave both halves agreeing.
    stated = atlas["range"]
    if stated != range_record(CORPUS) or stated["count"] != (
        stated["last_n"] - stated["first_n"] + 1
    ):
        problems.append(f"manifest range is not a consistent {CORPUS.label}")
    entries = atlas["entries"]
    if [entry["n"] for entry in entries] != list(CORPUS.numbers):
        problems.append(f"manifest entries are not exactly {CORPUS.label}")
    if problems:
        raise ValueError("known-best atlas drift:\n  " + "\n  ".join(problems[:20]))
    for note in findings.notes:
        print(note)
    print(
        f"known-best atlas check passed: {CORPUS.count} sources/plans, witnesses, "
        f"renders, {len(COMPOSITES)} composite{_plural(len(COMPOSITES))}, and links"
    )


def _retained_problems(
    *, composite_records: Sequence[dict] | None = None
) -> tuple[list[str], list[dict] | None]:
    """Everything the retained data records say about themselves, checked without geometry.

    This is the half of `check` that does not rebuild a case, and at `n=1..324` it is
    almost free next to the half that does. It still re-derives rather than merely
    re-reads: the source index is rebuilt from the frontier and the catalogue and every
    retained upstream SVG is re-hashed against its declared digest; every manifest field
    but the per-case entries is recomputed and compared to the retained bytes; and every
    frontier record is compared against the link the builder would write into it.

    Returns the problems and, when the manifest is readable and covers the declared
    range, its entries. `None` means the sampled half has nothing to compare against and
    must not run: a missing manifest should be reported as a missing manifest rather than
    as whatever the next reader of it raises. A layout refresh supplies the old
    composite records so this preflight still catches every other manifest discrepancy.
    """
    scoped = [
        n
        for n in squish_second.NUMBERS
        if pictured_source_key(_frontier_case(n)) == squish_second.SOURCE_KEY
    ]
    if scoped:
        squish_house.check_houses(scoped)
    scoped = [
        n
        for n in refinement_houses.NUMBERS
        if pictured_source_key(_frontier_case(n)) == refinement_houses.source(n).key
    ]
    if scoped:
        refinement_houses.check_houses(scoped)
    scoped = [
        n
        for n in ryxu_houses.NUMBERS
        if pictured_source_key(_frontier_case(n)) == ryxu_houses.SOURCE_KEY
    ]
    if scoped:
        ryxu_houses.check_houses(scoped)
    gupta_scoped = [
        n
        for n in gupta_houses.NUMBERS
        if pictured_source_key(_frontier_case(n)) == gupta_houses.reports.SOURCE_KEY
    ]
    if gupta_scoped:
        gupta_houses.check_houses(gupta_scoped)
    adopted = [
        n
        for n in adopted_houses.NUMBERS
        if _adopted(_frontier_case(n), pictured_source_key(_frontier_case(n)))
    ]
    if adopted:
        adopted_houses.check_houses(adopted)
    if not MANIFEST.is_file():
        return [f"missing {_relative(MANIFEST)}"], None
    retained = MANIFEST.read_text(encoding="utf-8")
    try:
        entries = list(json.loads(retained)["atlas"]["entries"])
        stated = [int(entry["n"]) for entry in entries]
    except KeyError, TypeError, ValueError:
        return [f"{_relative(MANIFEST)} is not a readable known-best manifest"], None
    if stated != list(CORPUS.numbers):
        return [f"manifest entries are not exactly {CORPUS.label}"], None
    problems: list[str] = []
    composites = (
        list(composite_records)
        if composite_records is not None
        else [_composite_record(canvas) for canvas in resolved_composites(entries)]
    )
    rebuilt = _manifest_document(entries, composites)
    if _manifest_text(rebuilt) != retained:
        problems.append(
            f"stale {_relative(MANIFEST)}: everything but its entries is re-derived here"
        )
    plans = source_plans()
    if not SOURCE_MANIFEST.is_file():
        problems.append(f"missing {_relative(SOURCE_MANIFEST)}")
    elif SOURCE_MANIFEST.read_text(encoding="utf-8") != _json_text(_source_index(plans)):
        problems.append(f"stale {_relative(SOURCE_MANIFEST)}")
    for root, suffix, label in (
        (WITNESS_ROOT, "yaml", "witnesses/known-best"),
        (RENDER_ROOT, "svg", "atlas/known-best/rendering"),
    ):
        expected = {f"n-{n:03d}.{suffix}" for n in CORPUS.numbers}
        present = {path.name for path in root.glob(f"*.{suffix}")} if root.is_dir() else set()
        problems.extend(f"missing {label}/{name}" for name in sorted(expected - present))
        problems.extend(f"unexpected {label}/{name}" for name in sorted(present - expected))
    if KINGBIRD_RAW_ROOT.exists():
        problems.append("raw Kingbird source directory must not be retained")
    for entry in entries:
        case = _frontier_case(int(entry["n"]))
        if case.side != str(entry["reported_side"]):
            problems.append(f"manifest reported_side disagrees with {case.path.name}")
        elif case.text != _frontier_with_witness(case, str(entry["witness"]["id"])):
            problems.append(f"stale {_relative(case.path)}")
    return problems, entries


@dataclass(frozen=True)
class CompositeFindings:
    """What a check of the retained composites found.

    `problems` fail the check. `notes` do not: they say which data each composite shows
    and, where a composite trails the pin, which of its claims have since changed.
    """

    problems: tuple[str, ...]
    notes: tuple[str, ...]


#: A card in a serialized composite: one group at the root's indent, named by its case.
_CARD_START = re.compile(r'^  <g data-feature="packing-card" data-n="(\d+)"', re.MULTILINE)


def _composite_parts(svg_text: str) -> dict[str, str]:
    """A serialized composite, cut into its frame and its cards.

    The frame is everything ahead of the first card: the title, the dateline, the
    legend and the footer. Each card runs to the next, and the last carries the closing
    tag. Two drawings are compared part by part so a difference names the cases it is in.
    """
    marks = list(_CARD_START.finditer(svg_text))
    if not marks:
        return {"the frame": svg_text}
    parts = {"the frame": svg_text[: marks[0].start()]}
    for index, mark in enumerate(marks):
        end = marks[index + 1].start() if index + 1 < len(marks) else len(svg_text)
        parts[f"n={mark.group(1)}"] = svg_text[mark.start() : end]
    return parts


def _redraw_differences(retained: str, redrawn: str) -> list[str]:
    """The parts of a retained composite that a redraw under its own record changes."""
    if retained == redrawn:
        return []
    before, after = _composite_parts(retained), _composite_parts(redrawn)
    differing = [name for name in after if before.get(name) != after[name]]
    differing.extend(name for name in before if name not in after)
    return differing or ["its bytes"]


def _identity_git_problems(path: str, identity: CompositeIdentity) -> list[str]:
    """Hold a composite's record to the repository, wherever git can answer.

    The revision has to be a commit in this history that changed the data, and the date
    has to be that commit's. Nothing is reported where git cannot say -- a source
    tarball, or a shallow clone cut above the commit -- as `test_release` skips there.

    A shallow clone can hold the commit and still not hold its history: the pull
    request's record sweeps check out one commit of a partial clone, which fetches the
    named commit when asked for it and has no ancestry to place it in. There the date is
    still the commit's own, and the two questions that walk history are left to a clone
    that has one (`test_the_retained_composites_agree_with_their_own_records`, in the
    behavioral shards, which fetch all of it).
    """
    revision = identity.data_revision
    shallow = _git_result("rev-parse", "--is-shallow-repository")
    cut = shallow.returncode != 0 or shallow.stdout.strip() == "true"
    found = _git_result("cat-file", "-t", f"{revision}^{{commit}}")
    if found.returncode != 0:
        if cut:
            return []
        return [f"{path} names {revision[:12]} as its data, which is not a commit here"]
    problems = []
    try:
        day = commit_date(REPOSITORY_ROOT, revision)
    except RuntimeError:
        return []
    if day != identity.data_date:
        problems.append(
            f"{path} dates its data {identity.data_date}; {revision[:12]} is dated {day}"
        )
    if cut:
        return problems
    last = _git_result("log", "-1", "--format=%H", revision, "--", *data_pathspec())
    if last.returncode == 0 and last.stdout.strip() != revision:
        problems.append(
            f"{path} names {revision[:12]} as its data, which did not change the data"
        )
    if _git_result("merge-base", "--is-ancestor", revision, "HEAD").returncode == 1:
        problems.append(
            f"{path} names {revision[:12]} as its data, which is not in this history"
        )
    return problems


def composite_findings(
    redraw: Callable[[CompositeCanvas, CompositeIdentity], str] | None = None,
    *,
    outputs: Mapping[Path, Path] | None = None,
) -> CompositeFindings:
    """Every retained composite, held to its own record, the release and its exports.

    Nothing is rebuilt unless `redraw` is given. What is held, for each composite:

    - it records the data commit and date it was drawn from, and where git can answer
      that is a data commit in this history, of that date;
    - its footer is the edition as it read at that commit and its dateline is that date,
      so a composite drawn for an earlier version fails here until it is redrawn;
    - its canvas is the one its specification computes;
    - every claim printed on a card agrees with the current figure record;
    - with `redraw`, the whole `--check`'s rebuild of the corpus, its bytes are what
      that rebuild draws under the composite's own record;
    - each PNG and the PDF carry the receipt of this SVG.

    The two comparisons with current data are where a composite may trail
    (`sqpack.release`, rule 5). While its data revision is the pin they are failures, as
    they always were: the drawing claims the data every page prints and does not show
    it. Once the pin has moved on they are notes, naming the cards, unless
    `COMPOSITES_MAY_TRAIL` is off.
    """
    problems: list[str] = []
    notes: list[str] = []
    family_versions: set[str] = set()
    staged = outputs or {}
    for canvas in resolved_composites():
        path = _relative(canvas.svg_path)
        svg_path = staged.get(canvas.svg_path, canvas.svg_path)
        if not svg_path.is_file():
            problems.append(f"missing {path}")
            continue
        svg_text = svg_path.read_text(encoding="utf-8")
        root = ET.fromstring(svg_text)
        if (root.get("width"), root.get("height")) != (str(canvas.width), str(canvas.height)):
            problems.append(f"{path} is not the canvas its specification computes")
        identity: CompositeIdentity | None = None
        try:
            identity = retained_identity(svg_text)
        except ValueError as error:
            problems.append(f"{path} {error}")
        if identity is not None and identity.problems():
            problems.extend(f"{path} {problem}" for problem in identity.problems())
            identity = None
        differing = _composite_label_problems(canvas, root)
        if identity is not None:
            family_versions.add(identity.version)
            problems.extend(_composite_edition_problems(canvas, root, identity))
            problems.extend(_identity_git_problems(path, identity))
            if redraw is not None:
                parts = _redraw_differences(svg_text, redraw(canvas, identity))
                if parts:
                    shown = ", ".join(parts[:12]) + (" ..." if len(parts) > 12 else "")
                    differing.append(
                        f"{path} is not what a rebuild draws under its own record, in "
                        f"{len(parts)} part{_plural(len(parts))}: {shown}"
                    )
            shows = f"{path} shows {identity.stamp}, data of {identity.data_date}"
            if identity.current:
                notes.append(f"{shows}: the data every page prints")
            else:
                notes.append(
                    f"{shows}; the pin has moved to {DATA_REVISION[:12]}, and the composite "
                    "is redrawn at the next version or by --update-composites"
                )
        if differing and identity is not None and not identity.current and COMPOSITES_MAY_TRAIL:
            notes.append(
                f"{path} trails the data in {len(differing)} "
                f"place{_plural(len(differing))}, which fails nothing until the next version:"
            )
            notes.extend(f"  {line}" for line in differing[:20])
        else:
            problems.extend(differing)
        problems.extend(
            f"missing or stale {export.name} {export.role} receipt"
            for export in canvas.rasters
            if not _png_matches_summary(
                replace(export, path=staged.get(export.path, export.path)), svg_text
            )
        )
        pdf = render_composite_pdf.composite_pdf(canvas.spec.stem)
        problems.extend(
            _composite_pdf_problems(canvas, svg_text, pdf_path=staged.get(pdf, pdf))
        )
    if len(family_versions) > 1:
        problems.append(
            f"infographic family has mixed versions: {', '.join(sorted(family_versions))}"
        )
    return CompositeFindings(tuple(problems), tuple(notes))


def check_composites() -> None:
    """Hold the retained composites to their records, without rebuilding anything.

    The half of the atlas check that concerns the posters, on its own and in seconds:
    what to run after a version bump, after `--update-composites`, or to see how far a
    poster trails the data. The pull-request surface runs it inside `--check --sample`.
    """
    findings = composite_findings()
    if findings.problems:
        raise ValueError(
            "known-best composite drift:\n  " + "\n  ".join(findings.problems[:20])
        )
    for note in findings.notes:
        print(note)
    print(
        f"known-best composites check passed: {len(COMPOSITES)} "
        f"composite{_plural(len(COMPOSITES))} against their own records, the figure "
        "record and their exports"
    )


def _composite_label_problems(canvas: CompositeCanvas, root: ET.Element) -> list[str]:
    """Compare the claims printed on each card with the current figure record."""
    path = _relative(canvas.svg_path)
    entries = _figure_entries()
    cards: dict[int, list[ET.Element]] = {}
    problems: list[str] = []
    for card in root.iter(svg_tag("g")):
        if card.attrib.get("data-feature") != "packing-card":
            continue
        raw_n = card.attrib.get("data-n")
        try:
            n = int(raw_n) if raw_n is not None else None
        except ValueError:
            n = None
        if n is None:
            problems.append(f"{path} has a packing card without an integer data-n")
            continue
        cards.setdefault(n, []).append(card)

    expected_numbers = set(canvas.spec.numbers)
    problems.extend(
        f"{path} has an unexpected packing card for n={n}"
        for n in sorted(set(cards) - expected_numbers)
    )
    for n in canvas.spec.numbers:
        matching = cards.get(n, [])
        if len(matching) != 1:
            problems.append(f"{path} has {len(matching)} packing cards for n={n}; expected 1")
            continue
        entry = entries[n]
        expected = {
            "packing-label": (str(n),),
            "side-bound": (
                _composite_bound_display(
                    str(entry["side"]["display"]),
                    canvas,
                    degree=entry.get("exactness", {}).get("degree"),
                ),
            ),
            "lower-bound": (
                (_composite_bound_display(str(entry["lower"]["display"]), canvas),)
                if entry["lower"]["shown"]
                else ()
            ),
        }
        card = matching[0]
        for feature, expected_text in expected.items():
            actual_text = tuple(
                "".join(node.itertext())
                for node in card.iter(svg_tag("text"))
                if node.attrib.get("data-feature") == feature
            )
            if actual_text != expected_text:
                problems.append(
                    f"{path} n={n} {feature} is {actual_text!r}; expected {expected_text!r}"
                )
    return problems


def _composite_edition_problems(
    canvas: CompositeCanvas, root: ET.Element, identity: CompositeIdentity
) -> list[str]:
    """Compare each mode's visible date and edition with the composite's own record.

    Both say which data the drawing shows. They are held to the record the drawing
    carries, not to the pin, so re-pinning the data revision leaves a composite right;
    and the record's stamp is written with the current version, so a composite drawn for
    an earlier one is wrong here until it is redrawn.
    """
    path = _relative(canvas.svg_path)
    problems: list[str] = []
    expected_lines = (("release", ()), ("release-stamp", (identity.poster_stamp,)))
    for feature, expected in expected_lines:
        actual = tuple(
            "".join(node.itertext())
            for node in root.iter(svg_tag("text"))
            if node.attrib.get("data-feature") == feature
        )
        if actual != expected:
            problems.append(f"{path} {feature} is {actual!r}; expected {expected!r}")
    if identity.version != INFOGRAPHIC_VERSION:
        problems.append(
            f"{path} was drawn for another version than {INFOGRAPHIC_VERSION}; "
            "redraw it with --update-composites after cutting the infographic edition"
        )
    return problems


def _sample_problems(numbers: Sequence[int], retained: list[dict], workers: int) -> list[str]:
    """Where the retained bytes for the sampled cases differ from a fresh build."""
    entries = {int(entry["n"]): entry for entry in retained}
    problems: list[str] = []
    for built in built_cases(numbers, workers):
        n = built.frontier.n
        for path, expected in (
            (WITNESS_ROOT / f"n-{n:03d}.yaml", built.witness_text),
            (RENDER_ROOT / f"n-{n:03d}.svg", built.rendering_text),
        ):
            if not path.is_file():
                problems.append(f"missing {_relative(path)}")
            elif path.read_text(encoding="utf-8") != expected:
                problems.append(f"stale {_relative(path)}")
        if entries.get(n) != _manifest_entry(built):
            problems.append(f"manifest entry for n={n} is not what a rebuild produces")
    return problems


def check_sample(stride: int = ATLAS_SAMPLE_STRIDE, workers: int = 1) -> None:
    """The pull request's stand-in for the whole rebuild, and what it does not cover.

    `check` re-derives all 324 cases and both composites and compares every byte, and at
    the widened corpus that is 691.19s of a 703.28s step -- measured on 2026-09-07 and
    retained in `benchmarks/gate-cost-at-324/`, which is why the whole rebuild moved to
    the deferred surface. This runs all of the cheap half and a sampled slice of the
    expensive one, so a pull request still fails on the drift `D-369` counts -- a
    registry, a generated view or a declared contract going stale -- in the minute it is
    introduced rather than after the merge.

    What it does not cover, stated so nobody has to infer it: the per-case geometry of
    the cases the stride skips, and the composite SVGs' own bytes beyond their canvas,
    visible claim labels, dateline, version stamp and record of the data they were drawn
    from, and export receipts (`composite_findings`). Both are
    covered by `known-best atlas rebuild` on the deferred surface, which is the
    exact complement
    `test_the_deep_gate_runs_exactly_what_the_pull_request_surface_defers` holds.
    """
    numbers = sampled_numbers(CORPUS, stride)
    problems, entries = _retained_problems()
    findings = composite_findings()
    problems.extend(findings.problems)
    if entries is not None:
        problems.extend(_sample_problems(numbers, entries, workers))
    if problems:
        raise ValueError("known-best atlas drift:\n  " + "\n  ".join(problems[:20]))
    for note in findings.notes:
        print(note)
    print(
        f"known-best atlas sample check passed: {len(numbers)} of {CORPUS.count} cases "
        f"rebuilt (every {stride}th from n={CORPUS.first_n}), {CORPUS.count} manifest "
        f"entries, sources, links, and {len(COMPOSITES)} "
        f"composite{_plural(len(COMPOSITES))}"
    )


def summary_square_polygons(root: ET.Element) -> list[ET.Element]:
    """Every square polygon in a composite, under either encoding.

    A composite that carries per-square `data-*` names each polygon `square-fill`; one
    that has dropped them names the group instead, and the polygons inside it are the
    squares. Reading both is what lets one measurement, and one test, cover both
    families rather than one per encoding, without counting unrelated polygons.
    """
    squares = [
        node
        for node in root.iter(svg_tag("polygon"))
        if node.attrib.get("data-feature") == "square-fill"
    ]
    for group in root.iter(svg_tag("g")):
        if group.attrib.get("data-feature") == "square-fills":
            squares.extend(group.iter(svg_tag("polygon")))
    return squares


def _encoding_summary(composite: CompositeSpec) -> str:
    """How one composite encodes a square, in one line of a report."""
    return "; ".join(
        (
            "per-square data-* "
            + ("carried" if composite.square_data_attributes else "omitted"),
            "stroke "
            + ("shared per card" if composite.square_stroke_shared else "per polygon"),
            "coordinates "
            + (
                f"rounded to {composite.coordinate_decimals} decimals"
                if composite.coordinate_decimals is not None
                else f"at the renderer's {SVG_EMISSION_PRECISION} significant digits"
            ),
        )
    )


def report() -> None:
    """Measure what each retained composite costs, rather than estimating it.

    The byte budget is the reason this exists. The house encoding spends about 460 bytes
    on every square it draws, which a figure of five thousand squares carries without
    comment and a poster of fifty-two thousand cannot: the same encoding would have made
    `known-best-1-324.svg` a 24 MB file. Every lever that brought it down was chosen
    against these numbers and can be re-measured against them, which is `OR-1` -- the
    measurement is a command, not a paragraph someone wrote once.

    Retained bytes, deliberately, not a rebuild: this reports the artifacts a clone
    actually pays for. `--check` is what says they are current.
    """
    print(f"known-best composites: {len(COMPOSITES)}")
    for canvas in resolved_composites():
        composite = canvas.spec
        print(f"\n{composite.stem}  {composite.layout}")
        print(f"  encoding: {_encoding_summary(composite)}")
        svg_path = canvas.svg_path
        if not svg_path.is_file():
            print(f"  {'(missing)':>14}  {_relative(svg_path)}")
            continue
        svg_bytes = svg_path.stat().st_size
        polygons = len(summary_square_polygons(ET.fromstring(svg_path.read_text("utf-8"))))
        print(
            f"  {svg_bytes:>14,}  {_relative(svg_path)}  {canvas.width}x{canvas.height} units"
        )
        print(
            f"  {'':>14}  {polygons:,} square polygons, "
            f"{svg_bytes / composite.square_count:.1f} bytes per square"
        )
        if polygons != composite.square_count:
            print(f"  {'':>14}  polygons disagree with {composite.square_count:,} declared")
        for export in canvas.rasters:
            size = f"{export.path.stat().st_size:,}" if export.path.is_file() else "(missing)"
            print(f"  {size:>14}  {export.name}  {export.width}x{export.height} px")
        pdf = render_composite_pdf.composite_pdf(composite.stem)
        size = f"{pdf.stat().st_size:,}" if pdf.is_file() else "(missing)"
        print(f"  {size:>14}  atlas/known-best/{pdf.name}")


def smoke_in_temporary_directory() -> None:
    """Exercise generation without retaining outputs; useful while diagnosing a source."""
    with TemporaryDirectory() as directory:
        destination = Path(directory)
        outputs, _manifest = expected_outputs()
        for path, content in outputs.items():
            if path in {MANIFEST, SOURCE_MANIFEST} or path.is_relative_to(WITNESS_ROOT):
                relative = path.relative_to(ROOT)
                target = destination / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(content, encoding="utf-8")
        print(f"temporary corpus generation passed at {destination}")


def parser() -> argparse.ArgumentParser:
    command = argparse.ArgumentParser(description=__doc__)
    mode = command.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        "--fetch", action="store_true", help="acquire missing retained upstream assets"
    )
    mode.add_argument(
        "--update",
        action="store_true",
        help="regenerate the data layer: witnesses, renderings, manifest, frontier links",
    )
    mode.add_argument(
        "--update-composite-records",
        action="store_true",
        help="refresh composite layout records without rebuilding witnesses; "
        "refuse changes to case facts before writing either record",
    )
    mode.add_argument(
        "--update-composites",
        action="store_true",
        help="redraw both composites and their PNG and PDF exports from the retained "
        "witnesses: at a version bump, or on demand",
    )
    mode.add_argument(
        "--check", action="store_true", help="compare retained outputs to a rebuild"
    )
    mode.add_argument(
        "--check-composites",
        action="store_true",
        help="hold the retained composites to their own records, the figure record and "
        "their exports, rebuilding nothing",
    )
    mode.add_argument(
        "--smoke", action="store_true", help="build corpus into a temporary directory"
    )
    mode.add_argument(
        "--report",
        action="store_true",
        help="measure each retained composite: bytes, squares, bytes per square",
    )
    mode.add_argument(
        "--row-comparison-svg",
        type=Path,
        metavar="PATH",
        help="write a separate 324-case SVG with bottom-left Row sizing; "
        "leave published SVG, PNG and PDF outputs unchanged",
    )
    command.add_argument(
        "--refresh",
        action="store_true",
        help="with --fetch, replace already retained assets from their recorded URLs",
    )
    command.add_argument(
        "--sample",
        action="store_true",
        help=(
            f"with --check, re-derive the whole record layer but rebuild only every "
            f"{ATLAS_SAMPLE_STRIDE}th case, which is what the pull-request surface runs"
        ),
    )
    command.add_argument(
        "--n",
        type=int,
        nargs="+",
        metavar="N",
        help="with --update, refresh only these counts and preserve the retained remainder",
    )
    command.add_argument(
        "--jobs",
        type=int,
        metavar="N",
        default=None,
        help=(
            "processes to build the corpus with; the default follows the PACK_JOBS cap "
            "the gate exports, and the whole machine when there is no gate"
        ),
    )
    return command


def main(argv: Sequence[str] | None = None) -> int:
    args = parser().parse_args(argv)
    if args.refresh and not args.fetch:
        raise SystemExit("--refresh requires --fetch")
    if args.sample and not args.check:
        raise SystemExit("--sample narrows --check")
    if args.n is not None and not args.update:
        raise SystemExit("--n narrows --update")
    if args.jobs is not None and args.jobs < 1:
        raise SystemExit("--jobs must be positive")
    # The count is resolved here and nowhere else: `worker_count` reads the machine when
    # no gate has capped it, and an in-process caller must not inherit that -- see
    # `expected_outputs`.
    workers = worker_count(CORPUS.count) if args.jobs is None else args.jobs
    if args.fetch:
        fetch_sources(refresh=args.refresh)
    elif args.update:
        update_selected(args.n, workers) if args.n is not None else update(workers)
    elif args.update_composite_records:
        update_composite_records()
    elif args.update_composites:
        update_composites()
    elif args.check_composites:
        check_composites()
    elif args.check:
        check_sample(workers=workers) if args.sample else check(workers)
    elif args.report:
        report()
    elif args.row_comparison_svg:
        write_row_comparison_svg(args.row_comparison_svg)
    else:
        smoke_in_temporary_directory()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
