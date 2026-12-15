#!/usr/bin/env python3
"""Exact Cohesive Gravity grid regularizer using wide-horizon IRL1 LP and 1D X/Y lattices.

Usage, from `packing/`, after
`uv run --frozen --all-extras --group dev python -m devtools.regularize_grid_blocks`:

    WITNESS.yaml [--output OUT.yaml] [--near-axis-degrees 0.5] [--trust 0.25]
        [--time-limit 45] [--json]
    --admit-atlas [--n N ...] [--run-id ID] [--workers K] [--time-limit 45]
        [--dry-run] [--json]

Regularizes axis-aligned and near-axis grid regions of a `Witness/v2` packing at the
source witness's exact side `s_W` (over `Q` or the witness's algebraic number field
`Q(alpha)`), holding every non-axis tilted square frozen at its exact witness pose:

1. **Exact frame, baseline & canonical D4 pose.** Extract the witness's exact frame
   (`exact_frame` with `number_field=True`), measure its baseline house/stage contacts
   and the seven `devtools.improvement_rule` regularity measures, and transform float
   coordinates into the canonical `devtools.flip_regularization` D4 pose so 4-corner
   gravity is strictly D4-invariant and index-permutation-invariant.
2. **Feasible near-axis straightening.** Straighten every square within `near_axis_degrees`
   of axis alignment jointly whenever feasible under a fast spatial-bucket elastic L1 LP;
   if any near-axis square is genuinely wedged against frozen tilted barriers, prune only
   the offending highest-tilt square(s) (and their near-axis house partners) until feasible.
3. **Cohesive Gravity (wide-horizon IRL1 + wall adhesion + 4-corner gravity).** Across all
   four corner directions (`LD`, `LU`, `RD`, `RU`), run wide-horizon IRL1 full-side surface
   tension (`edge_tol=0.68`, annealing `delta=(0.35, 0.08, 0.015, 0.002, 5e-4)`), wall
   adhesion (`wall_tol=0.72`), and directional gravity (`gw=0.05`) over full container
   bounds, followed by 1D X/Y-lattice group settling and an exact KKT interior-point
   analytic-center tie-break for wall-free floating groups.
4. **1D X/Y-lattice exact realization over `Q` / `Q(alpha)`.** Map the winning canonical
   pose back to the witness's native frame, extract tight 1D X-groups (`x_i = X_p + u_i`,
   `u_i in Z`) and Y-groups (`y_i = Y_q + v_i`, `v_i in Z`), pin wall-seated groups to
   exact `1/2 - min_u` or `s_W - 1/2 - max_u`, realize free group origins as short exact
   rationals, and run exact 1D feasible-interval, cutting-plane, and seam-splitting repair
   until zero overlaps and zero container violations exist in exact arithmetic.
5. **Policy Row 7 seam-relocation admission & two-route exact verification.** Evaluate
   strict improvement under `devtools.improvement_rule.judge` and filter per-square drops
   through `devtools.improvement_rule.disallowed_row7_regressions` (the 2026-12-15 seam-
   relocation amendment); fall back to rigid kept-contact placement if cohesive corners
   cannot clear Row 7; validate the `Witness/v2` schema and decide the final view on both
   maintained exact routes (`sqpack.witness.exact_verify` and
   `check_rational_witness_independent` / `check_algebraic_witness_independent`).
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
import time
from collections import defaultdict, deque
from collections.abc import Collection, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import UTC, datetime
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import bmat, csr_array, diags
from scipy.sparse.linalg import spsolve
from strif import atomic_output_file

from devtools import census_atlas_contact_shades as shades
from devtools import census_drawing_regularity as census
from devtools import check_algebraic_witness_independent as algebraic
from devtools import check_rational_witness_independent as independent
from devtools import exact_scalars as scalars
from devtools import flip_regularization as flip
from devtools import improvement_rule
from devtools import register_regularized_bounds as rrb
from devtools import regularize_evand as driver
from devtools import regularize_same_side as same
from sqpack.field import FieldElement, NumberField
from sqpack.witness import (
    exact_verify,
    load_witness,
    validate_witness_document,
    witness_document,
)
from sqpack.yamlio import load_yaml

ROOT = Path(__file__).resolve().parent.parent
REPO = ROOT.parent
WITNESSES = ROOT / "witnesses"
KNOWN_BEST = WITNESSES / "known-best"
WITNESS_SCHEMA = WITNESSES / "witness.schema.yaml"
FORBIDDEN_OUTPUT_ROOTS = (WITNESSES, ROOT / "atlas")

ALGORITHM = "regularize_grid_blocks/2"
CREDIT = "Regularized by the Squares Project (regularize_grid_blocks/2)"
METHOD = (
    "regularize_grid_blocks/2: Cohesive Gravity wide-horizon IRL1 full-side surface tension, "
    "wall adhesion, deterministic D4-invariant 4-corner gravity, exact 1D X/Y-lattice "
    "realization over Q/Q(alpha) with analytic-center floating tie-break, Policy Row 7 "
    "seam-relocation admission, and two-route exact verification"
)

NEAR_AXIS_DEGREES = 0.5
TRUST = 0.25
TIME_LIMIT = 45.0

COHESIVE_EDGE_TOL = 0.68
COHESIVE_REFINE_EDGE_TOL = 0.25
COHESIVE_WALL_TOL = 0.72
COHESIVE_GRAVITY_WEIGHT = 0.05
COHESIVE_DELTAS: tuple[float, ...] = (0.35, 0.08, 0.015, 0.002, 5e-4)
COHESIVE_REFINE_DELTAS: tuple[float, ...] = (0.02, 0.002, 5e-4)
COHESIVE_REACH_PAIR = 3.0
COHESIVE_CORNERS: tuple[tuple[int, str, float, float], ...] = (
    (4, "LD", 1.0, 1.0),
    (3, "LU", 1.0, -1.0),
    (2, "RD", -1.0, 1.0),
    (1, "RU", -1.0, -1.0),
)

HALF = Fraction(1, 2)
HOUSE_RULE = shades.RULES[0]
STAGE_RULE = shades.RULES[1]
HOUSE_EPS = 1e-9
STAGE_MARGIN = 0.0098
MAX_LITERAL_DIGITS = 4000
MAX_STRAIGHTEN_ROUNDS = 48
MAX_REPAIR_ROUNDS = 24
MAX_NON_REGRESSION_ROUNDS = 6
DEFAULT_RATIONAL_SCALE = 10**12
RATIONAL_SCALES = (10**6, 10**9, 10**12, 10**15, 10**18)
WALL_FACES: dict[str, tuple[int, bool]] = {
    "wall-left": (0, False),
    "wall-right": (0, True),
    "wall-bottom": (1, False),
    "wall-top": (1, True),
}

type Vector = tuple[float, float]
type ExactPoint = tuple[scalars.Scalar, scalars.Scalar]
type ExactRot = tuple[scalars.Scalar, scalars.Scalar]
type PairFailure = tuple[int, int, scalars.Scalar, ExactRot, scalars.Scalar]
type KeptRow = tuple[dict[int, float], float, float]


class GridBlocksError(ValueError):
    """Configuration or input error for the rigid-block grid regularizer."""


@dataclass(frozen=True)
class _WitnessContacts:
    """Precomputed witness contacts reused across straightening and placement rounds."""

    house: tuple[tuple[shades.Contact, ...], ...]
    stage: tuple[tuple[shades.Contact, ...], ...]
    partners: dict[str, list[list[str]]]
    id_to_index: dict[str, int]
    house_adj: dict[int, frozenset[int]]


@dataclass(frozen=True)
class _DrawingSummary:
    """The seven `improvement_rule.MEASURES` and raw contact partner lists."""

    measures: dict[str, int]
    house_histogram: list[int]
    stage_histogram: list[int]
    partners: dict[str, list[list[str]]]


@dataclass(frozen=True)
class _ProblemContext:
    """Immutable witness geometry and precomputed spatial/contact data for one solve."""

    witness: Mapping[str, Any]
    frame: same.Frame
    field: NumberField | None
    side_exact: scalars.Scalar
    side_f: float
    xs: list[float]
    ys: list[float]
    rots_f: list[Vector]
    tilts: list[float]
    exact_axis_set: set[int]
    cand_axis: set[int]
    contacts: _WitnessContacts
    nearby: list[tuple[int, int]]
    trust: float
    deadline: float


@dataclass(frozen=True)
class _FeasibleAxisSet:
    """Output of feasible near-axis straightening ready for IRL1 placement."""

    snapped: set[int]
    axis_idx: list[int]
    a_map: dict[int, int]
    kept_rows: list[KeptRow]
    a_r: list[int]
    a_c: list[int]
    a_v: list[float]
    b_u: list[float]
    bounds: list[tuple[float, float]]


@dataclass
class _GroupState:
    """1D X-groups and 1D Y-groups over the active straightened axis squares."""

    xgroups: list[dict[int, int]]
    ygroups: list[dict[int, int]]
    kx_grp: dict[int, int]
    kx_off: dict[int, int]
    ky_grp: dict[int, int]
    ky_off: dict[int, int]
    x_lo: list[scalars.Scalar]
    x_hi: list[scalars.Scalar]
    y_lo: list[scalars.Scalar]
    y_hi: list[scalars.Scalar]
    x_pin: list[scalars.Scalar | None]
    y_pin: list[scalars.Scalar | None]


@dataclass(frozen=True)
class _ExactSolution:
    """Result of exact realization and overlap repair."""

    ok: bool
    centers: list[ExactPoint]
    exact_rots: list[ExactRot]
    active: set[int]
    state: _GroupState
    stats: dict[str, Any]


# --------------------------------------------------------------------------------------
# Scalar & geometry helpers
# --------------------------------------------------------------------------------------


def _to_scalar(value: Fraction | int, field: NumberField | None) -> scalars.Scalar:
    frac = value if isinstance(value, Fraction) else Fraction(value)
    if field is not None:
        return scalars.in_field(frac, field)
    return frac


def _scalar_zero(field: NumberField | None) -> scalars.Scalar:
    return field.zero if field is not None else Fraction(0)


def _scalar_add(a: scalars.Scalar, b: scalars.Scalar | int) -> scalars.Scalar:
    return a + b  # type: ignore[operator,return-value]


def _scalar_sub(a: scalars.Scalar, b: scalars.Scalar | int) -> scalars.Scalar:
    return a - b  # type: ignore[operator,return-value]


def _scalar_mul(a: scalars.Scalar, b: scalars.Scalar | int) -> scalars.Scalar:
    return a * b  # type: ignore[operator,return-value]


def _scalar_div(a: scalars.Scalar, b: scalars.Scalar | int) -> scalars.Scalar:
    return a / b  # type: ignore[operator,return-value]


def _scalar_neg(a: scalars.Scalar) -> scalars.Scalar:
    return -a


def _canonical_rotation(rotation: ExactRot) -> ExactRot:
    """Canonical quarter-turn representative `(c, s)` with `c > 0, s >= 0`."""
    c, s = rotation
    zero = Fraction(0)
    turns = (
        (c, s),
        (_scalar_neg(s), c),
        (_scalar_neg(c), _scalar_neg(s)),
        (s, _scalar_neg(c)),
    )
    for rc, rs in turns:
        if scalars.compare(rc, zero) > 0 and scalars.compare(rs, zero) >= 0:
            return rc, rs
    raise GridBlocksError("a rotation with no canonical quarter turn")


def _is_exact_axis_rotation(rotation: ExactRot) -> bool:
    c, s = _canonical_rotation(rotation)
    return scalars.equal(c, Fraction(1)) and scalars.equal(s, Fraction(0))


def _tilt_degrees(rotation: ExactRot) -> float:
    c, s = rotation
    deg = math.degrees(math.atan2(float(s), float(c)))
    return same.class_distance(deg, 0.0)


def _exact_support(rotation: ExactRot, normal: ExactRot) -> scalars.Scalar:
    c, s = rotation
    nx, ny = normal
    first = scalars.absolute(_scalar_add(_scalar_mul(nx, c), _scalar_mul(ny, s)))
    second = scalars.absolute(_scalar_add(_scalar_mul(_scalar_neg(nx), s), _scalar_mul(ny, c)))
    return _scalar_div(_scalar_add(first, second), 2)


def _exact_gap_and_normal(
    ci: ExactPoint,
    ri: ExactRot,
    cj: ExactPoint,
    rj: ExactRot,
    field: NumberField | None,
) -> tuple[scalars.Scalar, ExactRot, scalars.Scalar]:
    """Exact maximum separating gap, its oriented unit normal `i -> j`, and exact reach."""
    dx = _scalar_sub(cj[0], ci[0])
    dy = _scalar_sub(cj[1], ci[1])
    zero = _scalar_zero(field)
    best: tuple[scalars.Scalar, ExactRot, scalars.Scalar] | None = None
    for rot in (ri, rj):
        c, s = rot
        for fx, fy in ((c, s), (_scalar_neg(s), c)):
            along = _scalar_add(_scalar_mul(fx, dx), _scalar_mul(fy, dy))
            if scalars.compare(along, zero) < 0:
                nx, ny = _scalar_neg(fx), _scalar_neg(fy)
                along = _scalar_neg(along)
            else:
                nx, ny = fx, fy
            normal: ExactRot = (nx, ny)
            reach = _scalar_add(_exact_support(ri, normal), _exact_support(rj, normal))
            gap = _scalar_sub(along, reach)
            if best is None or scalars.compare(gap, best[0]) > 0:
                best = (gap, normal, reach)
    if best is None:  # Defensive: two squares always supply four candidate normals.
        raise GridBlocksError("no exact separating normal")
    return best


def _best_normal_float(
    ri: Vector, rj: Vector, dx: float, dy: float
) -> tuple[float, float, float, float]:
    """Float best separating normal oriented from `i` to `j`: `(gap, nx, ny, reach)`."""
    best: tuple[float, float, float, float] | None = None
    for c, s in (ri, rj):
        for fx, fy in ((c, s), (-s, c)):
            sgn = -1.0 if fx * dx + fy * dy < 0.0 else 1.0
            nx, ny = sgn * fx, sgn * fy
            reach = same.support_f(ri, (nx, ny)) + same.support_f(rj, (nx, ny))
            gap = nx * dx + ny * dy - reach
            if best is None or gap > best[0]:
                best = (gap, nx, ny, reach)
    if best is None:
        raise GridBlocksError("no float separating normal")
    return best


def _nearby_pairs(
    xs: Sequence[float], ys: Sequence[float], reach: float
) -> list[tuple[int, int]]:
    """All index pairs `i < j` with centres within `reach`, in `O(n)` via grid buckets."""
    cell = max(reach, 1.0)
    buckets: dict[tuple[int, int], list[int]] = defaultdict(list)
    for i, (x, y) in enumerate(zip(xs, ys, strict=True)):
        buckets[(math.floor(x / cell), math.floor(y / cell))].append(i)
    reach_sq = reach * reach
    pairs: list[tuple[int, int]] = []
    for (gx, gy), members in buckets.items():
        for dc in (-1, 0, 1):
            for dr in (-1, 0, 1):
                other = buckets.get((gx + dc, gy + dr))
                if not other:
                    continue
                for i in members:
                    xi, yi = xs[i], ys[i]
                    for j in other:
                        if j <= i:
                            continue
                        dx = xs[j] - xi
                        dy = ys[j] - yi
                        if dx * dx + dy * dy <= reach_sq:
                            pairs.append((i, j))
    pairs.sort()
    return pairs


def _clamp_rational(
    val_f: float,
    lo: scalars.Scalar,
    hi: scalars.Scalar,
    field: NumberField | None,
    *,
    scale: int = DEFAULT_RATIONAL_SCALE,
) -> scalars.Scalar:
    """Round `val_f` to a short rational and clamp it strictly inside `[lo, hi]`."""
    q = _to_scalar(Fraction(round(val_f * scale), scale), field)
    if scalars.compare(q, lo) < 0:
        cand = _to_scalar(Fraction(math.ceil(float(lo) * scale), scale), field)
        if scalars.compare(cand, lo) >= 0 and scalars.compare(cand, hi) <= 0:
            return cand
        return lo
    if scalars.compare(q, hi) > 0:
        cand = _to_scalar(Fraction(math.floor(float(hi) * scale), scale), field)
        if scalars.compare(cand, lo) >= 0 and scalars.compare(cand, hi) <= 0:
            return cand
        return hi
    return q


def _pick_tidy_in_interval(
    lo: scalars.Scalar,
    hi: scalars.Scalar,
    target_f: float,
    field: NumberField | None,
) -> scalars.Scalar:
    """Pick the shortest-denominator rational inside exact `[lo, hi]` nearest `target_f`."""
    if scalars.compare(lo, hi) == 0:
        return lo
    lo_f = float(lo)
    hi_f = float(hi)
    clamped_f = min(max(target_f, lo_f), hi_f)
    for scale in RATIONAL_SCALES:
        mid_int = round(clamped_f * scale)
        lo_int = math.ceil(lo_f * scale) - 1
        hi_int = math.floor(hi_f * scale) + 1
        for m in (mid_int, lo_int + 1, hi_int - 1, lo_int + 2, hi_int - 2):
            cand = _to_scalar(Fraction(m, scale), field)
            if scalars.compare(cand, lo) >= 0 and scalars.compare(cand, hi) <= 0:
                return cand
    return _scalar_div(_scalar_add(lo, hi), 2)


def _max_literal_digits(centers: Sequence[ExactPoint]) -> int:
    """Largest decimal digit length across numerator/denominator of all coordinate literals."""
    worst = 0
    for x, y in centers:
        for val in (x, y):
            if isinstance(val, FieldElement):
                for coeff in val.coeffs:
                    frac = Fraction(coeff)
                    num_len = len(str(abs(frac.numerator)))
                    den_len = len(str(frac.denominator))
                    worst = max(worst, num_len, den_len)
            else:
                num_len = len(str(abs(val.numerator)))
                den_len = len(str(val.denominator))
                worst = max(worst, num_len, den_len)
    return worst


# --------------------------------------------------------------------------------------
# Drawing measurements, witness contacts & verification
# --------------------------------------------------------------------------------------


def _extract_witness_contacts(witness: Mapping[str, Any]) -> _WitnessContacts:
    exact_p, frame_p, _degrees = shades.packings_from_witness(dict(witness))
    house = tuple(tuple(found) for found in shades.edge_rule_contacts(exact_p, HOUSE_RULE))
    stage = tuple(tuple(found) for found in shades.centre_rule_contacts(frame_p, STAGE_RULE))
    id_to_index = {str(sq["id"]): idx for idx, sq in enumerate(witness["squares"])}
    partners = {
        "house": [[c.other for c in found] for found in house],
        "stage": [[c.other for c in found] for found in stage],
    }
    adj_sets: dict[int, set[int]] = defaultdict(set)
    for i, found in enumerate(house):
        for contact in found:
            other = id_to_index.get(contact.other)
            if other is not None:
                adj_sets[i].add(other)
    house_adj = {i: frozenset(neigh) for i, neigh in adj_sets.items()}
    return _WitnessContacts(
        house=house,
        stage=stage,
        partners=partners,
        id_to_index=id_to_index,
        house_adj=house_adj,
    )


def _measure_drawing(
    witness: Mapping[str, Any],
    *,
    partners: dict[str, list[list[str]]] | None = None,
) -> _DrawingSummary:
    shape = census.regularity(witness)
    resolved_partners = driver.contact_partners(witness) if partners is None else partners
    house_hist = driver.histogram(resolved_partners["house"])
    stage_hist = driver.histogram(resolved_partners["stage"])
    measures = {
        "light_axis": int(shape["light_axis"]),
        "uneven_axis": int(shape["uneven_axis"]),
        "near_axis": int(shape["near_axis"]),
        "classes": int(shape["classes"]),
        "hues": int(shape["hues"]),
        "house_total": driver.total_contacts(house_hist),
        "stage_total": driver.total_contacts(stage_hist),
    }
    return _DrawingSummary(
        measures=measures,
        house_histogram=house_hist,
        stage_histogram=stage_hist,
        partners=resolved_partners,
    )


def _verify_both_routes(view: Mapping[str, Any]) -> dict[str, Any]:
    """Verify `view` on both maintained exact routes (`exact_verify` + independent)."""
    started = time.perf_counter()
    first, report = exact_verify(dict(view), rational_backend="gmp")
    first_seconds = time.perf_counter() - started
    side, corners = rrb.corners_of(view)
    started = time.perf_counter()
    if scalars.field_of(view) is not None:
        second = algebraic.check_witness(view)
    else:
        second = independent.check_squares(corners, side, rational_backend="gmp")
    second_seconds = time.perf_counter() - started
    return {
        "exact_verify": {
            "passed": bool(report.valid),
            "pairs_tested": int(first["pairs_tested"]),
            "touching_pairs": int(report.touching_pairs),
            "container_contacts": int(report.container_contacts),
            "minimum_containment_clearance": str(first["minimum_containment_clearance"]),
            "minimum_best_pair_gap": str(first["minimum_best_pair_gap"]),
            "failures": len(first["failures"]),
            "seconds": round(first_seconds, 3),
        },
        "independent": {
            "passed": bool(second["verification_passed"]),
            "pairs_tested": int(second["pairs_tested"]),
            "minimum_containment_clearance": str(second["minimum_containment_clearance"]),
            "minimum_best_pair_gap": str(second["minimum_best_pair_gap"]),
            "failures": len(second["failures"]),
            "seconds": round(second_seconds, 3),
        },
    }


def _fast_exact_check(
    centers: Sequence[ExactPoint],
    rots: Sequence[ExactRot],
    side: scalars.Scalar,
    active_set: set[int],
    field: NumberField | None,
) -> tuple[list[int], list[PairFailure]]:
    """Exact spatial-bucket check of containment and separation for every active square."""
    half = _to_scalar(HALF, field)
    hi_bound = _scalar_sub(side, half)
    zero = _scalar_zero(field)
    wall_fails: list[int] = []
    for i in sorted(active_set):
        x, y = centers[i]
        if (
            scalars.compare(x, half) < 0
            or scalars.compare(x, hi_bound) > 0
            or scalars.compare(y, half) < 0
            or scalars.compare(y, hi_bound) > 0
        ):
            wall_fails.append(i)

    fxy = [(float(x), float(y)) for x, y in centers]
    buckets: dict[tuple[int, int], list[int]] = defaultdict(list)
    for i, (fx, fy) in enumerate(fxy):
        buckets[(math.floor(fx / 2.0), math.floor(fy / 2.0))].append(i)

    pair_fails: list[PairFailure] = []
    seen: set[tuple[int, int]] = set()
    for i in sorted(active_set):
        fx, fy = fxy[i]
        gx, gy = math.floor(fx / 2.0), math.floor(fy / 2.0)
        for dc in (-1, 0, 1):
            for dr in (-1, 0, 1):
                for j in buckets.get((gx + dc, gy + dr), ()):
                    if j == i:
                        continue
                    key = (i, j) if i < j else (j, i)
                    if key in seen:
                        continue
                    seen.add(key)
                    dx = fxy[j][0] - fx
                    dy = fxy[j][1] - fy
                    if dx * dx + dy * dy > 2.2:
                        continue
                    gap, normal, reach = _exact_gap_and_normal(
                        centers[key[0]], rots[key[0]], centers[key[1]], rots[key[1]], field
                    )
                    if scalars.compare(gap, zero) < 0:
                        pair_fails.append((key[0], key[1], gap, normal, reach))
    return wall_fails, pair_fails


# --------------------------------------------------------------------------------------
# Kept contacts & LP construction helpers
# --------------------------------------------------------------------------------------


def _build_kept_rows(ctx: _ProblemContext, a_map: Mapping[int, int]) -> list[KeptRow]:
    """Build linear inequalities preserving every witness house and stage contact."""
    rows: list[KeptRow] = []
    id_idx = ctx.contacts.id_to_index
    xs, ys, rots_f, side = ctx.xs, ctx.ys, ctx.rots_f, ctx.side_f

    for i, found in enumerate(ctx.contacts.house):
        if i not in a_map:
            continue
        ki = a_map[i]
        for contact in found:
            if contact.other in WALL_FACES:
                ax, high = WALL_FACES[contact.other]
                start = xs[i] if ax == 0 else ys[i]
                if high:
                    bound = max(side - 0.5 - start, HOUSE_EPS)
                    rows.append(({2 * ki + ax: 1.0}, side - 0.5 - bound, math.inf))
                else:
                    bound = max(start - 0.5, HOUSE_EPS)
                    rows.append(({2 * ki + ax: 1.0}, -math.inf, 0.5 + bound))
                continue
            j = id_idx[contact.other]
            if j < i or j not in a_map:
                continue
            kj = a_map[j]
            dx, dy = xs[j] - xs[i], ys[j] - ys[i]
            if abs(dx) >= abs(dy):
                sgn = 1.0 if dx >= 0.0 else -1.0
                gap = max(abs(abs(dx) - 1.0), HOUSE_EPS)
                shift = max(abs(dy), HOUSE_EPS)
                rows.append(({2 * kj: sgn, 2 * ki: -sgn}, 1.0 - gap, 1.0 + gap))
                rows.append(({2 * kj + 1: 1.0, 2 * ki + 1: -1.0}, -shift, shift))
            else:
                sgn = 1.0 if dy >= 0.0 else -1.0
                gap = max(abs(abs(dy) - 1.0), HOUSE_EPS)
                shift = max(abs(dx), HOUSE_EPS)
                rows.append(({2 * kj + 1: sgn, 2 * ki + 1: -sgn}, 1.0 - gap, 1.0 + gap))
                rows.append(({2 * kj: 1.0, 2 * ki: -1.0}, -shift, shift))

    for i, found in enumerate(ctx.contacts.stage):
        for contact in found:
            if contact.other in WALL_FACES:
                if i not in a_map:
                    continue
                ki = a_map[i]
                ax, high = WALL_FACES[contact.other]
                start = xs[i] if ax == 0 else ys[i]
                center = side - 0.5 if high else 0.5
                bound = max(abs(start - center), STAGE_MARGIN)
                rows.append(({2 * ki + ax: 1.0}, center - bound, center + bound))
                continue
            j = id_idx[contact.other]
            if j < i:
                continue
            in_i, in_j = i in a_map, j in a_map
            if not in_i and not in_j:
                continue
            ri = (1.0, 0.0) if in_i else rots_f[i]
            u = ri
            v = (-ri[1], ri[0])
            dx, dy = xs[j] - xs[i], ys[j] - ys[i]
            along = u[0] * dx + u[1] * dy
            across = v[0] * dx + v[1] * dy
            if abs(abs(across) - 1.0) < abs(abs(along) - 1.0):
                u, v, along, across = v, u, across, along
            sgn = 1.0 if along >= 0.0 else -1.0
            al = (sgn * u[0], sgn * u[1])
            reach = max(abs(abs(along) - 1.0), STAGE_MARGIN)
            shift = max(abs(across), STAGE_MARGIN)
            for vec, lo_v, hi_v in ((al, 1.0 - reach, 1.0 + reach), (v, -shift, shift)):
                coeffs: dict[int, float] = {}
                const = 0.0
                if in_j:
                    kj = a_map[j]
                    if vec[0] != 0.0:
                        coeffs[2 * kj] = vec[0]
                    if vec[1] != 0.0:
                        coeffs[2 * kj + 1] = vec[1]
                else:
                    const += vec[0] * xs[j] + vec[1] * ys[j]
                if in_i:
                    ki = a_map[i]
                    if vec[0] != 0.0:
                        coeffs[2 * ki] = -vec[0]
                    if vec[1] != 0.0:
                        coeffs[2 * ki + 1] = -vec[1]
                else:
                    const -= vec[0] * xs[i] + vec[1] * ys[i]
                if coeffs:
                    rows.append((coeffs, lo_v - const, hi_v - const))
    return rows


def _solve_lp(
    c: np.ndarray,
    a_ub: csr_array,
    b_ub: np.ndarray,
    bounds: Sequence[tuple[float, float | None]],
    *,
    deadline: float,
    primal_tol: float | None = None,
) -> Any:
    """Solve one LP with HiGHS, retrying with presolve=False if numerical trouble occurs."""
    remaining = max(0.05, deadline - time.perf_counter())
    base_opts: dict[str, Any] = {"time_limit": remaining}
    if primal_tol is not None:
        base_opts["primal_feasibility_tolerance"] = primal_tol
    res = linprog(c, A_ub=a_ub, b_ub=b_ub, bounds=bounds, method="highs", options=base_opts)
    if res.x is None:
        retry_opts = {**base_opts, "presolve": False}
        res = linprog(
            c, A_ub=a_ub, b_ub=b_ub, bounds=bounds, method="highs", options=retry_opts
        )
    return res


def _build_separation_rows(
    ctx: _ProblemContext,
    axis_idx: Sequence[int],
    a_map: Mapping[int, int],
    kept_rows: Sequence[KeptRow],
) -> tuple[list[int], list[int], list[float], list[float], list[tuple[int, ...]]]:
    """Assemble separation + kept-contact upper-bound rows over the `2*M` axis coordinates."""
    a_r: list[int] = []
    a_c: list[int] = []
    a_v: list[float] = []
    b_u: list[float] = []
    row_sq: list[tuple[int, ...]] = []
    ridx = 0
    xs, ys, rots_f = ctx.xs, ctx.ys, ctx.rots_f

    for i, j in ctx.nearby:
        in_i = i in a_map
        in_j = j in a_map
        if not in_i and not in_j:
            continue
        if in_i and in_j:
            ki, kj = a_map[i], a_map[j]
            _gap, nx, ny, reach = _best_normal_float(
                (1.0, 0.0), (1.0, 0.0), xs[j] - xs[i], ys[j] - ys[i]
            )
            if nx != 0.0:
                a_r.extend((ridx, ridx))
                a_c.extend((2 * ki, 2 * kj))
                a_v.extend((nx, -nx))
            if ny != 0.0:
                a_r.extend((ridx, ridx))
                a_c.extend((2 * ki + 1, 2 * kj + 1))
                a_v.extend((ny, -ny))
            b_u.append(-reach)
            row_sq.append((i, j))
            ridx += 1
        else:
            a_sq, t_sq = (i, j) if in_i else (j, i)
            ka = a_map[a_sq]
            _gap, nx, ny, reach = _best_normal_float(
                (1.0, 0.0), rots_f[t_sq], xs[t_sq] - xs[a_sq], ys[t_sq] - ys[a_sq]
            )
            rhs = nx * xs[t_sq] + ny * ys[t_sq] - reach
            if nx != 0.0:
                a_r.append(ridx)
                a_c.append(2 * ka)
                a_v.append(nx)
            if ny != 0.0:
                a_r.append(ridx)
                a_c.append(2 * ka + 1)
                a_v.append(ny)
            b_u.append(rhs)
            row_sq.append((a_sq, t_sq))
            ridx += 1

    for coeffs, lo_v, hi_v in kept_rows:
        sqs = tuple(sorted({axis_idx[col // 2] for col in coeffs}))
        if math.isfinite(hi_v):
            for col, val in coeffs.items():
                a_r.append(ridx)
                a_c.append(col)
                a_v.append(val)
            b_u.append(hi_v)
            row_sq.append(sqs)
            ridx += 1
        if math.isfinite(lo_v):
            for col, val in coeffs.items():
                a_r.append(ridx)
                a_c.append(col)
                a_v.append(-val)
            b_u.append(-lo_v)
            row_sq.append(sqs)
            ridx += 1

    return a_r, a_c, a_v, b_u, row_sq


def _axis_bounds(ctx: _ProblemContext, axis_idx: Sequence[int]) -> list[tuple[float, float]]:
    bounds: list[tuple[float, float]] = []
    for sq in axis_idx:
        lo_x = max(0.5, ctx.xs[sq] - ctx.trust)
        hi_x = min(ctx.side_f - 0.5, ctx.xs[sq] + ctx.trust)
        lo_y = max(0.5, ctx.ys[sq] - ctx.trust)
        hi_y = min(ctx.side_f - 0.5, ctx.ys[sq] + ctx.trust)
        if lo_x > hi_x:
            mid = min(max(ctx.xs[sq], 0.5), ctx.side_f - 0.5)
            lo_x = hi_x = mid
        if lo_y > hi_y:
            mid = min(max(ctx.ys[sq], 0.5), ctx.side_f - 0.5)
            lo_y = hi_y = mid
        bounds.append((lo_x, hi_x))
        bounds.append((lo_y, hi_y))
    return bounds


# --------------------------------------------------------------------------------------
# Phase 1: Feasible near-axis straightening
# --------------------------------------------------------------------------------------


def _choose_feasible_snapped(ctx: _ProblemContext, held_pose: set[int]) -> _FeasibleAxisSet:
    """Prune wedged near-axis squares via elastic L1 LP until the rest are feasible."""
    snapped = (ctx.cand_axis - held_pose) | (ctx.exact_axis_set - held_pose)
    near_rad_deg = math.degrees(HOUSE_RULE.angle_tolerance)

    for _round in range(MAX_STRAIGHTEN_ROUNDS):
        axis_idx = sorted(snapped)
        a_map = {sq: k for k, sq in enumerate(axis_idx)}
        m = len(axis_idx)
        kept_rows = _build_kept_rows(ctx, a_map)
        a_r, a_c, a_v, b_u, row_sq = _build_separation_rows(ctx, axis_idx, a_map, kept_rows)
        bounds = _axis_bounds(ctx, axis_idx)
        ridx = len(b_u)
        if m == 0 or ridx == 0 or time.perf_counter() >= ctx.deadline:
            return _FeasibleAxisSet(
                snapped, axis_idx, a_map, kept_rows, a_r, a_c, a_v, b_u, bounds
            )

        c_el = np.zeros(2 * m + ridx)
        c_el[2 * m :] = 1.0
        a_el = csr_array(
            (
                a_v + [-1.0] * ridx,
                (a_r + list(range(ridx)), a_c + list(range(2 * m, 2 * m + ridx))),
            ),
            shape=(ridx, 2 * m + ridx),
        )
        res = _solve_lp(
            c_el,
            a_el,
            np.array(b_u, dtype=float),
            [*bounds, *[(0.0, None)] * ridx],
            deadline=ctx.deadline,
        )
        if res.x is None:
            return _FeasibleAxisSet(
                snapped, axis_idx, a_map, kept_rows, a_r, a_c, a_v, b_u, bounds
            )
        bad_rows = [r for r, val in enumerate(res.x[2 * m :]) if val > 1e-10]
        if not bad_rows:
            return _FeasibleAxisSet(
                snapped, axis_idx, a_map, kept_rows, a_r, a_c, a_v, b_u, bounds
            )

        droppable: set[int] = set()
        cluster_adj: dict[int, set[int]] = defaultdict(set)
        for r in bad_rows:
            sq_in_row = [s for s in row_sq[r] if s in snapped and s not in ctx.exact_axis_set]
            for s in sq_in_row:
                droppable.add(s)
            if len(sq_in_row) >= 2:
                first = sq_in_row[0]
                for other in sq_in_row[1:]:
                    cluster_adj[first].add(other)
                    cluster_adj[other].add(first)

        if not droppable:
            axis_bad = {s for r in bad_rows for s in row_sq[r] if s in snapped}
            if not axis_bad:
                return _FeasibleAxisSet(
                    snapped, axis_idx, a_map, kept_rows, a_r, a_c, a_v, b_u, bounds
                )
            snapped -= axis_bad
            continue

        visited: set[int] = set()
        to_drop: set[int] = set()
        for seed in sorted(droppable):
            if seed in visited:
                continue
            comp: list[int] = []
            queue: deque[int] = deque([seed])
            visited.add(seed)
            while queue:
                u = queue.popleft()
                comp.append(u)
                for v in cluster_adj[u]:
                    if v not in visited:
                        visited.add(v)
                        queue.append(v)
            worst = max(comp, key=lambda s: ctx.tilts[s])
            to_drop.add(worst)
            if ctx.tilts[worst] > near_rad_deg:
                hq: deque[int] = deque([worst])
                while hq:
                    u = hq.popleft()
                    for v in ctx.contacts.house_adj.get(u, ()):
                        if v in snapped and v not in to_drop and ctx.tilts[v] > near_rad_deg:
                            to_drop.add(v)
                            hq.append(v)
        snapped -= to_drop

    axis_idx = sorted(snapped)
    a_map = {sq: k for k, sq in enumerate(axis_idx)}
    kept_rows = _build_kept_rows(ctx, a_map)
    a_r, a_c, a_v, b_u, _ = _build_separation_rows(ctx, axis_idx, a_map, kept_rows)
    bounds = _axis_bounds(ctx, axis_idx)
    return _FeasibleAxisSet(snapped, axis_idx, a_map, kept_rows, a_r, a_c, a_v, b_u, bounds)


# --------------------------------------------------------------------------------------
# Phase 2: IRL1 continuous LP contact discovery
# --------------------------------------------------------------------------------------


def _run_irl1_lp(
    ctx: _ProblemContext, feasible: _FeasibleAxisSet
) -> tuple[np.ndarray | None, list[tuple[int, int, int, int]]]:
    """Run four-round iteratively reweighted L1 LP to discover exact zero-residual contacts."""
    m = len(feasible.axis_idx)
    if m == 0:
        return np.zeros(0), []

    xs, ys, side, trust = ctx.xs, ctx.ys, ctx.side_f, ctx.trust
    a_map = feasible.a_map
    edge_tol = max(0.12, min(0.35, trust))
    edges: list[tuple[int, int, int, int]] = []
    for i, j in ctx.nearby:
        if i not in a_map or j not in a_map:
            continue
        dx = xs[j] - xs[i]
        dy = ys[j] - ys[i]
        if abs(dx) > 1.0 + edge_tol or abs(dy) > 1.0 + edge_tol:
            continue
        ki, kj = a_map[i], a_map[j]
        if abs(abs(dx) - 1.0) <= edge_tol and abs(dy) <= edge_tol:
            edges.append((ki, kj, 1, 0) if dx > 0.0 else (kj, ki, 1, 0))
        elif abs(abs(dy) - 1.0) <= edge_tol and abs(dx) <= edge_tol:
            edges.append((ki, kj, 0, 1) if dy > 0.0 else (kj, ki, 0, 1))

    walls: list[tuple[int, int, bool]] = []
    for k, sq in enumerate(feasible.axis_idx):
        if xs[sq] - 0.5 <= trust:
            walls.append((k, 0, False))
        if side - 0.5 - xs[sq] <= trust:
            walls.append((k, 0, True))
        if ys[sq] - 0.5 <= trust:
            walls.append((k, 1, False))
        if side - 0.5 - ys[sq] <= trust:
            walls.append((k, 1, True))

    n_edges = len(edges)
    ar = list(feasible.a_r)
    ac = list(feasible.a_c)
    av = list(feasible.a_v)
    bu = list(feasible.b_u)
    ri = len(bu)

    for e_idx, (ki, kj, sx, _sy) in enumerate(edges):
        g_col = 2 * m + 2 * e_idx
        s_col = 2 * m + 2 * e_idx + 1
        if sx == 1:
            ar.extend((ri, ri, ri))
            ac.extend((2 * kj, 2 * ki, g_col))
            av.extend((1.0, -1.0, -1.0))
            bu.append(1.0)
            ri += 1
            ar.extend((ri, ri, ri))
            ac.extend((2 * ki, 2 * kj, g_col))
            av.extend((1.0, -1.0, -1.0))
            bu.append(-1.0)
            ri += 1
            ar.extend((ri, ri, ri))
            ac.extend((2 * kj + 1, 2 * ki + 1, s_col))
            av.extend((1.0, -1.0, -1.0))
            bu.append(0.0)
            ri += 1
            ar.extend((ri, ri, ri))
            ac.extend((2 * ki + 1, 2 * kj + 1, s_col))
            av.extend((1.0, -1.0, -1.0))
            bu.append(0.0)
            ri += 1
        else:
            ar.extend((ri, ri, ri))
            ac.extend((2 * kj + 1, 2 * ki + 1, g_col))
            av.extend((1.0, -1.0, -1.0))
            bu.append(1.0)
            ri += 1
            ar.extend((ri, ri, ri))
            ac.extend((2 * ki + 1, 2 * kj + 1, g_col))
            av.extend((1.0, -1.0, -1.0))
            bu.append(-1.0)
            ri += 1
            ar.extend((ri, ri, ri))
            ac.extend((2 * kj, 2 * ki, s_col))
            av.extend((1.0, -1.0, -1.0))
            bu.append(0.0)
            ri += 1
            ar.extend((ri, ri, ri))
            ac.extend((2 * ki, 2 * kj, s_col))
            av.extend((1.0, -1.0, -1.0))
            bu.append(0.0)
            ri += 1

    move_base = 2 * m + 2 * n_edges
    total_cols = move_base + 2 * m
    for k, sq in enumerate(feasible.axis_idx):
        for ax, start in ((0, xs[sq]), (1, ys[sq])):
            col = 2 * k + ax
            m_col = move_base + col
            ar.extend((ri, ri))
            ac.extend((col, m_col))
            av.extend((1.0, -1.0))
            bu.append(start)
            ri += 1
            ar.extend((ri, ri))
            ac.extend((col, m_col))
            av.extend((-1.0, -1.0))
            bu.append(-start)
            ri += 1

    a_mat = csr_array((av, (ar, ac)), shape=(ri, total_cols))
    b_arr = np.array(bu, dtype=float)
    full_bounds: list[tuple[float, float | None]] = [
        *feasible.bounds,
        *[(0.0, None)] * (2 * n_edges + 2 * m),
    ]

    w_edge = np.ones(n_edges)
    w_wall = np.ones(len(walls))
    sol_x: np.ndarray | None = None
    deltas = (1e-2, 1e-3, 1e-4, 1e-4)

    for rnd, delta in enumerate(deltas):
        if time.perf_counter() >= ctx.deadline and sol_x is not None:
            break
        c = np.zeros(total_cols)
        for e_idx in range(n_edges):
            c[2 * m + 2 * e_idx] = w_edge[e_idx]
            c[2 * m + 2 * e_idx + 1] = w_edge[e_idx]
        for w_idx, (k, ax, is_high) in enumerate(walls):
            c[2 * k + ax] += (-w_wall[w_idx] if is_high else w_wall[w_idx]) * 0.5
        c[move_base:] = 1e-4 if rnd == 0 else 1e-3
        res = _solve_lp(c, a_mat, b_arr, full_bounds, deadline=ctx.deadline)
        if res.x is None:
            break
        sol_x = res.x
        assert sol_x is not None
        for e_idx in range(n_edges):
            err = float(sol_x[2 * m + 2 * e_idx] + sol_x[2 * m + 2 * e_idx + 1])
            w_edge[e_idx] = min(1e4, 1.0 / (err + delta))
        for w_idx, (k, ax, is_high) in enumerate(walls):
            val = float(sol_x[2 * k + ax])
            err = (side - 0.5 - val) if is_high else (val - 0.5)
            w_wall[w_idx] = min(1e4, 1.0 / (max(0.0, err) + delta))

    return sol_x, edges


# --------------------------------------------------------------------------------------
# Phase 3: 1D X/Y-lattice group decomposition
# --------------------------------------------------------------------------------------


def _build_1d_groups(
    m: int,
    sol_axis: Sequence[float],
    eq_edges: Sequence[tuple[int, int, int, float]],
    side: float,
    *,
    max_spread: float = 1e-6,
) -> list[dict[int, int]]:
    """Build consistent 1D integer-offset groups via Kruskal merge with spread & box guards."""
    comp_of: list[int] = list(range(m))
    members: dict[int, dict[int, int]] = {k: {k: 0} for k in range(m)}

    for raw_ki, raw_kj, raw_delta, _err in sorted(eq_edges, key=lambda item: item[3]):
        ki, kj, delta = raw_ki, raw_kj, raw_delta
        ci = comp_of[ki]
        cj = comp_of[kj]
        if ci == cj:
            continue
        if len(members[ci]) < len(members[cj]):
            ki, kj = kj, ki
            ci, cj = cj, ci
            delta = -delta
        base_shift = members[ci][ki] + delta - members[cj][kj]
        origins: list[float] = []
        min_off = 10**9
        max_off = -(10**9)
        for node, off in members[ci].items():
            origins.append(sol_axis[node] - off)
            min_off = min(min_off, off)
            max_off = max(max_off, off)
        for node, off in members[cj].items():
            shifted = off + base_shift
            origins.append(sol_axis[node] - shifted)
            min_off = min(min_off, shifted)
            max_off = max(max_off, shifted)
        if max(origins) - min(origins) > max_spread:
            continue
        if (max_off - min_off + 1) > side + 1e-9:
            continue
        for node, off in members[cj].items():
            members[ci][node] = off + base_shift
            comp_of[node] = ci
        del members[cj]

    return [members[cid] for cid in sorted(members)]


def _finalize_group_state(
    xgroups: list[dict[int, int]],
    ygroups: list[dict[int, int]],
    x_ref: Sequence[float],
    y_ref: Sequence[float],
    ctx: _ProblemContext,
    *,
    unpinned_x: Collection[int] = (),
    unpinned_y: Collection[int] = (),
) -> _GroupState:
    half = _to_scalar(HALF, ctx.field)
    unpin_x_set = set(unpinned_x)
    unpin_y_set = set(unpinned_y)

    kx_grp: dict[int, int] = {}
    kx_off: dict[int, int] = {}
    x_lo: list[scalars.Scalar] = []
    x_hi: list[scalars.Scalar] = []
    x_pin: list[scalars.Scalar | None] = []
    for p, offs in enumerate(xgroups):
        for k, u in offs.items():
            kx_grp[k] = p
            kx_off[k] = u
        minu = min(offs.values())
        maxu = max(offs.values())
        lo_q = _scalar_sub(half, minu)
        hi_q = _scalar_sub(_scalar_sub(ctx.side_exact, half), maxu)
        x_lo.append(lo_q)
        x_hi.append(hi_q)
        if unpin_x_set.intersection(offs):
            x_pin.append(None)
        else:
            ox = float(np.median([x_ref[k] - u for k, u in offs.items()]))
            if abs(ox - float(lo_q)) < 1e-7:
                x_pin.append(lo_q)
            elif abs(ox - float(hi_q)) < 1e-7:
                x_pin.append(hi_q)
            else:
                x_pin.append(None)

    ky_grp: dict[int, int] = {}
    ky_off: dict[int, int] = {}
    y_lo: list[scalars.Scalar] = []
    y_hi: list[scalars.Scalar] = []
    y_pin: list[scalars.Scalar | None] = []
    for q, offs in enumerate(ygroups):
        for k, v in offs.items():
            ky_grp[k] = q
            ky_off[k] = v
        minv = min(offs.values())
        maxv = max(offs.values())
        lo_q = _scalar_sub(half, minv)
        hi_q = _scalar_sub(_scalar_sub(ctx.side_exact, half), maxv)
        y_lo.append(lo_q)
        y_hi.append(hi_q)
        if unpin_y_set.intersection(offs):
            y_pin.append(None)
        else:
            oy = float(np.median([y_ref[k] - v for k, v in offs.items()]))
            if abs(oy - float(lo_q)) < 1e-7:
                y_pin.append(lo_q)
            elif abs(oy - float(hi_q)) < 1e-7:
                y_pin.append(hi_q)
            else:
                y_pin.append(None)

    return _GroupState(
        xgroups=xgroups,
        ygroups=ygroups,
        kx_grp=kx_grp,
        kx_off=kx_off,
        ky_grp=ky_grp,
        ky_off=ky_off,
        x_lo=x_lo,
        x_hi=x_hi,
        y_lo=y_lo,
        y_hi=y_hi,
        x_pin=x_pin,
        y_pin=y_pin,
    )


def _extract_group_state(
    m: int,
    sol_x: np.ndarray,
    edges: Sequence[tuple[int, int, int, int]],
    ctx: _ProblemContext,
) -> _GroupState:
    """Decompose the IRL1 pose into 1D X-groups, 1D Y-groups, bounds, and wall pins."""
    x_sol = [float(sol_x[2 * k]) for k in range(m)]
    y_sol = [float(sol_x[2 * k + 1]) for k in range(m)]

    x_eq: list[tuple[int, int, int, float]] = []
    y_eq: list[tuple[int, int, int, float]] = []
    for e_idx, (ki, kj, sx, _sy) in enumerate(edges):
        g_err = float(sol_x[2 * m + 2 * e_idx])
        s_err = float(sol_x[2 * m + 2 * e_idx + 1])
        if g_err < 1e-7 and s_err < 1e-7:
            if sx == 1:
                x_eq.append((ki, kj, 1, g_err))
                y_eq.append((ki, kj, 0, s_err))
            else:
                y_eq.append((ki, kj, 1, g_err))
                x_eq.append((ki, kj, 0, s_err))

    sbuckets: dict[tuple[int, int], list[int]] = defaultdict(list)
    for k in range(m):
        sbuckets[(math.floor(x_sol[k] / 2.0), math.floor(y_sol[k] / 2.0))].append(k)
    for k in range(m):
        xk, yk = x_sol[k], y_sol[k]
        gx, gy = math.floor(xk / 2.0), math.floor(yk / 2.0)
        for dc in (-1, 0, 1):
            for dr in (-1, 0, 1):
                for j in sbuckets.get((gx + dc, gy + dr), ()):
                    if j <= k:
                        continue
                    dx = x_sol[j] - xk
                    dy = y_sol[j] - yk
                    if abs(abs(dx) - 1.0) < 1e-7 and abs(dy) < 1.0 - 1e-5:
                        x_eq.append((k, j, 1 if dx > 0.0 else -1, abs(abs(dx) - 1.0)))
                    elif abs(abs(dy) - 1.0) < 1e-7 and abs(dx) < 1.0 - 1e-5:
                        y_eq.append((k, j, 1 if dy > 0.0 else -1, abs(abs(dy) - 1.0)))

    xgroups = _build_1d_groups(m, x_sol, x_eq, ctx.side_f)
    ygroups = _build_1d_groups(m, y_sol, y_eq, ctx.side_f)
    return _finalize_group_state(xgroups, ygroups, x_sol, y_sol, ctx)


def _split_seam_in_group(
    state: _GroupState,
    axis: int,
    group_id: int,
    split_cut: int,
    *,
    x_ref: Sequence[float],
    y_ref: Sequence[float],
    ctx: _ProblemContext,
    unpinned_x: Collection[int],
    unpinned_y: Collection[int],
) -> _GroupState:
    """Split one 1D group along offset seam `off <= split_cut` vs `off > split_cut`."""
    groups = state.xgroups if axis == 0 else state.ygroups
    target = groups[group_id]
    low_part = {k: off for k, off in target.items() if off <= split_cut}
    high_part = {k: off for k, off in target.items() if off > split_cut}
    if not low_part or not high_part:
        return state
    rebuilt = [
        *(dict(g) for idx, g in enumerate(groups) if idx != group_id),
        low_part,
        high_part,
    ]
    new_x = rebuilt if axis == 0 else [dict(g) for g in state.xgroups]
    new_y = rebuilt if axis == 1 else [dict(g) for g in state.ygroups]
    return _finalize_group_state(
        new_x,
        new_y,
        x_ref,
        y_ref,
        ctx,
        unpinned_x=unpinned_x,
        unpinned_y=unpinned_y,
    )


def _split_square_from_groups(
    state: _GroupState,
    k: int,
    *,
    x_ref: Sequence[float],
    y_ref: Sequence[float],
    ctx: _ProblemContext,
    unpinned_x: Collection[int],
    unpinned_y: Collection[int],
) -> _GroupState:
    """Split axis square `k` out of its X-group and Y-group while preserving unpinned walls."""
    new_x: list[dict[int, int]] = []
    for offs in state.xgroups:
        if k in offs and len(offs) > 1:
            new_x.append({node: u for node, u in offs.items() if node != k})
            new_x.append({k: 0})
        else:
            new_x.append(dict(offs))
    new_y: list[dict[int, int]] = []
    for offs in state.ygroups:
        if k in offs and len(offs) > 1:
            new_y.append({node: v for node, v in offs.items() if node != k})
            new_y.append({k: 0})
        else:
            new_y.append(dict(offs))
    return _finalize_group_state(
        new_x,
        new_y,
        x_ref,
        y_ref,
        ctx,
        unpinned_x=unpinned_x,
        unpinned_y=unpinned_y,
    )


# --------------------------------------------------------------------------------------
# Phase 4: Tiny (P + Q)-var group LP + exact realization + exact repair loop
# --------------------------------------------------------------------------------------


def _solve_group_lp(
    ctx: _ProblemContext,
    feasible: _FeasibleAxisSet,
    state: _GroupState,
    extra_cuts: Sequence[tuple[dict[int, float], float]],
    *,
    reverted: Collection[int] = (),
) -> tuple[bool, list[float], list[float], float]:
    """Solve the `(P + Q)`-var group LP maximizing per-group clearance `t_g in [0, 1e-4]`."""
    n_x = len(state.xgroups)
    n_y = len(state.ygroups)
    nv = n_x + n_y
    if nv == 0:
        return True, [], [], 0.0

    gr: list[int] = []
    gc: list[int] = []
    gv: list[float] = []
    gb: list[float] = []
    gri = 0
    rev_set = set(reverted)
    a_map = {sq: k for sq, k in feasible.a_map.items() if sq not in rev_set}
    xs, ys, rots_f = ctx.xs, ctx.ys, ctx.rots_f

    for i, j in ctx.nearby:
        in_i = i in a_map
        in_j = j in a_map
        if not in_i and not in_j:
            continue
        if in_i and in_j:
            ki, kj = a_map[i], a_map[j]
            pi, ui = state.kx_grp[ki], state.kx_off[ki]
            pj, uj = state.kx_grp[kj], state.kx_off[kj]
            qi, vi = state.ky_grp[ki], state.ky_off[ki]
            qj, vj = state.ky_grp[kj], state.ky_off[kj]
            if pi == pj and abs(uj - ui) >= 1:
                continue
            if qi == qj and abs(vj - vi) >= 1:
                continue
            _gap, nx, ny, reach = _best_normal_float(
                (1.0, 0.0), (1.0, 0.0), xs[j] - xs[i], ys[j] - ys[i]
            )
            rhs = nx * (uj - ui) + ny * (vj - vi) - reach
            if nx != 0.0:
                gr.extend((gri, gri, gri, gri))
                gc.extend((pi, pj, nv + pi, nv + pj))
                gv.extend((nx, -nx, 0.5, 0.5))
            if ny != 0.0:
                gr.extend((gri, gri, gri, gri))
                gc.extend((n_x + qi, n_x + qj, nv + n_x + qi, nv + n_x + qj))
                gv.extend((ny, -ny, 0.5, 0.5))
            gb.append(rhs)
            gri += 1
        else:
            a_sq, t_sq = (i, j) if in_i else (j, i)
            ka = a_map[a_sq]
            p, u = state.kx_grp[ka], state.kx_off[ka]
            q, v = state.ky_grp[ka], state.ky_off[ka]
            _gap, nx, ny, reach = _best_normal_float(
                (1.0, 0.0), rots_f[t_sq], xs[t_sq] - xs[a_sq], ys[t_sq] - ys[a_sq]
            )
            rhs = nx * (xs[t_sq] - u) + ny * (ys[t_sq] - v) - reach
            if nx != 0.0:
                gr.append(gri)
                gc.append(p)
                gv.append(nx)
            if ny != 0.0:
                gr.append(gri)
                gc.append(n_x + q)
                gv.append(ny)
            gr.extend((gri, gri))
            gc.extend((nv + p, nv + n_x + q))
            gv.extend((0.5, 0.5))
            gb.append(rhs)
            gri += 1

    for coeffs, lo_v, hi_v in feasible.kept_rows:
        g_c: dict[int, float] = defaultdict(float)
        const = 0.0
        for col, val in coeffs.items():
            k = col // 2
            ax = col % 2
            sq = feasible.axis_idx[k]
            if sq in rev_set:
                const += val * (xs[sq] if ax == 0 else ys[sq])
                continue
            if ax == 0:
                g_c[state.kx_grp[k]] += val
                const += val * state.kx_off[k]
            else:
                g_c[n_x + state.ky_grp[k]] += val
                const += val * state.ky_off[k]
        cleaned = {c: v for c, v in g_c.items() if abs(v) > 1e-14}
        if not cleaned:
            continue
        if math.isfinite(hi_v):
            for c_idx, val in cleaned.items():
                gr.append(gri)
                gc.append(c_idx)
                gv.append(val)
            gb.append(hi_v - const)
            gri += 1
        if math.isfinite(lo_v):
            for c_idx, val in cleaned.items():
                gr.append(gri)
                gc.append(c_idx)
                gv.append(-val)
            gb.append(-(lo_v - const))
            gri += 1

    for cut_c, cut_rhs in extra_cuts:
        for c_idx, val in cut_c.items():
            gr.append(gri)
            gc.append(c_idx)
            gv.append(val)
        gb.append(cut_rhs)
        gri += 1

    g_bounds: list[tuple[float, float | None]] = []
    for p in range(n_x):
        pin = state.x_pin[p]
        if pin is not None:
            pf = float(pin)
            g_bounds.append((pf, pf))
        else:
            g_bounds.append((float(state.x_lo[p]), float(state.x_hi[p])))
    for q in range(n_y):
        pin = state.y_pin[q]
        if pin is not None:
            qf = float(pin)
            g_bounds.append((qf, qf))
        else:
            g_bounds.append((float(state.y_lo[q]), float(state.y_hi[q])))
    g_bounds.extend([(0.0, 1e-4)] * nv)

    c_g = np.zeros(2 * nv)
    c_g[nv:] = -1.0
    if gri == 0:
        x_vals = [float(b[0]) for b in g_bounds[:n_x]]
        y_vals = [float(b[0]) for b in g_bounds[n_x:nv]]
        return True, x_vals, y_vals, 1e-4

    a_ub = csr_array((gv, (gr, gc)), shape=(gri, 2 * nv))
    b_ub = np.array(gb, dtype=float)
    base_bounds = g_bounds[:nv]
    # Try strict positive clearance floors above HiGHS's 1e-10 feasibility tolerance so
    # solver noise never turns a 0-slack group into a -1e-10 overlap across neighbors.
    for margin_floor in (1e-8, 1e-9, 2e-10, 0.0):
        trial_bounds = [*base_bounds, *[(margin_floor, 1e-4)] * nv]
        res = _solve_lp(
            c_g,
            a_ub,
            b_ub,
            trial_bounds,
            deadline=ctx.deadline,
            primal_tol=1e-10,
        )
        if res.status == 0 and res.x is not None:
            min_t = float(res.x[nv:].min())
            if min_t < -1e-12:
                continue
            x_vals = [float(res.x[p]) for p in range(n_x)]
            y_vals = [float(res.x[n_x + q]) for q in range(n_y)]
            return True, x_vals, y_vals, min_t
    return False, [], [], -1.0


def _exact_1d_interval_repair(
    axis: int,
    group_id: int,
    state: _GroupState,
    *,
    axis_idx: Sequence[int],
    centers: list[ExactPoint],
    exact_rots: Sequence[ExactRot],
    x_q: list[scalars.Scalar],
    y_q: list[scalars.Scalar],
    field: NumberField | None,
) -> tuple[bool, list[PairFailure], tuple[int, int] | None]:
    """Repair one 1D group coordinate over its exact feasible interval `[L, U]`.

    When `[L, U]` is empty (the group is rigidly pinched between two opposite blockers),
    returns `(False, blocker_pairs, (k_lo, k_hi))` naming both pinching pairs and the
    member indices in the group so the caller can unpin or split the exact seam.
    """
    zero = _scalar_zero(field)
    if axis == 0:
        lo_bound = state.x_lo[group_id]
        hi_bound = state.x_hi[group_id]
        members = state.xgroups[group_id]
        current_f = float(x_q[group_id])
    else:
        lo_bound = state.y_lo[group_id]
        hi_bound = state.y_hi[group_id]
        members = state.ygroups[group_id]
        current_f = float(y_q[group_id])

    member_sqs = {axis_idx[k]: (k, off) for k, off in members.items()}
    fxy = [(float(x), float(y)) for x, y in centers]
    buckets: dict[tuple[int, int], list[int]] = defaultdict(list)
    for idx, (fx, fy) in enumerate(fxy):
        buckets[(math.floor(fx / 2.0), math.floor(fy / 2.0))].append(idx)

    lo_blocker: PairFailure | None = None
    hi_blocker: PairFailure | None = None
    lo_k: int | None = None
    hi_k: int | None = None

    for sq, (k_mem, off) in member_sqs.items():
        fx, fy = fxy[sq]
        gx, gy = math.floor(fx / 2.0), math.floor(fy / 2.0)
        for dc in (-1, 0, 1):
            for dr in (-1, 0, 1):
                for j in buckets.get((gx + dc, gy + dr), ()):
                    if j == sq or j in member_sqs:
                        continue
                    dx_f = fxy[j][0] - fx
                    dy_f = fxy[j][1] - fy
                    if dx_f * dx_f + dy_f * dy_f > 2.25:
                        continue
                    gap, normal, reach = _exact_gap_and_normal(
                        centers[sq], exact_rots[sq], centers[j], exact_rots[j], field
                    )
                    nx, ny = normal
                    coeff = nx if axis == 0 else ny
                    if scalars.compare(coeff, zero) == 0:
                        if scalars.compare(gap, zero) < 0:
                            return False, [(sq, j, gap, normal, reach)], None
                        continue
                    if axis == 0:
                        other_term = _scalar_mul(ny, _scalar_sub(centers[j][1], centers[sq][1]))
                        rhs = _scalar_sub(
                            _scalar_add(
                                _scalar_mul(nx, _scalar_sub(centers[j][0], off)), other_term
                            ),
                            reach,
                        )
                        bound = _scalar_div(rhs, nx)
                    else:
                        other_term = _scalar_mul(nx, _scalar_sub(centers[j][0], centers[sq][0]))
                        rhs = _scalar_sub(
                            _scalar_add(
                                _scalar_mul(ny, _scalar_sub(centers[j][1], off)), other_term
                            ),
                            reach,
                        )
                        bound = _scalar_div(rhs, ny)
                    if scalars.compare(coeff, zero) > 0:
                        if scalars.compare(bound, hi_bound) < 0:
                            hi_bound = bound
                            hi_blocker = (sq, j, gap, normal, reach)
                            hi_k = k_mem
                    elif scalars.compare(bound, lo_bound) > 0:
                        lo_bound = bound
                        lo_blocker = (sq, j, gap, normal, reach)
                        lo_k = k_mem

    if scalars.compare(lo_bound, hi_bound) > 0:
        blockers = [b for b in (lo_blocker, hi_blocker) if b is not None]
        pinch_ks = (lo_k, hi_k) if (lo_k is not None and hi_k is not None) else None
        return False, blockers, pinch_ks

    chosen = _pick_tidy_in_interval(lo_bound, hi_bound, current_f, field)
    if axis == 0:
        x_q[group_id] = chosen
        for k, u in members.items():
            sq = axis_idx[k]
            centers[sq] = (_scalar_add(chosen, u), centers[sq][1])
    else:
        y_q[group_id] = chosen
        for k, v in members.items():
            sq = axis_idx[k]
            centers[sq] = (centers[sq][0], _scalar_add(chosen, v))
    return True, [], None


def _build_exact_centers(
    ctx: _ProblemContext,
    feasible: _FeasibleAxisSet,
    state: _GroupState,
    x_vals: Sequence[float],
    y_vals: Sequence[float],
    *,
    reverted: set[int],
) -> tuple[list[ExactPoint], list[ExactRot], list[scalars.Scalar], list[scalars.Scalar]]:
    n = len(ctx.frame.centers)
    axis_rot: ExactRot = (
        _to_scalar(Fraction(1), ctx.field),
        _to_scalar(Fraction(0), ctx.field),
    )
    xq: list[scalars.Scalar] = []
    for p in range(len(state.xgroups)):
        pin = state.x_pin[p]
        xq.append(
            pin
            if pin is not None
            else _clamp_rational(x_vals[p], state.x_lo[p], state.x_hi[p], ctx.field)
        )
    yq: list[scalars.Scalar] = []
    for q in range(len(state.ygroups)):
        pin = state.y_pin[q]
        yq.append(
            pin
            if pin is not None
            else _clamp_rational(y_vals[q], state.y_lo[q], state.y_hi[q], ctx.field)
        )
    centers: list[ExactPoint] = list(ctx.frame.centers)
    exact_rots: list[ExactRot] = [
        axis_rot if (i in feasible.snapped and i not in reverted) else ctx.frame.rotations[i]
        for i in range(n)
    ]
    for k, sq in enumerate(feasible.axis_idx):
        if sq in reverted:
            continue
        centers[sq] = (
            _scalar_add(xq[state.kx_grp[k]], state.kx_off[k]),
            _scalar_add(yq[state.ky_grp[k]], state.ky_off[k]),
        )
    return centers, exact_rots, xq, yq


def _make_pair_cuts(
    pairs: Sequence[PairFailure],
    state: _GroupState,
    ctx: _ProblemContext,
    feasible: _FeasibleAxisSet,
    *,
    active: set[int],
    unpinned_x: set[int],
    unpinned_y: set[int],
    pad_floor: float,
) -> tuple[bool, list[tuple[dict[int, float], float]], int]:
    """Unpin any blocking walls and build LP cuts for failing/pinching pairs."""
    n_x = len(state.xgroups)
    a_map = feasible.a_map
    unpinned_here = False
    unpinned_count = 0
    cuts: list[tuple[dict[int, float], float]] = []

    def _unpin_x(p_id: int) -> None:
        nonlocal unpinned_here, unpinned_count
        if state.x_pin[p_id] is not None:
            state.x_pin[p_id] = None
            unpinned_x.update(state.xgroups[p_id])
            unpinned_here = True
            unpinned_count += 1

    def _unpin_y(q_id: int) -> None:
        nonlocal unpinned_here, unpinned_count
        if state.y_pin[q_id] is not None:
            state.y_pin[q_id] = None
            unpinned_y.update(state.ygroups[q_id])
            unpinned_here = True
            unpinned_count += 1

    for i, j, gap, normal, reach in pairs:
        nx_f, ny_f = float(normal[0]), float(normal[1])
        gap_mag = max(0.0, -float(gap))
        pad = max(pad_floor, gap_mag * 1.5 + 1e-11)
        if i in active and j in active:
            ki, kj = a_map[i], a_map[j]
            pi, ui = state.kx_grp[ki], state.kx_off[ki]
            pj, uj = state.kx_grp[kj], state.kx_off[kj]
            qi, vi = state.ky_grp[ki], state.ky_off[ki]
            qj, vj = state.ky_grp[kj], state.ky_off[kj]
            if abs(nx_f) >= abs(ny_f):
                _unpin_x(pi)
                _unpin_x(pj)
            else:
                _unpin_y(qi)
                _unpin_y(qj)
            cut: dict[int, float] = {}
            if nx_f != 0.0 and pi != pj:
                cut[pi] = nx_f
                cut[pj] = -nx_f
            if ny_f != 0.0 and qi != qj:
                cut[n_x + qi] = ny_f
                cut[n_x + qj] = -ny_f
            if cut:
                rhs = nx_f * (uj - ui) + ny_f * (vj - vi) - float(reach) - pad
                cuts.append((cut, rhs))
        else:
            a_sq, t_sq = (i, j) if i in active else (j, i)
            sign_at = 1.0 if a_sq == i else -1.0
            anx, any_ = sign_at * nx_f, sign_at * ny_f
            ka = a_map[a_sq]
            p, u = state.kx_grp[ka], state.kx_off[ka]
            q, v = state.ky_grp[ka], state.ky_off[ka]
            if abs(anx) > 1e-9:
                _unpin_x(p)
            if abs(any_) > 1e-9:
                _unpin_y(q)
            cut = {}
            if anx != 0.0:
                cut[p] = anx
            if any_ != 0.0:
                cut[n_x + q] = any_
            if cut:
                rhs = anx * (ctx.xs[t_sq] - u) + any_ * (ctx.ys[t_sq] - v) - float(reach) - pad
                cuts.append((cut, rhs))

    return unpinned_here, cuts, unpinned_count


def _realize_and_repair_exact(
    ctx: _ProblemContext,
    feasible: _FeasibleAxisSet,
    state: _GroupState,
    x_ref: Sequence[float],
    y_ref: Sequence[float],
) -> _ExactSolution:
    """Solve the 1D-group LP, realize exact coordinates, and repair any exact overlaps."""
    extra_cuts: list[tuple[dict[int, float], float]] = []
    reverted: set[int] = set()
    unpinned_x: set[int] = set()
    unpinned_y: set[int] = set()
    repair_rounds = 0
    unpinned_walls = 0
    splits = 0
    exact_1d_fixes = 0

    ok, x_vals, y_vals, min_t = _solve_group_lp(ctx, feasible, state, extra_cuts)
    if not ok:
        for p, offs in enumerate(state.xgroups):
            if state.x_pin[p] is not None:
                state.x_pin[p] = None
                unpinned_x.update(offs)
                unpinned_walls += 1
        for q, offs in enumerate(state.ygroups):
            if state.y_pin[q] is not None:
                state.y_pin[q] = None
                unpinned_y.update(offs)
                unpinned_walls += 1
        ok, x_vals, y_vals, min_t = _solve_group_lp(ctx, feasible, state, extra_cuts)
    if not ok:
        x_vals = [
            float(np.median([x_ref[k] - u for k, u in offs.items()])) for offs in state.xgroups
        ]
        y_vals = [
            float(np.median([y_ref[k] - v for k, v in offs.items()])) for offs in state.ygroups
        ]

    centers, exact_rots, x_q, y_q = _build_exact_centers(
        ctx, feasible, state, x_vals, y_vals, reverted=reverted
    )
    active = feasible.snapped - reverted

    def _stats() -> dict[str, Any]:
        return {
            "repair_rounds": repair_rounds,
            "unpinned_walls": unpinned_walls,
            "splits": splits,
            "exact_1d_fixes": exact_1d_fixes,
            "reverted_squares": len(reverted),
            "min_group_margin": min_t,
        }

    for _round in range(MAX_REPAIR_ROUNDS):
        wall_fails, pair_fails = _fast_exact_check(
            centers, exact_rots, ctx.side_exact, active, ctx.field
        )
        if not wall_fails and not pair_fails:
            return _ExactSolution(
                ok=True,
                centers=centers,
                exact_rots=exact_rots,
                active=active,
                state=state,
                stats=_stats(),
            )
        repair_rounds += 1
        if time.perf_counter() >= ctx.deadline:
            break

        # Step A: Exact 1D feasible-interval repair on failing non-pinned group coordinates.
        did_1d = False
        repaired_groups: set[tuple[int, int]] = set()
        pinch_blockers: list[PairFailure] = []
        pinch_seams: list[tuple[int, int, int, int]] = []
        for i, j, _gap, normal, _reach in pair_fails:
            nx_f, ny_f = abs(float(normal[0])), abs(float(normal[1]))
            axis_order = (0, 1) if nx_f >= ny_f else (1, 0)
            for sq in (i, j):
                if sq not in active:
                    continue
                k = feasible.a_map[sq]
                for ax in axis_order:
                    gid = state.kx_grp[k] if ax == 0 else state.ky_grp[k]
                    is_pinned = (state.x_pin[gid] if ax == 0 else state.y_pin[gid]) is not None
                    if is_pinned or (ax, gid) in repaired_groups:
                        continue
                    repaired_groups.add((ax, gid))
                    fixed, blockers, pinch_ks = _exact_1d_interval_repair(
                        ax,
                        gid,
                        state,
                        axis_idx=feasible.axis_idx,
                        centers=centers,
                        exact_rots=exact_rots,
                        x_q=x_q,
                        y_q=y_q,
                        field=ctx.field,
                    )
                    if fixed:
                        exact_1d_fixes += 1
                        did_1d = True
                        break
                    pinch_blockers.extend(blockers)
                    if pinch_ks is not None:
                        pinch_seams.append((ax, gid, pinch_ks[0], pinch_ks[1]))
        if did_1d:
            wf2, pf2 = _fast_exact_check(centers, exact_rots, ctx.side_exact, active, ctx.field)
            if not wf2 and not pf2:
                return _ExactSolution(
                    ok=True,
                    centers=centers,
                    exact_rots=exact_rots,
                    active=active,
                    state=state,
                    stats=_stats(),
                )
            wall_fails, pair_fails = wf2, pf2

        # Step B: Unpin blocking walls (including pinch blockers) and add LP cuts.
        all_pairs = [*pair_fails, *pinch_blockers]
        unpinned_here, wide_cuts, n_unpin = _make_pair_cuts(
            all_pairs,
            state,
            ctx,
            feasible,
            active=active,
            unpinned_x=unpinned_x,
            unpinned_y=unpinned_y,
            pad_floor=1e-8,
        )
        unpinned_walls += n_unpin
        solved_cut = False
        if unpinned_here or wide_cuts:
            ok2, x2, y2, min_t2 = _solve_group_lp(
                ctx, feasible, state, extra_cuts + wide_cuts, reverted=reverted
            )
            if ok2:
                extra_cuts = extra_cuts + wide_cuts
                x_vals, y_vals, min_t = x2, y2, min_t2
                solved_cut = True
            else:
                # Retry with tiny exact-grade pad (fits 1e-11 windows) or unpinned walls only.
                _, gentle_cuts, _ = _make_pair_cuts(
                    all_pairs,
                    state,
                    ctx,
                    feasible,
                    active=active,
                    unpinned_x=unpinned_x,
                    unpinned_y=unpinned_y,
                    pad_floor=1e-11,
                )
                ok3, x3, y3, min_t3 = _solve_group_lp(
                    ctx, feasible, state, extra_cuts + gentle_cuts, reverted=reverted
                )
                if ok3:
                    extra_cuts = extra_cuts + gentle_cuts
                    x_vals, y_vals, min_t = x3, y3, min_t3
                    solved_cut = True
                elif unpinned_here:
                    ok4, x4, y4, min_t4 = _solve_group_lp(
                        ctx, feasible, state, extra_cuts, reverted=reverted
                    )
                    if ok4:
                        x_vals, y_vals, min_t = x4, y4, min_t4
                        solved_cut = True
        if solved_cut:
            next_centers, next_rots, next_xq, next_yq = _build_exact_centers(
                ctx, feasible, state, x_vals, y_vals, reverted=reverted
            )
            wf_c, pf_c = _fast_exact_check(
                next_centers, next_rots, ctx.side_exact, active, ctx.field
            )
            old_sig = (len(wall_fails), [(a, b, float(g)) for a, b, g, _, _ in pair_fails])
            new_sig = (len(wf_c), [(a, b, float(g)) for a, b, g, _, _ in pf_c])
            made_progress = (
                (not wf_c and not pf_c)
                or new_sig[0] < old_sig[0]
                or len(new_sig[1]) < len(old_sig[1])
                or (
                    bool(new_sig[1])
                    and bool(old_sig[1])
                    and min(g for _, _, g in new_sig[1])
                    > min(g for _, _, g in old_sig[1]) + 1e-13
                )
            )
            if made_progress or unpinned_here:
                centers, exact_rots, x_q, y_q = next_centers, next_rots, next_xq, next_yq
                continue

        # Step C: Exact seam-split any pinched group, else split an offending square out.
        cur_x_ref = [float(centers[sq][0]) for sq in feasible.axis_idx]
        cur_y_ref = [float(centers[sq][1]) for sq in feasible.axis_idx]
        did_split = False
        for ax, gid, k_lo, k_hi in pinch_seams:
            offs = state.xgroups[gid] if ax == 0 else state.ygroups[gid]
            if k_lo in offs and k_hi in offs and offs[k_lo] != offs[k_hi]:
                lo_off, hi_off = min(offs[k_lo], offs[k_hi]), max(offs[k_lo], offs[k_hi])
                mid_cut = (lo_off + hi_off - 1) // 2
                next_state = _split_seam_in_group(
                    state,
                    ax,
                    gid,
                    mid_cut,
                    x_ref=cur_x_ref,
                    y_ref=cur_y_ref,
                    ctx=ctx,
                    unpinned_x=unpinned_x,
                    unpinned_y=unpinned_y,
                )
                if next_state is not state:
                    state = next_state
                    extra_cuts = []
                    splits += 1
                    did_split = True
                    break

        if not did_split:
            offending: set[int] = set(wall_fails)
            for i, j, _gap, _normal, _reach in pair_fails:
                if i in active:
                    offending.add(i)
                if j in active:
                    offending.add(j)
            for sq in sorted(offending):
                k = feasible.a_map[sq]
                p = state.kx_grp[k]
                q = state.ky_grp[k]
                if len(state.xgroups[p]) > 1 or len(state.ygroups[q]) > 1:
                    state = _split_square_from_groups(
                        state,
                        k,
                        x_ref=cur_x_ref,
                        y_ref=cur_y_ref,
                        ctx=ctx,
                        unpinned_x=unpinned_x,
                        unpinned_y=unpinned_y,
                    )
                    extra_cuts = []
                    splits += 1
                    did_split = True
                    break

        if did_split:
            ok_s, xs_s, ys_s, min_ts = _solve_group_lp(
                ctx, feasible, state, extra_cuts, reverted=reverted
            )
            if ok_s:
                x_vals, y_vals, min_t = xs_s, ys_s, min_ts
            else:
                x_vals = [
                    float(np.median([cur_x_ref[k] - u for k, u in offs.items()]))
                    for offs in state.xgroups
                ]
                y_vals = [
                    float(np.median([cur_y_ref[k] - v for k, v in offs.items()]))
                    for offs in state.ygroups
                ]
            centers, exact_rots, x_q, y_q = _build_exact_centers(
                ctx, feasible, state, x_vals, y_vals, reverted=reverted
            )
            continue

        # Step D: Singleton offending square still collides -> revert to exact witness pose.
        offending_singletons: set[int] = set(wall_fails)
        for i, j, _gap, _normal, _reach in pair_fails:
            if i in active:
                offending_singletons.add(i)
            if j in active:
                offending_singletons.add(j)
        reverted |= offending_singletons
        active = feasible.snapped - reverted
        extra_cuts = []
        ok_r, xr, yr, min_tr = _solve_group_lp(
            ctx, feasible, state, extra_cuts, reverted=reverted
        )
        if ok_r:
            x_vals, y_vals, min_t = xr, yr, min_tr
        centers, exact_rots, x_q, y_q = _build_exact_centers(
            ctx, feasible, state, x_vals, y_vals, reverted=reverted
        )

    return _ExactSolution(
        ok=False,
        centers=centers,
        exact_rots=exact_rots,
        active=active,
        state=state,
        stats=_stats(),
    )


# --------------------------------------------------------------------------------------
# Phase 2B: Cohesive Gravity (D4-invariant wide-horizon IRL1 + 4-corner gravity + AC)
# --------------------------------------------------------------------------------------


def _support_f(c: float, s: float, nx: float, ny: float) -> float:
    return 0.5 * (abs(nx * c + ny * s) + abs(-nx * s + ny * c))


def _canonical_unit_cs(c: float, s: float) -> Vector:
    """Canonical quarter-turn float rotation `(c, s)` with `c > 0, s >= 0`."""
    for _ in range(4):
        if c > 0.0 and s >= -1e-15:
            if abs(s) <= 1e-12:
                return 1.0, 0.0
            return c, max(0.0, s)
        c, s = -s, c
    return 1.0, 0.0


def _float_corners_from_pose(
    xs: Sequence[float] | np.ndarray,
    ys: Sequence[float] | np.ndarray,
    cs: Sequence[float] | np.ndarray,
    ss: Sequence[float] | np.ndarray,
) -> list[list[tuple[float, float]]]:
    squares: list[list[tuple[float, float]]] = []
    for i in range(len(xs)):
        x, y, c, s = float(xs[i]), float(ys[i]), float(cs[i]), float(ss[i])
        hx, hy = 0.5 * c, 0.5 * s
        vx, vy = -0.5 * s, 0.5 * c
        squares.append(
            [
                (x + hx + vx, y + hy + vy),
                (x - hx + vx, y - hy + vy),
                (x - hx - vx, y - hy - vy),
                (x + hx - vx, y + hy - vy),
            ]
        )
    return squares


def _canonical_flip_pose(
    side: float,
    xs: Sequence[float] | np.ndarray,
    ys: Sequence[float] | np.ndarray,
    cs: Sequence[float] | np.ndarray,
    ss: Sequence[float] | np.ndarray,
) -> flip.Pose:
    """Compute the canonical D4 display pose via `devtools.flip_regularization`."""
    return flip.decide(_float_corners_from_pose(xs, ys, cs, ss), side).pose


def _apply_pose_arrays(
    side: float,
    xs: np.ndarray,
    ys: np.ndarray,
    cs: np.ndarray,
    ss: np.ndarray,
    *,
    pose: flip.Pose,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Transform float centers and unit bases into `pose`."""
    px = xs.copy()
    py = ys.copy()
    pc = cs.copy()
    ps = ss.copy()
    if pose.rotate == 90:
        px, py = side - py, px
        pc, ps = -ps, pc
    elif pose.rotate == 180:
        px, py = side - px, side - py
        pc, ps = -pc, -ps
    elif pose.rotate == 270:
        px, py = py, side - px
        pc, ps = ps, -pc
    if pose.flip:
        px, py = side - py, side - px
        pc, ps = -ps, -pc
    for i in range(len(px)):
        c_can, s_can = _canonical_unit_cs(float(pc[i]), float(ps[i]))
        pc[i], ps[i] = c_can, s_can
    return px, py, pc, ps


