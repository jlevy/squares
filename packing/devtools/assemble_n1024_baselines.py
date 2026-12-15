"""Assemble, exact-verify, and inventory Tier A/B baselines for n = 325..1024.

Covers four deterministic analytical and in-repo baseline layers beyond the
``n = 1..324`` case corpus:

1. **Friedman off-centre Q(sqrt(2)) family** (`cases.gobel_offcentre.packing`):
   enumerates every admissible ``(a, b)`` with ``325 <= count(a, b) <= 1024``,
   builds and exact-verifies every packing over ``Q(sqrt(2))`` (shape, container
   bounds ``[0, s]^2``, and exact spatial-filtered separating-axis non-overlap),
   compares exact sides against the trivial grid ``ceil(sqrt(n))``, centered
   Göbel (`devtools.goebel_construction`), and current ``beyond_horizon_claims``
   (`packing/frontier/source-coverage.yaml`), and verifies exact monotonicity
   deletions (including ``367 <- 368`` and ``848 <- 849``).
2. **Göbel constructions** (`devtools.goebel_construction`, `cases.gobel_family`,
   `cases.gobel_strip`, and corner-touching Göbel strips): enumerates all 47
   admissible Göbel members and all 27 ``goebel_only`` counts in ``325..1024``,
   verifies exact algebraic admissibility and side formulas, and exact-verifies
   full ``Q(sqrt(2))`` geometry for every ``goebel_only`` count (and every Göbel
   family member when ``--verify-all-goebel`` is passed).
3. **All 18 L-border recipes** in current ``beyond_horizon_claims``: locates
   every recipe-backed current row across retained ``recipe-decisions.json``
   receipts, verifies parent SHA-256 and `devtools.construction_checker`
   invariants, materializes explicit exact rational coordinates via
   `construction_checker.write_out`, exact-verifies every materialized packing
   on both `sqpack.verify` and `devtools.check_rational_witness_independent`
   predicates over ``Q`` (via ``gmpy2.mpq``), and checks exact side agreement
   against ``source-coverage.yaml``.
4. **All 17 monotonicity gaps** in current ``beyond_horizon_claims``: reproduces
   the exact 17 counts where ``s(n) > s(n_donor)`` for some ``n_donor > n`` from
   `devtools.audit_n1024_sources.check_bh_monotonicity`, resolves minimal-side
   donors both within current ``beyond_horizon_claims`` and with Friedman
   off-centre ``368/626/849`` included, and directly exact-verifies the deleted
   ``n``-square packings from their retained local certificates or exact
   ``Q(sqrt(2))`` constructions.

Run from ``packing/`` with the project interpreter::

    packing/.venv/bin/python3 -m devtools.assemble_n1024_baselines --summary
    packing/.venv/bin/python3 -m devtools.assemble_n1024_baselines \\
        --verify-all-goebel \\
        --json-out /tmp/n1024-baselines.json \\
        --export-witnesses-dir /tmp/n1024-witnesses
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from decimal import Decimal, localcontext
from fractions import Fraction
from functools import cmp_to_key
from pathlib import Path
from typing import Any, Literal

import mpmath as mp
import yaml
from gmpy2 import mpq
from strif import atomic_output_file

from cases.gobel_family import packing as gobel_family
from cases.gobel_offcentre import packing as offcentre_packing
from cases.gobel_strip import packing as gobel_strip
from devtools import audit_n1024_sources as audit
from devtools import check_rational_witness_independent as independent
from devtools import construction_checker as checker
from devtools import evand_exact_certificates as legacy
from devtools import goebel_construction as goebel
from devtools.retained_data import read_retained_bytes, read_retained_text
from sqpack.field import FieldElement, NumberField
from sqpack.verify import check_unit_squares, edge_axes, project
from sqpack.witness import witness_envelope

ROOT = Path(__file__).resolve().parent.parent
REPO = ROOT.parent
WITNESS_SCHEMA = ROOT / "witnesses" / "witness.schema.yaml"
DEFAULT_N_MIN = audit.CORPUS_HORIZON + 1
DEFAULT_N_MAX = audit.DEFAULT_N_MAX

#: Retained packets carrying `receipts/recipe-decisions.json` and the `source_id`
#: each packet backs for recipe rows in `packing/frontier/source-coverage.yaml`.
RECIPE_PACKET_SOURCES: tuple[tuple[str, str], ...] = (
    ("couzo-43f666c-2026-10-24", "couzo-43f666c-2026-10-24"),
    ("couzo-issue763-2026-10-23", "couzo-issue763-2026-10-23-recipes"),
)

type Q2 = tuple[Fraction, Fraction]
type Q2Point = tuple[Q2, Q2]
type Q2Square = list[Q2Point]
type Z2 = tuple[int, int]
type Z2Point = tuple[Z2, Z2]
type Z2Square = list[Z2Point]

_Z2_ZERO: Z2 = (0, 0)
_MP_DISPLAY_DIGITS = 50
_CEILING_PLACES = 12


@dataclass(frozen=True, slots=True)
class ExactVerificationReport:
    """Deterministic exact verification summary for one packing."""

    valid: bool
    n: int
    all_pairs: int
    candidate_pairs: int
    pairs_swept: int
    touching_pairs: int
    strict_pairs: int
    container_contacts: int
    failures: tuple[str, ...]
    field: str

    def to_dict(self) -> dict[str, Any]:
        """Serialize to a deterministic JSON-compatible mapping."""
        return {
            "valid": self.valid,
            "n": self.n,
            "field": self.field,
            "all_pairs": self.all_pairs,
            "candidate_pairs": self.candidate_pairs,
            "pairs_swept": self.pairs_swept,
            "touching_pairs": self.touching_pairs,
            "strict_pairs": self.strict_pairs,
            "container_contacts": self.container_contacts,
            "failure_count": len(self.failures),
            "failures": list(self.failures[:20]),
        }


# ---------------------------------------------------------------------------
# Exact Q(sqrt(2)) arithmetic, projections, and Z[sqrt(2)] verifier
# ---------------------------------------------------------------------------


def _i2_sign(a: int, b: int) -> int:
    """Exact sign of ``a + b*sqrt(2)`` for integers ``a, b`` (no floats)."""
    if a == 0 and b == 0:
        return 0
    if a >= 0 and b >= 0:
        return 1
    if a <= 0 and b <= 0:
        return -1
    aa = a * a
    bb2 = 2 * b * b
    if aa > bb2:
        return 1 if a > 0 else -1
    return 1 if b > 0 else -1


def q2_sign(value: Q2) -> int:
    """Exact sign of ``p + q*sqrt(2)`` for rational ``p, q``."""
    p, q = value
    if p == 0 and q == 0:
        return 0
    if p >= 0 and q >= 0:
        return 1
    if p <= 0 and q <= 0:
        return -1
    lhs = p * p
    rhs = 2 * q * q
    if lhs > rhs:
        return 1 if p > 0 else -1
    return 1 if q > 0 else -1


def q2_compare_fraction(value: Q2, other: Fraction) -> int:
    """Exact sign of ``value - other``: -1 below, 0 equal, +1 above."""
    return q2_sign((value[0] - other, value[1]))


def q2_text(value: Q2) -> str:
    """Format ``p + q*sqrt(2)`` as ``devtools.goebel_construction.Form.text`` does."""
    return f"{value[0]} + {value[1]}*sqrt(2)"


def q2_decimal_mp(value: Q2, *, digits: int = _MP_DISPLAY_DIGITS) -> str:
    """Project ``p + q*sqrt(2)`` to ``digits`` significant digits via ``mpmath``."""
    p, q = value
    with mp.workdps(digits + 20):
        val = mp.mpf(p.numerator) / mp.mpf(p.denominator) + (
            mp.mpf(q.numerator) / mp.mpf(q.denominator)
        ) * mp.sqrt(2)
        return str(mp.nstr(val, digits))


def q2_ceiling_decimal(value: Q2, places: int = _CEILING_PLACES) -> str:
    """Exact upward rounding of ``p + q*sqrt(2)`` to ``places`` decimal places."""
    p, q = value
    scale = 10**places
    denom = math.lcm(p.denominator, q.denominator)
    a = p.numerator * scale * (denom // p.denominator)
    b = q.numerator * scale * (denom // q.denominator)
    if b == 0:
        scaled = -(-a // denom)
    else:
        root = math.isqrt(2 * b * b)
        floor_num = a + root if b > 0 else a - root - 1
        scaled = (floor_num // denom) + 1
    with localcontext() as ctx:
        ctx.prec = max(60, places + 30)
        return str(Decimal(scaled).scaleb(-places))


def _z2_project(pts: Sequence[Z2Point], normal: Z2Point) -> tuple[Z2, Z2]:
    """Exact projection interval ``(lo, hi)`` of a ``Z[sqrt(2)]`` square onto ``normal``."""
    (nx0, nx1), (ny0, ny1) = normal
    p0x, p0y = pts[0]
    lo0 = hi0 = nx0 * p0x[0] + 2 * nx1 * p0x[1] + ny0 * p0y[0] + 2 * ny1 * p0y[1]
    lo1 = hi1 = nx0 * p0x[1] + nx1 * p0x[0] + ny0 * p0y[1] + ny1 * p0y[0]
    for (px0, px1), (py0, py1) in pts[1:]:
        v0 = nx0 * px0 + 2 * nx1 * px1 + ny0 * py0 + 2 * ny1 * py1
        v1 = nx0 * px1 + nx1 * px0 + ny0 * py1 + ny1 * py0
        if _i2_sign(v0 - lo0, v1 - lo1) < 0:
            lo0, lo1 = v0, v1
        if _i2_sign(v0 - hi0, v1 - hi1) > 0:
            hi0, hi1 = v0, v1
    return (lo0, lo1), (hi0, hi1)


def _z2_axes_and_shadows(
    pts: Sequence[Z2Point],
) -> tuple[tuple[Z2Point, Z2Point], tuple[tuple[Z2, Z2], tuple[Z2, Z2]]]:
    """Two edge normals and the square's own exact projection intervals on them."""
    p0, p1, p2 = pts[0], pts[1], pts[2]
    ax0: Z2Point = (
        (p0[1][0] - p1[1][0], p0[1][1] - p1[1][1]),
        (p1[0][0] - p0[0][0], p1[0][1] - p0[0][1]),
    )
    ax1: Z2Point = (
        (p1[1][0] - p2[1][0], p1[1][1] - p2[1][1]),
        (p2[0][0] - p1[0][0], p2[0][1] - p1[0][1]),
    )
    return (ax0, ax1), (_z2_project(pts, ax0), _z2_project(pts, ax1))


