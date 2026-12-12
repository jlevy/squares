#!/usr/bin/env python3
"""Close a witness's free grid slack and straighten its near-axis squares, exactly.

Usage, from `packing/`, after
`uv run --frozen --all-extras --group dev python -m devtools.regularize_grid_slack`:

    --n 302 303 --run-dir DIR [--near-axis-degrees 0.5] [--trust 0.45]
        [--time-limit 120] [--wall-timeout SECONDS]

A prototype generator for the regularized drawing layer
(`docs/project/policies/regularization-policy.md`). The atlas shades a square by how many
of its four sides it shares whole with a wall or a same-angle neighbour, so a grid region
reads as one dark hue only when its squares sit flush and aligned. Where they do not,
the census `devtools.census_drawing_regularity` names the faces: slack, a misaligned or
staggered neighbour, a near miss of a few millionths, or a neighbour a hair off the
axes. This tool asks which of those the packing can close at the record's own side, and
closes them, in five steps:

1. **The exact frame.** `regularize_same_side.exact_frame`: a rational witness's own
   geometry, a decimal witness's 36-digit rational promotion at centre dilation 1, or a
   number-field witness's own pose over its field (an algebraic house, think-mbdw); its
   side is `s_W`. Over a field the placement below works in binary64 as ever, and the
   re-solve, the view and both exact routes are in the field: the view is written in
   the witness's own field and decided by `exact_verify` over `sqpack.field` and by
   `check_algebraic_witness_independent`. Where no view exists at `s_W` and the record's
   verified upper bound `U` is rational and above it, the same squares are tried again in
   a box of side `U`, the policy's `bound` frame (a decimal witness whose printed side
   truncates its optimum, n = 171 and 198). Where `U` is rational and below `s_W`, the box
   of side `U` is tried first: a view at `s_W` would draw the packing above the best known
   side (owner, 13 October 2026). Every rotation stays the witness's own exact one,
   except:
2. **Straightening.** Each square tilted by less than `--near-axis-degrees` (default half a
   degree, the workbench's colour tolerance; any nonzero tilt, including those under the
   house's `1e-6` radians) is turned to the axes about its centre, when the placement
   below is still feasible with it turned. All of them are tried together first; when
   that is infeasible, one at a time from the smallest tilt, each kept only if the
   placement stays feasible. Feasibility is the LP's with the separating normals chosen
   at the start, so a refusal says no placement was found, not that none exists.
3. **Placement (MILP).** With every rotation fixed, a unit square's separation from a
   neighbour along a chosen face normal is linear in the two centres, and every point
   meeting those inequalities is a packing (upstream's `reg.place`, evand/square-packing,
   uses the same fact). Each centre may move by at most `--trust` per coordinate from the
   witness's and by at most `MOVE_BOUND` in L1, so by at most `1/2`: the generator's
   trust region, which keeps the placement near the witness's pose and its big-M
   constants tight. The bound holds in binary64, on the placement: the exact re-solve may
   move a centre up to `BLOWUP` (`1e-6`) further, so a view's largest move is at most
   `1/2 + 1e-6`. The policy measures a move and gates nothing on it (section 3, since 13
   October 2026). A binary per *coincidence* -- two squares of
   exactly one rotation class flush across a face with no offset along it, or an axis
   square flush on a wall: exactly a full shared side under the house rule -- is
   switched on by big-M constraints, and the objective maximizes full shared sides
   (two per pair, one per wall, the house total), with the L1 move from the witness as a
   tie-break worth less than one side. Every contact the witness already has under the
   house rule or the stage rule (`census_atlas_contact_shades`'s replicas) is kept as a
   constraint: the house residual of a pair or wall may not grow, and a stage contact
   stays within `STAGE_MARGIN` of its rule's `0.01` (or within its own residual, if that
   is larger). This is upstream's coincidence MILP (`reg.coincidences`) with three
   changes: it starts from the witness's own pose (no KKT solve), its tie-break is
   staying close to the witness rather than gravity, and it may not trade an existing
   contact away. Tilted squares translate with the rest; when that attempt yields no
   view, they are held at their exact poses and the step runs again.
4. **Re-placement (LP).** The chosen coincidences become equalities and the walls fixed
   coordinates; an LP minimizes the L1 move from the witness. HiGHS meets an equality to
   about `1e-10`, so every closed contact is tight at the `1e-9` the next step detects.
   A chosen set the MIP tolerance let through but no exact placement meets is thinned by
   an elastic LP (`replace_flush`).
5. **The exact re-solve.** `regularize_same_side`'s parts in its order -- rotations matched
   exactly (axis-aligned, or each square's own exact rotation, `own=True`), the contacts
   tight at the float pose as rows over `Q` or the witness's field, elimination in relax
   mode -- then both maintained exact routes, `sqpack.witness.exact_verify` and the
   independent checker of the view's kind. Only a pose
   both routes accept is a view. Two ways of choosing the rows are tried, as
   `exact_view` describes: the witness's own contacts among unchanged squares (n = 105
   has near contacts `1e-12` apart along nearly parallel faces, which closing would pin
   through a near-singular pair of rows), or every tight row, as the resolver does (a
   decimal promotion's near contacts of up to `1e-8`).

**What decides.** The exact routes decide validity; the float MILP and LP only propose a
pose. Identity is measured by `regularize_evand.identity` (`arrangement_gap` under the
box's eight symmetries, with the straightened squares as the named angle changes), and
the house and stage histograms by `regularize_evand.contact_shades`, against the witness
and against the project's current view of the count; a total that falls is reported as
the decision table's refusal (row 7). The drawing is measured by the house renderer
through `census_drawing_regularity.regularity`.

**Admission.** A run writes only into `--run-dir`, never into `witnesses/` or `atlas/`.
This module also decides a finished run's views by the policy's decision table
(`decided`) and gives the ones row 10 admits to the layer in its terms (`admitted`,
`admitted_views`); only `python -m devtools.regularize_evand layer --grid-run DIR
--grid-counts N ...` writes them into it.

**Limits.** A prototype, run on request. The MILP stops at `--time-limit` with its
best incumbent, so "the slack the packing forces" is what the incumbent leaves within the
trust region, not a proof that no placement closes more. Pairs whose rotations differ by
less than the house's tolerance but are not one exact class cannot coincide here; a
square straightened from a near-axis class loses the contacts it had with its own class
until the placement closes them again, and the regression report says so.
``--wall-timeout`` gives each count a wall-clock limit for the whole generation and
drawing on POSIX. On timeout the report records an incomplete refusal, the last entered
phase and the completed stages of each attempt. A refused exact variant samples negative
selected-row gaps by square and face or wall. The magnitude bounds cover gaps beyond the
range of binary64. Only the report is retained on timeout. A native solver call finishes
or reaches its own limit before Python handles a pending timeout.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
import signal
import time
import warnings
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field, replace
from fractions import Fraction
from pathlib import Path
from types import FrameType
from typing import Any

import numpy as np
from scipy.optimize import linprog, milp
from scipy.sparse import csr_array
from strif import atomic_output_file

from devtools import census_atlas_contact_shades as shades
from devtools import census_drawing_regularity as regularity
from devtools import exact_scalars as scalars
from devtools import improvement_rule
from devtools import regularize_axis_components as layer
from devtools import regularize_evand as driver
from devtools import regularize_same_side as same
from devtools.build_known_best_atlas import frame_from_witness
from devtools.regularized_drawings import grid_written_method
from devtools.retained_data import git_blob
from sqpack.field import FieldElement
from sqpack.render import render_packing_svg
from sqpack.render.model import RenderSpec
from sqpack.witness import validate_witness_document, witness_document
from sqpack.yamlio import load_yaml

ROOT = Path(__file__).resolve().parent.parent
REPO = ROOT.parent
KNOWN_BEST = ROOT / "witnesses/known-best"
WITNESS_SCHEMA = ROOT / "witnesses/witness.schema.yaml"
FORBIDDEN_OUTPUT_ROOTS = (ROOT / "witnesses", ROOT / "atlas")
GENERATOR = "regularize_grid_slack/3"
"""A prototype's version: changed by hand with any change that changes a view. Version 2
(think-mbdw, 26 October 2026) draws a witness over a number field in its own field, where
version 1 found no exact frame; tries a number-field witness's own contacts first, as a
rational witness's; and keeps each unchanged tilted square's own exact rotation rather
than its class representative's (`regularize_same_side.match_rotations(..., own=True)`).
Version 3 (7 December 2026) snaps sub-float64-underflow near-axis rotations (`canonical(r)
!= AXIS`), selects tight-row normals in exact arithmetic near zero gap, and drops already-
certified both-anchored pair rows in anchored re-solve fallbacks. Earlier versions' views
stay in the layer under their own names."""

METHOD = (
    "regularize_grid_slack/3: Evan Daniel's coincidence placement (evand/square-packing "
    "search/regularize reg.coincidences and reg.place, MIT), ported to start from the "
    "witness's exact frame, over its number field where it has one, and to keep its "
    "contacts, then the same-side exact re-solve"
)
METHODS = {
    "regularize_grid_slack/1": (
        "regularize_grid_slack/1: Evan Daniel's coincidence placement (evand/square-packing "
        "search/regularize reg.coincidences and reg.place, MIT), ported to start from the "
        "witness's exact frame and to keep its contacts, then the same-side exact re-solve"
    ),
    "regularize_grid_slack/2": (
        "regularize_grid_slack/2: Evan Daniel's coincidence placement (evand/square-packing "
        "search/regularize reg.coincidences and reg.place, MIT), ported to start from the "
        "witness's exact frame, over its number field where it has one, and to keep its "
        "contacts, then the same-side exact re-solve"
    ),
    GENERATOR: METHOD,
}
"""Each version's credit, by the version a run's report names: a result registered from a
version-1 run (`T-156`'s at n = 290) is reproduced with the method it was written with."""
"""The credit a view carries: the policy's section 7 credits a port of his method."""
NEAR_AXIS_DEGREES = 0.5
TRUST = 0.45
"""Per coordinate; with `MOVE_BOUND` a centre moves less than `1/2` from the witness in
the placement. Positive: `--trust 0` is refused."""
MOVE_BOUND = 0.5
"""A centre's L1 move from the witness in the binary64 placement: the trust region that
keeps its distance under `1/2` there and the placement's big-M constants tight; the exact
re-solve may add up to `BLOWUP`. The policy measures the move and no longer gates on it
(section 3)."""
TIME_LIMIT = 120.0
STAGE_MARGIN = 0.0099
"""A kept stage contact stays this close; the stage's frame rounds centres to `1e-6`."""
STAGE_LP_MARGIN = 0.00995
"""Slightly wider stage box for re-placement LP so `1e-6` MILP slack stays feasible."""
CONTACT_MODE_PAIR = "pair"
CONTACT_MODE_PER_SQUARE = "per-square"
CONTACT_MODE_NONE = "none"
CONTACT_MODES = (CONTACT_MODE_PAIR, CONTACT_MODE_PER_SQUARE, CONTACT_MODE_NONE)
WIDE_TRUST = 0.65
"""Trust radius used by `--escalate` to unblock free squares just past legacy `TRUST = 0.45`."""
HIGH_PRECISION_BITS = 200
"""Rational literal bit-length above which `exact_view` tries anchored variants first."""
CORNER_GAP = 0.25
"""Gap band for `--disjunctive-corners`: near-corner pairs with two near-separating axes."""
DEFAULT_SETTINGS = {
    "near_axis_degrees": NEAR_AXIS_DEGREES,
    "trust": TRUST,
    "time_limit": TIME_LIMIT,
    "stage_margin": STAGE_MARGIN,
}
"""What a run reports in `settings` when no option changes it; the layer's generator block."""
EPSILON = 1e-9
"""A kept house residual may always grow to this, three orders under the house's `2e-6`.
A floor at the LP's own noise (`1e-12`) leaves rows a few `1e-12` wide, which HiGHS
cannot meet (n = 211: a square at 0.0012 degrees could not be straightened), and a
residual this small is closed exactly by the re-solve's `1e-9` tight set anyway."""
UNMOVED = 1e-9
"""A square the LP moved by less than this keeps its exact centre in the re-solve."""
BLOWUP = 1e-6
"""A re-solved centre this far from the placement means nearly parallel tight rows."""
MAX_REOPEN_ROUNDS = 32
NEGATIVE_ROW_SAMPLE_LIMIT = 32
WATCH = 1e-6
"""Contacts this close to the placement are watched by the exact solve: see `BLOWUP`."""
FLOAT_OVERLAP = 1e-12
"""An overlap binary64 sees this clearly is refused before the exact routes run."""
EXACT_GAP = 1e-13
"""A tight row between two unchanged squares is closed only if the witness's own gap is
this small: what is left is the witness's exact contacts and its rotation classes' merge."""
LP_TOLERANCE = 1e-10
SMALL_MATRIX_VALUE = 1e-12
"""Lowest matrix cutoff HiGHS accepts; used only when a matrix has nonzero entries at or
below HiGHS's default `1e-9` drop threshold (unsnapped sub-`1e-9`-radian squares)."""
SMALL_MATRIX_THRESHOLD = 1e-9
FEASIBLE_LP_TIME_LIMIT = 2.0
"""Per-LP wall cap inside `feasible()` so HiGHS cannot cycle unbounded on large models."""
PHASE1_SLACK_CAP = 10.0
SNAP_TINY_DEGREES = 1e-6
"""Near-axis tilts below this are tried as one fast batch before bisection in `choose_snaps`."""
SNAP_BISECT_THRESHOLD = 8
"""Above this many near-axis squares, `choose_snaps` bisects in tilt order instead of O(k)."""
LARGE_N_ANCHORED_THRESHOLD = 325
"""From this count up, `exact_view` tries anchored variants before unanchored elimination."""
POSITIVE_GAP_DEFER = 1e-12
"""Incidental near-contacts with float gap above this are deferred during penetration repair."""
MAX_UNANCHOR_ROUNDS = 4
MAX_UNANCHOR_SQUARES = 16
REPAIR_LP_MARGIN = 1e-8
"""Safety margin added to non-flush separation rows when retrying a penetrated LP placement."""
HIGHS_RETRIES: tuple[tuple[float | None, bool], ...] = (
    (None, True),
    (1e-9, True),
    (1e-7, True),
    (None, False),
    (1e-9, False),
)
"""HiGHS feasibility tolerance (its default where `None`) and presolve, in the order tried."""
ELASTIC_PRICE = 1e6
"""The price of a unit of slack on a coincidence in the elastic re-placement."""
DROP_SLACK = 1e-9
HOUSE = shades.RULES[0]
STAGE = shades.RULES[1]

type Vector = tuple[float, float]
type Key = tuple[Fraction, Fraction]


@dataclass
class _TimedRun:
    """References to the active run's report records, including the unfinished attempt."""

    attempts: list[dict[str, Any]] = field(default_factory=list)
    last_phase: dict[str, Any] = field(default_factory=lambda: {"name": "regularize"})


_TIMED_RUN: ContextVar[_TimedRun | None] = ContextVar("grid_slack_timed_run", default=None)


def _phase(name: str, **detail: Any) -> None:
    progress = _TIMED_RUN.get()
    if progress is not None:
        progress.last_phase = {"name": name, **detail}


class GridSlackError(ValueError):
    """A count this tool cannot regularize, with the stage that refused it."""


@dataclass(frozen=True)
class Settings:
    near_axis_degrees: float = NEAR_AXIS_DEGREES
    trust: float = TRUST
    time_limit: float = TIME_LIMIT
    contact_mode: str = CONTACT_MODE_PAIR
    disjunctive_corners: bool = False
    from_current: bool = False
    mip_rel_gap: float = 0.0
    retry_budget: float | None = None
    escalate: bool = False

    def __post_init__(self) -> None:
        # The tie-break's weight divides by the trust region (`place`), and a region of
        # no width moves nothing (review B of #530, B5).
        if not self.trust > 0:
            raise GridSlackError(f"the trust region must be positive, not {self.trust}")
        if not (math.isfinite(self.time_limit) and self.time_limit > 0):
            raise GridSlackError(f"the time limit must be positive, not {self.time_limit}")
        if self.contact_mode not in CONTACT_MODES:
            raise GridSlackError(f"unknown contact mode {self.contact_mode!r}")
        if not (math.isfinite(self.mip_rel_gap) and self.mip_rel_gap >= 0.0):
            raise GridSlackError(
                f"the MIP relative gap must be non-negative, not {self.mip_rel_gap}"
            )
        if self.retry_budget is not None and not (
            math.isfinite(self.retry_budget) and self.retry_budget > 0
        ):
            raise GridSlackError(f"the retry budget must be positive, not {self.retry_budget}")


def move_bound_for(trust: float) -> float:
    """L1 move limit: `MOVE_BOUND` at default trust, scaling when `--trust` exceeds it."""
    return max(MOVE_BOUND, trust * (MOVE_BOUND / TRUST))


def positive(text: str) -> float:
    """A command-line value that must be a positive number."""
    value = float(text)
    if not value > 0:
        raise argparse.ArgumentTypeError(f"{text} is not positive")
    return value


@dataclass
class Geometry:
    """The float picture the MILP works on: start centres and fixed rotations."""

    side: float
    x0: np.ndarray
    y0: np.ndarray
    rotation: list[Vector]
    key: list[Key]
    """Each rotation's class modulo a quarter turn, exactly: the canonical turn."""
    axis: list[bool]
    snapped: list[int] = field(default_factory=list)
    frozen: list[bool] = field(default_factory=list)
    """Squares held at their exact start: the tilted ones, when an attempt freezes them."""


def canonical(rotation: same.Rotation) -> Key:
    """The quarter turn of `rotation` with `c > 0, s >= 0`: one key per class."""
    for quarter in range(4):
        c, s = same.turn(rotation, quarter)
        if c > 0 and s >= 0:
            return c, s
    raise GridSlackError("a rotation with no canonical quarter turn")


def tilt_degrees(rotation: same.Rotation) -> float:
    """Distance from the axes modulo a quarter turn, in degrees."""
    return same.class_distance(same.degrees_of(rotation), 0.0)


def view_poses(frame: same.Frame, snapped: Sequence[int]) -> list[same.GeneratorPose]:
    """The witness's own pose, with the `snapped` squares turned to the axes."""
    turned = set(snapped)
    poses: list[same.GeneratorPose] = []
    for index, ((x, y), rotation) in enumerate(
        zip(frame.centers, frame.rotations, strict=True)
    ):
        degrees = "0" if index in turned else repr(same.degrees_of(rotation))
        poses.append(
            same.GeneratorPose(same.plain_decimal(x, 50), same.plain_decimal(y, 50), degrees)
        )
    return poses


def geometry(frame: same.Frame, snapped: Sequence[int], *, freeze: bool = False) -> Geometry:
    """The start of the placement, rotations matched exactly as the re-solve will."""
    matched = same.match_rotations(frame, view_poses(frame, snapped), own=True)
    return Geometry(
        side=float(frame.side),
        x0=np.array([float(x) for x, _ in frame.centers]),
        y0=np.array([float(y) for _, y in frame.centers]),
        rotation=[(float(m.rotation[0]), float(m.rotation[1])) for m in matched],
        key=[canonical(m.rotation) for m in matched],
        axis=[m.source is None for m in matched],
        snapped=list(snapped),
        frozen=[freeze and m.source is not None for m in matched],
    )


# --------------------------------------------------------------------------- constraints


@dataclass
class Rows:
    """Linear rows `lo <= a . v <= hi` over the placement's variables."""

    entries: list[dict[int, float]] = field(default_factory=list)
    lo: list[float] = field(default_factory=list)
    hi: list[float] = field(default_factory=list)
    labels: list[str] = field(default_factory=list)

    def add(self, coefficients: dict[int, float], lo: float, hi: float, label: str) -> None:
        self.entries.append(coefficients)
        self.lo.append(lo)
        self.hi.append(hi)
        self.labels.append(label)

    def matrix(self, columns: int) -> csr_array:
        data: list[float] = []
        rows: list[int] = []
        cols: list[int] = []
        for row, coefficients in enumerate(self.entries):
            for column, value in coefficients.items():
                if value == 0.0:
                    continue
                rows.append(row)
                cols.append(column)
                data.append(value)
        return csr_array((data, (rows, cols)), shape=(len(self.entries), columns))


def _matrix_has_small_entries(matrix: csr_array) -> bool:
    """Whether `matrix` carries nonzero values at or below HiGHS's default `1e-9` cutoff."""
    if matrix.nnz == 0:
        return False
    magnitudes = np.abs(matrix.data)
    nonzero = magnitudes > 0.0
    return bool(nonzero.any() and float(magnitudes[nonzero].min()) <= SMALL_MATRIX_THRESHOLD)


def _pair_form(i: int, j: int, vector: Vector) -> dict[int, float]:
    """`vector . (c_j - c_i)` as a row."""
    vx, vy = vector
    return {
        column: value
        for column, value in ((2 * i, -vx), (2 * i + 1, -vy), (2 * j, vx), (2 * j + 1, vy))
        if value != 0.0
    }


def _support(rotation: Vector, normal: Vector) -> float:
    return same.support_f(rotation, normal)


def best_normal(g: Geometry, i: int, j: int) -> tuple[Vector, float, float]:
    """Upstream's `best_normal` at the start: the face normal of either square with the
    largest gap, oriented from `i` to `j`; returns it, the supports' sum and the gap."""
    dx, dy = g.x0[j] - g.x0[i], g.y0[j] - g.y0[i]
    best: tuple[Vector, float, float] | None = None
    for own in (i, j):
        c, s = g.rotation[own]
        for fx, fy in ((c, s), (-s, c)):
            sign = -1.0 if fx * dx + fy * dy < 0 else 1.0
            normal = (sign * fx, sign * fy)
            reach = _support(g.rotation[i], normal) + _support(g.rotation[j], normal)
            gap = normal[0] * dx + normal[1] * dy - reach
            if best is None or gap > best[2]:
                best = (normal, reach, gap)
    if best is None:  # Defensive: two squares always have four normals.
        raise GridSlackError("no separating normal")
    return best


def near_pairs(g: Geometry, reach: float) -> list[tuple[int, int]]:
    """Index pairs `i < j` whose start centres are within `reach`."""
    dx = g.x0[:, None] - g.x0[None, :]
    dy = g.y0[:, None] - g.y0[None, :]
    close = np.triu(dx * dx + dy * dy < reach * reach, 1)
    return [(int(i), int(j)) for i, j in zip(*np.nonzero(close), strict=True)]


def _separation_rows_for_pairs(g: Geometry, pairs: Sequence[tuple[int, int]]) -> Rows:
    """Keep each pair in `pairs` apart along its start separating normal."""
    rows = Rows()
    for i, j in pairs:
        normal, reach, _gap = best_normal(g, i, j)
        rows.add(_pair_form(i, j, normal), reach, math.inf, f"apart {i + 1} {j + 1}")
    return rows


def separation_rows(g: Geometry, trust: float) -> Rows:
    """Every pair that could meet within the trust region, kept apart along its normal."""
    return _separation_rows_for_pairs(
        g, near_pairs(g, math.sqrt(2) + 2 * math.sqrt(2) * trust + 0.05)
    )


def coordinate_bounds(g: Geometry, trust: float) -> tuple[np.ndarray, np.ndarray]:
    """The trust region intersected with the container, per centre coordinate."""
    n = len(g.rotation)
    lo, hi = np.empty(2 * n), np.empty(2 * n)
    for i in range(n):
        for axis, (start, normal) in enumerate(((g.x0[i], (1.0, 0.0)), (g.y0[i], (0.0, 1.0)))):
            extent = _support(g.rotation[i], normal)
            low, high = max(extent, start - trust), min(g.side - extent, start + trust)
            if g.frozen[i] or low > high:  # Held, or past its wall by rounding.
                low = high = start if g.frozen[i] else min(max(start, extent), g.side - extent)
            lo[2 * i + axis], hi[2 * i + axis] = low, high
    return lo, hi


@dataclass(frozen=True)
class Candidate:
    """A coincidence the MILP may switch on: a flush pair or an axis square on a wall."""

    kind: str
    """`pair` or `wall`."""
    i: int
    j: int
    """The partner, or for a wall its axis (0 or 1)."""
    along: Vector
    """Pair: the face normal from `i` to `j`; wall: the inward axis."""
    across: Vector
    high: bool = False
    """Wall: the far wall at `s_W`."""


def _class_axes(rotation: Vector) -> tuple[Vector, Vector]:
    c, s = rotation
    return (c, s), (-s, c)


def candidates(g: Geometry, trust: float) -> list[Candidate]:
    """Every coincidence reachable from the start within the trust region."""
    found: list[Candidate] = []
    for i, j in near_pairs(g, 1 + 2 * math.sqrt(2) * trust + 0.05):
        if g.key[i] != g.key[j]:
            continue
        dx, dy = g.x0[j] - g.x0[i], g.y0[j] - g.y0[i]
        for face, across in (_class_axes(g.rotation[i]), _class_axes(g.rotation[i])[::-1]):
            distance = face[0] * dx + face[1] * dy
            along = face if distance >= 0 else (-face[0], -face[1])
            offset = across[0] * dx + across[1] * dy
            if abs(abs(distance) - 1) < 2 * trust and abs(offset) < 2 * trust:
                found.append(Candidate("pair", i, j, along, across))
    for i, axis in enumerate(g.axis):
        if not axis:
            continue
        for coordinate, start in ((0, g.x0[i]), (1, g.y0[i])):
            if start - 0.5 < trust:
                found.append(Candidate("wall", i, coordinate, (0.0, 0.0), (0.0, 0.0)))
            if g.side - 0.5 - start < trust:
                found.append(
                    Candidate("wall", i, coordinate, (0.0, 0.0), (0.0, 0.0), high=True)
                )
    return found


def _id_index(witness: Mapping[str, Any]) -> dict[str, int]:
    return {str(row["id"]): index for index, row in enumerate(witness["squares"])}


WALL_FACES = {"wall-left": (0, False), "wall-right": (0, True), "wall-bottom": (1, False)}
WALL_FACES["wall-top"] = (1, True)


@dataclass
class Kept:
    """The witness's contacts the placement must keep, and those it cannot state."""

    rows: Rows
    unstated: list[str]


@dataclass(frozen=True)
class _WitnessContacts:
    """Precomputed house/stage contact tables for a witness, reused across `choose_snaps`."""

    house: Sequence[Sequence[Any]]
    stage: Sequence[Sequence[Any]]
    index: dict[str, int]


def _extract_witness_contacts(witness: Mapping[str, Any]) -> _WitnessContacts:
    exact, frame, _degrees = shades.packings_from_witness(dict(witness))
    return _WitnessContacts(
        house=shades.edge_rule_contacts(exact, HOUSE),
        stage=shades.centre_rule_contacts(frame, STAGE),
        index=_id_index(witness),
    )


def _kept_contacts_from(contacts: _WitnessContacts, g: Geometry) -> Kept:
    """Rows keeping every house and stage contact in `contacts` from getting worse."""
    rows, unstated = Rows(), []
    for i, found in enumerate(contacts.house):
        for contact in found:
            if contact.other in WALL_FACES:
                if not g.axis[i]:
                    unstated.append(f"house {i + 1} {contact.other}: not axis-aligned")
                    continue
                axis, high = WALL_FACES[contact.other]
                _wall_row(rows, g, i, axis=axis, high=high)
                continue
            j = contacts.index[contact.other]
            if j < i:
                continue
            if g.key[i] != g.key[j]:
                unstated.append(f"house {i + 1} {j + 1}: two rotation classes")
                continue
            _flush_rows(rows, g, i, j)
    for i, found in enumerate(contacts.stage):
        for contact in found:
            if contact.other in WALL_FACES:
                axis, high = WALL_FACES[contact.other]
                start = (g.x0, g.y0)[axis][i]
                offset = (g.side - 0.5 - start) if high else (start - 0.5)
                bound = max(abs(offset), STAGE_MARGIN)
                centre = g.side - 0.5 if high else 0.5
                rows.add(
                    {2 * i + axis: 1.0}, centre - bound, centre + bound, f"stage {i + 1} wall"
                )
                continue
            j = contacts.index[contact.other]
            if j < i:
                continue
            _stage_rows(rows, g, i, j)
    return Kept(rows, unstated)


def kept_contacts(witness: Mapping[str, Any], g: Geometry) -> Kept:
    """Rows keeping every house and stage contact of the witness from getting worse."""
    return _kept_contacts_from(_extract_witness_contacts(witness), g)


def _wall_row(rows: Rows, g: Geometry, i: int, *, axis: int, high: bool) -> None:
    """Keep an axis square's house wall residual from growing."""
    start = (g.x0, g.y0)[axis][i]
    extent = _support(g.rotation[i], (1.0, 0.0) if axis == 0 else (0.0, 1.0))
    if high:
        bound = max(g.side - extent - start, EPSILON)
        rows.add({2 * i + axis: 1.0}, g.side - extent - bound, math.inf, f"house {i + 1} wall")
    else:
        bound = max(start - extent, EPSILON)
        rows.add({2 * i + axis: 1.0}, -math.inf, extent + bound, f"house {i + 1} wall")


def _flush_rows(rows: Rows, g: Geometry, i: int, j: int) -> None:
    """Keep a same-class pair's offsets across and along its shared face from growing."""
    dx, dy = g.x0[j] - g.x0[i], g.y0[j] - g.y0[i]
    first, second = _class_axes(g.rotation[i])
    along, across = (
        (first, second)
        if abs(first[0] * dx + first[1] * dy) >= abs(second[0] * dx + second[1] * dy)
        else (second, first)
    )
    distance = along[0] * dx + along[1] * dy
    if distance < 0:
        along = (-along[0], -along[1])
        distance = -distance
    offset = across[0] * dx + across[1] * dy
    gap = max(abs(distance - 1), EPSILON)
    shift = max(abs(offset), EPSILON)
    label = f"house {i + 1} {j + 1}"
    rows.add(_pair_form(i, j, along), 1 - gap, 1 + gap, label)
    rows.add(_pair_form(i, j, across), -shift, shift, label)


def _stage_rows(rows: Rows, g: Geometry, i: int, j: int) -> None:
    """Keep a stage contact within the stage's gap, in square `i`'s frame."""
    dx, dy = g.x0[j] - g.x0[i], g.y0[j] - g.y0[i]
    u, v = _class_axes(g.rotation[i])
    along, across = u[0] * dx + u[1] * dy, v[0] * dx + v[1] * dy
    if abs(abs(across) - 1) < abs(abs(along) - 1):
        u, v, along, across = v, u, across, along
    sign = 1.0 if along >= 0 else -1.0
    reach = max(abs(abs(along) - 1), STAGE_MARGIN)
    shift = max(abs(across), STAGE_MARGIN)
    label = f"stage {i + 1} {j + 1}"
    rows.add(_pair_form(i, j, (sign * u[0], sign * u[1])), 1 - reach, 1 + reach, label)
    rows.add(_pair_form(i, j, v), -shift, shift, label)


# --------------------------------------------------------------------------- placement


@dataclass
class Placement:
    status: str
    x: np.ndarray | None
    y: np.ndarray | None
    chosen: list[Candidate]
    objective: float | None
    bound: float | None
    seconds: float
    detail: dict[str, Any] = field(default_factory=dict)


def _l1_rows(rows: Rows, g: Geometry, *, move_bound: float = MOVE_BOUND) -> None:
    """`u_k >= |v_k - v0_k|` for each coordinate, auxiliaries after the coordinates."""
    n = len(g.rotation)
    for k in range(2 * n):
        start = g.x0[k // 2] if k % 2 == 0 else g.y0[k // 2]
        aux = 2 * n + k
        rows.add({aux: 1.0, k: -1.0}, -start, math.inf, "move")
        rows.add({aux: 1.0, k: 1.0}, start, math.inf, "move")
    for i in range(n):
        rows.add({2 * n + 2 * i: 1.0, 2 * n + 2 * i + 1: 1.0}, 0.0, move_bound, "move bound")


def _phase1_system(rows: Rows, columns: int) -> tuple[csr_array, np.ndarray, np.ndarray, bool]:
    """One-variable Phase-1 elastic system `lo - s <= a . v <= hi + s`, always feasible and
    dual-bounded so HiGHS dual simplex never enters an unbounded-ray cycling stall."""
    slack_col = columns
    data: list[float] = []
    row_idx: list[int] = []
    col_idx: list[int] = []
    lo_out: list[float] = []
    hi_out: list[float] = []
    has_small = False
    out_row = 0
    for coefficients, lo_v, hi_v in zip(rows.entries, rows.lo, rows.hi, strict=True):
        nonzero = [(col, val) for col, val in coefficients.items() if val != 0.0]
        if not has_small and any(abs(val) <= SMALL_MATRIX_THRESHOLD for _col, val in nonzero):
            has_small = True
        if math.isfinite(lo_v):
            for col, val in nonzero:
                row_idx.append(out_row)
                col_idx.append(col)
                data.append(val)
            row_idx.append(out_row)
            col_idx.append(slack_col)
            data.append(1.0)
            lo_out.append(lo_v)
            hi_out.append(math.inf)
            out_row += 1
        if math.isfinite(hi_v):
            for col, val in nonzero:
                row_idx.append(out_row)
                col_idx.append(col)
                data.append(val)
            row_idx.append(out_row)
            col_idx.append(slack_col)
            data.append(-1.0)
            lo_out.append(-math.inf)
            hi_out.append(hi_v)
            out_row += 1
    matrix = csr_array((data, (row_idx, col_idx)), shape=(out_row, columns + 1))
    return matrix, np.array(lo_out), np.array(hi_out), has_small


def feasible(
    g: Geometry,
    kept: Rows,
    trust: float,
    *,
    time_limit: float | None = FEASIBLE_LP_TIME_LIMIT,
    separation: Rows | None = None,
) -> bool:
    """Whether any placement exists with these rotations: a bounded Phase-1 LP (`min s`).

    It holds the rows `place` holds, the move bound included (`_l1_rows`, with their
    auxiliary columns), so a straightening it accepts never leaves the placement
    infeasible (review B of #530, B5). Using a single bounded slack variable `s >= 0`
    keeps the LP always primal-feasible and dual-bounded, preventing HiGHS dual simplex
    from cycling unbounded on large infeasible models (`n = 901, 902, 975`), and
    `small_matrix_value = 1e-12` is passed whenever sub-`1e-9` rotation entries appear.
    """
    n = len(g.rotation)
    if n == 0:
        return True
    rows = Rows()
    _extend(rows, separation if separation is not None else separation_rows(g, trust))
    _extend(rows, kept)
    _l1_rows(rows, g, move_bound=move_bound_for(trust))
    lo, hi = coordinate_bounds(g, trust)
    matrix, row_lo, row_hi, has_small = _phase1_system(rows, 4 * n)
    objective = np.zeros(4 * n + 1)
    objective[-1] = 1.0
    bounds = (
        np.concatenate([lo, np.zeros(2 * n), np.array([0.0])]),
        np.concatenate([hi, np.full(2 * n, np.inf), np.array([PHASE1_SLACK_CAP])]),
    )
    options: dict[str, Any] = {"primal_feasibility_tolerance": LP_TOLERANCE}
    if time_limit is not None:
        options["time_limit"] = time_limit
    if has_small:
        options["small_matrix_value"] = SMALL_MATRIX_VALUE
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Unrecognized options detected")
        result = milp(
            objective,
            constraints=(matrix, row_lo, row_hi),
            integrality=np.zeros(4 * n + 1),
            bounds=bounds,
            options=options,
        )
    return bool(
        result.status == 0 and result.fun is not None and float(result.fun) <= LP_TOLERANCE
    )


def _extend(rows: Rows, other: Rows) -> None:
    rows.entries.extend(other.entries)
    rows.lo.extend(other.lo)
    rows.hi.extend(other.hi)
    rows.labels.extend(other.labels)


def _two_sided(rows: Rows, columns: int) -> dict[str, Any]:
    """`linprog`'s one-sided `A_ub`/`A_eq` form of two-sided rows."""
    matrix = rows.matrix(columns).tocsr()
    upper_rows: list[int] = []
    upper_rhs: list[float] = []
    signs: list[float] = []
    eq_rows: list[int] = []
    eq_rhs: list[float] = []
    for k, (lo, hi) in enumerate(zip(rows.lo, rows.hi, strict=True)):
        if lo == hi:
            eq_rows.append(k)
            eq_rhs.append(lo)
            continue
        if math.isfinite(hi):
            upper_rows.append(k)
            upper_rhs.append(hi)
            signs.append(1.0)
        if math.isfinite(lo):
            upper_rows.append(k)
            upper_rhs.append(-lo)
            signs.append(-1.0)
    arguments: dict[str, Any] = {}
    if upper_rows:
        upper = matrix[upper_rows, :]
        arguments["A_ub"] = csr_array(upper.multiply(np.array(signs)[:, None]))
        arguments["b_ub"] = np.array(upper_rhs)
    if eq_rows:
        arguments["A_eq"] = matrix[eq_rows, :]
        arguments["b_eq"] = np.array(eq_rhs)
    return arguments


def _milp(
    objective: np.ndarray,
    rows: Rows,
    columns: int,
    *,
    bounds: tuple[np.ndarray, np.ndarray],
    integrality: np.ndarray,
    settings: Settings,
) -> Any:
    """HiGHS through `milp`, retried over `HIGHS_RETRIES` within a shared wall-clock budget.

    HiGHS checks its own MIP solution at the end and reports a solve error, with no point,
    when a row is off by more than its feasibility tolerance: a binary `1e-6` short of one
    times a big-M is such a row. Which tolerance and presolve setting avoids it depends on
    the model (n = 154 needed `1e-9`; n = 302 and 303 with wider kept rows needed the
    defaults), and the point is only a proposal that `replace_flush` re-solves, so each
    setting is tried in turn until a feasible incumbent (`result.x is not None`) is found
    or the shared retry budget (`settings.retry_budget or settings.time_limit`) expires.
    `milp` passes options it does not know to HiGHS verbatim, with a warning this silences.
    """
    matrix = rows.matrix(columns)
    row_lo = np.array(rows.lo)
    row_hi = np.array(rows.hi)
    needs_small = _matrix_has_small_entries(matrix)
    total_budget = (
        settings.retry_budget if settings.retry_budget is not None else settings.time_limit
    )
    deadline = time.perf_counter() + total_budget
    result: Any = None
    for index, (tolerance, presolve) in enumerate(HIGHS_RETRIES):
        remaining = deadline - time.perf_counter()
        if index > 0 and remaining <= 0.25:
            break
        per_call_limit = min(settings.time_limit, max(0.25, remaining))
        options: dict[str, Any] = {
            "time_limit": per_call_limit,
            "mip_rel_gap": settings.mip_rel_gap,
            "presolve": presolve,
        }
        if tolerance is not None:
            options["mip_feasibility_tolerance"] = tolerance
            options["primal_feasibility_tolerance"] = tolerance
        if needs_small:
            options["small_matrix_value"] = SMALL_MATRIX_VALUE
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", message="Unrecognized options detected")
            result = milp(
                objective,
                # `milp` takes `(A, lb, ub)` and `(lb, ub)` for its constraints and bounds.
                constraints=(matrix, row_lo, row_hi),
                integrality=integrality,
                bounds=bounds,
                options=options,
            )
        if result.x is not None:
            break
    return result


@dataclass(frozen=True)
class _DisjunctivePair:
    """A near-corner pair separated along either of two roughly orthogonal face normals."""

    i: int
    j: int
    first_normal: Vector
    first_reach: float
    second_normal: Vector
    second_reach: float


@dataclass(frozen=True)
class _StageChoice:
    """One witness stage-only contact kept conditionally by binary variable `w_s`."""

    key: tuple[Any, ...]
    squares: tuple[int, ...]
    lp_rows: tuple[tuple[dict[int, float], float, float, str], ...]
    milp_rows: tuple[tuple[dict[int, float], float, float, str], ...]


def _candidate_key(candidate: Candidate) -> tuple[Any, ...]:
    if candidate.kind == "pair":
        return ("pair", min(candidate.i, candidate.j), max(candidate.i, candidate.j))
    return ("wall", candidate.i, candidate.j, candidate.high)


def _separation_model(
    g: Geometry,
    trust: float,
    *,
    disjunctive: bool,
    house_degrees: Sequence[int] | None = None,
) -> tuple[Rows, list[_DisjunctivePair]]:
    """Pair separation rows, using two-axis disjunction on open near-corner pairs when asked."""
    if not disjunctive:
        return separation_rows(g, trust), []
    fixed = Rows()
    pairs: list[_DisjunctivePair] = []
    for i, j in near_pairs(g, math.sqrt(2) + 2 * math.sqrt(2) * trust + 0.05):
        dx, dy = g.x0[j] - g.x0[i], g.y0[j] - g.y0[i]
        normals: list[tuple[float, Vector, float]] = []
        for own in (i, j):
            c, s = g.rotation[own]
            for fx, fy in ((c, s), (-s, c)):
                sign = -1.0 if fx * dx + fy * dy < 0 else 1.0
                normal = (sign * fx, sign * fy)
                reach = _support(g.rotation[i], normal) + _support(g.rotation[j], normal)
                gap = normal[0] * dx + normal[1] * dy - reach
                normals.append((gap, normal, reach))
        normals.sort(key=lambda item: -item[0])
        gap1, n1, r1 = normals[0]
        allow = house_degrees is None or house_degrees[i] < 4 or house_degrees[j] < 4
        second: tuple[float, Vector, float] | None = None
        if allow and gap1 < CORNER_GAP:
            for gap2, n2, r2 in normals[1:]:
                if abs(n1[0] * n2[0] + n1[1] * n2[1]) < 0.7:
                    second = (gap2, n2, r2)
                    break
        if second is not None and second[0] >= -CORNER_GAP:
            pairs.append(_DisjunctivePair(i, j, n1, r1, second[1], second[2]))
        else:
            fixed.add(_pair_form(i, j, n1), r1, math.inf, f"apart {i + 1} {j + 1}")
    return fixed, pairs


def _stage_choice(
    g: Geometry, item: tuple[Any, ...], column: int, move_bound: float
) -> _StageChoice:
    """Build conditional big-M rows (MILP) and LP box rows for one stage-only contact."""
    if item[0] == "wall":
        _, i, axis, high = item
        start = float((g.x0, g.y0)[axis][i])
        offset = (g.side - 0.5 - start) if high else (start - 0.5)
        bound = max(abs(offset), STAGE_MARGIN)
        lp_bound = max(abs(offset), STAGE_LP_MARGIN)
        centre = g.side - 0.5 if high else 0.5
        margin = abs(start - centre) + move_bound + 0.01
        label = f"stage {i + 1} wall"
        return _StageChoice(
            key=item,
            squares=(i,),
            lp_rows=(({2 * i + axis: 1.0}, centre - lp_bound, centre + lp_bound, label),),
            milp_rows=(
                (
                    {2 * i + axis: 1.0, column: margin},
                    -math.inf,
                    centre + bound + margin,
                    label,
                ),
                (
                    {2 * i + axis: 1.0, column: -margin},
                    centre - bound - margin,
                    math.inf,
                    label,
                ),
            ),
        )
    _, i, j = item
    dx, dy = float(g.x0[j] - g.x0[i]), float(g.y0[j] - g.y0[i])
    u, v_vec = _class_axes(g.rotation[i])
    along, across = u[0] * dx + u[1] * dy, v_vec[0] * dx + v_vec[1] * dy
    if abs(abs(across) - 1) < abs(abs(along) - 1):
        u, v_vec, along, across = v_vec, u, across, along
    sign = 1.0 if along >= 0 else -1.0
    reach_s = max(abs(abs(along) - 1), STAGE_MARGIN)
    shift_s = max(abs(across), STAGE_MARGIN)
    lp_reach = max(abs(abs(along) - 1), STAGE_LP_MARGIN)
    lp_shift = max(abs(across), STAGE_LP_MARGIN)
    pf_u = _pair_form(i, j, (sign * u[0], sign * u[1]))
    pf_v = _pair_form(i, j, v_vec)
    m_u = abs(abs(along) - 1) + 2 * move_bound + 0.01
    m_v = abs(across) + 2 * move_bound + 0.01
    label = f"stage {i + 1} {j + 1}"
    return _StageChoice(
        key=item,
        squares=(i, j),
        lp_rows=(
            (pf_u, 1 - lp_reach, 1 + lp_reach, label),
            (pf_v, -lp_shift, lp_shift, label),
        ),
        milp_rows=(
            ({**pf_u, column: m_u}, -math.inf, 1 + reach_s + m_u, label),
            ({**pf_u, column: -m_u}, 1 - reach_s - m_u, math.inf, label),
            ({**pf_v, column: m_v}, -math.inf, shift_s + m_v, label),
            ({**pf_v, column: -m_v}, -shift_s - m_v, math.inf, label),
        ),
    )


def _per_square_contacts(
    source: Mapping[str, Any],
    g: Geometry,
    found: Sequence[Candidate],
    stage_offset: int,
    move_bound: float,
    *,
    reference: Mapping[str, Any] | None = None,
) -> tuple[list[_StageChoice], Rows, list[int]]:
    """Encode Policy Row 7 per-square contact non-regression without hard-locking every pair.

    House contacts reuse the coincidence binaries `z_k` so a square may trade one flush
    contact for another as long as its house contact count does not fall. Stage-only
    contacts (existing `0.01` stage contacts not covered by a house coincidence) receive
    conditional binaries `w_s`, so an accidental near-miss may relax whenever every square
    keeps its stage contact count through kept or newly closed contacts. When `reference`
    is supplied (the layer's current view when starting from the witness, or the witness
    when `--from-current` is set), each square's floor is the maximum over both so neither
    reference loses per-square contacts under Policy Row 7.
    """
    n = len(g.rotation)
    exact, frame, _degrees = shades.packings_from_witness(dict(source))
    index = _id_index(source)
    house = shades.edge_rule_contacts(exact, HOUSE)
    stage = shades.centre_rule_contacts(frame, STAGE)
    house_degrees = [len(found_i) for found_i in house]
    cand_by_key: dict[tuple[Any, ...], list[int]] = {}
    for k, candidate in enumerate(found):
        cand_by_key.setdefault(_candidate_key(candidate), []).append(k)

    house_keys: set[tuple[Any, ...]] = set()
    h_req = [0] * n
    for i, found_i in enumerate(house):
        statable = 0
        for contact in found_i:
            if contact.other in WALL_FACES:
                axis, high = WALL_FACES[contact.other]
                key: tuple[Any, ...] = ("wall", i, axis, high)
                if g.axis[i] and key in cand_by_key:
                    house_keys.add(key)
                    statable += 1
            else:
                j = index[contact.other]
                key = ("pair", min(i, j), max(i, j))
                if g.key[i] == g.key[j] and key in cand_by_key:
                    house_keys.add(key)
                    statable += 1
        h_req[i] = min(4, statable)

    stage_only_keys: dict[tuple[Any, ...], None] = {}
    s_req = [0] * n
    for i, found_i in enumerate(stage):
        representable = 0
        for contact in found_i:
            if contact.other in WALL_FACES:
                axis, high = WALL_FACES[contact.other]
                key = ("wall", i, axis, high)
            else:
                j = index[contact.other]
                key = ("pair", min(i, j), max(i, j))
            if key not in house_keys:
                stage_only_keys[key] = None
            representable += 1
        s_req[i] = min(4, representable)

    if reference is not None and len(reference.get("squares", ())) == n:
        ref_exact, ref_frame, _ref_deg = shades.packings_from_witness(dict(reference))
        ref_house = shades.edge_rule_contacts(ref_exact, HOUSE)
        ref_stage = shades.centre_rule_contacts(ref_frame, STAGE)
        ref_ids = [str(row["id"]) for row in reference["squares"]]
        for ref_i, sq_id in enumerate(ref_ids):
            src_i = index.get(sq_id)
            if src_i is None:
                continue
            h_req[src_i] = max(h_req[src_i], min(4, len(ref_house[ref_i])))
            s_req[src_i] = max(s_req[src_i], min(4, len(ref_stage[ref_i])))
            house_degrees[src_i] = max(house_degrees[src_i], len(ref_house[ref_i]))

    choices = [
        _stage_choice(g, key, stage_offset + idx, move_bound)
        for idx, key in enumerate(stage_only_keys)
    ]
    stage_key_to_col = {choice.key: stage_offset + idx for idx, choice in enumerate(choices)}

    rows = Rows()
    for idx, choice in enumerate(choices):
        col = stage_offset + idx
        for coeffs, lo_v, hi_v, label in choice.milp_rows:
            rows.add(coeffs, lo_v, hi_v, label)
        for k in cand_by_key.get(choice.key, ()):
            rows.add({4 * n + k: 1.0, col: -1.0}, -math.inf, 0.0, "coincide-implies-stage")

    inc_z: list[list[int]] = [[] for _ in range(n)]
    for k, candidate in enumerate(found):
        inc_z[candidate.i].append(k)
        if candidate.kind == "pair":
            inc_z[candidate.j].append(k)
    inc_w: list[list[int]] = [[] for _ in range(n)]
    for idx, choice in enumerate(choices):
        col = stage_offset + idx
        for sq in choice.squares:
            inc_w[sq].append(col)

    for i in range(n):
        if h_req[i] > 0 and inc_z[i]:
            req = min(h_req[i], len(inc_z[i]))
            rows.add(
                {4 * n + k: 1.0 for k in inc_z[i]}, float(req), math.inf, f"house-req {i + 1}"
            )
        if s_req[i] > 0:
            coeffs: dict[int, float] = dict.fromkeys(inc_w[i], 1.0)
            for k in inc_z[i]:
                if _candidate_key(found[k]) not in stage_key_to_col:
                    coeffs[4 * n + k] = 1.0
            if coeffs:
                req = min(s_req[i], len(coeffs))
                rows.add(coeffs, float(req), math.inf, f"stage-req {i + 1}")

    return choices, rows, house_degrees


def place(
    g: Geometry,
    kept: Rows,
    settings: Settings,
    *,
    source: Mapping[str, Any] | None = None,
    reference: Mapping[str, Any] | None = None,
) -> Placement:
    """Maximize full shared sides within the trust region, then re-place exactly flush."""
    started = time.perf_counter()
    n = len(g.rotation)
    move_bound = move_bound_for(settings.trust)
    found = candidates(g, settings.trust)
    n_z = len(found)
    use_per_square = settings.contact_mode == CONTACT_MODE_PER_SQUARE and source is not None
    stage_choices: list[_StageChoice] = []
    per_square_rows = Rows()
    house_degrees: list[int] | None = None
    if use_per_square and source is not None:
        stage_choices, per_square_rows, house_degrees = _per_square_contacts(
            source, g, found, 4 * n + n_z, move_bound, reference=reference
        )
    elif settings.disjunctive_corners and source is not None:
        exact_s, _frame_s, _deg_s = shades.packings_from_witness(dict(source))
        house_degrees = [len(f) for f in shades.edge_rule_contacts(exact_s, HOUSE)]

    sep_fixed, disj_pairs = _separation_model(
        g, settings.trust, disjunctive=settings.disjunctive_corners, house_degrees=house_degrees
    )
    n_w = len(stage_choices)
    n_d = len(disj_pairs)
    columns = 4 * n + n_z + n_w + n_d
    rows = Rows()
    _extend(rows, sep_fixed)
    if use_per_square:
        _extend(rows, per_square_rows)
    else:
        _extend(rows, kept)
    _l1_rows(rows, g, move_bound=move_bound)
    for k, candidate in enumerate(found):
        z = 4 * n + k
        if candidate.kind == "pair":
            i, j = candidate.i, candidate.j
            along = _pair_form(i, j, candidate.along)
            across = _pair_form(i, j, candidate.across)
            dx, dy = g.x0[j] - g.x0[i], g.y0[j] - g.y0[i]
            # Big-M per candidate: two centres within move_bound each change a projection
            # of their difference by at most 2 * move_bound, and tight M keeps HiGHS honest.
            reach = 2 * move_bound + 0.01
            m_along = abs(candidate.along[0] * dx + candidate.along[1] * dy - 1) + reach
            m_across = abs(candidate.across[0] * dx + candidate.across[1] * dy) + reach
            rows.add({**along, z: m_along}, -math.inf, 1 + m_along, "coincide")
            rows.add({**along, z: -m_along}, 1 - m_along, math.inf, "coincide")
            rows.add({**across, z: m_across}, -math.inf, m_across, "coincide")
            rows.add({**across, z: -m_across}, -m_across, math.inf, "coincide")
        else:
            column = 2 * candidate.i + candidate.j
            start = (g.x0, g.y0)[candidate.j][candidate.i]
            if candidate.high:  # s - 1/2 - v <= M (1 - z)
                m_wall = abs(g.side - 0.5 - start) + move_bound + 0.01
                rows.add({column: -1.0, z: m_wall}, -math.inf, m_wall - g.side + 0.5, "wall")
            else:  # v - 1/2 <= M (1 - z)
                m_wall = abs(start - 0.5) + move_bound + 0.01
                rows.add({column: 1.0, z: m_wall}, -math.inf, m_wall + 0.5, "wall")
    for idx, pair in enumerate(disj_pairs):
        d = 4 * n + n_z + n_w + idx
        dx, dy = float(g.x0[pair.j] - g.x0[pair.i]), float(g.y0[pair.j] - g.y0[pair.i])
        m1 = (
            max(0.0, pair.first_reach - (pair.first_normal[0] * dx + pair.first_normal[1] * dy))
            + 2 * move_bound
            + 0.05
        )
        m2 = (
            max(
                0.0,
                pair.second_reach - (pair.second_normal[0] * dx + pair.second_normal[1] * dy),
            )
            + 2 * move_bound
            + 0.05
        )
        rows.add(
            {**_pair_form(pair.i, pair.j, pair.first_normal), d: m1},
            pair.first_reach,
            math.inf,
            f"disj1 {pair.i + 1} {pair.j + 1}",
        )
        rows.add(
            {**_pair_form(pair.i, pair.j, pair.second_normal), d: -m2},
            pair.second_reach - m2,
            math.inf,
            f"disj2 {pair.i + 1} {pair.j + 1}",
        )
    lo, hi = coordinate_bounds(g, settings.trust)
    weight = 0.5 / (2 * n * settings.trust)
    objective = np.concatenate(
        [
            np.zeros(2 * n),
            np.full(2 * n, weight),
            np.array([-2.0 if c.kind == "pair" else -1.0 for c in found]),
            np.zeros(n_w + n_d),
        ]
    )
    _phase("coincidence-milp")
    result = _milp(
        objective,
        rows,
        columns,
        bounds=(
            np.concatenate([lo, np.zeros(2 * n), np.zeros(n_z + n_w + n_d)]),
            np.concatenate([hi, np.full(2 * n, np.inf), np.ones(n_z + n_w + n_d)]),
        ),
        integrality=np.concatenate([np.zeros(4 * n), np.ones(n_z + n_w + n_d)]),
        settings=settings,
    )
    milp_seconds = time.perf_counter() - started
    detail: dict[str, Any] = {
        "candidates": n_z,
        "rows": len(rows.entries),
        "milp_status": int(result.status),
        "milp_message": str(result.message),
        "milp_seconds": round(milp_seconds, 2),
    }
    if n_w:
        detail["stage_binaries"] = n_w
    if n_d:
        detail["disjunctive_pairs"] = n_d
    if result.x is None:
        # If the MILP hit its time limit or errored without an incumbent (not proven
        # infeasible), fall back to an LP-only placement preserving already-flush pairs
        # when using standard pair constraints.
        if int(result.status) != 2 and not use_per_square and not disj_pairs:
            already_flush = _already_flush_candidates(g, found)
            fallback = replace_flush(g, kept, already_flush, settings, separation=sep_fixed)
            if fallback.status == "placed":
                detail["milp_fallback"] = "lp-only"
                detail["sides_switched_on"] = sum(
                    2 if c.kind == "pair" else 1 for c in fallback.chosen
                )
                detail.update(fallback.detail)
                fallback.seconds = time.perf_counter() - started
                fallback.detail = detail
                return fallback
        return Placement("milp-failed", None, None, [], None, None, milp_seconds, detail)
    chosen = [c for c, z in zip(found, result.x[4 * n : 4 * n + n_z], strict=True) if z > 0.5]
    bound = getattr(result, "mip_dual_bound", None)
    detail["sides_switched_on"] = sum(2 if c.kind == "pair" else 1 for c in chosen)
    progress = _TIMED_RUN.get()
    if progress is not None and progress.attempts:
        progress.attempts[-1]["placement"] = {
            "status": "milp-complete",
            "objective": float(result.fun),
            "dual_bound": bound,
            "coincidences": len(chosen),
            **detail,
        }
    lp_separation: Rows | None = None
    if disj_pairs:
        lp_separation = Rows()
        _extend(lp_separation, sep_fixed)
        for idx, pair in enumerate(disj_pairs):
            use_second = result.x[4 * n + n_z + n_w + idx] > 0.5
            normal = pair.second_normal if use_second else pair.first_normal
            reach = pair.second_reach if use_second else pair.first_reach
            lp_separation.add(
                _pair_form(pair.i, pair.j, normal),
                reach,
                math.inf,
                f"apart {pair.i + 1} {pair.j + 1}",
            )
    lp_kept = kept
    if use_per_square:
        lp_kept = Rows()
        for idx, choice in enumerate(stage_choices):
            if result.x[4 * n + n_z + idx] > 0.5:
                for coeffs, lo_v, hi_v, label in choice.lp_rows:
                    lp_kept.add(coeffs, lo_v, hi_v, label)
    _phase("re-placement-lp")
    replaced = replace_flush(g, lp_kept, chosen, settings, separation=lp_separation)
    detail.update(replaced.detail)
    replaced.objective = float(result.fun)
    replaced.bound = None if bound is None else float(bound)
    replaced.seconds = time.perf_counter() - started
    replaced.detail = detail
    return replaced


def _already_flush_candidates(g: Geometry, found: Sequence[Candidate]) -> list[Candidate]:
    """Candidates already flush at `g`'s start pose within `EPSILON`, for LP-only fallback."""
    flush: list[Candidate] = []
    for candidate in found:
        if candidate.kind == "pair":
            dx = float(g.x0[candidate.j] - g.x0[candidate.i])
            dy = float(g.y0[candidate.j] - g.y0[candidate.i])
            along = candidate.along[0] * dx + candidate.along[1] * dy
            across = candidate.across[0] * dx + candidate.across[1] * dy
            if abs(along - 1.0) <= EPSILON and abs(across) <= EPSILON:
                flush.append(candidate)
        else:
            start = float((g.x0, g.y0)[candidate.j][candidate.i])
            target = g.side - 0.5 if candidate.high else 0.5
            if abs(start - target) <= EPSILON:
                flush.append(candidate)
    return flush


def _flush(g: Geometry, candidate: Candidate) -> list[tuple[dict[int, float], float]]:
    """A coincidence as equality rows `a . v = t`."""
    if candidate.kind == "pair":
        i, j = candidate.i, candidate.j
        return [
            (_pair_form(i, j, candidate.along), 1.0),
            (_pair_form(i, j, candidate.across), 0.0),
        ]
    target = g.side - 0.5 if candidate.high else 0.5
    return [({2 * candidate.i + candidate.j: 1.0}, target)]


def _separation_with_margin(base: Rows, chosen: Sequence[Candidate], margin: float) -> Rows:
    """Copy `base`, widening non-flush pair lower bounds by `margin`."""
    if margin <= 0.0:
        return base
    flush_pairs = {(min(c.i, c.j), max(c.i, c.j)) for c in chosen if c.kind == "pair"}
    widened = Rows()
    for coeffs, lo_v, hi_v, label in zip(
        base.entries, base.lo, base.hi, base.labels, strict=True
    ):
        squares = sorted({col // 2 for col in coeffs})
        if (
            len(squares) == 2
            and (squares[0], squares[1]) not in flush_pairs
            and math.isfinite(lo_v)
        ):
            widened.add(coeffs, lo_v + margin, hi_v, label)
        else:
            widened.add(coeffs, lo_v, hi_v, label)
    return widened


def _flush_lp(
    g: Geometry,
    kept: Rows,
    chosen: Sequence[Candidate],
    settings: Settings,
    *,
    elastic: bool,
    separation: Rows | None = None,
    separation_margin: float = 0.0,
) -> Any:
    """The L1-nearest placement with `chosen` flush: exactly, or, `elastic`, with a priced
    slack on each equality so that an inconsistent set still solves and shows which."""
    n = len(g.rotation)
    rows = Rows()
    base_sep = separation if separation is not None else separation_rows(g, settings.trust)
    _extend(rows, _separation_with_margin(base_sep, chosen, separation_margin))
    _extend(rows, kept)
    _l1_rows(rows, g, move_bound=move_bound_for(settings.trust))
    equalities = [row for candidate in chosen for row in _flush(g, candidate)]
    columns = 4 * n + (2 * len(equalities) if elastic else 0)
    for k, (coefficients, target) in enumerate(equalities):
        if elastic:  # a . v + s+ - s- = t
            plus, minus = 4 * n + 2 * k, 4 * n + 2 * k + 1
            rows.add({**coefficients, plus: 1.0, minus: -1.0}, target, target, "flush")
        else:
            rows.add(coefficients, target, target, "flush")
    lo, hi = coordinate_bounds(g, settings.trust)
    objective = np.concatenate(
        [np.zeros(2 * n), np.ones(2 * n), np.full(columns - 4 * n, ELASTIC_PRICE)]
    )
    lower = np.concatenate([lo, np.zeros(columns - 2 * n)])
    upper = np.concatenate([hi, np.full(columns - 2 * n, np.inf)])
    two_sided = _two_sided(rows, columns)
    options: dict[str, Any] = {
        "primal_feasibility_tolerance": LP_TOLERANCE,
        "dual_feasibility_tolerance": LP_TOLERANCE,
        "time_limit": settings.time_limit,
    }
    if any(
        _matrix_has_small_entries(two_sided[key])
        for key in ("A_ub", "A_eq")
        if key in two_sided
    ):
        options["small_matrix_value"] = SMALL_MATRIX_VALUE
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Unrecognized options detected")
        return linprog(
            objective,
            bounds=list(zip(lower, upper, strict=True)),
            method="highs",
            options=options,
            **two_sided,
        )


def replace_flush(
    g: Geometry,
    kept: Rows,
    chosen: Sequence[Candidate],
    settings: Settings,
    *,
    separation: Rows | None = None,
    separation_margin: float = 0.0,
) -> Placement:
    """The LP with the chosen coincidences as equalities, nearest the witness in L1.

    The MILP meets its rows only to HiGHS's MIP tolerance, about `1e-6`, so a chosen set
    can be inconsistent by less than that (a row of squares a hair too wide for its two
    walls). Then an elastic LP prices a slack on every equality, the coincidences it
    cannot meet within `1e-9` are dropped, and the exact LP runs again on the rest.
    """
    started = time.perf_counter()
    n = len(g.rotation)
    kept_set = list(chosen)
    result = _flush_lp(
        g,
        kept,
        kept_set,
        settings,
        elastic=False,
        separation=separation,
        separation_margin=separation_margin,
    )
    detail: dict[str, Any] = {"lp_status": int(result.status), "dropped": 0}
    if result.status != 0:
        relaxed = _flush_lp(
            g,
            kept,
            kept_set,
            settings,
            elastic=True,
            separation=separation,
            separation_margin=separation_margin,
        )
        if relaxed.status == 0:
            slacks = np.asarray(relaxed.x)[4 * n :]
            position, survivors = 0, []
            for candidate in kept_set:
                width = 2 * len(_flush(g, candidate))
                if float(np.max(slacks[position : position + width])) <= DROP_SLACK:
                    survivors.append(candidate)
                position += width
            detail["dropped"] = len(kept_set) - len(survivors)
            kept_set = survivors
            result = _flush_lp(
                g,
                kept,
                kept_set,
                settings,
                elastic=False,
                separation=separation,
                separation_margin=separation_margin,
            )
            detail["lp_status"] = int(result.status)
    seconds = time.perf_counter() - started
    detail["lp_seconds"] = round(seconds, 2)
    if result.status != 0 or result.x is None:
        return Placement("lp-failed", None, None, kept_set, None, None, seconds, detail)
    values = np.asarray(result.x)
    return Placement(
        "placed",
        values[0 : 2 * n : 2],
        values[1 : 2 * n : 2],
        kept_set,
        None,
        None,
        seconds,
        detail,
    )


def choose_snaps(
    witness: Mapping[str, Any], frame: same.Frame, settings: Settings, *, freeze: bool
) -> tuple[list[int], list[int], list[float]]:
    """The near-axis squares that can be straightened, those that cannot, and the tilts."""
    tilts = [tilt_degrees(rotation) for rotation in frame.rotations]
    near = sorted(
        (
            index
            for index, (rotation, tilt) in enumerate(zip(frame.rotations, tilts, strict=True))
            if canonical(rotation) != same.AXIS and tilt < settings.near_axis_degrees
        ),
        key=lambda index: (tilts[index], index),
    )
    if not near:
        return [], [], tilts
    relaxed_snaps = settings.contact_mode in (CONTACT_MODE_PER_SQUARE, CONTACT_MODE_NONE)
    contacts = None if relaxed_snaps else _extract_witness_contacts(witness)
    base_g = geometry(frame, [], freeze=freeze)
    base_pairs = near_pairs(base_g, math.sqrt(2) + 2 * math.sqrt(2) * settings.trust + 0.05)

    def check_snaps(
        snap_list: Sequence[int], *, use_freeze: bool, lp_limit: float | None = None
    ) -> bool:
        trial = geometry(frame, snap_list, freeze=use_freeze)
        trial_kept = Rows() if contacts is None else _kept_contacts_from(contacts, trial).rows
        sep = _separation_rows_for_pairs(trial, base_pairs)
        return feasible(
            trial,
            trial_kept,
            settings.trust,
            time_limit=FEASIBLE_LP_TIME_LIMIT if lp_limit is None else lp_limit,
            separation=sep,
        )

    if check_snaps(near, use_freeze=freeze):
        return near, [], tilts
    if len(near) <= SNAP_BISECT_THRESHOLD:
        kept_snaps: list[int] = []
        refused: list[int] = []
        for index in near:
            if check_snaps([*kept_snaps, index], use_freeze=freeze):
                kept_snaps.append(index)
            else:
                refused.append(index)
        return kept_snaps, refused, tilts

    started = time.perf_counter()
    snap_budget = min(settings.time_limit, 12.0)
    overall_deadline = started + snap_budget
    kept_snaps = []
    refused = []

    def search_ordered(
        candidates_in: Sequence[int], *, use_freeze: bool, deadline: float
    ) -> list[int]:
        """Accept feasible chunks in tilt order, returning the subset refused."""
        rejected: list[int] = []
        to_bisect = list(candidates_in)
        tiny = [idx for idx in to_bisect if tilts[idx] < SNAP_TINY_DEGREES]
        if tiny and len(tiny) < len(to_bisect):
            rem = deadline - time.perf_counter()
            if rem > 0.1 and check_snaps(
                [*kept_snaps, *tiny],
                use_freeze=use_freeze,
                lp_limit=min(FEASIBLE_LP_TIME_LIMIT, max(0.3, rem)),
            ):
                kept_snaps.extend(tiny)
                to_bisect = [idx for idx in to_bisect if tilts[idx] >= SNAP_TINY_DEGREES]

        def bisect(chunk: Sequence[int]) -> None:
            if not chunk:
                return
            rem = deadline - time.perf_counter()
            if rem <= 0.1:
                rejected.extend(chunk)
                return
            if check_snaps(
                [*kept_snaps, *chunk],
                use_freeze=use_freeze,
                lp_limit=min(FEASIBLE_LP_TIME_LIMIT, max(0.3, rem)),
            ):
                kept_snaps.extend(chunk)
                return
            if len(chunk) == 1:
                rejected.append(chunk[0])
                return
            mid = len(chunk) // 2
            bisect(chunk[:mid])
            bisect(chunk[mid:])

        bisect(to_bisect)
        return rejected

    if freeze:
        refused = search_ordered(near, use_freeze=True, deadline=overall_deadline)
    else:
        # Monotonicity: any snap set feasible with tilted squares frozen (`freeze=True`)
        # is also feasible with tilted squares free (`freeze=False`), since freezing only
        # tightens coordinate bounds. Harvest the frozen-feasible prefix quickly first,
        # then test only the small remainder with tilted squares free.
        frozen_deadline = started + 0.6 * snap_budget
        remainder = search_ordered(near, use_freeze=True, deadline=frozen_deadline)
        refused = search_ordered(remainder, use_freeze=False, deadline=overall_deadline)
        kept_snaps.sort(key=lambda index: (tilts[index], index))
        refused.sort(key=lambda index: (tilts[index], index))
    return kept_snaps, refused, tilts


# --------------------------------------------------------------------------- the exact view


def float_poses(
    frame: same.Frame, g: Geometry, placement: Placement
) -> tuple[list[same.GeneratorPose], set[int]]:
    """The placement as the re-solve reads it, and the squares it changed.

    A square the LP moved by less than `UNMOVED`, or a frozen one, keeps its exact centre:
    the LP's noise of `1e-12` would otherwise reach the re-solve. A straightened square is
    changed whether it moved or not.
    """
    if placement.x is None or placement.y is None:
        raise GridSlackError("no placement")
    turned = set(g.snapped)
    poses: list[same.GeneratorPose] = []
    changed: set[int] = set(turned)
    for index, ((x, y), rotation) in enumerate(
        zip(frame.centers, frame.rotations, strict=True)
    ):
        fx, fy = float(placement.x[index]), float(placement.y[index])
        moved = abs(fx - g.x0[index]) > UNMOVED or abs(fy - g.y0[index]) > UNMOVED
        degrees = "0" if index in turned else repr(same.degrees_of(rotation))
        if moved and not g.frozen[index]:
            changed.add(index)
            poses.append(same.GeneratorPose(repr(fx), repr(fy), degrees))
        else:
            poses.append(
                same.GeneratorPose(
                    same.plain_decimal(x, 50), same.plain_decimal(y, 50), degrees
                )
            )
    return poses, changed


def rational_bound(n: int) -> Fraction | None:
    """The record's verified upper bound `U` where it is a rational number exactly: its
    exact form a fraction, or no exact form beside the printed decimal. A closed form's
    60-digit value is not the bound, so no view is solved at it."""
    facts = driver.case_facts(n)
    if facts["verified_upper_bound"] is None:
        return None
    if facts["exact_form"] is not None:
        try:
            Fraction(str(facts["exact_form"]).replace(" ", ""))
        except ValueError:
            return None
    return driver.upper_bound(facts)


def frame_for(witness: Mapping[str, Any], relation: str) -> same.Frame | None:
    """The exact frame at `s_W` (`same`), or the same squares at `U` (`bound`) where the
    record's verified upper bound is rational (`rational_bound`) and not `s_W`: above it,
    a box the view may still fit; below it, the best known side, which the owner asked a
    view to reach (13 October 2026). A box of a closed form's 60-digit value would be a
    side above `U`, labelled `bound`, so none is tried (review B of #530, B1)."""
    frame = same.exact_frame(witness, number_field=True)
    if relation == "same":
        return frame
    upper = rational_bound(int(witness["n"]))
    if upper is None or upper == frame.side:
        return None
    return replace(
        frame,
        side=upper,
        derivation=f"{frame.derivation}, in a box of the verified upper bound U",
    )


def attempts_for(witness: Mapping[str, Any]) -> tuple[tuple[str, bool], ...]:
    """`ATTEMPTS`, or `BOUND_FIRST` where the witness's side is above a rational `U`: a
    view at `s_W` would draw the packing above the best known side (owner, 13 October
    2026), so it is tried only after no view at the bound could be found."""
    try:
        side = same.exact_frame(witness, number_field=True).side
    except same.SameSideError:
        return ATTEMPTS
    upper = rational_bound(int(witness["n"]))
    return BOUND_FIRST if upper is not None and scalars.compare(upper, side) < 0 else ATTEMPTS


@dataclass
class Exact:
    """The re-solve of one placement: the view, or why there is none."""

    witness: dict[str, Any] | None
    report: dict[str, Any]


def _squares_of(row: same.Row) -> set[int]:
    return {column // 2 for column in row.coefficients}


def closable(
    rows: Sequence[same.Row], frame: same.Frame, changed: set[int]
) -> tuple[list[same.Row], list[same.Row]]:
    """The tight rows to close, and those left open.

    A row between squares the placement left alone is closed only if the witness's own
    centres close it or overlap across it (a signed gap of at most `EXACT_GAP`): a near
    contact of the source, `1e-12` apart along two nearly parallel faces at n = 105, is
    not a contact, and closing it pins a centre through a near-singular pair of rows,
    while a decimal witness's promotion can overlap by up to its `1e-8` tolerance, which
    only closing separates. Upstream's `reg.refine` keeps the first half of the rule
    (`1e-14` at 80 digits).
    """
    values = {
        2 * index + axis: centre[axis]
        for index, centre in enumerate(frame.centers)
        for axis in (0, 1)
    }
    kept: list[same.Row] = []
    left: list[same.Row] = []
    for row in rows:
        closes = _squares_of(row) & changed or float(row.gap(values)) <= EXACT_GAP
        (kept if closes else left).append(row)
    return kept, left


def anchor(rows: Sequence[same.Row], fixed: Mapping[int, Fraction]) -> list[same.Row]:
    """`rows` with the `fixed` columns substituted by their values: the same contacts, in
    the same order, over the remaining columns. A row left with no column is kept, so the
    elimination reads it as dependent (its gap is zero) or relaxed (its gap has a sign), and
    a negative one is reported penetrated like any other."""
    if not fixed:
        return list(rows)
    anchored: list[same.Row] = []
    for row in rows:
        moved = sum(
            (
                value * fixed[column]
                for column, value in row.coefficients.items()
                if column in fixed
            ),
            Fraction(0),
        )
        anchored.append(
            replace(
                row,
                coefficients={
                    column: value
                    for column, value in row.coefficients.items()
                    if column not in fixed
                },
                rhs=row.rhs - moved,
            )
        )
    return anchored


def settle_reopening(
    rows: Sequence[same.Row],
    left: Sequence[same.Row],
    generator: Sequence[tuple[Fraction, Fraction]],
    fixed: Mapping[int, Fraction] | None = None,
) -> tuple[same.Solution, list[same.Row], int, int]:
    """`regularize_same_side.settle` on `rows`; a row left open that the solution
    penetrates is closed after all, in its priority place, and the solve repeated.

    Columns in `fixed` are held at their values (an anchored square keeps its exact
    centre): they are substituted out of every row before the elimination and are neither
    pinned nor free in the solution."""
    fixed = dict(fixed or {})
    closing = list(rows)
    waiting = list(left)
    reopened = 0
    rounds_left = MAX_REOPEN_ROUNDS
    while True:
        solution, promoted, rounds = same.settle(
            anchor(closing, fixed), len(generator), generator, mode="relax"
        )
        if fixed:
            solution = replace(
                solution,
                values={**solution.values, **fixed},
                free_columns=[c for c in solution.free_columns if c not in fixed],
            )
        penetrated = [row for row in waiting if row.gap(solution.values) < 0]
        rounds_left -= 1
        if not penetrated or rounds_left == 0:
            return solution, promoted, rounds, reopened
        reopened += len(penetrated)
        closing = sorted([*closing, *penetrated], key=lambda row: row.priority)
        waiting = [row for row in waiting if all(row is not other for other in penetrated)]


def float_clearance(
    side: Fraction, matched: Sequence[same.Matched], centers: Sequence[same.Point]
) -> tuple[float, str]:
    """The least gap of an exact pose in binary64, over near pairs and walls, and where."""
    rotations = [(float(m.rotation[0]), float(m.rotation[1])) for m in matched]
    g = Geometry(
        side=float(side),
        x0=np.array([float(x) for x, _ in centers]),
        y0=np.array([float(y) for _, y in centers]),
        rotation=rotations,
        key=[],
        axis=[],
        frozen=[False] * len(rotations),
    )
    worst, where = math.inf, ""
    for i, j in near_pairs(g, math.sqrt(2) + 0.01):
        gap = best_normal(g, i, j)[2]
        if gap < worst:
            worst, where = gap, f"squares {i + 1} and {j + 1}"
    for i, rotation in enumerate(rotations):
        for axis, start in enumerate((g.x0[i], g.y0[i])):
            extent = _support(rotation, (1.0, 0.0) if axis == 0 else (0.0, 1.0))
            for gap in (start - extent, g.side - extent - start):
                if gap < worst:
                    worst, where = gap, f"square {i + 1} and a wall"
    return worst, where


@dataclass
class Settled:
    """One way of closing the tight set, and what the cheap checks found."""

    rows: str
    """`witness-contacts` (closable's rule), `all-tight` (the resolver's own), or
    closable's rule with unchanged squares held at their exact centres: the tilted ones
    (`anchored-tilted`) or all of them (`anchored`)."""
    solution: same.Solution
    centers: list[same.Point]
    record: dict[str, Any]
    refusal: str | None


ANCHORED = ("anchored-tilted", "anchored")
"""The fallbacks, tried after both ways of closing fail. Elimination pins an unchanged
square through any chain of tight rows, so a chain through a moved square can move it by
a few `1e-35` and leave a contact between two unchanged tilted squares as far inside
(n = 272: squares 254 and 255 at 19.7 degrees, the promotion loop's 16 rounds spent).
Holding unchanged squares at the witness's exact centres keeps the witness's own exact
contacts among them, and leaves the moved squares to close against them."""


def anchored_squares(
    rows: str, frame: same.Frame, matched: Sequence[same.Matched], changed: set[int]
) -> list[int]:
    """The squares `rows` holds at their exact centres: unchanged, with their own exact
    rotation (a class merged onto another square's rotation is not the witness's pose),
    and tilted for `anchored-tilted`."""
    if rows not in ANCHORED:
        return []
    return [
        index
        for index, m in enumerate(matched)
        if index not in changed
        and canonical(m.rotation) == canonical(frame.rotations[index])
        and (rows == "anchored" or m.source is not None)
    ]


def _magnitude_bounds(negative: scalars.Scalar) -> tuple[int, int]:
    """Exponents strictly bounding |negative| after its exact sign was checked."""
    if isinstance(negative, FieldElement):
        low, high = negative.field.enclose(negative)
    else:
        low = high = negative
    return (
        high.numerator.bit_length() - high.denominator.bit_length() - 1,
        low.numerator.bit_length() - low.denominator.bit_length() + 1,
    )


def negative_row_gaps(solution: same.Solution) -> dict[str, Any]:
    """Exact negative selected-row gaps in elimination order, with a bounded sample.

    For a rational magnitude p/q, the difference d of the two bit lengths gives
    2**(d-1) < p/q < 2**(d+1). For a field element use the rational endpoints of
    the enclosure which established its negative sign. Neither case prints large
    integers or converts a potentially tiny or huge gap to binary64.
    """
    sample: list[dict[str, Any]] = []
    total = 0
    for row in solution.relaxed:
        gap = row.gap(solution.values)
        if gap >= 0:
            continue
        total += 1
        if len(sample) >= NEGATIVE_ROW_SAMPLE_LIMIT:
            continue
        lower, upper = _magnitude_bounds(gap)
        sample.append(
            {
                "kind": row.kind,
                **row.label,
                "sign": -1,
                "abs_lower_pow2": lower,
                "abs_upper_pow2": upper,
            }
        )
    return {"total": total, "sample": sample}


def _evaluate_settled(
    rows: str,
    *,
    closing_count: int,
    left_count: int,
    held_count: int,
    solution: same.Solution,
    promoted: Sequence[same.Row],
    rounds: int,
    reopened: int,
    frame: same.Frame,
    poses: Sequence[same.GeneratorPose],
    matched: Sequence[same.Matched],
) -> Settled:
    """Run cheap exact-settlement checks (penetration, blowup, binary64 clearance)."""
    centers = [(solution.values[2 * i], solution.values[2 * i + 1]) for i in range(len(poses))]
    distances = (
        math.hypot(float(x) - float(p.x), float(y) - float(p.y))
        for (x, y), p in zip(centers, poses, strict=True)
    )
    square, displacement = max(enumerate(distances, 1), key=lambda item: item[1])
    penetrated = negative_row_gaps(solution)
    record: dict[str, Any] = {
        "rows": rows,
        "closed": closing_count + reopened,
        "left_open": left_count - reopened,
        "reopened": reopened,
        "used": len(solution.used),
        "dependent": len(solution.dependent),
        "relaxed": len(solution.relaxed),
        "promoted": len(promoted),
        "rounds": rounds,
        "free_coordinates": len(solution.free_columns),
        "anchored": held_count,
        "displacement": displacement,
        "max_displacement_square": square,
    }
    refusal = None
    if penetrated["total"]:
        record["negative_row_gaps"] = penetrated
        refusal = (
            f"penetrated: {penetrated['total']} selected separation rows violated at this side"
        )
    elif displacement > BLOWUP:
        refusal = f"ill-conditioned: a re-solved centre moved {displacement:.3g}"
    else:
        clearance, where = float_clearance(frame.side, matched, centers)
        record["float_clearance"] = clearance
        if clearance < -FLOAT_OVERLAP:
            refusal = f"overlap in binary64: {where}, {clearance:.3g}"
    record["refusal"] = refusal
    return Settled(rows, solution, centers, record, refusal)


def _settle_for_held(
    rows: str,
    *,
    base_closing: Sequence[same.Row],
    base_left: Sequence[same.Row],
    held_set: set[int],
    defer_anchored: bool,
    defer_positive_gap: bool,
    frame: same.Frame,
    poses: Sequence[same.GeneratorPose],
    matched: Sequence[same.Matched],
    generator: Sequence[tuple[Fraction, Fraction]],
) -> Settled | None:
    """Settle one held/deferral configuration; return None on `literal-too-large`."""
    if held_set:
        closing = [
            row
            for row in base_closing
            if not (row.kind == "pair" and _squares_of(row) <= held_set)
        ]
        left = [
            row
            for row in base_left
            if not (row.kind == "pair" and _squares_of(row) <= held_set)
        ]
    else:
        closing = list(base_closing)
        left = list(base_left)
    if defer_anchored and held_set:
        deferred = [
            row for row in closing if row.kind == "pair" and bool(_squares_of(row) & held_set)
        ]
        if deferred:
            closing = [
                row
                for row in closing
                if not (row.kind == "pair" and bool(_squares_of(row) & held_set))
            ]
            left = [*left, *deferred]
    if defer_positive_gap:
        gen_values: dict[int, Fraction] = {
            2 * index + axis: (
                frame.centers[index][axis] if index in held_set else generator[index][axis]
            )
            for index in range(len(generator))
            for axis in (0, 1)
        }
        incidental = [row for row in closing if float(row.gap(gen_values)) > POSITIVE_GAP_DEFER]
        if incidental:
            inc_priorities = {row.priority for row in incidental}
            closing = [row for row in closing if row.priority not in inc_priorities]
            left = [*left, *incidental]
    fixed = {
        2 * index + axis: frame.centers[index][axis] for index in held_set for axis in (0, 1)
    }
    try:
        solution, promoted, rounds, reopened = settle_reopening(closing, left, generator, fixed)
    except same.SameSideError as error:
        if error.reason != "literal-too-large":
            raise
        return None
    return _evaluate_settled(
        rows,
        closing_count=len(closing),
        left_count=len(left),
        held_count=len(held_set),
        solution=solution,
        promoted=promoted,
        rounds=rounds,
        reopened=reopened,
        frame=frame,
        poses=poses,
        matched=matched,
    )


def _conflict_anchored_squares(
    solution: same.Solution,
    orig_by_priority: Mapping[tuple[int, ...], same.Row],
    cur_held: set[int],
) -> set[int]:
    """Anchored squares directly incident on penetrated rows, else on their `used` component."""
    neg_rows = [row for row in solution.relaxed if row.gap(solution.values) < 0]
    if not neg_rows:
        return set()
    direct = {
        sq
        for row in neg_rows
        for sq in _squares_of(orig_by_priority.get(row.priority, row))
        if sq in cur_held
    }
    if direct:
        return direct
    adjacency: dict[int, list[same.Row]] = {}
    for row in solution.used:
        for col in row.coefficients:
            adjacency.setdefault(col, []).append(row)
    visited = {col for row in neg_rows for col in row.coefficients}
    queue = list(visited)
    comp_anchored: set[int] = set()
    seen_rows: set[tuple[int, ...]] = set()
    while queue:
        col = queue.pop(0)
        for row in adjacency.get(col, ()):
            if row.priority in seen_rows:
                continue
            seen_rows.add(row.priority)
            for sq in _squares_of(orig_by_priority.get(row.priority, row)):
                if sq in cur_held:
                    comp_anchored.add(sq)
            for other in row.coefficients:
                if other not in visited:
                    visited.add(other)
                    queue.append(other)
    return comp_anchored


def _repair_penetrated(
    rows: str,
    *,
    initial: Settled,
    base_closing: Sequence[same.Row],
    base_left: Sequence[same.Row],
    held_set: set[int],
    frame: same.Frame,
    poses: Sequence[same.GeneratorPose],
    matched: Sequence[same.Matched],
    generator: Sequence[tuple[Fraction, Fraction]],
) -> Settled:
    """Recover from exact penetration caused by overconstrained near-contacts.

    Tries three progressively relaxed exact re-solves, returning the first that achieves
    zero penetration and passes all cheap checks (`refusal is None`), else returning
    `initial` unchanged:
    1. `defer-anchored`: move rows touching an anchored square into `left` so axis-to-axis
       and wall contacts close first and anchored-touching rows reopen only if penetrated.
    2. `defer-positive-gap`: also move incidental near-contacts (`gap > 1e-12` at the
       generator pose) into `left`.
    3. `unanchor-conflict`: iteratively un-anchor the small set of anchored squares
       directly pinching a remaining penetrated row (up to `MAX_UNANCHOR_SQUARES`).
    """
    latest = initial
    if held_set:
        candidate = _settle_for_held(
            rows,
            base_closing=base_closing,
            base_left=base_left,
            held_set=held_set,
            defer_anchored=True,
            defer_positive_gap=False,
            frame=frame,
            poses=poses,
            matched=matched,
            generator=generator,
        )
        if candidate is not None:
            if candidate.refusal is None:
                candidate.record["repair"] = "defer-anchored"
                return candidate
            latest = candidate

    candidate = _settle_for_held(
        rows,
        base_closing=base_closing,
        base_left=base_left,
        held_set=held_set,
        defer_anchored=bool(held_set),
        defer_positive_gap=True,
        frame=frame,
        poses=poses,
        matched=matched,
        generator=generator,
    )
    if candidate is not None:
        if candidate.refusal is None:
            candidate.record["repair"] = "defer-positive-gap"
            return candidate
        cand_neg = int((candidate.record.get("negative_row_gaps") or {}).get("total", 0))
        lat_neg = int((latest.record.get("negative_row_gaps") or {}).get("total", 0))
        if cand_neg and (not lat_neg or cand_neg < lat_neg):
            latest = candidate

    if held_set and (latest.record.get("negative_row_gaps") or {}).get("total"):
        orig_by_priority = {row.priority: row for row in (*base_closing, *base_left)}
        cur_held = set(held_set)
        cur_solution = latest.solution
        for _ in range(MAX_UNANCHOR_ROUNDS):
            conflict = _conflict_anchored_squares(cur_solution, orig_by_priority, cur_held)
            if (
                not conflict
                or (len(held_set) - len(cur_held) + len(conflict)) > MAX_UNANCHOR_SQUARES
            ):
                break
            cur_held = cur_held - conflict
            repaired = _settle_for_held(
                rows,
                base_closing=base_closing,
                base_left=base_left,
                held_set=cur_held,
                defer_anchored=True,
                defer_positive_gap=False,
                frame=frame,
                poses=poses,
                matched=matched,
                generator=generator,
            )
            if repaired is None:
                break
            if repaired.refusal is None:
                repaired.record["repair"] = "unanchor-conflict"
                repaired.record["unanchored"] = len(held_set) - len(cur_held)
                return repaired
            if not (repaired.record.get("negative_row_gaps") or {}).get("total"):
                break
            cur_solution = repaired.solution
    return initial


def settle_variant(
    rows: str,
    *,
    frame: same.Frame,
    poses: Sequence[same.GeneratorPose],
    matched: Sequence[same.Matched],
    tight: Sequence[same.Row],
    watched: Sequence[same.Row],
    changed: set[int],
) -> Settled:
    """Close the tight set one way and run the checks that need no exact route.

    `watched` are the contacts within `WATCH` of the placement but not tight: closed only
    if the exact solution, which may move a pinned centre by up to `BLOWUP`, penetrates
    them.
    """
    generator = [(same.rounded_fraction(p.x), same.rounded_fraction(p.y)) for p in poses]
    if rows == "all-tight":
        base_closing, base_left = list(tight), []
    else:
        base_closing, base_left = closable(tight, frame, changed)
    base_left = [*base_left, *watched]
    held = anchored_squares(rows, frame, matched, changed)
    held_set = set(held)
    if held_set:
        closing = [
            row
            for row in base_closing
            if not (row.kind == "pair" and _squares_of(row) <= held_set)
        ]
        left = [
            row
            for row in base_left
            if not (row.kind == "pair" and _squares_of(row) <= held_set)
        ]
    else:
        closing, left = list(base_closing), list(base_left)
    fixed = {2 * index + axis: frame.centers[index][axis] for index in held for axis in (0, 1)}
    try:
        solution, promoted, rounds, reopened = settle_reopening(closing, left, generator, fixed)
    except same.SameSideError as error:
        if error.reason != "literal-too-large":
            raise
        refusal = f"literal-too-long: {error}"
        empty = same.Solution({}, [], [], [], [])
        refused_record: dict[str, Any] = {
            "rows": rows,
            "closed": len(closing),
            "left_open": len(left),
            "reopened": 0,
            "used": 0,
            "dependent": 0,
            "relaxed": 0,
            "promoted": 0,
            "rounds": 0,
            "free_coordinates": 0,
            "anchored": len(held),
            "refusal": refusal,
        }
        return Settled(rows, empty, [], refused_record, refusal)
    initial = _evaluate_settled(
        rows,
        closing_count=len(closing),
        left_count=len(left),
        held_count=len(held),
        solution=solution,
        promoted=promoted,
        rounds=rounds,
        reopened=reopened,
        frame=frame,
        poses=poses,
        matched=matched,
    )
    if initial.refusal is not None:
        return _repair_penetrated(
            rows,
            initial=initial,
            base_closing=base_closing,
            base_left=base_left,
            held_set=held_set,
            frame=frame,
            poses=poses,
            matched=matched,
            generator=generator,
        )
    return initial


def verified_variant(
    variant: Settled,
    witness: Mapping[str, Any],
    frame: same.Frame,
    matched: Sequence[same.Matched],
    view_id: str,
) -> tuple[Settled, dict[str, Any]] | None:
    """A settled variant written as a witness and decided on both exact routes, or None
    with the reason recorded on the variant, so the next way of closing is tried."""
    try:
        document = same.same_side_witness(
            witness, frame, variant.centers, matched, view_id=view_id
        )
    except ValueError as error:  # Elimination fill-in past Python's integer-text limit.
        variant.refusal = variant.record["refusal"] = f"literal-too-long: {error}"
        return None
    verdicts = same.verify_both(document, variant.centers, matched, frame.side)
    variant.record["verdicts"] = verdicts
    if not (verdicts["exact_verify"]["passed"] and verdicts["independent"]["passed"]):
        variant.refusal = variant.record["refusal"] = (
            "overlap: an exact route refuses the re-solved pose"
        )
        return None
    return variant, document


def _fraction_bits(value: Any) -> int:
    if isinstance(value, Fraction):
        return max(value.numerator.bit_length(), value.denominator.bit_length())
    return 0


def large_center_literals(frame: same.Frame) -> bool:
    """Whether any rational centre coordinate exceeds 256 bits (e.g. a previously eliminated
    view), where anchoring all unchanged squares first avoids re-eliminating huge fractions."""
    if frame.kind != "rational":
        return False
    return any(_fraction_bits(coord) > 256 for center in frame.centers for coord in center)


def high_precision_rational(frame: same.Frame) -> bool:
    """Whether a rational frame carries large exact literals (>200 bits on side, centres, or
    rotations) where unanchored elimination across unchanged tilted squares risks exponential
    fill-in."""
    if frame.kind != "rational":
        return False
    if _fraction_bits(frame.side) > HIGH_PRECISION_BITS:
        return True
    if any(
        _fraction_bits(coord) > HIGH_PRECISION_BITS
        for center in frame.centers
        for coord in center
    ):
        return True
    return any(
        _fraction_bits(coord) > HIGH_PRECISION_BITS for rot in frame.rotations for coord in rot
    )


def exact_view(
    witness: Mapping[str, Any],
    frame: same.Frame,
    poses: Sequence[same.GeneratorPose],
    changed: set[int],
    relation: str,
) -> Exact:
    """The placement re-solved exactly in `frame` and decided on both exact routes.

    These are `regularize_same_side.resolve`'s parts in its order -- `match_rotations`,
    `tight_rows`, `settle` in relax mode, `same_side_witness`, `verify_both` -- with two
    changes: which tight rows are closed, and the frame's side, which is `U` for a
    `bound` view. Two ways of closing are tried, the first that passes the cheap checks
    is verified: `closable`'s rule (the witness's own contacts among squares the
    placement left alone) and the resolver's (every row tight at the placement). A
    rational witness's contacts are exact, and so are a number-field witness's, so its rule
    comes first for both; a decimal witness's
    promotion carries near contacts of up to its `1e-8` tolerance, which only the
    resolver's closes consistently, so it comes first there. A relaxed row left
    penetrated (the side too small), a re-solved centre more than `BLOWUP` from the
    placement (nearly parallel rows) or an overlap binary64 already sees refuses a way
    before the expensive verification. When both ways fail, at a cheap check, at a
    literal past Python's integer-text limit or on an exact route, closable's rule is
    tried again with the unchanged squares held at their exact centres (`ANCHORED`):
    first the tilted ones, then all of them.
    """
    started = time.perf_counter()
    view_id = regularized_id(witness)
    report: dict[str, Any] = {
        "relation": relation,
        "side": same.literal(frame.side),
        "settled": [],
    }
    progress = _TIMED_RUN.get()
    if progress is not None and progress.attempts:
        progress.attempts[-1]["exact"] = report
    _phase("match-rotations")
    matched = same.match_rotations(frame, poses, own=True)
    _phase("tight-rows")
    tight = same.tight_rows(frame, poses, matched)
    report["tight"] = len(tight)
    keys = {row.priority for row in tight}
    _phase("watch-rows")
    watched = [
        row
        for row in same.tight_rows(frame, poses, matched, tight=WATCH)
        if row.priority not in keys
    ]
    if large_center_literals(frame):
        order: tuple[str, ...] = (
            "anchored",
            "anchored-tilted",
            "witness-contacts",
            "all-tight",
        )
    elif high_precision_rational(frame) or len(frame.rotations) >= LARGE_N_ANCHORED_THRESHOLD:
        order = (*ANCHORED, "witness-contacts", "all-tight")
    elif frame.kind in ("rational", scalars.NUMBER_FIELD):
        order = ("witness-contacts", "all-tight", *ANCHORED)
    else:
        order = ("all-tight", "witness-contacts", *ANCHORED)
    report["watched"] = len(watched)
    tried: list[Settled] = []
    found: tuple[Settled, dict[str, Any]] | None = None
    for rows in order:
        _phase("settle-variant", rows=rows)
        variant = settle_variant(
            rows,
            frame=frame,
            poses=poses,
            matched=matched,
            tight=tight,
            watched=watched,
            changed=changed,
        )
        tried.append(variant)
        report["settled"].append(variant.record)
        if variant.refusal is None:
            _phase("verify-variant", rows=rows)
            found = verified_variant(variant, witness, frame, matched, view_id)
            if found is not None:
                break
    report["seconds"] = round(time.perf_counter() - started, 2)
    if found is None:
        report["refusal"] = "; ".join(f"{v.rows}: {v.refusal}" for v in tried)
        return Exact(None, report)
    chosen, document = found
    solution = chosen.solution
    report["verdicts"] = chosen.record.pop("verdicts")
    document["claim"]["coordinate_provenance"] = "verified"
    if relation == "bound":
        document["claim"]["limitations"] = document["claim"]["limitations"].replace(
            "at the witness's side", "at the record's verified upper bound U"
        )
    document["certificate"] = {
        "side_relation": relation,
        "derived_from": witness["id"],
        "exact_frame": {"kind": frame.kind, "derivation": frame.derivation},
        "resolve": {
            "tool": "devtools.regularize_same_side's parts, in devtools.regularize_grid_slack",
            "mode": "relax",
            "rows": chosen.rows,
            "rows_used": len(solution.used),
            "rows_left_open": chosen.record["left_open"],
            "rows_relaxed": len(solution.relaxed),
            "free_coordinates": len(solution.free_columns),
            "anchored_squares": chosen.record["anchored"],
        },
        "replay": "uv run --frozen packing-witness verify <this file>",
    }
    return Exact(document, report)


def regularized_id(witness: Mapping[str, Any]) -> str:
    """The id of a witness's view, as `exact_view` writes it and admission holds it."""
    return f"{witness['id']}-regularized"


ATTEMPTS = (("same", False), ("same", True), ("bound", False), ("bound", True))
"""Frames and whether tilted squares are frozen, tried in order until one gives a view."""
BOUND_FIRST = (("bound", False), ("bound", True), ("same", False), ("same", True))
"""The order where the witness's side is above the bound (`attempts_for`)."""


def _starting_source(
    witness: Mapping[str, Any], frame: same.Frame, relation: str, settings: Settings
) -> tuple[Mapping[str, Any], same.Frame, bool]:
    """The starting pose for placement: `witness` by default, or the layer's current
    same-side view when `--from-current` is set and its exact side matches `frame.side`."""
    if not settings.from_current or relation != "same":
        return witness, frame, False
    current = driver.current_view(int(witness["n"]))
    if current is None:
        return witness, frame, False
    _path, document = current
    try:
        cur_frame = same.exact_frame(document, number_field=True)
    except same.SameSideError:
        return witness, frame, False
    if not scalars.equal(cur_frame.side, frame.side):
        return witness, frame, False
    return document, cur_frame, True


def attempt(
    witness: Mapping[str, Any],
    frame: same.Frame,
    relation: str,
    settings: Settings,
    *,
    freeze: bool,
) -> tuple[Exact | None, dict[str, Any], list[int]]:
    """One placement and its exact re-solve in one frame."""
    started = time.perf_counter()
    source, start_frame, used_current = _starting_source(witness, frame, relation, settings)
    record: dict[str, Any] = {"relation": relation, "frozen_tilted": freeze}
    if used_current:
        record["started_from_current"] = True
    progress = _TIMED_RUN.get()
    if progress is not None:
        progress.attempts.append(record)
    _phase("choose-snaps")
    snaps, unsnapped, tilts = choose_snaps(source, start_frame, settings, freeze=freeze)
    wit_tilts = [tilt_degrees(rotation) for rotation in frame.rotations]
    prior_snaps = (
        [
            index
            for index, (w_rot, s_rot) in enumerate(
                zip(frame.rotations, start_frame.rotations, strict=True)
            )
            if canonical(w_rot) != canonical(s_rot)
        ]
        if used_current
        else []
    )
    all_snaps = sorted(set(snaps) | set(prior_snaps))
    record["straightened"] = [
        {"square": index + 1, "degrees": round(wit_tilts[index], 6)} for index in all_snaps
    ]
    record["not_straightened"] = [
        {"square": index + 1, "degrees": round(tilts[index], 6)} for index in unsnapped
    ]
    _phase("placement-geometry")
    g = geometry(start_frame, snaps, freeze=freeze)
    kept = (
        Kept(Rows(), [])
        if settings.contact_mode in (CONTACT_MODE_PER_SQUARE, CONTACT_MODE_NONE)
        else kept_contacts(source, g)
    )
    record["kept_rows"] = len(kept.rows.entries)
    record["unstated_contacts"] = kept.unstated
    reference: Mapping[str, Any] | None = None
    if settings.contact_mode == CONTACT_MODE_PER_SQUARE:
        if used_current:
            reference = witness
        else:
            current = driver.current_view(int(witness["n"]))
            if current is not None:
                reference = current[1]
    _phase("placement-model")
    placement = place(
        g,
        kept.rows,
        settings,
        source=None if settings.contact_mode == CONTACT_MODE_NONE else source,
        reference=reference,
    )
    record["placement"] = {
        "status": placement.status,
        "objective": placement.objective,
        "dual_bound": placement.bound,
        "coincidences": len(placement.chosen),
        "seconds": round(placement.seconds, 2),
        **placement.detail,
    }
    if placement.status != "placed" or placement.x is None or placement.y is None:
        record["refusal"] = f"placement: {placement.status}"
        record["seconds"] = round(time.perf_counter() - started, 2)
        return None, record, all_snaps
    moves = np.hypot(np.asarray(placement.x) - g.x0, np.asarray(placement.y) - g.y0)
    record["float_moves"] = {
        "max": float(moves.max()),
        "moved_beyond_1e-6": int((moves > 1e-6).sum()),
    }
    _phase("reconstruct-pose")
    poses, changed = float_poses(start_frame, g, placement)
    record["changed_squares"] = len(changed)
    exact = exact_view(witness, start_frame, poses, changed, relation)
    if (
        exact.witness is None
        and "penetrated:" in str(exact.report.get("refusal") or "")
        and settings.contact_mode == CONTACT_MODE_PAIR
        and not settings.disjunctive_corners
    ):
        _phase("re-placement-lp-margin")
        widened = replace_flush(
            g,
            kept.rows,
            placement.chosen,
            settings,
            separation_margin=REPAIR_LP_MARGIN,
        )
        if widened.status == "placed" and widened.x is not None and widened.y is not None:
            repaired_poses, repaired_changed = float_poses(start_frame, g, widened)
            repaired_exact = exact_view(
                witness, start_frame, repaired_poses, repaired_changed, relation
            )
            if repaired_exact.witness is not None:
                record["placement"]["lp_margin_repair"] = REPAIR_LP_MARGIN
                record["placement"]["lp_margin_dropped"] = widened.detail.get("dropped", 0)
                record["changed_squares"] = len(repaired_changed)
                exact = repaired_exact
    record["exact"] = exact.report
    if exact.witness is None:
        record["refusal"] = exact.report.get("refusal")
    record["seconds"] = round(time.perf_counter() - started, 2)
    return exact, record, all_snaps


def _new_report(settings: Settings) -> dict[str, Any]:
    recorded: dict[str, Any] = {
        "near_axis_degrees": settings.near_axis_degrees,
        "trust": settings.trust,
        "time_limit": settings.time_limit,
        "stage_margin": STAGE_MARGIN,
    }
    if settings.contact_mode != CONTACT_MODE_PAIR:
        recorded["contact_mode"] = settings.contact_mode
    if settings.disjunctive_corners:
        recorded["disjunctive_corners"] = True
    if settings.from_current:
        recorded["from_current"] = True
    if settings.mip_rel_gap != 0.0:
        recorded["mip_rel_gap"] = settings.mip_rel_gap
    if settings.retry_budget is not None:
        recorded["retry_budget"] = settings.retry_budget
    if settings.escalate:
        recorded["escalate"] = True
    return {
        "generator": GENERATOR,
        "settings": recorded,
        "attempts": [],
    }


def regularize(
    witness: Mapping[str, Any], settings: Settings
) -> tuple[dict[str, Any] | None, dict[str, Any]]:
    """The view of one witness at `s_W`, else at `U`, or why there is none; and the report."""
    started = time.perf_counter()
    report = _new_report(settings)
    _phase("attempt-order")
    for relation, freeze in attempts_for(witness):
        _phase("exact-frame", relation=relation, frozen_tilted=freeze)
        try:
            frame = frame_for(witness, relation)
        except same.SameSideError as error:
            report["refusal"] = f"no-exact-frame: {error.detail}"
            break
        if frame is None:
            continue
        exact, record, snaps = attempt(witness, frame, relation, settings, freeze=freeze)
        report["attempts"].append(record)
        if exact is None or exact.witness is None:
            continue
        view = exact.witness
        certificate = view.setdefault("certificate", {})
        certificate.update(
            kind="regularized-view",
            label="regularized",
            generator=GENERATOR,
            straightened=[index + 1 for index in snaps],
            frozen_tilted=freeze,
            method=METHOD,
        )
        report["relation"] = relation
        report["straightened"] = record["straightened"]
        report.pop("refusal", None)
        report["seconds"] = round(time.perf_counter() - started, 2)
        return view, report
    report.setdefault(
        "refusal",
        "; ".join(
            f"{r['relation']}/{r['frozen_tilted']}: {r.get('refusal')}"
            for r in report["attempts"]
        ),
    )
    report["seconds"] = round(time.perf_counter() - started, 2)
    return None, report


def own_pairing(
    view: Sequence[driver.Placed], source: Sequence[driver.Placed], named: Sequence[int]
) -> dict[str, Any]:
    """The view against the witness square for square, as this generator keeps them: the
    largest move and the turned squares (0-based, as `driver.identity` lists them).

    `driver.identity` pairs by `arrangement_gap`, which takes whichever of the box's eight
    symmetries gives the least largest move. A witness that is nearly symmetric can win
    under a reflection by a hair, and then pairs tilted squares with mirror partners of
    another angle: n = 259 reported 16 unnamed turns under symmetry 5, with none under its
    own pairing and the same largest move, 0.0638. The generator moves and turns squares
    in place, so its own pairing is the one the view was made by; both are reported.
    """
    turned = [
        index
        for index, ((_x, _y, c, s), (_u, _v, a, b)) in enumerate(zip(view, source, strict=True))
        if min(abs(c * b - s * a), abs(c * a + s * b)) > driver.TURN_BOUND
    ]
    largest = max(
        math.hypot(float(x - u), float(y - v))
        for (x, y, _c, _s), (u, v, _a, _b) in zip(view, source, strict=True)
    )
    return {
        "basis": "square for square, the generator's own pairing (symmetry 0)",
        "max_move": f"{largest:.6e}",
        "turned": turned,
        "unnamed_turns": sorted(set(turned) - set(named)),
    }


def measure(
    n: int, witness: Mapping[str, Any], view: Mapping[str, Any], straightened: Sequence[int]
) -> dict[str, Any]:
    """Identity, contact histograms against the witness and the current view, and the
    house renderer's evenness of the drawing."""
    frame = driver.source_frame(witness)
    side, placements = driver.measured_geometry(view)
    reference = frame.side if frame.side is not None else Fraction(frame.side_text)
    named = [index - 1 for index in straightened]
    ident = driver.identity((side, placements), (reference, frame.placements), named, "witness")
    ident["own_pairing"] = own_pairing(placements, frame.placements, named)
    shaded = driver.contact_shades(n, witness, view, "witness")
    return {
        "identity": ident,
        "shades": shaded,
        "totals_fall": driver.totals_fall(shaded),
        "visible_change": driver.visible_change(ident, shaded),
        "drawing": regularity.regularity(view),
    }


def drawing(n: int, witness: Mapping[str, Any], view: Mapping[str, Any]) -> str:
    """The view drawn by the house renderer, stating the record's own evidence."""
    source = frame_from_witness(dict(witness))
    frame = replace(
        frame_from_witness(dict(view)),
        evidence=source.evidence,
        check=source.check,
        label=f"n={n} regularized (grid-slack prototype)",
        source_id=str(view["id"]),
        source_url=source.source_url,
    )
    return render_packing_svg(
        frame,
        spec=RenderSpec(
            overlays=frozenset(),
            title=f"Known-best packing of {n} unit squares, regularized (prototype)",
            description=(
                f"A regularized derived view of the known-best n={n} construction made by "
                "the grid-slack prototype, never the source witness. It changes no side, "
                "frontier value or evidence tier; the evidence stated is the record's."
            ),
        ),
    )


def _guard(run_dir: Path) -> Path:
    resolved = run_dir.resolve()
    for forbidden in FORBIDDEN_OUTPUT_ROOTS:
        if resolved.is_relative_to(forbidden.resolve()):
            raise GridSlackError(f"refusing to write under {forbidden}")
    return resolved


def _write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with atomic_output_file(path) as temporary:
        temporary.write_bytes(data)


def load_source(n: int) -> dict[str, Any]:
    document = load_yaml((KNOWN_BEST / f"n-{n:03d}.yaml").read_text(encoding="utf-8"))
    return document["witness"]


def source_record(n: int, data: bytes, witness: Mapping[str, Any]) -> dict[str, Any]:
    """The witness a run read, as its report names it: path, id, the digest of the bytes
    read, and its exact side `s_W` where it has a rational frame (review B of #530, B3).

    The digest is provenance only. Nothing compares it, and no verdict is bound to it
    (OR-18): an edit that leaves the packing as it was must not refuse a run. Nor can the
    id tell a re-housed witness from the one the run read, since a known-best witness's
    id is fixed per count. Whether a run still describes the witness a count holds today
    is decided by the admitting layer (#548's `admitted()`): it holds `s_W_exact` to the
    exact side of today's witness and measures identity again against it, comparing
    regenerated semantic results as OR-16 asks. The view itself is decided there too, on
    both exact routes as its file is then (`view_decided`).
    """
    try:
        side: str | None = same.literal(same.exact_frame(witness, number_field=True).side)
    except same.SameSideError:
        side = None
    return {
        "path": f"packing/witnesses/known-best/n-{n:03d}.yaml",
        "id": witness.get("id"),
        "witness_sha256": hashlib.sha256(data).hexdigest(),
        "s_W_exact": side,
    }


class _WallTimeoutError(TimeoutError):
    """The deadline for one count's generation expired."""


def _expire(_signum: int, _frame: FrameType | None) -> None:
    raise _WallTimeoutError


@contextmanager
def _wall_timer(seconds: float | None) -> Iterator[None]:
    if seconds is None:
        yield
        return
    previous_timer = signal.getitimer(signal.ITIMER_REAL)
    previous_handler = signal.signal(signal.SIGALRM, _expire)
    try:
        signal.setitimer(signal.ITIMER_REAL, seconds)
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous_handler)
        signal.setitimer(signal.ITIMER_REAL, *previous_timer)


def _measure_goals(measured: Mapping[str, Any]) -> dict[str, int]:
    """The seven improvement-rule measures of a `measure()` dictionary."""
    drawn = measured["drawing"]
    shaded = measured["shades"]
    return {
        "light_axis": int(drawn["light_axis"]),
        "uneven_axis": int(drawn["uneven_axis"]),
        "near_axis": int(drawn["near_axis"]),
        "classes": int(drawn["classes"]),
        "hues": int(drawn["hues"]),
        "house_total": driver.total_contacts(shaded["house"]["after"]),
        "stage_total": driver.total_contacts(shaded["stage"]["after"]),
    }


def _admissible_one_to_one(report: Mapping[str, Any], witness: Mapping[str, Any]) -> bool:
    if "measured" not in report:
        return False
    if not report["measured"]["identity"].get("one_to_one"):
        return False
    return decided(report, witness).decision == "admit"


def _needs_escalation(report: Mapping[str, Any], witness: Mapping[str, Any]) -> bool:
    if not _admissible_one_to_one(report, witness):
        return True
    drawn = report["measured"]["drawing"]
    return bool(drawn["uneven_axis"] > 0 or drawn["near_axis"] > 0)


def _candidate_improves(
    candidate: Mapping[str, Any], incumbent: Mapping[str, Any], witness: Mapping[str, Any]
) -> bool:
    if not _admissible_one_to_one(candidate, witness):
        return False
    if not _admissible_one_to_one(incumbent, witness):
        return True
    better, worse = improvement_rule.compare(
        _measure_goals(candidate["measured"]), _measure_goals(incumbent["measured"])
    )
    return bool(better) and not worse


def _escalation_profiles(n: int, settings: Settings) -> list[tuple[str, Settings]]:
    """Stronger flush-grid profiles tried by `--escalate` when the base pass leaves
    non-flush faces or fails Policy Row 10 admission."""
    has_current = driver.current_view(n) is not None
    base = replace(settings, escalate=False)
    candidates_list: list[tuple[str, Settings]] = [
        (
            "per-square-disjunctive",
            replace(
                base,
                contact_mode=CONTACT_MODE_PER_SQUARE,
                disjunctive_corners=True,
                from_current=has_current,
            ),
        ),
        (
            "per-square-wide-trust",
            replace(
                base,
                contact_mode=CONTACT_MODE_PER_SQUARE,
                disjunctive_corners=False,
                trust=max(base.trust, WIDE_TRUST),
                from_current=False,
            ),
        ),
    ]
    if has_current:
        candidates_list.append(
            (
                "per-square-current",
                replace(
                    base,
                    contact_mode=CONTACT_MODE_PER_SQUARE,
                    disjunctive_corners=False,
                    from_current=True,
                ),
            )
        )
    seen = {
        (base.contact_mode, base.disjunctive_corners, base.trust, base.from_current),
    }
    profiles: list[tuple[str, Settings]] = []
    for label, profile in candidates_list:
        sig = (
            profile.contact_mode,
            profile.disjunctive_corners,
            profile.trust,
            profile.from_current,
        )
        if sig not in seen:
            seen.add(sig)
            profiles.append((label, profile))
    return profiles


def run_one(
    n: int, run_dir: Path, settings: Settings, *, wall_timeout: float | None = None
) -> dict[str, Any]:
    """Regularize one count into `run_dir/n-NNN/`, and its report.

    An earlier run's view, drawing and report are removed first, so a re-run that finds
    no view, or stops, leaves none of them beside its own (review B of #530, B4). The
    report records when it was written (`finished`, UTC), which dates the run in the
    layer's index (`run_block`) as a copy or restore of the directory cannot. The
    report records the view's bytes by their Git blob id as provenance only: nothing
    compares it, and its verdicts are not bound to it (OR-18). The admitting layer reads
    the view file as it is then and decides it again on both exact routes, with its side
    and id held to this report's (`admitted`, `view_decided`).
    """
    if wall_timeout is not None and (not math.isfinite(wall_timeout) or wall_timeout <= 0):
        raise GridSlackError("the wall-clock timeout must be a positive finite number")
    directory = _guard(run_dir) / f"n-{n:03d}"
    for stale in ("report.json", "view.yaml.gz", "drawing.svg"):
        (directory / stale).unlink(missing_ok=True)
    data = (KNOWN_BEST / f"n-{n:03d}.yaml").read_bytes()
    witness = load_yaml(data.decode("utf-8"))["witness"]
    source = source_record(n, data, witness)
    started = time.perf_counter()
    progress = _TimedRun()
    token = _TIMED_RUN.set(progress if wall_timeout is not None else None)
    best_view: dict[str, Any] | None = None
    best_report: dict[str, Any] | None = None
    escalation_tried: list[dict[str, Any]] = []
    escalation_winner = "base"
    timed_out_stage: str | None = None
    try:
        with _wall_timer(wall_timeout):
            base_settings = replace(settings, escalate=False)
            view, report = regularize(witness, base_settings)
            report["n"] = n
            if view is not None:
                straightened = [row["square"] for row in report["straightened"]]
                _phase("measure")
                report["measured"] = measure(n, witness, view, straightened)
            best_view, best_report = view, report
            if settings.escalate and _needs_escalation(best_report, witness):
                escalation_tried.append(
                    {
                        "profile": "base",
                        "decision": decided(best_report, witness).decision,
                        "seconds": best_report.get("seconds"),
                    }
                )
                for label, profile in _escalation_profiles(n, settings):
                    timed_out_stage = label
                    cand_view, cand_report = regularize(witness, profile)
                    cand_report["n"] = n
                    if cand_view is not None:
                        cand_straight = [row["square"] for row in cand_report["straightened"]]
                        _phase("measure")
                        cand_report["measured"] = measure(n, witness, cand_view, cand_straight)
                    escalation_tried.append(
                        {
                            "profile": label,
                            "decision": decided(cand_report, witness).decision,
                            "seconds": cand_report.get("seconds"),
                        }
                    )
                    if cand_view is not None and _candidate_improves(
                        cand_report, best_report, witness
                    ):
                        best_view, best_report = cand_view, cand_report
                        escalation_winner = label
                        if not _needs_escalation(best_report, witness):
                            break
                timed_out_stage = None
            report = best_report
            if settings.escalate:
                report["settings"]["escalate"] = True
                report["escalation"] = {
                    "winner": escalation_winner,
                    "tried": escalation_tried,
                }
            if best_view is not None:
                _phase("write-view")
                text = witness_document(best_view)
                validate_witness_document(
                    load_yaml(text),
                    path=directory / "view.yaml",
                    fallback_schema=WITNESS_SCHEMA,
                )
                stored = gzip.compress(text.encode("utf-8"), mtime=0)
                _write(directory / "view.yaml.gz", stored)
                report["view"] = {"path": "view.yaml.gz", "git_blob": git_blob(stored)}
                _phase("drawing")
                _write(
                    directory / "drawing.svg", drawing(n, witness, best_view).encode("utf-8")
                )
    except _WallTimeoutError:
        if timed_out_stage is not None and best_view is not None and best_report is not None:
            report = best_report
            report["settings"]["escalate"] = True
            report["escalation"] = {
                "winner": escalation_winner,
                "tried": escalation_tried,
                "timed_out_during": timed_out_stage,
            }
            text = witness_document(best_view)
            validate_witness_document(
                load_yaml(text),
                path=directory / "view.yaml",
                fallback_schema=WITNESS_SCHEMA,
            )
            stored = gzip.compress(text.encode("utf-8"), mtime=0)
            _write(directory / "view.yaml.gz", stored)
            report["view"] = {"path": "view.yaml.gz", "git_blob": git_blob(stored)}
            _write(directory / "drawing.svg", drawing(n, witness, best_view).encode("utf-8"))
        else:
            for stale in ("view.yaml.gz", "drawing.svg"):
                (directory / stale).unlink(missing_ok=True)
            report = _new_report(settings)
            report["attempts"] = progress.attempts
            report["last_phase"] = progress.last_phase
            report["refusal"] = "wall-clock timeout; generator incomplete"
    finally:
        _TIMED_RUN.reset(token)
    if wall_timeout is not None:
        report["settings"]["wall_timeout"] = wall_timeout
        report["seconds"] = round(time.perf_counter() - started, 2)
    report["n"] = n
    report["source"] = source
    report["finished"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    _write(
        directory / "report.json", (json.dumps(report, indent=1, default=str) + "\n").encode()
    )
    return report


# --------------------------------------------------------------------------------------
# Admission: a run's views as the regularized layer draws them
# --------------------------------------------------------------------------------------


def own_side(witness: Mapping[str, Any]) -> Any:
    """`s_W` held exactly: the driver's source frame's over `Q` or a decimal promotion,
    and over a number field the witness's own side in its field (think-mbdw)."""
    if scalars.field_of(witness) is not None:
        return same.exact_frame(witness, number_field=True).side
    return driver.source_frame(witness).side


def decided(
    report: Mapping[str, Any],
    witness: Mapping[str, Any],
    routes: Mapping[str, bool] | None = None,
    *,
    upper: Fraction | None = None,
) -> driver.Decision:
    """The policy's decision table (section 4) applied to one count's view, as the driver
    applies it to its own: the exact routes, the side against `s_W` and `U`, and the
    per-square and total contact counts decide; the pairing, unnamed turns and largest
    move are measured and named in the reason, and decide nothing (rows 6 and 9, retired
    13 October 2026). `U` is the case record's, held exactly, unless `upper` is given, as
    `devtools.register_regularized_bounds` gives the view's own side to ask how the view
    is decided once it is registered.

    The exact routes are `routes` where admission ran them on the view as it is now
    (`view_decided`), else the verdicts the run recorded, as a run's own summary reads
    them (`run_block`)."""
    if "measured" not in report:
        return driver.classify(
            driver.Measured("same", produced=False, status=str(report.get("refusal")))
        )
    measured = report["measured"]
    ident = measured["identity"]
    shaded = measured["shades"]
    verdicts = report["attempts"][-1]["exact"]["verdicts"]
    side = scalars.parse_text(
        str(report["attempts"][-1]["exact"]["side"]), scalars.field_of(witness)
    )
    printed = own_side(witness)
    # `U` held exactly (`verified_bound`): a closed form is compared with the side as the
    # root it is, not read as unknown; `upper` is `U` only where it is rational. A given
    # `upper` is a rational `U`, held so.
    if upper is None:
        bound = driver.verified_bound(driver.case_facts(int(report["n"])))
        upper = None if bound is None else bound.rational
    else:
        bound = driver.VerifiedBound(None, rational=upper)
    relation = driver.side_relation(side, printed, upper)
    current = shaded.get("against_current") or {}
    return driver.classify(
        driver.Measured(
            "same" if relation == "same" else "solved",
            produced=True,
            routes=dict(routes)
            if routes is not None
            else {
                "exact_verify": bool(verdicts["exact_verify"]["passed"]),
                "independent": bool(verdicts["independent"]["passed"]),
            },
            relation=relation,
            side=side,
            upper=upper,
            bound=bound,
            one_to_one=bool(ident.get("one_to_one")),
            unnamed_turns=tuple(ident.get("unnamed_turns") or ()),
            regressions=len(shaded.get("regressions") or [])
            + len(current.get("regressions") or []),
            max_move=Fraction(str(ident["max_move"])) if ident.get("max_move") else None,
            visible_change=bool(measured.get("visible_change")),
            totals_fall=bool(measured.get("totals_fall")),
        )
    )


def admitted(directory: Path, run_id: str) -> driver.Admitted:
    """One count's grid-slack view, admitted by the decision table's row 10, in the
    layer's terms (`devtools.regularize_evand.admit_views` writes it).

    The view admitted is the file in the run directory as it is now, decided again before
    anything is measured on it (#548 review C, C1): both exact routes run on it, and its
    exact side and id must be the ones its report decided (`view_decided`). The table
    decides on those routes, and the entry records them, never the report's verdicts, so
    a file edited, copied in or restored beside another report is refused rather than
    drawn with a verdict it never earned.

    The run read the known-best witness of the checkout it ran in; the entry is about the
    witness this checkout holds. So admission holds the view to it, not to the run's
    digests (#548 review B4): the run's exact side `s_W` (`source.s_W_exact`) must be this
    witness's, and the view's identity, shades and contacts are measured again against
    this witness (`measure`) and decided by the table on those measurements, so the entry
    never records what was measured on another witness. A view that no longer pairs one
    to one with it is refused. The run's witness digest and its view's blob id are its
    provenance, kept in its report and compared with nothing (OR-16, OR-18). A report from
    before the run recorded `s_W` is admitted on the measurement made here alone, and the
    entry says so (`measured.source_note`).
    """
    report = json.loads((directory / "report.json").read_text(encoding="utf-8"))
    n = int(report["n"])
    if report.get("generator") != GENERATOR:
        raise GridSlackError(f"n={n}: a view of {report.get('generator')}, not {GENERATOR}")
    path = KNOWN_BEST / f"n-{n:03d}.yaml"
    data = path.read_bytes()
    witness = load_yaml(data.decode("utf-8"))["witness"]
    ran_on = report.get("source")
    ran_side = ran_on.get("s_W_exact") if isinstance(ran_on, Mapping) else None
    view_path = directory / "view.yaml.gz"
    view: dict[str, Any] = {}
    routes: dict[str, bool] | None = None
    if "measured" in report:
        if not view_path.is_file():
            raise GridSlackError(
                f"n={n}: no {view_path.name} beside the report that decided it"
            )
        if ran_side is not None:
            own = same.exact_frame(witness, number_field=True).side
            ran = scalars.parse_text(str(ran_side), scalars.field_of(witness))
            if not scalars.equal(ran, own):
                raise GridSlackError(
                    f"n={n}: the run read a witness at s_W = {ran_side}, and this checkout's "
                    f"is at {same.literal(own)}: run the count again on this witness"
                )
        view, routes = view_decided(n, report, view_path, witness)
        straightened = [row["square"] for row in report.get("straightened") or []]
        report = {**report, "measured": measure(n, witness, view, straightened)}
        if not report["measured"]["identity"].get("one_to_one"):
            raise GridSlackError(
                f"n={n}: the view does not pair one to one with this checkout's witness"
            )
    decision = decided(report, witness, routes)
    if decision.decision != "admit" or routes is None:
        raise GridSlackError(f"n={n}: not admitted: row {decision.row}, {decision.reason}")
    measured = report["measured"]
    ident = measured["identity"]
    shaded = measured["shades"]
    side = scalars.parse(view["side"], scalars.field_of(view))
    printed = own_side(witness)
    facts = driver.case_facts(n)
    bound = driver.verified_bound(facts)
    relation = driver.side_relation(side, printed, driver.upper_bound(facts))
    record: dict[str, Any] = {
        "n": n,
        "of_witness": witness["id"],
        "provenance": driver.packing_credit(
            facts, (witness.get("source") or {}).get("key"), relation
        ),
        "by": "project",
        "method": grid_written_method(METHOD),
        "side": "same" if relation == "same" else "solved",
    }
    # No `changes`: the register counts there the free squares a regularizer turns, and
    # the squares straightened here are any within `--near-axis-degrees` of the axes,
    # load-bearing or not; their largest turn is the identity's `max_turn_deg`.
    record["identity"] = {
        "basis": "measured",
        "measured_in": driver.LAYER_INDEX_PATH,
        "one_to_one": bool(ident["one_to_one"]),
        "moved": int(ident["moved"]),
        "max_move": float(ident["max_move"]),
        "max_turn_deg": float(ident["max_turn_deg"]),
    }
    current = shaded.get("against_current") or {}
    return driver.Admitted(
        n=n,
        generator=GENERATOR,
        run={"id": run_id, "output": "grid"},
        source={
            "witness": relative_source(n),
            "id": str(witness["id"]),
            "scalar_kind": str(witness["scalar"]["kind"]),
            "sha256": hashlib.sha256(data).hexdigest(),
        },
        side={
            "reported": str(witness["side"]),
            "view": driver.literal(side),
            "relation": relation,
            "view_minus_reported": f"{float(side - printed):.3e}" if printed else "-",
            # `s_V - U` as the driver prints it (`minus_U`), a closed form's included.
            "view_minus_verified_upper_bound": (
                f"{bound.difference(side):.3e}" if bound is not None else None
            ),
        },
        view=dict(view),
        provenance=dict(view.get("certificate") or {}),
        routes={
            "repository_verifier": routes["exact_verify"],
            "independent_checker": routes["independent"],
        },
        decision={
            "row": decision.row,
            "decision": decision.decision,
            "reason": decision.reason,
        },
        measured={
            "identity_by": f"{driver.IDENTITY_BY}, in devtools.regularize_grid_slack, again "
            "at admission against this checkout's witness",
            "shades_by": f"{driver.SHADES_BY}, in devtools.regularize_grid_slack, again at "
            "admission against this checkout's witness",
            "contacts": {
                rule: {
                    "before": list(shaded[rule]["before"]),
                    "after": list(shaded[rule]["after"]),
                }
                for rule in ("house", "stage")
            },
            "symmetry": int(ident.get("symmetry") or 0),
            "regressions": len(shaded.get("regressions") or [])
            + len(current.get("regressions") or []),
            "level": None,
            "groups": [],
            **({} if ran_side is not None else {"source_note": UNRECORDED_SIDE}),
        },
        regularization=record,
        house_after=list(shaded["house"]["after"]),
    )


def view_decided(
    n: int, report: Mapping[str, Any], path: Path, witness: Mapping[str, Any]
) -> tuple[dict[str, Any], dict[str, bool]]:
    """A run's view file (`path`) read as it is now, and the exact routes' verdicts on it,
    or GridSlackError when it is not the view its report decided (#548 review C, C1).

    `regularize_evand.decided_refusal` decides it as `layer_refusal` decides a driver
    view: the file must read as a valid rational witness, `exact_verify` and the
    independent checker must both accept it and decide it as the run recorded
    (`attempts[-1].exact.verdicts`), and its exact side and id must be the run's
    (`attempts[-1].exact.side`, and `regularized_id` of this checkout's witness, whose id
    is fixed per count). Nothing is compared by digest or Git blob id (OR-16, OR-18).
    """
    attempts = report.get("attempts") or [{}]
    exact = attempts[-1].get("exact") or {}
    verdicts = exact.get("verdicts") or {}
    try:
        document = load_yaml(gzip.decompress(path.read_bytes()).decode("utf-8"))
        validate_witness_document(document, path=path, fallback_schema=WITNESS_SCHEMA)
        view: dict[str, Any] = document["witness"]
        routes, refusal = driver.decided_refusal(
            path.name,
            view,
            recorded={
                route: bool((verdicts.get(route) or {}).get("passed"))
                for route in ("exact_verify", "independent")
            },
            decided={"side": exact.get("side"), "id": regularized_id(witness)},
        )
    except Exception as error:  # a view that does not read is refused
        message = f"n={n}: {path.name} does not read as a rational view: {error}"
        raise GridSlackError(message) from error
    if refusal is not None:
        raise GridSlackError(f"n={n}: not admitted: {refusal}")
    return view, routes


UNRECORDED_SIDE = (
    "the run's report records no exact side of the witness it read: the view is held to "
    "this checkout's witness by the measurements made again at admission"
)
"""An entry's note where the grid run predates recording the witness's exact side."""


def relative_source(n: int) -> str:
    return (KNOWN_BEST / f"n-{n:03d}.yaml").relative_to(REPO).as_posix()


def generator_block(settings: Mapping[str, Any]) -> dict[str, Any]:
    """This generator as the layer's index describes it."""
    return {
        "tool": "packing/devtools/regularize_grid_slack.py",
        "generated_by": (
            "python -m devtools.regularize_grid_slack --n N ... --run-dir DIR, admitted by "
            "python -m devtools.regularize_evand layer --grid-run DIR --grid-counts N ..."
        ),
        "method": METHOD,
        "credit": layer.EVAND_CREDIT,
        "settings": dict(settings),
    }


def run_block(run_dir: Path, run_id: str) -> tuple[dict[str, Any], dict[str, Any]]:
    """A run as the layer's index records it, and its settings: every count's decision
    by the table and the seconds its reports record. The run kept no receipt of its own
    CPU time, so the cost is those seconds, summed, at one worker a count. Reports another
    version of this generator wrote into the same directory are not this run's: they are
    counted apart, and their views are never admitted here (`admitted`).

    The run is dated by the latest time its reports record (`finished`, written by
    `run_one`), never by the files' modification times, which Git does not keep and a
    copy or a restore resets (#548 review C, C2, as B5 is for the driver). A report from
    before the time was recorded was written before any that records one, so the latest
    recorded time stands; where none records one the date is `None`, which
    `regularize_evand.dated_runs` fills from the index's own record of the run."""
    decisions: dict[str, int] = {}
    seconds = 0.0
    settings: dict[str, Any] = {}
    finished: list[str] = []
    counts = 0
    others = 0
    for path in sorted(run_dir.glob("n-*/report.json")):
        report = json.loads(path.read_text(encoding="utf-8"))
        if report.get("generator") != GENERATOR:
            others += 1
            continue
        n = int(report["n"])
        witness = load_source(n)
        word = decided(report, witness).decision
        decisions[word] = decisions.get(word, 0) + 1
        seconds += float(report.get("seconds") or 0)
        settings = dict(report.get("settings") or settings)
        if report.get("finished"):
            finished.append(str(report["finished"]))
        counts += 1
    block = {
        "id": run_id,
        "generator": GENERATOR,
        "finished": max(finished)[:10] if finished else None,
        "parameters": {**settings, **({"other_versions_left_out": others} if others else {})},
        "counts": counts,
        "decisions": dict(sorted(decisions.items())),
        "cost": {
            "cpu_seconds": round(seconds, 2),
            "wall_seconds": round(seconds, 2),
            "workers": 1,
            "note": "per-count seconds the reports record, summed; no receipt of the run's own",
        },
    }
    return block, settings


def admitted_views(
    run_dir: Path, counts: Sequence[int]
) -> tuple[list[driver.Admitted], dict[str, Any], dict[str, Any]]:
    """The views of `counts` in a finished run, each admitted by the decision table, with
    the run and this generator as the layer's index records them."""
    run_id = f"grid-slack-{run_dir.name}"
    views = [admitted(run_dir / f"n-{n:03d}", run_id) for n in counts]
    run, _settings = run_block(run_dir, run_id)
    # The generator's block keeps its defaults: runs at other thresholds are admitted
    # beside one another (owner, 13 October 2026), and each run's parameters say its own.
    return views, run, generator_block(DEFAULT_SETTINGS)


def summary(report: Mapping[str, Any]) -> str:
    n = report["n"]
    if "measured" not in report:
        return f"n={n}: no view ({report.get('refusal')}); {report['seconds']} s"
    measured = report["measured"]
    drawn = measured["drawing"]
    ident = measured["identity"]
    shaded = measured["shades"]
    soft_faces = {
        cause: count
        for cause, count in (drawn.get("open_faces") or {}).items()
        if cause in regularity.SOFT and count
    }
    residual = f"; residual_soft {soft_faces}" if soft_faces else ""
    return (
        f"n={n} ({report['relation']}): light {drawn['light_axis']}, uneven "
        f"{drawn['uneven_axis']} of {drawn['axis']} axis, near-axis {drawn['near_axis']}; "
        f"house {shaded['house']}, stage {shaded['stage']}; totals fall "
        f"{measured['totals_fall']}; one-to-one {ident.get('one_to_one')} max move "
        f"{ident.get('max_move')}{residual}; {report['seconds']} s"
    )


def parser() -> argparse.ArgumentParser:
    command = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    command.add_argument("--n", type=int, nargs="+", required=True)
    command.add_argument("--run-dir", type=Path, required=True)
    command.add_argument("--near-axis-degrees", type=float, default=NEAR_AXIS_DEGREES)
    command.add_argument("--trust", type=positive, default=TRUST)
    command.add_argument("--time-limit", type=float, default=TIME_LIMIT)
    command.add_argument(
        "--mip-rel-gap",
        type=float,
        default=0.0,
        help="relative MIP optimality gap passed to HiGHS (default 0.0)",
    )
    command.add_argument(
        "--retry-budget",
        type=positive,
        help="total seconds shared across HiGHS MILP retries (default: --time-limit)",
    )
    command.add_argument(
        "--contact-mode",
        choices=CONTACT_MODES,
        default=CONTACT_MODE_PAIR,
        help=(
            "keep contacts per pair (default), per square (Policy Row 7), or none "
            "(review diagnostic)"
        ),
    )
    command.add_argument(
        "--disjunctive-corners",
        action="store_true",
        help="allow two-axis disjunctive separation on open near-corner pairs",
    )
    command.add_argument(
        "--from-current",
        action="store_true",
        help="start same-side placement from the layer's current same-side view when present",
    )
    command.add_argument(
        "--escalate",
        action="store_true",
        help=(
            "if the base pass leaves uneven/near-axis squares or fails Row 10, try stronger "
            "per-square / disjunctive-corner / wide-trust passes and keep the best Row 10 view"
        ),
    )
    command.add_argument(
        "--wall-timeout",
        type=positive,
        help="wall-clock seconds per count for generation and drawing",
    )
    return command


def main(argv: Sequence[str] | None = None) -> int:
    args = parser().parse_args(argv)
    settings = Settings(
        args.near_axis_degrees,
        args.trust,
        args.time_limit,
        contact_mode=args.contact_mode,
        disjunctive_corners=args.disjunctive_corners,
        from_current=args.from_current,
        mip_rel_gap=args.mip_rel_gap,
        retry_budget=args.retry_budget,
        escalate=args.escalate,
    )
    failed = 0
    for n in args.n:
        try:
            report = run_one(n, args.run_dir, settings, wall_timeout=args.wall_timeout)
            print(summary(report), flush=True)
        except (GridSlackError, same.SameSideError) as error:
            failed += 1
            print(f"n={n}: refused: {error}", flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
