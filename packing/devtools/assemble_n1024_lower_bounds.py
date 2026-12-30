#!/usr/bin/env python3
"""Assemble universal lower bounds for n = 325..1024 and audit evand exact-form parity.

This module provides two maintained, deterministic capabilities:

1. **Universal lower bounds and exact-family assembly (`n = 325..1024`, or any range
   `n_min..n_max` within `1..1024`):** Produces `SquarePackingCase/v2`-compatible
   `status`, `reported_status`, `verified_lower_bound`, and `reported_lower_bound`
   payloads with explicit theorem/evidence provenance synchronized with `results.yaml`:
   - `k^2`: trivial area bound (`V3/C3`, `E-basic-area-lower`).
   - `k^2 - 1` (`k >= 3`): Karakus Corollary 1.2 (`T-084`, `V3/C3`).
   - `k^2 - 2` (`k >= 2`): chelokot Lean compensation proof (`T-086`, `V3/C3`, independent
     of Nagamochi's Lemma 1 refuted in `T-085`).
   - `k^2 - 3` (`k >= 6`): Evan Daniel `Valid7` + Lean reduction (`T-064`, `V3/C3`).
   - `k^2 - 4` (`k >= 11`): verified `V3/C3` by monotonicity from `s(k^2 - 6) = k`
     (`T-426` on `11 <= k <= 13`, Karakuş `T-427` for all `k >= 14`; earlier reported
     direct family `T-081` for `k >= 5`).
   - `k^2 - 5` (`k >= 11`): verified `V3/C3` by monotonicity from `s(k^2 - 6) = k`
     (`T-426` on `11 <= k <= 13`, Karakuş `T-427` for all `k >= 14`; earlier reported
     direct family `T-298` for `k >= 7`).
   - `k^2 - 6` (`k >= 11`): de Winter `T-426` (`V3/C3`, `11 <= k <= 31`) and Karakuş
     uniform rectangle bound `T-427` (`V3/C3`, all `k >= 14`).
   - `k^2 - 7` (`k >= 11`): Karakuş `T-437` (`11 <= k <= 14`), de Winter `T-439`
     (`15 <= k <= 18`), de Winter `T-442` (`19 <= k <= 21`, covering up to `33`), and
     Vachharajani uniform periodic-measure theorem `T-443` (all `k >= 22`), all `V3/C3`.
   - Remaining non-square counts (`deficit >= 8`): verified and reported floor from
     `max(T-083, T-180)` computed strictly from the 34 retained exact rational intervals
     of Hosono's closed form (`T-180`, promoted to `V3/C3` via de Winter's `T-456` fast
     C++17+GMP replay) and Karakuş Corollary 6.2 (`T-083`, `V3/C3`).

   Includes cross-checks against live `packing/frontier/n-049..n-324.md` records and
   zero-contradiction checks against all in-repo beyond-horizon, classical (Goebel,
   Friedman off-centre, grid), and optional `evand/square-packing` upper bounds.

2. **Independent exact-form parity audit (`n <= 324`):** Audits the 8 candidate counts
   (`88, 106, 126, 152, 177, 266, 267, 301`) surfaced by `evand/square-packing` using
   SymPy irreducibility over Z, exact integer Descartes/Vincent-Collins-Akritas root
   isolation, exact rational bisection, and 100-digit `mpmath` root/residual checks
   against each case's certified rational upper bound `s_cert`, while checking
   `exact-side-register.json` and separating already-verified `T-193` staged houses from
   reported-only `T-121..T-123` candidates.

Run from `packing/` with the project interpreter::

    packing/.venv/bin/python3 -m devtools.assemble_n1024_lower_bounds --summary
    packing/.venv/bin/python3 -m devtools.assemble_n1024_lower_bounds \\
        --evand-root ../attic/evand-square-packing --summary
    packing/.venv/bin/python3 -m devtools.assemble_n1024_lower_bounds \\
        --evand-root ../attic/evand-square-packing --json-out /tmp/lb-n1024.json --summary
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from decimal import ROUND_FLOOR, Context, Decimal, localcontext
from fractions import Fraction
from pathlib import Path
from typing import Any

import mpmath as mp
import sympy as sp
import yaml
from strif import atomic_output_file

from devtools import audit_n1024_sources as audit
from devtools import exact_side_register as esr
from devtools import exact_sides
from devtools import goebel_construction as goebel

ROOT = Path(__file__).resolve().parent.parent
REPO = ROOT.parent
DEFAULT_FRONTIER_DIR = ROOT / "frontier"
DEFAULT_COVERAGE_PATH = DEFAULT_FRONTIER_DIR / "source-coverage.yaml"
DEFAULT_EXACT_SIDE_REGISTER = DEFAULT_FRONTIER_DIR / "exact-side-register.json"
DEFAULT_RESULTS_PATH = DEFAULT_FRONTIER_DIR / "results.yaml"
DEFAULT_T180_INTERVALS = audit.DEFAULT_T180_INTERVALS
DEFAULT_REPORTED_CATALOGUE = (
    ROOT
    / "resources"
    / "web"
    / "evand-exact-and-local-reports-2026-10-07"
    / "reported-catalogue.json"
)

CORPUS_HORIZON = 324
DEFAULT_N_MIN = 325
DEFAULT_N_MAX = 1024
DEFAULT_PARITY_COUNTS: tuple[int, ...] = (88, 106, 126, 152, 177, 266, 267, 301)

#: Decimal precision for exact floor truncations (12-sig-fig T-083, 12/30-place T-180).
WORK_DECIMAL_PREC = 80
VERIFIED_SIGNIFICANT = 12
T180_DISPLAY_PLACES = 12
T180_RATIONAL_PLACES = 30
ROOT_DIGITS = 100
UNRESTRICTED_SCOPE = (
    "Unrestricted unit-square packing with independent rotations and disjoint interiors."
)

AREA_LOWER_EVIDENCE = ("E-basic-area-lower",)
KARAKUS_EVIDENCE = ("E-karakus-strip-lower", "E-karakus-strip-measure-interval")
CHELOKOT_EVIDENCE = ("E-chelokot-square-minus-two-lean",)
K2M3_VERIFIED_EVIDENCE = ("E-k2m3-evand-valid7-qx2-replay", "E-k2m3-evand-bentz-lean-build")
K2M3_REPORTED_EVIDENCE = ("E-k2m3-evand-family-report",)
K2M4_REPORTED_EVIDENCE = ("E-k2m4-evand-family-report",)
K2M5_REPORTED_EVIDENCE = ("E-khalili-973-k2m5-family-report",)
K2M6_DE_WINTER_VERIFIED_EVIDENCE = ("E-de-winter-1290-k2m6-replay",)
K2M6_DE_WINTER_REPORTED_EVIDENCE = ("E-de-winter-1290-k2m6-report",)
K2M6_KARAKUS_VERIFIED_EVIDENCE = ("E-karakus-1309-rect-replay",)
K2M6_KARAKUS_REPORTED_EVIDENCE = ("E-karakus-1309-rect-report",)
K2M7_KARAKUS_VERIFIED_EVIDENCE = ("E-karakus-1333-k2m7-optimality-replay",)
K2M7_KARAKUS_REPORTED_EVIDENCE = ("E-karakus-1333-k2m7-optimality-report",)
K2M7_DE_WINTER_15_18_VERIFIED_EVIDENCE = ("E-de-winter-1325-k2m7-optimality-replay",)
K2M7_DE_WINTER_15_18_REPORTED_EVIDENCE = ("E-de-winter-1325-k2m7-optimality-report",)
K2M7_DE_WINTER_19_33_VERIFIED_EVIDENCE = ("E-de-winter-1330-k2m7-optimality-replay",)
K2M7_DE_WINTER_19_33_REPORTED_EVIDENCE = ("E-de-winter-1330-k2m7-optimality-report",)
K2M7_VACHHARAJANI_VERIFIED_EVIDENCE = ("E-vachharajani-1331-k2m7-family-replay",)
K2M7_VACHHARAJANI_REPORTED_EVIDENCE = ("E-vachharajani-1331-k2m7-family-report",)
T180_VERIFIED_EVIDENCE = (
    "E-t180-de-winter-1350-fast-replay",
    "E-t180-de-winter-1350-third-party-replay",
)
T180_REPORTED_EVIDENCE = ("E-wand125-closed-form-report",)

UNIVERSAL_VERIFIED_EVIDENCE: frozenset[tuple[str, ...]] = frozenset(
    {
        AREA_LOWER_EVIDENCE,
        KARAKUS_EVIDENCE,
        CHELOKOT_EVIDENCE,
        K2M3_VERIFIED_EVIDENCE,
        K2M6_DE_WINTER_VERIFIED_EVIDENCE,
        K2M6_KARAKUS_VERIFIED_EVIDENCE,
        K2M7_KARAKUS_VERIFIED_EVIDENCE,
        K2M7_DE_WINTER_15_18_VERIFIED_EVIDENCE,
        K2M7_DE_WINTER_19_33_VERIFIED_EVIDENCE,
        K2M7_VACHHARAJANI_VERIFIED_EVIDENCE,
        T180_VERIFIED_EVIDENCE,
    }
)
UNIVERSAL_REPORTED_EVIDENCE: frozenset[tuple[str, ...]] = frozenset(
    {
        AREA_LOWER_EVIDENCE,
        ("E-nagamochi-lower",),
        KARAKUS_EVIDENCE,
        CHELOKOT_EVIDENCE,
        K2M3_REPORTED_EVIDENCE,
        K2M4_REPORTED_EVIDENCE,
        K2M5_REPORTED_EVIDENCE,
        K2M6_DE_WINTER_REPORTED_EVIDENCE,
        K2M6_KARAKUS_REPORTED_EVIDENCE,
        K2M7_KARAKUS_REPORTED_EVIDENCE,
        K2M7_DE_WINTER_15_18_REPORTED_EVIDENCE,
        K2M7_DE_WINTER_19_33_REPORTED_EVIDENCE,
        K2M7_VACHHARAJANI_REPORTED_EVIDENCE,
        T180_REPORTED_EVIDENCE,
    }
)

_S_SYMBOL = sp.Symbol("s")


@dataclass(frozen=True, slots=True)
class ExactFamilySpec:
    """Universal exact-value family specification for `n = k^2 - deficit`."""

    deficit: int
    family_label: str
    theorem_id: str
    rungs: str
    verified: bool
    min_k: int
    source_key: str | None
    proved_by: tuple[str, ...]
    proved_year: int | None
    verified_evidence: tuple[str, ...]
    reported_evidence: tuple[str, ...]
    reported_theorem_id: str | None = None
    reported_rungs: str | None = None
    reported_source_key: str | None = None


EXACT_FAMILY_SPECS: dict[int, ExactFamilySpec] = {
    0: ExactFamilySpec(
        deficit=0,
        family_label="k^2",
        theorem_id="trivial-k2",
        rungs="V3/C3",
        verified=True,
        min_k=1,
        source_key=None,
        proved_by=(),
        proved_year=None,
        verified_evidence=AREA_LOWER_EVIDENCE,
        reported_evidence=AREA_LOWER_EVIDENCE,
    ),
    1: ExactFamilySpec(
        deficit=1,
        family_label="k^2-1",
        theorem_id="T-084",
        rungs="V3/C3",
        verified=True,
        min_k=3,
        source_key="[Karaku\u015f 2026]",
        proved_by=("Hakan Karaku\u015f",),
        proved_year=2026,
        verified_evidence=KARAKUS_EVIDENCE,
        reported_evidence=KARAKUS_EVIDENCE,
    ),
    2: ExactFamilySpec(
        deficit=2,
        family_label="k^2-2",
        theorem_id="T-086",
        rungs="V3/C3",
        verified=True,
        min_k=2,
        source_key="[chelokot Nagamochi counterexample 2026]",
        proved_by=("chelokot",),
        proved_year=2026,
        verified_evidence=CHELOKOT_EVIDENCE,
        reported_evidence=CHELOKOT_EVIDENCE,
    ),
    3: ExactFamilySpec(
        deficit=3,
        family_label="k^2-3",
        theorem_id="T-064",
        rungs="V3/C3",
        verified=True,
        min_k=6,
        source_key="[evand square-packing 2026-10-01]",
        proved_by=("Evan Daniel",),
        proved_year=2026,
        verified_evidence=K2M3_VERIFIED_EVIDENCE,
        reported_evidence=K2M3_REPORTED_EVIDENCE,
    ),
    4: ExactFamilySpec(
        deficit=4,
        family_label="k^2-4",
        theorem_id="T-427",
        rungs="V3/C3",
        verified=True,
        min_k=5,
        source_key="[Karaku\u015f s75 and k2m6 2026-12-16]",
        proved_by=("Evan Daniel",),
        proved_year=2026,
        verified_evidence=K2M6_KARAKUS_VERIFIED_EVIDENCE,
        reported_evidence=K2M4_REPORTED_EVIDENCE,
        reported_theorem_id="T-081",
        reported_rungs="V0/C1",
        reported_source_key="[evand square-packing 2026-10-03]",
    ),
    5: ExactFamilySpec(
        deficit=5,
        family_label="k^2-5",
        theorem_id="T-427",
        rungs="V3/C3",
        verified=True,
        min_k=7,
        source_key="[Karaku\u015f s75 and k2m6 2026-12-16]",
        proved_by=("Khalili", "Gharabaghi"),
        proved_year=2026,
        verified_evidence=K2M6_KARAKUS_VERIFIED_EVIDENCE,
        reported_evidence=K2M5_REPORTED_EVIDENCE,
        reported_theorem_id="T-298",
        reported_rungs="V0/C1",
        reported_source_key="[Khalili Gharabaghi k2m5 family 2026-11-13]",
    ),
    6: ExactFamilySpec(
        deficit=6,
        family_label="k^2-6",
        theorem_id="T-427",
        rungs="V3/C3",
        verified=True,
        min_k=11,
        source_key="[Karaku\u015f s75 and k2m6 2026-12-16]",
        proved_by=("Hakan Karaku\u015f",),
        proved_year=2026,
        verified_evidence=K2M6_KARAKUS_VERIFIED_EVIDENCE,
        reported_evidence=K2M6_KARAKUS_REPORTED_EVIDENCE,
    ),
    7: ExactFamilySpec(
        deficit=7,
        family_label="k^2-7",
        theorem_id="T-443",
        rungs="V3/C3",
        verified=True,
        min_k=11,
        source_key="[Vachharajani k2m7 family 2026-12-19]",
        proved_by=("Poojan Vachharajani",),
        proved_year=2026,
        verified_evidence=K2M7_VACHHARAJANI_VERIFIED_EVIDENCE,
        reported_evidence=K2M7_VACHHARAJANI_REPORTED_EVIDENCE,
    ),
}


def _strip_trailing_zeros(text: str) -> str:
    if "." not in text:
        return text
    return text.rstrip("0").rstrip(".")


def _floor_significant(value: Decimal, significant: int) -> str:
    """Floor `value` to `significant` significant digits, matching `generate_frontier_case`."""
    floor_ctx = Context(prec=significant, rounding=ROUND_FLOOR)
    return _strip_trailing_zeros(format(floor_ctx.plus(value), "f"))


def _floor_places(value: Decimal, places: int) -> str:
    """Floor `value` to `places` fixed decimal places."""
    with localcontext() as ctx:
        ctx.prec = WORK_DECIMAL_PREC
        quant = Decimal(1).scaleb(-places)
        return format(value.quantize(quant, rounding=ROUND_FLOOR), "f")


def _floor_rational_decimal(value: Decimal, places: int) -> str:
    """Floor `value` to `places` decimal places and return `<int>/<10^places>`."""
    with localcontext() as ctx:
        ctx.prec = WORK_DECIMAL_PREC
        scale = Decimal(10) ** places
        numerator = int((value * scale).to_integral_value(rounding=ROUND_FLOOR))
    return f"{numerator}/{10**places}"


def karakus_t083_decimal(n: int) -> Decimal | None:
    """Evaluate Karakus Corollary 6.2 (`T-083`) to 80 decimal digits for non-square n >= 8."""
    if n < 8 or audit.is_perfect_square(n):
        return None
    k_floor = math.isqrt(n)
    with localcontext() as ctx:
        ctx.prec = WORK_DECIMAL_PREC
        radicand = Decimal(n - k_floor) + Decimal("0.25")
        return Decimal("0.5") + radicand.sqrt()


def hosono_t180_high_prec(
    n: int, intervals: Sequence[audit.T180Interval] | None
) -> tuple[Decimal, int] | None:
    """Evaluate Hosono's T-180 closed form to 80 digits from exact rational intervals."""
    if intervals is None or n < 49 or audit.is_perfect_square(n):
        return None
    k_floor = math.isqrt(n)
    with localcontext() as ctx:
        ctx.prec = WORK_DECIMAL_PREC
        k_dec = Decimal(k_floor)
        n_dec = Decimal(n)
        best = k_dec
        best_idx = 0
        for iv in intervals:
            d0_dec = Decimal(iv.d0.numerator) / Decimal(iv.d0.denominator)
            d1_dec = Decimal(iv.d1.numerator) / Decimal(iv.d1.denominator)
            cap = k_dec + d1_dec
            if cap <= best:
                continue
            alpha_dec = Decimal(iv.alpha.numerator) / Decimal(iv.alpha.denominator)
            beta_dec = Decimal(iv.beta.numerator) / Decimal(iv.beta.denominator)
            disc = (
                Decimal(4) * (alpha_dec * alpha_dec + beta_dec)
                + n_dec
                - (Decimal(4) * alpha_dec * k_dec)
            )
            if disc < 0:
                continue
            root = Decimal(2) * alpha_dec + disc.sqrt()
            if root > k_dec + d0_dec:
                candidate = min(root, cap)
                if candidate > best:
                    best = candidate
                    best_idx = iv.index
        return best, best_idx