def _invert_pose_arrays(
    side: float, px: np.ndarray, py: np.ndarray, pose: flip.Pose
) -> tuple[np.ndarray, np.ndarray]:
    """Map float centers from `pose` back to the native witness frame."""
    wx = px.copy()
    wy = py.copy()
    if pose.flip:
        wx, wy = side - wy, side - wx
    inv_rot = (360 - pose.rotate) % 360
    if inv_rot == 90:
        wx, wy = side - wy, wx
    elif inv_rot == 180:
        wx, wy = side - wx, side - wy
    elif inv_rot == 270:
        wx, wy = wy, side - wx
    return wx, wy


def _best_normal_tie_float(
    ri: Vector,
    rj: Vector,
    dx: float,
    dy: float,
    *,
    prefer_axis: str = "none",
) -> tuple[float, float, float, float]:
    """Best separating normal oriented `i -> j`, breaking ties toward `prefer_axis`."""
    ci, si = ri
    cj, sj = rj
    cands: list[tuple[float, float, float, float, float]] = []
    for c, s in ((ci, si), (cj, sj)):
        for fx, fy in ((c, s), (-s, c)):
            sgn = -1.0 if fx * dx + fy * dy < 0.0 else 1.0
            nx, ny = sgn * fx, sgn * fy
            reach = _support_f(ci, si, nx, ny) + _support_f(cj, sj, nx, ny)
            gap = nx * dx + ny * dy - reach
            bonus = abs(ny) if prefer_axis == "y" else (abs(nx) if prefer_axis == "x" else 0.0)
            cands.append((gap, bonus, nx, ny, reach))
    max_gap = max(item[0] for item in cands)
    near = [item for item in cands if item[0] >= max_gap - 1e-9]
    chosen = max(near, key=lambda item: (item[1], item[0]))
    return chosen[0], chosen[2], chosen[3], chosen[4]


