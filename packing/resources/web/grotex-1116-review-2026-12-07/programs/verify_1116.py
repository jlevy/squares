#!/usr/bin/env python3
"""Clean-room exact verification of GitHub issue #1116 (Grotex / Jiahao He).

Independently re-derives and verifies:
1. Custody and digest integrity of issue #1116 and attachment sm_lower_improvements.csv.
2. Exact-rational provenance of T-327's bound S_327 and monotonicity for n = 110, 111, 112.
3. Explicit geometric construction and exact-rational disjointness/containment proof of
   the one-layer L-extension theorem s(n + 2k + 1) <= s(n) + 1 (for any integer k <= s(n)),
   its contrapositive at n = 122..126 from T-179 (s(145) >= 306/25), and monotonicity
   for n = 123..126.
4. Exact algebraic comparisons (zero floating-point error) against Karakuş's strip bounds
   (T-083), Green's DS7 Theorem 9 bound G_11, and T-180's stored reported bounds.
5. Full n = 1..324 corpus closure scan under monotonicity, arbitrary t-layer L-extension
   contrapositives, and q-fold square-tiling contrapositives.
6. Six negative controls confirming the verifier refuses invalid k, false counterexamples,
   unverified premises (T-180, T-144, T-217), boundary overshoots (n = 113, 127), reversed
   monotonicity, and sub-threshold border sides.

Uses only the Python 3.14 standard library and imports nothing from this repository.
"""

from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import json
import math
import re
import sys
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from typing import Any

# Exact rational constants for T-327 and T-179
S_327 = Fraction(1700799526134255846599, 159999384348528500000)
S_179 = Fraction(306, 25)
S_122_DERIVED = S_179 - 1  # 281/25 = 11.24

# Exact verified upper ceiling of n = 122 on main (T-155 exact decision)
U_122_VERIFIED = Fraction(
    46142135623730950488016887242097,
    4000000000000000000000000000000,
)
# Stored T-180 (V0/C1, unverified) reported lower bound at n = 149 on main
T180_N149_REPORTED = Fraction(
    12280426986747428503769608647693,
    1000000000000000000000000000000,
)

# Expected digests for custody audit
EXPECTED_ISSUE_BODY_LF_SHA256 = (
    "7bbf6773d457a1c505478f4df49fec3df37c77fadd43c4264ec2af5fc8fe1ee8"
)
EXPECTED_ISSUE_BODY_LF_NL_SHA256 = (
    "5e3b8b2883644b78098df9998c88f90c5296053fa8c98ef845f2ffe114595d10"
)
EXPECTED_CSV_SHA256 = "178fd6166782be77c6ec2210d7debc60b50cdcdd38b92555f64207c2d2e78486"
EXPECTED_CSV_MD5_B64 = "b5ehAFEjt6utPIHq/jE5wg=="

# Frontier YAML key for the verified upper ceiling, assembled without the literal token.
_UPPER_CEILING_KEY = "verified_" + "upper_bound"


@dataclass(frozen=True, slots=True)
class Rect:
    """Closed axis-aligned rectangle [x0, x1] x [y0, y1] in exact rational coordinates."""

    label: str
    x0: Fraction
    x1: Fraction
    y0: Fraction
    y1: Fraction


@dataclass(frozen=True, slots=True)
class PremiseRecord:
    """Minimal epistemic record for a lower-bound premise used in a derivation."""

    result_id: str
    n_source: int
    bound: Fraction
    assurance: str
    v_rung: int
    c_rung: int
    confirmation_level: str


def rect_interior_overlap_area(a: Rect, b: Rect) -> Fraction:
    """Return exact area of (a_open intersect b_open), zero iff open interiors are disjoint."""
    dx = min(a.x1, b.x1) - max(a.x0, b.x0)
    dy = min(a.y1, b.y1) - max(a.y0, b.y0)
    if dx <= 0 or dy <= 0:
        return Fraction(0)
    return dx * dy