def exact_family_spec_for(n: int) -> ExactFamilySpec | None:
    """Return the `ExactFamilySpec` applicable to `n`, respecting `min_k` and range splits."""
    k = audit.ceil_sqrt(n)
    deficit = k * k - n
    spec = EXACT_FAMILY_SPECS.get(deficit)
    if spec is None or k < spec.min_k:
        return None
    result = spec
    if deficit in {4, 5}:
        if k < 11:
            # Below k = 11, individual case records (T-051..T-397) prove k^2 - 4 / k^2 - 5;
            # the universal family theorem is reported-only (T-081 / T-298).
            result = ExactFamilySpec(
                deficit=deficit,
                family_label=spec.family_label,
                theorem_id=spec.reported_theorem_id or spec.theorem_id,
                rungs=spec.reported_rungs or "V0/C1",
                verified=False,
                min_k=spec.min_k,
                source_key=spec.reported_source_key,
                proved_by=spec.proved_by,
                proved_year=spec.proved_year,
                verified_evidence=(),
                reported_evidence=spec.reported_evidence,
                reported_theorem_id=spec.reported_theorem_id,
                reported_rungs=spec.reported_rungs,
                reported_source_key=spec.reported_source_key,
            )
        elif k < 14:
            # 11 <= k <= 13: verified V3/C3 by monotonicity from de Winter's T-426.
            result = ExactFamilySpec(
                deficit=deficit,
                family_label=spec.family_label,
                theorem_id="T-426",
                rungs="V3/C3",
                verified=True,
                min_k=spec.min_k,
                source_key="[de Winter k2m6 and lower bounds 2026-12-16]",
                proved_by=spec.proved_by,
                proved_year=spec.proved_year,
                verified_evidence=K2M6_DE_WINTER_VERIFIED_EVIDENCE,
                reported_evidence=spec.reported_evidence,
                reported_theorem_id=spec.reported_theorem_id,
                reported_rungs=spec.reported_rungs,
                reported_source_key=spec.reported_source_key,
            )
    elif deficit == 6 and k < 14:
        result = ExactFamilySpec(
            deficit=6,
            family_label="k^2-6",
            theorem_id="T-426",
            rungs="V3/C3",
            verified=True,
            min_k=11,
            source_key="[de Winter k2m6 and lower bounds 2026-12-16]",
            proved_by=("Joost de Winter",),
            proved_year=2026,
            verified_evidence=K2M6_DE_WINTER_VERIFIED_EVIDENCE,
            reported_evidence=K2M6_DE_WINTER_REPORTED_EVIDENCE,
        )
    elif deficit == 7:
        if k <= 14:
            result = ExactFamilySpec(
                deficit=7,
                family_label="k^2-7",
                theorem_id="T-437",
                rungs="V3/C3",
                verified=True,
                min_k=11,
                source_key="[Karaku\u015f k2m7 11-14 2026-12-19]",
                proved_by=("Hakan Karaku\u015f",),
                proved_year=2026,
                verified_evidence=K2M7_KARAKUS_VERIFIED_EVIDENCE,
                reported_evidence=K2M7_KARAKUS_REPORTED_EVIDENCE,
            )
        elif k <= 18:
            result = ExactFamilySpec(
                deficit=7,
                family_label="k^2-7",
                theorem_id="T-439",
                rungs="V3/C3",
                verified=True,
                min_k=15,
                source_key="[de Winter k2m7 15-18 and lower bounds 2026-12-18]",
                proved_by=("Joost de Winter",),
                proved_year=2026,
                verified_evidence=K2M7_DE_WINTER_15_18_VERIFIED_EVIDENCE,
                reported_evidence=K2M7_DE_WINTER_15_18_REPORTED_EVIDENCE,
            )
        elif k <= 21:
            result = ExactFamilySpec(
                deficit=7,
                family_label="k^2-7",
                theorem_id="T-442",
                rungs="V3/C3",
                verified=True,
                min_k=19,
                source_key="[de Winter k2m7 19-33 and lower bounds 2026-12-19]",
                proved_by=("Joost de Winter",),
                proved_year=2026,
                verified_evidence=K2M7_DE_WINTER_19_33_VERIFIED_EVIDENCE,
                reported_evidence=K2M7_DE_WINTER_19_33_REPORTED_EVIDENCE,
            )
    return result


