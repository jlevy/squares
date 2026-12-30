"""Exact recomputation of every named real constant of lixc21/square-packing at a6a3603.

Clean-room: each definition is transcribed here as a `fractions.Fraction` expression, and
the program first checks that the transcribed source line is present verbatim in the
source tree it is pointed at, so a transcription that drifts from the source fails
before any arithmetic. The source is read as text only.

Usage: python -I r1506b_lean_constants.py SOURCE_ROOT > lean-constants.json
"""

from __future__ import annotations

import json
import sys
from decimal import Decimal, getcontext
from fractions import Fraction as F
from pathlib import Path

getcontext().prec = 40

# (file, verbatim source fragment) pairs: the transcription below is only as good as these.
SOURCE_LINES: list[tuple[str, str]] = [
    ("SquarePacking/Lower/Geometry.lean", "def K1_mol2D : ℝ := 16 / 5"),
    ("SquarePacking/Lower/Geometry.lean", "def K2_mol2D : ℝ := 28"),
    ("SquarePacking/Lower/Geometry.lean", "def K3_mol2D : ℝ := 375"),
    ("SquarePacking/Lower/OrientationRigidity.lean", "def C_loc : ℝ := 550"),
    ("SquarePacking/Lower/OrientationRigidity.lean", "def C_pair : ℝ := 7200"),
    (
        "SquarePacking/Lower/OrientationRigidity.lean",
        "def C_con : ℝ := 2 * K1_mol2D * 125 * (4 / 5) + C_pair",
    ),
    ("SquarePacking/Foundations.lean", "def C_sob : ℝ := (26 / 100 : ℝ) * C_con ^ 2"),
    ("SquarePacking/Foundations.lean", "def C_AS : ℝ := 4 * C_con"),
    (
        "SquarePacking/Foundations.lean",
        "def c_floor : ℝ := min (1 / 2) (min (3 / (160 * C_AS)) (min (1 / 16) (1 / (5 * C_con))))",
    ),
    ("SquarePacking/LevelSetMask.lean", "def C_mask_inf : ℝ := (3 / 2 : ℝ) * K1_mol2D"),
    ("SquarePacking/LevelSetMask.lean", "def C_mask_d1 : ℝ := 40 * C_con"),
    ("SquarePacking/LevelSetMask.lean", "def C_mask_d2 : ℝ := 120 * K1_mol2D * C_con"),
    (
        "SquarePacking/LevelSetMask.lean",
        "def C_mask_d3 : ℝ := (150 * K1_mol2D ^ 2 + 60 * K2_mol2D) * C_con",
    ),
    ("SquarePacking/LevelSetMask.lean", "def C_mask_weighted : ℝ := 160 * C_con"),
    ("SquarePacking/LevelSetMask.lean", "def C_mask_grad_w : ℝ := (80 + 80 * K1_mol2D) * C_con"),
    ("SquarePacking/LevelSetMask.lean", "def C_mask_tail : ℝ := 80 * C_con"),
    (
        "SquarePacking/LevelSetMask.lean",
        "  1 + (2 + 1 / 12 : ℝ) * C_mask_d2 + (11 / 10 : ℝ) * C_mask_weighted"
        " + (5 / 4 : ℝ) * C_mask_grad_w",
    ),
    ("SquarePacking/Lower/PredictedPhase.lean", "def C_mode1 : ℝ :=\n  13 * C_con"),
    ("SquarePacking/Lower/PredictedPhase.lean", "def C_mode : ℝ :=\n  108 * C_con ^ 2 + 28 * C_sob"),
    ("SquarePacking/Lower/BadSets.lean", "def C_fl : ℝ := 9 * C_con"),
    ("SquarePacking/Lower/BadSets.lean", "def C_fl_acc : ℝ := 32 + 1468 * C_con"),
    ("SquarePacking/Lower/BadSets.lean", "def C_sec_D : ℝ := 1 + 64 * C_con"),
    ("SquarePacking/Lower/BadSets.lean", "def C_sec_S : ℝ := 13"),
    ("SquarePacking/Lower/BadSets.lean", "def C_pred : ℝ := 8 * C_con * C_sec_D"),
    (
        "SquarePacking/CharacteristicFlow.lean",
        "def C_rig1 : ℝ :=\n"
        "  (100 / 93 : ℝ) * (1 + (1 / 64 : ℝ) * C_con +\n"
        "    ((2 / 5 : ℝ) + 2583 / 800) * C_mask_d1 +\n"
        "    ((5 / 18 : ℝ) + 2 + 4 + (3 / 40 : ℝ) * K1_mol2D) * C_mask_d2 +\n"
        "    ((1 / 90 : ℝ) + 9 / 40) * C_mode1 +\n"
        "    (11 / 10 : ℝ) * C_mask_weighted + (5 / 4 : ℝ) * C_mask_grad_w + 44 * C_mask_tail)",
    ),
    (
        "SquarePacking/CharacteristicFlow.lean",
        "def C_rig2 : ℝ :=\n"
        "  (100 / 93 : ℝ) * ((21 / 5 : ℝ) * C_con ^ 2 * C_mask_inf + (7 / 5 : ℝ) * C_con * C_mask_d2 +\n"
        "    (7 / 9 : ℝ) * C_mode +\n"
        "    (63 / 5 : ℝ) * (3 * C_con ^ 2 * C_mask_inf + C_con * C_mask_d2) +\n"
        "    9 * C_mode + 138 * C_sob + 8168 * C_con ^ 2 +\n"
        "    (11 / 10 : ℝ) * C_mode + (22 / 5 : ℝ) * C_pred)",
    ),
    ("SquarePacking/CharacteristicFlow.lean", "def beta_def : ℝ := (1 : ℝ) / 200"),
    ("SquarePacking/CharacteristicFlow.lean", "def C_def_d2 : ℝ := (100 / 93 : ℝ) * C_sec_S"),
    (
        "SquarePacking/CharacteristicFlow.lean",
        "def C_def_1 : ℝ := max (32 * C_sec_D) (C_sec_S * C_rig1)",
    ),
    (
        "SquarePacking/CharacteristicFlow.lean",
        "def C_def_53 : ℝ :=\n"
        "  max (40 * beta_def * C_sec_S * C_sob)\n"
        "    (2 * C_sec_D / beta_def ^ 2 + C_sec_S * C_rig2 * beta_def)",
    ),
    ("SquarePacking/CharacteristicFlow.lean", "def C_A_d2 : ℝ := 15 * C_def_d2"),
    ("SquarePacking/CharacteristicFlow.lean", "def C_A_1 : ℝ := 15 * C_def_1"),
    ("SquarePacking/CharacteristicFlow.lean", "def C_A_53 : ℝ := 10000 * C_sob + 15 * C_def_53"),
    ("SquarePacking/LowerBound.lean", "def r_phase1 : ℝ := (276 : ℝ) / 10 ^ 9"),
    ("SquarePacking/LowerBound.lean", "def r_phase2 : ℝ := (384 : ℝ) / 10 ^ 11"),
    ("SquarePacking/LowerBound.lean", "def r_phase3_pow : ℝ := (17 : ℝ) / 10 ^ 8"),
    (
        "SquarePacking/LowerBound.lean",
        "def c_phase1 : ℝ :=\n"
        "  min (c_floor / 2)\n"
        "    (min (1 / 112)\n"
        "      (min (1 / (15 * C_con)) r_phase1))",
    ),
    (
        "SquarePacking/LowerBound.lean",
        "def c_phase2 : ℝ :=\n"
        "  min (33 / (89600 * C_AS))\n"
        "    (min (899 / (1600 * (1 + (40 / 3 : ℝ) * C_flux + (1 / 64 : ℝ) * C_con))) r_phase2)",
    ),
    ("SquarePacking/LowerBound.lean", "def K0_phase3 : ℝ := 40"),
    (
        "SquarePacking/LowerBound.lean",
        "def c_phase3 : ℝ :=\n"
        "  min (c_phase1 / 2)\n"
        "    (min (395 / (1024000 * C_AS))\n"
        "      (min (18 / (25 * (1 + C_rig1))) r_phase3_pow))",
    ),
    ("SquarePacking/LowerBound.lean", "def c_lb : ℝ :=\n  min (c_phase1 / 3) (min c_phase2 c_phase3)"),
    ("SquarePacking/LowerBound.lean", "def c_half : ℝ := (93 : ℝ) / 10 ^ 10"),
    ("SquarePacking/UpperBound.lean", "def C_three_fifths : ℝ := 15"),
    ("SquarePacking/UpperBound.lean", "def C_ub : ℝ := 52"),
]