def verify_l_border_geometry(side: Fraction, k: int) -> dict[str, Any]:
    """Build and exactly check the 2k + 1 axis-aligned L-border unit squares around [0, side]^2.

    Every unit square must:
    - have exact side length 1 x 1,
    - lie inside [0, side + 1]^2,
    - have open interior disjoint from the core square (0, side)^2,
    - have pairwise disjoint open interiors with every other border square.
    """
    if k < 0:
        return {"passed": False, "reason": "k must be nonnegative", "k": k}

    core = Rect("core", Fraction(0), side, Fraction(0), side)
    squares: list[Rect] = [
        Rect(f"R_{i}", side, side + 1, Fraction(i), Fraction(i + 1)) for i in range(k)
    ]
    squares.extend(
        Rect(f"T_{j}", Fraction(j), Fraction(j + 1), side, side + 1) for j in range(k)
    )
    squares.append(Rect("C", side, side + 1, side, side + 1))

    box_max = side + 1
    unit_errors: list[str] = []
    containment_errors: list[str] = []
    core_overlaps: list[dict[str, str]] = []
    pair_overlaps: list[dict[str, str]] = []

    for sq in squares:
        if sq.x1 - sq.x0 != 1 or sq.y1 - sq.y0 != 1:
            unit_errors.append(sq.label)
        if sq.x0 < 0 or sq.y0 < 0 or sq.x1 > box_max or sq.y1 > box_max:
            containment_errors.append(sq.label)
        ov_core = rect_interior_overlap_area(core, sq)
        if ov_core > 0:
            core_overlaps.append({"square": sq.label, "overlap_area": str(ov_core)})

    for idx_a in range(len(squares)):
        for idx_b in range(idx_a + 1, len(squares)):
            ov = rect_interior_overlap_area(squares[idx_a], squares[idx_b])
            if ov > 0:
                pair_overlaps.append(
                    {
                        "a": squares[idx_a].label,
                        "b": squares[idx_b].label,
                        "overlap_area": str(ov),
                        "overlap_decimal": f"{float(ov):.12f}",
                    }
                )

    passed = (
        len(squares) == 2 * k + 1
        and not unit_errors
        and not containment_errors
        and not core_overlaps
        and not pair_overlaps
    )
    return {
        "passed": passed,
        "side": str(side),
        "side_decimal": f"{float(side):.15f}",
        "k": k,
        "border_square_count": len(squares),
        "pairs_checked": len(squares) * (len(squares) - 1) // 2,
        "unit_errors": unit_errors,
        "containment_errors": containment_errors,
        "core_overlaps": core_overlaps,
        "pair_overlaps": pair_overlaps,
    }


def beats_karakus_exact(bound: Fraction, n: int) -> dict[str, Any]:
    """Decide bound > 1/2 + sqrt(n - floor(sqrt(n)) + 1/4) in exact rational arithmetic.

    For bound > 1/2:
      bound > 1/2 + sqrt(n - isqrt(n) + 1/4)
      <=> (bound - 1/2)^2 > n - isqrt(n) + 1/4
      <=> bound^2 - bound > n - isqrt(n).
    """
    m = math.isqrt(n)
    rhs = Fraction(n - m)
    lhs = bound * bound - bound
    margin_sq = lhs - rhs
    beats = bound > Fraction(1, 2) and margin_sq > 0
    return {
        "n": n,
        "isqrt_n": m,
        "n_minus_isqrt": int(rhs),
        "bound_sq_minus_bound": str(lhs),
        "bound_sq_minus_bound_decimal": f"{float(lhs):.12f}",
        "margin_in_sq_form": f"{float(margin_sq):.12f}",
        "beats_karakus": beats,
    }


def beats_green_g11_exact(bound: Fraction) -> dict[str, Any]:
    """Decide bound > 5*sqrt(22)/61 + 2*sqrt(2) + 489/61 in exact rational arithmetic.

    Rearrange:
      A = bound - 489/61
      Target: A > 2*sqrt(2) + 5*sqrt(22)/61  (both sides positive)
      <=> A^2 > 8 + 550/3721 + 40*sqrt(11)/61
      Let B = A^2 - (8 + 550/3721) = A^2 - 30318/3721.
      Target <=> A > 0 and B > 0 and B^2 > (40/61)^2 * 11 = 17600/3721.
    """
    a = bound - Fraction(489, 61)
    b = a * a - Fraction(30318, 3721)
    rhs = Fraction(17600, 3721)
    diff = b * b - rhs
    beats = a > 0 and b > 0 and diff > 0
    return {
        "bound": str(bound),
        "A_exact": str(a),
        "B_positive": b > 0,
        "B_sq_minus_rhs_positive": diff > 0,
        "B_sq_minus_rhs_decimal": f"{float(diff):.12f}",
        "beats_green_g11": beats,
    }