def _exact_family_note(spec: ExactFamilySpec, n: int, k: int) -> str | None:
    if spec.deficit == 4 and spec.verified:
        return (
            f"{spec.theorem_id} (V3/C3): monotonicity from s(k^2 - 6) = k proves s({n}) = {k} "
            f"at k = {k}; T-081 (Evan Daniel, V0/C1) holds earlier direct-report priority."
        )
    if spec.deficit == 5 and spec.verified:
        return (
            f"{spec.theorem_id} (V3/C3): monotonicity from s(k^2 - 6) = k proves s({n}) = {k} "
            f"at k = {k}; T-298 (Khalili & Gharabaghi, V0/C1) holds direct-report priority."
        )
    notes = {
        1: (
            f"T-084: Hakan Karaku\u015f's Corollary 1.2 (2026) proves s(k^2 - 1) = k for every "
            f"integer k >= 3, giving s({n}) = {k} at k = {k} without Nagamochi's Lemma 1."
        ),
        2: (
            f"T-086: chelokot's Lean theorem (2026), replayed here with its axiom receipt, "
            f"proves s(k^2 - 2) = k for every integer k >= 2, giving s({n}) = {k} at k = {k} "
            "independently of Nagamochi's Lemma 1 refuted by Karaku\u015f (T-085)."
        ),
        3: (
            f"T-064: Evan Daniel's Valid7 cover and Lean reduction prove s(k^2 - 3) = k for "
            f"every integer k >= 6, giving s({n}) = {k} at k = {k}; replayed in full here."
        ),
        4: (
            "T-081: Evan Daniel reports s(k^2 - 4) = k for every integer k >= 5 via ValidTilt9 "
            f"and a Lean reduction, giving s({n}) = {k} at k = {k}."
        ),
        5: (
            "T-298: Mohsen Khalili and Sara Gharabaghi report s(k^2 - 5) = k for every integer "
            f"k >= 7 via Valid11, Tight-Tile, and a Lean reduction, giving s({n}) = {k} at "
            f"k = {k}."
        ),
        6: (
            f"{spec.theorem_id} (V3/C3): proves s(k^2 - 6) = k, giving s({n}) = {k} at k = {k}."
        ),
        7: (
            f"{spec.theorem_id} (V3/C3): proves s(k^2 - 7) = k, giving s({n}) = {k} at k = {k}."
        ),
    }
    return notes.get(spec.deficit)


