"""Source-faithful normalization for the retained known-best packing corpus."""

from __future__ import annotations

import html
import json
import re
from collections.abc import Iterable, Mapping, Sequence
from copy import deepcopy
from dataclasses import dataclass
from datetime import date
from decimal import ROUND_CEILING, ROUND_FLOOR, ROUND_HALF_UP, Decimal, localcontext
from enum import StrEnum
from fractions import Fraction
from itertools import pairwise
from math import ceil, isqrt
from pathlib import Path
from typing import Any, Literal
from xml.etree import ElementTree as ET

import mpmath as mp

from sqpack.witness import numerical_check

KINGBIRD_BASE_URL = "https://kingbird.myphotos.cc/packing"
UNITSQUARE_BASE_URL = "https://hmbelvedere.com/packings"
NORMALIZATION_DIGITS = 100
CHECK_DIGITS = 120
KINGBIRD_TOLERANCE = "1e-8"
UNITSQUARE_TOLERANCE = "2e-6"
#: Source packets retain binary64 or 21-digit poses whose worst wall or pair margin is a
#: few units of 1e-16 on the wrong side, so a check at 1e-12 still separates a real
#: overlap from print rounding.
PACKET_TOLERANCE = "1e-12"
RETRIEVED_DATE = "2026-08-26"
KINGBIRD_ATTRIBUTION = (
    "SVG and high-precision updates by David Ellsworth; catalogue based on "
    "Erich Friedman's original compilation."
)
KINGBIRD_LICENSE_STATUS = "no-express-reuse-terms-found"

KINGBIRD_RETENTION_POLICY = "metadata-and-derived-numerical-facts-only"
"""What this repository keeps from a source that states no reuse terms, and why.

The inspected catalogue page states no express reuse terms, so the raw source assets are
not retained -- the 34 Kingbird SVG paths were removed rather than committed -- while
attributed metadata and numerical facts *derived* from them are. This is a retention
policy, not a legal conclusion, and it is deliberately conservative in the direction that
costs this project effort rather than the direction that costs the source anything.

**The criterion this label was missing, which is what it permits and what would move a
record out of it.** The policy is about *dependence on the source*, not about the
assurance level of the record. So:

- A record whose numbers are transcribed from the source stays under this policy however
  they are re-expressed. Re-encoding a transcription into a number field does not make it
  less derived from what it was transcribed from, and promoting one on that basis would
  be relabelling provenance rather than changing it.
- A record whose numbers are *recomputed from a published mathematical rule*, without
  reading the source at all, is not under this policy, because it does not depend on the
  source. It is first-party work that happens to agree with a retained record, and the
  agreement is a check on both rather than a derivation of either.

`cases/gobel_family` and `cases/gobel40` are the second kind and can be checked to be:
neither module imports `load_witness` or names `witnesses/`, and both build from
`[Friedman DS7]` section 2's statement of Goebel's rule. The retained witnesses at
`n = 5, 40, 65, 89` agree with them to those witnesses' own rounding, which identifies
what the witnesses are without being how the constructions were made.

The consequence for promoting a witness to `exact-algebraic` is therefore decidable
rather than a judgement: it is available exactly where a construction independent of the
source exists, and unavailable where the only route is the source's own numbers. What
this does not settle, and what no rule here can, is whether the underlying licensing
assessment is right -- that is a review decision, and this criterion assumes it rather
than revisiting it.
"""


#: The published PDF edition's data date (`YYYY-MM-DD`) and 6-character data revision hash,
#: matching the data stamped inside the retained composites.
COMPOSITE_PDF_EDITION_DATE = "2026-12-14"
COMPOSITE_PDF_EDITION_REVISION = "7477d6"
COMPOSITE_PDF_EDITION_STAMP = f"{COMPOSITE_PDF_EDITION_DATE}-{COMPOSITE_PDF_EDITION_REVISION}"
_HEX_REVISION = re.compile(r"[0-9a-fA-F]{6,40}")


def poster_pdf_name(
    max_n: int,
    *,
    data_date: str = COMPOSITE_PDF_EDITION_DATE,
    revision: str = COMPOSITE_PDF_EDITION_REVISION,
) -> str:
    """Canonical dated and revision-hashed PDF download filename for a poster."""
    if max_n < 1:
        raise ValueError(f"poster max_n must be positive, got {max_n}")
    if len(data_date) != 10 or date.fromisoformat(data_date).isoformat() != data_date:
        raise ValueError(f"poster data_date must be ISO YYYY-MM-DD, got {data_date!r}")
    if not _HEX_REVISION.fullmatch(revision):
        raise ValueError(f"poster revision must be 6-40 hex chars, got {revision!r}")
    return f"square-packings-{max_n}-{data_date}-{revision[:6].lower()}.pdf"


PUBLISHED_COMPOSITE_PDF_NAMES = {
    "known-best-1-100": poster_pdf_name(100),
    "known-best-1-324": poster_pdf_name(324),
}


def composite_pdf_name(stem: str) -> str:
    """The dated+hashed published download name, or a generic composite's usual filename."""
    return PUBLISHED_COMPOSITE_PDF_NAMES.get(stem, f"{stem}.pdf")


def display_bound_value(
    value: str,
    *,
    decimal_places: int,
    direction: Literal["lower", "upper", "exact"] = "lower",
) -> str:
    """A compact bound numeral without changing its recorded value.

    Floor lower bounds and ceil upper bounds so their inequalities remain true as
    written. Exact values use nearest rounding. Whole numbers stay plain, and an
    isolated decimal context keeps labels independent of other rendering work.
    """
    number = Decimal(value)
    if decimal_places < 0 or not number.is_finite():
        raise ValueError("bound labels require finite values and nonnegative decimal places")
    rounding = {"lower": ROUND_FLOOR, "upper": ROUND_CEILING, "exact": ROUND_HALF_UP}[direction]
    with localcontext() as context:
        context.prec = max(
            28, len(number.as_tuple().digits), number.adjusted() + decimal_places + 2
        )
        rounded = number.quantize(Decimal(1).scaleb(-decimal_places), rounding=rounding)
    text = format(rounded, "f")
    whole, _, fraction = text.partition(".")
    return whole if not fraction.strip("0") else text


@dataclass(frozen=True)
class CorpusRange:
    """A closed range of case counts, named once so nothing re-spells ``1..100``.

    The atlas builds a witness, a house rendering and a manifest entry for every case in
    this range, and every count it states about the corpus is derived from it. Widening
    the corpus is then one edit here rather than a search for literal hundreds.
    """

    first_n: int
    last_n: int

    def __post_init__(self) -> None:
        if self.first_n < 1 or self.last_n < self.first_n:
            raise ValueError("a corpus range must be nonempty and positive")

    @property
    def count(self) -> int:
        """How many cases the range covers."""
        return self.last_n - self.first_n + 1

    @property
    def numbers(self) -> range:
        """Every case in the range, ascending."""
        return range(self.first_n, self.last_n + 1)

    @property
    def square_count(self) -> int:
        """Unit squares across the whole range, which is what a composite draws."""
        return sum(self.numbers)

    @property
    def label(self) -> str:
        """How the range is written wherever a message or a layout string names it."""
        return f"n={self.first_n}..{self.last_n}"


@dataclass(frozen=True)
class PackingSegment:
    """A contiguous packing range, half-open so an empty non-grid segment is explicit."""

    first_n: int
    stop_n: int

    def __post_init__(self) -> None:
        if self.first_n < 1 or self.stop_n < self.first_n:
            raise ValueError("a packing segment requires an ordered positive range")

    @property
    def count(self) -> int:
        return self.stop_n - self.first_n

    @property
    def empty(self) -> bool:
        return self.count == 0

    @property
    def numbers(self) -> range:
        return range(self.first_n, self.stop_n)


@dataclass(frozen=True)
class GridTransition:
    """The first retained exact grid in square-bound row ``row``, the one-based side k.

    This describes the canonical packing source, independent of any regularized drawing
    derived from it. A row whose first case is already a grid has no separating gap.
    """

    row: int
    first_grid_n: int

    def __post_init__(self) -> None:
        if self.row < 1 or not self.first_n <= self.first_grid_n <= self.last_n:
            raise ValueError("a grid transition must stand inside its square-bound row")

    @property
    def first_n(self) -> int:
        return (self.row - 1) ** 2 + 1

    @property
    def last_n(self) -> int:
        return self.row**2

    @property
    def non_grid(self) -> PackingSegment:
        return PackingSegment(self.first_n, self.first_grid_n)

    @property
    def grid(self) -> PackingSegment:
        return PackingSegment(self.first_grid_n, self.last_n + 1)

    @property
    def has_irregular_prefix(self) -> bool:
        return not self.non_grid.empty