def _verify_true_sat_float(
    side: float, xs: np.ndarray, ys: np.ndarray, cs: np.ndarray, ss: np.ndarray
) -> tuple[float, float]:
    """Exact-float64 spatial-bucket SAT containment and separation margins."""
    n = len(xs)
    worst_wall = 1e18
    for i in range(n):
        ex = _support_f(float(cs[i]), float(ss[i]), 1.0, 0.0)
        ey = _support_f(float(cs[i]), float(ss[i]), 0.0, 1.0)
        w = min(
            float(xs[i]) - ex,
            side - ex - float(xs[i]),
            float(ys[i]) - ey,
            side - ey - float(ys[i]),
        )
        worst_wall = min(worst_wall, w)

    cell = 1.6
    buckets: dict[tuple[int, int], list[int]] = defaultdict(list)
    for i in range(n):
        buckets[(math.floor(float(xs[i]) / cell), math.floor(float(ys[i]) / cell))].append(i)

    worst_pair = 1e18
    for (gx, gy), mems in buckets.items():
        for dc in (-1, 0, 1):
            for dr in (-1, 0, 1):
                other = buckets.get((gx + dc, gy + dr))
                if not other:
                    continue
                for i in mems:
                    xi, yi, ci, si = float(xs[i]), float(ys[i]), float(cs[i]), float(ss[i])
                    for j in other:
                        if j <= i:
                            continue
                        dx = float(xs[j]) - xi
                        dy = float(ys[j]) - yi
                        if dx * dx + dy * dy > 2.25:
                            continue
                        gap, _nx, _ny, _reach = _best_normal_tie_float(
                            (ci, si), (float(cs[j]), float(ss[j])), dx, dy
                        )
                        worst_pair = min(worst_pair, gap)
    return float(worst_wall), float(worst_pair)