def assemble_lower_bound_entry(
    n: int,
    t180_intervals: Sequence[audit.T180Interval] | None,
) -> dict[str, Any]:
    """Assemble the complete `SquarePackingCase/v2`-compatible lower-bound record for `n`."""
    if n < 1:
        raise ValueError(f"n must be >= 1, got {n}")
    k = audit.ceil_sqrt(n)
    k_floor = math.isqrt(n)
    deficit = k * k - n
    spec = exact_family_spec_for(n)

    t083_dec = karakus_t083_decimal(n)
    t083_exact_form = (
        str(k)
        if (spec is not None and spec.deficit == 1)
        else (f"1/2 + sqrt({n} - floor(sqrt({n})) + 1/4)" if t083_dec is not None else None)
    )
    t083_dec_30 = (
        _floor_places(t083_dec, T180_RATIONAL_PLACES) if t083_dec is not None else None
    )

    t180_res = hosono_t180_high_prec(n, t180_intervals)
    t180_dec = t180_res[0] if t180_res is not None else None
    t180_iv = t180_res[1] if t180_res is not None else None
    t180_dec_30 = (
        _floor_places(t180_dec, T180_RATIONAL_PLACES) if t180_dec is not None else None
    )

    use_t180 = t180_dec is not None and (t083_dec is None or t180_dec > t083_dec)

    # 1. Verified lower bound lane and status
    if spec is not None and spec.verified:
        status = "proved"
        verified_lb: dict[str, Any] = {
            "value": str(k),
            "exact_form": str(k),
            "evidence": list(spec.verified_evidence),
        }
        verified_source: dict[str, Any] = {
            "theorem_id": spec.theorem_id,
            "rungs": spec.rungs,
            "source_key": spec.source_key,
            "evidence": list(spec.verified_evidence),
        }
    elif use_t180 and t180_dec is not None and t180_dec_30 is not None:
        status = "open"
        verified_lb = {
            "value": _floor_places(t180_dec, T180_DISPLAY_PLACES),
            "exact_form": _floor_rational_decimal(t180_dec, T180_RATIONAL_PLACES),
            "evidence": list(T180_VERIFIED_EVIDENCE),
        }
        verified_source = {
            "theorem_id": "T-180",
            "rungs": "V3/C3",
            "source_key": "[wand125 closed form 2026-10-14]",
            "evidence": list(T180_VERIFIED_EVIDENCE),
        }
    elif t083_dec is not None:
        status = "open"
        verified_lb = {
            "value": _floor_significant(t083_dec, VERIFIED_SIGNIFICANT),
            "exact_form": t083_exact_form,
            "evidence": list(KARAKUS_EVIDENCE),
        }
        verified_source = {
            "theorem_id": "T-083",
            "rungs": "V3/C3",
            "source_key": "[Karaku\u015f 2026]",
            "evidence": list(KARAKUS_EVIDENCE),
        }
    else:
        status = "open"
        with localcontext() as ctx:
            ctx.prec = WORK_DECIMAL_PREC
            area_dec = Decimal(n).sqrt()
        verified_lb = {
            "value": _floor_significant(area_dec, VERIFIED_SIGNIFICANT),
            "exact_form": f"sqrt({n})",
            "evidence": list(AREA_LOWER_EVIDENCE),
        }
        verified_source = {
            "theorem_id": "trivial-area",
            "rungs": "V3/C3",
            "source_key": None,
            "evidence": list(AREA_LOWER_EVIDENCE),
        }

    # 2. Reported lower bound lane and reported_status
    if spec is not None:
        reported_status = "proved"
        family = spec.family_label
        rep_tid = spec.reported_theorem_id or spec.theorem_id
        rep_rungs = spec.reported_rungs or spec.rungs
        rep_source_key = (
            spec.reported_source_key
            if spec.reported_source_key is not None
            else spec.source_key
        )
        if spec.deficit == 0:
            reported_lb: dict[str, Any] = {
                "value": f"{k}.0",
                "exact_form": None,
                "kind": "perfect-square",
                "proved_by": [],
                "proved_year": None,
                "source_key": None,
                "note": None,
                "scope": None,
                "evidence": list(spec.reported_evidence),
            }
        else:
            reported_lb = {
                "value": str(k),
                "exact_form": str(k),
                "kind": "counting",
                "proved_by": list(spec.proved_by),
                "proved_year": spec.proved_year,
                "source_key": rep_source_key,
                "note": _exact_family_note(spec, n, k),
                "scope": UNRESTRICTED_SCOPE,
                "evidence": list(spec.reported_evidence),
            }
        reported_source: dict[str, Any] = {
            "theorem_id": rep_tid,
            "rungs": rep_rungs,
            "source_key": rep_source_key,
            "evidence": list(spec.reported_evidence),
            "t180_interval": None,
        }
    else:
        reported_status = "open"
        family = "general"
        if use_t180 and t180_dec is not None and t180_dec_30 is not None:
            reported_lb = {
                "value": _floor_places(t180_dec, T180_DISPLAY_PLACES),
                "exact_form": _floor_rational_decimal(t180_dec, T180_RATIONAL_PLACES),
                "kind": "counting",
                "proved_by": ["Hosono"],
                "proved_year": 2026,
                "source_key": "[wand125 closed form 2026-10-14]",
                "note": (
                    "Hiroaki Hosono's closed form (wand125, 13 October 2026, T-180, promoted "
                    "to V3/C3 via Joost de Winter's T-456 fast C++17+GMP replay): "
                    "s(N) >= a(N) for every non-square N >= 49, from a measure of line "
                    f"segments on 34 intervals of the fractional part. At n = {n}, "
                    f"k = {k_floor} and interval {t180_iv} give a({n}) = {t180_dec_30}..., "
                    "here rounded down at 12 and 30 places."
                ),
                "scope": UNRESTRICTED_SCOPE,
                "evidence": list(T180_REPORTED_EVIDENCE),
            }
            reported_source = {
                "theorem_id": "T-180",
                "rungs": "V3/C3",
                "source_key": "[wand125 closed form 2026-10-14]",
                "evidence": list(T180_REPORTED_EVIDENCE),
                "t180_interval": t180_iv,
            }
        elif t083_dec is not None:
            reported_lb = {
                "value": _floor_significant(t083_dec, VERIFIED_SIGNIFICANT),
                "exact_form": t083_exact_form,
                "kind": "counting",
                "proved_by": ["Hakan Karaku\u015f"],
                "proved_year": 2026,
                "source_key": "[Karaku\u015f 2026]",
                "note": "General bound: s(N) >= 1/2 + sqrt(N - floor(sqrt(N)) + 1/4).",
                "scope": UNRESTRICTED_SCOPE,
                "evidence": list(KARAKUS_EVIDENCE),
            }
            reported_source = {
                "theorem_id": "T-083",
                "rungs": "V3/C3",
                "source_key": "[Karaku\u015f 2026]",
                "evidence": list(KARAKUS_EVIDENCE),
                "t180_interval": None,
            }
        else:
            reported_lb = {
                "value": verified_lb["value"],
                "exact_form": verified_lb["exact_form"],
                "kind": "area",
                "proved_by": [],
                "proved_year": None,
                "source_key": None,
                "note": "Trivial area bound s(n) >= sqrt(n).",
                "scope": UNRESTRICTED_SCOPE,
                "evidence": list(AREA_LOWER_EVIDENCE),
            }
            reported_source = {
                "theorem_id": "trivial-area",
                "rungs": "V3/C3",
                "source_key": None,
                "evidence": list(AREA_LOWER_EVIDENCE),
                "t180_interval": None,
            }

    return {
        "n": n,
        "k": k,
        "deficit": deficit,
        "family": family,
        "status": status,
        "reported_status": reported_status,
        "verified_lower_bound": verified_lb,
        "reported_lower_bound": reported_lb,
        "verified_lower_bound_source": verified_source,
        "reported_lower_bound_source": reported_source,
        "t083_exact_form": t083_exact_form,
        "t083_decimal_30": t083_dec_30,
        "t180_decimal_30": t180_dec_30,
        "t180_interval": t180_iv,
    }


def assemble_lower_bounds(
    *,
    n_min: int = DEFAULT_N_MIN,
    n_max: int = DEFAULT_N_MAX,
    t180_intervals: Sequence[audit.T180Interval] | None = None,
    intervals_path: Path = DEFAULT_T180_INTERVALS,
) -> dict[str, Any]:
    """Assemble universal lower bounds and exact-family statuses for `n_min..n_max`."""
    if n_min < 1 or n_max < n_min:
        raise ValueError(f"invalid range n_min={n_min}, n_max={n_max}")
    intervals = (
        t180_intervals
        if t180_intervals is not None
        else audit.load_t180_intervals(intervals_path)
    )
    if intervals is None:
        raise FileNotFoundError(f"T-180 exact intervals file not found: {intervals_path}")

    records = [assemble_lower_bound_entry(n, intervals) for n in range(n_min, n_max + 1)]

    by_family = Counter(r["family"] for r in records)
    by_status = Counter(r["status"] for r in records)
    by_reported_status = Counter(r["reported_status"] for r in records)
    by_verified_theorem = Counter(
        r["verified_lower_bound_source"]["theorem_id"] for r in records
    )
    by_reported_theorem = Counter(
        r["reported_lower_bound_source"]["theorem_id"] for r in records
    )
    t180_interval_hist = Counter(
        r["reported_lower_bound_source"]["t180_interval"]
        for r in records
        if r["reported_lower_bound_source"]["theorem_id"] == "T-180"
    )
    t180_beats_t083 = sum(
        1
        for r in records
        if r["t180_decimal_30"] is not None
        and r["t083_decimal_30"] is not None
        and Decimal(r["t180_decimal_30"]) > Decimal(r["t083_decimal_30"])
    )
    t180_reaches_k = sum(
        1
        for r in records
        if r["t180_decimal_30"] is not None and Decimal(r["t180_decimal_30"]) >= Decimal(r["k"])
    )

    return {
        "range": {"n_min": n_min, "n_max": n_max, "total": len(records)},
        "t180_interval_count": len(intervals),
        "summary": {
            "by_family": dict(sorted(by_family.items())),
            "by_status": dict(sorted(by_status.items())),
            "by_reported_status": dict(sorted(by_reported_status.items())),
            "by_verified_theorem": dict(sorted(by_verified_theorem.items())),
            "by_reported_theorem": dict(sorted(by_reported_theorem.items())),
            "t180_beats_t083": t180_beats_t083,
            "t180_reaches_k": t180_reaches_k,
            "t180_active_intervals_for_general": dict(sorted(t180_interval_hist.items())),
        },
        "records": records,
    }


def _load_frontmatter(path: Path) -> Mapping[str, Any]:
    parts = path.read_text(encoding="utf-8").split("---\n", 2)
    if len(parts) < 3:
        raise ValueError(f"{path}: missing YAML frontmatter")
    raw = yaml.load(parts[1], Loader=yaml.CSafeLoader)
    return raw["packing"]