def grid_transitions(entries: Sequence[Mapping[str, Any]]) -> tuple[GridTransition, ...]:
    """Read each complete row's first grid from canonical atlas manifest entries.

    ``source.kind == exact-grid`` records a canonical axis-aligned integer-grid witness;
    its reported side must equal the row's one-based side k. No threshold is inferred
    from n alone, and the regularized drawing layer is not consulted. Entries must cover
    complete square-bound rows from n=1 in case order, with an unbroken grid suffix in
    every row. Refuse stale or changed facts rather than label a later irregular case as
    a grid. This pure linear scan reads no files and keeps no cache.
    """
    if not entries:
        return ()
    numbers = [entry["n"] for entry in entries]
    if any(type(n) is not int for n in numbers) or numbers != list(range(1, len(entries) + 1)):
        raise ValueError("grid transitions require contiguous entries from n=1 in case order")
    rows = isqrt(numbers[-1])
    if rows**2 != numbers[-1]:
        raise ValueError("grid transitions require complete square-bound rows")
    found: list[GridTransition] = []
    for row in range(1, rows + 1):
        first_grid: int | None = None
        for entry in entries[(row - 1) ** 2 : row**2]:
            n = entry["n"]
            is_grid = entry["source"]["kind"] == "exact-grid"
            if is_grid:
                if Fraction(entry["reported_side"]) != row:
                    raise ValueError(
                        f"n={n}: exact grid's reported side does not equal row {row}"
                    )
                if first_grid is None:
                    first_grid = n
            elif first_grid is not None:
                raise ValueError(f"row {row}: non-grid n={n} follows first grid n={first_grid}")
        if first_grid is None:
            raise ValueError(f"row {row} has no retained exact grid")
        found.append(GridTransition(row, first_grid))
    return tuple(found)


class CompositePlacement(StrEnum):
    """How case counts occupy cells without changing the shared card dimensions."""

    row_major = "row-major"
    square_bound_triangle = "square-bound-triangle"