def _score_float_pose(
    side: float,
    xs: np.ndarray,
    ys: np.ndarray,
    cs: np.ndarray,
    ss: np.ndarray,
    *,
    tol: float = 2e-6,
) -> tuple[int, int, int, int, int]:
    """Fast O(n) float64 `(house_total, -light_axis, -staggered, -open_wall_gaps, stage)`."""
    n = len(xs)
    tilts = np.arctan2(ss, cs)
    is_ax = tilts <= 1e-6
    counts = np.zeros(n, dtype=int)
    stage_ax = np.zeros(n, dtype=int)

    for i in np.flatnonzero(is_ax):
        xi, yi = float(xs[i]), float(ys[i])
        for dist in (xi - 0.5, side - 0.5 - xi, yi - 0.5, side - 0.5 - yi):
            if dist <= tol:
                counts[i] += 1
            if dist <= STAGE_RULE.gap:
                stage_ax[i] += 1

    cell = 1.5
    buckets: dict[tuple[int, int], list[int]] = defaultdict(list)
    for i in range(n):
        buckets[(math.floor(float(xs[i]) / cell), math.floor(float(ys[i]) / cell))].append(i)

    staggered = 0
    for (gx, gy), mems in buckets.items():
        for dc in (-1, 0, 1):
            for dr in (-1, 0, 1):
                other = buckets.get((gx + dc, gy + dr))
                if not other:
                    continue
                for i in mems:
                    xi, yi, ci, si, ti = (
                        float(xs[i]),
                        float(ys[i]),
                        float(cs[i]),
                        float(ss[i]),
                        float(tilts[i]),
                    )
                    ax_i = bool(is_ax[i])
                    for j in other:
                        if j <= i:
                            continue
                        dt = abs(float(tilts[j]) - ti)
                        dt = min(dt, abs(dt - math.pi / 2.0))
                        if dt > 1e-6:
                            continue
                        dx = float(xs[j]) - xi
                        dy = float(ys[j]) - yi
                        if dx * dx + dy * dy > 1.2:
                            continue
                        along = abs(dx * ci + dy * si)
                        across = abs(-dx * si + dy * ci)
                        if (abs(along - 1.0) <= tol and across <= tol) or (
                            abs(across - 1.0) <= tol and along <= tol
                        ):
                            counts[i] += 1
                            counts[j] += 1
                        if ax_i and bool(is_ax[j]):
                            adx, ady = abs(dx), abs(dy)
                            if (abs(adx - 1.0) <= STAGE_RULE.gap and ady <= STAGE_RULE.gap) or (
                                abs(ady - 1.0) <= STAGE_RULE.gap and adx <= STAGE_RULE.gap
                            ):
                                stage_ax[i] += 1
                                stage_ax[j] += 1
                            if (abs(adx - 1.0) <= 1e-4 and 0.02 < ady < 0.98) or (
                                abs(ady - 1.0) <= 1e-4 and 0.02 < adx < 0.98
                            ):
                                staggered += 1

    counts = np.minimum(4, counts)
    stage_ax = np.minimum(4, stage_ax)
    ax_idx = np.flatnonzero(is_ax)
    light_axis = int(np.sum(counts[ax_idx] <= 1)) if len(ax_idx) else 0
    wall_open = 0
    if len(ax_idx):
        ax, ay = xs[ax_idx], ys[ax_idx]
        wall_open = int(
            np.sum((ax - 0.5 > 1e-4) & (ax - 0.5 < 0.99))
            + np.sum((side - 0.5 - ax > 1e-4) & (side - 0.5 - ax < 0.99))
            + np.sum((ay - 0.5 > 1e-4) & (ay - 0.5 < 0.99))
            + np.sum((side - 0.5 - ay > 1e-4) & (side - 0.5 - ay < 0.99))
        )
    return int(counts.sum()), -light_axis, -staggered, -wall_open, int(stage_ax[ax_idx].sum())