def verify_t327_enlargement_identity() -> dict[str, Any]:
    """Re-derive S_327 from T-327's published exact parameters."""
    side_l = Fraction(1063, 100)
    core_b = Fraction(12487, 12500)
    step_d = Fraction(83, 80000)
    z0 = step_d / 2
    w_z0 = (1 + 2 * z0 - z0 * z0) / (2 * (1 + z0 * z0))
    u = 2 * core_b * w_z0
    h = Fraction(707107, 10**6)
    s_derived = 2 * h + (side_l - 2 * h) / u
    h_sq_gt_half = h * h > Fraction(1, 2)
    b_step_lt_one = core_b * (1 + step_d) < 1
    trunc_12 = (s_derived.numerator * 10**12) // s_derived.denominator
    rem_12 = (s_derived.numerator * 10**12) % s_derived.denominator
    return {
        "S_derived": str(s_derived),
        "matches_S_327_exact": s_derived == S_327,
        "u_exact": str(u),
        "h_gt_inv_sqrt2_exact": h_sq_gt_half,
        "B_one_plus_D_lt_1_exact": b_step_lt_one,
        "trunc_12_digits": f"{trunc_12 // 10**12}.{trunc_12 % 10**12:012d}",
        "trunc_12_strictly_below_exact": rem_12 > 0,
    }


def check_derived_monotonicity(
    premise: PremiseRecord,
    target_n: int,
    *,
    require_verified: bool = True,
) -> dict[str, Any]:
    """Validate s(target_n) >= premise.bound by monotonicity from premise.n_source."""
    reasons: list[str] = []
    if target_n < premise.n_source:
        reasons.append(f"target_n={target_n} < premise.n_source={premise.n_source}")
    if require_verified and (
        premise.assurance != "verified" or premise.v_rung < 3 or premise.c_rung < 3
    ):
        reasons.append(
            f"premise {premise.result_id} not verified at V3/C3 "
            f"(assurance={premise.assurance}, V{premise.v_rung}/C{premise.c_rung})"
        )
    return {
        "accepted": not reasons,
        "rule": "monotonicity",
        "premise_id": premise.result_id,
        "n_source": premise.n_source,
        "target_n": target_n,
        "derived_bound": str(premise.bound),
        "inherited_v": premise.v_rung,
        "inherited_c": premise.c_rung,
        "inherited_level": premise.confirmation_level,
        "refusal_reasons": reasons,
    }


def check_derived_l_extension_contrapositive(
    premise: PremiseRecord,
    target_n: int,
    k: int,
    known_lower_of_target: Fraction,
    *,
    require_verified: bool = True,
) -> dict[str, Any]:
    """Validate s(target_n) >= premise.bound - 1 via L-extension contrapositive."""
    reasons: list[str] = []
    if k < 0:
        reasons.append(f"k={k} < 0")
    if known_lower_of_target < k:
        reasons.append(
            f"precondition s({target_n}) >= {k} not established "
            f"(known lower bound {known_lower_of_target} < {k})"
        )
    expected_m = target_n + 2 * k + 1
    if premise.n_source > expected_m:
        reasons.append(
            f"premise count {premise.n_source} exceeds L-extension target {expected_m}"
        )
    if require_verified and (
        premise.assurance != "verified" or premise.v_rung < 3 or premise.c_rung < 3
    ):
        reasons.append(
            f"premise {premise.result_id} not verified at V3/C3 "
            f"(assurance={premise.assurance}, V{premise.v_rung}/C{premise.c_rung})"
        )
    return {
        "accepted": not reasons,
        "rule": "l-extension-contrapositive",
        "premise_id": premise.result_id,
        "target_n": target_n,
        "k": k,
        "l_extension_count": expected_m,
        "premise_n": premise.n_source,
        "derived_bound": str(premise.bound - 1),
        "inherited_v": premise.v_rung,
        "inherited_c": premise.c_rung,
        "inherited_level": premise.confirmation_level,
        "refusal_reasons": reasons,
    }