def cross_check_frontier(
    *,
    packing_root: Path = ROOT,
    n_min: int = 49,
    n_max: int = CORPUS_HORIZON,
    t180_intervals: Sequence[audit.T180Interval] | None = None,
) -> dict[str, Any]:
    """Cross-check assembled universal lower bounds against live `frontier/n-*.md` records.

    For every count in `n_min..n_max` (default `49..324`):
    - Verifies that the live verified and reported lower bounds are never weaker than the
      assembled universal lower bounds.
    - Where the live record cites universal evidence, verifies exact agreement on display
      value, `exact_form`, `status`, and `reported_status`.
    - Tallies every stronger case-specific override (for example de Winter `#1060`/`#1134`,
      Hosono/Greff/He case certificates, or Green DS7 Theorem 9) by evidence tuple.
    """
    frontier_dir = packing_root / "frontier"
    intervals = (
        t180_intervals
        if t180_intervals is not None
        else audit.load_t180_intervals(
            packing_root
            / "resources"
            / "web"
            / "wand125-closed-form-2026-10-14"
            / "square-packing"
            / "problems"
            / "closed-form"
            / "intervals.json.gz"
        )
    )
    if intervals is None:
        raise FileNotFoundError("T-180 intervals not found under packing_root")

    checked = 0
    below_49_classical: list[int] = []
    exact_verified_matches: Counter[str] = Counter()
    exact_reported_matches: Counter[str] = Counter()
    verified_overrides: dict[str, list[int]] = {}
    reported_overrides: dict[str, list[int]] = {}
    disagreements: list[dict[str, Any]] = []
    tol = Decimal("1e-9")

    for n in range(n_min, n_max + 1):
        case_path = frontier_dir / f"n-{n:03d}.md"
        if not case_path.is_file():
            continue
        checked += 1
        if n < 49:
            below_49_classical.append(n)
            continue

        live = _load_frontmatter(case_path)
        assembled = assemble_lower_bound_entry(n, intervals)

        live_vlb = live["verified_lower_bound"]
        live_rlb = live["reported_lower_bound"]
        asm_vlb = assembled["verified_lower_bound"]
        asm_rlb = assembled["reported_lower_bound"]

        live_v_ev = tuple(str(e) for e in live_vlb["evidence"])
        live_r_ev = tuple(str(e) for e in live_rlb["evidence"])
        live_v_dec = Decimal(str(live_vlb["value"]))
        live_r_dec = Decimal(str(live_rlb["value"]))
        asm_v_dec = Decimal(str(asm_vlb["value"]))
        asm_r_dec = Decimal(str(asm_rlb["value"]))

        # Dominance invariant: live bounds must never be weaker than universal bounds.
        if live_v_dec + tol < asm_v_dec:
            disagreements.append(
                {
                    "n": n,
                    "lane": "verified_lower_bound",
                    "reason": "live_weaker_than_universal",
                    "live": str(live_vlb["value"]),
                    "assembled": str(asm_vlb["value"]),
                }
            )
        if live_r_dec + tol < asm_r_dec:
            disagreements.append(
                {
                    "n": n,
                    "lane": "reported_lower_bound",
                    "reason": "live_weaker_than_universal",
                    "live": str(live_rlb["value"]),
                    "assembled": str(asm_rlb["value"]),
                }
            )

        # Verified lane exact check vs override classification
        if live_v_ev in UNIVERSAL_VERIFIED_EVIDENCE:
            v_tid = str(assembled["verified_lower_bound_source"]["theorem_id"])
            if (
                str(live_vlb["value"]) != str(asm_vlb["value"])
                or live_vlb.get("exact_form") != asm_vlb.get("exact_form")
                or str(live["status"]) != str(assembled["status"])
            ):
                disagreements.append(
                    {
                        "n": n,
                        "lane": "verified_lower_bound",
                        "reason": "universal_value_or_status_mismatch",
                        "theorem": v_tid,
                        "live": {
                            "status": live["status"],
                            "value": live_vlb["value"],
                            "exact_form": live_vlb.get("exact_form"),
                        },
                        "assembled": {
                            "status": assembled["status"],
                            "value": asm_vlb["value"],
                            "exact_form": asm_vlb.get("exact_form"),
                        },
                    }
                )
            else:
                exact_verified_matches[v_tid] += 1
        else:
            key = ", ".join(live_v_ev)
            verified_overrides.setdefault(key, []).append(n)

        # Reported lane exact check vs override classification
        if live_r_ev in UNIVERSAL_REPORTED_EVIDENCE:
            r_tid = str(assembled["reported_lower_bound_source"]["theorem_id"])
            # Historical n <= 324 records keep exact_form=null on Nagamochi k^2-1/k^2-2.
            check_exact_form = live_r_ev != ("E-nagamochi-lower",)
            value_matches = str(live_rlb["value"]) == str(asm_rlb["value"])
            exact_matches = (not check_exact_form) or (
                live_rlb.get("exact_form") == asm_rlb.get("exact_form")
            )
            status_matches = str(live["reported_status"]) == str(assembled["reported_status"])
            if not (value_matches and exact_matches and status_matches):
                disagreements.append(
                    {
                        "n": n,
                        "lane": "reported_lower_bound",
                        "reason": "universal_value_or_status_mismatch",
                        "theorem": r_tid,
                        "live": {
                            "reported_status": live["reported_status"],
                            "value": live_rlb["value"],
                            "exact_form": live_rlb.get("exact_form"),
                        },
                        "assembled": {
                            "reported_status": assembled["reported_status"],
                            "value": asm_rlb["value"],
                            "exact_form": asm_rlb.get("exact_form"),
                        },
                    }
                )
            else:
                exact_reported_matches[r_tid] += 1
        else:
            key = ", ".join(live_r_ev)
            reported_overrides.setdefault(key, []).append(n)

    return {
        "range": {"n_min": n_min, "n_max": n_max},
        "checked_count": checked,
        "below_49_classical_count": len(below_49_classical),
        "exact_verified_matches_by_theorem": dict(sorted(exact_verified_matches.items())),
        "exact_reported_matches_by_theorem": dict(sorted(exact_reported_matches.items())),
        "verified_override_count": sum(len(v) for v in verified_overrides.values()),
        "verified_overrides_by_evidence": {
            k: {"count": len(v), "n_min": min(v), "n_max": max(v)}
            for k, v in sorted(
                verified_overrides.items(), key=lambda item: (-len(item[1]), item[0])
            )
        },
        "reported_override_count": sum(len(v) for v in reported_overrides.values()),
        "reported_overrides_by_evidence": {
            k: {"count": len(v), "n_min": min(v), "n_max": max(v)}
            for k, v in sorted(
                reported_overrides.items(), key=lambda item: (-len(item[1]), item[0])
            )
        },
        "disagreement_count": len(disagreements),
        "disagreements": disagreements,
        "all_ok": not disagreements,
    }


def check_upper_bound_contradictions(
    assembled_records: Sequence[Mapping[str, Any]],
    *,
    packing_root: Path = ROOT,
    evand_root: Path | None = None,
    tol: Decimal = Decimal("1e-12"),
) -> dict[str, Any]:
    """Verify zero `verified_lb > ub` and `reported_lb > ub` contradictions over all counts."""
    if not assembled_records:
        return {
            "checked_counts": 0,
            "sources_checked": [],
            "verified_contradictions": [],
            "reported_contradictions": [],
            "evand_claim_contradictions": [],
            "tightest_open_verified_gap": None,
            "tightest_open_reported_gap": None,
            "all_ok": True,
        }

    n_min = min(int(r["n"]) for r in assembled_records)
    n_max = max(int(r["n"]) for r in assembled_records)
    coverage_path = packing_root / "frontier" / "source-coverage.yaml"
    bh_current: dict[int, audit.BeyondHorizonRow] = {}
    if coverage_path.is_file():
        bh_current, _ = audit.load_beyond_horizon_claims(
            coverage_path, n_min=max(CORPUS_HORIZON + 1, n_min), n_max=n_max
        )
    offcentre_table = audit.build_friedman_offcentre_table(n_max)

    evand_cells: dict[int, Mapping[str, Any]] = {}
    sources_checked = ["trivial-grid", "goebel", "friedman-offcentre", "beyond-horizon-claims"]
    if evand_root is not None:
        frontier_path = evand_root / "site" / "www" / "data" / "frontier.json"
        if not frontier_path.is_file():
            raise FileNotFoundError(f"evand frontier.json not found at {frontier_path}")
        fdoc = json.loads(frontier_path.read_text(encoding="utf-8"))
        evand_cells = {int(cell["n"]): cell for cell in fdoc.get("cells", ())}
        sources_checked.extend(["evand-public", "evand-claim"])

    verified_contradictions: list[dict[str, Any]] = []
    reported_contradictions: list[dict[str, Any]] = []
    evand_claim_contradictions: list[dict[str, Any]] = []
    tightest_v_gap: tuple[Decimal, int, str] | None = None
    tightest_r_gap: tuple[Decimal, int, str] | None = None

    for row in assembled_records:
        n = int(row["n"])
        k = int(row["k"])
        vlb_dec = Decimal(str(row["verified_lower_bound"]["value"]))
        rlb_dec = Decimal(str(row["reported_lower_bound"]["value"]))

        upper_candidates: list[tuple[str, Decimal]] = [("trivial-grid", Decimal(k))]

        g_form = goebel.side(n)
        g_dec = audit.form_decimal(g_form)
        upper_candidates.append(("goebel", g_dec))

        off_form = offcentre_table[n] if n < len(offcentre_table) else None
        if off_form is not None:
            upper_candidates.append(("friedman-offcentre", audit.form_decimal(off_form)))

        bh_row = bh_current.get(n)
        if bh_row is not None:
            upper_candidates.append((f"bh:{bh_row.source_id}", bh_row.value))

        ev_cell = evand_cells.get(n)
        if ev_cell is not None:
            ev_s_raw = ev_cell.get("s")
            if ev_s_raw is not None:
                upper_candidates.append(("evand-public", Decimal(str(ev_s_raw))))
            claim = ev_cell.get("claim")
            if isinstance(claim, Mapping) and claim.get("s") is not None:
                claim_dec = Decimal(str(claim["s"]))
                if vlb_dec > claim_dec + tol or rlb_dec > claim_dec + tol:
                    evand_claim_contradictions.append(
                        {
                            "n": n,
                            "verified_lb": str(vlb_dec),
                            "reported_lb": str(rlb_dec),
                            "evand_claim_s": str(claim["s"]),
                        }
                    )

        best_src, best_ub = min(upper_candidates, key=lambda item: item[1])
        if vlb_dec > best_ub + tol:
            verified_contradictions.append(
                {
                    "n": n,
                    "verified_lb": str(vlb_dec),
                    "upper_bound": f"{best_ub:.12f}",
                    "upper_source": best_src,
                }
            )
        if rlb_dec > best_ub + tol:
            reported_contradictions.append(
                {
                    "n": n,
                    "reported_lb": str(rlb_dec),
                    "upper_bound": f"{best_ub:.12f}",
                    "upper_source": best_src,
                }
            )

        if row["status"] == "open":
            v_gap = best_ub - vlb_dec
            if tightest_v_gap is None or v_gap < tightest_v_gap[0]:
                tightest_v_gap = (v_gap, n, best_src)
        if row["reported_status"] == "open":
            r_gap = best_ub - rlb_dec
            if tightest_r_gap is None or r_gap < tightest_r_gap[0]:
                tightest_r_gap = (r_gap, n, best_src)

    return {
        "checked_counts": len(assembled_records),
        "sources_checked": sources_checked,
        "verified_contradiction_count": len(verified_contradictions),
        "reported_contradiction_count": len(reported_contradictions),
        "evand_claim_contradiction_count": len(evand_claim_contradictions),
        "verified_contradictions": verified_contradictions,
        "reported_contradictions": reported_contradictions,
        "evand_claim_contradictions": evand_claim_contradictions,
        "tightest_open_verified_gap": (
            {
                "n": tightest_v_gap[1],
                "gap": f"{tightest_v_gap[0]:.12f}",
                "upper_source": tightest_v_gap[2],
            }
            if tightest_v_gap is not None
            else None
        ),
        "tightest_open_reported_gap": (
            {
                "n": tightest_r_gap[1],
                "gap": f"{tightest_r_gap[0]:.12f}",
                "upper_source": tightest_r_gap[2],
            }
            if tightest_r_gap is not None
            else None
        ),
        "all_ok": not (
            verified_contradictions or reported_contradictions or evand_claim_contradictions
        ),
    }