def _build_cohesive_sep_constraints(
    side: float,
    xs: np.ndarray,
    ys: np.ndarray,
    cs: np.ndarray,
    ss: np.ndarray,
    *,
    mobile_idx: np.ndarray,
    prefer_axis: str = "y",
    reach_pair: float = COHESIVE_REACH_PAIR,
) -> tuple[list[int], list[int], list[float], list[float], list[tuple[float, float]]]:
    """Assemble full-container separation constraints over `mobile_idx` (no tight trust cap)."""
    n = len(xs)
    m_map = {int(sq): k for k, sq in enumerate(mobile_idx)}

    cell = reach_pair
    buckets: dict[tuple[int, int], list[int]] = defaultdict(list)
    for i in range(n):
        buckets[(math.floor(float(xs[i]) / cell), math.floor(float(ys[i]) / cell))].append(i)

    ar: list[int] = []
    ac: list[int] = []
    av: list[float] = []
    bu: list[float] = []
    ridx = 0
    r2 = reach_pair * reach_pair

    for (gx, gy), mems in sorted(buckets.items()):
        for dc in (-1, 0, 1):
            for dr in (-1, 0, 1):
                other = buckets.get((gx + dc, gy + dr))
                if not other:
                    continue
                for i in mems:
                    in_i = i in m_map
                    xi, yi, ci, si = float(xs[i]), float(ys[i]), float(cs[i]), float(ss[i])
                    for j in other:
                        if j <= i:
                            continue
                        in_j = j in m_map
                        if not in_i and not in_j:
                            continue
                        dx = float(xs[j]) - xi
                        dy = float(ys[j]) - yi
                        if dx * dx + dy * dy > r2:
                            continue
                        _gap, nx, ny, reach = _best_normal_tie_float(
                            (ci, si),
                            (float(cs[j]), float(ss[j])),
                            dx,
                            dy,
                            prefer_axis=prefer_axis,
                        )
                        if in_i and in_j:
                            ki, kj = m_map[i], m_map[j]
                            if abs(nx) > 1e-15:
                                ar.extend((ridx, ridx))
                                ac.extend((2 * ki, 2 * kj))
                                av.extend((nx, -nx))
                            if abs(ny) > 1e-15:
                                ar.extend((ridx, ridx))
                                ac.extend((2 * ki + 1, 2 * kj + 1))
                                av.extend((ny, -ny))
                            bu.append(-reach)
                            ridx += 1
                        else:
                            a_sq, t_sq = (i, j) if in_i else (j, i)
                            ka = m_map[a_sq]
                            if a_sq == j:
                                nx, ny = -nx, -ny
                            rhs = nx * float(xs[t_sq]) + ny * float(ys[t_sq]) - reach
                            if abs(nx) > 1e-15:
                                ar.append(ridx)
                                ac.append(2 * ka)
                                av.append(nx)
                            if abs(ny) > 1e-15:
                                ar.append(ridx)
                                ac.append(2 * ka + 1)
                                av.append(ny)
                            bu.append(rhs)
                            ridx += 1

    bounds: list[tuple[float, float]] = []
    for sq in mobile_idx:
        sq_i = int(sq)
        ex = _support_f(float(cs[sq_i]), float(ss[sq_i]), 1.0, 0.0)
        ey = _support_f(float(cs[sq_i]), float(ss[sq_i]), 0.0, 1.0)
        bounds.append((min(ex, float(xs[sq_i])), max(side - ex, float(xs[sq_i]))))
        bounds.append((min(ey, float(ys[sq_i])), max(side - ey, float(ys[sq_i]))))
    return ar, ac, av, bu, bounds


def _extract_1d_groups_from_xy(
    xs: np.ndarray,
    ys: np.ndarray,
    ax_idx: np.ndarray,
    side: float,
    *,
    tol: float = 1e-5,
    max_spread: float = 1e-5,
) -> tuple[list[dict[int, int]], list[dict[int, int]]]:
    """Extract independent 1D X-groups and Y-groups from float centers of `ax_idx`."""
    ma = len(ax_idx)
    if ma == 0:
        return [], []
    ax_x = [float(xs[int(sq)]) for sq in ax_idx]
    ax_y = [float(ys[int(sq)]) for sq in ax_idx]
    x_eq: list[tuple[int, int, int, float]] = []
    y_eq: list[tuple[int, int, int, float]] = []
    sb: dict[tuple[int, int], list[int]] = defaultdict(list)
    for k in range(ma):
        sb[(math.floor(ax_x[k] / 2.0), math.floor(ax_y[k] / 2.0))].append(k)
    for k in range(ma):
        xk, yk = ax_x[k], ax_y[k]
        gxb, gyb = math.floor(xk / 2.0), math.floor(yk / 2.0)
        for dc in (-1, 0, 1):
            for dr in (-1, 0, 1):
                for j in sb.get((gxb + dc, gyb + dr), ()):
                    if j <= k:
                        continue
                    dx = ax_x[j] - xk
                    dy = ax_y[j] - yk
                    if abs(abs(dx) - 1.0) < tol and abs(dy) < tol:
                        x_eq.append((k, j, 1 if dx > 0.0 else -1, abs(abs(dx) - 1.0)))
                        y_eq.append((k, j, 0, abs(dy)))
                    elif abs(abs(dy) - 1.0) < tol and abs(dx) < tol:
                        y_eq.append((k, j, 1 if dy > 0.0 else -1, abs(abs(dy) - 1.0)))
                        x_eq.append((k, j, 0, abs(dx)))
                    elif abs(abs(dx) - 1.0) < tol and abs(dy) < 1.0 - 1e-4:
                        x_eq.append((k, j, 1 if dx > 0.0 else -1, abs(abs(dx) - 1.0)))
                    elif abs(abs(dy) - 1.0) < tol and abs(dx) < 1.0 - 1e-4:
                        y_eq.append((k, j, 1 if dy > 0.0 else -1, abs(abs(dy) - 1.0)))
    return (
        _build_1d_groups(ma, ax_x, x_eq, side, max_spread=max_spread),
        _build_1d_groups(ma, ax_y, y_eq, side, max_spread=max_spread),
    )


def _solve_analytic_center(
    ar: Sequence[int],
    ac: Sequence[int],
    av: Sequence[float],
    bu: Sequence[float],
    bounds: Sequence[tuple[float, float]],
    *,
    v_init: np.ndarray,
    deadline: float,
) -> np.ndarray:
    """Exact KKT interior-point analytic center (`max sum log(slack_k)`) + L1 polish."""
    nv = len(bounds)
    if nv == 0:
        return v_init.copy()

    rows_r = list(ar)
    rows_c = list(ac)
    rows_v = list(av)
    rows_b = list(bu)
    ridx = len(rows_b)
    fixed_mask = np.zeros(nv, dtype=bool)
    for j, (lo, hi) in enumerate(bounds):
        if hi - lo <= 1e-10:
            fixed_mask[j] = True
        else:
            rows_r.extend((ridx, ridx + 1))
            rows_c.extend((j, j))
            rows_v.extend((1.0, -1.0))
            rows_b.extend((hi, -lo))
            ridx += 2

    if ridx == 0 or bool(np.all(fixed_mask)):
        return v_init.copy()

    a_all = csr_array((rows_v, (rows_r, rows_c)), shape=(ridx, nv))
    b_all = np.array(rows_b, dtype=float)

    # Phase-0 LP: max sum t_k s.t. A_all v + t <= b_all, 0 <= t <= 0.05
    a_p0 = csr_array(
        (
            rows_v + [1.0] * ridx,
            (rows_r + list(range(ridx)), rows_c + list(range(nv, nv + ridx))),
        ),
        shape=(ridx, nv + ridx),
    )
    c_p0 = np.zeros(nv + ridx)
    c_p0[nv:] = -1.0
    p0_bounds: list[tuple[float, float | None]] = [*bounds, *[(0.0, 0.05)] * ridx]
    res0 = _solve_lp(c_p0, a_p0, b_all, p0_bounds, deadline=deadline, primal_tol=1e-10)
    if res0.x is None:
        return v_init.copy()

    v = np.asarray(res0.x[:nv], dtype=float).copy()
    slacks = b_all - np.asarray(a_all @ v, dtype=float)
    open_mask = slacks > 1e-5
    pinned_mask = ~open_mask

    free_vars = np.flatnonzero(~fixed_mask)
    fixed_vars = np.flatnonzero(fixed_mask)
    if len(free_vars) == 0 or not bool(np.any(open_mask)):
        return v

    a_free = a_all[:, free_vars].tocsr()
    fixed_contrib = (
        np.asarray(a_all[:, fixed_vars] @ v[fixed_vars], dtype=float)
        if len(fixed_vars)
        else np.zeros(ridx, dtype=float)
    )
    rhs_free = b_all - fixed_contrib
    a_open = a_free[open_mask].tocsr()
    b_open = rhs_free[open_mask]
    a_pin = a_free[pinned_mask].tocsr()
    b_pin = np.asarray(a_pin @ v[free_vars], dtype=float)

    x = v[free_vars].copy()
    n_f = len(free_vars)
    n_p = int(a_pin.shape[0])
    reg_h = diags(np.full(n_f, 1e-8), format="csc")
    reg_p = diags(np.full(n_p, -1e-12), format="csc")
    init_s = b_open - np.asarray(a_open @ x, dtype=float)
    if not bool(np.all(init_s > 0.0)):
        return v
    cur_f = float(-np.sum(np.log(init_s)))

    for _it in range(30):
        s = b_open - np.asarray(a_open @ x, dtype=float)
        inv_s = 1.0 / s
        grad = np.asarray(a_open.T @ inv_s, dtype=float)
        h_mat = (a_open.T @ diags(inv_s * inv_s, format="csc") @ a_open).tocsc() + reg_h
        try:
            if n_p > 0:
                k_mat = bmat([[h_mat, a_pin.T], [a_pin, reg_p]], format="csc")
                rhs_kkt = np.concatenate([-grad, -(np.asarray(a_pin @ x, dtype=float) - b_pin)])
                dx = np.asarray(spsolve(k_mat, rhs_kkt), dtype=float)[:n_f]
            else:
                dx = -np.asarray(spsolve(h_mat, grad), dtype=float)
        except Exception:  # noqa: BLE001 -- singular KKT fallback keeps feasible Phase-0 point
            break
        if not bool(np.all(np.isfinite(dx))):
            break
        dec = float(-np.dot(grad, dx))
        if dec < 1e-11:
            break
        adx = np.asarray(a_open @ dx, dtype=float)
        pos = adx > 0.0
        alpha = min(1.0, 0.95 * float(np.min(s[pos] / adx[pos]))) if bool(np.any(pos)) else 1.0
        stepped = False
        while alpha > 1e-12:
            xn = x + alpha * dx
            sn = b_open - np.asarray(a_open @ xn, dtype=float)
            if bool(np.all(sn > 0.0)):
                fn = float(-np.sum(np.log(sn)))
                if fn < cur_f - 1e-4 * alpha * dec:
                    x = xn
                    cur_f = fn
                    stepped = True
                    break
            alpha *= 0.5
        if not stepped:
            break

    v_out = v.copy()
    v_out[free_vars] = x
    for j, (lo, hi) in enumerate(bounds):
        v_out[j] = min(max(float(v_out[j]), lo), hi)

    if float(np.max(np.asarray(a_all @ v_out, dtype=float) - b_all)) > 1e-10:
        pr = list(rows_r)
        pc = list(rows_c)
        pv = list(rows_v)
        pb = list(rows_b)
        ri = ridx
        for j in range(nv):
            pr.extend((ri, ri, ri + 1, ri + 1))
            pc.extend((j, nv + j, j, nv + j))
            pv.extend((1.0, -1.0, -1.0, -1.0))
            pb.extend((float(v_out[j]), -float(v_out[j])))
            ri += 2
        a_proj = csr_array((pv, (pr, pc)), shape=(ri, 2 * nv))
        c_proj = np.zeros(2 * nv)
        c_proj[nv:] = 1.0
        proj_bounds: list[tuple[float, float | None]] = [*bounds, *[(0.0, None)] * nv]
        res_p = _solve_lp(
            c_proj,
            a_proj,
            np.array(pb, dtype=float),
            proj_bounds,
            deadline=deadline,
            primal_tol=1e-10,
        )
        if res_p.x is not None:
            v_out = np.asarray(res_p.x[:nv], dtype=float)
    return v_out


def _solve_group_polytope_float(
    side: float,
    xs: np.ndarray,
    ys: np.ndarray,
    cs: np.ndarray,
    ss: np.ndarray,
    *,
    ax_idx: np.ndarray,
    xgroups: Sequence[Mapping[int, int]],
    ygroups: Sequence[Mapping[int, int]],
    mode: str,
    gx: float = 1.0,
    gy: float = 1.0,
    pin_walls: bool = True,
    deadline: float,
) -> tuple[np.ndarray, np.ndarray]:
    """Solve the 1D-lattice group polytope under directional gravity or analytic center."""
    nx_g = len(xgroups)
    ny_g = len(ygroups)
    nv = nx_g + ny_g
    if nv == 0:
        return xs.copy(), ys.copy()

    kx_grp: dict[int, int] = {}
    kx_off: dict[int, int] = {}
    ky_grp: dict[int, int] = {}
    ky_off: dict[int, int] = {}
    x0_g = np.zeros(nx_g)
    y0_g = np.zeros(ny_g)
    g_bounds: list[tuple[float, float]] = []

    for p, offs in enumerate(xgroups):
        for k, u in offs.items():
            kx_grp[k] = p
            kx_off[k] = u
        ox = float(np.median([float(xs[int(ax_idx[k])]) - u for k, u in offs.items()]))
        x0_g[p] = ox
        lo = 0.5 - min(offs.values())
        hi = side - 0.5 - max(offs.values())
        if pin_walls and abs(ox - lo) < 1e-5:
            g_bounds.append((lo, lo))
        elif pin_walls and abs(ox - hi) < 1e-5:
            g_bounds.append((hi, hi))
        else:
            g_bounds.append((min(lo, ox), max(hi, ox)))

    for q, offs in enumerate(ygroups):
        for k, v in offs.items():
            ky_grp[k] = q
            ky_off[k] = v
        oy = float(np.median([float(ys[int(ax_idx[k])]) - v for k, v in offs.items()]))
        y0_g[q] = oy
        lo = 0.5 - min(offs.values())
        hi = side - 0.5 - max(offs.values())
        if pin_walls and abs(oy - lo) < 1e-5:
            g_bounds.append((lo, lo))
        elif pin_walls and abs(oy - hi) < 1e-5:
            g_bounds.append((hi, hi))
        else:
            g_bounds.append((min(lo, oy), max(hi, oy)))

    a_map = {int(sq): k for k, sq in enumerate(ax_idx)}
    n = len(xs)
    cell = 2.6
    buckets: dict[tuple[int, int], list[int]] = defaultdict(list)
    for i in range(n):
        buckets[(math.floor(float(xs[i]) / cell), math.floor(float(ys[i]) / cell))].append(i)

    gr: list[int] = []
    gc: list[int] = []
    gv: list[float] = []
    gb: list[float] = []
    gri = 0
    for (gxb, gyb), mems in sorted(buckets.items()):
        for dc in (-1, 0, 1):
            for dr in (-1, 0, 1):
                other = buckets.get((gxb + dc, gyb + dr))
                if not other:
                    continue
                for i in mems:
                    in_i = i in a_map
                    for j in other:
                        if j <= i:
                            continue
                        in_j = j in a_map
                        if not in_i and not in_j:
                            continue
                        dx = float(xs[j]) - float(xs[i])
                        dy = float(ys[j]) - float(ys[i])
                        if dx * dx + dy * dy > cell * cell:
                            continue
                        if in_i and in_j:
                            ki, kj = a_map[i], a_map[j]
                            pi, ui = kx_grp[ki], kx_off[ki]
                            pj, uj = kx_grp[kj], kx_off[kj]
                            qi, vi = ky_grp[ki], ky_off[ki]
                            qj, vj = ky_grp[kj], ky_off[kj]
                            if pi == pj and abs(uj - ui) >= 1:
                                continue
                            if qi == qj and abs(vj - vi) >= 1:
                                continue
                            _gap, nx, ny, reach = _best_normal_tie_float(
                                (1.0, 0.0), (1.0, 0.0), dx, dy, prefer_axis="y"
                            )
                            rhs = nx * (uj - ui) + ny * (vj - vi) - reach
                            row_c: dict[int, float] = defaultdict(float)
                            if abs(nx) > 1e-15:
                                row_c[pi] += nx
                                row_c[pj] -= nx
                            if abs(ny) > 1e-15:
                                row_c[nx_g + qi] += ny
                                row_c[nx_g + qj] -= ny
                            cleaned = {
                                c_i: val for c_i, val in row_c.items() if abs(val) > 1e-14
                            }
                            if cleaned:
                                for c_i, val in cleaned.items():
                                    gr.append(gri)
                                    gc.append(c_i)
                                    gv.append(val)
                                gb.append(rhs)
                                gri += 1
                        else:
                            a_sq, t_sq = (i, j) if in_i else (j, i)
                            ka = a_map[a_sq]
                            p, u = kx_grp[ka], kx_off[ka]
                            q, v = ky_grp[ka], ky_off[ka]
                            _gap, nx, ny, reach = _best_normal_tie_float(
                                (1.0, 0.0),
                                (float(cs[t_sq]), float(ss[t_sq])),
                                float(xs[t_sq]) - float(xs[a_sq]),
                                float(ys[t_sq]) - float(ys[a_sq]),
                            )
                            rhs = (
                                nx * (float(xs[t_sq]) - u) + ny * (float(ys[t_sq]) - v) - reach
                            )
                            if abs(nx) > 1e-15:
                                gr.append(gri)
                                gc.append(p)
                                gv.append(nx)
                            if abs(ny) > 1e-15:
                                gr.append(gri)
                                gc.append(nx_g + q)
                                gv.append(ny)
                            gb.append(rhs)
                            gri += 1

    if mode == "gravity":
        a_g = csr_array((gv, (gr, gc)), shape=(gri, nv)) if gri > 0 else csr_array((0, nv))
        b_g = np.array(gb, dtype=float)
        c_g = np.zeros(nv)
        for p, offs in enumerate(xgroups):
            c_g[p] = gx * len(offs)
        for q, offs in enumerate(ygroups):
            c_g[nx_g + q] = 0.05 * gy * len(offs)
        res = _solve_lp(c_g, a_g, b_g, g_bounds, deadline=deadline, primal_tol=1e-10)
        if res.x is None:
            return xs.copy(), ys.copy()
        v_sol = np.asarray(res.x, dtype=float)
    else:
        v0 = np.concatenate([x0_g, y0_g])
        v_sol = _solve_analytic_center(gr, gc, gv, gb, g_bounds, v_init=v0, deadline=deadline)

    out_x, out_y = xs.copy(), ys.copy()
    for p, offs in enumerate(xgroups):
        for k, u in offs.items():
            out_x[int(ax_idx[k])] = float(v_sol[p]) + u
    for q, offs in enumerate(ygroups):
        for k, v in offs.items():
            out_y[int(ax_idx[k])] = float(v_sol[nx_g + q]) + v

    ww, wp = _verify_true_sat_float(side, out_x, out_y, cs, ss)
    if ww >= -1e-8 and wp >= -1e-8:
        return out_x, out_y
    return xs.copy(), ys.copy()


def _has_wall_free_group(
    coords: np.ndarray,
    mobile_idx: np.ndarray,
    groups: Sequence[Mapping[int, int]],
    side: float,
) -> bool:
    for offs in groups:
        origin = float(
            np.median([float(coords[int(mobile_idx[k])]) - u for k, u in offs.items()])
        )
        lo = 0.5 - min(offs.values())
        hi = side - 0.5 - max(offs.values())
        if abs(origin - lo) >= 1e-5 and abs(origin - hi) >= 1e-5:
            return True
    return False


