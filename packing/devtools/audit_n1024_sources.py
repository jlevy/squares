"""Systematically audit square-packing sources across n = 1..1024.

Reconciles in-repo frontier case records (`packing/frontier/n-*.md`, n = 1..324),
beyond-horizon claims (`packing/frontier/source-coverage.yaml`, n = 325..1024),
classical exact constructions (trivial grid, Göbel families via
`devtools.goebel_construction`, and Friedman's off-centre family via
`cases.gobel_offcentre.packing`), universal lower bounds and exact families
(`k^2`, Karakuş `T-084`, chelokot `T-086`, Evan Daniel `T-064` and `T-081`,
Khalili & Gharabaghi `T-298`, Karakuş Corollary 6.2 `T-083`, and Hosono `T-180`),
and an optional local checkout of `evand/square-packing` (`--evand-root`).

Run from `packing/` with the project interpreter::

    packing/.venv/bin/python3 -m devtools.audit_n1024_sources
    packing/.venv/bin/python3 -m devtools.audit_n1024_sources \\
        --evand-root ../attic/evand-square-packing \\
        --json-out /tmp/n1024-audit.json \\
        --md-out /tmp/n1024-audit.md
"""

from __future__ import annotations

import argparse
import array
import gzip
import json
import math
import statistics
import sys
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from decimal import ROUND_FLOOR, Decimal, InvalidOperation, localcontext
from fractions import Fraction
from pathlib import Path
from typing import Any

import yaml
from strif import atomic_output_file

from devtools import goebel_construction as goebel

ROOT = Path(__file__).resolve().parent.parent
REPO = ROOT.parent
DEFAULT_FRONTIER_DIR = ROOT / "frontier"
DEFAULT_COVERAGE_PATH = DEFAULT_FRONTIER_DIR / "source-coverage.yaml"
DEFAULT_T180_INTERVALS = (
    ROOT
    / "resources"
    / "web"
    / "wand125-closed-form-2026-10-14"
    / "square-packing"
    / "problems"
    / "closed-form"
    / "intervals.json.gz"
)

CORPUS_HORIZON = 324
DEFAULT_N_MAX = 1024
DEFAULT_TIE_TOL = Decimal("1e-8")
NONTRIVIAL_MONOTONICITY_TOL = Decimal("1e-9")
TOLERANCE_SWEEP = (
    Decimal(0),
    Decimal("1e-12"),
    Decimal("1e-10"),
    Decimal("1e-9"),
    Decimal("1e-8"),
    Decimal("1e-7"),
)
CURRENT_BH_DISPOSITIONS = frozenset({"tracked-outside-case-corpus", "deferred-conflict"})
_SQRT2_DEC_PREC = 60


@dataclass(frozen=True, slots=True)
class T180Interval:
    """One certified interval of Hosono's T-180 closed form: alpha*delta + beta on [d0, d1]."""

    index: int
    d0: Fraction
    d1: Fraction
    alpha: Fraction
    beta: Fraction
    d0_dec: Decimal | None = None
    d1_dec: Decimal | None = None
    two_alpha_dec: Decimal | None = None
    four_alpha_dec: Decimal | None = None
    four_a2_plus_4b_dec: Decimal | None = None


@dataclass(frozen=True, slots=True)
class ExactFamilyMatch:
    """Universal exact-value family matching a count n = k^2 - c."""

    deficit: int
    theorem_id: str
    family_name: str
    status: str
    min_k: int
    side: int


@dataclass(frozen=True, slots=True)
class CaseRecordSummary:
    """Compact parsed view of one `packing/frontier/n-*.md` frontmatter."""

    n: int
    status: str | None
    reported_status: str | None
    reported_ub: Decimal
    reported_ub_str: str
    reported_ub_exact_form: str | None
    reported_ub_algebraic_degree: int | None
    reported_ub_minimal_polynomial: Any
    reported_ub_method: str | None
    reported_ub_source_key: str | None
    verified_ub: Decimal | None
    reported_lb: Decimal | None
    reported_lb_kind: str | None
    reported_lb_source_key: str | None
    verified_lb: Decimal | None


@dataclass(frozen=True, slots=True)
class BeyondHorizonRow:
    """One current row from `source-coverage.yaml` `beyond_horizon_claims`."""

    n: int
    source_id: str
    claim: str
    value: Decimal
    value_str: str
    assurance: str
    disposition: str
    bead: str | None


def _load_yaml(path: Path) -> Any:
    """Load YAML with the C SafeLoader for fast startup."""
    return yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)


def _parse_decimal(value: object) -> Decimal | None:
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    try:
        return Decimal(text)
    except InvalidOperation:
        return None


def _frac_to_dec(value: Fraction) -> Decimal:
    return Decimal(value.numerator) / Decimal(value.denominator)


def form_decimal(form: goebel.Form) -> Decimal:
    """Evaluate p + q*sqrt(2) to 50+ decimal digits."""
    with localcontext() as ctx:
        ctx.prec = _SQRT2_DEC_PREC
        root2 = Decimal(2).sqrt()
        return _frac_to_dec(form.p) + _frac_to_dec(form.q) * root2


def ceil_sqrt(n: int) -> int:
    """Return ceil(sqrt(n)) for n >= 1."""
    if n < 1:
        raise ValueError(f"n must be >= 1, got {n}")
    return math.isqrt(n - 1) + 1


def is_perfect_square(n: int) -> bool:
    """Return whether n >= 1 is a perfect square."""
    r = math.isqrt(n)
    return r * r == n


_EXACT_FAMILIES: dict[int, tuple[str, str, str, int]] = {
    0: ("trivial-k2", "trivial k^2", "verified", 1),
    1: ("T-084", "Karakuş k^2 - 1", "verified", 3),
    2: ("T-086", "chelokot k^2 - 2", "verified", 2),
    3: ("T-064", "Evan Daniel k^2 - 3", "verified", 6),
    4: ("T-081", "Evan Daniel k^2 - 4", "reported", 5),
    5: ("T-298", "Khalili & Gharabaghi k^2 - 5", "reported", 7),
}


def exact_family_for(n: int) -> ExactFamilyMatch | None:
    """Return the universal exact family settling s(n) = k = ceil(sqrt(n)), if any.

    Distinguishes repo-verified infinite families (`k^2`, `T-084`, `T-086`, `T-064`)
    from reported infinite families awaiting full replay (`T-081`, `T-298`), while
    respecting each family's minimum applicable `k`.
    """
    k = ceil_sqrt(n)
    deficit = k * k - n
    spec = _EXACT_FAMILIES.get(deficit)
    if spec is None or k < spec[3]:
        return None
    theorem_id, family_name, status, min_k = spec
    return ExactFamilyMatch(deficit, theorem_id, family_name, status, min_k, k)


def karakus_t083_lower_bound(n: int) -> Decimal | None:
    """Evaluate Karakuş Corollary 6.2 (`T-083`): 1/2 + sqrt(n - floor(sqrt(n)) + 1/4)."""
    if n < 8 or is_perfect_square(n):
        return None
    k_floor = math.isqrt(n)
    with localcontext() as ctx:
        ctx.prec = _SQRT2_DEC_PREC
        radicand = Decimal(n - k_floor) + Decimal("0.25")
        return Decimal("0.5") + radicand.sqrt()


def _prepare_t180_interval(
    index: int,
    d0: Fraction,
    d1: Fraction,
    alpha: Fraction,
    beta: Fraction,
) -> T180Interval:
    with localcontext() as ctx:
        ctx.prec = _SQRT2_DEC_PREC
        a_d = _frac_to_dec(alpha)
        b_d = _frac_to_dec(beta)
        return T180Interval(
            index=index,
            d0=d0,
            d1=d1,
            alpha=alpha,
            beta=beta,
            d0_dec=_frac_to_dec(d0),
            d1_dec=_frac_to_dec(d1),
            two_alpha_dec=Decimal(2) * a_d,
            four_alpha_dec=Decimal(4) * a_d,
            four_a2_plus_4b_dec=Decimal(4) * a_d * a_d + Decimal(4) * b_d,
        )


def load_t180_intervals(path: Path = DEFAULT_T180_INTERVALS) -> tuple[T180Interval, ...] | None:
    """Load the 34 exact rational intervals for Hosono's T-180 closed form, if retained."""
    if not path.is_file():
        return None
    raw = gzip.decompress(path.read_bytes()) if path.suffix == ".gz" else path.read_bytes()
    doc = json.loads(raw, parse_float=str)
    if doc.get("schema") != "closed-form-intervals/v1":
        raise ValueError(f"unexpected T-180 schema: {doc.get('schema')!r}")
    return tuple(
        _prepare_t180_interval(
            index=int(row["index"]),
            d0=Fraction(row["d0"]),
            d1=Fraction(row["d1"]),
            alpha=Fraction(row["certified_line"]["alpha"]),
            beta=Fraction(row["certified_line"]["beta"]),
        )
        for row in doc["intervals"]
    )