def _parse_fraction_str(text: str) -> Fraction:
    return Fraction(str(text).strip())


def _find_cert_bracket(
    desc: tuple[int, ...], s_cert: Fraction
) -> tuple[Fraction, Fraction, bool]:
    """Find a tight symmetric rational bracket around `s_cert` isolating one root of `desc`."""
    for exp in (12, 10, 8, 6):
        delta = Fraction(1, 10**exp)
        lo, hi = s_cert - delta, s_cert + delta
        if esr.isolates(desc, lo, hi):
            return lo, hi, True
    delta = Fraction(1, 10**6)
    return s_cert - delta, s_cert + delta, False


def verify_minimal_polynomial_candidate(
    *,
    n: int,
    poly_ascending: Sequence[int],
    s_interval: tuple[Fraction, Fraction],
    s_cert: Fraction,
    reported_ub_str: str,
    root_digits: int = ROOT_DIGITS,
) -> dict[str, Any]:
    """Independently check irreducibility, root isolation, 100-digit root, and `s_cert >= s*`.

    Uses:
    - SymPy over ZZ (`Poly(..., domain=ZZ).is_irreducible`) + primitive/leading-positive check.
    - Exact integer Descartes/Vincent-Collins-Akritas isolation (`exact_side_register.isolates`)
      on both the source interval and an independent bracket around `s_cert`.
    - Exact rational bisection (`exact_sides.enclosure`) to `root_digits + 10` decimal places.
    - Dynamic-precision `mpmath` Newton refinement (`work_dps >= 200`, scaled above polynomial
      term magnitude `height + deg * log10(|s|+1)`) to evaluate `|P(s*)|` and exact signed
      residual `s_cert - s*` at 100-digit precision.
    """
    asc = [int(c) for c in poly_ascending]
    while len(asc) > 1 and asc[-1] == 0:
        asc.pop()
    desc = tuple(reversed(asc))
    degree = len(desc) - 1
    if degree < 2:
        raise ValueError(f"n={n}: expected algebraic polynomial of degree >= 2, got {degree}")

    content = math.gcd(*desc)
    is_primitive = content == 1
    leading_positive = desc[0] > 0
    canonical_desc = esr.primitive(desc)
    poly_zz = sp.Poly(list(canonical_desc), _S_SYMBOL, domain=sp.ZZ)
    is_irreducible = bool(poly_zz.is_irreducible)
    height_digits = max(len(str(abs(c))) for c in canonical_desc)

    lo_src, hi_src = s_interval
    source_interval_isolates = esr.isolates(canonical_desc, lo_src, hi_src)
    cert_lo, cert_hi, cert_bracket_isolates = _find_cert_bracket(canonical_desc, s_cert)

    # Confirm both intervals isolate the SAME unique real root when both succeed.
    same_root = False
    if source_interval_isolates and cert_bracket_isolates:
        overlap_lo = max(lo_src, cert_lo)
        overlap_hi = min(hi_src, cert_hi)
        same_root = overlap_lo < overlap_hi and esr.isolates(
            canonical_desc, overlap_lo, overlap_hi
        )

    # Exact rational bisection & order check when source interval uniquely isolates a root.
    s_mag_digits = max(1, len(str(int(s_cert) + 1)))
    work_dps = max(200, height_digits + degree * (s_mag_digits + 1) + root_digits + 60)

    root_in_enclosure = False
    root_cut_low: str | None = None
    root_cut_high: str | None = None
    root_100_preview: str | None = None
    poly_residual_sci: str | None = None
    signed_gap_sci: str | None = None
    rel_gap_sci: str | None = None
    exact_order: int | None = None
    reported_ub_ge_root = False
    canonical_form: str | None = None

    if source_interval_isolates:
        alg = exact_sides.Algebraic(canonical_desc, lo_src, hi_src)
        encl_width = Fraction(1, 10 ** (root_digits + 10))
        encl_lo, encl_hi = exact_sides.enclosure(alg, encl_width)

        # Handle a rational root safely if a reducible polynomial vanishes at s_cert.
        if esr.sign(canonical_desc, s_cert) == 0 and lo_src < s_cert < hi_src:
            exact_order = 0
        else:
            exact_order = exact_sides.compare(s_cert, alg)

        with mp.workdps(work_dps):
            coeffs_mp = [mp.mpf(c) for c in canonical_desc]
            deriv_mp = [mp.mpf(c * (degree - i)) for i, c in enumerate(canonical_desc[:-1])]
            lo_mp = mp.mpf(encl_lo.numerator) / mp.mpf(encl_lo.denominator)
            hi_mp = mp.mpf(encl_hi.numerator) / mp.mpf(encl_hi.denominator)
            root_mp = (lo_mp + hi_mp) / 2
            for _ in range(12):
                fx = mp.polyval(coeffs_mp, root_mp)
                dfx = mp.polyval(deriv_mp, root_mp)
                if dfx == 0:
                    break
                step = fx / dfx
                root_mp -= step
                if abs(step) < mp.mpf(10) ** (-(work_dps - 20)):
                    break

            residual_abs = abs(mp.polyval(coeffs_mp, root_mp))
            root_in_enclosure = lo_mp <= root_mp <= hi_mp
            s_cert_mp = mp.mpf(s_cert.numerator) / mp.mpf(s_cert.denominator)
            signed_gap_mp = s_cert_mp - root_mp
            rel_gap_mp = signed_gap_mp / root_mp

            root_100 = str(mp.nstr(root_mp, root_digits + s_mag_digits + 2))
            root_cut_low = esr.cut(encl_lo, root_digits, up=False)
            root_cut_high = esr.cut(encl_hi, root_digits, up=True)
            root_100_preview = root_100[:48]
            signed_gap_sci = str(mp.nstr(signed_gap_mp, 12))
            rel_gap_sci = str(mp.nstr(rel_gap_mp, 8))
            poly_residual_sci = str(mp.nstr(residual_abs, 4))

        reported_ub_frac = Fraction(Decimal(reported_ub_str))
        if esr.sign(canonical_desc, reported_ub_frac) == 0 and (
            lo_src < reported_ub_frac < hi_src
        ):
            reported_ub_ge_root = True
        else:
            reported_ub_ge_root = exact_sides.compare(reported_ub_frac, alg) >= 0

        if is_irreducible:
            canonical_form = esr.form(alg)

    poly_text = exact_sides.polynomial_text(canonical_desc)
    soundness_ok = (
        is_primitive
        and leading_positive
        and is_irreducible
        and source_interval_isolates
        and cert_bracket_isolates
        and same_root
        and root_in_enclosure
        and exact_order is not None
        and exact_order > 0
    )

    return {
        "n": n,
        "degree": degree,
        "height_digits": height_digits,
        "leading_coeff": canonical_desc[0],
        "constant_term": canonical_desc[-1],
        "is_primitive": is_primitive,
        "leading_positive": leading_positive,
        "is_irreducible_over_Z": is_irreducible,
        "source_interval_isolates": source_interval_isolates,
        "cert_bracket_isolates": cert_bracket_isolates,
        "same_isolated_root": same_root,
        "root_in_exact_enclosure": root_in_enclosure,
        "work_dps": work_dps,
        "root_digits": root_digits,
        "root_100_low": root_cut_low,
        "root_100_high": root_cut_high,
        "root_100_preview": root_100_preview,
        "poly_residual_abs": poly_residual_sci,
        "s_cert_rational": f"{s_cert.numerator}/{s_cert.denominator}",
        "reported_ub_display": reported_ub_str,
        "exact_order_s_cert_vs_root": exact_order,
        "s_cert_ge_root": exact_order is not None and exact_order >= 0,
        "s_cert_gt_root": exact_order is not None and exact_order > 0,
        "reported_ub_ge_root": reported_ub_ge_root,
        "signed_gap_s_cert_minus_root": signed_gap_sci,
        "relative_gap": rel_gap_sci,
        "soundness_ok": soundness_ok,
        "minimal_polynomial_text": poly_text,
        "canonical_exact_form": canonical_form,
    }