def _cohesive_single_corner(
    side: float,
    xs0: np.ndarray,
    ys0: np.ndarray,
    cs: np.ndarray,
    ss: np.ndarray,
    *,
    mobile_idx: np.ndarray,
    gx: float,
    gy: float,
    deadline: float,
    grav_weight: float = COHESIVE_GRAVITY_WEIGHT,
) -> tuple[np.ndarray, np.ndarray, bool]:
    """Run two-pass wide-horizon IRL1 + 1D gravity settling + analytic-center tie-break."""
    m = len(mobile_idx)
    if m == 0:
        return xs0.copy(), ys0.copy(), False

    xs, ys = xs0.copy(), ys0.copy()
    for outer in range(2):
        if time.perf_counter() >= deadline and outer > 0:
            break
        ar, ac, av, bu, bounds = _build_cohesive_sep_constraints(
            side,
            xs,
            ys,
            cs,
            ss,
            mobile_idx=mobile_idx,
            prefer_axis="y",
            reach_pair=COHESIVE_REACH_PAIR,
        )
        edge_tol = COHESIVE_EDGE_TOL if outer == 0 else COHESIVE_REFINE_EDGE_TOL
        edges: list[tuple[int, int, float, float, float, float]] = []
        cell = 2.0
        buckets: dict[tuple[int, int], list[int]] = defaultdict(list)
        for k, sq in enumerate(mobile_idx):
            sq_i = int(sq)
            key_b = (math.floor(float(xs[sq_i]) / cell), math.floor(float(ys[sq_i]) / cell))
            buckets[key_b].append(k)
        for k in range(m):
            sq_i = int(mobile_idx[k])
            xi, yi = float(xs[sq_i]), float(ys[sq_i])
            gxb, gyb = math.floor(xi / cell), math.floor(yi / cell)
            for dc in (-1, 0, 1):
                for dr in (-1, 0, 1):
                    for l_idx in buckets.get((gxb + dc, gyb + dr), ()):
                        if l_idx <= k:
                            continue
                        sq_j = int(mobile_idx[l_idx])
                        dx = float(xs[sq_j]) - xi
                        dy = float(ys[sq_j]) - yi
                        if abs(abs(dx) - 1.0) <= edge_tol and abs(dy) <= edge_tol:
                            sgn = 1.0 if dx >= 0.0 else -1.0
                            edges.append((k, l_idx, sgn, 0.0, 0.0, 1.0))
                        elif abs(abs(dy) - 1.0) <= edge_tol and abs(dx) <= edge_tol:
                            sgn = 1.0 if dy >= 0.0 else -1.0
                            edges.append((k, l_idx, 0.0, sgn, 1.0, 0.0))

        walls: list[tuple[int, int, bool]] = []
        for k, sq in enumerate(mobile_idx):
            sq_i = int(sq)
            if float(xs[sq_i]) - 0.5 <= COHESIVE_WALL_TOL:
                walls.append((k, 0, False))
            if side - 0.5 - float(xs[sq_i]) <= COHESIVE_WALL_TOL:
                walls.append((k, 0, True))
            if float(ys[sq_i]) - 0.5 <= COHESIVE_WALL_TOL:
                walls.append((k, 1, False))
            if side - 0.5 - float(ys[sq_i]) <= COHESIVE_WALL_TOL:
                walls.append((k, 1, True))

        n_edges = len(edges)
        ri = len(bu)
        for e_idx, (ki, kj, ux, uy, vx, vy) in enumerate(edges):
            g_col = 2 * m + 2 * e_idx
            s_col = 2 * m + 2 * e_idx + 1
            for sgn, rhs in ((1.0, 1.0), (-1.0, -1.0)):
                if ux != 0.0:
                    ar.extend((ri, ri))
                    ac.extend((2 * kj, 2 * ki))
                    av.extend((sgn * ux, -sgn * ux))
                if uy != 0.0:
                    ar.extend((ri, ri))
                    ac.extend((2 * kj + 1, 2 * ki + 1))
                    av.extend((sgn * uy, -sgn * uy))
                ar.append(ri)
                ac.append(g_col)
                av.append(-1.0)
                bu.append(rhs)
                ri += 1
            for sgn in (1.0, -1.0):
                if vx != 0.0:
                    ar.extend((ri, ri))
                    ac.extend((2 * kj, 2 * ki))
                    av.extend((sgn * vx, -sgn * vx))
                if vy != 0.0:
                    ar.extend((ri, ri))
                    ac.extend((2 * kj + 1, 2 * ki + 1))
                    av.extend((sgn * vy, -sgn * vy))
                ar.append(ri)
                ac.append(s_col)
                av.append(-1.0)
                bu.append(0.0)
                ri += 1

        total_cols = 2 * m + 2 * n_edges
        a_mat = csr_array((av, (ar, ac)), shape=(ri, total_cols))
        b_arr = np.array(bu, dtype=float)
        full_bounds: list[tuple[float, float | None]] = [
            *bounds,
            *[(0.0, None)] * (2 * n_edges),
        ]

        deltas = COHESIVE_DELTAS if outer == 0 else COHESIVE_REFINE_DELTAS
        w_edge = np.ones(n_edges)
        w_wall = np.ones(len(walls))
        sol_x: np.ndarray | None = None

        for rnd, delta in enumerate(deltas):
            if time.perf_counter() >= deadline and sol_x is not None:
                break
            c = np.zeros(total_cols)
            for e_idx in range(n_edges):
                c[2 * m + 2 * e_idx] = w_edge[e_idx]
                c[2 * m + 2 * e_idx + 1] = w_edge[e_idx]
            for w_idx, (k, ax, is_high) in enumerate(walls):
                c[2 * k + ax] += (-w_wall[w_idx] if is_high else w_wall[w_idx]) * 0.5
            w_scale = float(np.median(w_edge)) if n_edges > 0 else 1.0
            gw = grav_weight * (w_scale if rnd == 0 else min(w_scale, 1.5))
            c[0 : 2 * m : 2] += gw * gx
            c[1 : 2 * m : 2] += gw * (0.25 * gy)

            res = _solve_lp(c, a_mat, b_arr, full_bounds, deadline=deadline, primal_tol=1e-9)
            if res.x is None:
                break
            sol_x = np.asarray(res.x, dtype=float)
            for e_idx in range(n_edges):
                err = float(sol_x[2 * m + 2 * e_idx] + sol_x[2 * m + 2 * e_idx + 1])
                w_edge[e_idx] = min(200.0, 1.0 / (err + delta))
            for w_idx, (k, ax, is_high) in enumerate(walls):
                val = float(sol_x[2 * k + ax])
                err = (side - 0.5 - val) if is_high else (val - 0.5)
                w_wall[w_idx] = min(200.0, 1.0 / (max(0.0, err) + delta))

        if sol_x is not None:
            cand_x, cand_y = xs.copy(), ys.copy()
            cand_x[mobile_idx] = sol_x[0 : 2 * m : 2]
            cand_y[mobile_idx] = sol_x[1 : 2 * m : 2]
            ww, wp = _verify_true_sat_float(side, cand_x, cand_y, cs, ss)
            if ww >= -1e-8 and wp >= -1e-8:
                xs, ys = cand_x, cand_y

    xgroups, ygroups = _extract_1d_groups_from_xy(xs, ys, mobile_idx, side)
    xs, ys = _solve_group_polytope_float(
        side,
        xs,
        ys,
        cs,
        ss,
        ax_idx=mobile_idx,
        xgroups=xgroups,
        ygroups=ygroups,
        mode="gravity",
        gx=gx,
        gy=gy,
        pin_walls=True,
        deadline=deadline,
    )

    # Analytic-center tie-break for any wall-free floating 1D groups (preserves all wall pins
    # and full-side contacts while uniquely centering floating pockets between tilted barriers).
    ac_used = False
    xg2, yg2 = _extract_1d_groups_from_xy(xs, ys, mobile_idx, side, tol=1e-6, max_spread=1e-6)
    has_floating = _has_wall_free_group(xs, mobile_idx, xg2, side) or _has_wall_free_group(
        ys, mobile_idx, yg2, side
    )
    if has_floating and time.perf_counter() < deadline:
        score_grav = _score_float_pose(side, xs, ys, cs, ss)
        ac_x, ac_y = _solve_group_polytope_float(
            side,
            xs,
            ys,
            cs,
            ss,
            ax_idx=mobile_idx,
            xgroups=xg2,
            ygroups=yg2,
            mode="analytic_center",
            pin_walls=True,
            deadline=deadline,
        )
        score_ac = _score_float_pose(side, ac_x, ac_y, cs, ss)
        if score_ac[:4] >= score_grav[:4] and score_ac[4] >= score_grav[4]:
            if float(np.max(np.hypot(ac_x - xs, ac_y - ys))) > 1e-9:
                ac_used = True
            xs, ys = ac_x, ac_y

    return xs, ys, ac_used


def cohesive_gravity_best4(
    side: float,
    xs0: np.ndarray,
    ys0: np.ndarray,
    cs0: np.ndarray,
    ss0: np.ndarray,
    *,
    mobile_mask: np.ndarray,
    deadline: float,
    canonical_pose: flip.Pose | None = None,
) -> tuple[flip.Pose, list[tuple[str, np.ndarray, np.ndarray, bool]]]:
    """D4-invariant, permutation-invariant 4-corner Cohesive Gravity in canonical flip pose.

    Returns `(canonical_pose, ranked_candidates)` where each candidate is
    `(corner_name, native_xs, native_ys, analytic_center_used)` ordered best-first by
    `(house_total, -light_axis, -staggered, -open_wall_gaps, corner_rank)`.
    """
    n = len(xs0)
    pose = (
        canonical_pose
        if canonical_pose is not None
        else _canonical_flip_pose(side, xs0, ys0, cs0, ss0)
    )
    px, py, pc, ps = _apply_pose_arrays(side, xs0, ys0, cs0, ss0, pose=pose)

    # Permute into canonical geometric `(x, y)` order so LP assembly and HiGHS pivots are
    # bit-for-bit invariant to the input witness's square index ordering.
    geo_order = sorted(
        range(n),
        key=lambda i: (
            round(float(px[i]), 5),
            round(float(py[i]), 5),
            float(px[i]),
            float(py[i]),
        ),
    )
    inv_order = np.empty(n, dtype=int)
    for pos, orig in enumerate(geo_order):
        inv_order[orig] = pos
    order_arr = np.array(geo_order, dtype=int)

    sx = px[order_arr]
    sy = py[order_arr]
    sc = pc[order_arr]
    ss = ps[order_arr]
    smask = mobile_mask[order_arr]
    mobile_idx = np.flatnonzero(smask)
    if len(mobile_idx) == 0:
        return pose, []

    base_score = _score_float_pose(side, sx, sy, sc, ss)
    scored: list[tuple[tuple[int, int, int, int, int], str, np.ndarray, np.ndarray, bool]] = []
    for rank, cname, gx, gy in COHESIVE_CORNERS:
        if scored and time.perf_counter() >= deadline:
            break
        xm, ym, ac_used = _cohesive_single_corner(
            side, sx, sy, sc, ss, mobile_idx=mobile_idx, gx=gx, gy=gy, deadline=deadline
        )
        ww, wp = _verify_true_sat_float(side, xm, ym, sc, ss)
        if ww < -1e-8 or wp < -1e-8:
            continue
        sc_m = _score_float_pose(side, xm, ym, sc, ss)
        # Never consider a corner that drops total contacts or raises light_axis.
        if sc_m[0] < base_score[0] or sc_m[1] < base_score[1]:
            continue
        key = (sc_m[0], sc_m[1], sc_m[2], sc_m[3], rank)
        ux = xm[inv_order]
        uy = ym[inv_order]
        wx, wy = _invert_pose_arrays(side, ux, uy, pose)
        scored.append((key, cname, wx, wy, ac_used))

    scored.sort(key=lambda item: item[0], reverse=True)
    deduped: list[tuple[str, np.ndarray, np.ndarray, bool]] = []
    for _key, cname, wx, wy, ac_used in scored:
        if any(
            float(np.max(np.hypot(wx - px_prev, wy - py_prev))) < 1e-7
            for _cn, px_prev, py_prev, _ac in deduped
        ):
            continue
        deduped.append((cname, wx, wy, ac_used))
    return pose, deduped