def _z2_separated(
    left: tuple[
        Sequence[Z2Point], tuple[Z2Point, Z2Point], tuple[tuple[Z2, Z2], tuple[Z2, Z2]]
    ],
    right: tuple[
        Sequence[Z2Point], tuple[Z2Point, Z2Point], tuple[tuple[Z2, Z2], tuple[Z2, Z2]]
    ],
) -> int | None:
    """Exact 4-axis SAT over ``Z[sqrt(2)]``: ``1`` strict, ``0`` touching, ``None`` overlap."""
    pts_a, axes_a, sh_a = left
    pts_b, axes_b, sh_b = right
    best: int | None = None
    for own_sh, own_ax, other_pts in ((sh_a, axes_a, pts_b), (sh_b, axes_b, pts_a)):
        for idx in (0, 1):
            (alo0, alo1), (ahi0, ahi1) = own_sh[idx]
            (blo0, blo1), (bhi0, bhi1) = _z2_project(other_pts, own_ax[idx])
            s1 = _i2_sign(blo0 - ahi0, blo1 - ahi1)
            if s1 > 0:
                return 1
            s2 = _i2_sign(alo0 - bhi0, alo1 - bhi1)
            if s2 > 0:
                return 1
            if s1 == 0 or s2 == 0:
                best = 0
    return best