def audit_evand_exact_forms(
    evand_root: Path,
    packing_root: Path = ROOT,
    *,
    counts: Sequence[int] = DEFAULT_PARITY_COUNTS,
    root_digits: int = ROOT_DIGITS,
) -> dict[str, Any]:
    """Audit `evand/square-packing` exact-form candidates against repo frontier & register."""
    ef_path = evand_root / "search" / "exact" / "exact_forms.json"
    cur_path = evand_root / "search" / "exact" / "cur" / "results.json"
    if not ef_path.is_file() and not cur_path.is_file():
        raise FileNotFoundError(
            f"neither {ef_path} nor {cur_path} exists under evand_root={evand_root}"
        )

    ef_by_n: dict[int, Mapping[str, Any]] = (
        {int(r["n"]): r for r in json.loads(ef_path.read_text(encoding="utf-8"))}
        if ef_path.is_file()
        else {}
    )
    cur_by_n: dict[int, Mapping[str, Any]] = (
        {int(r["n"]): r for r in json.loads(cur_path.read_text(encoding="utf-8"))}
        if cur_path.is_file()
        else {}
    )

    reg_path = packing_root / "frontier" / "exact-side-register.json"
    reg_by_n: dict[int, list[Mapping[str, Any]]] = {}
    if reg_path.is_file():
        for entry in json.loads(reg_path.read_text(encoding="utf-8")).get("entries", ()):
            reg_by_n.setdefault(int(entry["n"]), []).append(entry)

    results_path = packing_root / "frontier" / "results.yaml"
    exact_form_results_by_n: dict[int, list[dict[str, str]]] = {}
    if results_path.is_file():
        res_doc = yaml.load(results_path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)
        for item in res_doc.get("results", ()):
            scope = item.get("scope") or {}
            n_vals = scope.get("n_values")
            if not isinstance(n_vals, list):
                continue
            tid = str(item["id"])
            if tid in {"T-120", "T-121", "T-122", "T-123", "T-193"}:
                rungs = f"{item.get('verification')}/{item.get('confirmation')}"
                for nv in n_vals:
                    exact_form_results_by_n.setdefault(int(nv), []).append(
                        {"id": tid, "rungs": rungs, "headline": str(item.get("headline", ""))}
                    )

    rep_cat_path = (
        packing_root
        / "resources"
        / "web"
        / "evand-exact-and-local-reports-2026-10-07"
        / "reported-catalogue.json"
    )
    rep_cat_claims: Mapping[str, Mapping[str, Any]] = (
        json.loads(rep_cat_path.read_text(encoding="utf-8")).get("new_form_claims", {})
        if rep_cat_path.is_file()
        else {}
    )

    frontier_dir = packing_root / "frontier"
    audited_entries: list[dict[str, Any]] = []

    for n in counts:
        case_path = frontier_dir / f"n-{n:03d}.md"
        if not case_path.is_file():
            raise FileNotFoundError(f"frontier case record missing for n={n}: {case_path}")
        live = _load_frontmatter(case_path)
        vub = live["verified_upper_bound"]
        rub = live["reported_upper_bound"]
        s_cert = _parse_fraction_str(str(vub["exact_form"]))
        reported_ub_str = str(rub["value"])

        # Prefer cur/results.json when it matches the house within 1e-6; else exact_forms.
        cur_row = cur_by_n.get(n)
        ef_row = ef_by_n.get(n)
        chosen_source = ""
        chosen_row: Mapping[str, Any] | None = None
        if cur_row is not None and cur_row.get("S_poly_ascending"):
            cur_s = Decimal(str(cur_row["S"]))
            if abs(cur_s - Decimal(reported_ub_str)) <= Decimal("1e-6"):
                chosen_source = "search/exact/cur/results.json"
                chosen_row = cur_row
        if chosen_row is None and ef_row is not None and ef_row.get("S_poly_ascending"):
            chosen_source = "search/exact/exact_forms.json"
            chosen_row = ef_row
        if chosen_row is None:
            raise ValueError(f"n={n}: no polynomial entry found in evand checkout {evand_root}")

        iv_raw = chosen_row["S_interval"]
        s_interval = (_parse_fraction_str(iv_raw[0]), _parse_fraction_str(iv_raw[1]))
        check = verify_minimal_polynomial_candidate(
            n=n,
            poly_ascending=chosen_row["S_poly_ascending"],
            s_interval=s_interval,
            s_cert=s_cert,
            reported_ub_str=reported_ub_str,
            root_digits=root_digits,
        )

        # Register & evidential tier annotations
        reg_entries = reg_by_n.get(n, [])
        reg_match = next(
            (e for e in reg_entries if e.get("polynomial") == check["minimal_polynomial_text"]),
            None,
        )
        in_register = reg_match is not None
        reg_subject = str(reg_match["subject"]) if reg_match is not None else None
        reg_results = (
            [str(r["id"]) for r in reg_match["stated_by"]["results"]]
            if reg_match is not None
            else []
        )
        reg_rungs = (
            [str(r["rungs"]) for r in reg_match["stated_by"]["results"]]
            if reg_match is not None
            else []
        )
        reg_staged = reg_match.get("staged") if reg_match is not None else None

        cat_entry = rep_cat_claims.get(str(n))
        cat_poly_matches: bool | None = None
        if cat_entry is not None:
            cat_poly_matches = [int(c) for c in cat_entry["polynomial_ascending"]] == [
                int(c) for c in chosen_row["S_poly_ascending"]
            ]

        data_rel = str(chosen_row.get("data") or "")
        data_path = evand_root / "search" / "exact" / data_rel if data_rel else None
        data_present = bool(data_path is not None and data_path.is_file())

        if in_register and reg_subject in {"house", "staged-house"}:
            evidential_tier = "verified-staged"
            promotion_note = (
                f"Already verified at V3/C3 ({', '.join(reg_results)}) and recorded as "
                f"{reg_subject} in exact-side-register.json; case-record adoption staged under "
                f"{reg_staged['bead'] if isinstance(reg_staged, Mapping) else 'adopt_houses'}."
            )
        else:
            evidential_tier = "reported"
            promotion_note = (
                "Polynomial irreducibility, root isolation, and s_cert > s* are checked here, "
                "but exact algebraic packing feasibility over K = Q[t]/(f(t)) is NOT replayed "
                "here; remains reported (V0/C0) until upstream minpoly.json.gz witness is "
                "acquired, replayed on maintained algebraic feasibility checkers, and Stage-4 "
                "reviewed."
            )

        audited_entries.append(
            {
                **check,
                "evand_source_file": chosen_source,
                "evand_data_file": data_rel or None,
                "evand_data_present": data_present,
                "evand_exact_forms_status": (
                    str(ef_row.get("status")) if ef_row is not None else None
                ),
                "evand_verify_exact_flag": chosen_row.get("verify_exact"),
                "evand_lean_packs_flag": chosen_row.get("lean_packs"),
                "repo_current_algebraic_degree": rub.get("algebraic_degree"),
                "repo_current_exact_form": rub.get("exact_form"),
                "repo_current_minimal_polynomial": rub.get("minimal_polynomial"),
                "repo_upper_source_key": rub.get("source_key"),
                "in_exact_side_register": in_register,
                "register_subject": reg_subject,
                "register_results": reg_results,
                "register_rungs": reg_rungs,
                "register_staged": reg_staged,
                "registered_exact_form_results": exact_form_results_by_n.get(n, []),
                "reported_catalogue_poly_matches": cat_poly_matches,
                "evidential_tier": evidential_tier,
                "promotion_note": promotion_note,
            }
        )

    all_sound = all(e["soundness_ok"] for e in audited_entries)
    return {
        "evand_root": str(evand_root),
        "counts": list(counts),
        "root_digits": root_digits,
        "summary": {
            "total": len(audited_entries),
            "all_primitive": all(e["is_primitive"] for e in audited_entries),
            "all_leading_positive": all(e["leading_positive"] for e in audited_entries),
            "all_irreducible": all(e["is_irreducible_over_Z"] for e in audited_entries),
            "all_isolated": all(
                e["source_interval_isolates"] and e["cert_bracket_isolates"]
                for e in audited_entries
            ),
            "all_sound_s_cert_gt_root": all_sound,
            "verified_staged_in_register_count": sum(
                1 for e in audited_entries if e["evidential_tier"] == "verified-staged"
            ),
            "reported_only_count": sum(
                1 for e in audited_entries if e["evidential_tier"] == "reported"
            ),
            "all_ok": all_sound,
        },
        "entries": audited_entries,
    }