def _choose_feasible_snapped_cohesive(
    ctx: _ProblemContext, held_pose: set[int]
) -> tuple[set[int], np.ndarray, np.ndarray]:
    """Prune genuinely wedged near-axis squares without hard `kept_rows` or tight trust caps."""
    snapped = (ctx.cand_axis - held_pose) | (ctx.exact_axis_set - held_pose)
    xs_arr = np.array(ctx.xs, dtype=float)
    ys_arr = np.array(ctx.ys, dtype=float)
    if snapped <= ctx.exact_axis_set:
        return snapped, xs_arr, ys_arr

    near_rad_deg = math.degrees(HOUSE_RULE.angle_tolerance)
    n = len(ctx.xs)
    for _round in range(MAX_STRAIGHTEN_ROUNDS):
        axis_idx = sorted(snapped)
        m = len(axis_idx)
        if m == 0 or snapped <= ctx.exact_axis_set or time.perf_counter() >= ctx.deadline:
            break
        cs_trial = np.array(
            [1.0 if i in snapped else ctx.rots_f[i][0] for i in range(n)], dtype=float
        )
        ss_trial = np.array(
            [0.0 if i in snapped else ctx.rots_f[i][1] for i in range(n)], dtype=float
        )
        mob = np.array(axis_idx, dtype=int)
        a_r, a_c, a_v, b_u, bounds = _build_cohesive_sep_constraints(
            ctx.side_f,
            xs_arr,
            ys_arr,
            cs_trial,
            ss_trial,
            mobile_idx=mob,
            prefer_axis="none",
            reach_pair=COHESIVE_REACH_PAIR,
        )
        ridx = len(b_u)
        if ridx == 0:
            break

        # Record which squares appear in each separation row so bad rows map back to squares.
        row_sq: list[list[int]] = [[] for _ in range(ridx)]
        for r_i, c_i in zip(a_r, a_c, strict=True):
            row_sq[r_i].append(axis_idx[c_i // 2])

        c_el = np.zeros(2 * m + ridx)
        c_el[2 * m :] = 1.0
        a_el = csr_array(
            (
                a_v + [-1.0] * ridx,
                (a_r + list(range(ridx)), a_c + list(range(2 * m, 2 * m + ridx))),
            ),
            shape=(ridx, 2 * m + ridx),
        )
        res = _solve_lp(
            c_el,
            a_el,
            np.array(b_u, dtype=float),
            [*bounds, *[(0.0, None)] * ridx],
            deadline=ctx.deadline,
        )
        if res.x is None:
            break
        bad_rows = [r for r, val in enumerate(res.x[2 * m :]) if float(val) > 1e-10]
        if not bad_rows:
            feas_x = xs_arr.copy()
            feas_y = ys_arr.copy()
            feas_x[mob] = np.asarray(res.x[0 : 2 * m : 2], dtype=float)
            feas_y[mob] = np.asarray(res.x[1 : 2 * m : 2], dtype=float)
            ww, wp = _verify_true_sat_float(ctx.side_f, feas_x, feas_y, cs_trial, ss_trial)
            if ww >= -1e-8 and wp >= -1e-8:
                xs_arr, ys_arr = feas_x, feas_y
            break

        droppable: set[int] = set()
        cluster_adj: dict[int, set[int]] = defaultdict(set)
        for r in bad_rows:
            sq_in_row = [
                s for s in set(row_sq[r]) if s in snapped and s not in ctx.exact_axis_set
            ]
            for s in sq_in_row:
                droppable.add(s)
            if len(sq_in_row) >= 2:
                first = sq_in_row[0]
                for other in sq_in_row[1:]:
                    cluster_adj[first].add(other)
                    cluster_adj[other].add(first)

        if not droppable:
            snapped = snapped & ctx.exact_axis_set
            break

        visited: set[int] = set()
        to_drop: set[int] = set()
        for seed in sorted(droppable):
            if seed in visited:
                continue
            comp: list[int] = []
            queue: deque[int] = deque([seed])
            visited.add(seed)
            while queue:
                u = queue.popleft()
                comp.append(u)
                for v in cluster_adj[u]:
                    if v not in visited:
                        visited.add(v)
                        queue.append(v)
            worst = max(comp, key=lambda s: ctx.tilts[s])
            to_drop.add(worst)
            if ctx.tilts[worst] > near_rad_deg:
                hq: deque[int] = deque([worst])
                while hq:
                    u = hq.popleft()
                    for v in ctx.contacts.house_adj.get(u, ()):
                        if v in snapped and v not in to_drop and ctx.tilts[v] > near_rad_deg:
                            to_drop.add(v)
                            hq.append(v)
        snapped -= to_drop

    return snapped, xs_arr, ys_arr


def _lift_and_repair_cohesive(
    ctx: _ProblemContext,
    snapped: set[int],
    wx: np.ndarray,
    wy: np.ndarray,
) -> _ExactSolution:
    """Lift a Cohesive Gravity float pose `(wx, wy)` to exact `Q` / `Q(alpha)` and repair."""
    axis_idx = sorted(snapped)
    a_map = {sq: k for k, sq in enumerate(axis_idx)}
    ax_arr = np.array(axis_idx, dtype=int)
    xgroups, ygroups = _extract_1d_groups_from_xy(
        wx, wy, ax_arr, ctx.side_f, tol=1e-7, max_spread=1e-7
    )
    x_ref = [float(wx[sq]) for sq in axis_idx]
    y_ref = [float(wy[sq]) for sq in axis_idx]
    state = _finalize_group_state(xgroups, ygroups, x_ref, y_ref, ctx)

    # Build a cohesive context centered at `(wx, wy)` with no rigid `kept_rows` so exact
    # LP cutting planes reflect the relocated seam topology rather than the witness's old pose.
    wx_list = [float(v) for v in wx]
    wy_list = [float(v) for v in wy]
    cohesive_ctx = _ProblemContext(
        witness=ctx.witness,
        frame=ctx.frame,
        field=ctx.field,
        side_exact=ctx.side_exact,
        side_f=ctx.side_f,
        xs=wx_list,
        ys=wy_list,
        rots_f=ctx.rots_f,
        tilts=ctx.tilts,
        exact_axis_set=ctx.exact_axis_set,
        cand_axis=ctx.cand_axis,
        contacts=ctx.contacts,
        nearby=_nearby_pairs(wx_list, wy_list, 2.6),
        trust=ctx.trust,
        deadline=ctx.deadline,
    )
    cohesive_feasible = _FeasibleAxisSet(
        snapped=snapped,
        axis_idx=axis_idx,
        a_map=a_map,
        kept_rows=[],
        a_r=[],
        a_c=[],
        a_v=[],
        b_u=[],
        bounds=[],
    )

    reverted: set[int] = set()
    unpinned_x: set[int] = set()
    unpinned_y: set[int] = set()
    extra_cuts: list[tuple[dict[int, float], float]] = []
    repair_rounds = 0
    unpinned_walls = 0
    splits = 0
    exact_1d_fixes = 0
    min_t = 0.0

    x_vals = [
        float(np.median([x_ref[k] - u for k, u in offs.items()])) for offs in state.xgroups
    ]
    y_vals = [
        float(np.median([y_ref[k] - v for k, v in offs.items()])) for offs in state.ygroups
    ]
    centers, exact_rots, x_q, y_q = _build_exact_centers(
        cohesive_ctx, cohesive_feasible, state, x_vals, y_vals, reverted=reverted
    )
    active = snapped - reverted

    def _stats() -> dict[str, Any]:
        return {
            "repair_rounds": repair_rounds,
            "unpinned_walls": unpinned_walls,
            "splits": splits,
            "exact_1d_fixes": exact_1d_fixes,
            "reverted_squares": len(reverted),
            "min_group_margin": min_t,
        }

    for _round in range(MAX_REPAIR_ROUNDS):
        wall_fails, pair_fails = _fast_exact_check(
            centers, exact_rots, ctx.side_exact, active, ctx.field
        )
        if not wall_fails and not pair_fails:
            return _ExactSolution(
                ok=True,
                centers=centers,
                exact_rots=exact_rots,
                active=active,
                state=state,
                stats=_stats(),
            )
        repair_rounds += 1
        if time.perf_counter() >= ctx.deadline:
            break

        # Step A: Exact 1D feasible-interval repair on both axes of failing groups.
        did_1d = False
        repaired_groups: set[tuple[int, int]] = set()
        pinch_blockers: list[PairFailure] = []
        pinch_seams: list[tuple[int, int, int, int]] = []
        for i, j, _gap, normal, _reach in pair_fails:
            nx_f, ny_f = abs(float(normal[0])), abs(float(normal[1]))
            axis_order = (0, 1) if nx_f >= ny_f else (1, 0)
            for sq in (i, j):
                if sq not in active:
                    continue
                k = a_map[sq]
                for ax in axis_order:
                    gid = state.kx_grp[k] if ax == 0 else state.ky_grp[k]
                    is_pinned = (state.x_pin[gid] if ax == 0 else state.y_pin[gid]) is not None
                    if is_pinned or (ax, gid) in repaired_groups:
                        continue
                    repaired_groups.add((ax, gid))
                    fixed, blockers, pinch_ks = _exact_1d_interval_repair(
                        ax,
                        gid,
                        state,
                        axis_idx=axis_idx,
                        centers=centers,
                        exact_rots=exact_rots,
                        x_q=x_q,
                        y_q=y_q,
                        field=ctx.field,
                    )
                    if fixed:
                        exact_1d_fixes += 1
                        did_1d = True
                        break
                    pinch_blockers.extend(blockers)
                    if pinch_ks is not None:
                        pinch_seams.append((ax, gid, pinch_ks[0], pinch_ks[1]))
        if did_1d:
            wf2, pf2 = _fast_exact_check(centers, exact_rots, ctx.side_exact, active, ctx.field)
            if not wf2 and not pf2:
                return _ExactSolution(
                    ok=True,
                    centers=centers,
                    exact_rots=exact_rots,
                    active=active,
                    state=state,
                    stats=_stats(),
                )
            wall_fails, pair_fails = wf2, pf2

        # Step B: Unpin blocking walls and solve group LP with exact cutting planes.
        all_pairs = [*pair_fails, *pinch_blockers]
        unpinned_here, wide_cuts, n_unpin = _make_pair_cuts(
            all_pairs,
            state,
            cohesive_ctx,
            cohesive_feasible,
            active=active,
            unpinned_x=unpinned_x,
            unpinned_y=unpinned_y,
            pad_floor=1e-8,
        )
        unpinned_walls += n_unpin
        solved_cut = False
        if unpinned_here or wide_cuts:
            ok2, x2, y2, min_t2 = _solve_group_lp(
                cohesive_ctx,
                cohesive_feasible,
                state,
                extra_cuts + wide_cuts,
                reverted=reverted,
            )
            if ok2:
                extra_cuts = extra_cuts + wide_cuts
                x_vals, y_vals, min_t = x2, y2, min_t2
                solved_cut = True
            else:
                _, gentle_cuts, _ = _make_pair_cuts(
                    all_pairs,
                    state,
                    cohesive_ctx,
                    cohesive_feasible,
                    active=active,
                    unpinned_x=unpinned_x,
                    unpinned_y=unpinned_y,
                    pad_floor=1e-11,
                )
                ok3, x3, y3, min_t3 = _solve_group_lp(
                    cohesive_ctx,
                    cohesive_feasible,
                    state,
                    extra_cuts + gentle_cuts,
                    reverted=reverted,
                )
                if ok3:
                    extra_cuts = extra_cuts + gentle_cuts
                    x_vals, y_vals, min_t = x3, y3, min_t3
                    solved_cut = True
                elif unpinned_here:
                    ok4, x4, y4, min_t4 = _solve_group_lp(
                        cohesive_ctx, cohesive_feasible, state, extra_cuts, reverted=reverted
                    )
                    if ok4:
                        x_vals, y_vals, min_t = x4, y4, min_t4
                        solved_cut = True
        if solved_cut:
            next_centers, next_rots, next_xq, next_yq = _build_exact_centers(
                cohesive_ctx, cohesive_feasible, state, x_vals, y_vals, reverted=reverted
            )
            wf_c, pf_c = _fast_exact_check(
                next_centers, next_rots, ctx.side_exact, active, ctx.field
            )
            old_sig = (len(wall_fails), [(a, b, float(g)) for a, b, g, _, _ in pair_fails])
            new_sig = (len(wf_c), [(a, b, float(g)) for a, b, g, _, _ in pf_c])
            made_progress = (
                (not wf_c and not pf_c)
                or new_sig[0] < old_sig[0]
                or len(new_sig[1]) < len(old_sig[1])
                or (
                    bool(new_sig[1])
                    and bool(old_sig[1])
                    and min(g for _, _, g in new_sig[1])
                    > min(g for _, _, g in old_sig[1]) + 1e-13
                )
            )
            if made_progress or unpinned_here:
                centers, exact_rots, x_q, y_q = next_centers, next_rots, next_xq, next_yq
                continue

        # Step C: Seam-split pinched group or split offending square out of its 1D groups.
        cur_x_ref = [float(centers[sq][0]) for sq in axis_idx]
        cur_y_ref = [float(centers[sq][1]) for sq in axis_idx]
        did_split = False
        for ax, gid, k_lo, k_hi in pinch_seams:
            offs = state.xgroups[gid] if ax == 0 else state.ygroups[gid]
            if k_lo in offs and k_hi in offs and offs[k_lo] != offs[k_hi]:
                lo_off, hi_off = min(offs[k_lo], offs[k_hi]), max(offs[k_lo], offs[k_hi])
                mid_cut = (lo_off + hi_off - 1) // 2
                next_state = _split_seam_in_group(
                    state,
                    ax,
                    gid,
                    mid_cut,
                    x_ref=cur_x_ref,
                    y_ref=cur_y_ref,
                    ctx=cohesive_ctx,
                    unpinned_x=unpinned_x,
                    unpinned_y=unpinned_y,
                )
                if next_state is not state:
                    state = next_state
                    extra_cuts = []
                    splits += 1
                    did_split = True
                    break

        if not did_split:
            offending: set[int] = set(wall_fails)
            for i, j, _gap, _normal, _reach in pair_fails:
                if i in active:
                    offending.add(i)
                if j in active:
                    offending.add(j)
            for sq in sorted(offending):
                k = a_map[sq]
                p = state.kx_grp[k]
                q = state.ky_grp[k]
                if len(state.xgroups[p]) > 1 or len(state.ygroups[q]) > 1:
                    unpinned_x.add(k)
                    unpinned_y.add(k)
                    state = _split_square_from_groups(
                        state,
                        k,
                        x_ref=cur_x_ref,
                        y_ref=cur_y_ref,
                        ctx=cohesive_ctx,
                        unpinned_x=unpinned_x,
                        unpinned_y=unpinned_y,
                    )
                    extra_cuts = []
                    splits += 1
                    did_split = True
                    break

        if did_split:
            x_vals = [
                float(np.median([cur_x_ref[k] - u for k, u in offs.items()]))
                for offs in state.xgroups
            ]
            y_vals = [
                float(np.median([cur_y_ref[k] - v for k, v in offs.items()]))
                for offs in state.ygroups
            ]
            centers, exact_rots, x_q, y_q = _build_exact_centers(
                cohesive_ctx, cohesive_feasible, state, x_vals, y_vals, reverted=reverted
            )
            continue

        # Step D: Singleton still collides -> revert to exact witness pose.
        offending_singletons: set[int] = set(wall_fails)
        for i, j, _gap, _normal, _reach in pair_fails:
            if i in active:
                offending_singletons.add(i)
            if j in active:
                offending_singletons.add(j)
        reverted |= offending_singletons
        active = snapped - reverted
        extra_cuts = []
        centers, exact_rots, x_q, y_q = _build_exact_centers(
            cohesive_ctx, cohesive_feasible, state, x_vals, y_vals, reverted=reverted
        )

    return _ExactSolution(
        ok=False,
        centers=centers,
        exact_rots=exact_rots,
        active=active,
        state=state,
        stats=_stats(),
    )


# --------------------------------------------------------------------------------------
# Main public entry point
# --------------------------------------------------------------------------------------


def _build_view_document(
    ctx: _ProblemContext,
    centers: Sequence[ExactPoint],
    active: set[int],
    *,
    block_stats: Mapping[str, Any],
    verified: bool,
    origin_witness: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Assemble a `Witness/v2` regularized view matching the repository's view schema."""
    origin = ctx.witness if origin_witness is None else origin_witness
    n = len(ctx.frame.centers)
    matched = [
        same.Matched(same.AXIS, None, 0)
        if i in active
        else same.Matched(ctx.frame.rotations[i], i, 0)
        for i in range(n)
    ]
    view_id = f"{origin['id']}-regularized"
    document = same.same_side_witness(
        origin,
        ctx.frame,
        centers,  # type: ignore[arg-type]
        matched,
        view_id=view_id,
    )
    document["claim"]["coordinate_provenance"] = "verified" if verified else "reported"
    straightened = sorted(i + 1 for i in active if i not in ctx.exact_axis_set)
    document["certificate"] = {
        "kind": "regularized-view",
        "label": "regularized",
        "generator": ALGORITHM,
        "credit": CREDIT,
        "method": METHOD,
        "side_relation": "same",
        "derived_from": origin["id"],
        "exact_frame": {"kind": ctx.frame.kind, "derivation": ctx.frame.derivation},
        "straightened": straightened,
        "frozen_tilted": True,
        "blocks": dict(block_stats),
        "replay": "uv run --frozen packing-witness verify <this file>",
    }
    return document


def _hold_targets_for_regressions(
    regs: Sequence[Mapping[str, Any]],
    contacts: _WitnessContacts,
    after_partners: Mapping[str, Sequence[Sequence[str]]],
    active: set[int],
    held_pose: set[int],
) -> set[int]:
    newly_held: set[int] = set()
    for reg in regs:
        sq_idx = int(reg["square"])
        rule_name = str(reg["rule"])
        lost = set(contacts.partners[rule_name][sq_idx]) - set(
            after_partners[rule_name][sq_idx]
        )
        hold_targets: list[int] = []
        for partner_id in lost:
            p_idx = contacts.id_to_index.get(partner_id)
            if p_idx is not None and p_idx in active:
                hold_targets.append(p_idx)
        if sq_idx in active:
            hold_targets.append(sq_idx)
        for target in hold_targets:
            if target not in held_pose:
                newly_held.add(target)
                break
    return newly_held


def _judge_and_check_row7(
    candidate: Mapping[str, Any],
    ctx: _ProblemContext,
    before_summary: _DrawingSummary,
    *,
    house_verified: bool,
    origin_contacts: _WitnessContacts | None = None,
    origin_summary: _DrawingSummary | None = None,
    origin_verified: bool = True,
) -> tuple[
    _DrawingSummary,
    improvement_rule.Judgement,
    list[dict[str, Any]],
    list[dict[str, Any]],
]:
    """Measure `candidate`, judge under `improvement_rule`, and apply Policy Row 7."""
    ids = [sq["id"] for sq in ctx.witness["squares"]]
    after_summary = _measure_drawing(candidate)
    gains, worse = improvement_rule.compare(after_summary.measures, before_summary.measures)
    judgement = improvement_rule.judge(
        gains,
        worse,
        smaller=False,
        larger=False,
        exact_gain=not house_verified,
    )
    regs = driver.regressions(ctx.contacts.partners, after_summary.partners, ids)
    disallowed = improvement_rule.disallowed_row7_regressions(
        regs, before_summary.measures, after_summary.measures, judgement
    )
    if origin_contacts is not None and origin_summary is not None:
        o_gains, o_worse = improvement_rule.compare(
            after_summary.measures, origin_summary.measures
        )
        o_judge = improvement_rule.judge(
            o_gains,
            o_worse,
            smaller=False,
            larger=False,
            exact_gain=not origin_verified,
        )
        o_regs = driver.regressions(origin_contacts.partners, after_summary.partners, ids)
        o_disallowed = improvement_rule.disallowed_row7_regressions(
            o_regs, origin_summary.measures, after_summary.measures, o_judge
        )
        if not o_judge.improves:
            return after_summary, o_judge, regs, [*disallowed, *o_disallowed]
        if o_disallowed:
            return after_summary, judgement, regs, [*disallowed, *o_disallowed]
    return after_summary, judgement, regs, disallowed


def _search_cohesive_candidate(
    ctx: _ProblemContext,
    before_summary: _DrawingSummary,
    *,
    house_verified: bool,
    report: dict[str, Any],
    origin_witness: Mapping[str, Any] | None = None,
    origin_contacts: _WitnessContacts | None = None,
    origin_summary: _DrawingSummary | None = None,
    origin_verified: bool = True,
) -> tuple[dict[str, Any] | None, str | None, str]:
    """Primary Cohesive Gravity search with 4-corner selection and Row 7 seam gate."""
    n = len(ctx.frame.centers)
    held_pose: set[int] = set()
    last_status: str | None = "no-improvement"
    last_reason = "no improving cohesive candidate"

    for non_reg_round in range(1, 4):
        if time.perf_counter() >= ctx.deadline:
            return None, "refused", "time limit exceeded"

        snapped, xs_start, ys_start = _choose_feasible_snapped_cohesive(ctx, held_pose)
        if not snapped:
            return None, "no-change", "no movable axis squares after holding"

        cs_start = np.array(
            [1.0 if i in snapped else ctx.rots_f[i][0] for i in range(n)], dtype=float
        )
        ss_start = np.array(
            [0.0 if i in snapped else ctx.rots_f[i][1] for i in range(n)], dtype=float
        )
        mobile_mask = np.array([i in snapped for i in range(n)], dtype=bool)
        canonical_pose, candidates = cohesive_gravity_best4(
            ctx.side_f,
            xs_start,
            ys_start,
            cs_start,
            ss_start,
            mobile_mask=mobile_mask,
            deadline=ctx.deadline,
        )
        if not candidates:
            return None, "no-change", "no feasible cohesive gravity pose"

        first_disallowed: list[dict[str, Any]] = []
        first_active: set[int] = set()
        first_after_partners: dict[str, list[list[str]]] | None = None

        for cname, wx, wy, ac_used in candidates:
            if time.perf_counter() >= ctx.deadline:
                break
            exact_sol = _lift_and_repair_cohesive(ctx, snapped, wx, wy)
            if not exact_sol.ok:
                report["repair"] = exact_sol.stats
                last_status, last_reason = "refused", "exact-repair-incomplete"
                continue

            max_digits = _max_literal_digits(exact_sol.centers)
            if max_digits > MAX_LITERAL_DIGITS:
                last_status = "refused"
                last_reason = (
                    f"literal-too-large: {max_digits} digits exceeds {MAX_LITERAL_DIGITS}"
                )
                continue

            changed_squares = sum(
                1
                for i in range(n)
                if (
                    not scalars.equal(exact_sol.centers[i][0], ctx.frame.centers[i][0])
                    or not scalars.equal(exact_sol.centers[i][1], ctx.frame.centers[i][1])
                    or (i in exact_sol.active and i not in ctx.exact_axis_set)
                )
            )
            if changed_squares == 0:
                last_status, last_reason = "no-change", "no squares moved or straightened"
                continue

            block_stats = {
                "mode": "cohesive-gravity",
                "corner": cname,
                "canonical_pose": canonical_pose.record(),
                "analytic_center_tiebreak": ac_used,
                "x_groups": len(exact_sol.state.xgroups),
                "y_groups": len(exact_sol.state.ygroups),
                "x_wall_pins": sum(1 for p in exact_sol.state.x_pin if p is not None),
                "y_wall_pins": sum(1 for q in exact_sol.state.y_pin if q is not None),
                "active_axis_squares": len(exact_sol.active),
                "changed_squares": changed_squares,
                "max_literal_digits": max_digits,
                "non_regression_rounds": non_reg_round,
                **exact_sol.stats,
            }
            candidate = _build_view_document(
                ctx,
                exact_sol.centers,
                exact_sol.active,
                block_stats=block_stats,
                verified=True,
                origin_witness=origin_witness,
            )
            after_summary, judgement, regs, disallowed = _judge_and_check_row7(
                candidate,
                ctx,
                before_summary,
                house_verified=house_verified,
                origin_contacts=origin_contacts,
                origin_summary=origin_summary,
                origin_verified=origin_verified,
            )
            if not disallowed and judgement.improves:
                report["blocks"] = block_stats
                report["after"] = {
                    "measures": after_summary.measures,
                    "house_histogram": after_summary.house_histogram,
                    "stage_histogram": after_summary.stage_histogram,
                }
                report["improvement"] = {
                    "better": list(judgement.better),
                    "worse": list(judgement.worse),
                    "per_square_regressions": 0,
                    "admitted_seam_relocations": len(regs),
                    "seam_relocation_admitted": improvement_rule.seam_relocation_admitted(
                        regs, before_summary.measures, after_summary.measures, judgement
                    ),
                    "improves": True,
                    "reason": "",
                }
                return candidate, None, ""
            if disallowed and not first_disallowed:
                first_disallowed = disallowed
                first_active = exact_sol.active
                first_after_partners = after_summary.partners
                last_status = "refused"
                last_reason = f"Policy Row 7: {len(disallowed)} disallowed contact regressions"
            elif not judgement.improves:
                last_status = "no-improvement"
                last_reason = judgement.reason or "no gain"

        if first_disallowed and first_after_partners is not None:
            newly_held = _hold_targets_for_regressions(
                first_disallowed,
                ctx.contacts,
                first_after_partners,
                first_active,
                held_pose,
            )
            if not newly_held:
                report["regressions"] = first_disallowed[:16]
                break
            held_pose |= newly_held
            continue
        break

    return None, last_status, last_reason


def _search_rigid_fallback_candidate(
    ctx: _ProblemContext,
    before_summary: _DrawingSummary,
    *,
    house_verified: bool,
    report: dict[str, Any],
    origin_witness: Mapping[str, Any] | None = None,
    origin_contacts: _WitnessContacts | None = None,
    origin_summary: _DrawingSummary | None = None,
    origin_verified: bool = True,
) -> tuple[dict[str, Any] | None, str | None, str]:
    """Rigid kept-contact fallback (`regularize_grid_blocks/1` mode) + Row 7 gate."""
    n = len(ctx.frame.centers)
    held_pose: set[int] = set()
    outcome: tuple[dict[str, Any] | None, str | None, str] = (
        None,
        "refused",
        "exhausted non-regression rounds",
    )

    for non_reg_round in range(1, MAX_NON_REGRESSION_ROUNDS + 1):
        if time.perf_counter() >= ctx.deadline:
            outcome = (None, "refused", "time limit exceeded")
            break

        feasible = _choose_feasible_snapped(ctx, held_pose)
        if not feasible.axis_idx:
            outcome = (None, "no-change", "no movable axis squares after holding")
            break

        sol_x, edges = _run_irl1_lp(ctx, feasible)
        if sol_x is None:
            outcome = (None, "refused", "irl1-lp-failed")
            break

        m = len(feasible.axis_idx)
        x_ref = [float(sol_x[2 * k]) for k in range(m)]
        y_ref = [float(sol_x[2 * k + 1]) for k in range(m)]
        state = _extract_group_state(m, sol_x, edges, ctx)
        exact_sol = _realize_and_repair_exact(ctx, feasible, state, x_ref, y_ref)
        if not exact_sol.ok:
            report["repair"] = exact_sol.stats
            outcome = (None, "refused", "exact-repair-incomplete")
            break

        max_digits = _max_literal_digits(exact_sol.centers)
        if max_digits > MAX_LITERAL_DIGITS:
            outcome = (
                None,
                "refused",
                f"literal-too-large: {max_digits} digits exceeds {MAX_LITERAL_DIGITS}",
            )
            break

        changed_squares = sum(
            1
            for i in range(n)
            if (
                not scalars.equal(exact_sol.centers[i][0], ctx.frame.centers[i][0])
                or not scalars.equal(exact_sol.centers[i][1], ctx.frame.centers[i][1])
                or (i in exact_sol.active and i not in ctx.exact_axis_set)
            )
        )
        if changed_squares == 0:
            outcome = (None, "no-change", "no squares moved or straightened")
            break

        block_stats = {
            "mode": "rigid-fallback",
            "x_groups": len(exact_sol.state.xgroups),
            "y_groups": len(exact_sol.state.ygroups),
            "x_wall_pins": sum(1 for p in exact_sol.state.x_pin if p is not None),
            "y_wall_pins": sum(1 for q in exact_sol.state.y_pin if q is not None),
            "active_axis_squares": len(exact_sol.active),
            "changed_squares": changed_squares,
            "max_literal_digits": max_digits,
            "non_regression_rounds": non_reg_round,
            **exact_sol.stats,
        }
        candidate = _build_view_document(
            ctx,
            exact_sol.centers,
            exact_sol.active,
            block_stats=block_stats,
            verified=True,
            origin_witness=origin_witness,
        )
        after_summary, judgement, regs, disallowed = _judge_and_check_row7(
            candidate,
            ctx,
            before_summary,
            house_verified=house_verified,
            origin_contacts=origin_contacts,
            origin_summary=origin_summary,
            origin_verified=origin_verified,
        )
        if disallowed:
            newly_held = _hold_targets_for_regressions(
                disallowed, ctx.contacts, after_summary.partners, exact_sol.active, held_pose
            )
            if not newly_held:
                report["regressions"] = disallowed[:16]
                outcome = (
                    None,
                    "refused",
                    f"Policy Row 7: {len(disallowed)} unresolvable contact regressions",
                )
                break
            held_pose |= newly_held
            continue

        report["blocks"] = block_stats
        report["after"] = {
            "measures": after_summary.measures,
            "house_histogram": after_summary.house_histogram,
            "stage_histogram": after_summary.stage_histogram,
        }
        report["improvement"] = {
            "better": list(judgement.better),
            "worse": list(judgement.worse),
            "per_square_regressions": 0,
            "admitted_seam_relocations": len(regs),
            "seam_relocation_admitted": improvement_rule.seam_relocation_admitted(
                regs, before_summary.measures, after_summary.measures, judgement
            ),
            "improves": judgement.improves,
            "reason": judgement.reason,
        }
        outcome = (
            (candidate, None, "")
            if judgement.improves
            else (None, "no-improvement", judgement.reason or "no gain")
        )
        break

    return outcome


def _search_admitted_candidate(
    ctx: _ProblemContext,
    before_summary: _DrawingSummary,
    *,
    house_verified: bool,
    report: dict[str, Any],
    origin_witness: Mapping[str, Any] | None = None,
    origin_contacts: _WitnessContacts | None = None,
    origin_summary: _DrawingSummary | None = None,
    origin_verified: bool = True,
) -> tuple[dict[str, Any] | None, str | None, str]:
    """Run Cohesive Gravity primary search, falling back to rigid kept-contact mode."""
    candidate, fail_status, fail_reason = _search_cohesive_candidate(
        ctx,
        before_summary,
        house_verified=house_verified,
        report=report,
        origin_witness=origin_witness,
        origin_contacts=origin_contacts,
        origin_summary=origin_summary,
        origin_verified=origin_verified,
    )
    if candidate is not None:
        return candidate, None, ""
    if fail_status == "no-change" and not (ctx.cand_axis - ctx.exact_axis_set):
        return None, fail_status, fail_reason
    if time.perf_counter() >= ctx.deadline:
        return None, fail_status, fail_reason

    fallback, fb_status, fb_reason = _search_rigid_fallback_candidate(
        ctx,
        before_summary,
        house_verified=house_verified,
        report=report,
        origin_witness=origin_witness,
        origin_contacts=origin_contacts,
        origin_summary=origin_summary,
        origin_verified=origin_verified,
    )
    if fallback is not None:
        return fallback, None, ""
    return None, fail_status or fb_status, fail_reason or fb_reason


def regularize(
    witness: Mapping[str, Any],
    *,
    near_axis_degrees: float = NEAR_AXIS_DEGREES,
    trust: float = TRUST,
    time_limit: float = TIME_LIMIT,
    source_witness: Mapping[str, Any] | None = None,
) -> tuple[dict[str, Any] | None, dict[str, Any]]:
    """Regularize a witness's grid blocks at `s_W` with Cohesive Gravity and exact verification.

    When `source_witness` is supplied (for refining an already-regularized view), geometry
    starts from `witness` while view metadata (`id`, `derived_from`, `source`, `claim`)
    tracks `source_witness` and strict improvement + Policy Row 7 seam-relocation admission
    are enforced against BOTH `witness` and `source_witness`.

    Returns `(view_dict, report_dict)` where `view_dict` is a fully schema-validated,
    two-route exact-verified `Witness/v2` dictionary that strictly improves under
    `devtools.improvement_rule` with zero disallowed Policy Row 7 regressions,
    or `(None, report_dict)` if no improving exact view is produced.
    """
    if not (math.isfinite(near_axis_degrees) and near_axis_degrees > 0.0):
        raise GridBlocksError(f"near_axis_degrees must be positive: {near_axis_degrees}")
    if not (math.isfinite(trust) and trust > 0.0):
        raise GridBlocksError(f"trust must be positive: {trust}")
    if not (math.isfinite(time_limit) and time_limit > 0.0):
        raise GridBlocksError(f"time_limit must be positive: {time_limit}")

    origin = witness if source_witness is None else source_witness
    started = time.perf_counter()
    report: dict[str, Any] = {
        "generator": ALGORITHM,
        "n": int(witness["n"]),
        "witness_id": str(origin["id"]),
        "settings": {
            "near_axis_degrees": near_axis_degrees,
            "trust": trust,
            "time_limit": time_limit,
            "edge_tol": COHESIVE_EDGE_TOL,
            "gravity_weight": COHESIVE_GRAVITY_WEIGHT,
        },
        "status": "refused",
        "refusal": None,
        "seconds": {},
    }

    try:
        frame = same.exact_frame(witness, number_field=True)
    except same.SameSideError as error:
        report["refusal"] = f"no-exact-frame: {error.detail}"
        report["seconds"]["total"] = round(time.perf_counter() - started, 3)
        return None, report

    tilts = [_tilt_degrees(r) for r in frame.rotations]
    cand_axis = {i for i, tilt in enumerate(tilts) if tilt < near_axis_degrees}
    if not cand_axis:
        report["status"] = "no-change"
        report["refusal"] = "no axis or near-axis squares"
        report["seconds"]["total"] = round(time.perf_counter() - started, 3)
        return None, report

    xs = [float(x) for x, _ in frame.centers]
    ys = [float(y) for _, y in frame.centers]
    reach = math.sqrt(2.0) + 2.0 * math.sqrt(2.0) * trust + 0.1
    contacts = _extract_witness_contacts(witness)
    ctx = _ProblemContext(
        witness=witness,
        frame=frame,
        field=scalars.field_of(witness),
        side_exact=frame.side,
        side_f=float(frame.side),
        xs=xs,
        ys=ys,
        rots_f=[(float(r[0]), float(r[1])) for r in frame.rotations],
        tilts=tilts,
        exact_axis_set={i for i, r in enumerate(frame.rotations) if _is_exact_axis_rotation(r)},
        cand_axis=cand_axis,
        contacts=contacts,
        nearby=_nearby_pairs(xs, ys, reach),
        trust=trust,
        deadline=started + time_limit,
    )
    before_summary = _measure_drawing(witness, partners=contacts.partners)
    report["before"] = {
        "measures": before_summary.measures,
        "house_histogram": before_summary.house_histogram,
        "stage_histogram": before_summary.stage_histogram,
    }
    house_verified = (witness.get("claim") or {}).get("coordinate_provenance") == "verified"

    origin_contacts: _WitnessContacts | None = None
    origin_summary: _DrawingSummary | None = None
    origin_verified = True
    if source_witness is not None:
        origin_contacts = _extract_witness_contacts(source_witness)
        origin_summary = _measure_drawing(source_witness, partners=origin_contacts.partners)
        origin_verified = (source_witness.get("claim") or {}).get(
            "coordinate_provenance"
        ) == "verified"

    candidate, fail_status, fail_reason = _search_admitted_candidate(
        ctx,
        before_summary,
        house_verified=house_verified,
        report=report,
        origin_witness=source_witness,
        origin_contacts=origin_contacts,
        origin_summary=origin_summary,
        origin_verified=origin_verified,
    )
    if candidate is None:
        report["status"] = fail_status or "refused"
        report["refusal"] = fail_reason
        report["seconds"]["total"] = round(time.perf_counter() - started, 3)
        return None, report

    report["seconds"]["solve"] = round(time.perf_counter() - started, 3)

    n = len(frame.centers)
    text = witness_document(candidate)
    parsed_doc = load_yaml(text)
    validate_witness_document(
        parsed_doc,
        path=Path(f"n-{n:04d}-regularized.yaml"),
        fallback_schema=WITNESS_SCHEMA,
    )
    parsed_view: dict[str, Any] = dict(parsed_doc["witness"])

    verify_started = time.perf_counter()
    verdicts = _verify_both_routes(parsed_view)
    report["seconds"]["verify"] = round(time.perf_counter() - verify_started, 3)
    report["routes"] = verdicts
    report["seconds"]["total"] = round(time.perf_counter() - started, 3)

    exact_ok = bool(verdicts["exact_verify"]["passed"])
    indep_ok = bool(verdicts["independent"]["passed"])
    if not (exact_ok and indep_ok):
        report["status"] = "refused"
        report["refusal"] = (
            "routes-disagree" if (exact_ok or indep_ok) else "exact-route-refused"
        )
        return None, report

    report["status"] = "regularized"
    report["refusal"] = None
    return parsed_view, report


# --------------------------------------------------------------------------------------
# Atlas admission for n = 1..324
# --------------------------------------------------------------------------------------


def _atlas_default_candidates(root: Path = REPO) -> list[int]:
    """Return all atlas counts whose currently drawn default picture has uneven/light/near."""
    defaults_path = root / "packing/atlas/known-best/default-drawings.json"
    states = json.loads(defaults_path.read_text(encoding="utf-8")).get("states") or []
    counts: list[int] = []
    for state in states:
        measures = state.get("measures") or {}
        if (
            int(measures.get("uneven_axis") or 0) > 0
            or int(measures.get("light_axis") or 0) > 0
            or int(measures.get("near_axis") or 0) > 0
        ):
            counts.append(int(state["n"]))
    return sorted(counts)


def _evaluate_atlas_count(
    task: tuple[int, str, float, float, float, Path],
) -> tuple[int, driver.Admitted | None, dict[str, Any]]:
    """Run Cohesive Gravity on one 1..324 atlas count and build `driver.Admitted` if won."""
    from devtools import regularize_axis_components as axis  # noqa: PLC0415
    from devtools import regularize_grid_slack as grid  # noqa: PLC0415

    n, run_id, near_axis_degrees, trust, time_limit, root = task
    house_path = root / f"packing/witnesses/known-best/n-{n:03d}.yaml"
    data = house_path.read_bytes()
    house: dict[str, Any] = load_yaml(data.decode("utf-8"))["witness"]

    index = json.loads((root / driver.LAYER_INDEX_PATH).read_text(encoding="utf-8"))
    entry = next((row for row in index["entries"] if int(row["n"]) == n), None)
    if entry is not None and entry.get("review") is not None:
        return (
            n,
            None,
            {
                "generator": ALGORITHM,
                "n": n,
                "status": "no-change",
                "refusal": "owner review record holds current view (reviews.yaml)",
                "seconds": {"total": 0.0},
                "from_current": True,
            },
        )
    defaults = json.loads(
        (root / "packing/atlas/known-best/default-drawings.json").read_text(encoding="utf-8")
    )
    state_entry = next((row for row in defaults["states"] if int(row["n"]) == n), None)
    draws_view = (
        state_entry is not None
        and state_entry.get("drawn") == "view"
        and entry is not None
        and entry.get("status") == "regularized"
        and bool(entry.get("view"))
    )

    start_witness = house
    source_witness: Mapping[str, Any] | None = None
    if draws_view and entry is not None:
        view_file = root / str(entry["view"]["path"])
        if view_file.is_file():
            current_view: dict[str, Any] = load_yaml(
                gzip.decompress(view_file.read_bytes()).decode("utf-8")
            )["witness"]
            # Only refine an existing view when it sits at the witness's exact side.
            if entry.get("side", {}).get("relation") in (None, "same"):
                start_witness = current_view
                source_witness = house

    view, report = regularize(
        start_witness,
        near_axis_degrees=near_axis_degrees,
        trust=trust,
        time_limit=time_limit,
        source_witness=source_witness,
    )
    report["from_current"] = source_witness is not None
    if view is None:
        return n, None, report

    side_exact = scalars.parse(view["side"], scalars.field_of(view))
    printed = grid.own_side(house)
    facts = driver.case_facts(n)
    bound = driver.verified_bound(facts)
    if bound is not None:
        cmp_bound = bound.compare(side_exact)
        if cmp_bound is None or cmp_bound != 0:
            if cmp_bound is None:
                report["status"] = "refused"
                report["refusal"] = f"unreadable bound U: {bound.unread}"
                return n, None, report
            if cmp_bound < 0:
                report["status"] = "refused"
                report["refusal"] = "row 3: view side below verified upper bound U"
                return n, None, report
            if cmp_bound > 0 and n not in axis.ABOVE_U:
                report["status"] = "refused"
                report["refusal"] = "row 4: view side above verified upper bound U"
                return n, None, report

    relation = driver.side_relation(side_exact, printed, driver.upper_bound(facts))
    if relation not in {"same", "bound"}:
        report["status"] = "refused"
        report["refusal"] = f"row 4: unsupported side relation {relation!r}"
        return n, None, report

    frame = driver.source_frame(house)
    m_side, m_placements = driver.measured_geometry(view)
    ref_side = frame.side if frame.side is not None else Fraction(frame.side_text)
    raw_ident = driver.identity(
        (m_side, m_placements), (ref_side, frame.placements), (), "witness"
    )
    ident_fields = axis.measured_identity(house, view)
    identity: dict[str, Any] = {
        "basis": "measured",
        "measured_in": driver.LAYER_INDEX_PATH,
        **ident_fields,
    }

    before_partners = driver.contact_partners(house)
    after_partners = driver.contact_partners(view)
    contacts = {
        rule: {
            "before": driver.histogram(before_partners[rule]),
            "after": driver.histogram(after_partners[rule]),
        }
        for rule in ("house", "stage")
    }

    imp = report.get("improvement") or {}
    admitted_seams = int(imp.get("admitted_seam_relocations") or 0)
    reason = (
        f"every admission condition holds (Policy Row 7 seam-relocation amendment "
        f"admitted {admitted_seams} single-step non-light drop"
        f"{'' if admitted_seams == 1 else 's'})"
        if admitted_seams > 0
        else "every admission condition holds"
    )
    regularization: dict[str, Any] = {
        "n": n,
        "of_witness": str(house["id"]),
        "provenance": driver.packing_credit(
            facts, (house.get("source") or {}).get("key"), relation
        ),
        "by": "project",
        "method": METHOD,
        "side": "same" if relation == "same" else "solved",
        "identity": identity,
    }
    routes = report.get("routes") or {}
    provenance = {
        "generator": ALGORITHM,
        "from_current": source_witness is not None,
        "mode": (report.get("blocks") or {}).get("mode", "cohesive-gravity"),
        "selected_corner": (report.get("blocks") or {}).get("corner"),
        "seam_relocation_admitted": bool(imp.get("seam_relocation_admitted")),
        "admitted_seam_relocations": admitted_seams,
        "max_literal_digits": (report.get("blocks") or {}).get("max_literal_digits"),
    }
    view_minus_reported = (
        "0.000e+00"
        if printed is not None and scalars.equal(side_exact, printed)
        else (f"{float(side_exact) - float(printed):.3e}" if printed is not None else "-")
    )
    admitted = driver.Admitted(
        n=n,
        generator=ALGORITHM,
        run={"id": run_id, "output": "same"},
        source={
            "witness": f"packing/witnesses/known-best/n-{n:03d}.yaml",
            "id": str(house["id"]),
            "scalar_kind": str(house["scalar"]["kind"]),
            "sha256": hashlib.sha256(data).hexdigest(),
        },
        side={
            "reported": str(house["side"]),
            "view": str(view["side"]),
            "relation": relation,
            "view_minus_reported": view_minus_reported,
            "view_minus_verified_upper_bound": (
                f"{bound.difference(side_exact):.3e}" if bound is not None else None
            ),
        },
        view=dict(view),
        provenance=provenance,
        routes={
            "repository_verifier": bool((routes.get("exact_verify") or {}).get("passed")),
            "independent_checker": bool((routes.get("independent") or {}).get("passed")),
        },
        decision={"row": 10, "decision": "admit", "reason": reason},
        measured={
            "identity_by": (
                f"{driver.IDENTITY_BY}, in devtools.regularize_grid_blocks, "
                "measured against this checkout's witness"
            ),
            "shades_by": (
                f"{driver.SHADES_BY}, in devtools.regularize_grid_blocks, "
                "measured against this checkout's witness"
            ),
            "contacts": contacts,
            "symmetry": int(raw_ident.get("symmetry") or 0),
            "regressions": 0,
            "level": None,
            "groups": [],
        },
        regularization=regularization,
        house_after=list(contacts["house"]["after"]),
    )
    return n, admitted, report


def admit_atlas(
    counts: Sequence[int] | None = None,
    *,
    run_id: str | None = None,
    near_axis_degrees: float = NEAR_AXIS_DEGREES,
    trust: float = TRUST,
    time_limit: float = TIME_LIMIT,
    workers: int = 1,
    dry_run: bool = False,
    root: Path = REPO,
) -> dict[str, Any]:
    """Run `regularize_grid_blocks/2` over `1..324` atlas counts and admit strict winners."""
    selected = (
        sorted(set(counts)) if counts is not None else _atlas_default_candidates(root=root)
    )
    chosen_run_id = run_id or f"grid-blocks-v2-{datetime.now(UTC).date().isoformat()}"
    started = time.perf_counter()
    tasks = [(n, chosen_run_id, near_axis_degrees, trust, time_limit, root) for n in selected]
    results: list[tuple[int, driver.Admitted | None, dict[str, Any]]] = []
    if workers > 1 and len(tasks) > 1:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            futures = [pool.submit(_evaluate_atlas_count, task) for task in tasks]
            results = [future.result() for future in as_completed(futures)]
    else:
        results = [_evaluate_atlas_count(task) for task in tasks]
    results.sort(key=lambda item: item[0])
    wall_seconds = time.perf_counter() - started
    cpu_seconds = sum(
        float((rep.get("seconds") or {}).get("total") or 0.0) for _n, _adm, rep in results
    )

    admitted_list = [adm for _n, adm, _rep in results if adm is not None]
    decisions: dict[str, int] = {}
    per_count: list[dict[str, Any]] = []
    for n, adm, rep in results:
        label = "admit" if adm is not None else str(rep.get("status") or "refused")
        decisions[label] = decisions.get(label, 0) + 1
        entry_summary: dict[str, Any] = {
            "n": n,
            "status": label,
            "from_current": bool(rep.get("from_current")),
            "seconds": (rep.get("seconds") or {}).get("total"),
            "refusal": rep.get("refusal"),
        }
        if adm is not None:
            before_m = (rep.get("before") or {}).get("measures") or {}
            after_m = (rep.get("after") or {}).get("measures") or {}
            entry_summary["before"] = before_m
            entry_summary["after"] = after_m
            entry_summary["better"] = (rep.get("improvement") or {}).get("better")
            entry_summary["admitted_seam_relocations"] = (rep.get("improvement") or {}).get(
                "admitted_seam_relocations", 0
            )
            entry_summary["corner"] = (rep.get("blocks") or {}).get("corner")
            entry_summary["digits"] = (rep.get("blocks") or {}).get("max_literal_digits")
        per_count.append(entry_summary)

    write_summary: dict[str, Any] = {
        "written": [],
        "kept_current": [],
        "kept_why": {},
        "excluded": [],
    }
    if admitted_list and not dry_run:
        gen_block = {
            "tool": "packing/devtools/regularize_grid_blocks.py",
            "generated_by": (
                "python -m devtools.regularize_grid_blocks --admit-atlas --n N ... "
                "--run-id RUN_ID"
            ),
            "method": METHOD,
            "credit": CREDIT,
            "settings": {
                "near_axis_degrees": near_axis_degrees,
                "trust": trust,
                "time_limit": time_limit,
                "edge_tol": COHESIVE_EDGE_TOL,
                "wall_tol": COHESIVE_WALL_TOL,
                "gravity_weight": COHESIVE_GRAVITY_WEIGHT,
            },
        }
        run_block = {
            "id": chosen_run_id,
            "generator": ALGORITHM,
            "finished": datetime.now(UTC).date().isoformat(),
            "parameters": {
                "near_axis_degrees": near_axis_degrees,
                "trust": trust,
                "time_limit": time_limit,
                "edge_tol": COHESIVE_EDGE_TOL,
                "wall_tol": COHESIVE_WALL_TOL,
                "gravity_weight": COHESIVE_GRAVITY_WEIGHT,
                "from_current": True,
            },
            "counts": len(selected),
            "decisions": dict(sorted(decisions.items())),
            "cost": {
                "cpu_seconds": round(cpu_seconds, 2),
                "wall_seconds": round(wall_seconds, 2),
                "workers": workers,
            },
        }
        write_summary = driver.admit_views(
            admitted_list, root, generators={ALGORITHM: gen_block}, runs=[run_block]
        )

    return {
        "generator": ALGORITHM,
        "run_id": chosen_run_id,
        "evaluated": len(selected),
        "admitted_candidates": [adm.n for adm in admitted_list],
        "decisions": dict(sorted(decisions.items())),
        "wall_seconds": round(wall_seconds, 2),
        "cpu_seconds": round(cpu_seconds, 2),
        "workers": workers,
        "dry_run": dry_run,
        "write": write_summary,
        "counts": per_count,
    }


# --------------------------------------------------------------------------------------
# Command line
# --------------------------------------------------------------------------------------


def _guard_output(path: Path) -> Path:
    resolved = path.resolve()
    for forbidden in FORBIDDEN_OUTPUT_ROOTS:
        if resolved.is_relative_to(forbidden.resolve()):
            raise GridBlocksError(f"refusing to write a regularized view under {forbidden}")
    return resolved


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Regularize a witness's grid blocks at s_W with exact verification."
    )
    p.add_argument("witness", nargs="?", type=Path, help="source Witness/v2 YAML file")
    p.add_argument("--output", type=Path, help="where to write the regularized Witness/v2 YAML")
    p.add_argument(
        "--admit-atlas",
        action="store_true",
        help="run over 1..324 atlas counts and admit strict winners into the regularized layer",
    )
    p.add_argument(
        "--n", type=int, nargs="+", help="atlas counts to evaluate with --admit-atlas"
    )
    p.add_argument("--run-id", type=str, help="run id recorded in index.json for --admit-atlas")
    p.add_argument("--workers", type=int, default=1, help="worker processes for --admit-atlas")
    p.add_argument(
        "--dry-run", action="store_true", help="evaluate --admit-atlas without writing files"
    )
    p.add_argument("--near-axis-degrees", type=float, default=NEAR_AXIS_DEGREES)
    p.add_argument("--trust", type=float, default=TRUST)
    p.add_argument("--time-limit", type=float, default=TIME_LIMIT)
    p.add_argument("--json", action="store_true", help="print the report as JSON")
    return p


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if args.admit_atlas:
        summary = admit_atlas(
            args.n,
            run_id=args.run_id,
            near_axis_degrees=args.near_axis_degrees,
            trust=args.trust,
            time_limit=args.time_limit,
            workers=max(1, args.workers),
            dry_run=args.dry_run,
        )
        if args.json:
            print(json.dumps(summary, indent=2, default=str))
        else:
            print(
                f"{ALGORITHM} --admit-atlas: evaluated={summary['evaluated']} "
                f"admitted={len(summary['admitted_candidates'])} "
                f"written={summary['write']['written']} "
                f"wall={summary['wall_seconds']}s cpu={summary['cpu_seconds']}s"
            )
            for row in summary["counts"]:
                if row["status"] == "admit":
                    b, a = row["before"], row["after"]
                    print(
                        f"  n={row['n']:3d}: house {b['house_total']}->{a['house_total']} "
                        f"stage {b['stage_total']}->{a['stage_total']} "
                        f"light {b['light_axis']}->{a['light_axis']} "
                        f"uneven {b['uneven_axis']}->{a['uneven_axis']} "
                        f"seams={row['admitted_seam_relocations']} "
                        f"corner={row['corner']} digits={row['digits']} ({row['seconds']}s)"
                    )
        return 0
    if args.witness is None:
        raise GridBlocksError("provide a WITNESS path or pass --admit-atlas")
    witness = load_witness(args.witness, fallback_schema=WITNESS_SCHEMA)
    view, report = regularize(
        witness,
        near_axis_degrees=args.near_axis_degrees,
        trust=args.trust,
        time_limit=args.time_limit,
    )
    if view is not None and args.output is not None:
        output = _guard_output(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        with atomic_output_file(output) as tmp:
            tmp.write_text(witness_document(view), encoding="utf-8")
        report["output"] = str(output)
    if args.json:
        print(json.dumps(report, indent=2, default=str))
    else:
        status = report["status"]
        refusal = f" ({report['refusal']})" if report.get("refusal") else ""
        solve_s = report["seconds"].get("solve", 0)
        total_s = report["seconds"].get("total", 0)
        print(
            f"{ALGORITHM}: n={report['n']} {status}{refusal} solve={solve_s}s total={total_s}s"
        )
    return 0 if view is not None else 1


if __name__ == "__main__":
    raise SystemExit(main())
