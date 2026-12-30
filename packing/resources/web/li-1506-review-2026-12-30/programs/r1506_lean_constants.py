"""Clean-room recomputation of all explicit Lean 4 constants and static scan for #1506.

Recomputes every named explicit rational constant in
``lixc21/square-packing@4070f3cc76f126a5db341c4f28f7589e13ab83e0`` using exact
``fractions.Fraction`` and 60-digit ``decimal.Decimal`` arithmetic, verifies every
numerical approximation reported in jlevy/squares#1506, checks Lean's ``mol2D_unit``
derivative L^1 norms numerically, and optionally runs a static audit over a local
checkout of the pinned commit.

Usage (from ``packing/``)::

    uv run --frozen --all-extras --group dev python \
        resources/web/li-1506-review-2026-12-30/programs/r1506_lean_constants.py \
        [--src /tmp/r1506-src] [--out receipts/lean-constants-audit.json]
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from decimal import Decimal, getcontext
from fractions import Fraction
from pathlib import Path
from typing import Any

getcontext().prec = 60

PINNED_COMMIT = "4070f3cc76f126a5db341c4f28f7589e13ab83e0"
SOURCE_URL = "https://github.com/lixc21/square-packing"


def _fmt_dec(value: Fraction, digits: int = 12) -> str:
    dec = Decimal(value.numerator) / Decimal(value.denominator)
    return f"{dec:.{digits}e}"


def _dec(value: Fraction) -> Decimal:
    return Decimal(value.numerator) / Decimal(value.denominator)


def compute_lean_constants() -> dict[str, Any]:
    """Evaluate every explicit rational constant defined across SquarePacking/*.lean."""
    # SquarePacking/Lower/Geometry.lean:792-794
    k1_mol2d = Fraction(84)
    k2_mol2d = Fraction(924)
    k3_mol2d = Fraction(9240)

    # SquarePacking/Lower/OrientationRigidity.lean:24-27
    c_loc = Fraction(50_000_000)
    c_con = 20 * k1_mol2d * (2 + 16 * c_loc)

    # SquarePacking/Foundations.lean:875, 1372, 2362
    c_sob = Fraction(25, 64) * c_con**2
    c_as = 60 * c_con
    c_floor_branches = {
        "half": Fraction(1, 2),
        "tau_overflow": Fraction(3, 160) / c_as,
        "one_sixteenth": Fraction(1, 16),
        "sobolev_branch": Fraction(1) / (32 * c_sob + 1),
    }
    c_floor = min(c_floor_branches.values())

    # SquarePacking/LevelSetMask.lean:31, 34, 37
    c_mask = (200 * k1_mol2d**2 + 200 * k2_mol2d + 200 * k1_mol2d + 100) * c_con + k1_mol2d
    c_mask_weighted = (3000 + 200 * k1_mol2d) * c_con
    c_flux = 1 + 41 * c_mask + 28 * c_mask_weighted

    # SquarePacking/Lower/BadSets.lean:33, 36, 39, 42
    c_fl = 120 * c_con
    c_fl_acc = 60 + 32000 * c_con
    c_sec = 2 * (c_fl + 12 * c_con) + c_fl_acc + 40
    c_pred = 16 * c_con * (2 * (c_fl + 12 * c_con) + c_fl_acc)

    # SquarePacking/Lower/PredictedPhase.lean:132
    c_mode = 2000 * (k1_mol2d + 1) * (c_con**2 + c_con + c_sob + 1)

    # SquarePacking/CharacteristicFlow.lean:51, 55, 60, 65
    c_rig1 = 4 + Fraction(4) / c_floor + 130000 * c_mask + 900 * c_mask_weighted + 80 * c_mode
    c_rig2 = (
        2300000 * (c_con**2 + c_con) * c_mask
        + 800 * c_mode
        + 5000 * c_pred
        + 1800000 * c_sob
        + 3000000 * c_con**2
    )
    c_def_branches = {
        "small_L_branch": Fraction(100) / c_floor**3,
        "rigidity_branch": c_sec
        * (Fraction(20000) / c_floor + c_rig1 / c_floor + c_rig2 / 100),
    }
    c_def = max(c_def_branches.values())
    c_a = 10000 * c_sob + 160 * c_def

    # SquarePacking/LowerBound.lean:46, 53, 59, 63, 70
    c_phase1_branches = {
        "small_k_le_15": c_floor / 15,
        "linear_D": Fraction(1, 64),
        "quadratic_D": Fraction(1) / (128 * c_sob + 1),
        "main_corner_zone": Fraction(1) / (1600 * c_sob / c_floor + 256 * c_def * c_con + 1),
    }
    c_phase1 = min(c_phase1_branches.values())

    c_phase2_branches = {
        "large_a": Fraction(1) / (256000 * c_as),
        "linear_flux": Fraction(3) / (16 * (1 + 45 * c_flux)),
        "unit_cap": Fraction(1),
        "main_D11_3": Fraction(3) / (16 * (1057 * 32768 * c_as**2 * c_a)),
    }
    c_phase2 = min(c_phase2_branches.values())

    k0_phase3_branches = {
        "min_k": Fraction(2),
        "lambda_lower_threshold": Fraction(1) / (16 * c_as * c_phase1),
    }
    k0_phase3 = max(k0_phase3_branches.values())

    c_phase3_branches = {
        "small_k_lt_K0": c_phase1 / k0_phase3,
        "large_Lambda": Fraction(1) / (160000 * c_as),
        "linear_rigidity": Fraction(3) / (16 * (1 + c_rig1)),
        "unit_cap": Fraction(1),
        "main_D5_2": Fraction(3) / (16 * c_rig2 * (4 * c_as + 1)),
    }
    c_phase3 = min(c_phase3_branches.values())

    c_lb_branches = {
        "phase1_div_3": c_phase1 / 3,
        "phase2": c_phase2,
        "phase3": c_phase3,
    }
    c_lb = min(c_lb_branches.values())

    # SquarePacking/UpperBound.lean:1143
    c_ub = Fraction(2 * 10**24)
    large_k_ub_coeff = Fraction(2 * 16) + Fraction(16 * 10**16) * (1 + 16 + 1)

    # Derived half-integer and deficiency quantities
    d_clb = _dec(c_lb)
    half_int_coeff = d_clb * (Decimal(2) ** (Decimal(-2) / Decimal(5)))
    d_cphase1 = _dec(c_phase1)
    cstar_uncond_pos_k = (Decimal(1) / d_cphase1) ** (Decimal(8) / Decimal(3))
    cstar_uncond_half_k = (Decimal(2) / d_cphase1) ** (Decimal(8) / Decimal(3))

    named: list[tuple[str, str, Fraction]] = [
        ("K1_mol2D", "SquarePacking/Lower/Geometry.lean:792", k1_mol2d),
        ("K2_mol2D", "SquarePacking/Lower/Geometry.lean:793", k2_mol2d),
        ("K3_mol2D", "SquarePacking/Lower/Geometry.lean:794", k3_mol2d),
        ("C_loc", "SquarePacking/Lower/OrientationRigidity.lean:24", c_loc),
        ("C_con", "SquarePacking/Lower/OrientationRigidity.lean:27", c_con),
        ("C_sob", "SquarePacking/Foundations.lean:875", c_sob),
        ("C_AS", "SquarePacking/Foundations.lean:1372", c_as),
        ("c_floor", "SquarePacking/Foundations.lean:2362", c_floor),
        ("C_mask", "SquarePacking/LevelSetMask.lean:31", c_mask),
        ("C_mask_weighted", "SquarePacking/LevelSetMask.lean:34", c_mask_weighted),
        ("C_flux", "SquarePacking/LevelSetMask.lean:37", c_flux),
        ("C_fl", "SquarePacking/Lower/BadSets.lean:33", c_fl),
        ("C_fl_acc", "SquarePacking/Lower/BadSets.lean:36", c_fl_acc),
        ("C_sec", "SquarePacking/Lower/BadSets.lean:39", c_sec),
        ("C_pred", "SquarePacking/Lower/BadSets.lean:42", c_pred),
        ("C_mode", "SquarePacking/Lower/PredictedPhase.lean:132", c_mode),
        ("C_rig1", "SquarePacking/CharacteristicFlow.lean:51", c_rig1),
        ("C_rig2", "SquarePacking/CharacteristicFlow.lean:55", c_rig2),
        ("C_def", "SquarePacking/CharacteristicFlow.lean:60", c_def),
        ("C_A", "SquarePacking/CharacteristicFlow.lean:65", c_a),
        ("c_phase1", "SquarePacking/LowerBound.lean:46", c_phase1),
        ("c_phase2", "SquarePacking/LowerBound.lean:53", c_phase2),
        ("K0_phase3", "SquarePacking/LowerBound.lean:59", k0_phase3),
        ("c_phase3", "SquarePacking/LowerBound.lean:63", c_phase3),
        ("c_lb", "SquarePacking/LowerBound.lean:70", c_lb),
        ("C_ub", "SquarePacking/UpperBound.lean:1143", c_ub),
    ]

    # Compare against issue #1506 reported approximations (5 significant digits)
    issue_reported = {
        "c_phase1": "2.5248e-93",
        "c_phase2": "4.5199e-117",
        "K0_phase3": "3.0697e+77",
        "c_phase3": "8.2251e-171",
        "c_lb": "8.2251e-171",
        "half_integer_k35_coeff": "6.2335e-171",
        "C_ub": "2.0000e+24",
    }
    computed_map = {name: val for name, _, val in named}
    issue_checks: dict[str, dict[str, Any]] = {}
    for key, expected_str in issue_reported.items():
        got_dec = half_int_coeff if key == "half_integer_k35_coeff" else _dec(computed_map[key])
        got_5sig = f"{got_dec:.4e}"
        issue_checks[key] = {
            "issue_1506_reported": expected_str,
            "recomputed_5sig": got_5sig,
            "recomputed_12sig": f"{got_dec:.11e}",
            "exact_5sig_match": got_5sig == expected_str,
        }

    all_match = all(v["exact_5sig_match"] for v in issue_checks.values())
    return {
        "constants": [
            {
                "name": name,
                "location": loc,
                "decimal_12sig": _fmt_dec(val, 11),
                "positive": val > 0,
                "numerator_digits": len(str(val.numerator)),
                "denominator_digits": len(str(val.denominator)),
            }
            for name, loc, val in named
        ],
        "winning_branches": {
            "c_floor": {
                "winner": min(c_floor_branches, key=c_floor_branches.__getitem__),
                "branches": {k: _fmt_dec(v, 8) for k, v in c_floor_branches.items()},
            },
            "C_def": {
                "winner": max(c_def_branches, key=c_def_branches.__getitem__),
                "branches": {k: _fmt_dec(v, 8) for k, v in c_def_branches.items()},
            },
            "c_phase1": {
                "winner": min(c_phase1_branches, key=c_phase1_branches.__getitem__),
                "branches": {k: _fmt_dec(v, 8) for k, v in c_phase1_branches.items()},
            },
            "c_phase2": {
                "winner": min(c_phase2_branches, key=c_phase2_branches.__getitem__),
                "branches": {k: _fmt_dec(v, 8) for k, v in c_phase2_branches.items()},
            },
            "K0_phase3": {
                "winner": max(k0_phase3_branches, key=k0_phase3_branches.__getitem__),
                "branches": {k: _fmt_dec(v, 8) for k, v in k0_phase3_branches.items()},
            },
            "c_phase3": {
                "winner": min(c_phase3_branches, key=c_phase3_branches.__getitem__),
                "branches": {k: _fmt_dec(v, 8) for k, v in c_phase3_branches.items()},
            },
            "c_lb": {
                "winner": min(c_lb_branches, key=c_lb_branches.__getitem__),
                "branches": {k: _fmt_dec(v, 8) for k, v in c_lb_branches.items()},
            },
        },
        "derived": {
            "half_integer_2_neg_2_5_times_c_lb": f"{half_int_coeff:.11e}",
            "upper_bound_large_k_coeff": _fmt_dec(large_k_ub_coeff, 8),
            "upper_bound_large_k_le_C_ub": large_k_ub_coeff <= c_ub,
            "cstar_std_uncond_positive_threshold_k": f"{cstar_uncond_pos_k:.6e}",
            "cstar_std_uncond_half_c_phase1_threshold_k": f"{cstar_uncond_half_k:.6e}",
            "half_c_phase1_if_s_k2_minus_1_imported": f"{(d_cphase1 / 2):.11e}",
        },
        "issue_1506_agreement": issue_checks,
        "all_issue_1506_values_match": all_match,
    }


def check_lean_mollifier_norms() -> dict[str, Any]:
    """Numerically verify Lean's mol2D_unit = (7/pi)(1 - r^2)_+^6 derivative L^1 norms."""
    grid = 300
    dx = 1.0 / grid
    dx2 = dx * dx
    int_0 = 0.0
    int_d1 = 0.0
    int_d2_00 = 0.0
    int_d2_01 = 0.0
    int_d3_000 = 0.0
    int_d3_001 = 0.0
    for ix in range(-grid, grid):
        x = (ix + 0.5) * dx
        for iy in range(-grid, grid):
            y = (iy + 0.5) * dx
            r2 = x * x + y * y
            if r2 < 1.0:
                u = 1.0 - r2
                int_0 += (7.0 / math.pi) * (u**6) * dx2
                int_d1 += abs(-(84.0 / math.pi) * x * (u**5)) * dx2
                d2_00 = (840.0 / math.pi) * x * x * (u**4) - (84.0 / math.pi) * (u**5)
                int_d2_00 += abs(d2_00) * dx2
                int_d2_01 += abs((840.0 / math.pi) * x * y * (u**4)) * dx2
                d3_000 = -(6720.0 / math.pi) * (x**3) * (u**3) + 3.0 * (840.0 / math.pi) * x * (
                    u**4
                )
                d3_001 = -(6720.0 / math.pi) * (x**2) * y * (u**3) + (840.0 / math.pi) * y * (
                    u**4
                )
                int_d3_000 += abs(d3_000) * dx2
                int_d3_001 += abs(d3_001) * dx2
    return {
        "grid_half_width": grid,
        "integral_mol2D_unit": round(int_0, 6),
        "L1_d1_0": round(int_d1, 6),
        "K1_mol2D": 84,
        "L1_d1_le_K1": int_d1 <= 84.0,
        "L1_d2_00": round(int_d2_00, 6),
        "L1_d2_01": round(int_d2_01, 6),
        "K2_mol2D": 924,
        "L1_d2_le_K2": max(int_d2_00, int_d2_01) <= 924.0,
        "L1_d3_000": round(int_d3_000, 6),
        "L1_d3_001": round(int_d3_001, 6),
        "K3_mol2D": 9240,
        "L1_d3_le_K3": max(int_d3_000, int_d3_001) <= 9240.0,
    }


def scan_lean_source(src_dir: Path) -> dict[str, Any]:
    """Scan all .lean files in a pinned checkout for escapes, meta-code, and missing checks."""
    lean_files = sorted(src_dir.rglob("*.lean"))
    patterns = {
        "sorry": r"\bsorry\b",
        "admit": r"\badmit\b",
        "axiom_decl": r"^\s*axiom\b",
        "opaque": r"\bopaque\b",
        "unsafe": r"\bunsafe\b",
        "native_decide": r"\bnative_decide\b",
        "ofReduceBool": r"\bofReduceBool\b",
        "implemented_by": r"\bimplemented_by\b",
        "extern_attr": r"@\[extern",
        "csimp": r"\bcsimp\b",
        "skipKernelTC": r"skipKernelTC",
        "syntax_meta": r"^\s*(?:local\s+)?(?:notation|syntax|macro|elab)\b",
        "print_axioms": r"#print\s+axioms",
        "set_option": r"^\s*set_option\b",
        "instance_decl": r"^\s*(?:local\s+|scoped\s+)?instance\b",
    }
    hits: dict[str, list[str]] = {k: [] for k in patterns}
    total_lines = 0
    for path in lean_files:
        rel = str(path.relative_to(src_dir))
        lines = path.read_text(encoding="utf-8").splitlines()
        total_lines += len(lines)
        for lineno, line in enumerate(lines, 1):
            stripped = line.strip()
            if stripped.startswith("--"):
                continue
            for key, pat in patterns.items():
                if re.search(pat, line):
                    hits[key].append(f"{rel}:{lineno}: {stripped[:120]}")
    has_ci = (src_dir / ".github" / "workflows").exists()
    return {
        "lean_file_count": len(lean_files),
        "total_lean_lines": total_lines,
        "has_github_workflows": has_ci,
        "has_axioms_check_file": len(hits["print_axioms"]) > 0,
        "pattern_counts": {k: len(v) for k, v in hits.items()},
        "nonempty_hits": {k: v for k, v in hits.items() if v},
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument(
        "--src",
        type=Path,
        help="Optional checkout of pinned lixc21/square-packing",
    )
    parser.add_argument("--out", type=Path, help="Write JSON receipt to this path")
    args = parser.parse_args(argv)

    result: dict[str, Any] = {
        "kind": "stage4-r1506-lean-constants-audit/v1",
        "source_url": SOURCE_URL,
        "pinned_commit": PINNED_COMMIT,
        "lean_constants": compute_lean_constants(),
        "lean_mollifier_norms": check_lean_mollifier_norms(),
    }
    if args.src is not None:
        result["static_source_scan"] = scan_lean_source(args.src)

    text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