def verify_q2_packing_exact(
    squares: Sequence[Q2Square],
    side: Q2,
) -> ExactVerificationReport:
    """Exact verification of a ``Q(sqrt(2))`` packing via denominator-cleared ``Z[sqrt(2)]``.

    Checks all four edge lengths (unit squared length), all four right angles, exact
    parallelogram closure, exact container bounds ``[0, side]^2``, and exact 4-axis SAT
    over every pair whose centres lie strictly within Euclidean distance ``sqrt(2)``
    (decided exactly in ``Z[sqrt(2)]``: every unit square lies inside the closed disc of
    radius ``sqrt(2)/2`` around its verified centre, so no overlapping pair is skipped).
    """
    n = len(squares)
    all_pairs = n * (n - 1) // 2
    failures: list[str] = []
    if n == 0:
        return ExactVerificationReport(
            valid=False,
            n=0,
            all_pairs=0,
            candidate_pairs=0,
            pairs_swept=0,
            touching_pairs=0,
            strict_pairs=0,
            container_contacts=0,
            failures=("empty packing",),
            field="Q(sqrt(2))",
        )

    if q2_sign(side) <= 0:
        failures.append("side is not positive")

    denom = math.lcm(side[0].denominator, side[1].denominator)
    for sq in squares:
        if len(sq) != 4:
            failures.append(f"square has {len(sq)} corners, expected 4")
            continue
        for px, py in sq:
            denom = math.lcm(
                denom,
                px[0].denominator,
                px[1].denominator,
                py[0].denominator,
                py[1].denominator,
            )

    if failures:
        return ExactVerificationReport(
            valid=False,
            n=n,
            all_pairs=all_pairs,
            candidate_pairs=0,
            pairs_swept=0,
            touching_pairs=0,
            strict_pairs=0,
            container_contacts=0,
            failures=tuple(failures),
            field="Q(sqrt(2))",
        )

    s0 = side[0].numerator * (denom // side[0].denominator)
    s1 = side[1].numerator * (denom // side[1].denominator)
    unit_d2 = denom * denom
    # Scaled centres: sum of 4 corners = 4 * denom * centre.
    # ||c_i - c_j|| >= sqrt(2) <=> ||4*D*(c_i - c_j)||^2 >= 32 * D^2,
    # and |cx_i - cx_j| >= sqrt(2) <=> |4*D*(cx_i - cx_j)| >= (0, 4*D).
    thresh_1d = 4 * denom
    thresh_2d = 32 * denom * denom

    z_squares: list[Z2Square] = []
    centres: list[Z2Point] = []
    axes_list: list[tuple[Z2Point, Z2Point]] = []
    shadows_list: list[tuple[tuple[Z2, Z2], tuple[Z2, Z2]]] = []
    contacts = 0

    for i, sq in enumerate(squares):
        pts: Z2Square = [
            (
                (
                    px[0].numerator * (denom // px[0].denominator),
                    px[1].numerator * (denom // px[1].denominator),
                ),
                (
                    py[0].numerator * (denom // py[0].denominator),
                    py[1].numerator * (denom // py[1].denominator),
                ),
            )
            for px, py in sq
        ]
        z_squares.append(pts)
        # Unit-square shape check (lengths, right angles, parallelogram closure)
        edges: list[Z2Point] = []
        for k in range(4):
            p0, p1 = pts[k], pts[(k + 1) % 4]
            ex0, ex1 = p1[0][0] - p0[0][0], p1[0][1] - p0[0][1]
            ey0, ey1 = p1[1][0] - p0[1][0], p1[1][1] - p0[1][1]
            edges.append(((ex0, ex1), (ey0, ey1)))
            l0 = ex0 * ex0 + 2 * ex1 * ex1 + ey0 * ey0 + 2 * ey1 * ey1
            l1 = 2 * (ex0 * ex1 + ey0 * ey1)
            if l0 != unit_d2 or l1 != 0:
                failures.append(f"square {i} edge {k} is not unit length")
        for k in range(4):
            (ex0, ex1), (ey0, ey1) = edges[k]
            (fx0, fx1), (fy0, fy1) = edges[(k + 1) % 4]
            dot0 = ex0 * fx0 + 2 * ex1 * fx1 + ey0 * fy0 + 2 * ey1 * fy1
            dot1 = ex0 * fx1 + ex1 * fx0 + ey0 * fy1 + ey1 * fy0
            if dot0 != 0 or dot1 != 0:
                failures.append(f"square {i} corner {k} is not a right angle")
        if (
            edges[0][0][0] != -edges[2][0][0]
            or edges[0][0][1] != -edges[2][0][1]
            or edges[0][1][0] != -edges[2][1][0]
            or edges[0][1][1] != -edges[2][1][1]
        ):
            failures.append(f"square {i} opposite edges do not close a parallelogram")

        # Containment check: every corner in [0, s]^2
        for (px0, px1), (py0, py1) in pts:
            for a0, a1, label in (
                (px0, px1, "x>=0"),
                (py0, py1, "y>=0"),
                (s0 - px0, s1 - px1, "x<=s"),
                (s0 - py0, s1 - py1, "y<=s"),
            ):
                sg = _i2_sign(a0, a1)
                if sg < 0:
                    failures.append(f"square {i} violates {label}")
                elif sg == 0:
                    contacts += 1

        cx0 = pts[0][0][0] + pts[1][0][0] + pts[2][0][0] + pts[3][0][0]
        cx1 = pts[0][0][1] + pts[1][0][1] + pts[2][0][1] + pts[3][0][1]
        cy0 = pts[0][1][0] + pts[1][1][0] + pts[2][1][0] + pts[3][1][0]
        cy1 = pts[0][1][1] + pts[1][1][1] + pts[2][1][1] + pts[3][1][1]
        centres.append(((cx0, cx1), (cy0, cy1)))
        ax, sh = _z2_axes_and_shadows(pts)
        axes_list.append(ax)
        shadows_list.append(sh)

    order = sorted(
        range(n),
        key=cmp_to_key(
            lambda left, right: _i2_sign(
                centres[left][0][0] - centres[right][0][0],
                centres[left][0][1] - centres[right][0][1],
            )
        ),
    )

    candidate_pairs = 0
    touching_pairs = 0
    strict_pairs = 0
    for pos, i in enumerate(order):
        (cxi0, cxi1), (cyi0, cyi1) = centres[i]
        for j in order[pos + 1 :]:
            (cxj0, cxj1), (cyj0, cyj1) = centres[j]
            dx0, dx1 = cxj0 - cxi0, cxj1 - cxi1
            if _i2_sign(dx0, dx1 - thresh_1d) >= 0:
                break
            dy0, dy1 = cyj0 - cyi0, cyj1 - cyi1
            if _i2_sign(dy0, dy1 - thresh_1d) >= 0 or _i2_sign(dy0, dy1 + thresh_1d) <= 0:
                continue
            d2_0 = dx0 * dx0 + 2 * dx1 * dx1 + dy0 * dy0 + 2 * dy1 * dy1
            d2_1 = 2 * (dx0 * dx1 + dy0 * dy1)
            if _i2_sign(d2_0 - thresh_2d, d2_1) >= 0:
                continue
            candidate_pairs += 1
            verdict = _z2_separated(
                (z_squares[i], axes_list[i], shadows_list[i]),
                (z_squares[j], axes_list[j], shadows_list[j]),
            )
            if verdict is None:
                failures.append(f"squares {i} and {j} overlap")
            elif verdict == 0:
                touching_pairs += 1
            else:
                strict_pairs += 1

    return ExactVerificationReport(
        valid=not failures,
        n=n,
        all_pairs=all_pairs,
        candidate_pairs=candidate_pairs,
        pairs_swept=all_pairs - candidate_pairs,
        touching_pairs=touching_pairs,
        strict_pairs=strict_pairs,
        container_contacts=contacts,
        failures=tuple(failures),
        field="Q(sqrt(2))",
    )


def _z4_to_q2_square(pts: Sequence[Z2Point]) -> Q2Square:
    """Convert ``Z[sqrt(2)]`` coordinates scaled by 4 back to exact ``Q(sqrt(2))`` tuples."""
    return [
        ((Fraction(px0, 4), Fraction(px1, 4)), (Fraction(py0, 4), Fraction(py1, 4)))
        for (px0, px1), (py0, py1) in pts
    ]


def to_field_packing(
    squares: Sequence[Q2Square],
    side: Q2,
) -> tuple[list[list[tuple[FieldElement, FieldElement]]], FieldElement, NumberField]:
    """Lift a ``Q(sqrt(2))`` packing into ``sqpack.field.NumberField((1, 0, -2), (1, 2))``."""
    field = NumberField((1, 0, -2), (1, 2))
    side_el = field.element([side[0], side[1]])
    fe_squares = [
        [(field.element([px[0], px[1]]), field.element([py[0], py[1]])) for px, py in sq]
        for sq in squares
    ]
    return fe_squares, side_el, field


# ---------------------------------------------------------------------------
# Fast exact Q(sqrt(2)) builders (Friedman off-centre & all 3 Göbel families)
# ---------------------------------------------------------------------------


def _z4_axis_square(cx: Z2, cy: Z2) -> Z2Square:
    """Axis-aligned unit square at centre ``cx, cy`` scaled by 4 (half-edge = (2, 0))."""
    cx0, cx1 = cx
    cy0, cy1 = cy
    return [
        ((cx0 - 2, cx1), (cy0 - 2, cy1)),
        ((cx0 + 2, cx1), (cy0 - 2, cy1)),
        ((cx0 + 2, cx1), (cy0 + 2, cy1)),
        ((cx0 - 2, cx1), (cy0 + 2, cy1)),
    ]


def _z4_tilted_square(cx: Z2, cy: Z2) -> Z2Square:
    """45-degree unit square at centre ``cx, cy`` scaled by 4 (diagonal half-edge = (0, 1))."""
    # Matches cases.gobel40.packing.corners((cx, cy), (sqrt2/4, sqrt2/4), (-sqrt2/4, sqrt2/4)):
    # c - u - v = (cx, cy - sqrt2/2) -> scaled by 4: (cx0, cx1), (cy0, cy1 - 2)
    # c + u - v = (cx + sqrt2/2, cy) -> scaled by 4: (cx0, cx1 + 2), (cy0, cy1)
    # c + u + v = (cx, cy + sqrt2/2) -> scaled by 4: (cx0, cx1), (cy0, cy1 + 2)
    # c - u + v = (cx - sqrt2/2, cy) -> scaled by 4: (cx0, cx1 - 2), (cy0, cy1)
    cx0, cx1 = cx
    cy0, cy1 = cy
    return [
        ((cx0, cx1), (cy0, cy1 - 2)),
        ((cx0, cx1 + 2), (cy0, cy1)),
        ((cx0, cx1), (cy0, cy1 + 2)),
        ((cx0, cx1 - 2), (cy0, cy1)),
    ]


def _lt_abs_z2(v0: int, v1: int, lim0: int, lim1: int) -> bool:
    """Return whether ``|v0 + v1*sqrt(2)| < lim0 + lim1*sqrt(2)`` strictly and exactly."""
    return _i2_sign(v0 - lim0, v1 - lim1) < 0 and _i2_sign(v0 + lim0, v1 + lim1) > 0


def _overlaps_tilted_block_z4(cx: Z2, cy: Z2, midx: Z2, midy: Z2, b: int) -> bool:
    """Exact 4-axis SAT deciding whether axis-aligned square ``(cx, cy)`` overlaps the
    45-degree ``b x b`` tilted block centred at ``(midx, midy)`` (all scaled by 4)."""
    # A 45-degree b x b square has half-extent b*sqrt(2)/2 along x, y, x+y, and x-y
    # (scaled by 4: (0, 2*b)). An axis-aligned unit square has half-extent 1/2 along x, y
    # (scaled by 4: (2, 0)) and half-extent 1 along x+y, x-y (scaled by 4: (4, 0)).
    dx0, dx1 = cx[0] - midx[0], cx[1] - midx[1]
    dy0, dy1 = cy[0] - midy[0], cy[1] - midy[1]
    lim_b = 2 * b
    return (
        _lt_abs_z2(dx0, dx1, 2, lim_b)
        and _lt_abs_z2(dy0, dy1, 2, lim_b)
        and _lt_abs_z2(dx0 + dy0, dx1 + dy1, 4, lim_b)
        and _lt_abs_z2(dx0 - dy0, dx1 - dy1, 4, lim_b)
    )


def build_friedman_offcentre_q2(a: int, b: int) -> tuple[list[Q2Square], Q2]:
    """Exact ``Q(sqrt(2))`` corners and side for Friedman's off-centre family at ``(a, b)``.

    Matches `cases.gobel_offcentre.packing.build(a, b)` corner-for-corner and
    order-for-order, using exact 4-axis SAT against the ``b x b`` tilted block.
    """
    if not offcentre_packing.admits(a, b):
        raise ValueError(f"a={a}, b={b} does not satisfy a - 1/2 < b/sqrt(2) < a + 1/2")

    # Scaled by 4: width = 4a + 2 + 2b*sqrt(2), side = 4a + 6 + 2b*sqrt(2).
    w0, w1 = 4 * a + 2, 2 * b
    s0, s1 = 4 * a + 6, 2 * b
    midx: Z2 = (2 * a + 1, b)
    midy: Z2 = (2 * a + 3, b)

    tilted = [
        _z4_tilted_square(
            (midx[0], midx[1] + 2 * (u + v) - 2 * (b - 1)), (midy[0], midy[1] + 2 * (v - u))
        )
        for u in range(b)
        for v in range(b)
    ]

    xs: list[Z2] = [(4 * k + 2, 0) for k in range(a)]
    xs += [(w0 - v0, w1 - v1) for v0, v1 in xs[:a]]
    ys: list[Z2] = [(4 * k + 2, 0) for k in range(a)]
    ys += [(s0 - v0, s1 - v1) for v0, v1 in ys[:a]]

    axis = [
        _z4_axis_square(cx, cy)
        for cx in xs
        for cy in ys
        if not _overlaps_tilted_block_z4(cx, cy, midx, midy, b)
    ]
    col_h = offcentre_packing.column_height(a)
    column = [_z4_axis_square((w0 + 2, w1), (4 * k + 2, 0)) for k in range(col_h)]

    z_squares = axis + tilted + column
    expected = offcentre_packing.count(a, b)
    if len(tilted) != b * b or len(axis) != 2 * a * a + 2 * a or len(z_squares) != expected:
        raise AssertionError(
            f"off-centre ({a}, {b}) count mismatch: got {len(z_squares)}, expected {expected}"
        )

    side: Q2 = (Fraction(2 * a + 3, 2), Fraction(b, 2))
    # Exact defining relation: (s - (2a+3)/2)^2 == b^2 / 2
    offset_q = side[1]
    if 2 * offset_q * offset_q != Fraction(b * b, 2):
        raise AssertionError("off-centre side failed its defining relation")
    return [_z4_to_q2_square(sq) for sq in z_squares], side


def build_goebel_square_q2(a: int, b: int) -> tuple[list[Q2Square], Q2]:
    """Exact corners and side over ``Q(sqrt(2))`` for Göbel's centred-diagonal-block family.

    Matches `cases.gobel_family.packing.build(a, b)` corner-for-corner and order-for-order.
    """
    if not gobel_family.admits(a, b):
        raise ValueError(f"a={a}, b={b} does not satisfy a - 1 < b/sqrt(2) < a + 1")

    # Scaled by 4: side = 4(a + 1) + 2b*sqrt(2); centre = 2(a + 1) + b*sqrt(2).
    s0, s1 = 4 * (a + 1), 2 * b
    mid: Z2 = (2 * (a + 1), b)

    tilted = [
        _z4_tilted_square(
            (mid[0], mid[1] + 2 * (u + v) - 2 * (b - 1)), (mid[0], mid[1] + 2 * (v - u))
        )
        for u in range(b)
        for v in range(b)
    ]

    offsets: list[Z2] = [(4 * k + 2, 0) for k in range(a)]
    offsets += [(s0 - v0, s1 - v1) for v0, v1 in offsets[:a]]
    axis = [
        _z4_axis_square(cx, cy)
        for cx in offsets
        for cy in offsets
        if not _overlaps_tilted_block_z4(cx, cy, mid, mid, b)
    ]

    z_squares = axis + tilted
    expected = gobel_family.count(a, b)
    if len(tilted) != b * b or len(axis) != 2 * a * a + 2 * a or len(z_squares) != expected:
        raise AssertionError(
            f"Göbel square ({a}, {b}) count mismatch: got {len(z_squares)}, expected {expected}"
        )
    return [_z4_to_q2_square(sq) for sq in z_squares], (Fraction(a + 1), Fraction(b, 2))


def build_goebel_strip_q2(a: int) -> tuple[list[Q2Square], Q2]:
    """Exact corners and side over ``Q(sqrt(2))`` for Göbel's diagonal-strip family.

    Matches `cases.gobel_strip.packing.build(a)` corner-for-corner and order-for-order.
    """
    if a < 2:
        raise ValueError(f"a={a}: Göbel strip requires a >= 2")

    # Scaled by 4: side = 4(a + 1) + 2*sqrt(2).
    s0, s1 = 4 * (a + 1), 2
    low = [
        _z4_axis_square((4 * i + 2, 0), (4 * j + 2, 0)) for i in range(a) for j in range(a - i)
    ]
    high = [
        _z4_axis_square((s0 - (4 * i + 2), s1), (s0 - (4 * j + 2), s1))
        for i in range(a)
        for j in range(a - i)
    ]
    corner_squares = [
        _z4_axis_square((s0 - 2, s1), (2, 0)),
        _z4_axis_square((2, 0), (s0 - 2, s1)),
    ]
    m = gobel_strip.diamonds(a)
    tilted: list[Z2Square] = []
    for k in range(m):
        # d = (2k - (m - 1)) * sqrt(2)/2; cx = (side + d)/2, cy = (side - d)/2.
        # Scaled by 4: 4*d = (0, 2*(2k - (m - 1)));
        # 4*cx = (2(a + 1), 1 + 2k - (m - 1)), 4*cy = (2(a + 1), 1 - (2k - (m - 1))).
        shift = 2 * k - (m - 1)
        tilted.append(_z4_tilted_square((2 * (a + 1), 1 + shift), (2 * (a + 1), 1 - shift)))

    z_squares = low + high + corner_squares + tilted
    expected = gobel_strip.count(a)
    if len(z_squares) != expected:
        raise AssertionError(
            f"Göbel strip a={a} count mismatch: got {len(z_squares)}, expected {expected}"
        )
    return [_z4_to_q2_square(sq) for sq in z_squares], (Fraction(a + 1), Fraction(1, 2))


def build_goebel_corner_strip_q2(a: int) -> tuple[list[Q2Square], Q2]:
    """Exact corners and side over ``Q(sqrt(2))`` for the corner-touching Göbel strip family.

    From `[Kingbird-Göbel-strips]`: for ``a >= 3``, ``b = 1 + floor((a - 1) sqrt(2))``,
    packs ``n = a(a + 1) + 3 + b`` squares in side ``s = 2 + ((b + 1)/2) sqrt(2)``, where
    a strip of ``m = b + 1`` 45-degree squares spans the anti-diagonal touching the two
    corner squares, flanked by two ``a``-step staircases.
    """
    if a < 3:
        raise ValueError(f"a={a}: corner-touching Göbel strip starts at a = 3 (n = 18)")

    b = 1 + math.isqrt(2 * (a - 1) * (a - 1))
    m = b + 1
    # Scaled by 4: side = 8 + 2m*sqrt(2).
    s0, s1 = 8, 2 * m
    low = [
        _z4_axis_square((4 * i + 2, 0), (4 * j + 2, 0)) for i in range(a) for j in range(a - i)
    ]
    high = [
        _z4_axis_square((s0 - (4 * i + 2), s1), (s0 - (4 * j + 2), s1))
        for i in range(a)
        for j in range(a - i)
    ]
    corner_squares = [
        _z4_axis_square((s0 - 2, s1), (2, 0)),
        _z4_axis_square((2, 0), (s0 - 2, s1)),
    ]
    # 4*cx = (4, m + 2k - (m - 1)) = (4, 2k + 1); 4*cy = (4, 2m - 2k - 1).
    tilted = [_z4_tilted_square((4, 2 * k + 1), (4, 2 * m - 2 * k - 1)) for k in range(m)]

    z_squares = low + high + corner_squares + tilted
    expected = a * (a + 1) + 3 + b
    if len(z_squares) != expected:
        raise AssertionError(
            f"corner-touching Göbel strip a={a} count mismatch: got {len(z_squares)}, "
            f"expected {expected}"
        )
    return [_z4_to_q2_square(sq) for sq in z_squares], (Fraction(2), Fraction(m, 2))


def goebel_params_for_form(form: goebel.Form) -> dict[str, int]:
    """Recover exact integer parameters ``(a, b)`` from a `goebel_construction.Form`."""
    if form.family == goebel.SQUARE:
        if form.p.denominator != 1 or (2 * form.q).denominator != 1:
            raise ValueError(f"unexpected Göbel square form: {form}")
        a = int(form.p) - 1
        b = int(2 * form.q)
        if not (2 * (a - 1) ** 2 < b * b < 2 * (a + 1) ** 2):
            raise ValueError(f"Göbel square ({a}, {b}) fails exact admissibility")
        if 2 * (a + 1) * a + b * b != form.count:
            raise ValueError(f"Göbel square ({a}, {b}) count mismatch vs {form.count}")
        return {"a": a, "b": b}
    if form.family == goebel.STRIP:
        if form.p.denominator != 1 or form.q != Fraction(1, 2):
            raise ValueError(f"unexpected Göbel strip form: {form}")
        a = int(form.p) - 1
        b = 1 + math.isqrt(2 * (a - 1) ** 2)
        if (a + 1) * a + 2 + b != form.count:
            raise ValueError(f"Göbel strip a={a} count mismatch vs {form.count}")
        return {"a": a, "b": b}
    if form.family == goebel.CORNER:
        if form.p != Fraction(2) or (2 * form.q).denominator != 1:
            raise ValueError(f"unexpected corner-touching Göbel strip form: {form}")
        b = int(2 * form.q) - 1
        # Recover a from a(a + 1) = count - 3 - b
        quad = form.count - 3 - b
        disc = 1 + 4 * quad
        root = math.isqrt(disc)
        if root * root != disc or (root - 1) % 2 != 0:
            raise ValueError(f"cannot recover integer a for corner strip {form}")
        a = (root - 1) // 2
        if b != 1 + math.isqrt(2 * (a - 1) ** 2):
            raise ValueError(f"corner-touching Göbel strip a={a} b={b} fails admissibility")
        return {"a": a, "b": b}
    raise ValueError(f"unknown Göbel family {form.family!r}")


def build_goebel_form_q2(
    form: goebel.Form,
    *,
    target_n: int | None = None,
) -> tuple[list[Q2Square], Q2]:
    """Build exact ``Q(sqrt(2))`` squares for any `goebel_construction.Form` (with deletion)."""
    params = goebel_params_for_form(form)
    if form.family == goebel.SQUARE:
        squares, side = build_goebel_square_q2(params["a"], params["b"])
    elif form.family == goebel.STRIP:
        squares, side = build_goebel_strip_q2(params["a"])
    elif form.family == goebel.CORNER:
        squares, side = build_goebel_corner_strip_q2(params["a"])
    else:
        raise ValueError(f"unsupported Göbel family {form.family!r}")
    if side != (form.p, form.q):
        raise AssertionError(f"built side {side} != form side {(form.p, form.q)}")
    if target_n is not None:
        if not 1 <= target_n <= len(squares):
            raise ValueError(f"target_n={target_n} out of range 1..{len(squares)}")
        squares = squares[:target_n]
    return squares, side


# ---------------------------------------------------------------------------
# Fast exact two-route rational certificate verifier (gmpy2.mpq)
# ---------------------------------------------------------------------------


def _to_mpq(value: Fraction) -> mpq:
    return mpq(value.numerator, value.denominator)


def _mpq_sign(value: mpq) -> int:
    return (value > 0) - (value < 0)


type _RatPoint = tuple[independent.Rational, independent.Rational]
type _RatProjection = tuple[_RatPoint, tuple[independent.Rational, independent.Rational]]


def _mpq_independent_separated(
    left: Sequence[tuple[mpq, mpq]],
    right: Sequence[tuple[mpq, mpq]],
    left_own: Sequence[_RatProjection],
    right_own: Sequence[_RatProjection],
) -> int | None:
    """Independent-route exact SAT verdict over ``mpq`` with early exit on strict gap."""
    best: int | None = None
    for axis, (left_min, left_max) in left_own:
        right_min, right_max = independent.interval(right, axis)
        gap_a = right_min - left_max
        if gap_a > 0:
            return 1
        gap_b = left_min - right_max
        if gap_b > 0:
            return 1
        if gap_a == 0 or gap_b == 0:
            best = 0
    for axis, (right_min, right_max) in right_own:
        left_min, left_max = independent.interval(left, axis)
        gap_a = right_min - left_max
        if gap_a > 0:
            return 1
        gap_b = left_min - right_max
        if gap_b > 0:
            return 1
        if gap_a == 0 or gap_b == 0:
            best = 0
    return best


def _mpq_sqpack_separated(
    left: Sequence[tuple[mpq, mpq]],
    right: Sequence[tuple[mpq, mpq]],
    left_own: Sequence[tuple[Any, tuple[Any, Any]]],
    right_own: Sequence[tuple[Any, tuple[Any, Any]]],
) -> int | None:
    """``sqpack.verify`` exact SAT verdict using precomputed own-axis projections."""
    best: int | None = None
    for axis, (left_min, left_max) in left_own:
        right_min, right_max = project(right, axis, _mpq_sign)
        s1 = _mpq_sign(right_min - left_max)
        if s1 > 0:
            return 1
        s2 = _mpq_sign(left_min - right_max)
        if s2 > 0:
            return 1
        if s1 == 0 or s2 == 0:
            best = 0
    for axis, (right_min, right_max) in right_own:
        left_min, left_max = project(left, axis, _mpq_sign)
        s1 = _mpq_sign(right_min - left_max)
        if s1 > 0:
            return 1
        s2 = _mpq_sign(left_min - right_max)
        if s2 > 0:
            return 1
        if s1 == 0 or s2 == 0:
            best = 0
    return best


def verify_rational_certificate_exact(cert: legacy.Certificate) -> ExactVerificationReport:
    """Exact two-route verification over ``Q`` (via ``gmpy2.mpq``) with exact spatial filter.

    Applies both `sqpack.verify` (`check_unit_squares`, `edge_axes`, `project`) and
    `devtools.check_rational_witness_independent` (`square_failures`, `axes`, `interval`)
    over every wall and every pair with ``dx^2 + dy^2 < 2`` (exact over ``Q``).
    """
    n = cert.n
    all_pairs = n * (n - 1) // 2
    side = _to_mpq(cert.side)
    half = mpq(1, 2)
    failures: list[str] = []
    if len(cert.poses) != n:
        failures.append(f"pose count {len(cert.poses)} != header n={n}")
        return ExactVerificationReport(
            valid=False,
            n=n,
            all_pairs=all_pairs,
            candidate_pairs=0,
            pairs_swept=0,
            touching_pairs=0,
            strict_pairs=0,
            container_contacts=0,
            failures=tuple(failures),
            field="Q",
        )

    centres = [(_to_mpq(pose.x), _to_mpq(pose.y)) for pose in cert.poses]
    squares: list[list[tuple[mpq, mpq]]] = []
    for pose, (cx, cy) in zip(cert.poses, centres, strict=True):
        t = _to_mpq(pose.t)
        denom = 1 + t * t
        cos_v = (1 - t * t) / denom
        sin_v = (2 * t) / denom
        ux, uy = cos_v * half, sin_v * half
        vx, vy = -sin_v * half, cos_v * half
        squares.append(
            [
                (cx - ux - vx, cy - uy - vy),
                (cx + ux - vx, cy + uy - vy),
                (cx + ux + vx, cy + uy + vy),
                (cx - ux + vx, cy - uy + vy),
            ]
        )

    failures.extend(
        f"{kind}: {detail}" for kind, detail in check_unit_squares(squares, _mpq_sign)
    )
    for index, (sq, (cx, cy)) in enumerate(zip(squares, centres, strict=True), start=1):
        failures.extend(independent.square_failures(sq, index))
        mean_x = (sq[0][0] + sq[1][0] + sq[2][0] + sq[3][0]) / 4
        mean_y = (sq[0][1] + sq[1][1] + sq[2][1] + sq[3][1]) / 4
        if mean_x != cx or mean_y != cy:
            failures.append(f"square {index}: corner mean does not match pose centre")

    contacts = 0
    for index, sq in enumerate(squares, start=1):
        for x, y in sq:
            for clearance in (x, y, side - x, side - y):
                if clearance < 0:
                    failures.append(f"square {index} crosses container wall")
                elif clearance == 0:
                    contacts += 1

    order = sorted(range(n), key=lambda idx: centres[idx][0])
    two = mpq(2)
    three_halves = mpq(3, 2)
    neg_three_halves = mpq(-3, 2)
    candidate_list: list[tuple[int, int]] = []
    for pos, left in enumerate(order):
        lx, ly = centres[left]
        for right in order[pos + 1 :]:
            rx, ry = centres[right]
            dx = rx - lx
            if dx >= three_halves:
                break
            dy = ry - ly
            if dy >= three_halves or dy <= neg_three_halves:
                continue
            dx2 = dx * dx
            if dx2 >= two:
                break
            if dx2 + dy * dy < two:
                candidate_list.append((min(left, right), max(left, right)))

    sqpack_own = [
        [(axis, project(sq, axis, _mpq_sign)) for axis in edge_axes(sq)] for sq in squares
    ]
    indep_own: list[list[_RatProjection]] = [
        [(axis, independent.interval(sq, axis)) for axis in independent.axes(sq)]
        for sq in squares
    ]
    touching = 0
    strict = 0
    for left, right in candidate_list:
        sqpack_verdict = _mpq_sqpack_separated(
            squares[left], squares[right], sqpack_own[left], sqpack_own[right]
        )
        indep_verdict = _mpq_independent_separated(
            squares[left], squares[right], indep_own[left], indep_own[right]
        )
        if sqpack_verdict is None or indep_verdict is None:
            failures.append(f"squares {left + 1} and {right + 1} overlap")
        elif sqpack_verdict == 0 or indep_verdict == 0:
            touching += 1
        else:
            strict += 1

    return ExactVerificationReport(
        valid=not failures,
        n=n,
        all_pairs=all_pairs,
        candidate_pairs=len(candidate_list),
        pairs_swept=all_pairs - len(candidate_list),
        touching_pairs=touching,
        strict_pairs=strict,
        container_contacts=contacts,
        failures=tuple(failures),
        field="Q",
    )


# ---------------------------------------------------------------------------
# Witness/v2 serialization
# ---------------------------------------------------------------------------


def _frac_literal(value: Fraction) -> str:
    return (
        str(value.numerator)
        if value.denominator == 1
        else f"{value.numerator}/{value.denominator}"
    )


def _q2_literal(value: Q2) -> list[str]:
    return [_frac_literal(value[0]), _frac_literal(value[1])]


def q2_to_witness_v2(
    witness_id: str,
    squares: Sequence[Q2Square],
    side: Q2,
    *,
    source_path: str,
    limitations: str,
    certificate_meta: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Serialize a verified ``Q(sqrt(2))`` packing as a canonical ``Witness/v2`` dict."""
    cert_block: dict[str, Any] = {
        "kind": "exact-algebraic-sat",
        "field": "Q(sqrt(2))",
        "exact_side": q2_text(side),
    }
    if certificate_meta:
        cert_block.update(dict(certificate_meta))
    return {
        "id": witness_id,
        "n": len(squares),
        "side": _q2_literal(side),
        "square_size": "1",
        "representation": "corners",
        "scalar": {
            "kind": "algebraic-number-field",
            "minimal_polynomial": ["1", "0", "-2"],
            "isolating_interval": ["1", "2"],
        },
        "coordinates": {
            "origin": "lower-left",
            "axes": "x-right-y-up",
            "angle_unit": "not-applicable",
        },
        "squares": [
            {
                "id": idx,
                "corners": [[_q2_literal(px), _q2_literal(py)] for px, py in sq],
            }
            for idx, sq in enumerate(squares, start=1)
        ],
        "claim": {
            "coordinate_provenance": "verified",
            "method": "exact-algebraic",
            "limitations": limitations,
        },
        "source": {"path": source_path},
        "certificate": cert_block,
    }


def certificate_to_witness_v2(
    witness_id: str,
    cert: legacy.Certificate,
    *,
    source_path: str,
    limitations: str,
    certificate_meta: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Serialize a verified rational `Certificate` as a canonical ``Witness/v2`` dict."""
    cert_block: dict[str, Any] = {
        "kind": "exact-rational-sat",
        "field": "Q",
        "exact_side": legacy.literal(cert.side),
    }
    if certificate_meta:
        cert_block.update(dict(certificate_meta))
    return {
        "id": witness_id,
        "n": cert.n,
        "side": legacy.literal(cert.side),
        "square_size": "1",
        "representation": "center-basis",
        "scalar": {"kind": "rational"},
        "coordinates": {
            "origin": "lower-left",
            "axes": "x-right-y-up",
            "angle_unit": "not-applicable",
        },
        "squares": [
            {
                "id": idx,
                "center": [legacy.literal(pose.x), legacy.literal(pose.y)],
                "basis": [legacy.literal(val) for val in pose.basis],
            }
            for idx, pose in enumerate(cert.poses, start=1)
        ],
        "claim": {
            "coordinate_provenance": "verified",
            "method": "exact-algebraic",
            "limitations": limitations,
        },
        "source": {"path": source_path},
        "certificate": cert_block,
    }


def write_witness_file(
    path: Path,
    witness: Mapping[str, Any],
    *,
    fmt: Literal["yaml", "json"] = "yaml",
    schema: str = "witness.schema.yaml",
) -> str:
    """Write a ``Witness/v2`` envelope atomically and return its SHA-256 hex digest."""
    envelope = witness_envelope(witness, schema=schema)
    if fmt == "yaml":
        text = yaml.dump(
            envelope,
            Dumper=yaml.CSafeDumper,
            sort_keys=False,
            width=100,
            allow_unicode=True,
        )
    elif fmt == "json":
        text = json.dumps(envelope, indent=2, sort_keys=True) + "\n"
    else:
        raise ValueError(f"unsupported export format {fmt!r}")
    payload = text.encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    with atomic_output_file(path) as tmp:
        tmp.write_bytes(payload)
    return hashlib.sha256(payload).hexdigest()


# ---------------------------------------------------------------------------
# Baseline 1: Friedman off-centre Q(sqrt(2)) family
# ---------------------------------------------------------------------------


def enumerate_friedman_offcentre_params(
    *, n_min: int = DEFAULT_N_MIN, n_max: int = DEFAULT_N_MAX
) -> list[tuple[int, int, int]]:
    """Return every admissible ``(a, b, count)`` with ``n_min <= count <= n_max``."""
    a_max = math.isqrt(n_max // 2) + 2
    b_max = math.isqrt(n_max) + 2
    found = [
        (a, b, member_n)
        for a in range(1, a_max + 1)
        for b in range(1, b_max + 1)
        if offcentre_packing.admits(a, b)
        and n_min <= (member_n := offcentre_packing.count(a, b)) <= n_max
    ]
    found.sort(key=lambda item: (item[2], item[0], item[1]))
    return found


def assemble_friedman_offcentre(
    bh_current: Mapping[int, audit.BeyondHorizonRow],
    *,
    n_min: int = DEFAULT_N_MIN,
    n_max: int = DEFAULT_N_MAX,
) -> tuple[dict[str, Any], dict[int, tuple[list[Q2Square], Q2, dict[str, Any]]]]:
    """Enumerate, build, exact-verify, and benchmark Friedman off-centre packings."""
    params = enumerate_friedman_offcentre_params(n_min=n_min, n_max=n_max)
    members: list[dict[str, Any]] = []
    built_by_n: dict[int, tuple[list[Q2Square], Q2, tuple[int, int]]] = {}

    for a, b, n in params:
        squares, side = build_friedman_offcentre_q2(a, b)
        report = verify_q2_packing_exact(squares, side)
        built_by_n[n] = (squares, side, (a, b))

        k = audit.ceil_sqrt(n)
        g_form = goebel.side(n)
        bh = bh_current.get(n)
        side_dec_50 = q2_decimal_mp(side, digits=_MP_DISPLAY_DIGITS)
        side_ceil_12 = q2_ceiling_decimal(side, places=_CEILING_PLACES)

        beats_grid = q2_compare_fraction(side, Fraction(k)) < 0
        # Exact comparison against centered Goebel
        beats_goebel = q2_sign((g_form.p - side[0], g_form.q - side[1])) > 0
        beats_bh = bh is not None and q2_compare_fraction(side, Fraction(bh.value)) < 0
        is_new_vs_bh = bh is None and beats_grid and beats_goebel

        bh_delta: float | None = None
        if bh is not None:
            bh_delta = float(bh.value - Decimal(side_dec_50))

        members.append(
            {
                "n": n,
                "a": a,
                "b": b,
                "column_height": offcentre_packing.column_height(a),
                "exact_side": q2_text(side),
                "side_decimal_50": side_dec_50,
                "side_ceiling_12": side_ceil_12,
                "grid_side": k,
                "beats_grid": beats_grid,
                "goebel_side": g_form.text(),
                "goebel_family": g_form.family,
                "goebel_from_count": g_form.count,
                "beats_goebel": beats_goebel,
                "bh_side": bh.value_str if bh is not None else None,
                "bh_source_id": bh.source_id if bh is not None else None,
                "beats_bh": beats_bh,
                "new_vs_bh": is_new_vs_bh,
                "delta_vs_bh": None if bh_delta is None else round(bh_delta, 12),
                "verification": report.to_dict(),
            }
        )

    # Identify every count in n_min..n_max improved over standing baselines (grid + Goebel + BH)
    # by Friedman off-centre, directly or via deletion.
    off_table = audit.build_friedman_offcentre_table(n_max)
    improvements: list[dict[str, Any]] = []
    exportable: dict[int, tuple[list[Q2Square], Q2, dict[str, Any]]] = {}

    for m in range(n_min, n_max + 1):
        form = off_table[m] if m < len(off_table) else None
        if form is None or form.count not in built_by_n:
            continue
        k = audit.ceil_sqrt(m)
        g_form = goebel.side(m)
        side_q2: Q2 = (form.p, form.q)
        beats_grid = q2_compare_fraction(side_q2, Fraction(k)) < 0
        beats_goebel = q2_sign((g_form.p - side_q2[0], g_form.q - side_q2[1])) > 0
        if not (beats_grid and beats_goebel):
            continue

        bh = bh_current.get(m)
        if bh is not None and q2_compare_fraction(side_q2, Fraction(bh.value)) >= 0:
            continue

        donor_squares, donor_side, (a, b) = built_by_n[form.count]
        deleted = form.count - m
        target_squares = donor_squares[:m]
        del_report = verify_q2_packing_exact(target_squares, donor_side)
        side_dec_50 = q2_decimal_mp(donor_side, digits=_MP_DISPLAY_DIGITS)
        side_ceil_12 = q2_ceiling_decimal(donor_side, places=_CEILING_PLACES)

        if bh is not None:
            prior_kind = "current_bh"
            prior_side = bh.value_str
            prior_source = bh.source_id
            delta = float(bh.value - Decimal(side_dec_50))
        else:
            prior_kind = "goebel_only"
            prior_side = q2_decimal_mp((g_form.p, g_form.q), digits=16)
            prior_source = f"{g_form.family} (from n={g_form.count})"
            delta = float(
                Decimal(q2_decimal_mp((g_form.p, g_form.q), digits=40)) - Decimal(side_dec_50)
            )

        entry = {
            "n": m,
            "donor_n": form.count,
            "deleted_squares": deleted,
            "a": a,
            "b": b,
            "exact_side": q2_text(donor_side),
            "side_decimal_50": side_dec_50,
            "side_ceiling_12": side_ceil_12,
            "prior_kind": prior_kind,
            "prior_side": prior_side,
            "prior_source": prior_source,
            "delta": round(delta, 12),
            "verification": del_report.to_dict(),
        }
        improvements.append(entry)
        exportable[m] = (target_squares, donor_side, entry)

    summary = {
        "n_min": n_min,
        "n_max": n_max,
        "admissible_member_count": len(members),
        "all_members_verified": all(item["verification"]["valid"] for item in members),
        "members_beating_grid": [item["n"] for item in members if item["beats_grid"]],
        "members_beating_goebel": [item["n"] for item in members if item["beats_goebel"]],
        "improving_counts_total": len(improvements),
        "improving_counts": [item["n"] for item in improvements],
        "all_improvements_verified": all(
            item["verification"]["valid"] for item in improvements
        ),
        "members": members,
        "improvements": improvements,
    }
    return summary, exportable


# ---------------------------------------------------------------------------
# Baseline 2: Göbel constructions (all 47 admissible + 27 goebel_only)
# ---------------------------------------------------------------------------


def assemble_goebel_baselines(
    bh_current: Mapping[int, audit.BeyondHorizonRow],
    *,
    n_min: int = DEFAULT_N_MIN,
    n_max: int = DEFAULT_N_MAX,
    verify_all_goebel: bool = False,
) -> tuple[dict[str, Any], dict[int, tuple[list[Q2Square], Q2, dict[str, Any]]]]:
    """Enumerate and exact-verify Göbel constructions in ``n_min..n_max``."""
    all_forms = [f for f in goebel.families(n_max) if n_min <= f.count <= n_max]
    all_forms.sort(key=lambda f: (f.count, f.family, f.p, f.q))
    off_table = audit.build_friedman_offcentre_table(n_max)

    # Identify exact goebel_only counts matching audit_n1024_sources partition rules.
    goebel_only_counts: list[int] = []
    goebel_beats_grid_counts: list[int] = []
    for n in range(n_min, n_max + 1):
        k = audit.ceil_sqrt(n)
        g_form = goebel.side(n)
        g_beats_grid = goebel.sign(Fraction(k), g_form) > 0
        if g_beats_grid:
            goebel_beats_grid_counts.append(n)
        if n in bh_current:
            continue
        if audit.exact_family_for(n) is not None:
            continue
        off_form = off_table[n] if n < len(off_table) else None
        off_beats_grid = off_form is not None and goebel.sign(Fraction(k), off_form) > 0
        off_beats_goebel = off_form is not None and goebel.less(off_form, g_form)
        if off_beats_grid and (not g_beats_grid or off_beats_goebel):
            continue
        if g_beats_grid:
            goebel_only_counts.append(n)

    # Cache verified donor builds by Form so shared donors build once.
    donor_cache: dict[goebel.Form, tuple[list[Q2Square], Q2, ExactVerificationReport]] = {}

    def _build_and_verify_donor(
        form: goebel.Form,
    ) -> tuple[list[Q2Square], Q2, ExactVerificationReport]:
        cached = donor_cache.get(form)
        if cached is not None:
            return cached
        sqs, side = build_goebel_form_q2(form)
        rep = verify_q2_packing_exact(sqs, side)
        donor_cache[form] = (sqs, side, rep)
        return sqs, side, rep

    goebel_only_rows: list[dict[str, Any]] = []
    exportable: dict[int, tuple[list[Q2Square], Q2, dict[str, Any]]] = {}

    for n in goebel_only_counts:
        g_form = goebel.side(n)
        params = goebel_params_for_form(g_form)
        donor_sqs, side, donor_rep = _build_and_verify_donor(g_form)
        deleted = g_form.count - n
        target_sqs = donor_sqs[:n]
        rep = donor_rep if deleted == 0 else verify_q2_packing_exact(target_sqs, side)
        k = audit.ceil_sqrt(n)
        side_dec_50 = q2_decimal_mp(side, digits=_MP_DISPLAY_DIGITS)
        row = {
            "n": n,
            "k": k,
            "family": g_form.family,
            "donor_n": g_form.count,
            "deleted_squares": deleted,
            "params": params,
            "exact_side": g_form.text(),
            "side_decimal_50": side_dec_50,
            "side_ceiling_12": q2_ceiling_decimal(side, places=_CEILING_PLACES),
            "proved_final": goebel.proved(n),
            "verification": rep.to_dict(),
        }
        goebel_only_rows.append(row)
        exportable[n] = (target_sqs, side, row)

    # Admissible Goebel members across n_min..n_max
    member_rows: list[dict[str, Any]] = []
    by_family: Counter[str] = Counter()
    for form in all_forms:
        by_family[form.family] += 1
        params = goebel_params_for_form(form)
        k = audit.ceil_sqrt(form.count)
        side_q2: Q2 = (form.p, form.q)
        beats_grid = goebel.sign(Fraction(k), form) > 0
        geom_report: dict[str, Any] | None = None
        if verify_all_goebel or form in donor_cache:
            _, _, rep = _build_and_verify_donor(form)
            geom_report = rep.to_dict()
        member_rows.append(
            {
                "n": form.count,
                "k": k,
                "family": form.family,
                "params": params,
                "exact_side": form.text(),
                "side_decimal_50": q2_decimal_mp(side_q2, digits=_MP_DISPLAY_DIGITS),
                "side_ceiling_12": q2_ceiling_decimal(side_q2, places=_CEILING_PLACES),
                "beats_grid": beats_grid,
                "proved_final": goebel.proved(form.count),
                "admissibility_verified": True,
                "geometry_verified": geom_report is not None and bool(geom_report["valid"]),
                "verification": geom_report,
            }
        )

    goebel_only_by_family = Counter(row["family"] for row in goebel_only_rows)
    distinct_goebel_only_donors = sorted({row["donor_n"] for row in goebel_only_rows})

    summary = {
        "n_min": n_min,
        "n_max": n_max,
        "admissible_members_total": len(member_rows),
        "admissible_members_by_family": dict(sorted(by_family.items())),
        "admissible_members_geometry_verified": sum(
            1 for row in member_rows if row["geometry_verified"]
        ),
        "verify_all_goebel": verify_all_goebel,
        "counts_beating_grid_total": len(goebel_beats_grid_counts),
        "goebel_only_total": len(goebel_only_rows),
        "goebel_only_by_family": dict(sorted(goebel_only_by_family.items())),
        "goebel_only_distinct_donors": distinct_goebel_only_donors,
        "all_goebel_only_verified": all(
            row["verification"]["valid"] for row in goebel_only_rows
        ),
        "goebel_only_counts": [row["n"] for row in goebel_only_rows],
        "goebel_only": goebel_only_rows,
        "admissible_members": member_rows,
    }
    return summary, exportable


# ---------------------------------------------------------------------------
# Baseline 3: All 18 L-border recipes in current beyond_horizon_claims
# ---------------------------------------------------------------------------


def _discover_recipe_packets(packing_root: Path) -> list[tuple[str, str]]:
    """Return ``(packet_name, source_id)`` pairs holding `receipts/recipe-decisions.json`."""
    web_dir = packing_root / "resources" / "web"
    known = dict(RECIPE_PACKET_SOURCES)
    pairs: list[tuple[str, str]] = []
    for path in sorted(web_dir.glob("*/receipts/recipe-decisions.json")):
        packet = path.parent.parent.name
        source_id = known.get(packet, packet)
        pairs.append((packet, source_id))
    return pairs


def assemble_l_border_recipes(
    bh_current: Mapping[int, audit.BeyondHorizonRow],
    *,
    packing_root: Path = ROOT,
    n_min: int = DEFAULT_N_MIN,
    n_max: int = DEFAULT_N_MAX,
) -> tuple[dict[str, Any], dict[int, tuple[legacy.Certificate, dict[str, Any]]]]:
    """Locate, materialize, and exact-verify all current BH L-border recipes."""
    web_dir = packing_root / "resources" / "web"
    parent_cache: dict[tuple[str, str], tuple[legacy.Certificate, str]] = {}
    rows_out: list[dict[str, Any]] = []
    exportable: dict[int, tuple[legacy.Certificate, dict[str, Any]]] = {}
    discrepancies: list[dict[str, Any]] = []
    missing_builders: list[dict[str, Any]] = []

    for packet, expected_source_id in _discover_recipe_packets(packing_root):
        receipt_path = web_dir / packet / "receipts" / "recipe-decisions.json"
        doc = json.loads(receipt_path.read_text(encoding="utf-8"))
        for raw in doc.get("rows", ()):
            n = int(raw["n"])
            if not (n_min <= n <= n_max):
                continue
            bh = bh_current.get(n)
            if bh is None or bh.source_id != expected_source_id:
                continue

            kind = str(raw["kind"])
            if kind not in checker.KINDS:
                missing_builders.append({"n": n, "source_id": bh.source_id, "kind": kind})
                continue

            parent_rel = str(raw["parent"])
            parent_sha_expected = str(raw["parent_sha256"])
            source_n = int(raw["source_n"])
            recipe = checker.Recipe(
                n=n,
                kind=kind,
                source_n=source_n,
                parent=parent_rel,
                parent_sha256=parent_sha_expected,
                bound=Fraction(str(raw["side"])),
                tiles_per_side=int(raw["tiles_per_side"]),
                layers=int(raw["layers"]),
                deleted=int(raw["deleted_squares"]),
                capacity=int(raw["capacity"]),
            )

            cache_key = (packet, parent_rel)
            if cache_key not in parent_cache:
                parent_abs = web_dir / packet / "source" / parent_rel
                raw_bytes = read_retained_bytes(parent_abs)
                actual_sha = hashlib.sha256(raw_bytes).hexdigest()
                parent_cert = legacy.parse(raw_bytes.decode("utf-8"), expected_n=source_n)
                parent_cache[cache_key] = (parent_cert, actual_sha)
            parent_cert, actual_sha = parent_cache[cache_key]

            sha_ok = actual_sha == parent_sha_expected
            cap_computed = checker.capacity(recipe, parent_cert.side)
            cap_ok = (
                cap_computed == recipe.capacity and cap_computed - recipe.deleted == recipe.n
            )
            expected_side = recipe.tiles_per_side * parent_cert.side + recipe.layers
            bound_ok = expected_side == recipe.bound

            materialized = checker.write_out(recipe, parent_cert)
            report = verify_rational_certificate_exact(materialized)

            ceil12 = legacy.ceiling_decimal(materialized.side, _CEILING_PLACES)
            bh_frac = Fraction(bh.value)
            side_matches_bh = (
                ceil12 == bh.value_str
                and bh_frac - Fraction(1, 10**_CEILING_PLACES) < materialized.side <= bh_frac
            )
            all_ok = sha_ok and cap_ok and bound_ok and report.valid and side_matches_bh

            if not all_ok:
                discrepancies.append(
                    {
                        "n": n,
                        "source_id": bh.source_id,
                        "sha_ok": sha_ok,
                        "cap_ok": cap_ok,
                        "bound_ok": bound_ok,
                        "verification_valid": report.valid,
                        "side_matches_bh": side_matches_bh,
                        "ceil12": ceil12,
                        "bh_value": bh.value_str,
                    }
                )

            parent_repo_rel = (
                (web_dir / packet / "source" / parent_rel)
                .resolve()
                .relative_to(packing_root.parent.resolve())
                .as_posix()
            )
            row_entry = {
                "n": n,
                "source_id": bh.source_id,
                "packet": packet,
                "kind": kind,
                "source_n": source_n,
                "parent_certificate": parent_rel,
                "parent_repo_path": parent_repo_rel,
                "parent_sha256": actual_sha,
                "parent_sha256_matches": sha_ok,
                "tiles_per_side": recipe.tiles_per_side,
                "layers": recipe.layers,
                "deleted_squares": recipe.deleted,
                "capacity": cap_computed,
                "capacity_matches": cap_ok,
                "exact_side": legacy.literal(materialized.side),
                "side_ceiling_12": ceil12,
                "side_ceiling_16": legacy.ceiling_decimal(materialized.side, 16),
                "bh_side": bh.value_str,
                "bound_matches_recipe": bound_ok,
                "side_matches_bh": side_matches_bh,
                "passed_all": all_ok,
                "verification": report.to_dict(),
            }
            rows_out.append(row_entry)
            exportable[n] = (materialized, row_entry)

    rows_out.sort(key=lambda item: item["n"])
    by_source = Counter(row["source_id"] for row in rows_out)
    summary = {
        "n_min": n_min,
        "n_max": n_max,
        "total_recipes": len(rows_out),
        "by_source": dict(sorted(by_source.items())),
        "verified_count": sum(1 for row in rows_out if row["passed_all"]),
        "all_verified": len(rows_out) > 0 and all(row["passed_all"] for row in rows_out),
        "counts": [row["n"] for row in rows_out],
        "discrepancies": discrepancies,
        "missing_builders": missing_builders,
        "recipes": rows_out,
    }
    return summary, exportable


# ---------------------------------------------------------------------------
# Baseline 4: All 17 monotonicity gaps in current beyond_horizon_claims
# ---------------------------------------------------------------------------


def _locate_local_donor_certificate(
    n_donor: int, source_id: str, *, packing_root: Path
) -> Path | None:
    """Locate a retained rational `.cert` file for ``(n_donor, source_id)``."""
    pkt = packing_root / "resources" / "web" / source_id
    if not pkt.is_dir():
        return None
    for pattern in (
        f"source/**/n{n_donor}.cert",
        f"source/**/n{n_donor:04d}.cert",
        f"source/**/n-{n_donor}.cert",
        f"source/**/n-{n_donor:04d}.cert",
        f"source/**/s{n_donor}_*.cert",
    ):
        matches = sorted(pkt.glob(pattern))
        if matches:
            return matches[0]
        matches_gz = sorted(pkt.glob(pattern + ".gz"))
        if matches_gz:
            return matches_gz[0]
    return None


def assemble_monotonicity_gaps(
    bh_current: Mapping[int, audit.BeyondHorizonRow],
    *,
    friedman_packings: Mapping[int, tuple[list[Q2Square], Q2, dict[str, Any]]],
    packing_root: Path = ROOT,
    n_min: int = DEFAULT_N_MIN,
    n_max: int = DEFAULT_N_MAX,
) -> tuple[dict[str, Any], dict[int, tuple[legacy.Certificate, dict[str, Any]]]]:
    """Reproduce all 17 BH monotonicity gaps, resolve donors, and exact-verify deletions."""
    bh_slice = {n: row for n, row in bh_current.items() if n_min <= n <= n_max}
    mono = audit.check_bh_monotonicity(bh_slice)
    violations: Sequence[Mapping[str, Any]] = mono["violations"]

    # Cache parsed donor certificates by (donor_n, source_id)
    donor_cert_cache: dict[tuple[int, str], tuple[legacy.Certificate, Path]] = {}
    gap_rows: list[dict[str, Any]] = []
    exportable: dict[int, tuple[legacy.Certificate, dict[str, Any]]] = {}

    for viol in violations:
        n = int(viol["n"])
        bh_donor_n = int(viol["witness_n"])
        bh_donor_source = str(viol["witness_source_id"])
        bh_donor_side_str = str(viol["witness_side"])
        bh_cur_side_str = str(viol["side"])

        cache_key = (bh_donor_n, bh_donor_source)
        if cache_key not in donor_cert_cache:
            cert_path = _locate_local_donor_certificate(
                bh_donor_n, bh_donor_source, packing_root=packing_root
            )
            if cert_path is None:
                raise FileNotFoundError(
                    f"missing local donor certificate for n={bh_donor_n} in {bh_donor_source}"
                )
            parsed = legacy.parse(read_retained_text(cert_path), expected_n=bh_donor_n)
            donor_cert_cache[cache_key] = (parsed, cert_path)
        donor_cert, donor_cert_path = donor_cert_cache[cache_key]

        deleted_cert = legacy.Certificate(n, donor_cert.side, donor_cert.poses[:n])
        bh_del_report = verify_rational_certificate_exact(deleted_cert)
        strictly_tighter_exact = deleted_cert.side < Fraction(bh_cur_side_str)
        consistent_with_donor_print = deleted_cert.side <= Fraction(bh_donor_side_str)
        bh_deletion_ok = (
            bh_del_report.valid and strictly_tighter_exact and consistent_with_donor_print
        )

        # Check whether any Friedman off-centre packing at n' >= n beats the BH donor!
        best_with_friedman: dict[str, Any] = {
            "donor_kind": "current_bh",
            "donor_n": bh_donor_n,
            "deleted_squares": bh_donor_n - n,
            "donor_source": bh_donor_source,
            "exact_side": legacy.literal(deleted_cert.side),
            "side_ceiling_12": legacy.ceiling_decimal(deleted_cert.side, _CEILING_PLACES),
            "delta_vs_bh": float(viol["delta"]),
            "verified": bh_deletion_ok,
        }

        best_friedman_candidate: tuple[int, list[Q2Square], Q2, dict[str, Any]] | None = None
        for f_n, (f_sqs, f_side, f_meta) in sorted(friedman_packings.items()):
            donor_f_n = int(f_meta["donor_n"])
            if donor_f_n < n:
                continue
            # Compare exact Friedman side against BH donor's exact side
            if q2_compare_fraction(f_side, deleted_cert.side) < 0 and (
                best_friedman_candidate is None
                or q2_sign(
                    (
                        f_side[0] - best_friedman_candidate[2][0],
                        f_side[1] - best_friedman_candidate[2][1],
                    )
                )
                < 0
            ):
                best_friedman_candidate = (f_n, f_sqs, f_side, f_meta)

        upgraded_by_friedman = False
        if best_friedman_candidate is not None:
            _fn, _fsqs, f_side, f_meta = best_friedman_candidate
            f_donor_n = int(f_meta["donor_n"])
            # Exact-verify the Friedman packing at count n (direct or deleted).
            a, b = int(f_meta["a"]), int(f_meta["b"])
            full_sqs, full_side = build_friedman_offcentre_q2(a, b)
            f_rep = verify_q2_packing_exact(full_sqs[:n], full_side)
            f_dec_50 = q2_decimal_mp(full_side, digits=_MP_DISPLAY_DIGITS)
            f_delta = float(Decimal(bh_cur_side_str) - Decimal(f_dec_50))
            upgraded_by_friedman = True
            best_with_friedman = {
                "donor_kind": "friedman_offcentre",
                "donor_n": f_donor_n,
                "deleted_squares": f_donor_n - n,
                "donor_source": f"Friedman off-centre (a={a}, b={b})",
                "exact_side": q2_text(full_side),
                "side_decimal_50": f_dec_50,
                "side_ceiling_12": q2_ceiling_decimal(full_side, places=_CEILING_PLACES),
                "delta_vs_bh": round(f_delta, 12),
                "verified": f_rep.valid,
                "verification": f_rep.to_dict(),
            }

        donor_repo_rel = (
            donor_cert_path.resolve().relative_to(packing_root.parent.resolve()).as_posix()
        )
        gap_entry = {
            "n": n,
            "current_bh_side": bh_cur_side_str,
            "current_bh_source_id": str(viol["source_id"]),
            "nontrivial_in_bh": bool(viol["nontrivial"]),
            "bh_donor": {
                "donor_n": bh_donor_n,
                "deleted_squares": bh_donor_n - n,
                "donor_source_id": bh_donor_source,
                "donor_bh_side": bh_donor_side_str,
                "donor_certificate_repo_path": donor_repo_rel,
                "exact_side": legacy.literal(deleted_cert.side),
                "side_ceiling_12": legacy.ceiling_decimal(deleted_cert.side, _CEILING_PLACES),
                "delta_vs_bh": float(viol["delta"]),
                "strictly_tighter_exact": strictly_tighter_exact,
                "consistent_with_donor_print": consistent_with_donor_print,
                "verified": bh_deletion_ok,
                "verification": bh_del_report.to_dict(),
            },
            "upgraded_by_friedman_offcentre": upgraded_by_friedman,
            "best_donor_with_friedman": best_with_friedman,
        }
        gap_rows.append(gap_entry)
        if not upgraded_by_friedman:
            exportable[n] = (deleted_cert, gap_entry)

    summary = {
        "n_min": n_min,
        "n_max": n_max,
        "violation_count": len(gap_rows),
        "nontrivial_count": int(mono["nontrivial_count"]),
        "rounding_level_count": int(mono["rounding_level_count"]),
        "counts": [row["n"] for row in gap_rows],
        "distinct_bh_donors": sorted({row["bh_donor"]["donor_n"] for row in gap_rows}),
        "all_bh_deletions_verified": all(row["bh_donor"]["verified"] for row in gap_rows),
        "upgraded_by_friedman_counts": [
            row["n"] for row in gap_rows if row["upgraded_by_friedman_offcentre"]
        ],
        "all_best_donors_verified": all(
            row["best_donor_with_friedman"]["verified"] for row in gap_rows
        ),
        "gaps": gap_rows,
    }
    return summary, exportable


# ---------------------------------------------------------------------------
# Full assembly, witness export, formatting, and CLI
# ---------------------------------------------------------------------------


def export_witnesses(
    out_dir: Path,
    *,
    friedman_packings: Mapping[int, tuple[list[Q2Square], Q2, dict[str, Any]]],
    goebel_packings: Mapping[int, tuple[list[Q2Square], Q2, dict[str, Any]]],
    recipe_packings: Mapping[int, tuple[legacy.Certificate, dict[str, Any]]],
    monotonicity_packings: Mapping[int, tuple[legacy.Certificate, dict[str, Any]]],
    fmt: Literal["yaml", "json"] = "yaml",
) -> dict[str, Any]:
    """Export verified Witness/v2 files into ``out_dir`` (staged outside Git per OR-18)."""
    ext = "yaml" if fmt == "yaml" else "json"
    out_dir.mkdir(parents=True, exist_ok=True)
    exported: list[dict[str, Any]] = []

    for n, (sqs, side, meta) in sorted(friedman_packings.items()):
        wid = f"W-friedman-offcentre-n{n:04d}"
        rel = Path("friedman_offcentre") / f"n-{n:04d}.{ext}"
        witness = q2_to_witness_v2(
            wid,
            sqs,
            side,
            source_path="packing/cases/gobel_offcentre/packing.py",
            limitations=(
                "Exact Q(sqrt(2)) upper-bound witness from Friedman's off-centre family "
                f"(a={meta['a']}, b={meta['b']}, donor n={meta['donor_n']}, "
                f"deleted={meta['deleted_squares']}). Feasibility only; no optimality claim."
            ),
            certificate_meta={
                "family": "friedman-offcentre",
                "a": meta["a"],
                "b": meta["b"],
                "donor_n": meta["donor_n"],
                "deleted_squares": meta["deleted_squares"],
            },
        )
        sha = write_witness_file(out_dir / rel, witness, fmt=fmt)
        exported.append(
            {
                "category": "friedman_offcentre",
                "n": n,
                "id": wid,
                "path": rel.as_posix(),
                "exact_side": q2_text(side),
                "sha256": sha,
            }
        )

    for n, (sqs, side, meta) in sorted(goebel_packings.items()):
        wid = f"W-goebel-only-n{n:04d}"
        rel = Path("goebel_only") / f"n-{n:04d}.{ext}"
        fam = str(meta["family"])
        source_path = (
            "packing/cases/gobel_family/packing.py"
            if fam == goebel.SQUARE
            else "packing/cases/gobel_strip/packing.py"
        )
        witness = q2_to_witness_v2(
            wid,
            sqs,
            side,
            source_path=source_path,
            limitations=(
                f"Exact Q(sqrt(2)) upper-bound witness from {fam} "
                f"(params={meta['params']}, donor n={meta['donor_n']}, "
                f"deleted={meta['deleted_squares']}). Feasibility only; no optimality claim."
            ),
            certificate_meta={
                "family": fam,
                "params": meta["params"],
                "donor_n": meta["donor_n"],
                "deleted_squares": meta["deleted_squares"],
            },
        )
        sha = write_witness_file(out_dir / rel, witness, fmt=fmt)
        exported.append(
            {
                "category": "goebel_only",
                "n": n,
                "id": wid,
                "path": rel.as_posix(),
                "exact_side": q2_text(side),
                "sha256": sha,
            }
        )

    for n, (cert, meta) in sorted(recipe_packings.items()):
        wid = f"W-lborder-recipe-n{n:04d}"
        rel = Path("l_border_recipes") / f"n-{n:04d}.{ext}"
        witness = certificate_to_witness_v2(
            wid,
            cert,
            source_path=str(meta["parent_repo_path"]),
            limitations=(
                "Exact rational upper-bound witness materialized by "
                f"construction_checker.write_out from {meta['source_id']} "
                f"(parent n={meta['source_n']}, t={meta['tiles_per_side']}, "
                f"L={meta['layers']}, d={meta['deleted_squares']}). "
                "Feasibility only; no optimality claim."
            ),
            certificate_meta={
                "recipe_source_id": meta["source_id"],
                "parent_n": meta["source_n"],
                "parent_sha256": meta["parent_sha256"],
                "tiles_per_side": meta["tiles_per_side"],
                "layers": meta["layers"],
                "deleted_squares": meta["deleted_squares"],
            },
        )
        sha = write_witness_file(out_dir / rel, witness, fmt=fmt)
        exported.append(
            {
                "category": "l_border_recipes",
                "n": n,
                "id": wid,
                "path": rel.as_posix(),
                "exact_side": legacy.literal(cert.side),
                "sha256": sha,
            }
        )

    for n, (cert, meta) in sorted(monotonicity_packings.items()):
        donor = meta["bh_donor"]
        wid = f"W-monotonicity-deletion-n{n:04d}"
        rel = Path("monotonicity_deletions") / f"n-{n:04d}.{ext}"
        witness = certificate_to_witness_v2(
            wid,
            cert,
            source_path=str(donor["donor_certificate_repo_path"]),
            limitations=(
                f"Exact rational upper-bound witness obtained by deleting "
                f"{donor['deleted_squares']} square(s) from donor n={donor['donor_n']} "
                f"({donor['donor_source_id']}). Feasibility only; no optimality claim."
            ),
            certificate_meta={
                "donor_n": donor["donor_n"],
                "donor_source_id": donor["donor_source_id"],
                "deleted_squares": donor["deleted_squares"],
            },
        )
        sha = write_witness_file(out_dir / rel, witness, fmt=fmt)
        exported.append(
            {
                "category": "monotonicity_deletions",
                "n": n,
                "id": wid,
                "path": rel.as_posix(),
                "exact_side": legacy.literal(cert.side),
                "sha256": sha,
            }
        )

    by_category = Counter(item["category"] for item in exported)
    index = {
        "schema": "n1024-baseline-witness-export/v1",
        "format": fmt,
        "total_witnesses": len(exported),
        "by_category": dict(sorted(by_category.items())),
        "witnesses": exported,
    }
    index_path = out_dir / "index.json"
    with atomic_output_file(index_path) as tmp:
        tmp.write_text(json.dumps(index, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return index


def assemble_baselines(
    *,
    packing_root: Path = ROOT,
    n_min: int = DEFAULT_N_MIN,
    n_max: int = DEFAULT_N_MAX,
    verify_all_goebel: bool = False,
    export_witnesses_dir: Path | None = None,
    export_format: Literal["yaml", "json"] = "yaml",
) -> dict[str, Any]:
    """Assemble and exact-verify all Tier A/B baselines for ``n = n_min..n_max``."""
    coverage_path = packing_root / "frontier" / "source-coverage.yaml"
    bh_current, bh_meta = audit.load_beyond_horizon_claims(
        coverage_path, n_min=n_min, n_max=n_max
    )

    friedman_summary, friedman_packings = assemble_friedman_offcentre(
        bh_current, n_min=n_min, n_max=n_max
    )
    goebel_summary, goebel_packings = assemble_goebel_baselines(
        bh_current, n_min=n_min, n_max=n_max, verify_all_goebel=verify_all_goebel
    )
    recipes_summary, recipe_packings = assemble_l_border_recipes(
        bh_current, packing_root=packing_root, n_min=n_min, n_max=n_max
    )
    monotonicity_summary, monotonicity_packings = assemble_monotonicity_gaps(
        bh_current,
        friedman_packings=friedman_packings,
        packing_root=packing_root,
        n_min=n_min,
        n_max=n_max,
    )

    export_summary: dict[str, Any] | None = None
    if export_witnesses_dir is not None:
        export_summary = export_witnesses(
            export_witnesses_dir,
            friedman_packings=friedman_packings,
            goebel_packings=goebel_packings,
            recipe_packings=recipe_packings,
            monotonicity_packings=monotonicity_packings,
            fmt=export_format,
        )

    manifest: dict[str, Any] = {
        "schema": "n1024-baselines-manifest/v1",
        "range": {"n_min": n_min, "n_max": n_max, "count": max(0, n_max - n_min + 1)},
        "beyond_horizon_current_count": bh_meta["current_count"],
        "friedman_offcentre": friedman_summary,
        "goebel": goebel_summary,
        "l_border_recipes": recipes_summary,
        "monotonicity_gaps": monotonicity_summary,
        "all_verified": bool(
            friedman_summary["all_members_verified"]
            and friedman_summary["all_improvements_verified"]
            and goebel_summary["all_goebel_only_verified"]
            and recipes_summary["all_verified"]
            and monotonicity_summary["all_bh_deletions_verified"]
            and monotonicity_summary["all_best_donors_verified"]
        ),
    }
    if export_summary is not None:
        manifest["exported_witnesses"] = {
            "total_witnesses": export_summary["total_witnesses"],
            "by_category": export_summary["by_category"],
            "format": export_summary["format"],
        }
    return manifest


def format_summary(manifest: Mapping[str, Any]) -> str:
    """Format a concise human-readable terminal summary of the verified baselines."""
    rng = manifest["range"]
    fr = manifest["friedman_offcentre"]
    gb = manifest["goebel"]
    lb = manifest["l_border_recipes"]
    mo = manifest["monotonicity_gaps"]

    lines = [
        f"Tier A/B Baseline Assembly & Exact Verification (n = {rng['n_min']}..{rng['n_max']})",
        f"  Overall exact verification: {'PASS' if manifest['all_verified'] else 'FAIL'}",
        "",
        (
            f"1. Friedman off-centre Q(sqrt(2)): {fr['admissible_member_count']} admissible "
            f"members (all verified={fr['all_members_verified']}), "
            f"{len(fr['members_beating_grid'])} beat grid ({fr['members_beating_grid']}), "
            f"{len(fr['members_beating_goebel'])}/{fr['admissible_member_count']} beat Göbel"
        ),
        (
            f"   Standing-baseline improvements ({fr['improving_counts_total']} counts, "
            f"all verified={fr['all_improvements_verified']}): {fr['improving_counts']}"
        ),
    ]
    lines.extend(
        f"     - n={imp['n']} (from {imp['donor_n']}, del={imp['deleted_squares']}, "
        f"a={imp['a']}, b={imp['b']}): {imp['exact_side']} "
        f"({imp['side_ceiling_12']}) vs {imp['prior_kind']} {imp['prior_side']} "
        f"(delta={imp['delta']:.12f})"
        for imp in fr["improvements"]
    )

    lines.extend(
        [
            "",
            (
                f"2. Göbel constructions: {gb['admissible_members_total']} admissible members "
                f"({gb['admissible_members_by_family']}), "
                f"{gb['admissible_members_geometry_verified']}/"
                f"{gb['admissible_members_total']} exact-verified geometrically"
            ),
            (
                f"   Göbel-only partition: {gb['goebel_only_total']} counts "
                f"({gb['goebel_only_by_family']}), "
                f"{len(gb['goebel_only_distinct_donors'])} distinct donors, "
                f"all verified={gb['all_goebel_only_verified']}"
            ),
            "",
            (
                f"3. Current BH L-border recipes: {lb['verified_count']}/{lb['total_recipes']} "
                f"materialized & exact-verified (by_source={lb['by_source']}, "
                f"discrepancies={len(lb['discrepancies'])}, "
                f"missing_builders={len(lb['missing_builders'])})"
            ),
            f"   Counts: {lb['counts']}",
            "",
            (
                f"4. Current BH monotonicity gaps: {mo['violation_count']} violations "
                f"(nontrivial={mo['nontrivial_count']}, "
                f"rounding-level={mo['rounding_level_count']}), "
                f"all BH donor deletions verified={mo['all_bh_deletions_verified']}, "
                f"upgraded by Friedman off-centre={mo['upgraded_by_friedman_counts']}"
            ),
        ]
    )
    for gap in mo["gaps"]:
        bd = gap["bh_donor"]
        bf = gap["best_donor_with_friedman"]
        upgrade_tag = (
            f" -> UPGRADED to {bf['donor_source']} n={bf['donor_n']} "
            f"({bf['side_ceiling_12']}, delta={bf['delta_vs_bh']:.12f})"
            if gap["upgraded_by_friedman_offcentre"]
            else ""
        )
        lines.append(
            f"     - n={gap['n']}: BH {gap['current_bh_side']} -> donor n={bd['donor_n']} "
            f"({bd['donor_source_id']}, del={bd['deleted_squares']}, "
            f"delta={bd['delta_vs_bh']:.12g}, verified={bd['verified']}){upgrade_tag}"
        )

    if "exported_witnesses" in manifest:
        exp = manifest["exported_witnesses"]
        lines.extend(
            [
                "",
                (
                    f"5. Exported Witness/v2 files: {exp['total_witnesses']} "
                    f"({exp['by_category']}, format={exp['format']})"
                ),
            ]
        )
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point for ``python3 -m devtools.assemble_n1024_baselines``."""
    parser = argparse.ArgumentParser(
        description="Assemble and exact-verify Tier A/B baselines for n = 325..1024."
    )
    parser.add_argument(
        "--packing-root",
        type=Path,
        default=ROOT,
        help="Path to the packing/ directory (default: repo packing/).",
    )
    parser.add_argument(
        "--n-min",
        type=int,
        default=DEFAULT_N_MIN,
        help=f"Minimum count to analyze (default: {DEFAULT_N_MIN}).",
    )
    parser.add_argument(
        "--n-max",
        type=int,
        default=DEFAULT_N_MAX,
        help=f"Maximum count to analyze (default: {DEFAULT_N_MAX}).",
    )
    parser.add_argument(
        "--verify-all-goebel",
        action="store_true",
        help="Exact-verify full Q(sqrt(2)) geometry for all 47 admissible Göbel members.",
    )
    parser.add_argument(
        "--json-out",
        type=Path,
        default=None,
        help="Write canonical deterministic JSON manifest to PATH.",
    )
    parser.add_argument(
        "--export-witnesses-dir",
        type=Path,
        default=None,
        help="Export verified Witness/v2 files into DIR (staged outside Git).",
    )
    parser.add_argument(
        "--export-format",
        choices=("yaml", "json"),
        default="yaml",
        help="File format for --export-witnesses-dir (default: yaml).",
    )
    parser.add_argument(
        "--summary",
        action="store_true",
        help="Print human-readable summary to stdout.",
    )
    args = parser.parse_args(argv)

    manifest = assemble_baselines(
        packing_root=args.packing_root,
        n_min=args.n_min,
        n_max=args.n_max,
        verify_all_goebel=args.verify_all_goebel,
        export_witnesses_dir=args.export_witnesses_dir,
        export_format=args.export_format,
    )

    if args.json_out is not None:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        with atomic_output_file(args.json_out) as tmp:
            tmp.write_text(
                json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
            )

    if args.summary or args.json_out is None:
        print(format_summary(manifest))

    return 0 if manifest["all_verified"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