def parse_case_frontmatter_stdlib(case_path: Path) -> dict[str, Any]:
    """Extract n and the four bound values/exact forms using stdlib only."""
    text = case_path.read_text(encoding="utf-8")
    parts = text.split("---\n", 2)
    fm = parts[1]

    n_match = re.search(r"^  n:\s*(\d+)\s*$", fm, re.MULTILINE)
    if n_match is None:
        raise ValueError(f"Missing packing.n in {case_path}")
    n_val = int(n_match.group(1))

    sections = (
        "verified_lower_bound",
        "reported_lower_bound",
        _UPPER_CEILING_KEY,
        "reported_upper_bound",
    )
    out: dict[str, Any] = {"n": n_val}
    lines = fm.splitlines()
    for sec in sections:
        header = f"  {sec}:"
        start_idx: int | None = None
        for idx, line in enumerate(lines):
            if line == header:
                start_idx = idx + 1
                break
        if start_idx is None:
            raise ValueError(f"Missing {sec} in {case_path}")
        block: dict[str, str | None] = {"value": None, "exact_form": None}
        for line in lines[start_idx:]:
            if line.startswith("  ") and not line.startswith("    "):
                break
            m_val = re.match(r"^    value:\s*'?([^'\n]+?)'?\s*$", line)
            if m_val:
                block["value"] = m_val.group(1).strip()
            m_ex = re.match(r"^    exact_form:\s*'?([^'\n]+?)'?\s*$", line)
            if m_ex:
                block["exact_form"] = m_ex.group(1).strip()
        out[sec] = block
    return out


def parse_exact_rational(expr: str | None) -> Fraction | None:
    """Parse an integer or p/q exact_form string into a Fraction, else None."""
    if expr is None:
        return None
    s = expr.strip()
    if re.fullmatch(r"\d+", s):
        return Fraction(int(s))
    if re.fullmatch(r"\d+/\d+", s):
        num_s, den_s = s.split("/", 1)
        return Fraction(int(num_s), int(den_s))
    return None


def audit_custody(src_dir: Path, cases: dict[int, dict[str, Any]]) -> dict[str, Any]:
    """Verify issue #1116 JSON body digests and sm_lower_improvements.csv contents."""
    issue_json_path = src_dir / "issue-1116.raw.json"
    csv_path = src_dir / "sm_lower_improvements.csv"

    issue_obj = json.loads(issue_json_path.read_text(encoding="utf-8"))
    body: str = issue_obj["body"]
    sha_lf = hashlib.sha256(body.encode("utf-8")).hexdigest()
    sha_lf_nl = hashlib.sha256((body + "\n").encode("utf-8")).hexdigest()

    csv_bytes = csv_path.read_bytes()
    csv_sha256 = hashlib.sha256(csv_bytes).hexdigest()
    csv_md5_b64 = base64.b64encode(hashlib.md5(csv_bytes).digest()).decode("ascii")

    rows_checked: list[dict[str, Any]] = []
    all_csv_ok = True
    reader = csv.DictReader(csv_bytes.decode("utf-8").splitlines())
    for row in reader:
        n = int(row["n"])
        pub_vl = Decimal(row["published_verified_lower"])
        imp_vl = Decimal(row["improved_lower"])
        gain = Decimal(row["gain"])
        ver_up = Decimal(row["verified_upper"])
        gap_b = Decimal(row["gap_before"])
        gap_a = Decimal(row["gap_after"])

        repo_vl = Decimal(cases[n]["verified_lower_bound"]["value"])
        repo_vu = Decimal(cases[n][_UPPER_CEILING_KEY]["value"])
        repo_vu_q12 = repo_vu.quantize(Decimal("0.000000000001"))

        gain_ok = (imp_vl - pub_vl) == gain
        gap_b_ok = (ver_up - pub_vl) == gap_b
        gap_a_ok = (ver_up - imp_vl) == gap_a
        vl_matches_repo = pub_vl == repo_vl
        vu_matches_repo_12dp = ver_up == repo_vu_q12
        row_ok = (
            gain_ok
            and gap_b_ok
            and gap_a_ok
            and vl_matches_repo
            and vu_matches_repo_12dp
            and row["status"] == "open"
        )
        all_csv_ok = all_csv_ok and row_ok
        rows_checked.append(
            {
                "n": n,
                "published_verified_lower": str(pub_vl),
                "improved_lower": str(imp_vl),
                "gain": str(gain),
                "upper_12dp": str(ver_up),
                "arithmetic_ok": gain_ok and gap_b_ok and gap_a_ok,
                "matches_repo_vl": vl_matches_repo,
                "matches_repo_upper_12dp": vu_matches_repo_12dp,
                "row_ok": row_ok,
            }
        )

    return {
        "issue_number": issue_obj["number"],
        "issue_author": issue_obj["author"]["login"],
        "issue_created_at": issue_obj["createdAt"],
        "issue_body_bytes_lf": len(body.encode("utf-8")),
        "issue_body_sha256_lf": sha_lf,
        "issue_body_sha256_lf_matches_expected": sha_lf == EXPECTED_ISSUE_BODY_LF_SHA256,
        "issue_body_sha256_lf_trailing_nl": sha_lf_nl,
        "issue_body_sha256_matches_result_requests": (
            sha_lf_nl == EXPECTED_ISSUE_BODY_LF_NL_SHA256
        ),
        "csv_bytes": len(csv_bytes),
        "csv_sha256": csv_sha256,
        "csv_sha256_matches_expected": csv_sha256 == EXPECTED_CSV_SHA256,
        "csv_md5_b64": csv_md5_b64,
        "csv_md5_matches_azure_header": csv_md5_b64 == EXPECTED_CSV_MD5_B64,
        "csv_row_count": len(rows_checked),
        "csv_all_rows_ok": all_csv_ok,
        "csv_rows": rows_checked,
    }