@dataclass(frozen=True)
class CompositeSpec:
    """One composite figure: its cases, cell placement, grid width, and filename stem.

    Each figure declares its range, columns, placement and filename, plus the exports
    and square encoding it uses to stay inside a byte budget. A second figure is a
    second specification rather than a second set of constants.
    Rows, the canvas, the legend and footer baselines, and the layout string are all
    computed; the ones that need the card metrics are computed
    by ``CompositeCanvas`` in ``devtools/build_known_best_atlas.py``, which is where
    those metrics live.
    """

    first_n: int
    last_n: int
    columns: int
    stem: str
    #: Drawing units kept from the top for the link-preview card, or None where the
    #: composite publishes no card. Stated rather than derived: the crop is chosen
    #: against a row boundary and an unfurler's aspect ratio, neither of which follows
    #: from the range.
    card_units: int | None = None
    #: Whole-number scales of the full-canvas PNG exports. Whole on purpose, and the
    #: reason is measured rather than aesthetic: a fractional scale puts every edge in
    #: the drawing on a fractional pixel boundary, so the rasteriser invents an
    #: antialiasing shade for each one and PNG loses the flat runs it compresses.
    raster_scales: tuple[int, ...] = (1, 2)
    #: Whether each square polygon carries the per-square `data-*` facts -- its hue and
    #: shade indices, its contact count, its orientation and its angle class. They are
    #: what makes one drawing inspectable without the record beside it, and they cost
    #: about 153 bytes a square, which a figure of a few thousand squares can afford and
    #: one of fifty thousand cannot. Dropped only where the byte budget says so, and the
    #: drawing then records the omission in its own metadata rather than leaving a
    #: reader to notice it.
    square_data_attributes: bool = True
    #: Whether the stroke every square polygon shares -- its colour, its width and its
    #: linejoin -- is set once on the card's square group instead of on each polygon.
    #: Identical on every one of them and 61 bytes each where it is repeated, so this is
    #: the same fact stated once rather than a different drawing. It goes on a group
    #: of its own rather than on the card, because a card also holds text, and text that
    #: inherits a stroke is drawn outlined.
    square_stroke_shared: bool = False
    #: Decimal places every emitted square coordinate is rounded to, or None to emit at
    #: the renderer's full `SVG_EMISSION_PRECISION`. Stated per composite and never read
    #: from the ambient decimal context, which is the whole of `D-359`: a rounding this
    #: figure applies is a property of the figure, recorded in its metadata and pinned
    #: here, not something the process it was built in happened to be left in.
    coordinate_decimals: int | None = None
    #: Square-bound rows grow from the left, with k**2 at each row's end. The canvas widens
    #: to fit their cells at the same scale as a rectangular figure.
    placement: CompositePlacement = CompositePlacement.row_major

    def __post_init__(self) -> None:
        # Constructing the range is what validates first_n and last_n.
        if self.cases.count < 1 or self.columns < 1:
            raise ValueError("a composite needs at least one case and one column")
        if not self.stem:
            raise ValueError("a composite needs a filename stem")
        if self.placement == CompositePlacement.square_bound_triangle and (
            self.first_n != 1 or self.columns != 2 * self.rows - 1
        ):
            raise ValueError(
                "a square-bound triangle starts at 1 and needs 2 * rows - 1 columns"
            )
        if self.card_units is not None and self.card_units < 1:
            raise ValueError("a link-preview crop keeps a positive number of units")
        if any(scale < 1 for scale in self.raster_scales):
            raise ValueError("a raster scale is a whole multiple of the canvas")
        if self.coordinate_decimals is not None and self.coordinate_decimals < 1:
            raise ValueError("a coordinate rounding keeps at least one decimal place")

    @property
    def cases(self) -> CorpusRange:
        """The closed range of cases this composite draws."""
        return CorpusRange(self.first_n, self.last_n)

    @property
    def count(self) -> int:
        return self.cases.count

    @property
    def numbers(self) -> range:
        return self.cases.numbers

    @property
    def square_count(self) -> int:
        return self.cases.square_count

    @property
    def rows(self) -> int:
        """Rows the arrangement needs, including a partially filled final row."""
        if self.placement == CompositePlacement.square_bound_triangle:
            return isqrt(self.last_n - 1) + 1
        return -(-self.count // self.columns)

    def card_position(self, n: int) -> tuple[int, int]:
        """Zero-based logical cell; triangle rows start at (k-1)**2 + 1 in column zero."""
        if n not in self.numbers:
            raise ValueError(f"n={n} is outside {self.cases.label}")
        if self.placement == CompositePlacement.square_bound_triangle:
            row = isqrt(n - 1)
            return row, n - row**2 - 1
        return divmod(n - self.first_n, self.columns)

    @property
    def layout(self) -> str:
        """The arrangement, columns first, as recorded beside every export."""
        arrangement = (
            "right-aligned square-bound triangle"
            if self.placement == CompositePlacement.square_bound_triangle
            else "row-major"
        )
        return f"{self.columns} by {self.rows}, {arrangement} {self.cases.label}"

    @property
    def svg_name(self) -> str:
        return f"{self.stem}.svg"

    @property
    def pdf_name(self) -> str:
        return composite_pdf_name(self.stem)

    @property
    def card_png_name(self) -> str:
        return f"{self.stem}-card.png"

    def raster_name(self, scale: int) -> str:
        """The PNG for one whole-number scale; 1x carries no suffix."""
        return f"{self.stem}.png" if scale == 1 else f"{self.stem}@{scale}x.png"


KNOWN_BEST_CORPUS = CorpusRange(first_n=1, last_n=324)
"""The cases the known-best atlas normalizes, renders, and manifests.

The honest constraint on widening it is the corpus rather than the drawing: a case needs
a frontier record whose facts are sourced to the same standard as the first hundred
before a card about it can be honest.
"""

LEGACY_WALK_HORIZON = 324
"""Historical horizon for the frozen October/November 2026 beyond-horizon walks and releases.

Distinct from live `KNOWN_BEST_CORPUS.last_n`: the frozen beyond-horizon walks, intake
ledgers, Göbel construction bounds, and upper-bound report receipts were recorded against
the `n = 1..324` horizon and remain pinned here even when `KNOWN_BEST_CORPUS` widens.
"""

_CASE_PATH_NUMBER = re.compile(r"^n-([0-9]+)(?:$|[.-])")


def case_number_from_path(path: Path) -> int:
    """Extract the positive integer case count `n` from an `n-NNN...` filename or stem.

    Supports three- and four+-digit case records, renderings, witnesses, run directories,
    and regularized view filenames such as `n-001.md`, `n-1024.svg`, `n-1024`,
    `n-001-regularized.yaml.gz`, and `n-1024-regularized.yaml.gz`.
    """
    match = _CASE_PATH_NUMBER.match(path.name)
    if match is None:
        raise ValueError(f"not a case path (expected n-<digits>...): {path}")
    n = int(match.group(1))
    if n < 1:
        raise ValueError(f"case path must carry a positive n: {path}")
    return n


def sorted_case_paths(paths: Iterable[Path]) -> list[Path]:
    """Return case paths sorted numerically by `n`, breaking ties by filename and path.

    Lexicographic sorting places `n-1000.md` between `n-100.md` and `n-101.md`; this
    keeps `n-001`..`n-999` followed by `n-1000`..`n-1024+` in ascending numeric order.
    """
    return sorted(paths, key=lambda path: (case_number_from_path(path), path.name, str(path)))


@dataclass(frozen=True)
class SampleStrides:
    """Pull-request sample strides for the four corpus-scaling checks.

    Each stride keeps its pull-request check's sampled square work comparable to the
    measured ``n = 1..324`` baseline so the PR surface stays inside the OR-14 / OR-17
    wall ceiling (~2-2.5 min) as ``KNOWN_BEST_CORPUS`` widens.
    """

    atlas: int
    screen: int
    grid: int
    default_drawings: int

    def __post_init__(self) -> None:
        for field_name in ("atlas", "screen", "grid", "default_drawings"):
            value = getattr(self, field_name)
            if type(value) is not int or value < 1:
                raise ValueError(f"{field_name} sample stride must be a positive integer")


#: Measured n = 1..324 PR sample strides:
#:   - atlas=9: 36 of 324 cases (1, 10, ..., 316), sum(n) = 5,706 squares.
#:   - screen=27: 12 of 324 records (1, 28, ..., 298), sum(n) = 1,794, sum(n^2) = 372,450.
#:   - grid=9: every 9th grid witness (34 of 305 at widening, 20 of 172 today).
#:   - default_drawings=1: all 324 counts (sum(n) = 52,650, ~35 cpu-s).
N324_SAMPLE_STRIDES = SampleStrides(
    atlas=9,
    screen=27,
    grid=9,
    default_drawings=1,
)

#: Tuned n = 1..1024 PR sample strides keeping PR wall inside the OR-14 / OR-17 ceiling
#: (~2-2.5 min) when KNOWN_BEST_CORPUS widens from 324 (52,650 squares) to 1,024 (524,800
#: squares, ~9.97x linear-in-n work and ~31.47x quadratic-in-n work):
#:   - atlas=100: 11 of 1,024 cases (1, 101, ..., 1001), sum(n) = 5,511 squares (0.97x of
#:     324's 5,706; reaches the 4-digit n >= 1000 regime while staying under the census floor).
#:   - screen=256: 4 of 1,024 records (1, 257, 513, 769), sum(n) = 1,540 (0.86x of 324's
#:     1,794), sum(n^2) = 920,580; max single record n = 769 (~100s local / ~125s CI at 2
#:     workers, avoiding n > 800 whose O(n^2) replay would breach the 150s OR-14 ceiling).
#:   - grid=90: every 90th grid case (at most 12 of 1,024, sum(n) <= 5,952; ~6 of ~466
#:     expected grid cases in 1..1024, sum(n) ~ 3,100, ~4s serial inside exact verification).
#:   - default_drawings=16: 64 strided counts (1, 17, ..., 1009) plus endpoint n = 1024 =
#:     65 counts, sum(n) = 33,344 (0.63x of 324's 52,650; ~0.69x of view+house measurements
#:     accounting for ~508 regularized views in 1..1024).
N1024_SAMPLE_STRIDES = SampleStrides(
    atlas=100,
    screen=256,
    grid=90,
    default_drawings=16,
)

_N324_BASELINE_SQUARES = CorpusRange(first_n=1, last_n=324).square_count
_N1024_BASELINE_SQUARES = CorpusRange(first_n=1, last_n=1024).square_count


def sample_strides_for_corpus(corpus: CorpusRange) -> SampleStrides:
    """Return PR-surface sample strides calibrated to ``corpus``.

    Preserves the exact measured legacy strides for ``corpus.last_n <= 324``, returns the
    tuned ``N1024_SAMPLE_STRIDES`` for ``324 < corpus.last_n <= 1024``, and scales
    monotonically for larger ranges so PR sample work stays bounded as the corpus grows.
    """
    if corpus.last_n <= 324:
        return N324_SAMPLE_STRIDES
    if corpus.last_n <= 1024:
        return N1024_SAMPLE_STRIDES
    linear_scale = ceil(corpus.square_count / _N324_BASELINE_SQUARES)
    dd_scale = ceil(corpus.square_count / _N1024_BASELINE_SQUARES)
    quadratic_scale = ceil((corpus.last_n / 1024) ** 2)
    return SampleStrides(
        atlas=max(N1024_SAMPLE_STRIDES.atlas, N324_SAMPLE_STRIDES.atlas * linear_scale),
        screen=max(N1024_SAMPLE_STRIDES.screen, N1024_SAMPLE_STRIDES.screen * quadratic_scale),
        grid=max(N1024_SAMPLE_STRIDES.grid, N324_SAMPLE_STRIDES.grid * linear_scale),
        default_drawings=max(
            N1024_SAMPLE_STRIDES.default_drawings,
            N1024_SAMPLE_STRIDES.default_drawings * dd_scale,
        ),
    )


_LIVE_SAMPLE_STRIDES = sample_strides_for_corpus(KNOWN_BEST_CORPUS)

ATLAS_SAMPLE_STRIDE: int = _LIVE_SAMPLE_STRIDES.atlas
"""How the sampled atlas check chooses the cases it rebuilds: every ninth, from the first.

A fixed stride rather than a count or a random draw, and both halves of that are about
repeatability. A random sample makes a green pull request unrepeatable and a red one
unattributable; a contiguous prefix would never reach the 224 cases the 2026-09-07
widening added, which are exactly the ones with no history behind them.

Nine is a measurement rather than a round number, and the thing it is measured against
is the sweeps job's own floor. That job's wall is its longest unit's wall, and the unit
that cannot be made cheaper is `known-best chunk census`, which `D4` pins at
`CALIBRATION_CORPUS` so it will not grow with the corpus -- 90.38s on CI, 42.11s on the
box these readings were taken on. At every ninth case the sampled step measured 58.48s
beside it in the same run, so it does set the tier's wall, by about a third of the census
rather than by a multiple of it, and the tier came in at 28 per cent of its ceiling. A
denser sample would start spending that headroom on cases the deferred rebuild already
covers; a sparser one would buy back a tier wall that is not the surface's floor
anyway. Derived from `sample_strides_for_corpus(KNOWN_BEST_CORPUS)` so widening to 1024
switches automatically to `N1024_SAMPLE_STRIDES.atlas` (100).
"""

SCREEN_SAMPLE_STRIDE: int = _LIVE_SAMPLE_STRIDES.screen
"""The same idea for the translation-escape screen, at a third of the density.

Different because the cost is different, not because the two disagree about sampling. A
screened record's work grows with the square of `n` -- every square against every square
it might touch -- so the same 36 records cost 220.43s of cpu there against 86.81s here,
and at the job's two inner workers that is 127.22s of wall against 47.01s. Twelve records
measured 63.84s of cpu over 43.83s of wall, which leaves this step under the census that
sets the tier's wall.

What the thinner sample costs is worth naming: it is the only per-record re-derivation a
pull request pays here, and the rest of `check_sample` compares the retained document
against itself. Twelve records spread over the whole range is a tripwire for anything
global -- a changed tolerance, a changed witness, a changed algorithm -- and it is not a
substitute for `single-square translation escape screen`, which re-screens all 324 on the
deferred surface. Derived from `sample_strides_for_corpus(KNOWN_BEST_CORPUS)` so
widening to 1024 switches automatically to `N1024_SAMPLE_STRIDES.screen` (256).
"""


GRID_SAMPLE_STRIDE: int = _LIVE_SAMPLE_STRIDES.grid
"""The same idea again, for the exact rational grid replay in `check_basic_bounds`.

Nine, like the atlas and unlike the screen, and it is set against the `checks` job rather
than the sweeps one. `verify_grid` buckets its pair enumeration, so one case is about
linear in its own `n` and the corpus total is quadratic in the last one: 2.75s at
`n<=100`, 12.65s at `n<=200`, 34.81s at all 305, measured with the tool's own `--max-n`
on 2026-09-07. Every ninth grid case is 4.15s of that, which took `exact verification`
from 84.21s to 53.60s and the whole `checks` tier from 120.03s to 87.56s on the box
`benchmarks/gate-cost-at-324/` names -- about 138s of the CI job that had just run
189.09s against a 195s ceiling.

A denser sample buys cases the deferred `exact rational grid replay` already covers, and
it buys them on a tier this step no longer floors: at every ninth case `exact
verification` is 55.1s against 62.3s of divided step time, so the queue sets the wall now
and the next second saved here is not a second off the job. A sparser one would stop
reaching the range's far end often enough to be a tripwire.

The stride is over the grid cases themselves rather than over `KNOWN_BEST_CORPUS`,
because which cases claim `E-basic-grid-upper` is a frontier fact that falls as
constructions are found: 305 of 324 today, and a case that stops claiming it stops being
this check's business. Striding the corpus range would thin the sample by however many
non-grid cases it happened to land on. Derived from
`sample_strides_for_corpus(KNOWN_BEST_CORPUS)` so widening to 1024 switches automatically
to `N1024_SAMPLE_STRIDES.grid` (90).
"""


DEFAULT_DRAWINGS_SAMPLE_STRIDE: int = _LIVE_SAMPLE_STRIDES.default_drawings
"""Sample stride for `devtools.default_drawings --check --sample`.

At `n = 1..324` (`stride = 1`), measuring all 324 counts costs ~35 cpu-seconds (~52,650
squares across 324 houses and ~102 drawn views), which fits inside both `--records` and
`--checks` without thinning. At `n = 1..1024` (524,800 squares), `sample_strides_for_corpus`
returns `16` (65 counts including both endpoints, 33,344 squares) so the PR check stays
below the `n = 1..324` serial cost while the full check moves to the deferred surface.
"""


def sampled_numbers(
    cases: CorpusRange = KNOWN_BEST_CORPUS, stride: int = ATLAS_SAMPLE_STRIDE
) -> tuple[int, ...]:
    """The cases a sampled check re-derives: every `stride`th, from the range's first.

    Both strides live here rather than in either tool because two things have to agree on
    each: the tool that samples, and `sqpack.cli.validate`, which matches the resulting
    count in that tool's output. The gate may not import `devtools`, so a constant defined
    in a tool would have had to be re-typed in the gate -- which is the shape of drift
    this module already exists to prevent for `CorpusRange`.
    """
    return sampled_sequence(cases.numbers, stride)


def sampled_sequence(numbers: Sequence[int], stride: int) -> tuple[int, ...]:
    """Every `stride`th of an explicit list of cases, from its first.

    The same rule as `sampled_numbers` for a set the corpus does not name. The grid replay
    samples the cases that claim a grid witness, which is a frontier fact rather than a
    range, so the sequence is passed in and only the rule is shared.
    """
    if stride < 1:
        raise ValueError("a sample stride must be positive")
    return tuple(numbers[::stride])


CALIBRATION_CORPUS = CorpusRange(first_n=1, last_n=100)
"""The cases the calibration-only annotation layers may read, and no more.

The chunk census, the partition atlas, the taxonomy, the evidence profile and the contact
overlay gallery were designed while their authors were looking at `n = 1..100`. A
taxonomy invented from a corpus cannot also be independent confirmation on that corpus,
so those instruments are calibration-only and stay pinned here while `KNOWN_BEST_CORPUS`
widens around them. That is decision `D4` of the atlas expansion plan: the new range has
to stay unseen to be usable as a holdout for a later confirmatory run, and an annotation
layer that quietly followed the manifest would spend it.

Sound screens are the deliberate exception and do not read this: a replayed translation
certificate and an exact tiling argument are certificates rather than instruments, so
they extend with `KNOWN_BEST_CORPUS`.

Widening this constant is a registered experiment, not a maintenance edit.
"""


def calibration_entries[EntryT: Mapping[str, Any]](
    entries: Iterable[EntryT],
) -> tuple[EntryT, ...]:
    """The manifest entries inside `CALIBRATION_CORPUS`, in the order they arrived.

    The one gate between a widening manifest and an instrument that must not widen with
    it. Reading the manifest is still how a calibration tool finds its witnesses; what it
    may not do is take the manifest's own extent as its scope.

    Selecting is only half of it: a manifest that has stopped carrying part of the
    calibration range is refused rather than quietly censused short, because a shortfall
    would otherwise reach the retained record as a smaller aggregate rather than as an
    error.
    """
    wanted = CALIBRATION_CORPUS.numbers
    selected = tuple(entry for entry in entries if int(entry["n"]) in wanted)
    missing = sorted(set(CALIBRATION_CORPUS.numbers) - {int(entry["n"]) for entry in selected})
    if missing:
        raise ValueError(
            f"the calibration corpus {CALIBRATION_CORPUS.label} is not fully present: "
            f"missing n = {missing}"
        )
    return selected


_CALIBRATION_RANGE = re.compile(r"n=\d+\.\.\d+")
"""How a range is written wherever a document states one inside a longer sentence."""


def declared_calibration_label(text: str, *, source: str) -> str:
    """The range a retained document says it covered, read out of its own prose.

    Several of the calibration documents declare their scope inside a sentence rather
    than in a field of its own -- `"...manifest.json; inspected n=1..100 calibration
    corpus"`. A downstream instrument that reads one of them is reading a scope as much
    as data, so it pulls the range out and checks it rather than trusting the filename.
    """
    found = _CALIBRATION_RANGE.findall(text)
    if not found:
        raise ValueError(f"{source} declares no calibration range: {text!r}")
    if len(set(found)) != 1:
        raise ValueError(
            f"{source} declares more than one calibration range: {sorted(set(found))}"
        )
    return found[0]


def require_calibration_label(observed: object, *, source: str) -> None:
    """Refuse when a retained schema's range constant and `CALIBRATION_CORPUS` disagree.

    The schema constants are the calibration record and are pinned at `n=1..100` on
    purpose. If someone widens the constant here without re-arguing the record, the tool
    that writes into that record stops rather than emitting a document whose declared
    scope is not the scope it read.
    """
    if observed != CALIBRATION_CORPUS.label:
        raise ValueError(
            f"{source} pins the calibration range at {observed!r} while CALIBRATION_CORPUS "
            f"is {CALIBRATION_CORPUS.label!r}; the calibration boundary (D4) is a "
            "registered decision, so re-argue the record rather than widening the constant"
        )


KNOWN_BEST_COMPOSITES = (
    CompositeSpec(
        first_n=1,
        last_n=100,
        columns=10,
        stem="known-best-1-100",
        # The card is a crop rather than a scale. Every unfurler shows a landscape card
        # and centre-crops what it is given, so the portrait composite would lose its
        # title and keep a band from the middle of the grid -- the part that says least
        # about what the picture is. Cropping it here means the crop is chosen rather
        # than inherited. The retained 1256-unit crop keeps the title and upper rows.
        # Its width follows the current canvas; the site uses a separate social card
        # for page unfurls, so this crop does not declare a fixed social aspect ratio.
        card_units=1256,
    ),
    CompositeSpec(
        first_n=1,
        last_n=324,
        columns=35,
        stem="known-best-1-324",
        placement=CompositePlacement.square_bound_triangle,
        # At the figure's card scale, row k holds (k-1)**2+1 through k**2. Aligning each
        # complete row on the right leaves the upper-left corner for the information
        # block; the final row sets the canvas width without shrinking any card.
        #
        # One raster: the original rectangular poster's 2x export cost 5,055,264 bytes
        # at 83 megapixels. The triangle widens the canvas further, while the PDF keeps
        # every square sharp at any zoom. The published figure keeps its 2x because it
        # is the copy people attach.
        raster_scales=(1,),
        # No link-preview card either. The card is the unfurl of one page, the
        # repository's front door, and that page already has one; a second would be a
        # second 9-megapixel binary with nothing pointing at it.
        card_units=None,
        # The three byte-budget levers, each measured before it was chosen and all of
        # them reported by `build_known_best_atlas --report`. At 52,650 squares the
        # house encoding costs about 24 MB, which is not a file to commit. See
        # the "two composites" section of `atlas/known-best/figure-playbook.md` for the
        # measurement each of these bought and why the per-n renderings keep all three.
        square_data_attributes=False,
        square_stroke_shared=True,
        coordinate_decimals=3,
    ),
)
"""Every composite figure published from the known-best corpus.

Two: the published 10-by-10 figure of the first hundred cases, and the right-aligned
square-bound triangle poster of the whole corpus. A third is a third entry here, not a
third copy of the builder: the geometry, the export set, the manifest record and the
drift report all read the specification.
"""

_NUMBER = r"[-+]?(?:(?:\d+(?:\.\d*)?)|(?:\.\d+))(?:[eE][-+]?\d+)?"
_PATH_TOKEN = re.compile(rf"[MmLlHhVvZz]|{_NUMBER}")
_TRANSFORM = re.compile(r"([A-Za-z]+)\s*\(([^)]*)\)")
_ALLOWED_PATH_COMMANDS = frozenset("MmLlHhVvZz")


class SourceGeometryError(ValueError):
    """A typed failure to recover complete unit-square geometry from a source asset."""

    def __init__(self, kind: str, detail: str):
        super().__init__(detail)
        self.kind = kind


@dataclass(frozen=True)
class Affine:
    """One SVG affine transform in column-vector convention."""

    a: Any
    b: Any
    c: Any
    d: Any
    e: Any
    f: Any

    @classmethod
    def identity(cls) -> Affine:
        return cls(mp.mpf(1), mp.mpf(0), mp.mpf(0), mp.mpf(1), mp.mpf(0), mp.mpf(0))

    def multiply(self, other: Affine) -> Affine:
        """Return ``self * other``, matching SVG transform-list composition."""
        return Affine(
            self.a * other.a + self.c * other.b,
            self.b * other.a + self.d * other.b,
            self.a * other.c + self.c * other.d,
            self.b * other.c + self.d * other.d,
            self.a * other.e + self.c * other.f + self.e,
            self.b * other.e + self.d * other.f + self.f,
        )

    def point(self, x: Any, y: Any) -> tuple[Any, Any]:
        return self.a * x + self.c * y + self.e, self.b * x + self.d * y + self.f


@dataclass(frozen=True)
class SquarePose:
    """A unit-square pose normalized to lower-left, y-up coordinates."""

    center_x: str
    center_y: str
    angle_degrees: str


@dataclass(frozen=True)
class KingbirdGeometry:
    side: str
    poses: tuple[SquarePose, ...]


@dataclass(frozen=True)
class UnitSquareGeometry:
    side: str
    upstream_declared_parent_content_sha256: str
    squares: tuple[tuple[tuple[str, str], ...], ...]


def _local_name(element: ET.Element) -> str:
    return element.tag.rsplit("}", 1)[-1]


def _numeric_list(text: str) -> list[Any]:
    return [mp.mpf(value) for value in re.findall(_NUMBER, text)]


def _translation(x: Any, y: Any = 0) -> Affine:
    return Affine(mp.mpf(1), mp.mpf(0), mp.mpf(0), mp.mpf(1), x, y)


def _rotation(angle_degrees: Any) -> Affine:
    radians = angle_degrees * mp.pi / 180
    cosine, sine = mp.cos(radians), mp.sin(radians)
    return Affine(cosine, sine, -sine, cosine, mp.mpf(0), mp.mpf(0))


def _parse_transform(text: str | None) -> Affine:
    result = Affine.identity()
    if not text:
        return result
    consumed = ""
    for match in _TRANSFORM.finditer(text):
        consumed += match.group(0)
        name = match.group(1)
        values = _numeric_list(match.group(2))
        if name == "translate" and values:
            transform = _translation(values[0], values[1] if len(values) > 1 else mp.mpf(0))
        elif name == "rotate" and values:
            transform = _rotation(values[0])
            if len(values) == 3:
                transform = (
                    _translation(values[1], values[2])
                    .multiply(transform)
                    .multiply(_translation(-values[1], -values[2]))
                )
            elif len(values) != 1:
                raise SourceGeometryError("unsupported-transform", f"invalid rotate: {text}")
        elif name == "scale" and values:
            scale_y = values[1] if len(values) > 1 else values[0]
            transform = Affine(values[0], mp.mpf(0), mp.mpf(0), scale_y, mp.mpf(0), mp.mpf(0))
        elif name == "matrix" and len(values) == 6:
            transform = Affine(*values)
        else:
            raise SourceGeometryError(
                "unsupported-transform", f"unsupported SVG transform {name!r}: {text}"
            )
        result = result.multiply(transform)
    remainder = re.sub(r"[\s,]", "", text)
    parsed = re.sub(r"[\s,]", "", consumed)
    if remainder != parsed:
        raise SourceGeometryError("unsupported-transform", f"cannot parse transform: {text}")
    return result


def _same(left: Any, right: Any, tolerance: Any) -> bool:
    return abs(left - right) <= tolerance


def _parse_path(data: str, tolerance: Any) -> list[list[tuple[Any, Any]]]:
    commands = set(re.findall(r"[A-Za-z]", data))
    unsupported = commands - _ALLOWED_PATH_COMMANDS
    if unsupported:
        raise SourceGeometryError(
            "unsupported-path", f"path uses unsupported commands {sorted(unsupported)}"
        )
    tokens = _PATH_TOKEN.findall(data)
    paths: list[list[tuple[Any, Any]]] = []
    current: list[tuple[Any, Any]] = []
    x = y = start_x = start_y = mp.mpf(0)
    command: str | None = None
    index = 0
    while index < len(tokens):
        token = tokens[index]
        if token in _ALLOWED_PATH_COMMANDS:
            command = token
            index += 1
            if token in "Zz":
                if current and not (
                    _same(x, start_x, tolerance) and _same(y, start_y, tolerance)
                ):
                    current.append((start_x, start_y))
                x, y = start_x, start_y
                command = None
            continue
        if command is None:
            raise SourceGeometryError("malformed-path", f"number without command in {data!r}")
        if command in "MmLl":
            if index + 1 >= len(tokens):
                raise SourceGeometryError(
                    "malformed-path", f"truncated coordinate pair: {data}"
                )
            next_x, next_y = mp.mpf(tokens[index]), mp.mpf(tokens[index + 1])
            index += 2
            if command in "ml":
                next_x += x
                next_y += y
            if command in "Mm":
                if current:
                    paths.append(current)
                current = []
                start_x, start_y = next_x, next_y
                command = "l" if command == "m" else "L"
            x, y = next_x, next_y
            current.append((x, y))
        elif command in "Hh":
            next_x = mp.mpf(tokens[index])
            index += 1
            x = x + next_x if command == "h" else next_x
            current.append((x, y))
        elif command in "Vv":
            next_y = mp.mpf(tokens[index])
            index += 1
            y = y + next_y if command == "v" else next_y
            current.append((x, y))
    if current:
        paths.append(current)
    return paths


def _remove_collinear(vertices: list[tuple[Any, Any]], tolerance: Any) -> list[tuple[Any, Any]]:
    cleaned: list[tuple[Any, Any]] = []
    for vertex in vertices:
        if not cleaned or not (
            _same(vertex[0], cleaned[-1][0], tolerance)
            and _same(vertex[1], cleaned[-1][1], tolerance)
        ):
            cleaned.append(vertex)
    if (
        len(cleaned) > 1
        and _same(cleaned[0][0], cleaned[-1][0], tolerance)
        and _same(cleaned[0][1], cleaned[-1][1], tolerance)
    ):
        cleaned.pop()
    if len(cleaned) < 3:
        return cleaned
    result: list[tuple[Any, Any]] = []
    for index, current in enumerate(cleaned):
        previous = cleaned[index - 1]
        following = cleaned[(index + 1) % len(cleaned)]
        same_x = _same(previous[0], current[0], tolerance) and _same(
            current[0], following[0], tolerance
        )
        same_y = _same(previous[1], current[1], tolerance) and _same(
            current[1], following[1], tolerance
        )
        if not same_x and not same_y:
            result.append(current)
    return result


type Interval = tuple[Any, Any]
type Band = tuple[Any, Any, list[Interval]]


def _region_from_paths(
    paths: list[list[tuple[Any, Any]]], fill_rule: str, tolerance: Any
) -> list[Band]:
    polygons = [
        cleaned for path in paths if len(cleaned := _remove_collinear(path, tolerance)) >= 3
    ]
    y_coordinates = sorted({point[1] for polygon in polygons for point in polygon})
    region: list[Band] = []
    for y_start, y_end in pairwise(y_coordinates):
        test_y = (y_start + y_end) / 2
        crossings: list[tuple[Any, int]] = []
        for polygon in polygons:
            for index, first in enumerate(polygon):
                second = polygon[(index + 1) % len(polygon)]
                if (first[1] < test_y < second[1]) or (second[1] < test_y < first[1]):
                    direction = 1 if second[1] > first[1] else -1
                    if _same(first[0], second[0], tolerance):
                        crossing_x = first[0]
                    else:
                        ratio = (test_y - first[1]) / (second[1] - first[1])
                        crossing_x = first[0] + ratio * (second[0] - first[0])
                    crossings.append((crossing_x, direction))
        crossings.sort(key=lambda item: item[0])
        intervals: list[Interval] = []
        if fill_rule == "evenodd":
            intervals.extend(
                (crossings[index][0], crossings[index + 1][0])
                for index in range(0, len(crossings) - 1, 2)
            )
        else:
            winding = 0
            interval_start = None
            for crossing_x, direction in crossings:
                previous = winding
                winding += direction
                if previous == 0 and winding != 0:
                    interval_start = crossing_x
                elif previous != 0 and winding == 0 and interval_start is not None:
                    intervals.append((interval_start, crossing_x))
                    interval_start = None
        if intervals:
            region.append((y_start, y_end, intervals))
    return region


def _region_empty(region: list[Band], tolerance: Any) -> bool:
    return not any(
        right - left > tolerance and y_end - y_start > tolerance
        for y_start, y_end, intervals in region
        for left, right in intervals
    )


def _square_in_region(x: Any, y: Any, region: list[Band], tolerance: Any) -> bool:
    covered = mp.mpf(0)
    for y_start, y_end, intervals in region:
        overlap_start, overlap_end = max(y, y_start), min(y + 1, y_end)
        if overlap_end <= overlap_start + tolerance:
            continue
        if any(
            left <= x + tolerance and right >= x + 1 - tolerance for left, right in intervals
        ):
            covered += overlap_end - overlap_start
    return covered >= 1 - tolerance


def _corner_square(region: list[Band], tolerance: Any) -> tuple[Any, Any] | None:
    corners = [
        corner
        for y_start, y_end, intervals in region
        for left, right in intervals
        for corner in ((left, y_start), (right, y_start), (left, y_end), (right, y_end))
    ]
    for x, y in corners:
        if _square_in_region(x, y, region, tolerance):
            return x, y
    for x, y in corners:
        for delta_x, delta_y in ((-1, 0), (0, -1), (-1, -1)):
            if _square_in_region(x + delta_x, y + delta_y, region, tolerance):
                return x + delta_x, y + delta_y
    return None


def _subtract_square(region: list[Band], x: Any, y: Any, tolerance: Any) -> list[Band]:
    result: list[Band] = []
    for y_start, y_end, intervals in region:
        if y_end <= y + tolerance or y_start >= y + 1 - tolerance:
            result.append((y_start, y_end, list(intervals)))
            continue
        if y_start < y - tolerance:
            result.append((y_start, y, list(intervals)))
        overlap_start, overlap_end = max(y_start, y), min(y_end, y + 1)
        remaining: list[Interval] = []
        for left, right in intervals:
            if right <= x + tolerance or left >= x + 1 - tolerance:
                remaining.append((left, right))
            else:
                if left < x - tolerance:
                    remaining.append((left, x))
                if right > x + 1 + tolerance:
                    remaining.append((x + 1, right))
        if remaining and overlap_end > overlap_start + tolerance:
            result.append((overlap_start, overlap_end, remaining))
        if y_end > y + 1 + tolerance:
            result.append((y + 1, y_end, list(intervals)))
    return result


def _path_centers(data: str, fill_rule: str, tolerance: Any) -> list[tuple[Any, Any]]:
    region = _region_from_paths(_parse_path(data, tolerance), fill_rule, tolerance)
    centers: list[tuple[Any, Any]] = []
    for _ in range(10_000):
        if _region_empty(region, tolerance):
            return centers
        corner = _corner_square(region, tolerance)
        if corner is None:
            break
        region = _subtract_square(region, corner[0], corner[1], tolerance)
        centers.append((corner[0] + mp.mpf("0.5"), corner[1] + mp.mpf("0.5")))
    raise SourceGeometryError("non-tileable-path", "path leaves a non-unit-square residue")


def _format(value: Any, digits: int = NORMALIZATION_DIGITS) -> str:
    if abs(value) < mp.mpf(10) ** (-(digits - 10)):
        return "0"
    return str(
        mp.nstr(
            value,
            digits,
            strip_zeros=True,
            min_fixed=-10_000,
            max_fixed=10_000,
        )
    )


def _has_fill_none(element: ET.Element, *, inherited: bool) -> bool:
    style = re.sub(r"\s+", "", element.get("style", "")).lower()
    fill = element.get("fill", "").replace(" ", "").lower()
    return inherited or "fill:none" in style or fill == "none"


def parse_kingbird_svg(text: str, *, expected_n: int | None = None) -> KingbirdGeometry:
    """Recover every intended unit square from a supplied Kingbird catalogue SVG."""
    with mp.workdps(NORMALIZATION_DIGITS + 40):
        try:
            root = ET.fromstring(text)
        except ET.ParseError as error:
            raise SourceGeometryError("malformed-svg", str(error)) from error
        definitions: dict[str, ET.Element] = {}
        for element in root.iter():
            if identifier := element.get("id"):
                # Kingbird has a few invalid duplicate IDs. DOM getElementById resolves
                # the first element in tree order, so mirror that recovery behavior.
                definitions.setdefault(identifier, element)
        outer = definitions.get("outer")
        if outer is None or _local_name(outer) != "rect":
            raise SourceGeometryError("outer-frame-missing", "expected a rectangular #outer")
        tolerance = mp.mpf("1e-70")
        try:
            side = mp.mpf(outer.get("width", ""))
            outer_height = mp.mpf(outer.get("height", ""))
        except ValueError as error:
            raise SourceGeometryError(
                "outer-frame-malformed", "outer frame needs numeric width and height"
            ) from error
        if side <= 0 or not _same(side, outer_height, tolerance):
            raise SourceGeometryError(
                "outer-frame-not-square", "outer frame needs equal positive dimensions"
            )
        outer_x = mp.mpf(outer.get("x", "0"))
        outer_y = mp.mpf(outer.get("y", "0"))
        extracted: list[tuple[Any, Any, Any]] = []
        ignored_bare_local_references: list[str] = []

        def add_center(x: Any, y: Any, transform: Affine) -> None:
            center_x, center_y = transform.point(x, y)
            column_norm = mp.sqrt(transform.a * transform.a + transform.b * transform.b)
            other_norm = mp.sqrt(transform.c * transform.c + transform.d * transform.d)
            orthogonality = transform.a * transform.c + transform.b * transform.d
            if (
                abs(column_norm - 1) > mp.mpf("1e-25")
                or abs(other_norm - 1) > mp.mpf("1e-25")
                or abs(orthogonality) > mp.mpf("1e-25")
            ):
                raise SourceGeometryError(
                    "non-rigid-transform", "source square transform is not an isometry"
                )
            angle = mp.degrees(mp.atan2(-transform.b, transform.a)) % 90
            if min(abs(angle), abs(angle - 90)) < mp.mpf("1e-70"):
                angle = mp.mpf(0)
            extracted.append((center_x - outer_x, outer_y + side - center_y, angle))

        active_references: set[str] = set()

        def process(  # noqa: PLR0911
            element: ET.Element,
            inherited_transform: Affine,
            *,
            inherited_fill_none: bool = False,
        ) -> None:
            tag = _local_name(element)
            if tag in {"defs", "script"}:
                return
            fill_none = _has_fill_none(element, inherited=inherited_fill_none)
            transform = inherited_transform.multiply(_parse_transform(element.get("transform")))
            if tag == "use":
                href = element.get("href") or next(
                    (value for key, value in element.attrib.items() if key.endswith("}href")),
                    "",
                )
                if href == "#outer" or fill_none:
                    return
                if href.startswith("#"):
                    reference = href[1:]
                elif href in definitions and expected_n is not None:
                    # A bare href is not a same-document reference. One Kingbird source
                    # contains such a no-op typo; skip it only when the catalogue count
                    # supplied by the caller can reconcile all remaining geometry.
                    ignored_bare_local_references.append(href)
                    return
                else:
                    raise SourceGeometryError(
                        "broken-reference", f"unresolved SVG use {href!r}"
                    )
                if not reference or reference not in definitions:
                    raise SourceGeometryError(
                        "broken-reference", f"unresolved SVG use {href!r}"
                    )
                if reference in active_references:
                    raise SourceGeometryError(
                        "cyclic-reference", f"cyclic SVG use #{reference}"
                    )
                x, y = mp.mpf(element.get("x", "0")), mp.mpf(element.get("y", "0"))
                active_references.add(reference)
                try:
                    process(
                        definitions[reference],
                        transform.multiply(_translation(x, y)),
                        inherited_fill_none=fill_none,
                    )
                finally:
                    active_references.remove(reference)
                return
            if tag == "g":
                for child in element:
                    process(child, transform, inherited_fill_none=fill_none)
                return
            if fill_none:
                return
            if tag == "rect":
                if element.get("id") == "outer":
                    return
                width, height = (
                    mp.mpf(element.get("width", "0")),
                    mp.mpf(element.get("height", "0")),
                )
                rounded_width, rounded_height = int(mp.nint(width)), int(mp.nint(height))
                if (
                    rounded_width < 1
                    or rounded_height < 1
                    or not _same(width, rounded_width, tolerance)
                    or not _same(height, rounded_height, tolerance)
                ):
                    raise SourceGeometryError(
                        "non-unit-tiling-rect",
                        f"filled rect is not an integer unit-square block: {width} by {height}",
                    )
                x, y = mp.mpf(element.get("x", "0")), mp.mpf(element.get("y", "0"))
                for column in range(rounded_width):
                    for row in range(rounded_height):
                        add_center(
                            x + column + mp.mpf("0.5"),
                            y + row + mp.mpf("0.5"),
                            transform,
                        )
                return
            if tag == "path":
                data = element.get("d")
                if data:
                    for x, y in _path_centers(
                        data, element.get("fill-rule", "nonzero"), tolerance
                    ):
                        add_center(x, y, transform)
                return
            if tag not in {"title", "desc", "metadata", "circle"}:
                raise SourceGeometryError("unsupported-element", f"unsupported filled <{tag}>")

        for child in root:
            process(child, Affine.identity())
        if not extracted:
            raise SourceGeometryError("empty-geometry", "source contains no unit squares")
        if ignored_bare_local_references and len(extracted) != expected_n:
            raise SourceGeometryError(
                "broken-reference",
                "bare local SVG use cannot be ignored because the remaining geometry "
                f"has {len(extracted)} squares, not {expected_n}",
            )
        if expected_n is not None and len(extracted) != expected_n:
            raise SourceGeometryError(
                "square-count-mismatch",
                f"expected {expected_n} squares but extracted {len(extracted)}",
            )
        poses = tuple(
            SquarePose(_format(x), _format(y), _format(angle)) for x, y, angle in extracted
        )
        return KingbirdGeometry(_format(side), poses)


def parse_unitsquare_svg(text: str, *, expected_n: int) -> UnitSquareGeometry:
    """Recover approximate corners from a UnitSquare public evidence rendering."""
    with mp.workdps(NORMALIZATION_DIGITS + 40):
        try:
            root = ET.fromstring(text)
        except ET.ParseError as error:
            raise SourceGeometryError("malformed-svg", str(error)) from error
        metadata_element = next(
            (element for element in root if _local_name(element) == "metadata"), None
        )
        if metadata_element is None or not metadata_element.text:
            raise SourceGeometryError("metadata-missing", "UnitSquare SVG has no metadata")
        try:
            metadata = json.loads(html.unescape(metadata_element.text.strip()))
        except json.JSONDecodeError as error:
            raise SourceGeometryError("metadata-malformed", str(error)) from error
        if (
            metadata.get("schema") != "unitsquare.sota-svg.v1"
            or metadata.get("n") != expected_n
        ):
            raise SourceGeometryError("metadata-mismatch", "unexpected UnitSquare SVG metadata")
        side = mp.mpf(str(metadata["proven_side"]))
        upstream_declared_parent_content_sha256 = str(metadata["source_sha256"])
        frame = next(
            (
                element
                for element in root
                if _local_name(element) == "rect"
                and element.get("x") is not None
                and element.get("y") is not None
                and element.get("width") == element.get("height")
            ),
            None,
        )
        if frame is None:
            raise SourceGeometryError("frame-missing", "UnitSquare SVG has no square frame")
        frame_x, frame_y = mp.mpf(frame.get("x", "")), mp.mpf(frame.get("y", ""))
        frame_size = mp.mpf(frame.get("width", ""))
        squares: list[tuple[tuple[str, str], ...]] = []
        for polygon in root.iter():
            if _local_name(polygon) != "polygon" or polygon.get("data-square-id") is None:
                continue
            values = _numeric_list(polygon.get("points", ""))
            if len(values) != 8:
                raise SourceGeometryError("malformed-polygon", "expected four polygon points")
            corners = []
            for x, y in zip(values[::2], values[1::2], strict=True):
                normalized_x = (x - frame_x) * side / frame_size
                normalized_y = (frame_y + frame_size - y) * side / frame_size
                corners.append((_format(normalized_x), _format(normalized_y)))
            # The y-axis reflection reverses the polygon winding. Restore cyclic CCW
            # order so the shared unit-square checker sees the intended edge sequence.
            squares.append(tuple(reversed(corners)))
        if len(squares) != expected_n:
            raise SourceGeometryError(
                "square-count-mismatch",
                f"expected {expected_n} squares but extracted {len(squares)}",
            )
        return UnitSquareGeometry(
            _format(side), upstream_declared_parent_content_sha256, tuple(squares)
        )


def exact_grid_witness(
    n: int,
    side: int,
    *,
    frontier_path: str,
    witness_id: str | None = None,
    witness_path: str | None = None,
    source_key: str = "E-basic-grid-upper",
    limitations: str | None = None,
) -> dict[str, Any]:
    """Build the canonical row-major exact grid witness for one integer record."""
    if n < 1 or side < 1 or side * side < n:
        raise ValueError("grid witness requires 1 <= n <= side^2")
    squares = []
    for index in range(n):
        x, y = index % side, index // side
        squares.append(
            {
                "id": index + 1,
                "corners": [
                    [str(x), str(y)],
                    [str(x + 1), str(y)],
                    [str(x + 1), str(y + 1)],
                    [str(x), str(y + 1)],
                ],
            }
        )
    witness_id = witness_id or f"W-known-best-n{n:03d}"
    witness_path = witness_path or f"witnesses/known-best/n-{n:03d}.yaml"
    limitations = limitations or (
        "Verifies this known-best upper-bound construction, not uniqueness; "
        "optimality comes only from the separately cited frontier lower bound."
    )
    return {
        "id": witness_id,
        "n": n,
        "side": str(side),
        "square_size": "1",
        "representation": "corners",
        "scalar": {"kind": "rational"},
        "coordinates": {
            "origin": "lower-left",
            "axes": "x-right-y-up",
            "angle_unit": "not-applicable",
        },
        "squares": squares,
        "claim": {
            "coordinate_provenance": "verified",
            "method": "exact-algebraic",
            "limitations": limitations,
        },
        "source": {
            "key": source_key,
            "path": frontier_path,
        },
        "certificate": {
            "kind": "exact-rational-sat",
            "replay": f"uv run --frozen packing-witness verify {witness_path}",
        },
    }


def _checked_witness(
    witness: dict[str, Any], *, tolerance: str, witness_path: str
) -> dict[str, Any]:
    result, report = numerical_check(
        witness,
        method="numerical-multiprecision",
        precision=CHECK_DIGITS,
        tolerance=tolerance,
    )
    if not report.valid:
        first = report.failures[0] if report.failures else "unknown failure"
        raise SourceGeometryError(
            "numerical-check-failed", f"{witness['id']} failed normalization check: {first}"
        )
    witness["claim"]["coordinate_provenance"] = "numerically-checked"
    witness["certificate"] = {
        "kind": "numerical-feasibility-receipt",
        "replay": (
            "uv run --frozen packing-witness check "
            f"{witness_path} --method numerical-multiprecision "
            f"--precision {CHECK_DIGITS} --tolerance {tolerance}"
        ),
        "result": result,
    }
    return witness


def kingbird_derived_witness(
    n: int,
    retained_witness: Mapping[str, Any],
    *,
    source_n: int,
    source_path: str,
    source_url: str,
    retrieved: str = RETRIEVED_DATE,
    revision: str | None = None,
    revision_sha256: str | None = None,
) -> dict[str, Any]:
    """Recheck retained Kingbird numerical facts without requiring the source SVG.

    ``retrieved`` is a parameter rather than the module constant because a corpus is
    acquired in passes, and the date belongs to the pass that read the source rather
    than to this function. The default keeps the 34 witnesses of the 2026-08-26 pass
    stating what they have always stated; a later pass supplies its own date.

    ``revision`` names a third party's pinned parse of the catalogue SVG, where the facts
    were read from that parse rather than from the SVG itself:
    ``devtools.derive_kingbird_facts --from-parse`` writes it, for a count whose SVG this
    repository could not fetch. It is kept in ``source.revision`` and stated in the
    limitations, so the witness says whose reading of the picture its numbers are.
    ``revision_sha256`` is the SHA-256 of that parse file's bytes, required with a
    revision and kept in ``source.revision_sha256``: the parse is not retained here, so
    its digest is what ties the witness to the bytes it was read from.
    """
    if revision is not None and not re.fullmatch(r"[0-9a-f]{64}", revision_sha256 or ""):
        raise ValueError(
            "a witness read from a parse records the parse's revision_sha256, 64 hex digits"
        )
    if revision is None and revision_sha256 is not None:
        raise ValueError("revision_sha256 is the digest of a revision's file; none is named")
    expected_id = f"W-known-best-n{n:03d}"
    if retained_witness.get("id") != expected_id or retained_witness.get("n") != n:
        raise ValueError("retained Kingbird witness identity does not match requested n")
    if not 1 <= n <= source_n:
        raise ValueError("Kingbird source count does not cover requested n")
    if retained_witness.get("representation") != "center-angle":
        raise ValueError("retained Kingbird facts must use center-angle representation")
    scalar = retained_witness.get("scalar")
    if not isinstance(scalar, Mapping) or scalar.get("kind") != "decimal":
        raise ValueError("retained Kingbird facts must use decimal scalars")
    squares = retained_witness.get("squares")
    if not isinstance(squares, list) or len(squares) != n:
        raise ValueError("retained Kingbird facts do not contain the requested square count")

    witness_path = f"witnesses/known-best/n-{n:03d}.yaml"
    derivation = (
        "direct retained numerical center/angle facts"
        if n == source_n
        else (
            f"retained numerical center/angle subpacking for n={n} from the "
            f"catalogue's n={source_n} construction"
        )
    )
    if revision is not None:
        derivation = (
            f"{derivation}, read from {revision}, a third party's binary64 parse of the "
            "catalogue SVG, and not from the SVG itself"
        )
    witness = deepcopy(dict(retained_witness))
    witness["claim"] = {
        "coordinate_provenance": "reported",
        "method": "numerical-multiprecision",
        "precision": {"decimal_digits": CHECK_DIGITS, "rounding": "nearest"},
        "tolerance": KINGBIRD_TOLERANCE,
        "limitations": (
            f"{derivation}. The source metadata supplies attribution and provenance; "
            "the upstream SVG is not retained because no express redistribution terms "
            "were located. This conservative retention policy is not a legal conclusion. "
            "The replayed finite-precision numerical check establishes only "
            "tolerance-bounded feasibility of these retained facts, not exact geometry, "
            "an exact certificate, or optimality."
        ),
    }
    witness["source"] = {
        "key": "Kingbird derived numerical facts",
        "path": source_path,
        "url": source_url,
        "retrieved": retrieved,
        **({"revision": revision} if revision is not None else {}),
        **({"revision_sha256": revision_sha256} if revision_sha256 is not None else {}),
    }
    witness.pop("certificate", None)
    return _checked_witness(witness, tolerance=KINGBIRD_TOLERANCE, witness_path=witness_path)


def packet_derived_witness(
    n: int,
    retained_witness: Mapping[str, Any],
    *,
    source_key: str,
    source_path: str,
    retrieved: str,
    tolerance: str = PACKET_TOLERANCE,
) -> dict[str, Any]:
    """Recheck the derived facts a source packet retains in place of its upstream bytes.

    The packet's own witness carries the source's centres and angles verbatim, with the
    source's URL and pinned revision; this keeps them and renames the witness into the
    atlas. Like the Kingbird facts, the replayed check establishes only
    tolerance-bounded feasibility; whether the packing is certified is the case record's
    business, through its own evidence.
    """
    if retained_witness.get("n") != n:
        raise ValueError("retained packet witness does not describe the requested n")
    if retained_witness.get("representation") != "center-angle":
        raise ValueError("retained packet facts must use center-angle representation")
    squares = retained_witness.get("squares")
    if not isinstance(squares, list) or len(squares) != n:
        raise ValueError("retained packet facts do not contain the requested square count")
    upstream = retained_witness.get("source")
    if not isinstance(upstream, Mapping) or not upstream.get("url"):
        raise ValueError("retained packet facts must name their upstream file")
    witness_path = f"witnesses/known-best/n-{n:03d}.yaml"
    witness = deepcopy(dict(retained_witness))
    witness["id"] = f"W-known-best-n{n:03d}"
    witness["claim"] = {
        "coordinate_provenance": "reported",
        "method": "numerical-multiprecision",
        "precision": {"decimal_digits": CHECK_DIGITS, "rounding": "nearest"},
        "tolerance": tolerance,
        "limitations": (
            "Direct retained numerical center/angle facts from a source packet that keeps "
            "derived facts only, because the source publishes no licence; the upstream "
            "file is pinned by digest in the packet, not retained. This conservative "
            "retention policy is not a legal conclusion. The replayed finite-precision "
            "numerical check establishes only tolerance-bounded feasibility of these "
            "facts, not exact geometry, an exact certificate, or optimality."
        ),
    }
    witness["source"] = {
        "key": source_key,
        "path": source_path,
        "url": str(upstream["url"]),
        "retrieved": retrieved,
        **({"revision": str(upstream["revision"])} if upstream.get("revision") else {}),
    }
    witness.pop("certificate", None)
    return _checked_witness(witness, tolerance=tolerance, witness_path=witness_path)


def unitsquare_witness(
    n: int,
    geometry: UnitSquareGeometry,
    *,
    source_path: str,
    source_url: str,
    witness_id: str | None = None,
    witness_path: str | None = None,
    limitations: str | None = None,
) -> dict[str, Any]:
    """Build and check one rendering-derived UnitSquare public witness."""
    witness_id = witness_id or f"W-known-best-n{n:03d}"
    witness_path = witness_path or f"witnesses/known-best/n-{n:03d}.yaml"
    limitations = limitations or (
        "Coordinates were recovered from the public six-decimal SVG rendering, "
        "not the unavailable governed interval boxes named by its metadata. This "
        "checks the displayed construction only and does not replay the source's "
        "interval claim or prove optimality."
    )
    witness = {
        "id": witness_id,
        "n": n,
        "side": geometry.side,
        "square_size": "1",
        "representation": "corners",
        "scalar": {"kind": "decimal"},
        "coordinates": {
            "origin": "lower-left",
            "axes": "x-right-y-up",
            "angle_unit": "not-applicable",
        },
        "squares": [
            {
                "id": index,
                "corners": [[x, y] for x, y in corners],
            }
            for index, corners in enumerate(geometry.squares, start=1)
        ],
        "claim": {
            "coordinate_provenance": "reported",
            "method": "numerical-multiprecision",
            "precision": {"decimal_digits": CHECK_DIGITS, "rounding": "nearest"},
            "tolerance": UNITSQUARE_TOLERANCE,
            "limitations": limitations,
        },
        "source": {
            "key": "UnitSquare public SOTA rendering",
            "path": source_path,
            "url": source_url,
            "retrieved": RETRIEVED_DATE,
            "revision": (
                "upstream-declared parent-content SHA-256 "
                f"{geometry.upstream_declared_parent_content_sha256}"
            ),
        },
    }
    return _checked_witness(witness, tolerance=UNITSQUARE_TOLERANCE, witness_path=witness_path)


def catalogue_source_map(
    path: Path, *, first_n: int = 1, last_n: int = 100
) -> dict[int, tuple[str, int, tuple[int, ...]]]:
    """Map a closed range of listed counts to their active Kingbird SVGs."""
    if first_n < 1 or last_n < first_n:
        raise ValueError("catalogue range must be nonempty and positive")
    text = re.sub(r"<!--.*?-->", "", path.read_text(encoding="utf-8"), flags=re.DOTALL)
    pattern = re.compile(
        r'<div class="box"><font size="\+3">\s*([0-9 ,]+)<br>'
        r'<a href="(square-[^"]+\.svg)"',
        re.IGNORECASE,
    )
    result: dict[int, tuple[str, int, tuple[int, ...]]] = {}
    for label, filename in pattern.findall(text):
        values = tuple(int(value) for value in re.findall(r"\d+", label))
        selected = tuple(n for n in values if first_n <= n <= last_n)
        if not selected:
            continue
        source_n = max(values)
        for n in selected:
            result[n] = filename, source_n, values
    return result


def rational_integer(value: str) -> int | None:
    """Return an exact integer decimal, otherwise ``None``."""
    rational = Fraction(value)
    return rational.numerator if rational.denominator == 1 else None