def hosono_t180_lower_bound(
    n: int, intervals: Sequence[T180Interval] | None
) -> tuple[Decimal, int] | None:
    """Evaluate Hosono's T-180 closed form `a(n)` and active interval for non-square n >= 49."""
    if intervals is None or n < 49 or is_perfect_square(n):
        return None
    k_floor = math.isqrt(n)
    k_dec = Decimal(k_floor)
    n_dec = Decimal(n)
    with localcontext() as ctx:
        ctx.prec = _SQRT2_DEC_PREC
        best = k_dec
        best_idx = 0
        for iv in intervals:
            prepared = (
                iv
                if iv.four_alpha_dec is not None
                else _prepare_t180_interval(iv.index, iv.d0, iv.d1, iv.alpha, iv.beta)
            )
            assert prepared.d0_dec is not None
            assert prepared.d1_dec is not None
            assert prepared.two_alpha_dec is not None
            assert prepared.four_alpha_dec is not None
            assert prepared.four_a2_plus_4b_dec is not None
            # Quick bound check: if even the interval cap cannot beat `best`, skip sqrt.
            cap = k_dec + prepared.d1_dec
            if cap <= best:
                continue
            disc = prepared.four_a2_plus_4b_dec + n_dec - prepared.four_alpha_dec * k_dec
            if disc < 0:
                continue
            root = prepared.two_alpha_dec + disc.sqrt()
            if root > k_dec + prepared.d0_dec:
                candidate = min(root, cap)
                if candidate > best:
                    best = candidate
                    best_idx = prepared.index
        return best, best_idx


def _offcentre_admits(a: int, b: int) -> bool:
    """Friedman off-centre admissibility (`a - 1/2 < b/sqrt(2) < a + 1/2`), matching
    `cases.gobel_offcentre.packing.admits` without pulling `cases/` into `devtools/`."""
    return a >= 1 and b >= 1 and (2 * a - 1) ** 2 < 2 * b * b < (2 * a + 1) ** 2


def _offcentre_count(a: int, b: int) -> int:
    """Friedman off-centre count `2a^2 + 4a + b^2 + 1` (matches `cases.gobel_offcentre`)."""
    return 2 * a * a + 4 * a + b * b + 1