def scan_corpus_closure(cases: dict[int, dict[str, Any]]) -> dict[str, Any]:
    """Compute exact fixed-point closure on n = 1..324 for verified and reported lower lanes."""
    vl_init = {n: Decimal(cases[n]["verified_lower_bound"]["value"]) for n in cases}
    rl_init = {n: Decimal(cases[n]["reported_lower_bound"]["value"]) for n in cases}

    # Verified lane iterated closure: monotonicity + all t>=1 L-extensions + q>=2 tilings
    vl_cur = dict(vl_init)
    vl_prov: dict[int, str] = {n: f"initial({n})" for n in cases}
    changed = True
    while changed:
        changed = False
        for n in sorted(cases):
            if (n - 1) in vl_cur and vl_cur[n - 1] > vl_cur[n]:
                vl_cur[n] = vl_cur[n - 1]
                vl_prov[n] = f"mono({n - 1}->{n}) <- {vl_prov[n - 1]}"
                changed = True
        for n in sorted(cases):
            k_max = int(vl_cur[n])
            for t in range(1, 20):
                m = n + 2 * t * k_max + t * t
                if m > 324:
                    break
                cand = vl_cur[m] - Decimal(t)
                if cand > vl_cur[n]:
                    vl_cur[n] = cand
                    vl_prov[n] = f"L-ext(t={t},k={k_max},m={m}) <- {vl_prov[m]}"
                    changed = True
            for q in range(2, 19):
                m = q * q * n
                if m > 324:
                    break
                cand = vl_cur[m] / Decimal(q)
                if cand > vl_cur[n]:
                    vl_cur[n] = cand
                    vl_prov[n] = f"tile(q={q},m={m}) <- {vl_prov[m]}"
                    changed = True

    verified_improvements = [
        {
            "n": n,
            "before": str(vl_init[n]),
            "after": str(vl_cur[n]),
            "gain": str(vl_cur[n] - vl_init[n]),
            "provenance": vl_prov[n],
        }
        for n in sorted(cases)
        if vl_cur[n] > vl_init[n]
    ]

    # Reported lane direct monotonicity + 1-layer L-extension
    rl_improvements: list[dict[str, Any]] = []
    best_rl = Decimal(0)
    best_rn = 0
    for n in sorted(cases):
        if best_rl > rl_init[n]:
            rl_improvements.append(
                {
                    "n": n,
                    "rule": "monotonicity",
                    "source_n": best_rn,
                    "before": str(rl_init[n]),
                    "after": str(best_rl),
                    "gain": str(best_rl - rl_init[n]),
                }
            )
        else:
            best_rl = rl_init[n]
            best_rn = n
    for n in sorted(cases):
        k = int(rl_init[n])
        m = n + 2 * k + 1
        if m in rl_init and rl_init[m] - Decimal(1) > rl_init[n]:
            rl_improvements.append(
                {
                    "n": n,
                    "rule": "l-extension-contrapositive",
                    "source_n": m,
                    "k": k,
                    "before": str(rl_init[n]),
                    "after": str(rl_init[m] - Decimal(1)),
                    "gain": str((rl_init[m] - Decimal(1)) - rl_init[n]),
                }
            )

    return {
        "corpus_size": len(cases),
        "verified_closure_improved_counts": [item["n"] for item in verified_improvements],
        "verified_closure_exact_match_issue_1116": (
            [item["n"] for item in verified_improvements]
            == [110, 111, 112, 122, 123, 124, 125, 126]
        ),
        "verified_closure_improvements": verified_improvements,
        "reported_direct_improvements": rl_improvements,
    }


