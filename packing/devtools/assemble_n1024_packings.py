#!/usr/bin/env python3
"""Assemble, polish, exact-certify, and two-route verify packings for n = 325..1024.

Selects the tightest valid packing per count across all available exact and
numerical sources, promotes numerical packings to exact rational ``Witness/v2``
certificates with zero unverified floats, verifies every witness on two
independent exact routes, enforces exact downward monotonicity ``s(n) <= s(n+1)``
via verified 1-square deletions, and cross-checks all 700 exact bounds against
``devtools.assemble_n1024_lower_bounds`` with zero contradictions.

Source priority when candidates tie within ``TIE_TOLERANCE = 1e-8``::

    grid > exact_algebraic (Friedman off-centre / Göbel)
         > exact_cert (in-repo retained / franciscouzo / mishapolk)
         > geiserx_f64 > evand_seed

Run from ``packing/`` with the project interpreter::

    packing/.venv/bin/python3 -m devtools.assemble_n1024_packings \\
        --output-dir storage/local/staging/witnesses-325-1024 \\
        --workers 8 --summary
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import math
import re
import statistics
import struct
import subprocess
import tempfile
import time
from collections import Counter
from collections.abc import Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass
from fractions import Fraction
from functools import cmp_to_key
from pathlib import Path
from typing import Any, Literal

import yaml
from gmpy2 import mpq
from strif import atomic_output_file

from devtools import assemble_n1024_baselines as baselines
from devtools import assemble_n1024_lower_bounds as lower_bounds
from devtools import audit_n1024_sources as audit
from devtools import check_algebraic_witness_independent as alg_independent
from devtools import check_rational_witness_independent as rat_independent
from devtools import construction_checker as checker
from devtools import evand_exact_certificates as legacy
from devtools import goebel_construction as goebel
from devtools.retained_data import read_retained_text
from sqpack.verify import check_unit_squares, edge_axes, exact_sign, project, separated
from sqpack.witness import (
    exact_verify,
    materialize_exact_witness,
    validate_witness_document,
    witness_envelope,
)
from sqpack.yamlio import load_yaml

ROOT = Path(__file__).resolve().parent.parent
REPO = ROOT.parent
DEFAULT_ATTIC_DIR = REPO / "attic"
DEFAULT_OUTPUT_DIR = ROOT / "storage" / "local" / "staging" / "witnesses-325-1024"
WITNESS_SCHEMA = ROOT / "witnesses" / "witness.schema.yaml"
DEFAULT_N_MIN = 325
DEFAULT_N_MAX = 1024

#: Exact-source tie-breaking window: within this side delta, higher-priority exact sources win.
TIE_TOLERANCE = 1e-8
#: Dilation ladder tried during exact rational conversion (0 first when strictly separated).
DEFAULT_DILATIONS: tuple[Fraction, ...] = (
    Fraction(0),
    Fraction(1, 10**12),
    Fraction(1, 10**11),
    Fraction(1, 10**10),
    Fraction(1, 10**9),
    Fraction(1, 10**8),
    Fraction(1, 10**7),
)
#: Counts where evand/frontier.json records a Kaggle claim-only side below the integer grid.
EVAND_CLAIM_ONLY_COUNTS: frozenset[int] = frozenset({605, 762, 819, 877, 1000})

_ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_HALF_PI = math.pi / 2.0

type SourceTier = Literal[
    "grid",
    "friedman_offcentre",
    "goebel",
    "in_repo_cert",
    "franciscouzo_cert",
    "franciscouzo_construction",
    "mishapolk_cert",
    "geiserx_f64",
    "evand_seed",
]

TIER_PRIORITY: dict[SourceTier, int] = {
    "grid": 0,
    "friedman_offcentre": 1,
    "goebel": 1,
    "in_repo_cert": 2,
    "franciscouzo_cert": 2,
    "franciscouzo_construction": 2,
    "mishapolk_cert": 2,
    "geiserx_f64": 3,
    "evand_seed": 4,
}

#: Deterministic tie-breaker within equal exact sides in the same priority group.
#: Prefer franciscouzo's per-count human attribution over generic retained packet names on ties.
TIER_SUBPRIORITY: dict[SourceTier, int] = {
    "grid": 0,
    "friedman_offcentre": 0,
    "goebel": 1,
    "franciscouzo_cert": 0,
    "franciscouzo_construction": 1,
    "mishapolk_cert": 2,
    "in_repo_cert": 3,
    "geiserx_f64": 0,
    "evand_seed": 0,
}

type Q2 = baselines.Q2
type RatPoint = tuple[mpq, mpq]
type _IndepRatPoint = tuple[rat_independent.Rational, rat_independent.Rational]
type _IndepRatProjection = tuple[
    _IndepRatPoint, tuple[rat_independent.Rational, rat_independent.Rational]
]


@dataclass(frozen=True, slots=True)
class Attribution:
    """Full primary and upstream attribution preserved for one count."""

    author: str
    source_name: str
    source_url: str | None = None
    source_date: str | None = None
    evand_credit: dict[str, Any] | None = None
    claim_only_note: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Serialize to a deterministic JSON-compatible mapping."""
        return {
            "author": self.author,
            "source_name": self.source_name,
            "source_url": self.source_url,
            "source_date": self.source_date,
            "evand_credit": self.evand_credit,
            "claim_only_note": self.claim_only_note,
        }


@dataclass(frozen=True, slots=True)
class CandidateSource:
    """One candidate packing source discovered for count ``n``."""

    n: int
    tier: SourceTier
    side_float: float
    attribution: Attribution
    side_exact_q: Fraction | None = None
    side_exact_q2: Q2 | None = None
    payload: dict[str, Any] | None = None

    @property
    def priority(self) -> int:
        return TIER_PRIORITY[self.tier]

    @property
    def exact_q2(self) -> Q2 | None:
        if self.side_exact_q2 is not None:
            return self.side_exact_q2
        if self.side_exact_q is not None:
            return (self.side_exact_q, Fraction(0))
        return None


@dataclass(frozen=True, slots=True)
class TwoRouteResult:
    """Exact verification outcome across both independent verification routes."""

    route1_ok: bool
    route2_ok: bool
    route1_checker: str
    route2_checker: str
    field: str
    pairs_tested: int
    all_pairs: int
    touching_pairs: int
    strict_pairs: int
    container_contacts: int
    failures: tuple[str, ...]

    @property
    def passed(self) -> bool:
        return self.route1_ok and self.route2_ok and not self.failures

    def to_dict(self) -> dict[str, Any]:
        return {
            "passed": self.passed,
            "route1_ok": self.route1_ok,
            "route2_ok": self.route2_ok,
            "route1_checker": self.route1_checker,
            "route2_checker": self.route2_checker,
            "field": self.field,
            "pairs_tested": self.pairs_tested,
            "all_pairs": self.all_pairs,
            "touching_pairs": self.touching_pairs,
            "strict_pairs": self.strict_pairs,
            "container_contacts": self.container_contacts,
            "failure_count": len(self.failures),
            "failures": list(self.failures[:20]),
        }


@dataclass(frozen=True, slots=True)
class FqResult:
    """Outcome of running ``fq check`` or ``fq quench`` on a binary64 configuration."""

    side: float
    min_gap: float
    min_wall: float
    poses_deg: tuple[tuple[float, float, float], ...]
    mode: str
    seconds: float


# ---------------------------------------------------------------------------
# Exact rational geometry, half-angle tangent, and minimal outward dilation
# ---------------------------------------------------------------------------


def half_angle_tangent_exact(theta_rad: float, *, max_denominator: int = 10**15) -> Fraction:
    """Return exact rational ``t = tan(theta / 2)`` for ``theta`` reduced mod ``pi/2``.

    Snaps sub-1e-15 residual angles to exact ``0`` so axis-aligned squares carry
    ``basis = ["1", "0"]`` without bloated denominators.
    """
    ang = theta_rad % _HALF_PI
    if ang < 1e-15 or abs(ang - _HALF_PI) < 1e-15:
        return Fraction(0)
    return Fraction(math.tan(ang / 2.0)).limit_denominator(max_denominator)


def basis_from_half_tangent(t: Fraction) -> tuple[Fraction, Fraction]:
    """Exact unit vector ``(cos, sin) = ((1 - t^2)/(1 + t^2), 2t/(1 + t^2))`` over ``Q``."""
    t2 = t * t
    denom = 1 + t2
    return (1 - t2) / denom, (2 * t) / denom


def _decimal_fraction(value: float) -> Fraction:
    """Convert a binary64 float to a compact decimal ``Fraction`` via 17-digit round-trip."""
    return Fraction(f"{value:.17g}")


def _round_fraction(value: Fraction, scale: int) -> Fraction:
    """Round ``value`` to the nearest integer multiple of ``1 / scale``."""
    return Fraction(round(value * scale), scale)


def dilate_poses_to_certificate(
    n: int,
    poses_rad: Sequence[tuple[float, float, float]],
    *,
    deltas: Sequence[Fraction] = DEFAULT_DILATIONS,
    max_denominator: int = 10**15,
    center_digits: int = 18,
    side_digits: int = 16,
) -> tuple[legacy.Certificate, Fraction]:
    """Convert binary64 poses ``(x, y, theta_rad)`` to an exact verified rational certificate.

    Tries each outward center dilation ``delta`` in ``deltas`` (starting at ``0`` when
    already strictly separated, escalating up to ``1e-7`` if needed). Every square has
    exact unit length over ``Q`` via ``t = Fraction(tan(theta/2)).limit_denominator(10^15)``.
    Returns the first ``(Certificate, delta)`` that passes exact two-route verification.
    """
    if len(poses_rad) != n:
        raise ValueError(f"expected {n} poses, got {len(poses_rad)}")
    if n < 1:
        raise ValueError(f"n must be >= 1, got {n}")

    raw_centers = [(_decimal_fraction(x), _decimal_fraction(y)) for x, y, _ in poses_rad]
    tangents = [
        half_angle_tangent_exact(theta, max_denominator=max_denominator)
        for _, _, theta in poses_rad
    ]
    half_extents: list[Fraction] = []
    for t in tangents:
        cos_v, sin_v = basis_from_half_tangent(t)
        half_extents.append((abs(cos_v) + abs(sin_v)) / 2)

    center_scale = 10**center_digits
    side_scale = 10**side_digits
    last_failures: tuple[str, ...] = ()

    for delta in deltas:
        factor = Fraction(1) + delta
        if delta == 0:
            scaled = raw_centers
        else:
            scaled = [
                (
                    _round_fraction(cx * factor, center_scale),
                    _round_fraction(cy * factor, center_scale),
                )
                for cx, cy in raw_centers
            ]

        min_x = min(cx - h for (cx, _), h in zip(scaled, half_extents, strict=True))
        max_x = max(cx + h for (cx, _), h in zip(scaled, half_extents, strict=True))
        min_y = min(cy - h for (_, cy), h in zip(scaled, half_extents, strict=True))
        max_y = max(cy + h for (_, cy), h in zip(scaled, half_extents, strict=True))

        shift_x = Fraction(math.floor(min_x * side_scale), side_scale)
        shift_y = Fraction(math.floor(min_y * side_scale), side_scale)
        shifted_poses = tuple(
            legacy.Pose(cx - shift_x, cy - shift_y, t)
            for (cx, cy), t in zip(scaled, tangents, strict=True)
        )
        raw_side = max(max_x - shift_x, max_y - shift_y)
        side_exact = Fraction(math.ceil(raw_side * side_scale), side_scale)
        cert = legacy.Certificate(n, side_exact, shifted_poses)

        report = baselines.verify_rational_certificate_exact(cert)
        if report.valid:
            return cert, delta
        last_failures = report.failures

    raise RuntimeError(
        f"n={n}: rational dilation failed across deltas={list(deltas)}; "
        f"last failures: {last_failures[:5]}"
    )