def run_assembly(
    *,
    packing_root: Path = ROOT,
    evand_root: Path | None = None,
    n_min: int = DEFAULT_N_MIN,
    n_max: int = DEFAULT_N_MAX,
    t180_intervals_path: Path | None = None,
    parity_counts: Sequence[int] = DEFAULT_PARITY_COUNTS,
) -> dict[str, Any]:
    """Run lower-bound assembly, frontier cross-check, contradiction check, and parity audit."""
    intervals_path = (
        t180_intervals_path
        if t180_intervals_path is not None
        else packing_root
        / "resources"
        / "web"
        / "wand125-closed-form-2026-10-14"
        / "square-packing"
        / "problems"
        / "closed-form"
        / "intervals.json.gz"
    )
    intervals = audit.load_t180_intervals(intervals_path)
    if intervals is None:
        raise FileNotFoundError(f"T-180 intervals not found: {intervals_path}")

    assembled = assemble_lower_bounds(
        n_min=n_min, n_max=n_max, t180_intervals=intervals, intervals_path=intervals_path
    )
    frontier_xcheck = cross_check_frontier(
        packing_root=packing_root, n_min=49, n_max=CORPUS_HORIZON, t180_intervals=intervals
    )
    contradictions = check_upper_bound_contradictions(
        assembled["records"], packing_root=packing_root, evand_root=evand_root
    )
    exact_parity = (
        audit_evand_exact_forms(evand_root, packing_root=packing_root, counts=parity_counts)
        if evand_root is not None
        else None
    )

    all_ok = (
        bool(frontier_xcheck["all_ok"])
        and bool(contradictions["all_ok"])
        and (exact_parity is None or bool(exact_parity["summary"]["all_ok"]))
    )
    return {
        "all_ok": all_ok,
        "assembled": assembled,
        "frontier_cross_check": frontier_xcheck,
        "upper_bound_contradictions": contradictions,
        "evand_exact_form_parity": exact_parity,
    }


def format_summary(report: Mapping[str, Any]) -> str:
    """Format a concise human-readable summary of all lower-bound and exact-form checks."""
    asm = report["assembled"]
    rng = asm["range"]
    sm = asm["summary"]
    xc = report["frontier_cross_check"]
    ub = report["upper_bound_contradictions"]
    lines = [
        (
            f"Lower-bound & exact-family assembly: n = {rng['n_min']}..{rng['n_max']} "
            f"({rng['total']} counts, {asm['t180_interval_count']} T-180 exact intervals)"
        ),
        f"  Families: {sm['by_family']}",
        f"  Status: {sm['by_status']} | Reported status: {sm['by_reported_status']}",
        f"  Verified theorems: {sm['by_verified_theorem']}",
        f"  Reported theorems: {sm['by_reported_theorem']}",
        (
            f"  T-180 vs T-083: T-180 beats T-083 on {sm['t180_beats_t083']} counts, "
            f"reaches k on {sm['t180_reaches_k']} counts"
        ),
        (
            f"  Frontier cross-check (n={xc['range']['n_min']}..{xc['range']['n_max']}): "
            f"checked={xc['checked_count']}, disagreements={xc['disagreement_count']}, "
            f"exact_verified={xc['exact_verified_matches_by_theorem']}, "
            f"exact_reported={xc['exact_reported_matches_by_theorem']}, "
            f"overrides=(verified:{xc['verified_override_count']}, "
            f"reported:{xc['reported_override_count']})"
        ),
        (
            f"  Upper-bound contradiction check ({ub['checked_counts']} counts, "
            f"sources={', '.join(ub['sources_checked'])}): "
            f"verified_lb>ub={ub['verified_contradiction_count']}, "
            f"reported_lb>ub={ub['reported_contradiction_count']}, "
            f"evand_claim={ub['evand_claim_contradiction_count']}"
        ),
    ]
    if ub["tightest_open_verified_gap"] is not None:
        tv = ub["tightest_open_verified_gap"]
        tr = ub["tightest_open_reported_gap"]
        lines.append(
            f"  Tightest open gaps: verified n={tv['n']} ({tv['gap']}, {tv['upper_source']}); "
            f"reported n={tr['n']} ({tr['gap']}, {tr['upper_source']})"
        )

    parity = report.get("evand_exact_form_parity")
    if isinstance(parity, Mapping):
        ps = parity["summary"]
        lines.extend(
            [
                "",
                (
                    f"Exact-form parity audit ({ps['total']} counts, {parity['root_digits']}-"
                    f"digit root check): irred={ps['all_irreducible']}, "
                    f"isolated={ps['all_isolated']}, "
                    f"sound(s_cert>s*)={ps['all_sound_s_cert_gt_root']}, "
                    f"verified-staged={ps['verified_staged_in_register_count']}, "
                    f"reported-only={ps['reported_only_count']}"
                ),
                (
                    "  n   | deg | ht | prim/lc+/irred/iso | |P(s*)|    | s_cert - s*        "
                    "| rel_gap  | tier            | register / results"
                ),
                (
                    "  ----+-----+----+--------------------+------------+--------------------"
                    "+----------+-----------------+-----------------------"
                ),
            ]
        )
        for e in parity["entries"]:
            both_iso = e["source_interval_isolates"] and e["cert_bracket_isolates"]
            flags = (
                f"{'Y' if e['is_primitive'] else 'N'}/"
                f"{'Y' if e['leading_positive'] else 'N'}/"
                f"{'Y' if e['is_irreducible_over_Z'] else 'N'}/"
                f"{'Y' if both_iso else 'N'}"
            )
            reg_info = (
                f"{e['register_subject']} ({','.join(e['register_results'])})"
                if e["in_exact_side_register"]
                else (
                    "not in register ("
                    + ",".join(r["id"] for r in e["registered_exact_form_results"])
                    + ")"
                )
            )
            lines.append(
                f"  {e['n']:3d} | {e['degree']:3d} | {e['height_digits']:2d} | "
                f"{flags:18s} | {e['poly_residual_abs']:10s} | "
                f"{e['signed_gap_s_cert_minus_root']:18s} | {e['relative_gap']:8s} | "
                f"{e['evidential_tier']:15s} | {reg_info}"
            )
    return "\n".join(lines)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Assemble universal lower bounds for n = 325..1024 and audit evand exact forms."
        )
    )
    parser.add_argument(
        "--packing-root",
        type=Path,
        default=ROOT,
        help="Path to packing/ root directory (default: repo packing/).",
    )
    parser.add_argument(
        "--evand-root",
        type=Path,
        default=None,
        help="Optional path to local evand/square-packing checkout.",
    )
    parser.add_argument(
        "--n-min",
        type=int,
        default=DEFAULT_N_MIN,
        help=f"Minimum n to assemble (default: {DEFAULT_N_MIN}).",
    )
    parser.add_argument(
        "--n-max",
        type=int,
        default=DEFAULT_N_MAX,
        help=f"Maximum n to assemble (default: {DEFAULT_N_MAX}).",
    )
    parser.add_argument(
        "--json-out",
        type=Path,
        default=None,
        help="Optional path to write full JSON output atomically.",
    )
    parser.add_argument(
        "--summary",
        action="store_true",
        help="Print human-readable summary table to stdout.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point for `devtools.assemble_n1024_lower_bounds`."""
    args = _build_parser().parse_args(argv)
    evand_root: Path | None = args.evand_root
    if evand_root is not None and not evand_root.is_absolute():
        cwd_candidate = Path.cwd() / evand_root
        evand_root = cwd_candidate if cwd_candidate.exists() else REPO / evand_root

    report = run_assembly(
        packing_root=args.packing_root,
        evand_root=evand_root,
        n_min=args.n_min,
        n_max=args.n_max,
    )
    if args.json_out is not None:
        with atomic_output_file(args.json_out, make_parents=True) as tmp_path:
            Path(tmp_path).write_text(
                json.dumps(report, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
    if args.summary or args.json_out is None:
        print(format_summary(report))
    return 0 if report["all_ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