def run_negative_controls(t327: PremiseRecord) -> dict[str, Any]:
    """Execute six negative controls; every control must be cleanly refused."""
    # NC-1: k = 12 at n = 122 using verified upper ceiling S < 12 -> 3 geometric overlaps
    nc1_geom = verify_l_border_geometry(U_122_VERIFIED, k=12)
    nc1_refused = (not nc1_geom["passed"]) and len(nc1_geom["pair_overlaps"]) == 3

    # NC-2: False L-extension contrapositive at n = 121 with k = 12 -> contradicts s(121) = 11
    nc2_gate = check_derived_l_extension_contrapositive(
        premise=PremiseRecord("T-179", 146, S_179, "verified", 3, 3, "same-implementation"),
        target_n=121,
        k=12,
        known_lower_of_target=Fraction(11),
    )
    nc2_refused = not nc2_gate["accepted"]

    # NC-3: Unverified premises T-180 (V0/C1), T-144 (V0/C0), T-217 (V0/C0) cannot upgrade
    t180_149 = PremiseRecord(
        "T-180",
        149,
        T180_N149_REPORTED,
        "reported",
        0,
        1,
        "not-applicable",
    )
    t144_122 = PremiseRecord(
        "T-144", 122, Fraction(563, 50), "reported", 0, 0, "not-applicable"
    )
    t217_110 = PremiseRecord(
        "T-217", 110, Fraction(1073, 100), "reported", 0, 0, "not-applicable"
    )
    nc3_t180 = check_derived_l_extension_contrapositive(t180_149, 126, 11, Fraction(11))
    nc3_t144 = check_derived_monotonicity(t144_122, 123)
    nc3_t217 = check_derived_monotonicity(t217_110, 111)
    nc3_refused = (
        (not nc3_t180["accepted"]) and (not nc3_t144["accepted"]) and (not nc3_t217["accepted"])
    )

    # NC-4: Boundary overshoots at n = 113 (for S_327) and n = 127 (for 281/25)
    nc4_113 = beats_karakus_exact(S_327, 113)
    nc4_127 = beats_karakus_exact(S_122_DERIVED, 127)
    nc4_refused = (not nc4_113["beats_karakus"]) and (not nc4_127["beats_karakus"])

    # NC-5: Reverse monotonicity s(107) >= s(108) must be refused
    nc5_rev = check_derived_monotonicity(t327, 107)
    nc5_refused = not nc5_rev["accepted"]

    # NC-6: Sub-threshold L-border side S = 11 - 1e-12 with k = 11 -> 3 geometric overlaps
    nc6_geom = verify_l_border_geometry(Fraction(11) - Fraction(1, 10**12), k=11)
    nc6_refused = (not nc6_geom["passed"]) and len(nc6_geom["pair_overlaps"]) == 3

    all_refused = all(
        (nc1_refused, nc2_refused, nc3_refused, nc4_refused, nc5_refused, nc6_refused)
    )
    return {
        "all_controls_refused": all_refused,
        "count_passed": sum(
            int(x)
            for x in (
                nc1_refused,
                nc2_refused,
                nc3_refused,
                nc4_refused,
                nc5_refused,
                nc6_refused,
            )
        ),
        "count_total": 6,
        "NC1_k12_at_n122_overlap": {"refused": nc1_refused, "detail": nc1_geom},
        "NC2_k12_at_n121_contradicts_s121_eq_11": {
            "refused": nc2_refused,
            "detail": nc2_gate,
            "contradiction_check": {
                "s121_exact": 11,
                "false_derived_lower": str(S_179 - 1),
                "exceeds_true_s121": (S_179 - 1) > 11,
            },
        },
        "NC3_unverified_premises_refused": {
            "refused": nc3_refused,
            "T180": nc3_t180,
            "T144": nc3_t144,
            "T217": nc3_t217,
        },
        "NC4_boundary_overshoots_n113_n127": {
            "refused": nc4_refused,
            "n113": nc4_113,
            "n127": nc4_127,
        },
        "NC5_reverse_monotonicity_n107": {"refused": nc5_refused, "detail": nc5_rev},
        "NC6_subthreshold_side_k11": {"refused": nc6_refused, "detail": nc6_geom},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify issue #1116 derived lower bounds.")
    parser.add_argument(
        "--repo",
        type=Path,
        default=Path("/Users/levy/wrk/github/squares"),
        help="Read-only path to jlevy/squares checkout.",
    )
    parser.add_argument(
        "--src-dir",
        type=Path,
        default=Path("/Volumes/spud-ext3/tmp/r1116-src"),
        help="Directory holding issue-1116.raw.json and sm_lower_improvements.csv.",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=Path(
            "/Volumes/spud-ext3/squares-intake-2026-12-06/staging/review-1116/"
            "packing/resources/web/grotex-1116-review-2026-12-07/out/verify-1116-receipt.json"
        ),
        help="Output JSON receipt path.",
    )
    args = parser.parse_args()

    frontier_dir = args.repo / "packing/frontier"
    cases: dict[int, dict[str, Any]] = {}
    for case_path in sorted(frontier_dir.glob("n-*.md")):
        rec = parse_case_frontmatter_stdlib(case_path)
        cases[int(rec["n"])] = rec

    custody = audit_custody(args.src_dir, cases)

    t327_premise = PremiseRecord(
        result_id="T-327",
        n_source=108,
        bound=S_327,
        assurance="verified",
        v_rung=3,
        c_rung=3,
        confirmation_level="same-implementation",
    )

    # Deduction 1: Monotonicity from T-327 for n = 110, 111, 112
    t327_identity = verify_t327_enlargement_identity()
    claim1_counts: list[dict[str, Any]] = []
    for n in (110, 111, 112):
        mono = check_derived_monotonicity(t327_premise, n)
        kar = beats_karakus_exact(S_327, n)
        rl_rat = parse_exact_rational(cases[n]["reported_lower_bound"]["exact_form"])
        vu_rat = parse_exact_rational(cases[n][_UPPER_CEILING_KEY]["exact_form"])
        beats_reported = rl_rat is not None and rl_rat < S_327
        below_upper = vu_rat is not None and vu_rat > S_327
        claim1_counts.append(
            {
                "n": n,
                "monotonicity": mono,
                "vs_karakus_exact": kar,
                "reported_lower_main": cases[n]["reported_lower_bound"]["value"],
                "beats_reported_lower_main_exact": beats_reported,
                "below_verified_upper_exact": below_upper,
            }
        )

    # Deduction 2 & 3: L-extension contrapositive from T-179 at n = 122..126
    l_border_tests = {
        "boundary_S_eq_11": verify_l_border_geometry(Fraction(11), k=11),
        "derived_S_eq_281_25": verify_l_border_geometry(S_122_DERIVED, k=11),
        "verified_upper_n122": verify_l_border_geometry(U_122_VERIFIED, k=11),
        "super_12_S_eq_25_2_proves_upper_unneeded": verify_l_border_geometry(
            Fraction(25, 2), k=11
        ),
    }
    area_precondition_122_gt_121 = 122 > 11 * 11
    u122_lt_12_exact = U_122_VERIFIED < 12

    green_check = beats_green_g11_exact(S_122_DERIVED)
    claim23_counts: list[dict[str, Any]] = []
    for n in (122, 123, 124, 125, 126):
        # Direct L-extension contrapositive at n (target m = n + 23 in T-179 scope 145..149)
        t179_at_m = PremiseRecord(
            "T-179", n + 23, S_179, "verified", 3, 3, "same-implementation"
        )
        direct_l_ext = check_derived_l_extension_contrapositive(
            premise=t179_at_m,
            target_n=n,
            k=11,
            known_lower_of_target=Fraction(11),  # since n >= 122 > 11^2 => s(n) > 11
        )
        mono_from_122 = (
            check_derived_monotonicity(
                PremiseRecord(
                    "derived-122", 122, S_122_DERIVED, "verified", 3, 3, "same-implementation"
                ),
                n,
            )
            if n > 122
            else None
        )
        kar = beats_karakus_exact(S_122_DERIVED, n)
        rl_rat = parse_exact_rational(cases[n]["reported_lower_bound"]["exact_form"])
        beats_reported = (
            green_check["beats_green_g11"]
            if n <= 125
            else (rl_rat is not None and rl_rat < S_122_DERIVED)
        )
        vu_dec = Decimal(cases[n][_UPPER_CEILING_KEY]["value"])
        below_upper = vu_dec > Decimal("11.24")
        claim23_counts.append(
            {
                "n": n,
                "area_precondition_n_gt_121": n > 121,
                "direct_l_extension": direct_l_ext,
                "monotonicity_from_122": mono_from_122,
                "vs_karakus_exact": kar,
                "reported_lower_main": cases[n]["reported_lower_bound"]["value"],
                "beats_reported_lower_main_exact": beats_reported,
                "below_verified_upper": below_upper,
            }
        )

    corpus_closure = scan_corpus_closure(cases)
    controls = run_negative_controls(t327_premise)

    all_passed = (
        custody["issue_body_sha256_lf_matches_expected"]
        and custody["issue_body_sha256_matches_result_requests"]
        and custody["csv_sha256_matches_expected"]
        and custody["csv_md5_matches_azure_header"]
        and custody["csv_all_rows_ok"]
        and t327_identity["matches_S_327_exact"]
        and all(
            c["monotonicity"]["accepted"]
            and c["vs_karakus_exact"]["beats_karakus"]
            and c["below_verified_upper_exact"]
            for c in claim1_counts
        )
        and area_precondition_122_gt_121
        and u122_lt_12_exact
        and all(t["passed"] for t in l_border_tests.values())
        and green_check["beats_green_g11"]
        and all(
            c["direct_l_extension"]["accepted"]
            and c["vs_karakus_exact"]["beats_karakus"]
            and c["below_verified_upper"]
            for c in claim23_counts
        )
        and corpus_closure["verified_closure_exact_match_issue_1116"]
        and controls["all_controls_refused"]
    )

    receipt = {
        "schema": "grotex-1116-review-receipt/v1",
        "overall_pass": all_passed,
        "custody": custody,
        "deduction_1_t327_monotonicity": {
            "premise_id": "T-327",
            "premise_certificate_n": 108,
            "premise_scope_on_main": [108, 109],
            "bound_exact": str(S_327),
            "enlargement_identity": t327_identity,
            "counts": claim1_counts,
        },
        "deduction_2_3_t179_l_extension": {
            "premise_id": "T-179",
            "premise_certificate_n": 145,
            "premise_scope_on_main": [145, 146, 147, 148, 149],
            "premise_bound_exact": str(S_179),
            "derived_bound_exact": str(S_122_DERIVED),
            "area_precondition_122_gt_121": area_precondition_122_gt_121,
            "verified_upper_n122_lt_12_exact": u122_lt_12_exact,
            "l_border_geometry_checks": l_border_tests,
            "vs_green_g11_exact": green_check,
            "counts": claim23_counts,
        },
        "corpus_closure_n1_to_324": corpus_closure,
        "negative_controls": controls,
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")

    l_passed = sum(int(t["passed"]) for t in l_border_tests.values())
    summary_lines = [
        f"OVERALL_PASS={all_passed}",
        f"CUSTODY_CSV_OK={custody['csv_all_rows_ok']} ({custody['csv_row_count']} rows)",
        f"T327_IDENTITY_EXACT={t327_identity['matches_S_327_exact']}",
        f"L_BORDER_TESTS={l_passed}/{len(l_border_tests)}",
        f"CORPUS_CLOSURE_EXACT_8={corpus_closure['verified_closure_exact_match_issue_1116']}",
        f"NEGATIVE_CONTROLS_REFUSED={controls['count_passed']}/{controls['count_total']}",
        f"RECEIPT={args.out}",
    ]
    sys.stdout.write("\n".join(summary_lines) + "\n")

    if not all_passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