def build_friedman_offcentre_table(n_max: int) -> tuple[goebel.Form | None, ...]:
    """Compute Friedman's off-centre family (with deletion) up to `n_max`.

    Matches `cases.gobel_offcentre.packing.admits` and `.count`: each member packs
    `n = 2a^2 + 4a + b^2 + 1` squares in side `a + 3/2 + (b/2)*sqrt(2)`.
    Building up to `limit = max(n_max + 500, (ceil_sqrt(n_max) + 2) ** 2)` guarantees
    that every member with side <= `ceil_sqrt(n_max) + 1` is included before deletion.
    """
    limit = max(n_max + 500, (ceil_sqrt(n_max) + 2) ** 2)
    a_max = math.isqrt(limit // 2) + 2
    b_max = math.isqrt(limit) + 2
    forms = [
        goebel.Form(
            Fraction(2 * a + 3, 2),
            Fraction(b, 2),
            "Friedman off-centre",
            member_n,
        )
        for a in range(1, a_max + 1)
        for b in range(1, b_max + 1)
        if _offcentre_admits(a, b) and (member_n := _offcentre_count(a, b)) <= limit
    ]
    return goebel.least_table(forms, limit)


def load_case_records(frontier_dir: Path) -> dict[int, CaseRecordSummary]:
    """Parse all `n-*.md` case records under `frontier_dir`."""
    records: dict[int, CaseRecordSummary] = {}
    for path in sorted(frontier_dir.glob("n-*.md")):
        text = path.read_text(encoding="utf-8")
        parts = text.split("---\n", 2)
        if len(parts) < 3:
            raise ValueError(f"{path}: missing YAML frontmatter")
        raw = yaml.load(parts[1], Loader=yaml.CSafeLoader)
        packing = raw["packing"]
        n = int(packing["n"])
        rub = packing["reported_upper_bound"]
        vub = packing.get("verified_upper_bound") or {}
        rlb = packing.get("reported_lower_bound") or {}
        vlb = packing.get("verified_lower_bound") or {}
        rub_val = _parse_decimal(rub.get("value"))
        if rub_val is None:
            raise ValueError(f"{path}: missing reported_upper_bound.value")
        deg_raw = rub.get("algebraic_degree")
        records[n] = CaseRecordSummary(
            n=n,
            status=packing.get("status"),
            reported_status=packing.get("reported_status"),
            reported_ub=rub_val,
            reported_ub_str=str(rub["value"]),
            reported_ub_exact_form=rub.get("exact_form"),
            reported_ub_algebraic_degree=int(deg_raw) if deg_raw is not None else None,
            reported_ub_minimal_polynomial=rub.get("minimal_polynomial"),
            reported_ub_method=rub.get("construction_method"),
            reported_ub_source_key=rub.get("source_key"),
            verified_ub=_parse_decimal(vub.get("value")),
            reported_lb=_parse_decimal(rlb.get("value")),
            reported_lb_kind=rlb.get("kind"),
            reported_lb_source_key=rlb.get("source_key"),
            verified_lb=_parse_decimal(vlb.get("value")),
        )
    return records


def load_beyond_horizon_claims(
    coverage_path: Path, *, n_min: int = CORPUS_HORIZON + 1, n_max: int = DEFAULT_N_MAX
) -> tuple[dict[int, BeyondHorizonRow], dict[str, Any]]:
    """Load `beyond_horizon_claims` from `source-coverage.yaml` and summarize dispositions."""
    data = _load_yaml(coverage_path)
    raw_rows: Sequence[Mapping[str, Any]] = data.get("beyond_horizon_claims", ())
    by_disposition: Counter[str] = Counter()
    by_claim: Counter[str] = Counter()
    current_by_source: Counter[str] = Counter()
    current_by_assurance: Counter[str] = Counter()
    above_classical: list[dict[str, Any]] = []
    current: dict[int, BeyondHorizonRow] = {}
    duplicates: list[int] = []

    for row in raw_rows:
        n = int(row["n"])
        if not (n_min <= n <= n_max):
            continue
        disp = str(row["disposition"])
        claim = str(row["claim"])
        by_disposition[disp] += 1
        by_claim[claim] += 1
        if disp == "above-classical-construction":
            above_classical.append(
                {
                    "n": n,
                    "source_id": str(row["source_id"]),
                    "value": str(row["value"]),
                    "construction": str(row.get("construction", "")),
                    "assurance": str(row["assurance"]),
                }
            )
        if disp in CURRENT_BH_DISPOSITIONS:
            val = _parse_decimal(row["value"])
            if val is None:
                raise ValueError(
                    f"invalid beyond_horizon_claims value at n={n}: {row['value']!r}"
                )
            bh_row = BeyondHorizonRow(
                n=n,
                source_id=str(row["source_id"]),
                claim=claim,
                value=val,
                value_str=str(row["value"]),
                assurance=str(row["assurance"]),
                disposition=disp,
                bead=str(row["bead"]) if row.get("bead") is not None else None,
            )
            if n in current:
                duplicates.append(n)
            current[n] = bh_row
            current_by_source[bh_row.source_id] += 1
            current_by_assurance[bh_row.assurance] += 1

    meta = {
        "last_reviewed": data.get("last_reviewed"),
        "total_rows_in_range": sum(by_disposition.values()),
        "total_rows_all": len(raw_rows),
        "by_disposition": dict(sorted(by_disposition.items())),
        "by_claim": dict(sorted(by_claim.items())),
        "current_count": len(current),
        "duplicate_current_counts": sorted(duplicates),
        "current_by_assurance": dict(sorted(current_by_assurance.items())),
        "current_by_source": dict(current_by_source.most_common()),
        "above_classical_rows": above_classical,
    }
    return current, meta


def check_bh_monotonicity(bh_current: Mapping[int, BeyondHorizonRow]) -> dict[str, Any]:
    """Find every current BH row whose side strictly exceeds some larger count n' > n."""
    ordered = sorted(bh_current.values(), key=lambda r: r.n)
    if not ordered:
        return {
            "checked_rows": 0,
            "violation_count": 0,
            "nontrivial_count": 0,
            "rounding_level_count": 0,
            "violations": [],
        }

    # Compute suffix minimum (minimum side at any n' >= n; ties keep smallest n').
    suffix_min: list[BeyondHorizonRow] = [ordered[-1]] * len(ordered)
    running = ordered[-1]
    for idx in range(len(ordered) - 2, -1, -1):
        row = ordered[idx]
        if row.value <= running.value:
            running = row
        suffix_min[idx] = running

    violations: list[dict[str, Any]] = []
    nontrivial = 0
    rounding = 0
    for idx, row in enumerate(ordered):
        best_after = suffix_min[idx]
        if best_after.value < row.value:
            delta = row.value - best_after.value
            is_nontrivial = delta > NONTRIVIAL_MONOTONICITY_TOL
            if is_nontrivial:
                nontrivial += 1
            else:
                rounding += 1
            violations.append(
                {
                    "n": row.n,
                    "side": row.value_str,
                    "source_id": row.source_id,
                    "assurance": row.assurance,
                    "witness_n": best_after.n,
                    "witness_side": best_after.value_str,
                    "witness_source_id": best_after.source_id,
                    "delta": float(delta),
                    "nontrivial": is_nontrivial,
                }
            )

    return {
        "checked_rows": len(ordered),
        "violation_count": len(violations),
        "nontrivial_count": nontrivial,
        "rounding_level_count": rounding,
        "violations": violations,
    }


def _delta_bucket(delta: float) -> str:
    if delta < 1e-6:
        return "<1e-6"
    if delta < 1e-4:
        return "[1e-6, 1e-4)"
    if delta < 1e-3:
        return "[1e-4, 1e-3)"
    if delta < 1e-2:
        return "[1e-3, 1e-2)"
    if delta < 1e-1:
        return "[1e-2, 1e-1)"
    return ">=1e-1"


def validate_frontier_bin(evand_root: Path, frontier_data: Mapping[str, Any]) -> dict[str, Any]:
    """Validate `frontier.bin` size, offsets, square count, and float finiteness."""
    bin_meta = frontier_data.get("meta", {}).get("bin")
    if not isinstance(bin_meta, Mapping):
        return {"present": False, "valid": False, "errors": ["missing meta.bin metadata"]}

    bin_file = str(bin_meta.get("file", "frontier.bin"))
    bin_path = evand_root / "site" / "www" / "data" / bin_file
    if not bin_path.is_file():
        return {
            "present": False,
            "valid": False,
            "path": str(bin_path),
            "errors": [f"missing binary file {bin_file}"],
        }

    errors: list[str] = []
    expected_squares = int(bin_meta["squares"])
    expected_bytes = expected_squares * 15
    raw = bin_path.read_bytes()
    actual_bytes = len(raw)
    if actual_bytes != expected_bytes:
        errors.append(f"byte length {actual_bytes} != expected {expected_bytes}")

    cells: Sequence[Mapping[str, Any]] = frontier_data.get("cells", ())
    packed_cells = sorted(
        ((int(cell["off"]), int(cell["n"])) for cell in cells if "off" in cell),
        key=lambda item: item[0],
    )
    sum_n = sum(n for _, n in packed_cells)
    if sum_n != expected_squares:
        errors.append(
            f"sum of packed cell.n ({sum_n}) != meta.bin.squares ({expected_squares})"
        )

    cursor = 0
    contiguous = True
    for off, n in packed_cells:
        if off != cursor:
            contiguous = False
            errors.append(f"offset discontinuity: expected {cursor}, got {off}")
            break
        cursor += n
    if contiguous and cursor != expected_squares:
        contiguous = False
        errors.append(f"final cursor {cursor} != meta.bin.squares {expected_squares}")

    non_finite = 0
    float_bytes_end = expected_squares * 12
    if actual_bytes >= float_bytes_end:
        coords = array.array("f")
        coords.frombytes(raw[:float_bytes_end])
        if sys.byteorder != "little":
            coords.byteswap()
        non_finite = sum(1 for value in coords if not math.isfinite(value))
        if non_finite > 0:
            errors.append(f"{non_finite} non-finite float32 entries in {bin_file}")

    return {
        "present": True,
        "valid": not errors,
        "file": bin_file,
        "actual_bytes": actual_bytes,
        "expected_bytes": expected_bytes,
        "squares": expected_squares,
        "packed_cells": len(packed_cells),
        "sum_packed_n": sum_n,
        "contiguous_offsets": contiguous,
        "non_finite_floats": non_finite,
        "errors": errors,
    }


def _audit_evand_below_horizon(
    evand_root: Path,
    cases: Mapping[int, CaseRecordSummary],
    frontier_cells: Mapping[int, Mapping[str, Any]],
    *,
    tie_tol: Decimal,
) -> dict[str, Any]:
    """Run n <= 324 parity checks against evand site data and search/exact outputs."""
    # 1. frontier.json at n <= 324
    frontier_counts: Counter[str] = Counter()
    frontier_diffs: list[dict[str, Any]] = []
    frontier_behind: list[dict[str, Any]] = []
    for n, case in sorted(cases.items()):
        cell = frontier_cells.get(n)
        if cell is None:
            continue
        ev_s = _parse_decimal(cell.get("s"))
        if ev_s is not None:
            diff = case.reported_ub - ev_s
            if abs(diff) <= tie_tol:
                frontier_counts["tie"] += 1
            elif diff > 0:
                frontier_counts["evand_smaller"] += 1
                frontier_diffs.append(
                    {
                        "n": n,
                        "repo_ub": case.reported_ub_str,
                        "evand_s": str(cell["s"]),
                        "delta": float(diff),
                    }
                )
            else:
                frontier_counts["repo_smaller"] += 1
                frontier_diffs.append(
                    {
                        "n": n,
                        "repo_ub": case.reported_ub_str,
                        "evand_s": str(cell["s"]),
                        "delta": float(diff),
                    }
                )
        if cell.get("st") == "behind":
            claim = cell.get("claim") or {}
            frontier_behind.append(
                {
                    "n": n,
                    "public_s": cell.get("s"),
                    "claim_s": claim.get("s"),
                    "gap": cell.get("gap"),
                    "team": claim.get("team"),
                    "date": claim.get("date"),
                }
            )

    # 2. index.json
    index_path = evand_root / "site" / "www" / "data" / "index.json"
    index_summary: dict[str, Any] = {"present": index_path.is_file()}
    if index_path.is_file():
        idx_doc = json.loads(index_path.read_text(encoding="utf-8"))
        records: Mapping[str, Mapping[str, Any]] = idx_doc.get("records", {})
        le_324_count = 0
        gt_324_records: dict[int, str] = {}
        idx_diffs: list[dict[str, Any]] = []
        for key, rec in records.items():
            n = int(key)
            if n > CORPUS_HORIZON:
                gt_324_records[n] = str(rec.get("s_dec") or rec.get("best_s") or "")
                continue
            le_324_count += 1
            case = cases.get(n)
            if case is None:
                continue
            idx_val = _parse_decimal(rec.get("best_s") or rec.get("s_dec"))
            if idx_val is not None and abs(case.reported_ub - idx_val) > tie_tol:
                idx_diffs.append(
                    {
                        "n": n,
                        "repo_ub": case.reported_ub_str,
                        "index_s": str(rec.get("best_s") or rec.get("s_dec")),
                        "delta": float(idx_val - case.reported_ub),
                    }
                )
        idx_diffs.sort(key=lambda item: item["n"])
        index_summary.update(
            {
                "total_records": len(records),
                "le_324_records": le_324_count,
                "gt_324_records": dict(sorted(gt_324_records.items())),
                "diffs_vs_repo_ub_count": len(idx_diffs),
                "repo_strictly_better_count": sum(1 for d in idx_diffs if d["delta"] > 0),
                "index_strictly_better_count": sum(1 for d in idx_diffs if d["delta"] < 0),
                "diffs_sample": idx_diffs[:15],
            }
        )

    # 3. lower_bounds.json
    lb_path = evand_root / "site" / "www" / "data" / "lower_bounds.json"
    lb_summary: dict[str, Any] = {"present": lb_path.is_file()}
    if lb_path.is_file():
        lb_doc = json.loads(lb_path.read_text(encoding="utf-8"))
        vs_reported: Counter[str] = Counter()
        vs_verified: Counter[str] = Counter()
        evand_gt_reported: list[dict[str, Any]] = []
        evand_gt_verified: list[dict[str, Any]] = []
        repo_rep_gt_evand_by_source: Counter[str] = Counter()
        for n, case in sorted(cases.items()):
            entry = lb_doc.get(str(n))
            if not isinstance(entry, Mapping):
                continue
            ev_best = entry.get("best") or {}
            ev_val = _parse_decimal(ev_best.get("value"))
            if ev_val is None:
                continue
            if case.reported_lb is not None:
                diff = ev_val - case.reported_lb
                if abs(diff) <= tie_tol:
                    vs_reported["tie"] += 1
                elif diff > 0:
                    vs_reported["evand_higher"] += 1
                    evand_gt_reported.append(
                        {
                            "n": n,
                            "evand_lb": float(ev_val),
                            "repo_reported_lb": float(case.reported_lb),
                            "delta": float(diff),
                            "evand_source": ev_best.get("source"),
                        }
                    )
                else:
                    vs_reported["repo_higher"] += 1
                    repo_rep_gt_evand_by_source[str(case.reported_lb_source_key)] += 1
            if case.verified_lb is not None:
                diff = ev_val - case.verified_lb
                if abs(diff) <= tie_tol:
                    vs_verified["tie"] += 1
                elif diff > 0:
                    vs_verified["evand_higher"] += 1
                    evand_gt_verified.append(
                        {
                            "n": n,
                            "evand_lb": float(ev_val),
                            "repo_verified_lb": float(case.verified_lb),
                            "delta": float(diff),
                            "evand_source": ev_best.get("source"),
                        }
                    )
                else:
                    vs_verified["repo_higher"] += 1
        lb_summary.update(
            {
                "updated": (lb_doc.get("meta") or {}).get("updated"),
                "vs_reported_lower_bound": dict(sorted(vs_reported.items())),
                "vs_verified_lower_bound": dict(sorted(vs_verified.items())),
                "evand_higher_than_repo_reported": evand_gt_reported,
                "evand_higher_than_repo_verified": evand_gt_verified,
                "repo_reported_higher_by_source": dict(
                    repo_rep_gt_evand_by_source.most_common()
                ),
            }
        )

    # 4. search/exact/exact_forms.json and search/exact/cur/
    ef_path = evand_root / "search" / "exact" / "exact_forms.json"
    cur_results_path = evand_root / "search" / "exact" / "cur" / "results.json"
    cur_xcheck_path = evand_root / "search" / "exact" / "cur" / "crosscheck.json"
    cur_data_dir = evand_root / "search" / "exact" / "cur" / "data"

    exact_summary: dict[str, Any] = {
        "exact_forms_present": ef_path.is_file(),
        "cur_results_present": cur_results_path.is_file(),
    }
    if ef_path.is_file():
        ef_rows: Sequence[Mapping[str, Any]] = json.loads(ef_path.read_text(encoding="utf-8"))
        ef_status = Counter(str(r.get("status")) for r in ef_rows)
        ef_matches_current = 0
        ef_superseded = 0
        ef_evand_better = 0
        ef_actionable_missing: list[dict[str, Any]] = []
        ef_actionable_rational_only: list[dict[str, Any]] = []
        open_where_repo_has_minpoly: list[int] = []
        for row in ef_rows:
            n = int(row["n"])
            case = cases.get(n)
            if case is None:
                continue
            repo_has_exact = bool(case.reported_ub_exact_form) or bool(
                case.reported_ub_minimal_polynomial
            )
            if row.get("status") != "exact":
                if case.reported_ub_minimal_polynomial:
                    open_where_repo_has_minpoly.append(n)
                continue
            ev_s = _parse_decimal(row.get("S"))
            if ev_s is None:
                continue
            diff = ev_s - case.reported_ub
            if abs(diff) <= tie_tol:
                ef_matches_current += 1
                ev_deg = int(row.get("S_degree") or 1)
                if not repo_has_exact:
                    ef_actionable_missing.append(
                        {
                            "n": n,
                            "evand_degree": ev_deg,
                            "evand_S": str(row["S"]),
                            "repo_ub": case.reported_ub_str,
                            "diff": float(abs(diff)),
                            "lean_packs": bool(row.get("lean_packs")),
                        }
                    )
                elif (
                    ev_deg > 1
                    and case.reported_ub_algebraic_degree == 1
                    and not case.reported_ub_minimal_polynomial
                ):
                    ef_actionable_rational_only.append(
                        {
                            "n": n,
                            "evand_degree": ev_deg,
                            "evand_S": str(row["S"]),
                            "repo_ub": case.reported_ub_str,
                            "diff": float(abs(diff)),
                        }
                    )
            elif diff > 0:
                ef_superseded += 1
            else:
                ef_evand_better += 1

        exact_summary["exact_forms"] = {
            "total": len(ef_rows),
            "by_status": dict(sorted(ef_status.items())),
            "exact_matching_current_repo_side": ef_matches_current,
            "exact_superseded_by_repo": ef_superseded,
            "exact_strictly_better_than_repo": ef_evand_better,
            "actionable_repo_missing_exact": ef_actionable_missing,
            "actionable_repo_rational_only": ef_actionable_rational_only,
            "open_where_repo_has_minpoly": sorted(open_where_repo_has_minpoly),
        }

    if cur_results_path.is_file():
        cur_rows: Sequence[Mapping[str, Any]] = json.loads(
            cur_results_path.read_text(encoding="utf-8")
        )
        cur_matches_current: list[dict[str, Any]] = []
        cur_superseded: list[dict[str, Any]] = []
        cur_actionable_missing: list[dict[str, Any]] = []
        cur_actionable_rational_only: list[dict[str, Any]] = []
        for row in cur_rows:
            n = int(row["n"])
            case = cases.get(n)
            if case is None:
                continue
            ev_s = _parse_decimal(row.get("S"))
            if ev_s is None:
                continue
            diff = ev_s - case.reported_ub
            ev_deg = int(row.get("S_degree") or 1)
            entry = {
                "n": n,
                "cur_degree": ev_deg,
                "repo_degree": case.reported_ub_algebraic_degree,
                "cur_S": str(row["S"]),
                "repo_ub": case.reported_ub_str,
                "diff": float(abs(diff)),
                "status": row.get("status"),
            }
            if abs(diff) <= tie_tol:
                cur_matches_current.append(entry)
                repo_has_exact = bool(case.reported_ub_exact_form) or bool(
                    case.reported_ub_minimal_polynomial
                )
                if not repo_has_exact:
                    cur_actionable_missing.append(entry)
                elif (
                    ev_deg > 1
                    and case.reported_ub_algebraic_degree == 1
                    and not case.reported_ub_minimal_polynomial
                ):
                    cur_actionable_rational_only.append(entry)
            else:
                entry["cur_minus_repo"] = float(diff)
                cur_superseded.append(entry)

        cur_data_files = (
            sorted(p.name for p in cur_data_dir.glob("*.minpoly.json.gz"))
            if cur_data_dir.is_dir()
            else []
        )
        cur_xcheck_count = (
            len(json.loads(cur_xcheck_path.read_text(encoding="utf-8")))
            if cur_xcheck_path.is_file()
            else 0
        )
        exact_summary["cur"] = {
            "total": len(cur_rows),
            "crosscheck_entries": cur_xcheck_count,
            "data_minpoly_files": len(cur_data_files),
            "matching_current_repo_side": len(cur_matches_current),
            "superseded_by_repo": len(cur_superseded),
            "actionable_repo_missing_exact": cur_actionable_missing,
            "actionable_repo_rational_only": cur_actionable_rational_only,
            "superseded_details": cur_superseded,
        }

    return {
        "frontier_le_324": {
            "counts": dict(sorted(frontier_counts.items())),
            "diffs": frontier_diffs,
            "behind_claims_count": len(frontier_behind),
            "behind_claims": frontier_behind,
        },
        "index_json": index_summary,
        "lower_bounds_json": lb_summary,
        "exact_forms_parity": exact_summary,
    }


def _audit_evand(
    evand_root: Path,
    cases: Mapping[int, CaseRecordSummary],
    bh_current: Mapping[int, BeyondHorizonRow],
    per_n_map: Mapping[int, dict[str, Any]],
    *,
    n_max: int,
    tie_tol: Decimal,
) -> dict[str, Any]:
    """Compare repository records against an `evand/square-packing` checkout."""
    frontier_path = evand_root / "site" / "www" / "data" / "frontier.json"
    if not frontier_path.is_file():
        raise FileNotFoundError(f"evand frontier.json not found at {frontier_path}")
    frontier_doc = json.loads(frontier_path.read_text(encoding="utf-8"))
    cells_list: Sequence[Mapping[str, Any]] = frontier_doc.get("cells", ())
    cells_by_n: dict[int, Mapping[str, Any]] = {int(c["n"]): c for c in cells_list}

    bin_check = validate_frontier_bin(evand_root, frontier_doc)

    # Head-to-head in 325..n_max
    h2h_counts: Counter[str] = Counter()
    new_breakdown: Counter[str] = Counter()
    new_rows: list[dict[str, Any]] = []
    improved_rows: list[dict[str, Any]] = []
    improved_buckets: Counter[str] = Counter()
    tie_rows: list[dict[str, Any]] = []
    bh_better_rows: list[dict[str, Any]] = []
    claim_only_rows: list[dict[str, Any]] = []
    behind_rows: list[dict[str, Any]] = []
    behind_teams: Counter[str] = Counter()
    source_kind_counts: Counter[str] = Counter()
    upstream_counts: Counter[tuple[str | None, str | None, str | None]] = Counter()
    evand_lb_contradictions: list[dict[str, Any]] = []
    non_grid_count = 0

    for n in range(CORPUS_HORIZON + 1, n_max + 1):
        cell = cells_by_n.get(n)
        if cell is None:
            h2h_counts["missing_in_evand"] += 1
            continue
        st = str(cell.get("st", ""))
        bh = bh_current.get(n)
        entry = per_n_map[n]
        cr = cell.get("cr") or {}
        who = cr.get("who")
        src = cr.get("src")
        url = cr.get("url")

        if "off" in cell:
            non_grid_count += 1
            source_kind_counts[str(src)] += 1
            upstream_counts[(who, src, url)] += 1

        lb_floor = (
            Decimal(entry["k"])
            if entry["exact_family"] is not None
            else (
                Decimal(entry["t180_lower_bound"])
                if entry["t180_lower_bound"] is not None
                else (
                    Decimal(entry["t083_lower_bound"])
                    if entry["t083_lower_bound"] is not None
                    else Decimal(0)
                )
            )
        )
        pub_s_dec = _parse_decimal(cell.get("s"))
        if pub_s_dec is not None and pub_s_dec + tie_tol < lb_floor:
            evand_lb_contradictions.append(
                {
                    "n": n,
                    "kind": "public",
                    "side": str(cell["s"]),
                    "lower_bound": str(lb_floor),
                }
            )
        claim_obj = cell.get("claim")
        if isinstance(claim_obj, Mapping):
            claim_s_dec = _parse_decimal(claim_obj.get("s"))
            if claim_s_dec is not None and claim_s_dec + tie_tol < lb_floor:
                evand_lb_contradictions.append(
                    {
                        "n": n,
                        "kind": "claim",
                        "side": str(claim_obj["s"]),
                        "lower_bound": str(lb_floor),
                    }
                )

        if st == "behind":
            claim = cell.get("claim") or {}
            team = claim.get("team")
            behind_teams[str(team)] += 1
            behind_rows.append(
                {
                    "n": n,
                    "k": int(cell["k"]),
                    "c": int(cell["c"]),
                    "public_s": cell.get("s"),
                    "claim_s": claim.get("s"),
                    "gap": cell.get("gap"),
                    "team": team,
                    "date": claim.get("date"),
                }
            )

        if st in {"match", "behind"}:
            ev_s = _parse_decimal(cell.get("s"))
            if ev_s is None:
                raise ValueError(f"evand cell n={n} missing side s")
            if bh is None:
                h2h_counts["evand_new"] += 1
                prior_cat = entry["bh_partition"]
                goebel_dec = Decimal(entry["goebel_side_decimal"])
                off_dec = (
                    Decimal(entry["friedman_offcentre_side_decimal"])
                    if entry["friedman_offcentre_side_decimal"] is not None
                    else None
                )
                if prior_cat == "grid_only":
                    subcat = "pure_grid_before_evand"
                elif prior_cat == "friedman_offcentre_only":
                    if off_dec is not None and off_dec - ev_s > tie_tol:
                        subcat = "friedman_offcentre_improved"
                    else:
                        subcat = "friedman_offcentre_matched"
                elif goebel_dec - ev_s > tie_tol:
                    subcat = "goebel_improved_by_evand"
                elif abs(goebel_dec - ev_s) <= tie_tol:
                    subcat = "goebel_matched"
                else:
                    subcat = "goebel_worse_in_evand"
                new_breakdown[subcat] += 1
                new_rows.append(
                    {
                        "n": n,
                        "k": int(cell["k"]),
                        "c": int(cell["c"]),
                        "evand_s": cell["s"],
                        "st": st,
                        "prior_partition": prior_cat,
                        "subcategory": subcat,
                        "who": who,
                        "src": src,
                        "url": url,
                    }
                )
            else:
                diff = bh.value - ev_s
                if abs(diff) <= tie_tol:
                    h2h_counts["tie"] += 1
                    tie_rows.append(
                        {
                            "n": n,
                            "bh_s": bh.value_str,
                            "bh_source": bh.source_id,
                            "evand_s": cell["s"],
                            "who": who,
                            "delta": float(diff),
                        }
                    )
                elif diff > 0:
                    h2h_counts["evand_improved"] += 1
                    delta_f = float(diff)
                    improved_buckets[_delta_bucket(delta_f)] += 1
                    improved_rows.append(
                        {
                            "n": n,
                            "bh_s": bh.value_str,
                            "bh_source": bh.source_id,
                            "evand_s": cell["s"],
                            "delta": delta_f,
                            "who": who,
                            "src": src,
                            "url": url,
                        }
                    )
                else:
                    h2h_counts["bh_better"] += 1
                    bh_better_rows.append(
                        {
                            "n": n,
                            "bh_s": bh.value_str,
                            "bh_source": bh.source_id,
                            "evand_s": cell["s"],
                            "delta": float(-diff),
                            "who": who,
                        }
                    )
        elif st == "claim-only":
            claim = cell.get("claim") or {}
            key = "claim_only_in_bh" if bh is not None else "claim_only_not_in_bh"
            h2h_counts[key] += 1
            claim_only_rows.append(
                {
                    "n": n,
                    "k": int(cell["k"]),
                    "c": int(cell["c"]),
                    "claim_s": claim.get("s"),
                    "team": claim.get("team"),
                    "date": claim.get("date"),
                    "in_bh": bh is not None,
                }
            )
        else:
            key = "bh_beats_evand_grid" if bh is not None else "both_grid"
            h2h_counts[key] += 1

    # Tolerance sensitivity sweep over overlapping non-grid BH/evand counts
    tol_sweep: list[dict[str, Any]] = []
    for tol in TOLERANCE_SWEEP:
        imp = tie = bhb = 0
        for n, bh in bh_current.items():
            cell = cells_by_n.get(n)
            if cell is None or cell.get("st") not in {"match", "behind"}:
                continue
            ev_s = _parse_decimal(cell.get("s"))
            if ev_s is None:
                continue
            diff = bh.value - ev_s
            if abs(diff) <= tol:
                tie += 1
            elif diff > 0:
                imp += 1
            else:
                bhb += 1
        tol_sweep.append(
            {
                "tol": format(tol, "g"),
                "evand_improved": imp,
                "tie": tie,
                "bh_better": bhb,
            }
        )

    improved_rows.sort(key=lambda r: (-r["delta"], r["n"]))
    behind_rows.sort(key=lambda r: (-(r["gap"] or 0.0), r["n"]))
    improved_deltas = [r["delta"] for r in improved_rows]
    behind_gaps = [float(r["gap"]) for r in behind_rows if r["gap"] is not None]

    upstream_breakdown = [
        {"who": who, "src": src, "url": url, "count": count}
        for (who, src, url), count in upstream_counts.most_common()
    ]

    below_horizon = _audit_evand_below_horizon(evand_root, cases, cells_by_n, tie_tol=tie_tol)

    return {
        "evand_root": str(evand_root),
        "frontier_meta": frontier_doc.get("meta", {}),
        "frontier_cells_total": len(cells_list),
        "frontier_bin": bin_check,
        "head_to_head_325_1024": {
            "tie_tol": format(tie_tol, "g"),
            "counts": dict(sorted(h2h_counts.items())),
            "non_grid_packings_total": non_grid_count,
            "new_count": len(new_rows),
            "new_subcategory_counts": dict(sorted(new_breakdown.items())),
            "new_counts_list": [r["n"] for r in new_rows],
            "new_rows": new_rows,
            "improved_count": len(improved_rows),
            "improved_delta_buckets": dict(sorted(improved_buckets.items())),
            "improved_delta_stats": (
                {
                    "min": min(improved_deltas),
                    "median": statistics.median(improved_deltas),
                    "max": max(improved_deltas),
                }
                if improved_deltas
                else None
            ),
            "top_improved": improved_rows[:15],
            "tie_count": len(tie_rows),
            "tie_rows": tie_rows,
            "bh_better_count": len(bh_better_rows),
            "bh_better_rows": bh_better_rows,
            "claim_only_count": len(claim_only_rows),
            "claim_only_rows": claim_only_rows,
            "behind_count": len(behind_rows),
            "behind_teams": dict(behind_teams.most_common()),
            "behind_gap_stats": (
                {
                    "min": min(behind_gaps),
                    "median": statistics.median(behind_gaps),
                    "max": max(behind_gaps),
                }
                if behind_gaps
                else None
            ),
            "top_behind_gaps": behind_rows[:15],
            "upstream_by_src": dict(source_kind_counts.most_common()),
            "upstream_breakdown": upstream_breakdown,
            "tolerance_sensitivity": tol_sweep,
            "lower_bound_contradictions": evand_lb_contradictions,
        },
        "below_horizon_parity": below_horizon,
        "cells_by_n": cells_by_n,
    }


def _compute_band_summaries(
    per_n_map: Mapping[int, dict[str, Any]],
    bh_current: Mapping[int, BeyondHorizonRow],
    evand_cells: Mapping[int, Mapping[str, Any]] | None,
    *,
    n_max: int,
    tie_tol: Decimal,
) -> list[dict[str, Any]]:
    """Compute per-band summaries for each k = 19..ceil(sqrt(n_max))."""
    k_max = ceil_sqrt(n_max)
    bands: list[dict[str, Any]] = []
    for k in range(19, k_max + 1):
        lo = (k - 1) ** 2 + 1
        hi = min(k * k, n_max)
        if lo > n_max:
            break
        part: Counter[str] = Counter()
        ev_stats: Counter[str] = Counter()
        for n in range(lo, hi + 1):
            row = per_n_map[n]
            part[row["bh_partition"]] += 1
            if evand_cells is None:
                continue
            cell = evand_cells.get(n)
            if cell is None:
                continue
            st = str(cell.get("st", ""))
            if st == "behind":
                ev_stats["evand_behind"] += 1
            if st == "claim-only":
                ev_stats["evand_claim_only"] += 1
            elif st == "grid":
                ev_stats["evand_grid"] += 1
            elif st in {"match", "behind"}:
                ev_stats["evand_non_grid"] += 1
                bh = bh_current.get(n)
                if bh is None:
                    ev_stats["evand_new"] += 1
                else:
                    ev_s = _parse_decimal(cell.get("s"))
                    if ev_s is not None:
                        diff = bh.value - ev_s
                        if abs(diff) <= tie_tol:
                            ev_stats["evand_tie"] += 1
                        elif diff > 0:
                            ev_stats["evand_improved"] += 1
                        else:
                            ev_stats["evand_bh_better"] += 1

        exact_total = sum(part[f"exact_k2_minus_{c}"] for c in range(6))
        band: dict[str, Any] = {
            "k": k,
            "n_min": lo,
            "n_max": hi,
            "total": hi - lo + 1,
            "current_bh": part["current_bh"],
            "exact_k2_minus_0_5": exact_total,
            "friedman_offcentre_only": part["friedman_offcentre_only"],
            "goebel_only": part["goebel_only"],
            "grid_only": part["grid_only"],
        }
        if evand_cells is not None:
            band.update(
                {
                    "evand_non_grid": ev_stats["evand_non_grid"],
                    "evand_new": ev_stats["evand_new"],
                    "evand_improved": ev_stats["evand_improved"],
                    "evand_tie": ev_stats["evand_tie"],
                    "evand_bh_better": ev_stats["evand_bh_better"],
                    "evand_claim_only": ev_stats["evand_claim_only"],
                    "evand_behind": ev_stats["evand_behind"],
                    "evand_grid": ev_stats["evand_grid"],
                }
            )
        bands.append(band)
    return bands


def run_audit(
    *,
    packing_root: Path = ROOT,
    evand_root: Path | None = None,
    t180_intervals_path: Path | None = None,
    n_max: int = DEFAULT_N_MAX,
    tie_tol: Decimal = DEFAULT_TIE_TOL,
) -> dict[str, Any]:
    """Run the full n = 1..n_max source inventory audit and return a JSON-serializable dict."""
    frontier_dir = packing_root / "frontier"
    coverage_path = frontier_dir / "source-coverage.yaml"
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

    cases = load_case_records(frontier_dir)
    bh_current, bh_meta = load_beyond_horizon_claims(
        coverage_path, n_min=CORPUS_HORIZON + 1, n_max=n_max
    )
    t180_intervals = load_t180_intervals(intervals_path)
    offcentre_table = build_friedman_offcentre_table(n_max)

    per_n: list[dict[str, Any]] = []
    per_n_map: dict[int, dict[str, Any]] = {}
    partition_counts: Counter[str] = Counter()
    bh_beaten_by_goebel: list[dict[str, Any]] = []
    bh_beaten_by_friedman: list[dict[str, Any]] = []
    bh_in_exact_k2_minus_0_5: list[int] = []
    bh_ge_grid: list[int] = []

    exact_family_counts_all: Counter[str] = Counter()
    exact_family_counts_bh: Counter[str] = Counter()
    t083_applicable_bh = 0
    t180_applicable_bh = 0
    t180_beats_t083_bh = 0
    t180_equals_grid_bh = 0
    lower_above_upper_contradictions: list[dict[str, Any]] = []

    for n in range(1, n_max + 1):
        k = ceil_sqrt(n)
        deficit = k * k - n
        exact_fam = exact_family_for(n)
        g_form = goebel.side(n)
        g_dec = form_decimal(g_form)
        g_beats_grid = goebel.sign(Fraction(k), g_form) > 0

        off_form = offcentre_table[n] if n < len(offcentre_table) else None
        off_dec = form_decimal(off_form) if off_form is not None else None
        off_beats_grid = off_form is not None and goebel.sign(Fraction(k), off_form) > 0
        off_beats_goebel = off_form is not None and goebel.less(off_form, g_form)

        t083_val = karakus_t083_lower_bound(n)
        t180_applicable = n >= 49 and not is_perfect_square(n)
        t180_res = hosono_t180_lower_bound(n, t180_intervals)
        t180_val = t180_res[0] if t180_res is not None else None
        t180_iv = t180_res[1] if t180_res is not None else None

        if exact_fam is not None:
            exact_family_counts_all[exact_fam.theorem_id] += 1

        case = cases.get(n)
        bh = bh_current.get(n)

        bh_partition: str | None = None
        if n > CORPUS_HORIZON:
            if exact_fam is not None:
                exact_family_counts_bh[exact_fam.theorem_id] += 1
            if t083_val is not None:
                t083_applicable_bh += 1
            if t180_applicable:
                t180_applicable_bh += 1
            if t180_val is not None and t083_val is not None:
                if t180_val > t083_val + Decimal("1e-12"):
                    t180_beats_t083_bh += 1
                if abs(t180_val - Decimal(k)) <= Decimal("1e-12"):
                    t180_equals_grid_bh += 1

            if bh is not None:
                bh_partition = "current_bh"
                bh_frac = Fraction(bh.value)
                if exact_fam is not None:
                    bh_in_exact_k2_minus_0_5.append(n)
                if bh.value >= Decimal(k):
                    bh_ge_grid.append(n)
                if goebel.sign(bh_frac, g_form) >= 0:
                    bh_beaten_by_goebel.append(
                        {
                            "n": n,
                            "bh_side": bh.value_str,
                            "bh_source": bh.source_id,
                            "goebel_form": g_form.text(),
                            "goebel_from_count": g_form.count,
                            "delta": float(bh.value - g_dec),
                        }
                    )
                if off_form is not None and goebel.sign(bh_frac, off_form) >= 0:
                    assert off_dec is not None
                    bh_beaten_by_friedman.append(
                        {
                            "n": n,
                            "bh_side": bh.value_str,
                            "bh_source": bh.source_id,
                            "friedman_form": off_form.text(),
                            "friedman_from_count": off_form.count,
                            "friedman_side": f"{off_dec:.12f}",
                            "delta": float(bh.value - off_dec),
                        }
                    )
            elif exact_fam is not None:
                bh_partition = f"exact_k2_minus_{deficit}"
            elif off_beats_grid and (not g_beats_grid or off_beats_goebel):
                bh_partition = "friedman_offcentre_only"
            elif g_beats_grid:
                bh_partition = "goebel_only"
            else:
                bh_partition = "grid_only"
            partition_counts[bh_partition] += 1

        # Lower-bound vs upper-bound consistency check
        best_upper = Decimal(k)
        if case is not None and case.reported_ub < best_upper:
            best_upper = case.reported_ub
        if bh is not None and bh.value < best_upper:
            best_upper = bh.value
        if g_beats_grid and g_dec < best_upper:
            best_upper = g_dec
        if off_beats_grid and off_dec is not None and off_dec < best_upper:
            best_upper = off_dec

        for lb_name, lb_val in (
            ("T-083", t083_val),
            ("T-180", t180_val),
            (
                exact_fam.theorem_id if exact_fam is not None else "exact",
                Decimal(exact_fam.side) if exact_fam is not None else None,
            ),
        ):
            if lb_val is not None and lb_val > best_upper + Decimal("1e-12"):
                lower_above_upper_contradictions.append(
                    {
                        "n": n,
                        "lower_source": lb_name,
                        "lower": f"{lb_val:.12f}",
                        "upper": f"{best_upper:.12f}",
                    }
                )

        row: dict[str, Any] = {
            "n": n,
            "k": k,
            "c": deficit,
            "in_corpus": case is not None,
            "corpus_reported_ub": case.reported_ub_str if case is not None else None,
            "corpus_status": case.status if case is not None else None,
            "corpus_reported_status": case.reported_status if case is not None else None,
            "bh_side": bh.value_str if bh is not None else None,
            "bh_source_id": bh.source_id if bh is not None else None,
            "bh_assurance": bh.assurance if bh is not None else None,
            "bh_partition": bh_partition,
            "goebel_form": g_form.text(),
            "goebel_family": g_form.family,
            "goebel_from_count": g_form.count,
            "goebel_side_decimal": f"{g_dec:.15f}",
            "goebel_beats_grid": g_beats_grid,
            "friedman_offcentre_form": off_form.text() if off_form is not None else None,
            "friedman_offcentre_from_count": off_form.count if off_form is not None else None,
            "friedman_offcentre_side_decimal": (
                f"{off_dec:.15f}" if off_dec is not None else None
            ),
            "friedman_offcentre_beats_grid": off_beats_grid,
            "friedman_offcentre_beats_goebel": off_beats_goebel,
            "exact_family": exact_fam.theorem_id if exact_fam is not None else None,
            "exact_family_status": exact_fam.status if exact_fam is not None else None,
            "t083_lower_bound": f"{t083_val:.12f}" if t083_val is not None else None,
            "t180_applicable": t180_applicable,
            "t180_lower_bound": (
                str(t180_val.quantize(Decimal("1e-12"), rounding=ROUND_FLOOR))
                if t180_val is not None
                else None
            ),
            "t180_interval": t180_iv,
        }
        per_n.append(row)
        per_n_map[n] = row

    monotonicity = check_bh_monotonicity(bh_current)

    corpus_summary = {
        "count": len(cases),
        "n_min": min(cases) if cases else None,
        "n_max": max(cases) if cases else None,
        "by_status": dict(sorted(Counter(c.status for c in cases.values()).items())),
        "by_reported_status": dict(
            sorted(Counter(c.reported_status for c in cases.values()).items())
        ),
        "with_exact_form": sum(1 for c in cases.values() if c.reported_ub_exact_form),
        "with_minimal_polynomial": sum(
            1 for c in cases.values() if c.reported_ub_minimal_polynomial
        ),
        "with_algebraic_degree": sum(
            1 for c in cases.values() if c.reported_ub_algebraic_degree is not None
        ),
    }

    evand_result: dict[str, Any] | None = None
    evand_cells: Mapping[int, Mapping[str, Any]] | None = None
    if evand_root is not None:
        raw_evand = _audit_evand(
            evand_root, cases, bh_current, per_n_map, n_max=n_max, tie_tol=tie_tol
        )
        evand_cells = raw_evand.pop("cells_by_n")
        evand_result = raw_evand

    bands = _compute_band_summaries(
        per_n_map, bh_current, evand_cells, n_max=n_max, tie_tol=tie_tol
    )

    verified_exact_bh = sum(
        exact_family_counts_bh[tid] for tid in ("trivial-k2", "T-084", "T-086", "T-064")
    )
    reported_exact_bh = sum(exact_family_counts_bh[tid] for tid in ("T-081", "T-298"))

    return {
        "range": {"n_min": 1, "corpus_horizon": CORPUS_HORIZON, "n_max": n_max},
        "corpus": corpus_summary,
        "beyond_horizon": bh_meta,
        "partition_325_1024": {
            "total": max(0, n_max - CORPUS_HORIZON),
            "counts": dict(sorted(partition_counts.items())),
            "exact_k2_minus_0_5_total": verified_exact_bh + reported_exact_bh,
            "exact_k2_minus_0_5_verified": verified_exact_bh,
            "exact_k2_minus_0_5_reported": reported_exact_bh,
            "bh_in_exact_k2_minus_0_5": bh_in_exact_k2_minus_0_5,
            "bh_ge_grid": bh_ge_grid,
            "bh_beaten_by_goebel": bh_beaten_by_goebel,
            "bh_beaten_by_friedman_offcentre": bh_beaten_by_friedman,
        },
        "bh_monotonicity": monotonicity,
        "universal_lower_bounds": {
            "exact_families_1_to_nmax": dict(sorted(exact_family_counts_all.items())),
            "exact_families_325_to_nmax": dict(sorted(exact_family_counts_bh.items())),
            "t083_applicable_325_to_nmax": t083_applicable_bh,
            "t180_intervals_loaded": t180_intervals is not None,
            "t180_interval_count": len(t180_intervals) if t180_intervals is not None else 0,
            "t180_applicable_325_to_nmax": t180_applicable_bh,
            "t180_beats_t083_325_to_nmax": t180_beats_t083_bh,
            "t180_equals_grid_325_to_nmax": t180_equals_grid_bh,
            "lower_above_upper_contradictions": lower_above_upper_contradictions,
        },
        "bands": bands,
        "evand": evand_result,
        "per_n": per_n,
    }


def format_summary(report: Mapping[str, Any]) -> str:
    """Format a concise human-readable terminal summary of the audit report."""
    rng = report["range"]
    corpus = report["corpus"]
    bh = report["beyond_horizon"]
    part = report["partition_325_1024"]
    mono = report["bh_monotonicity"]
    ulb = report["universal_lower_bounds"]
    pcounts = part["counts"]

    lines = [
        (
            f"Square-packing source audit: n = {rng['n_min']}..{rng['n_max']} "
            f"(corpus 1..{rng['corpus_horizon']}, "
            f"beyond-horizon {rng['corpus_horizon'] + 1}..{rng['n_max']})"
        ),
        (
            f"  Corpus cases: {corpus['count']} "
            f"(status={corpus['by_status']}, reported_status={corpus['by_reported_status']})"
        ),
        (
            f"  Beyond-horizon rows: {bh['total_rows_in_range']} total, "
            f"{bh['current_count']} current "
            f"(assurance={bh['current_by_assurance']}, dispositions={bh['by_disposition']})"
        ),
        (
            f"  Partition 325..{rng['n_max']} ({part['total']} counts): "
            f"current_bh={pcounts.get('current_bh', 0)}, "
            f"exact_k2_0..5={part['exact_k2_minus_0_5_total']} "
            f"(verified={part['exact_k2_minus_0_5_verified']}, "
            f"reported={part['exact_k2_minus_0_5_reported']}), "
            f"friedman_offcentre_only={pcounts.get('friedman_offcentre_only', 0)}, "
            f"goebel_only={pcounts.get('goebel_only', 0)}, "
            f"grid_only={pcounts.get('grid_only', 0)}"
        ),
        (
            f"  BH vs classical: >=Goebel={len(part['bh_beaten_by_goebel'])}, "
            f">=Friedman off-centre={len(part['bh_beaten_by_friedman_offcentre'])}, "
            f"in k^2-0..5={len(part['bh_in_exact_k2_minus_0_5'])}"
        ),
        (
            f"  BH monotonicity: {mono['violation_count']} violations "
            f"(nontrivial={mono['nontrivial_count']}, "
            f"rounding-level={mono['rounding_level_count']})"
        ),
        (
            f"  Universal lower bounds (325..{rng['n_max']}): "
            f"T-083={ulb['t083_applicable_325_to_nmax']}, "
            f"T-180 loaded={ulb['t180_intervals_loaded']} "
            f"(beats T-083={ulb['t180_beats_t083_325_to_nmax']}, "
            f"reaches grid={ulb['t180_equals_grid_325_to_nmax']}), "
            f"lb>ub contradictions={len(ulb['lower_above_upper_contradictions'])}"
        ),
    ]

    ev = report.get("evand")
    if isinstance(ev, Mapping):
        h2h = ev["head_to_head_325_1024"]
        fb = ev["frontier_bin"]
        below = ev["below_horizon_parity"]
        lb = below["lower_bounds_json"]
        ef = below["exact_forms_parity"]
        lines.extend(
            [
                (
                    f"  evand checkout: {ev['evand_root']} "
                    f"(frontier cells={ev['frontier_cells_total']}, "
                    f"built={ev['frontier_meta'].get('built')})"
                ),
                (
                    f"  frontier.bin: valid={fb['valid']} "
                    f"(bytes={fb.get('actual_bytes')}, squares={fb.get('squares')}, "
                    f"packed_cells={fb.get('packed_cells')}, "
                    f"non_finite={fb.get('non_finite_floats')})"
                ),
                (
                    f"  evand vs BH (325..{rng['n_max']}, tol={h2h['tie_tol']}): "
                    f"new={h2h['new_count']} ({h2h['new_subcategory_counts']}), "
                    f"improved={h2h['improved_count']}, tie={h2h['tie_count']}, "
                    f"bh_better={h2h['bh_better_count']}, "
                    f"claim_only={h2h['claim_only_count']}, "
                    f"behind={h2h['behind_count']}, non_grid={h2h['non_grid_packings_total']}"
                ),
                (
                    f"  evand n<=324 parity: frontier={below['frontier_le_324']['counts']} "
                    f"(behind={below['frontier_le_324']['behind_claims_count']}), "
                    f"index diffs={below['index_json'].get('diffs_vs_repo_ub_count')}, "
                    f"lb vs reported={lb.get('vs_reported_lower_bound')}, "
                    f"lb vs verified={lb.get('vs_verified_lower_bound')}"
                ),
            ]
        )
        if "exact_forms" in ef:
            ef_m = ef["exact_forms"]
            lines.append(
                f"  evand exact_forms.json: {ef_m['by_status']}, "
                f"matches_current={ef_m['exact_matching_current_repo_side']}, "
                f"actionable_missing={len(ef_m['actionable_repo_missing_exact'])}"
            )
        if "cur" in ef:
            cur_m = ef["cur"]
            lines.append(
                f"  evand search/exact/cur: total={cur_m['total']}, "
                f"matches_current={cur_m['matching_current_repo_side']}, "
                f"missing={len(cur_m['actionable_repo_missing_exact'])}, "
                f"rational_only={len(cur_m['actionable_repo_rational_only'])}"
            )
    return "\n".join(lines)


def render_markdown(report: Mapping[str, Any]) -> str:
    """Render a structured Markdown summary from the audit report."""
    rng = report["range"]
    part = report["partition_325_1024"]
    mono = report["bh_monotonicity"]
    pcounts = part["counts"]
    ev = report.get("evand")

    lines = [
        f"# Source Audit Summary: $n = {rng['n_min']}\\ldots{rng['n_max']}$",
        "",
        "## Partition of $n = 325\\ldots1024$",
        "",
        "| Category | Count |",
        "| --- | ---: |",
        f"| Current `beyond_horizon_claims` | {pcounts.get('current_bh', 0)} |",
        (
            f"| Exact $k^2 - 0\\ldots3$ (verified families) "
            f"| {part['exact_k2_minus_0_5_verified']} |"
        ),
        (f"| Exact $k^2 - 4, 5$ (reported families) | {part['exact_k2_minus_0_5_reported']} |"),
        f"| Friedman off-centre only | {pcounts.get('friedman_offcentre_only', 0)} |",
        f"| Göbel families only | {pcounts.get('goebel_only', 0)} |",
        f"| Grid only (open) | {pcounts.get('grid_only', 0)} |",
        f"| **Total** | **{part['total']}** |",
        "",
        "## Per-Band Breakdown ($k = 19\\ldots32$)",
        "",
    ]

    if isinstance(ev, Mapping):
        lines.extend(
            [
                (
                    "| $k$ | Range | Total | BH | Exact $k^2-0\\ldots5$ | Off-centre "
                    "| Göbel | Grid | evand New | evand Improved | Tie | Claim-Only "
                    "| Behind | evand Grid |"
                ),
                (
                    "| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: "
                    "| ---: | ---: | ---: | ---: | ---: | ---: |"
                ),
            ]
        )
        lines.extend(
            f"| {band['k']} | `{band['n_min']}..{band['n_max']}` | {band['total']} | "
            f"{band['current_bh']} | {band['exact_k2_minus_0_5']} | "
            f"{band['friedman_offcentre_only']} | {band['goebel_only']} | "
            f"{band['grid_only']} | {band['evand_new']} | {band['evand_improved']} | "
            f"{band['evand_tie']} | {band['evand_claim_only']} | "
            f"{band['evand_behind']} | {band['evand_grid']} |"
            for band in report["bands"]
        )
    else:
        lines.extend(
            [
                (
                    "| $k$ | Range | Total | BH | Exact $k^2-0\\ldots5$ "
                    "| Off-centre | Göbel | Grid |"
                ),
                "| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
            ]
        )
        lines.extend(
            f"| {band['k']} | `{band['n_min']}..{band['n_max']}` | {band['total']} | "
            f"{band['current_bh']} | {band['exact_k2_minus_0_5']} | "
            f"{band['friedman_offcentre_only']} | {band['goebel_only']} | "
            f"{band['grid_only']} |"
            for band in report["bands"]
        )

    lines.extend(
        [
            "",
            f"## Current Beyond-Horizon Monotonicity Violations ({mono['violation_count']})",
            "",
            (
                "| $n$ | BH Side | Source | Witness $n'$ | Witness Side "
                "| Witness Source | $\\Delta$ |"
            ),
            "| ---: | ---: | --- | ---: | ---: | --- | ---: |",
        ]
    )
    lines.extend(
        f"| {v['n']} | `{v['side']}` | `{v['source_id']}` | {v['witness_n']} | "
        f"`{v['witness_side']}` | `{v['witness_source_id']}` | `{v['delta']:.3e}` |"
        for v in mono["violations"]
    )

    if isinstance(ev, Mapping):
        h2h = ev["head_to_head_325_1024"]
        lines.extend(
            [
                "",
                "## Upstream Attribution of Non-Grid Packings in `evand` ($325\\ldots1024$)",
                "",
                "| Count | Author | Source Category | URL |",
                "| ---: | --- | --- | --- |",
            ]
        )
        lines.extend(
            f"| {item['count']} | {item['who'] or '*(unspecified)*'} | "
            f"{item['src'] or '*(unspecified)*'} | {item['url'] or '*(none)*'} |"
            for item in h2h["upstream_breakdown"]
        )

    return "\n".join(lines) + "\n"


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Audit square-packing sources across n = 1..1024."
    )
    parser.add_argument(
        "--packing-root",
        type=Path,
        default=ROOT,
        help="Path to the packing/ root directory (default: repo packing/).",
    )
    parser.add_argument(
        "--evand-root",
        type=Path,
        default=None,
        help="Optional path to a local evand/square-packing checkout.",
    )
    parser.add_argument(
        "--n-max",
        type=int,
        default=DEFAULT_N_MAX,
        help=f"Maximum n to audit (default: {DEFAULT_N_MAX}).",
    )
    parser.add_argument(
        "--json-out",
        type=Path,
        default=None,
        help="Optional path to write the full JSON report atomically.",
    )
    parser.add_argument(
        "--md-out",
        type=Path,
        default=None,
        help="Optional path to write a Markdown summary table atomically.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point for `devtools.audit_n1024_sources`."""
    args = _build_parser().parse_args(argv)
    evand_root: Path | None = args.evand_root
    if evand_root is not None and not evand_root.is_absolute():
        # Resolve relative paths against CWD first, falling back to repository root.
        cwd_candidate = Path.cwd() / evand_root
        evand_root = cwd_candidate if cwd_candidate.exists() else REPO / evand_root

    report = run_audit(
        packing_root=args.packing_root,
        evand_root=evand_root,
        n_max=args.n_max,
    )
    if args.json_out is not None:
        with atomic_output_file(args.json_out, make_parents=True) as tmp_path:
            Path(tmp_path).write_text(
                json.dumps(report, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
    if args.md_out is not None:
        with atomic_output_file(args.md_out, make_parents=True) as tmp_path:
            Path(tmp_path).write_text(render_markdown(report), encoding="utf-8")

    print(format_summary(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