# ---------------------------------------------------------------------------
# Canonical Witness/v2 builders (grid, rational, algebraic, deletion)
# ---------------------------------------------------------------------------


def build_canonical_grid_certificate(n: int) -> legacy.Certificate:
    """Build the canonical ``row-major-y-up`` exact rational grid for ``n`` unit squares."""
    if n < 1:
        raise ValueError(f"n must be >= 1, got {n}")
    k = audit.ceil_sqrt(n)
    half = Fraction(1, 2)
    zero = Fraction(0)
    poses = tuple(
        legacy.Pose(Fraction(idx % k) + half, Fraction(idx // k) + half, zero)
        for idx in range(n)
    )
    return legacy.Certificate(n, Fraction(k), poses)


def _source_block(
    *,
    path: str,
    url: str | None = None,
    retrieved: str | None = None,
    revision: str | None = None,
) -> dict[str, str]:
    """Construct a schema-valid ``witness.source`` mapping."""
    block: dict[str, str] = {"path": path}
    if url:
        block["url"] = url
    if retrieved and _ISO_DATE_RE.fullmatch(retrieved):
        block["retrieved"] = retrieved
    if revision:
        block["revision"] = revision
    return block


def build_rational_witness_v2(
    *,
    witness_id: str,
    cert: legacy.Certificate,
    source_tier: SourceTier,
    attribution: Attribution,
    source_path: str,
    source_revision: str | None = None,
    limitations: str,
    extra_cert_meta: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Build a schema-compliant rational ``center-basis`` ``Witness/v2`` dictionary."""
    cert_block: dict[str, Any] = {
        "kind": "exact-rational-sat",
        "field": "Q",
        "exact_side": legacy.literal(cert.side),
        "source_tier": source_tier,
        "attribution": attribution.to_dict(),
    }
    if extra_cert_meta:
        cert_block.update(dict(extra_cert_meta))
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
        "source": _source_block(
            path=source_path,
            url=attribution.source_url,
            retrieved=attribution.source_date,
            revision=source_revision,
        ),
        "certificate": cert_block,
    }


def build_algebraic_witness_v2(
    *,
    witness_id: str,
    squares: Sequence[baselines.Q2Square],
    side: Q2,
    source_tier: SourceTier,
    attribution: Attribution,
    source_path: str,
    limitations: str,
    extra_cert_meta: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Build a schema-compliant ``Q(sqrt(2))`` ``Witness/v2`` via ``q2_to_witness_v2``."""
    meta: dict[str, Any] = {
        "source_tier": source_tier,
        "attribution": attribution.to_dict(),
    }
    if extra_cert_meta:
        meta.update(dict(extra_cert_meta))
    witness = baselines.q2_to_witness_v2(
        witness_id,
        squares,
        side,
        source_path=source_path,
        limitations=limitations,
        certificate_meta=meta,
    )
    witness["source"] = _source_block(
        path=source_path,
        url=attribution.source_url,
        retrieved=attribution.source_date,
    )
    return witness


def make_deletion_witness_v2(
    donor_witness: Mapping[str, Any],
    *,
    target_n: int,
    donor_n: int,
    attribution: Attribution,
) -> dict[str, Any]:
    """Construct a verified 1-square deletion witness for ``target_n`` from ``donor_n``."""
    if not 1 <= target_n < donor_n:
        raise ValueError(f"invalid deletion target_n={target_n} from donor_n={donor_n}")
    donor_squares = donor_witness["squares"]
    if len(donor_squares) != donor_n:
        raise ValueError(f"donor witness has {len(donor_squares)} squares, expected {donor_n}")

    new_squares = [dict(sq, id=idx) for idx, sq in enumerate(donor_squares[:target_n], start=1)]
    donor_cert = dict(donor_witness.get("certificate") or {})
    root_donor = int(donor_cert.get("deletion_root_donor", donor_n))
    new_cert = dict(donor_cert)
    new_cert["derived_by_deletion_from"] = donor_n
    new_cert["deletion_root_donor"] = root_donor
    new_cert["attribution"] = attribution.to_dict()

    witness: dict[str, Any] = {
        "id": f"W-n1024-n{target_n:04d}",
        "n": target_n,
        "side": donor_witness["side"],
        "square_size": donor_witness["square_size"],
        "representation": donor_witness["representation"],
        "scalar": dict(donor_witness["scalar"]),
        "coordinates": dict(donor_witness["coordinates"]),
        "squares": new_squares,
        "claim": {
            "coordinate_provenance": "verified",
            "method": "exact-algebraic",
            "limitations": (
                f"Exact feasible upper-bound witness obtained by deleting {donor_n - target_n} "
                f"square(s) from verified n={donor_n} witness (root donor n={root_donor}) to "
                "enforce strict monotonicity s(n) <= s(n+1). "
                "Feasibility only; no optimality claim."
            ),
        },
        "source": dict(donor_witness["source"]),
        "certificate": new_cert,
    }
    return witness


# ---------------------------------------------------------------------------
# Exact side parsing and comparison across Q and Q(sqrt(2))
# ---------------------------------------------------------------------------


def witness_exact_side_q2(witness: Mapping[str, Any]) -> Q2:
    """Extract the exact side of a rational or ``Q(sqrt(2))`` Witness/v2 as ``(p, q)``."""
    kind = str(witness["scalar"]["kind"])
    raw_side = witness["side"]
    if kind == "rational":
        return (Fraction(str(raw_side)), Fraction(0))
    if kind == "algebraic-number-field":
        if not isinstance(raw_side, list) or len(raw_side) != 2:
            raise ValueError(f"expected degree-2 Q(sqrt(2)) side array, got {raw_side!r}")
        return (Fraction(str(raw_side[0])), Fraction(str(raw_side[1])))
    raise ValueError(f"unsupported exact scalar kind {kind!r}")


def q2_to_float(value: Q2) -> float:
    """Convert ``p + q*sqrt(2)`` to binary64 float for display/delta stats."""
    if value[1] == 0:
        return float(value[0])
    return float(baselines.q2_decimal_mp(value, digits=25))


def format_exact_side(value: Q2, *, kind: str) -> str:
    """Format exact side deterministically for ``manifest.json``."""
    if kind == "rational" or value[1] == 0:
        return legacy.literal(value[0])
    return baselines.q2_text(value)


def compare_q2(left: Q2, right: Q2) -> int:
    """Exact sign of ``left - right`` over ``Q(sqrt(2))``: ``-1``, ``0``, or ``+1``."""
    return baselines.q2_sign((left[0] - right[0], left[1] - right[1]))


# ---------------------------------------------------------------------------
# Two-route exact verification directly on Witness/v2 documents
# ---------------------------------------------------------------------------


def _mpq_sign(value: mpq) -> int:
    return (value > 0) - (value < 0)


def _to_mpq(value: Fraction) -> mpq:
    return mpq(value.numerator, value.denominator)


def _exact_candidate_pairs_mpq(centres: Sequence[RatPoint]) -> list[tuple[int, int]]:
    """Exact spatial filter over ``Q``: every pair with ``dx^2 + dy^2 < 2``."""
    n = len(centres)
    order = sorted(range(n), key=lambda idx: centres[idx][0])
    two = mpq(2)
    three_halves = mpq(3, 2)
    neg_three_halves = mpq(-3, 2)
    pairs: list[tuple[int, int]] = []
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
                pairs.append((min(left, right), max(left, right)))
    return pairs


def _mpq_sqpack_separated(
    left: Sequence[RatPoint],
    right: Sequence[RatPoint],
    left_own: Sequence[tuple[Any, tuple[Any, Any]]],
    right_own: Sequence[tuple[Any, tuple[Any, Any]]],
) -> int | None:
    """``sqpack.verify`` exact SAT verdict over ``gmpy2.mpq``."""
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


def _mpq_independent_separated(
    left: Sequence[RatPoint],
    right: Sequence[RatPoint],
    left_own: Sequence[_IndepRatProjection],
    right_own: Sequence[_IndepRatProjection],
) -> int | None:
    """Independent-route exact SAT verdict via ``check_rational_witness_independent``."""
    best: int | None = None
    for axis, (left_min, left_max) in left_own:
        right_min, right_max = rat_independent.interval(right, axis)
        gap_a = right_min - left_max
        if gap_a > 0:
            return 1
        gap_b = left_min - right_max
        if gap_b > 0:
            return 1
        if gap_a == 0 or gap_b == 0:
            best = 0
    for axis, (right_min, right_max) in right_own:
        left_min, left_max = rat_independent.interval(left, axis)
        gap_a = right_min - left_max
        if gap_a > 0:
            return 1
        gap_b = left_min - right_max
        if gap_b > 0:
            return 1
        if gap_a == 0 or gap_b == 0:
            best = 0
    return best


def _parse_independent_rational_squares(
    witness: Mapping[str, Any],
) -> tuple[list[list[RatPoint]], list[RatPoint], mpq, list[str]]:
    """Independently parse rational ``Witness/v2`` geometry into ``mpq`` without ``sqpack``."""
    failures: list[str] = []
    side = _to_mpq(Fraction(str(witness["side"])))
    if side <= 0:
        failures.append("independent: container side is not positive")
    representation = str(witness["representation"])
    half = mpq(1, 2)
    squares: list[list[RatPoint]] = []
    centres: list[RatPoint] = []
    for index, sq in enumerate(witness["squares"], start=1):
        if representation == "center-basis":
            cx = _to_mpq(Fraction(str(sq["center"][0])))
            cy = _to_mpq(Fraction(str(sq["center"][1])))
            cos_v = _to_mpq(Fraction(str(sq["basis"][0])))
            sin_v = _to_mpq(Fraction(str(sq["basis"][1])))
            if cos_v * cos_v + sin_v * sin_v != 1:
                failures.append(f"independent: square {index} basis is not unit length")
            corners = [
                (cx + cos_v * a - sin_v * b, cy + sin_v * a + cos_v * b)
                for a, b in ((half, half), (-half, half), (-half, -half), (half, -half))
            ]
            squares.append(corners)
            centres.append((cx, cy))
        elif representation == "corners":
            corners = [
                (_to_mpq(Fraction(str(pt[0]))), _to_mpq(Fraction(str(pt[1]))))
                for pt in sq["corners"]
            ]
            cx = (corners[0][0] + corners[1][0] + corners[2][0] + corners[3][0]) / 4
            cy = (corners[0][1] + corners[1][1] + corners[2][1] + corners[3][1]) / 4
            squares.append(corners)
            centres.append((cx, cy))
        else:
            failures.append(f"independent: unsupported representation {representation!r}")
    return squares, centres, side, failures


def verify_witness_two_route(
    witness: Mapping[str, Any],
    *,
    exhaustive: bool = False,
) -> TwoRouteResult:
    """Validate a ``Witness/v2`` document and exact-verify it on two independent routes.

    - Always validates the document against ``packing/witnesses/witness.schema.yaml`` and
      ``sqpack.witness.check_witness_semantics``.
    - For ``scalar.kind == "rational"``:
      - Route 1 materializes via ``sqpack.witness.materialize_exact_witness`` and verifies
        via ``sqpack.verify`` predicates (or full ``sqpack.witness.exact_verify`` when
        ``exhaustive=True``).
      - Route 2 independently parses the witness dict and verifies via
        ``devtools.check_rational_witness_independent`` predicates (or full
        ``check_squares`` when ``exhaustive=True``).
    - For ``scalar.kind == "algebraic-number-field"`` (``Q(sqrt(2))``):
      - Route 1 materializes via ``sqpack.witness.materialize_exact_witness`` and verifies
        via ``sqpack.verify`` (``check_unit_squares``, exact walls, exact ``separated``).
      - Route 2 runs ``devtools.check_algebraic_witness_independent.check_witness`` directly.
    """
    validated = validate_witness_document(
        witness_envelope(witness),
        path=WITNESS_SCHEMA,
        fallback_schema=WITNESS_SCHEMA,
    )
    n = int(validated["n"])
    all_pairs = n * (n - 1) // 2
    scalar_kind = str(validated["scalar"]["kind"])

    if scalar_kind == "rational":
        if exhaustive:
            r1_res, r1_rep = exact_verify(validated, rational_backend="gmp")
            indep_sqs, _indep_c, indep_side, parse_fail = _parse_independent_rational_squares(
                validated
            )
            r2_res = rat_independent.check_squares(
                indep_sqs, indep_side, rational_backend="gmp"
            )
            failures = [f"route1: {item}" for item in r1_res["failures"]]
            failures.extend(parse_fail)
            failures.extend(f"route2: {item}" for item in r2_res["failures"])
            return TwoRouteResult(
                route1_ok=bool(r1_res["verification_passed"]),
                route2_ok=bool(r2_res["verification_passed"]) and not parse_fail,
                route1_checker="sqpack.witness.exact_verify(gmp)",
                route2_checker="devtools.check_rational_witness_independent.check_squares(gmp)",
                field="Q",
                pairs_tested=int(r1_res["pairs_tested"]),
                all_pairs=all_pairs,
                touching_pairs=int(r1_rep.touching_pairs),
                strict_pairs=int(r1_rep.strict_pairs),
                container_contacts=int(r1_rep.container_contacts),
                failures=tuple(failures),
            )

        # Route 1: sqpack.witness materialization + sqpack.verify predicates over exact mpq
        r1_failures: list[str] = []
        raw_sqs, raw_side = materialize_exact_witness(validated)
        side_r1 = _to_mpq(raw_side)
        sqs_r1: list[list[RatPoint]] = [
            [(_to_mpq(x), _to_mpq(y)) for x, y in sq] for sq in raw_sqs
        ]
        centres_r1: list[RatPoint] = [
            (
                (sq[0][0] + sq[1][0] + sq[2][0] + sq[3][0]) / 4,
                (sq[0][1] + sq[1][1] + sq[2][1] + sq[3][1]) / 4,
            )
            for sq in sqs_r1
        ]
        r1_failures.extend(
            f"route1:{kind}: {detail}" for kind, detail in check_unit_squares(sqs_r1, _mpq_sign)
        )
        contacts = 0
        for index, sq in enumerate(sqs_r1, start=1):
            for x, y in sq:
                for clearance in (x, y, side_r1 - x, side_r1 - y):
                    if clearance < 0:
                        r1_failures.append(f"route1: square {index} violates container wall")
                    elif clearance == 0:
                        contacts += 1
        pairs_r1 = _exact_candidate_pairs_mpq(centres_r1)
        r1_own = [
            [(axis, project(sq, axis, _mpq_sign)) for axis in edge_axes(sq)] for sq in sqs_r1
        ]
        touching = 0
        strict = 0
        for left, right in pairs_r1:
            verdict = _mpq_sqpack_separated(
                sqs_r1[left], sqs_r1[right], r1_own[left], r1_own[right]
            )
            if verdict is None:
                r1_failures.append(f"route1: squares {left + 1} and {right + 1} overlap")
            elif verdict == 0:
                touching += 1
            else:
                strict += 1

        # Route 2: independent parsing + check_rational_witness_independent predicates over mpq
        sqs_r2, centres_r2, side_r2, r2_failures = _parse_independent_rational_squares(
            validated
        )
        for index, (sq, centre) in enumerate(zip(sqs_r2, centres_r2, strict=True), start=1):
            r2_failures.extend(
                f"route2: {m}" for m in rat_independent.square_failures(sq, index)
            )
            mean_x = (sq[0][0] + sq[1][0] + sq[2][0] + sq[3][0]) / 4
            mean_y = (sq[0][1] + sq[1][1] + sq[2][1] + sq[3][1]) / 4
            if mean_x != centre[0] or mean_y != centre[1]:
                r2_failures.append(f"route2: square {index} corner mean differs from centre")
            for x, y in sq:
                if x < 0 or y < 0 or side_r2 - x < 0 or side_r2 - y < 0:
                    r2_failures.append(f"route2: square {index} violates container wall")
        pairs_r2 = _exact_candidate_pairs_mpq(centres_r2)
        r2_own: list[list[_IndepRatProjection]] = [
            [(axis, rat_independent.interval(sq, axis)) for axis in rat_independent.axes(sq)]
            for sq in sqs_r2
        ]
        for left, right in pairs_r2:
            indep_verdict = _mpq_independent_separated(
                sqs_r2[left], sqs_r2[right], r2_own[left], r2_own[right]
            )
            if indep_verdict is None:
                r2_failures.append(f"route2: squares {left + 1} and {right + 1} overlap")

        return TwoRouteResult(
            route1_ok=not r1_failures,
            route2_ok=not r2_failures,
            route1_checker="sqpack.witness+sqpack.verify(exact-spatial-mpq)",
            route2_checker="devtools.check_rational_witness_independent(exact-spatial-mpq)",
            field="Q",
            pairs_tested=len(pairs_r1),
            all_pairs=all_pairs,
            touching_pairs=touching,
            strict_pairs=strict,
            container_contacts=contacts,
            failures=tuple(r1_failures + r2_failures),
        )

    if scalar_kind == "algebraic-number-field":
        # Route 1: sqpack.witness.materialize_exact_witness + sqpack.verify over NumberField
        r1_failures = []
        fe_sqs, fe_side = materialize_exact_witness(validated)
        r1_failures.extend(
            f"route1:{kind}: {detail}"
            for kind, detail in check_unit_squares(fe_sqs, exact_sign)
        )
        contacts = 0
        for index, sq in enumerate(fe_sqs, start=1):
            for px, py in sq:
                for val in (px, py, fe_side - px, fe_side - py):
                    sg = exact_sign(val)
                    if sg < 0:
                        r1_failures.append(f"route1: square {index} violates container wall")
                    elif sg == 0:
                        contacts += 1
        fe_centres = [
            (
                sum((pt[0] for pt in sq), fe_side.field.zero) / 4,
                sum((pt[1] for pt in sq), fe_side.field.zero) / 4,
            )
            for sq in fe_sqs
        ]
        two = fe_side.field.rational(2)
        root2 = fe_side.field.alpha
        order = sorted(
            range(len(fe_sqs)),
            key=cmp_to_key(lambda a, b: exact_sign(fe_centres[a][0] - fe_centres[b][0])),
        )
        pairs_checked = 0
        touching = 0
        strict = 0
        for pos, left in enumerate(order):
            lxi, lyi = fe_centres[left]
            for right in order[pos + 1 :]:
                dx = fe_centres[right][0] - lxi
                if exact_sign(dx - root2) >= 0:
                    break
                dy = fe_centres[right][1] - lyi
                if exact_sign(dy - root2) >= 0 or exact_sign(dy + root2) <= 0:
                    continue
                if exact_sign(dx * dx + dy * dy - two) < 0:
                    pairs_checked += 1
                    verdict = separated(fe_sqs[left], fe_sqs[right], exact_sign)
                    if verdict is None:
                        r1_failures.append(
                            f"route1: squares {left + 1} and {right + 1} overlap"
                        )
                    elif verdict == 0:
                        touching += 1
                    else:
                        strict += 1

        # Route 2: independent algebraic checker directly on the validated Witness/v2 dict
        r2_res = alg_independent.check_witness(validated)
        r2_failures = [f"route2: {item}" for item in r2_res["failures"]]
        return TwoRouteResult(
            route1_ok=not r1_failures,
            route2_ok=bool(r2_res["verification_passed"]),
            route1_checker="sqpack.witness+sqpack.verify(exact-spatial-Q(sqrt(2)))",
            route2_checker="devtools.check_algebraic_witness_independent.check_witness",
            field="Q(sqrt(2))",
            pairs_tested=pairs_checked,
            all_pairs=all_pairs,
            touching_pairs=touching,
            strict_pairs=strict,
            container_contacts=contacts,
            failures=tuple(r1_failures + r2_failures),
        )

    raise ValueError(f"unsupported scalar kind for exact verification: {scalar_kind!r}")


# ---------------------------------------------------------------------------
# Rust `fq` polisher wrapper (`fq check` and `fq quench`)
# ---------------------------------------------------------------------------


def _write_fq_cfg(
    path: Path, n: int, side: float, poses_deg: Sequence[tuple[float, float, float]]
) -> None:
    lines = [f"{n} {side:.17g}\n"]
    lines.extend(f"{x:.17g} {y:.17g} {deg % 90.0:.17g}\n" for x, y, deg in poses_deg)
    path.write_text("".join(lines), encoding="utf-8")


def _read_fq_cfg(path: Path) -> tuple[int, float, tuple[tuple[float, float, float], ...]]:
    rows = [
        line.split()
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]
    n = int(rows[0][0])
    side = float(rows[0][1])
    poses = tuple((float(r[0]), float(r[1]), float(r[2])) for r in rows[1 : n + 1])
    if len(poses) != n:
        raise ValueError(f"{path}: expected {n} rows, got {len(poses)}")
    return n, side, poses


def run_fq_check(
    fq_bin: Path,
    n: int,
    side: float,
    poses_deg: Sequence[tuple[float, float, float]],
) -> tuple[float, float]:
    """Run ``fq check`` and return ``(min_gap, min_wall)``."""
    with tempfile.TemporaryDirectory() as td:
        inp = Path(td) / "in.txt"
        _write_fq_cfg(inp, n, side, poses_deg)
        out = subprocess.check_output(
            [str(fq_bin), "check", "--in", str(inp)],
            text=True,
            timeout=120,
        ).strip()
    parts = out.split()
    return float(parts[2]), float(parts[4])


def run_fq_quench_attempt(
    fq_bin: Path,
    n: int,
    side: float,
    poses_deg: Sequence[tuple[float, float, float]],
    *,
    extra_args: Sequence[str],
    mode_label: str,
    timeout_seconds: int = 300,
) -> FqResult:
    """Run one ``fq quench`` attempt and parse its JSON metrics and output poses."""
    with tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        inp = tdp / "in.txt"
        outp = tdp / "out.txt"
        _write_fq_cfg(inp, n, side, poses_deg)
        started = time.perf_counter()
        stdout = subprocess.check_output(
            [str(fq_bin), "quench", "--in", str(inp), "--out", str(outp), *extra_args],
            text=True,
            timeout=timeout_seconds,
        ).strip()
        elapsed = time.perf_counter() - started
        json_line = next(
            (line for line in reversed(stdout.splitlines()) if line.lstrip().startswith("{")),
            "",
        )
        if not json_line:
            raise RuntimeError(f"fq quench produced no JSON output: {stdout[-300:]}")
        metrics = json.loads(json_line)
        _n_out, s_out, out_poses = _read_fq_cfg(outp)
    return FqResult(
        side=float(s_out),
        min_gap=float(metrics["min_gap"]),
        min_wall=float(metrics["min_wall"]),
        poses_deg=out_poses,
        mode=mode_label,
        seconds=elapsed,
    )


def polish_with_fq(
    fq_bin: Path,
    n: int,
    s_ref: float,
    poses_deg: Sequence[tuple[float, float, float]],
    *,
    is_float32_seed: bool,
) -> FqResult:
    """Polish a numerical packing using Rust ``fq quench`` with tight fallback ladder.

    For float32 seeds (``evand``), starts with ``--no-alm --loosen 1.00001`` (direct SLP
    polish inside the seed's contact basin, ~4-9s even at n=999 and ~1e-11 tight), then
    falls back to ``--loosen 1.0005`` and ``--loosen 1.02`` if infeasible or above
    ``s_ref + 1e-6`` / ``s_ref + 1e-5``, keeping the tightest strictly feasible result.
    """
    attempts: list[tuple[str, tuple[str, ...], float]] = (
        [
            ("no-alm-loosen-1.00001", ("--no-alm", "--loosen", "1.00001"), 1e-6),
            ("loosen-1.0005", ("--loosen", "1.0005"), 1e-5),
            ("loosen-1.02", ("--loosen", "1.02"), float("inf")),
        ]
        if is_float32_seed
        else [
            ("loosen-1.0005", ("--loosen", "1.0005"), 1e-5),
            ("loosen-1.02", ("--loosen", "1.02"), float("inf")),
        ]
    )

    best: FqResult | None = None
    for label, extra, accept_delta in attempts:
        res = run_fq_quench_attempt(
            fq_bin, n, s_ref, poses_deg, extra_args=extra, mode_label=label
        )
        feasible = res.min_gap > 1e-14 and res.min_wall > 1e-14
        if feasible and (best is None or res.side < best.side):
            best = res
        if best is not None and best.side <= s_ref + accept_delta:
            return best

    if best is None:
        raise RuntimeError(f"n={n}: fq quench produced no strictly feasible packing")
    return best


# ---------------------------------------------------------------------------
# Upstream source loading and candidate selection
# ---------------------------------------------------------------------------


def _format_claim_only_note(cell: Mapping[str, Any]) -> str | None:
    if cell.get("st") != "claim-only" and int(cell["n"]) not in EVAND_CLAIM_ONLY_COUNTS:
        return None
    claim = cell.get("claim") or {}
    if not claim:
        return None
    return (
        f"Kaggle claim-only bound reported without public coordinates: "
        f"s = {claim.get('s')} by {claim.get('team')} ({claim.get('date')}); "
        f"exact verified witness holds canonical integer grid s = {cell.get('k')}."
    )


def _evand_credit_dict(cell: Mapping[str, Any] | None) -> dict[str, Any] | None:
    if not cell or not isinstance(cell.get("cr"), Mapping):
        return None
    cr = dict(cell["cr"])
    cr["catalog"] = "evand/square-packing@06d9a459"
    return cr


def load_evand_catalog(
    attic_dir: Path,
) -> tuple[dict[int, dict[str, Any]], bytes, Path]:
    """Load ``evand/square-packing`` ``frontier.json``, ``frontier.bin``, and ``fq`` path."""
    evand_root = attic_dir / "evand-square-packing"
    data_dir = evand_root / "site" / "www" / "data"
    fj = json.loads((data_dir / "frontier.json").read_text(encoding="utf-8"))
    cells = {int(cell["n"]): cell for cell in fj["cells"]}
    bin_bytes = (data_dir / "frontier.bin").read_bytes()
    fq_bin = evand_root / "search" / "packer" / "target" / "release" / "fq"
    return cells, bin_bytes, fq_bin


def extract_evand_seed_poses_deg(
    cell: Mapping[str, Any], bin_bytes: bytes
) -> tuple[tuple[float, float, float], ...]:
    """Unpack float32 ``(x, y, ang_deg)`` poses from ``evand/frontier.bin``."""
    n = int(cell["n"])
    off = int(cell["off"])
    poses: list[tuple[float, float, float]] = []
    for i in range(n):
        x, y, ang_deg = struct.unpack_from("<fff", bin_bytes, 12 * (off + i))
        poses.append((float(x), float(y), float(ang_deg)))
    return tuple(poses)


def load_geiserx_packings(
    attic_dir: Path, *, n_min: int, n_max: int
) -> dict[int, tuple[float, float, float, tuple[tuple[float, float, float], ...]]]:
    """Load binary64 packings from ``GeiserX/squares-in-squares`` for ``n_min..n_max``.

    Returns ``n -> (span_side, min_x, min_y, tuple_of_(x, y, theta_rad))``.
    """
    csv_gz = attic_dir / "geiserx-squares-in-squares" / "data" / "submission-best.csv.gz"
    if not csv_gz.is_file():
        return {}
    by_n: dict[int, list[tuple[float, float, float]]] = {}
    with gzip.open(csv_gz, "rt", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            n = int(row["n"])
            if n_min <= n <= n_max:
                by_n.setdefault(n, []).append(
                    (float(row["x"]), float(row["y"]), float(row["angle"]))
                )
    out: dict[int, tuple[float, float, float, tuple[tuple[float, float, float], ...]]] = {}
    for n, pts in by_n.items():
        if len(pts) != n:
            continue
        min_x = min_y = float("inf")
        max_x = max_y = float("-inf")
        for x, y, rad in pts:
            h = 0.5 * (abs(math.cos(rad)) + abs(math.sin(rad)))
            min_x = min(min_x, x - h)
            max_x = max(max_x, x + h)
            min_y = min(min_y, y - h)
            max_y = max(max_y, y + h)
        span = max(max_x - min_x, max_y - min_y)
        out[n] = (span, min_x, min_y, tuple(pts))
    return out


def _read_cert_header_side(path: Path) -> tuple[int, Fraction] | None:
    """Fast header-only reader for retained ``.cert`` / ``.cert.gz`` files."""
    text = read_retained_text(path)
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        fields = stripped.split()
        if len(fields) == 2 and fields[0].isdigit():
            try:
                return int(fields[0]), Fraction(fields[1])
            except ValueError, ZeroDivisionError:
                return None
        return None
    return None


def _in_repo_packet_attribution(packet_dir: Path) -> tuple[str, str, str | None, str | None]:
    """Read author, source_name, url, and date from a retained packet's declaration."""
    packet_name = packet_dir.name
    decl_path = packet_dir / "acquisition" / "declaration.json"
    if packet_name == "amundsk-issue798-2026-10-24":
        return (
            "Amund Kristiansen (@amundsk)",
            "jlevy/squares issue #798 (amundsk retained packet)",
            "https://gist.github.com/amundsk/e4df936fb09c68446598d4c8309d0166",
            "2026-10-24",
        )
    url: str | None = None
    date: str | None = None
    if decl_path.is_file():
        decl = json.loads(decl_path.read_text(encoding="utf-8"))
        raw_url = decl.get("source_url")
        if isinstance(raw_url, str) and raw_url:
            url = raw_url
        raw_ret = decl.get("retrieved_at_utc")
        if isinstance(raw_ret, str) and len(raw_ret) >= 10:
            date = raw_ret[:10]
    m = re.search(r"(\d{4}-\d{2}-\d{2})$", packet_name)
    if date is None and m is not None:
        date = m.group(1)
    return (packet_name, f"Retained in-repo packet ({packet_name})", url, date)


def load_in_repo_cert_candidates(
    packing_root: Path, *, n_min: int, n_max: int
) -> dict[int, tuple[Fraction, Path, tuple[str, str, str | None, str | None]]]:
    """Scan retained ``packing/resources/web/*/source/**/*.cert(.gz)`` for ``n_min..n_max``."""
    web_dir = packing_root / "resources" / "web"
    if not web_dir.is_dir():
        return {}
    best: dict[int, tuple[Fraction, Path, tuple[str, str, str | None, str | None]]] = {}
    meta_cache: dict[Path, tuple[str, str, str | None, str | None]] = {}
    cert_paths = sorted(
        list(web_dir.glob("*/source/**/*.cert")) + list(web_dir.glob("*/source/**/*.cert.gz"))
    )
    for path in cert_paths:
        parsed = _read_cert_header_side(path)
        if parsed is None:
            continue
        n, side = parsed
        if not (n_min <= n <= n_max):
            continue
        if n not in best or side < best[n][0]:
            packet_dir = path.relative_to(web_dir).parts[0]
            pdir = web_dir / packet_dir
            if pdir not in meta_cache:
                meta_cache[pdir] = _in_repo_packet_attribution(pdir)
            best[n] = (side, path, meta_cache[pdir])
    return best


def load_karimi_bounds(attic_dir: Path, *, n_min: int, n_max: int) -> dict[int, Fraction]:
    """Check ``karimi-square-packing/filled_records.csv`` for entries in ``n_min..n_max``."""
    csv_path = attic_dir / "karimi-square-packing" / "filled_records.csv"
    if not csv_path.is_file():
        return {}
    found: dict[int, Fraction] = {}
    with csv_path.open("r", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            n = int(row["n"])
            if n_min <= n <= n_max:
                found[n] = Fraction(row["side_exact"])
    return found


def select_best_candidate(
    candidates: Sequence[CandidateSource],
    *,
    tie_tolerance: float = TIE_TOLERANCE,
) -> CandidateSource:
    """Select the smallest valid candidate, breaking ties within ``tie_tolerance`` by priority.

    Priority order: ``grid > exact_algebraic > exact_cert > geiserx_f64 > evand_seed``.
    Within the winning priority group, exact sources are ordered by exact ``Q(sqrt(2))``
    comparison (never floats) and then deterministic subpriority.
    """
    if not candidates:
        raise ValueError("cannot select from an empty candidate list")
    min_side = min(cand.side_float for cand in candidates)
    contenders = [cand for cand in candidates if cand.side_float <= min_side + tie_tolerance]
    best_priority = min(cand.priority for cand in contenders)
    group = [cand for cand in contenders if cand.priority == best_priority]

    def _cmp(left: CandidateSource, right: CandidateSource) -> int:
        lq = left.exact_q2
        rq = right.exact_q2
        if lq is not None and rq is not None:
            sig = compare_q2(lq, rq)
            if sig != 0:
                return sig
        elif left.side_float != right.side_float:
            return -1 if left.side_float < right.side_float else 1
        ls = TIER_SUBPRIORITY[left.tier]
        rs = TIER_SUBPRIORITY[right.tier]
        return (ls > rs) - (ls < rs)

    group.sort(key=cmp_to_key(_cmp))
    return group[0]


def discover_candidates_for_range(
    *,
    packing_root: Path = ROOT,
    attic_dir: Path = DEFAULT_ATTIC_DIR,
    n_min: int = DEFAULT_N_MIN,
    n_max: int = DEFAULT_N_MAX,
) -> tuple[
    dict[int, list[CandidateSource]],
    dict[int, dict[str, Any]],
    bytes,
    Path,
    dict[int, Fraction],
]:
    """Discover all candidate sources for every ``n`` in ``n_min..n_max``."""
    evand_cells, evand_bin, fq_bin = load_evand_catalog(attic_dir)
    geiserx_map = load_geiserx_packings(attic_dir, n_min=n_min, n_max=n_max)
    in_repo_certs = load_in_repo_cert_candidates(packing_root, n_min=n_min, n_max=n_max)
    karimi_bounds = load_karimi_bounds(attic_dir, n_min=n_min, n_max=n_max)

    fc_root = attic_dir / "franciscouzo-square-packing"
    fc_entries: dict[str, Any] = {}
    fc_date = "2026-10-28"
    if (fc_root / "certified_bounds.json").is_file():
        fc_doc = json.loads((fc_root / "certified_bounds.json").read_text(encoding="utf-8"))
        fc_entries = fc_doc.get("entries", {})
        fc_date = str(fc_doc.get("generated", fc_date))[:10]

    mp_root = attic_dir / "mishapolk-square-packing-records"
    mp_entries: dict[str, Any] = {}
    mp_date = "2026-11-16"
    if (mp_root / "certified_bounds.json").is_file():
        mp_doc = json.loads((mp_root / "certified_bounds.json").read_text(encoding="utf-8"))
        mp_entries = mp_doc.get("entries", {})
        mp_date = str(mp_doc.get("generated", mp_date))[:10]

    off_table = audit.build_friedman_offcentre_table(n_max)
    off_params_by_donor: dict[int, tuple[int, int]] = {
        member_n: (a, b)
        for a, b, member_n in baselines.enumerate_friedman_offcentre_params(
            n_min=1, n_max=n_max + 200
        )
    }

    candidates_by_n: dict[int, list[CandidateSource]] = {}
    for n in range(n_min, n_max + 1):
        cands: list[CandidateSource] = []
        ev_cell = evand_cells.get(n)
        ev_credit = _evand_credit_dict(ev_cell)
        claim_note = _format_claim_only_note(ev_cell) if ev_cell is not None else None

        # 1. Canonical grid
        k = audit.ceil_sqrt(n)
        cands.append(
            CandidateSource(
                n=n,
                tier="grid",
                side_float=float(k),
                side_exact_q=Fraction(k),
                attribution=Attribution(
                    author="Canonical integer square grid",
                    source_name="Integer square grid (row-major-y-up)",
                    source_url=None,
                    source_date=None,
                    evand_credit=ev_credit,
                    claim_only_note=claim_note,
                ),
                payload={"k": k},
            )
        )

        # 2a. Friedman off-centre Q(sqrt(2))
        off_form = off_table[n] if n < len(off_table) else None
        if off_form is not None and off_form.count in off_params_by_donor:
            a, b = off_params_by_donor[off_form.count]
            q2_side: Q2 = (off_form.p, off_form.q)
            cands.append(
                CandidateSource(
                    n=n,
                    tier="friedman_offcentre",
                    side_float=q2_to_float(q2_side),
                    side_exact_q2=q2_side,
                    attribution=Attribution(
                        author="Erich Friedman",
                        source_name=(
                            "Friedman off-centre Q(sqrt(2)) family "
                            "(cases.gobel_offcentre.packing)"
                        ),
                        source_url="https://erich-friedman.github.io/packing/squinsqu/",
                        source_date="1998",
                        evand_credit=ev_credit,
                        claim_only_note=claim_note,
                    ),
                    payload={"a": a, "b": b, "donor_n": off_form.count},
                )
            )

        # 2b. Göbel constructions Q(sqrt(2))
        g_form = goebel.side(n)
        g_side: Q2 = (g_form.p, g_form.q)
        cands.append(
            CandidateSource(
                n=n,
                tier="goebel",
                side_float=q2_to_float(g_side),
                side_exact_q2=g_side,
                attribution=Attribution(
                    author="Frits Göbel",
                    source_name=(
                        f"Göbel {g_form.family} construction (devtools.goebel_construction)"
                    ),
                    source_url="https://kingbird.myphotos.cc/packing/squares_in_squares.html",
                    source_date="1979",
                    evand_credit=ev_credit,
                    claim_only_note=claim_note,
                ),
                payload={"form": g_form},
            )
        )

        # 3a. Retained in-repo exact certificates
        if n in in_repo_certs:
            side_q, cert_path, (author, src_name, src_url, src_date) = in_repo_certs[n]
            cands.append(
                CandidateSource(
                    n=n,
                    tier="in_repo_cert",
                    side_float=float(side_q),
                    side_exact_q=side_q,
                    attribution=Attribution(
                        author=author,
                        source_name=src_name,
                        source_url=src_url,
                        source_date=src_date,
                        evand_credit=ev_credit,
                        claim_only_note=claim_note,
                    ),
                    payload={"cert_path": str(cert_path)},
                )
            )

        # 3b. franciscouzo exact certificates & L-border constructions
        fc_entry = fc_entries.get(str(n))
        if isinstance(fc_entry, Mapping):
            fc_kind = str(fc_entry.get("kind", ""))
            credit_text = str(fc_entry.get("credit") or "Francisco Couzo")
            if fc_kind == "certificate":
                cert_rel = str(fc_entry["certificate"])
                cert_abs = fc_root / cert_rel
                if cert_abs.is_file():
                    side_q = Fraction(str(fc_entry["bound"]))
                    cands.append(
                        CandidateSource(
                            n=n,
                            tier="franciscouzo_cert",
                            side_float=float(side_q),
                            side_exact_q=side_q,
                            attribution=Attribution(
                                author=credit_text,
                                source_name="franciscouzo/square-packing (exact .cert)",
                                source_url="https://github.com/franciscouzo/square-packing/tree/712c6a6e",
                                source_date=fc_date,
                                evand_credit=ev_credit,
                                claim_only_note=claim_note,
                            ),
                            payload={
                                "cert_path": str(cert_abs),
                                "cert_rel": cert_rel,
                                "source_n": int(fc_entry.get("source_n", n)),
                                "deleted_squares": int(fc_entry.get("deleted_squares", 0)),
                                "expected_bound": str(fc_entry["bound"]),
                            },
                        )
                    )
            elif fc_kind == "construction":
                constr = fc_entry.get("construction") or {}
                if constr.get("kind") == checker.TILING:
                    parent_rel = str(fc_entry["certificate"])
                    parent_abs = fc_root / parent_rel
                    if parent_abs.is_file():
                        side_q = Fraction(str(fc_entry["bound"]))
                        cands.append(
                            CandidateSource(
                                n=n,
                                tier="franciscouzo_construction",
                                side_float=float(side_q),
                                side_exact_q=side_q,
                                attribution=Attribution(
                                    author=credit_text,
                                    source_name=(
                                        "franciscouzo/square-packing "
                                        "(exact square tiling and L-border)"
                                    ),
                                    source_url="https://github.com/franciscouzo/square-packing/tree/712c6a6e",
                                    source_date=fc_date,
                                    evand_credit=ev_credit,
                                    claim_only_note=claim_note,
                                ),
                                payload={
                                    "parent_path": str(parent_abs),
                                    "parent_rel": parent_rel,
                                    "parent_sha256": str(
                                        fc_entry.get("certificate_sha256", "")
                                    ),
                                    "source_n": int(constr["source_n"]),
                                    "tiles_per_side": int(constr["tiles_per_side"]),
                                    "layers": int(constr["layers"]),
                                    "capacity": int(constr["capacity"]),
                                    "deleted_squares": int(fc_entry.get("deleted_squares", 0)),
                                    "expected_bound": str(fc_entry["bound"]),
                                },
                            )
                        )

        # 3c. mishapolk exact certificates
        mp_entry = mp_entries.get(str(n))
        if isinstance(mp_entry, Mapping) and mp_entry.get("kind") == "certificate":
            cert_rel = str(mp_entry["certificate"])
            cert_abs = mp_root / cert_rel
            if cert_abs.is_file():
                side_q = Fraction(str(mp_entry["bound"]))
                cands.append(
                    CandidateSource(
                        n=n,
                        tier="mishapolk_cert",
                        side_float=float(side_q),
                        side_exact_q=side_q,
                        attribution=Attribution(
                            author=str(
                                mp_entry.get("credit") or "Mykhailo Polkovskyi (Mishapolk)"
                            ),
                            source_name="Mishapolk/square-packing-records (exact .cert)",
                            source_url="https://github.com/Mishapolk/square-packing-records/tree/b637e6cf",
                            source_date=mp_date,
                            evand_credit=ev_credit,
                            claim_only_note=claim_note,
                        ),
                        payload={
                            "cert_path": str(cert_abs),
                            "cert_rel": cert_rel,
                            "expected_bound": str(mp_entry["bound"]),
                        },
                    )
                )

        # 4. GeiserX binary64 packings
        if n in geiserx_map:
            span, min_x, min_y, pts = geiserx_map[n]
            cands.append(
                CandidateSource(
                    n=n,
                    tier="geiserx_f64",
                    side_float=span,
                    attribution=Attribution(
                        author="Sergio Fernández Rubio (GeiserX)",
                        source_name=(
                            "GeiserX/squares-in-squares "
                            "(data/submission-best.csv.gz, Kaggle ref 58514241)"
                        ),
                        source_url="https://github.com/GeiserX/squares-in-squares/tree/71e8a1c9",
                        source_date="2026-11-18",
                        evand_credit=ev_credit,
                        claim_only_note=claim_note,
                    ),
                    payload={
                        "span": span,
                        "min_x": min_x,
                        "min_y": min_y,
                        "poses_rad": pts,
                    },
                )
            )

        # 5. evand float32 seed packings
        if ev_cell is not None and "off" in ev_cell:
            cr = ev_cell.get("cr") or {}
            author = str(cr.get("who") or "Evan Daniel (evand/square-packing)")
            src_name = str(cr.get("src") or "evand/square-packing frontier.bin")
            src_url = str(
                cr.get("url") or "https://github.com/evand/square-packing/tree/06d9a459"
            )
            src_date = str(cr.get("date") or "2026-12-05")
            cands.append(
                CandidateSource(
                    n=n,
                    tier="evand_seed",
                    side_float=float(ev_cell["s"]),
                    attribution=Attribution(
                        author=author,
                        source_name=src_name,
                        source_url=src_url,
                        source_date=src_date,
                        evand_credit=ev_credit,
                        claim_only_note=claim_note,
                    ),
                    payload={
                        "s_ref": float(ev_cell["s"]),
                        "off": int(ev_cell["off"]),
                    },
                )
            )

        candidates_by_n[n] = cands

    return candidates_by_n, evand_cells, evand_bin, fq_bin, karimi_bounds


# ---------------------------------------------------------------------------
# Per-count witness materialization, polishing, and verification worker
# ---------------------------------------------------------------------------


def _repo_relative_path(path: Path) -> str:
    try:
        return path.resolve().relative_to(REPO.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def _materialize_candidate(
    cand: CandidateSource,
    *,
    evand_cell: Mapping[str, Any] | None,
    evand_bin: bytes,
    fq_bin: Path,
) -> tuple[dict[str, Any], TwoRouteResult]:
    """Build and exact-verify a ``Witness/v2`` dictionary for the chosen candidate."""
    n = cand.n
    wid = f"W-n1024-n{n:04d}"
    payload = cand.payload or {}

    if cand.tier == "grid":
        cert = build_canonical_grid_certificate(n)
        witness = build_rational_witness_v2(
            witness_id=wid,
            cert=cert,
            source_tier="grid",
            attribution=cand.attribution,
            source_path="packing/devtools/assemble_n1024_packings.py",
            limitations=(
                f"Canonical row-major-y-up integer grid for n={n} in [0, {cert.side}]^2. "
                "Exact rational upper-bound witness; feasibility only."
            ),
            extra_cert_meta={"grid_layout": "row-major-y-up", "grid_side": int(cert.side)},
        )
    elif cand.tier == "friedman_offcentre":
        a, b = int(payload["a"]), int(payload["b"])
        donor_n = int(payload["donor_n"])
        full_sqs, side_q2 = baselines.build_friedman_offcentre_q2(a, b)
        deleted = donor_n - n
        witness = build_algebraic_witness_v2(
            witness_id=wid,
            squares=full_sqs[:n],
            side=side_q2,
            source_tier="friedman_offcentre",
            attribution=cand.attribution,
            source_path="packing/cases/gobel_offcentre/packing.py",
            limitations=(
                f"Exact Q(sqrt(2)) witness from Friedman's off-centre family (a={a}, b={b}, "
                f"donor n={donor_n}, deleted={deleted}). Feasibility only; no optimality claim."
            ),
            extra_cert_meta={
                "family": "friedman-offcentre",
                "a": a,
                "b": b,
                "donor_n": donor_n,
                "deleted_squares": deleted,
            },
        )
    elif cand.tier == "goebel":
        form: goebel.Form = payload["form"]
        params = baselines.goebel_params_for_form(form)
        sqs, side_q2 = baselines.build_goebel_form_q2(form, target_n=n)
        deleted = form.count - n
        src_path = (
            "packing/cases/gobel_family/packing.py"
            if form.family == goebel.SQUARE
            else "packing/cases/gobel_strip/packing.py"
        )
        witness = build_algebraic_witness_v2(
            witness_id=wid,
            squares=sqs,
            side=side_q2,
            source_tier="goebel",
            attribution=cand.attribution,
            source_path=src_path,
            limitations=(
                f"Exact Q(sqrt(2)) witness from Göbel {form.family} (params={params}, "
                f"donor n={form.count}, deleted={deleted}). "
                "Feasibility only; no optimality claim."
            ),
            extra_cert_meta={
                "family": form.family,
                "params": params,
                "donor_n": form.count,
                "deleted_squares": deleted,
            },
        )
    elif cand.tier in ("in_repo_cert", "franciscouzo_cert", "mishapolk_cert"):
        cert_path = Path(str(payload["cert_path"]))
        source_n = int(payload.get("source_n", n))
        deleted = int(payload.get("deleted_squares", 0))
        parsed = legacy.parse(read_retained_text(cert_path), expected_n=source_n)
        if deleted > 0:
            parsed = legacy.Certificate(n, parsed.side, parsed.poses[:n])
        if parsed.n != n:
            raise ValueError(f"{cert_path}: parsed n={parsed.n} != expected {n}")
        expected_bound = payload.get("expected_bound")
        if expected_bound is not None and parsed.side != Fraction(str(expected_bound)):
            raise ValueError(
                f"{cert_path}: header side {parsed.side} != index bound {expected_bound}"
            )
        revision = {
            "franciscouzo_cert": "712c6a6e",
            "mishapolk_cert": "b637e6cf",
            "in_repo_cert": None,
        }[cand.tier]
        witness = build_rational_witness_v2(
            witness_id=wid,
            cert=parsed,
            source_tier=cand.tier,
            attribution=cand.attribution,
            source_path=_repo_relative_path(cert_path),
            source_revision=revision,
            limitations=(
                f"Exact rational certificate imported losslessly from "
                f"{cand.attribution.source_name} and independently re-verified on both "
                "exact routes. Feasibility only."
            ),
            extra_cert_meta={
                "source_n": source_n,
                "deleted_squares": deleted,
                "source_cert_sha256": hashlib.sha256(cert_path.read_bytes()).hexdigest(),
            },
        )
    elif cand.tier == "franciscouzo_construction":
        parent_path = Path(str(payload["parent_path"]))
        source_n = int(payload["source_n"])
        parent_cert = legacy.parse(parent_path.read_text(encoding="utf-8"), expected_n=source_n)
        recipe = checker.Recipe(
            n=n,
            kind=checker.TILING,
            source_n=source_n,
            parent=str(payload["parent_rel"]),
            parent_sha256=str(payload["parent_sha256"]),
            bound=Fraction(str(payload["expected_bound"])),
            tiles_per_side=int(payload["tiles_per_side"]),
            layers=int(payload["layers"]),
            deleted=int(payload["deleted_squares"]),
            capacity=int(payload["capacity"]),
        )
        materialized = checker.write_out(recipe, parent_cert)
        if materialized.n != n or materialized.side != recipe.bound:
            raise ValueError(
                f"n={n}: construction mismatch got ({materialized.n}, {materialized.side}) "
                f"vs expected ({n}, {recipe.bound})"
            )
        witness = build_rational_witness_v2(
            witness_id=wid,
            cert=materialized,
            source_tier="franciscouzo_construction",
            attribution=cand.attribution,
            source_path=_repo_relative_path(parent_path),
            source_revision="712c6a6e",
            limitations=(
                "Exact rational witness materialized from franciscouzo/square-packing "
                f"L-border construction (parent n={source_n}, t={recipe.tiles_per_side}, "
                f"L={recipe.layers}, deleted={recipe.deleted}). Feasibility only."
            ),
            extra_cert_meta={
                "parent_n": source_n,
                "parent_sha256": hashlib.sha256(parent_path.read_bytes()).hexdigest(),
                "tiles_per_side": recipe.tiles_per_side,
                "layers": recipe.layers,
                "deleted_squares": recipe.deleted,
                "capacity": recipe.capacity,
            },
        )
    elif cand.tier == "geiserx_f64":
        span = float(payload["span"])
        min_x = float(payload["min_x"])
        min_y = float(payload["min_y"])
        poses_rad: tuple[tuple[float, float, float], ...] = payload["poses_rad"]
        wall_pad = 1e-12
        poses_deg_shifted = tuple(
            (x - min_x + wall_pad, y - min_y + wall_pad, math.degrees(rad) % 90.0)
            for x, y, rad in poses_rad
        )
        # Check feasibility with 1e-12 cushion on all four walls to absorb f64 ULP noise.
        mg, mw = run_fq_check(fq_bin, n, span + 2.0 * wall_pad, poses_deg_shifted)
        fq_meta: dict[str, Any] = {
            "fq_check_min_gap": mg,
            "fq_check_min_wall": mw,
            "fq_quenched": False,
        }
        if mg > 1e-13 and mw > 1e-13:
            cert, delta = dilate_poses_to_certificate(n, poses_rad)
        else:
            fq_res = polish_with_fq(fq_bin, n, span, poses_deg_shifted, is_float32_seed=True)
            fq_meta.update(
                {
                    "fq_quenched": True,
                    "fq_mode": fq_res.mode,
                    "fq_side": fq_res.side,
                    "fq_min_gap": fq_res.min_gap,
                    "fq_min_wall": fq_res.min_wall,
                }
            )
            polished_rad = tuple((x, y, math.radians(deg)) for x, y, deg in fq_res.poses_deg)
            cert, delta = dilate_poses_to_certificate(n, polished_rad)
        fq_meta["dilation_delta"] = legacy.literal(delta)
        witness = build_rational_witness_v2(
            witness_id=wid,
            cert=cert,
            source_tier="geiserx_f64",
            attribution=cand.attribution,
            source_path="attic/geiserx-squares-in-squares/data/submission-best.csv.gz",
            source_revision="71e8a1c9",
            limitations=(
                "Exact rational upper-bound witness converted from GeiserX binary64 submission "
                f"(dilation delta={legacy.literal(delta)}, tangent denominator<=10^15) "
                "and exact-verified on both routes. Feasibility only; no optimality claim."
            ),
            extra_cert_meta=fq_meta,
        )
    elif cand.tier == "evand_seed":
        if evand_cell is None:
            raise ValueError(f"n={n}: missing evand cell for evand_seed candidate")
        s_ref = float(payload["s_ref"])
        seed_deg = extract_evand_seed_poses_deg(evand_cell, evand_bin)
        fq_res = polish_with_fq(fq_bin, n, s_ref, seed_deg, is_float32_seed=True)
        polished_rad = tuple((x, y, math.radians(deg)) for x, y, deg in fq_res.poses_deg)
        cert, delta = dilate_poses_to_certificate(n, polished_rad)
        witness = build_rational_witness_v2(
            witness_id=wid,
            cert=cert,
            source_tier="evand_seed",
            attribution=cand.attribution,
            source_path="attic/evand-square-packing/site/www/data/frontier.bin",
            source_revision="06d9a459",
            limitations=(
                "Exact rational upper-bound witness polished from evand/square-packing float32 "
                f"seed via Rust fq quench ({fq_res.mode}, min_gap={fq_res.min_gap:.3e}, "
                f"dilation delta={legacy.literal(delta)}) and exact-verified on both routes. "
                "Feasibility only; no optimality claim."
            ),
            extra_cert_meta={
                "evand_s_ref": s_ref,
                "fq_mode": fq_res.mode,
                "fq_side": fq_res.side,
                "fq_min_gap": fq_res.min_gap,
                "fq_min_wall": fq_res.min_wall,
                "dilation_delta": legacy.literal(delta),
            },
        )
    else:
        raise ValueError(f"unknown source tier {cand.tier!r}")

    return witness, verify_witness_two_route(witness)


def write_witness_yaml(path: Path, witness: Mapping[str, Any]) -> str:
    """Serialize ``Witness/v2`` envelope atomically as YAML and return its SHA-256."""
    envelope = witness_envelope(witness)
    text = yaml.dump(
        envelope,
        Dumper=yaml.CSafeDumper,
        sort_keys=False,
        width=100,
        allow_unicode=True,
    )
    payload = text.encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    with atomic_output_file(path) as tmp:
        tmp.write_bytes(payload)
    return hashlib.sha256(payload).hexdigest()


def manifest_entry_from_witness(
    *,
    n: int,
    witness: Mapping[str, Any],
    verify_res: TwoRouteResult,
    source_tier: SourceTier,
    attribution: Attribution,
    evand_ref: float | None,
    sha256_hex: str,
    derived_by_deletion_from: int | None = None,
) -> dict[str, Any]:
    """Build one canonical deterministic row for ``manifest.json``."""
    kind = str(witness["scalar"]["kind"])
    side_q2 = witness_exact_side_q2(witness)
    side_float = q2_to_float(side_q2)
    delta_vs_evand = None if evand_ref is None else (side_float - evand_ref)
    return {
        "n": n,
        "witness_file": f"n-{n:04d}.yaml",
        "side_exact": format_exact_side(side_q2, kind=kind),
        "side_float": side_float,
        "kind": kind,
        "source_tier": source_tier,
        "author": attribution.author,
        "source_name": attribution.source_name,
        "source_url": attribution.source_url,
        "source_date": attribution.source_date,
        "evand_credit": attribution.evand_credit,
        "claim_only_note": attribution.claim_only_note,
        "evand_ref": evand_ref,
        "route1_ok": verify_res.route1_ok,
        "route2_ok": verify_res.route2_ok,
        "route1_checker": verify_res.route1_checker,
        "route2_checker": verify_res.route2_checker,
        "pairs_tested": verify_res.pairs_tested,
        "delta_vs_evand": delta_vs_evand,
        "sha256": sha256_hex,
        "derived_by_deletion_from": derived_by_deletion_from,
    }


def _process_one_count(
    cand: CandidateSource,
    evand_cell: Mapping[str, Any] | None,
    evand_bin_path: Path,
    fq_bin: Path,
    output_dir: Path,
    *,
    resume: bool,
    cached_entry: Mapping[str, Any] | None,
) -> dict[str, Any]:
    """Worker function for one count ``n`` (safe across ``ProcessPoolExecutor``)."""
    n = cand.n
    out_path = output_dir / f"n-{n:04d}.yaml"
    evand_ref = float(evand_cell["s"]) if evand_cell is not None else None

    if resume and out_path.is_file():
        file_sha = hashlib.sha256(out_path.read_bytes()).hexdigest()
        if (
            cached_entry is not None
            and cached_entry.get("sha256") == file_sha
            and bool(cached_entry.get("route1_ok"))
            and bool(cached_entry.get("route2_ok"))
            and cached_entry.get("source_tier") == cand.tier
            and cached_entry.get("derived_by_deletion_from") is None
        ):
            return dict(cached_entry)
        # Partial resume without matching manifest entry: re-verify existing file directly.
        doc = load_yaml(out_path.read_text(encoding="utf-8"))
        if isinstance(doc, Mapping) and isinstance(doc.get("witness"), Mapping):
            existing_w = doc["witness"]
            existing_cert = existing_w.get("certificate") or {}
            if (
                existing_w.get("n") == n
                and existing_cert.get("source_tier") == cand.tier
                and existing_cert.get("derived_by_deletion_from") is None
            ):
                res = verify_witness_two_route(existing_w)
                if res.passed:
                    return manifest_entry_from_witness(
                        n=n,
                        witness=existing_w,
                        verify_res=res,
                        source_tier=cand.tier,
                        attribution=cand.attribution,
                        evand_ref=evand_ref,
                        sha256_hex=file_sha,
                        derived_by_deletion_from=None,
                    )

    # Read only the needed slice of frontier.bin inside worker when needed.
    bin_bytes = evand_bin_path.read_bytes() if cand.tier == "evand_seed" else b""
    witness, res = _materialize_candidate(
        cand,
        evand_cell=evand_cell,
        evand_bin=bin_bytes,
        fq_bin=fq_bin,
    )
    if not res.passed:
        raise RuntimeError(
            f"n={n} ({cand.tier}) failed two-route exact verification: {res.failures[:5]}"
        )
    # Attach verification receipt metadata before writing final YAML.
    witness["certificate"]["verification"] = res.to_dict()
    sha256_hex = write_witness_yaml(out_path, witness)
    return manifest_entry_from_witness(
        n=n,
        witness=witness,
        verify_res=res,
        source_tier=cand.tier,
        attribution=cand.attribution,
        evand_ref=evand_ref,
        sha256_hex=sha256_hex,
        derived_by_deletion_from=None,
    )


# ---------------------------------------------------------------------------
# Strict downward monotonicity sweep & lower-bound cross-check
# ---------------------------------------------------------------------------


def enforce_monotonicity_sweep(
    entries_by_n: dict[int, dict[str, Any]],
    output_dir: Path,
    *,
    counts: Sequence[int],
) -> list[dict[str, Any]]:
    """Sweep downward across consecutive counts, tightening any ``side(n) > side(n+1)``.

    Uses exact ``Q(sqrt(2))`` comparison (covering both ``Q`` and ``Q(sqrt(2))``), replaces
    any violation with a verified 1-square deletion from ``n + 1``, re-verifies on both
    exact routes, rewrites ``n-{n:04d}.yaml``, and records ``derived_by_deletion_from``.
    """
    sorted_counts = sorted(counts)
    count_set = set(sorted_counts)
    deletions: list[dict[str, Any]] = []

    def _load_witness_and_side(n: int) -> tuple[dict[str, Any], Q2]:
        path = output_dir / f"n-{n:04d}.yaml"
        doc = load_yaml(path.read_text(encoding="utf-8"))
        if not isinstance(doc, Mapping) or not isinstance(doc.get("witness"), Mapping):
            raise TypeError(f"{path}: invalid Witness/v2 envelope")
        w = dict(doc["witness"])
        return w, witness_exact_side_q2(w)

    side_cache: dict[int, Q2] = {}
    for n in sorted_counts:
        _w, side_q2 = _load_witness_and_side(n)
        side_cache[n] = side_q2

    for n in reversed(sorted_counts):
        donor_n = n + 1
        if donor_n not in count_set:
            continue
        if compare_q2(side_cache[n], side_cache[donor_n]) <= 0:
            continue

        donor_w, donor_side = _load_witness_and_side(donor_n)
        old_entry = entries_by_n[n]
        donor_entry = entries_by_n[donor_n]
        attr = Attribution(
            author=str(donor_entry["author"]),
            source_name=str(donor_entry["source_name"]),
            source_url=donor_entry["source_url"],
            source_date=donor_entry["source_date"],
            evand_credit=old_entry["evand_credit"],
            claim_only_note=old_entry["claim_only_note"],
        )
        new_w = make_deletion_witness_v2(
            donor_w,
            target_n=n,
            donor_n=donor_n,
            attribution=attr,
        )
        res = verify_witness_two_route(new_w)
        if not res.passed:
            raise RuntimeError(
                f"n={n}: 1-square deletion from n={donor_n} failed exact verification: "
                f"{res.failures[:5]}"
            )
        new_w["certificate"]["verification"] = res.to_dict()
        sha256_hex = write_witness_yaml(output_dir / f"n-{n:04d}.yaml", new_w)
        side_cache[n] = donor_side
        old_side_float = float(old_entry["side_float"])
        new_entry = manifest_entry_from_witness(
            n=n,
            witness=new_w,
            verify_res=res,
            source_tier=donor_entry["source_tier"],
            attribution=attr,
            evand_ref=old_entry["evand_ref"],
            sha256_hex=sha256_hex,
            derived_by_deletion_from=donor_n,
        )
        entries_by_n[n] = new_entry
        deletions.append(
            {
                "n": n,
                "derived_by_deletion_from": donor_n,
                "old_side_float": old_side_float,
                "new_side_float": float(new_entry["side_float"]),
                "improvement": old_side_float - float(new_entry["side_float"]),
            }
        )

    # Final exact monotonicity assertion
    for n in sorted_counts:
        if (n + 1) in count_set and compare_q2(side_cache[n], side_cache[n + 1]) > 0:
            raise AssertionError(
                f"monotonicity violation remains at n={n}: "
                f"{side_cache[n]} > {side_cache[n + 1]}"
            )
    return list(reversed(deletions))


def check_lower_bound_consistency(
    entries_by_n: Mapping[int, Mapping[str, Any]],
    output_dir: Path,
    *,
    counts: Sequence[int],
) -> list[dict[str, Any]]:
    """Cross-check all exact verified sides against ``assemble_n1024_lower_bounds``."""
    if not counts:
        return []
    n_min, n_max = min(counts), max(counts)
    lb_doc = lower_bounds.assemble_lower_bounds(n_min=n_min, n_max=n_max)
    lb_by_n = {int(rec["n"]): rec for rec in lb_doc["records"]}

    contradictions: list[dict[str, Any]] = []
    for n in sorted(counts):
        if n not in entries_by_n or n not in lb_by_n:
            continue
        path = output_dir / f"n-{n:04d}.yaml"
        doc = load_yaml(path.read_text(encoding="utf-8"))
        side_q2 = witness_exact_side_q2(doc["witness"])
        lb_rec = lb_by_n[n]
        vlb = Fraction(str(lb_rec["verified_lower_bound"]["value"]))
        rlb = Fraction(str(lb_rec["reported_lower_bound"]["value"]))
        if baselines.q2_compare_fraction(side_q2, vlb) < 0:
            contradictions.append(
                {
                    "n": n,
                    "lane": "verified_lower_bound",
                    "lower_bound": str(vlb),
                    "upper_bound": entries_by_n[n]["side_exact"],
                }
            )
        if baselines.q2_compare_fraction(side_q2, rlb) < 0:
            contradictions.append(
                {
                    "n": n,
                    "lane": "reported_lower_bound",
                    "lower_bound": str(rlb),
                    "upper_bound": entries_by_n[n]["side_exact"],
                }
            )
    return contradictions


# ---------------------------------------------------------------------------
# Full pipeline driver, deterministic manifest, and CLI
# ---------------------------------------------------------------------------


def build_manifest(
    *,
    entries_by_n: Mapping[int, dict[str, Any]],
    counts: Sequence[int],
    monotonicity_deletions: Sequence[Mapping[str, Any]],
    lower_bound_contradictions: Sequence[Mapping[str, Any]],
    karimi_counts_in_range: Sequence[int] = (),
) -> dict[str, Any]:
    """Assemble the deterministic ``manifest.json`` payload (no wall-clock fields)."""
    ordered = [entries_by_n[n] for n in sorted(counts)]
    by_tier = Counter(str(row["source_tier"]) for row in ordered)
    by_kind = Counter(str(row["kind"]) for row in ordered)
    verified_both = sum(1 for row in ordered if row["route1_ok"] and row["route2_ok"])

    deltas = [
        float(row["delta_vs_evand"]) for row in ordered if row["delta_vs_evand"] is not None
    ]
    non_grid_deltas = [
        float(row["delta_vs_evand"])
        for row in ordered
        if row["delta_vs_evand"] is not None and row["source_tier"] != "grid"
    ]
    evand_seed_deltas = [
        float(row["delta_vs_evand"])
        for row in ordered
        if row["delta_vs_evand"] is not None and row["source_tier"] == "evand_seed"
    ]

    def _stats(vals: Sequence[float]) -> dict[str, float | int | None]:
        if not vals:
            return {"count": 0, "min": None, "median": None, "max": None}
        return {
            "count": len(vals),
            "min": min(vals),
            "median": statistics.median(vals),
            "max": max(vals),
        }

    return {
        "schema": "n1024-verified-packings-manifest/v1",
        "range": {
            "n_min": min(counts) if counts else 0,
            "n_max": max(counts) if counts else 0,
            "count": len(ordered),
        },
        "counts_total": len(ordered),
        "verified_both_routes": verified_both,
        "all_verified": verified_both == len(ordered) and len(lower_bound_contradictions) == 0,
        "by_source_tier": dict(sorted(by_tier.items())),
        "by_scalar_kind": dict(sorted(by_kind.items())),
        "karimi_counts_in_range": sorted(karimi_counts_in_range),
        "monotonicity_violations": 0,
        "monotonicity_deletions_count": len(monotonicity_deletions),
        "monotonicity_deletions": list(monotonicity_deletions),
        "lower_bound_contradictions_count": len(lower_bound_contradictions),
        "lower_bound_contradictions": list(lower_bound_contradictions),
        "delta_vs_evand_stats": {
            "all": _stats(deltas),
            "non_grid": _stats(non_grid_deltas),
            "evand_seed": _stats(evand_seed_deltas),
        },
        "entries": ordered,
    }


def write_manifest(path: Path, manifest: Mapping[str, Any]) -> str:
    """Write ``manifest.json`` atomically and deterministically; return its SHA-256."""
    text = json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    payload = text.encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    with atomic_output_file(path) as tmp:
        tmp.write_bytes(payload)
    return hashlib.sha256(payload).hexdigest()


def assemble_packings(
    *,
    output_dir: Path = DEFAULT_OUTPUT_DIR,
    packing_root: Path = ROOT,
    attic_dir: Path = DEFAULT_ATTIC_DIR,
    counts: Sequence[int] | None = None,
    workers: int = 8,
    resume: bool = False,
    progress: bool = False,
) -> dict[str, Any]:
    """Run the full packing assembly, certification, monotonicity, and LB check pipeline."""
    target_counts = (
        sorted(set(counts))
        if counts is not None
        else list(range(DEFAULT_N_MIN, DEFAULT_N_MAX + 1))
    )
    if not target_counts:
        raise ValueError("counts must be non-empty")
    n_min, n_max = min(target_counts), max(target_counts)

    candidates_by_n, evand_cells, _evand_bin, fq_bin, karimi_bounds = (
        discover_candidates_for_range(
            packing_root=packing_root,
            attic_dir=attic_dir,
            n_min=n_min,
            n_max=n_max,
        )
    )
    selected: dict[int, CandidateSource] = {
        n: select_best_candidate(candidates_by_n[n]) for n in target_counts
    }

    cached_by_n: dict[int, dict[str, Any]] = {}
    manifest_path = output_dir / "manifest.json"
    if resume and manifest_path.is_file():
        prev = json.loads(manifest_path.read_text(encoding="utf-8"))
        for row in prev.get("entries", ()):
            cached_by_n[int(row["n"])] = row

    evand_bin_path = (
        attic_dir / "evand-square-packing" / "site" / "www" / "data" / "frontier.bin"
    )
    output_dir.mkdir(parents=True, exist_ok=True)

    # Schedule largest evand_seed jobs first (LPT) for optimal multi-core load balancing.
    def _schedule_key(n: int) -> tuple[int, int]:
        tier = selected[n].tier
        is_slow = 0 if tier == "evand_seed" else 1
        return (is_slow, -n)

    ordered_jobs = sorted(target_counts, key=_schedule_key)
    entries_by_n: dict[int, dict[str, Any]] = {}

    if workers <= 1:
        for done_idx, n in enumerate(ordered_jobs, start=1):
            entries_by_n[n] = _process_one_count(
                selected[n],
                evand_cells.get(n),
                evand_bin_path,
                fq_bin,
                output_dir,
                resume=resume,
                cached_entry=cached_by_n.get(n),
            )
            if progress and (done_idx % 50 == 0 or done_idx == len(ordered_jobs)):
                print(
                    f"[progress] {done_idx}/{len(ordered_jobs)} verified "
                    f"(latest n={n}, tier={selected[n].tier})",
                    flush=True,
                )
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            futures = {
                pool.submit(
                    _process_one_count,
                    selected[n],
                    evand_cells.get(n),
                    evand_bin_path,
                    fq_bin,
                    output_dir,
                    resume=resume,
                    cached_entry=cached_by_n.get(n),
                ): n
                for n in ordered_jobs
            }
            for done_count, fut in enumerate(as_completed(futures), start=1):
                n = futures[fut]
                entries_by_n[n] = fut.result()
                if progress and (done_count % 50 == 0 or done_count == len(ordered_jobs)):
                    print(
                        f"[progress] {done_count}/{len(ordered_jobs)} verified "
                        f"(latest n={n}, tier={selected[n].tier})",
                        flush=True,
                    )

    # Strict downward monotonicity sweep
    deletions = enforce_monotonicity_sweep(entries_by_n, output_dir, counts=target_counts)

    # Lower-bound consistency cross-check
    contradictions = check_lower_bound_consistency(
        entries_by_n, output_dir, counts=target_counts
    )
    if contradictions:
        raise AssertionError(
            f"lower-bound contradictions detected ({len(contradictions)}): {contradictions[:5]}"
        )

    manifest = build_manifest(
        entries_by_n=entries_by_n,
        counts=target_counts,
        monotonicity_deletions=deletions,
        lower_bound_contradictions=contradictions,
        karimi_counts_in_range=list(karimi_bounds),
    )
    write_manifest(manifest_path, manifest)
    return manifest


def format_summary(manifest: Mapping[str, Any], *, elapsed_seconds: float | None = None) -> str:
    """Format a concise human-readable terminal summary."""
    rng = manifest["range"]
    stats = manifest["delta_vs_evand_stats"]
    lines = [
        (
            f"Verified Packings Assembly (n = {rng['n_min']}..{rng['n_max']}, "
            f"count={rng['count']})"
        ),
        (
            f"  Two-route exact verified: "
            f"{manifest['verified_both_routes']}/{manifest['counts_total']}"
        ),
        f"  Overall PASS: {manifest['all_verified']}",
        f"  By source tier: {manifest['by_source_tier']}",
        f"  By scalar kind: {manifest['by_scalar_kind']}",
        (
            f"  Monotonicity: violations={manifest['monotonicity_violations']}, "
            f"1-square deletions applied={manifest['monotonicity_deletions_count']}"
        ),
        f"  Lower-bound contradictions: {manifest['lower_bound_contradictions_count']}",
    ]
    for label in ("all", "non_grid", "evand_seed"):
        st = stats[label]
        if st["count"]:
            lines.append(
                f"  delta_vs_evand ({label}, n={st['count']}): "
                f"min={st['min']:+.3e}, median={st['median']:+.3e}, max={st['max']:+.3e}"
            )
    if elapsed_seconds is not None:
        lines.append(f"  Wall time: {elapsed_seconds:.1f}s")
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point for ``python3 -m devtools.assemble_n1024_packings``."""
    parser = argparse.ArgumentParser(
        description="Assemble, polish, exact-certify, and verify packings for n = 325..1024."
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Staging directory for n-NNNN.yaml witnesses and manifest.json.",
    )
    parser.add_argument(
        "--packing-root",
        type=Path,
        default=ROOT,
        help="Path to the packing/ directory (default: repo packing/).",
    )
    parser.add_argument(
        "--attic-dir",
        type=Path,
        default=DEFAULT_ATTIC_DIR,
        help="Path to the gitignored attic/ directory holding upstream clones.",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=8,
        help="Parallel worker processes (default: 8).",
    )
    parser.add_argument(
        "--n",
        type=int,
        nargs="+",
        default=None,
        help="Optional explicit list of counts n to process (default: 325..1024).",
    )
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Reuse already-verified witness files in --output-dir.",
    )
    parser.add_argument(
        "--summary",
        action="store_true",
        help="Print human-readable summary to stdout.",
    )
    args = parser.parse_args(argv)

    started = time.perf_counter()
    manifest = assemble_packings(
        output_dir=args.output_dir,
        packing_root=args.packing_root,
        attic_dir=args.attic_dir,
        counts=args.n,
        workers=args.workers,
        resume=args.resume,
        progress=True,
    )
    elapsed = time.perf_counter() - started
    if args.summary:
        print(format_summary(manifest, elapsed_seconds=elapsed))
    else:
        print(
            f"verified={manifest['verified_both_routes']}/{manifest['counts_total']} "
            f"all_verified={manifest['all_verified']} wall={elapsed:.1f}s"
        )
    return 0 if manifest["all_verified"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