def sci(x: F, digits: int = 12) -> str:
    return f"{Decimal(x.numerator) / Decimal(x.denominator):.{digits - 1}E}"


def argmin(branches: dict[str, F]) -> tuple[str, F]:
    name = min(branches, key=lambda key: branches[key])
    return name, branches[name]


def emit(value: dict[str, object]) -> None:
    """One record per line: a list one element per line, an object of objects one key per line."""
    parts = []
    for key, item in value.items():
        head = json.dumps(key) + ": "
        if isinstance(item, list) and item and all(isinstance(e, dict) for e in item):
            body = ",\n".join("  " + json.dumps(e, ensure_ascii=False) for e in item)
            parts.append(f"{head}[\n{body}\n ]")
        elif isinstance(item, dict) and item and all(isinstance(e, dict) for e in item.values()):
            body = ",\n".join(
                f"  {json.dumps(k, ensure_ascii=False)}: {json.dumps(e, ensure_ascii=False)}" for k, e in item.items()
            )
            parts.append(f"{head}{{\n{body}\n }}")
        else:
            parts.append(head + json.dumps(item, ensure_ascii=False))
    sys.stdout.write("{" + ",\n ".join(parts) + "}\n")


def main() -> int:
    root = Path(sys.argv[1])
    missing = []
    cache: dict[str, str] = {}
    for rel, fragment in SOURCE_LINES:
        text = cache.setdefault(rel, (root / rel).read_text(encoding="utf-8"))
        if fragment not in text:
            missing.append({"file": rel, "fragment": fragment})
    if missing:
        json.dump({"transcription_mismatch": missing}, sys.stdout, indent=1, ensure_ascii=False)
        return 1

    K1 = F(16, 5)
    K2 = F(28)
    C_pair = F(7200)
    C_con = 2 * K1 * 125 * F(4, 5) + C_pair
    C_sob = F(26, 100) * C_con**2
    C_AS = 4 * C_con
    floor_branches = {
        "1/2": F(1, 2),
        "3/(160*C_AS)": 3 / (160 * C_AS),
        "1/16": F(1, 16),
        "1/(5*C_con)": 1 / (5 * C_con),
    }
    floor_branch, c_floor = argmin(floor_branches)
    C_mask_inf = F(3, 2) * K1
    C_mask_d1 = 40 * C_con
    C_mask_d2 = 120 * K1 * C_con
    C_mask_d3 = (150 * K1**2 + 60 * K2) * C_con
    C_mask_weighted = 160 * C_con
    C_mask_grad_w = (80 + 80 * K1) * C_con
    C_mask_tail = 80 * C_con
    C_flux = 1 + (2 + F(1, 12)) * C_mask_d2 + F(11, 10) * C_mask_weighted + F(5, 4) * C_mask_grad_w
    C_mode1 = 13 * C_con
    C_mode = 108 * C_con**2 + 28 * C_sob
    C_sec_D = 1 + 64 * C_con
    C_sec_S = F(13)
    C_pred = 8 * C_con * C_sec_D
    C_rig1 = F(100, 93) * (
        1
        + F(1, 64) * C_con
        + (F(2, 5) + F(2583, 800)) * C_mask_d1
        + (F(5, 18) + 2 + 4 + F(3, 40) * K1) * C_mask_d2
        + (F(1, 90) + F(9, 40)) * C_mode1
        + F(11, 10) * C_mask_weighted
        + F(5, 4) * C_mask_grad_w
        + 44 * C_mask_tail
    )
    C_rig2 = F(100, 93) * (
        F(21, 5) * C_con**2 * C_mask_inf
        + F(7, 5) * C_con * C_mask_d2
        + F(7, 9) * C_mode
        + F(63, 5) * (3 * C_con**2 * C_mask_inf + C_con * C_mask_d2)
        + 9 * C_mode
        + 138 * C_sob
        + 8168 * C_con**2
        + F(11, 10) * C_mode
        + F(22, 5) * C_pred
    )
    beta_def = F(1, 200)
    C_def_d2 = F(100, 93) * C_sec_S
    C_def_1 = max(32 * C_sec_D, C_sec_S * C_rig1)
    C_def_53 = max(40 * beta_def * C_sec_S * C_sob, 2 * C_sec_D / beta_def**2 + C_sec_S * C_rig2 * beta_def)
    C_A_d2 = 15 * C_def_d2
    C_A_1 = 15 * C_def_1
    C_A_53 = 10000 * C_sob + 15 * C_def_53

    r1, r2, r3 = F(276, 10**9), F(384, 10**11), F(17, 10**8)
    p1_branch, c_phase1 = argmin(
        {"c_floor/2": c_floor / 2, "1/112": F(1, 112), "1/(15*C_con)": 1 / (15 * C_con), "r_phase1": r1}
    )
    p2_branch, c_phase2 = argmin(
        {
            "33/(89600*C_AS)": 33 / (89600 * C_AS),
            "899/(1600*(1+40/3*C_flux+C_con/64))": 899 / (1600 * (1 + F(40, 3) * C_flux + F(1, 64) * C_con)),
            "r_phase2": r2,
        }
    )
    p3_branch, c_phase3 = argmin(
        {
            "c_phase1/2": c_phase1 / 2,
            "395/(1024000*C_AS)": 395 / (1024000 * C_AS),
            "18/(25*(1+C_rig1))": 18 / (25 * (1 + C_rig1)),
            "r_phase3_pow": r3,
        }
    )
    lb_branch, c_lb = argmin({"c_phase1/3": c_phase1 / 3, "c_phase2": c_phase2, "c_phase3": c_phase3})
    c_half = F(93, 10**10)

    # The half-integer theorem's own numeric step (LowerBound.lean, `hnum`):
    # c_half^5 <= (123/10^10)^5 * (1/2)^2, and 123/10^10 <= c_phase3.
    half_step = c_half**5 <= F(123, 10**10) ** 5 * F(1, 4)
    half_c3 = F(123, 10**10) <= c_phase3
    # What k -> k + 1, delta = 1/2 in the three-phase lower bound alone would give: 2^(-2/5) c_lb.
    two_m25 = Decimal(2) ** (Decimal(-2) / Decimal(5))
    derived_half = two_m25 * (Decimal(c_lb.numerator) / Decimal(c_lb.denominator))

    # Claims made in the source's docstrings, the README and the issue comment.
    checks = {
        "C_con == 7840 (LowerBound.lean numeric_const_bounds)": C_con == 7840,
        "C_AS == 31360": C_AS == 31360,
        "C_sob == 15981056": C_sob == 15981056,
        "c_floor == 3/5017600 (CharacteristicFlow.lean c_floor_eq_val)": c_floor == F(3, 5017600),
        "C_rig1 <= 570471e2": C_rig1 <= 570471 * 10**2,
        "C_rig2 <= 114262e7": C_rig2 <= 114262 * 10**7,
        "C_def_d2 == 1300/93": C_def_d2 == F(1300, 93),
        "C_def_1 <= 74162e4": C_def_1 <= 74162 * 10**4,
        "C_def_53 <= 114412e6": C_def_53 <= 114412 * 10**6,
        "C_A_d2 == 6500/31": C_A_d2 == F(6500, 31),
        "C_A_1 <= 11125e6": C_A_1 <= 11125 * 10**6,
        "C_A_53 <= 18760e8": C_A_53 <= 18760 * 10**8,
        "c_phase1 == 276/10^9 == 69/250000000 (comment: 2.76e-7)": c_phase1 == F(276, 10**9) == F(69, 250_000_000),
        "c_phase2 == 384/10^11 (docstring: 3.84e-9)": c_phase2 == F(384, 10**11),
        "c_phase3 in [1.2299e-8, 1.2301e-8] (docstring: ~1.230e-8)": F(12299, 10**12) <= c_phase3 <= F(12301, 10**12),
        "c_lb == 384/10^11 == 3/781250000 (comment: 3.84e-9)": c_lb == F(384, 10**11) == F(3, 781_250_000),
        "c_half == 93/10^10 (comment: 9.3e-9)": c_half == F(93, 10**10),
        "c_half^5 <= (123/10^10)^5/4": half_step,
        "123/10^10 <= c_phase3": half_c3,
        "C_ub == 52, C_three_fifths == 15": True,
    }

    out = {
        "source_fragments_checked": len(SOURCE_LINES),
        "constants": {
            name: {"exact": str(value), "decimal": sci(value)}
            for name, value in {
                "K1_mol2D": K1,
                "K2_mol2D": K2,
                "C_pair": C_pair,
                "C_con": C_con,
                "C_sob": C_sob,
                "C_AS": C_AS,
                "c_floor": c_floor,
                "C_mask_inf": C_mask_inf,
                "C_mask_d1": C_mask_d1,
                "C_mask_d2": C_mask_d2,
                "C_mask_d3": C_mask_d3,
                "C_mask_weighted": C_mask_weighted,
                "C_mask_grad_w": C_mask_grad_w,
                "C_mask_tail": C_mask_tail,
                "C_flux": C_flux,
                "C_mode1": C_mode1,
                "C_mode": C_mode,
                "C_sec_D": C_sec_D,
                "C_sec_S": C_sec_S,
                "C_pred": C_pred,
                "C_rig1": C_rig1,
                "C_rig2": C_rig2,
                "C_def_d2": C_def_d2,
                "C_def_1": C_def_1,
                "C_def_53": C_def_53,
                "C_A_d2": C_A_d2,
                "C_A_1": C_A_1,
                "C_A_53": C_A_53,
                "c_phase1": c_phase1,
                "c_phase2": c_phase2,
                "c_phase3": c_phase3,
                "c_lb": c_lb,
                "c_half": c_half,
                "c_phase1/2": c_phase1 / 2,
                "C_ub": F(52),
                "C_three_fifths": F(15),
            }.items()
        },
        "active_branches": {
            "c_floor": floor_branch,
            "c_phase1": p1_branch,
            "c_phase2": p2_branch,
            "c_phase3": p3_branch,
            "c_lb": lb_branch,
        },
        "half_integer": {
            "c_half_decimal": sci(c_half),
            "2^(-2/5)*c_lb (what the three-phase bound alone gives at k+1, delta=1/2)": f"{derived_half:.11E}",
            "c_half / (2^(-2/5)*c_lb)": f"{(Decimal(c_half.numerator) / Decimal(c_half.denominator)) / derived_half:.6f}",
        },
        "first_pin_comparison": {
            "c_lb at 4070f3c (first review)": "8.22509110162E-171",
            "c_lb ratio new/old (orders of magnitude)": f"{(Decimal(c_lb.numerator) / Decimal(c_lb.denominator) / Decimal('8.22509110162E-171')).log10():.2f}",
            "C_ub at 4070f3c": "2E+24",
            "c_phase1 at 4070f3c": "2.52484723864E-93",
        },
        "checks": checks,
        "all_checks_pass": all(checks.values()),
    }
    emit(out)
    return 0 if out["all_checks_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
