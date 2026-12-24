"""Clean-room checks for the review of issue 1421 (lane-r1421).

Written from the note Strip-Contraction.tex (read in full), the table cover_c8.txt read as
data, cases.tsv read as data, and one list literal, `prices`, taken out of strip/turn.py by
pattern without the rest of that file being read.  No program of the source had been opened
when this file was frozen.

The table is read with the clean-room reader of the 1399 packet, r1399_measure.py, used in
place.  Everything decided here is exact (Fraction or integer) unless a mode says "float".

Modes:
  table    K4: the mass deficit at sides 28..32, the centre, the strip measure eta of the
           note (m, l_i, R0), and nu <= mu.
  bounds   K5, N1..N3: the note's criterion (2) at the seven parameter rows.
  reach    float search for the largest side criterion (2) certifies at each count, then an
           exact certificate at six places.
  general  the two general bounds: the affine inequality of the note, and criterion (2)
           evaluated directly for every pair (k, j) with k <= 400; N4.
  guards   the two projection guards of the note's page 10, by intervals of the reviewer's.
  prices   the integral of the envelope g against I = 1867/4000, and a float sample of the
           cost inequality of page 7 against the price table, with the note's formulas for
           K and L checked against a finite difference of the chord integral.

Usage:  r1421_check.py MODE R1399_PROGRAMS_DIR TABLE PRICES.json OUT.json
"""

from __future__ import annotations

import importlib.util
import json
import math
import random
import sys
from fractions import Fraction as F
from pathlib import Path
from typing import Any

SIGMA = F(4950281786640, 618475290624)
R0_NOTE = F(3646939895, 1073741824)
RHO = F("0.82")
I_NOTE = F(1867, 4000)
SCALE = 2**32

# cases.tsv of the source, as strings: k, j, w, d, beta, e, endpoint
CASES = [
    (28, 1, "1.11", "0.740", "0.010201", "0.041455", "27.936310"),
    (29, 1, "1.60", "0.728", "0.006958", "0.026232", "28.948510"),
    (30, 1, "2.09", "0.722", "0.005282", "0.018525", "29.954990"),
    (31, 2, "2.50", "0.728", "0.004460", "0.027207", "30.918410"),
    (31, 1, "2.58", "0.719", "0.004258", "0.013922", "30.959440"),
    (32, 2, "2.97", "0.724", "0.003730", "0.021262", "31.925360"),
    (32, 1, "3.07", "0.716", "0.003567", "0.010906", "31.962850"),
]
# the note's uniform cases: k0, A, r, w, beta, e_star, ceil(A)
UNIFORM = [
    (30, "19.10", 6, "2", "0.0057", "0.038", 20),
    (32, "18.69", 5, "3", "0.0038", "0.031", 19),
]
D_UNIFORM = F("0.74")


def load_r1399(prog_dir: Path) -> Any:
    spec = importlib.util.spec_from_file_location("r1399_measure", prog_dir / "r1399_measure.py")
    assert spec is not None
    assert spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules["r1399_measure"] = mod
    spec.loader.exec_module(mod)
    return mod


def strip_measure(m: Any) -> dict[str, Any]:
    """The note's eta below the centre, from the measure of side m.side.

    Rows of cells are indexed by yc = 0..143 (height yc/12 to (yc+1)/12); the columns of the
    strip are the cells 144 .. n-145, where the pattern has period 12.
    """
    n = m.n
    cols = range(144, n - 144)
    periodic = all(m.area[x][y] == m.area[x + 12][y] for x in range(144, n - 156) for y in range(n))
    mrow = [min(m.area[x][y] for x in cols) for y in range(144)]
    mrow_max = [max(m.area[x][y] for x in cols) for y in range(144)]
    # the line y = i carries, on the x-cell xc, the density vline[i][xc] (mirror in the diagonal)
    ell = {i: min(m.vline[i][x] for x in cols) for i in range(1, 12)}
    ell_max = {i: max(m.vline[i][x] for x in cols) for i in range(1, 12)}
    r0 = F(sum(mrow), 12 * SCALE) + F(sum(ell.values()), SCALE)
    return {"periodic": periodic, "mrow": mrow, "mrow_max": mrow_max, "ell": ell,
            "ell_max": ell_max, "R0": r0}  # fmt: skip


def run_table(r1399: Any, table: Path) -> dict[str, Any]:
    out: dict[str, Any] = {"sides": {}}
    ok = True
    first: dict[str, Any] | None = None
    for k in (28, 29, 30, 31, 32):
        m = r1399.load(table, k)
        n = m.n
        deficit = F(k * k * r1399.ONE - m.total_mass(), r1399.ONE)
        centre = range(144, n - 144)
        centre_area_one = all(m.area[x][y] == SCALE for x in centre for y in centre)
        centre_lines = sum(m.vline[i][y] for i in range(13, k - 12) for y in centre)
        edge_lines = sum(m.vline[i][y] for i in (12, k - 12) for y in centre)
        sm = strip_measure(m)
        # nu <= mu: on the lower strip by construction (a minimum); on the upper strip and on
        # the transposed strips it needs the symmetries of mu, tested here cell by cell.
        nu_le_mu = True
        for y in range(144):
            for x in centre:
                if not (sm["mrow"][y] <= m.area[x][y] and sm["mrow"][y] <= m.area[x][n - 1 - y]):
                    nu_le_mu = False
                if not (sm["mrow"][y] <= m.area[y][x] and sm["mrow"][y] <= m.area[n - 1 - y][x]):
                    nu_le_mu = False
        for i in range(1, 12):
            for x in centre:
                if not (sm["ell"][i] <= m.vline[i][x] and sm["ell"][i] <= m.vline[k - i][x]):
                    nu_le_mu = False
        row: dict[str, Any] = {
            "deficit": str(deficit), "deficit_is_sigma": deficit == SIGMA,
            "diagonal_symmetric": m.diagonal_symmetric(), "mirror_symmetric": m.mirror_symmetric(),
            "centre_cells_all_density_one": centre_area_one,
            "line_mass_inside_centre_in_2^-32": centre_lines,
            "line_mass_on_the_lines_bounding_the_centre_in_2^-32": edge_lines,
            "strip_periodic": sm["periodic"], "R0": str(sm["R0"]), "R0_is_note": sm["R0"] == R0_NOTE,
            "S": str(k - 24 + 2 * sm["R0"]), "nu_le_mu_on_all_four_strips": nu_le_mu,
        }  # fmt: skip
        ok = ok and row["deficit_is_sigma"] and centre_area_one and sm["periodic"] and row["R0_is_note"]
        ok = ok and nu_le_mu and row["diagonal_symmetric"] and row["mirror_symmetric"]
        out["sides"][str(k)] = row
        if first is None:
            first = sm
            # how the strip's mass divides, per unit row j = 0..11 and per unit of length
            per_unit = []
            for j in range(12):
                rows = range(12 * j, 12 * j + 12)
                a_min = F(sum(sm["mrow"][y] for y in rows), 12 * SCALE)
                a_mean = F(sum(m.area[x][y] for x in range(144, 156) for y in rows), 144 * SCALE)
                vert = F(sum(m.vline[12][y] for y in rows), 12 * SCALE)
                horiz_min = F(sm["ell"][j + 1], SCALE) if j + 1 <= 11 else F(0)
                horiz_mean = F(sum(m.vline[j + 1][x] for x in range(144, 156)), 12 * SCALE)
                per_unit.append({"row": j, "area_min": float(a_min), "area_mean": float(a_mean),
                                 "vertical_line_per_unit": float(vert),
                                 "line_above_min": float(horiz_min), "line_above_mean": float(horiz_mean)})  # fmt: skip
            out["strip_rows_at_28"] = per_unit
            out["mrow_at_28_over_2^32"] = [float(F(v, SCALE)) for v in sm["mrow"]]
            out["rows_where_min_differs_from_max"] = sum(
                1 for y in range(144) if sm["mrow"][y] != sm["mrow_max"][y])  # fmt: skip
            out["ell_over_2^32"] = {str(i): float(F(v, SCALE)) for i, v in sm["ell"].items()}
            out["lines_where_min_differs_from_max"] = sum(
                1 for i in range(1, 12) if sm["ell"][i] != sm["ell_max"][i])  # fmt: skip
        else:
            same = sm["mrow"] == first["mrow"] and sm["ell"] == first["ell"]
            row["eta_same_as_at_28"] = same
            ok = ok and same
    out["R0_note"] = str(R0_NOTE)
    out["R0_float"] = float(R0_NOTE)
    out["two_R0_minus_24"] = float(2 * R0_NOTE - 24)
    out["S_above_k_minus_17.208"] = 24 - 2 * R0_NOTE < F("17.208")
    out["all_passed"] = ok and out["S_above_k_minus_17.208"]
    return out


def criterion(k: int, j: int, w: F, d: F, beta: F, e: F, sigma: F = SIGMA,
              i_const: F = I_NOTE, r0: F = R0_NOTE) -> dict[str, Any]:  # fmt: skip
    """The note's hypotheses (1) and criterion (2), exactly."""
    b = e * beta
    lam = 1 - b - e
    failed = []
    if not 0 < d <= F("0.75"):
        failed.append("0 < d <= 0.75")
    if not (e > 0 and beta > 0):
        failed.append("e, beta > 0")
    if not lam >= F("0.95"):
        failed.append("lambda >= 0.95")
    if not 2 * (d * lam) ** 2 > 1:
        failed.append("2 (d lambda)^2 > 1")
    if not 1 <= w <= (k - 24 - 2 * RHO) / 2:
        failed.append("1 <= w <= (k - 24 - 2 rho)/2")
    if not w * beta * lam > F("0.0108"):
        failed.append("w beta lambda > 0.0108")
    if k < 28:
        failed.append("k >= 28")
    big_w = k - 24 - 2 * RHO - w
    big_v = k - 24 - 4 * d
    big_t = big_w + beta * big_v
    big_m = big_w + beta * k
    s_total = k - 24 + 2 * r0
    eps = 3 * e / (16 * w * w * lam) + e * (1 + beta) / (4 * w * lam)
    big_g = k - 24 - 2 * RHO + F("1.05") + 2 * d
    big_e = (2 * i_const / (lam - e)) * (big_w - e * (big_w - w / 3) + 1 / (4 * w * lam) + big_g * eps)
    margin = sigma + 2 * e * (big_t * s_total - big_e) - e * e * big_t * big_t - (8 + j)
    return {"failed": failed, "margin": margin, "side": k - e * big_m, "lam": lam,
            "T": big_t, "M": big_m, "E": big_e, "S": s_total,
            "certified": not failed and margin > 0}  # fmt: skip


def run_bounds() -> dict[str, Any]:
    out: dict[str, Any] = {"rows": []}
    ok = True
    for k, j, w_s, d_s, beta_s, e_s, end_s in CASES:
        w, d, beta, e, end = F(w_s), F(d_s), F(beta_s), F(e_s), F(end_s)
        n = k * k - 8 - j
        c = criterion(k, j, w, d, beta, e)
        row: dict[str, Any] = {
            "n": n, "k": k, "j": j, "w": w_s, "d": d_s, "beta": beta_s, "e": e_s, "stated": end_s,
            "hypotheses_failed": c["failed"], "margin": str(c["margin"]),
            "margin_float": float(c["margin"]), "certified": c["certified"],
            "k_minus_eM": str(c["side"]), "k_minus_eM_float": float(c["side"]),
            "stated_at_most_k_minus_eM": end <= c["side"],
            "k_minus_eM_minus_stated_float": float(c["side"] - end),
            "lambda_float": float(c["lam"]),
            "slack_w_beta_lambda_float": float(w * beta * c["lam"] - F("0.0108")),
            "slack_2_d_lambda_sq_float": float(2 * (d * c["lam"]) ** 2 - 1),
            "E_float": float(c["E"]), "T_float": float(c["T"]), "M_float": float(c["M"]),
            "share_of_turn_cost_2eE_in_2eTS": float(c["E"] / (c["T"] * c["S"])),
        }  # fmt: skip
        ok = ok and c["certified"] and end <= c["side"] and c["margin"] > F("0.00023")
        # The stated side itself, by the e that gives exactly that side (all else fixed).
        e_at = (k - end) / c["M"]
        c_at = criterion(k, j, w, d, beta, e_at)
        row["at_stated_side"] = {"e": str(e_at), "certified": c_at["certified"],
                                 "margin_float": float(c_at["margin"]), "failed": c_at["failed"]}  # fmt: skip
        # N1: the stated side raised by 1e-5, e chosen for that side.
        e_up = (k - end - F(1, 100000)) / c["M"]
        c_up = criterion(k, j, w, d, beta, e_up)
        row["N1_stated_plus_1e-5"] = {"certified": c_up["certified"],
                                      "margin_float": float(c_up["margin"]), "failed": c_up["failed"]}  # fmt: skip
        # N2: the side raised to the ceiling k sqrt(n / (k^2 - sigma)), rounded down.
        ceil6 = F(math.isqrt(k * k * n * 10**12 * SIGMA.denominator
                             // (k * k * SIGMA.denominator - SIGMA.numerator)), 10**6)  # fmt: skip
        c_ce = criterion(k, j, w, d, beta, (k - ceil6) / c["M"])
        row["N2_at_ceiling"] = {"ceiling_6": str(ceil6), "certified": c_ce["certified"],
                                "margin_float": float(c_ce["margin"])}  # fmt: skip
        ok = ok and not c_ce["certified"]
        # N3: the mass raised by 4/10000.
        c_s = criterion(k, j, w, d, beta, e, sigma=SIGMA - F(4, 10000))
        row["N3_sigma_lowered_4e-4"] = {"certified": c_s["certified"], "margin_float": float(c_s["margin"])}
        # Sensitivity: the cost constant I raised by a tenth; R0 lowered by a hundredth.
        row["with_I_times_1.1"] = float(criterion(k, j, w, d, beta, e, i_const=I_NOTE * F(11, 10))["margin"])
        row["with_R0_minus_0.01"] = float(criterion(k, j, w, d, beta, e, r0=R0_NOTE - F(1, 100))["margin"])
        row["with_no_turn_cost"] = float(criterion(k, j, w, d, beta, e, i_const=F(0))["margin"])
        out["rows"].append(row)
    out["all_margins_above_0.00023"] = all(F(r["margin"]) > F("0.00023") for r in out["rows"])
    out["all_passed"] = ok
    return out


def run_reach() -> dict[str, Any]:
    """Float search over (w, d, beta, e), then an exact certificate. Not a proof of optimality."""
    r0, sig, i_c = float(R0_NOTE), float(SIGMA), float(I_NOTE)

    def side_and_margin(k: int, j: int, w: float, d: float, beta: float, e: float) -> tuple[float, float]:
        lam = 1 - e * beta - e
        if not (0 < d <= 0.75 and lam >= 0.95 and 2 * (d * lam) ** 2 > 1 and w * beta * lam > 0.0108):
            return -1.0, -1.0
        if not 1 <= w <= (k - 24 - 1.64) / 2:
            return -1.0, -1.0
        big_w = k - 25.64 - w
        big_t = big_w + beta * (k - 24 - 4 * d)
        big_m = big_w + beta * k
        eps = 3 * e / (16 * w * w * lam) + e * (1 + beta) / (4 * w * lam)
        big_g = k - 25.64 + 1.05 + 2 * d
        big_e = 2 * i_c / (lam - e) * (big_w - e * (big_w - w / 3) + 1 / (4 * w * lam) + big_g * eps)
        s_total = k - 24 + 2 * r0
        return k - e * big_m, sig + 2 * e * (big_t * s_total - big_e) - e * e * big_t**2 - (8 + j)

    def least_e(k: int, j: int, w: float, d: float, beta: float) -> float | None:
        lo, hi = 0.0, 0.049
        if side_and_margin(k, j, w, d, beta, hi)[1] <= 0:
            best = None
            for step in range(1, 50):
                if side_and_margin(k, j, w, d, beta, hi * step / 50)[1] > 0:
                    best = hi * step / 50
                    break
            if best is None:
                return None
            hi = best
        for _ in range(60):
            mid = (lo + hi) / 2
            if side_and_margin(k, j, w, d, beta, mid)[1] > 0:
                hi = mid
            else:
                lo = mid
        return hi

    out: dict[str, Any] = {"rows": []}
    rng = random.Random(1421)
    for k, j, w_s, d_s, beta_s, _e_s, end_s in CASES:
        best = (-1.0, 0.0, 0.0, 0.0, 0.0)
        w_top = (k - 25.64) / 2
        cands = [(float(w_s), float(d_s), float(beta_s))]
        for _ in range(6000):
            cands.append((rng.uniform(1, w_top), rng.uniform(0.7072, 0.75), 0.0))
        for w, d, beta0 in cands:
            beta = beta0
            e = 0.02
            for _ in range(12):  # beta just beyond the guard at the current e
                if beta0 == 0.0:
                    lam = 1 - e * (1 + beta) if beta else 1 - e
                    beta = 0.0108 / (w * lam) * (1 + 1e-9)
                got = least_e(k, j, w, d, beta)
                if got is None:
                    break
                if abs(got - e) < 1e-14:
                    break
                e = got
            else:
                got = e
            if got is None:
                continue
            side, margin = side_and_margin(k, j, w, d, beta, got)
            if margin > 0 and side > best[0]:
                best = (side, w, d, beta, got)
        side6 = F(math.floor(best[0] * 10**6), 10**6)
        w = F(round(best[1] * 10**4), 10**4)
        d = F(round(best[2] * 10**4), 10**4)
        beta = F(math.ceil(best[3] * 10**7), 10**7)
        cert: dict[str, Any] = {"certified": False}
        for _ in range(400):
            big_m = k - 24 - 2 * RHO - w + beta * k
            cert = criterion(k, j, w, d, beta, (k - side6) / big_m)
            if cert["certified"]:
                break
            side6 -= F(1, 10**6)
        out["rows"].append({
            "n": k * k - 8 - j, "k": k, "j": j, "stated": end_s,
            "float_best_side": best[0], "at": {"w": best[1], "d": best[2], "beta": best[3], "e": best[4]},
            "certified_side_6_places": str(side6), "certified": cert["certified"],
            "with": {"w": str(w), "d": str(d), "beta": str(beta)},
            "margin_float": float(cert["margin"]) if cert["certified"] else None,
            "certified_minus_stated": str(side6 - F(end_s)),
        })  # fmt: skip
    out["all_certified"] = all(r["certified"] for r in out["rows"])
    return out


def run_general() -> dict[str, Any]:
    out: dict[str, Any] = {"rows": []}
    ok = True
    sigma7 = F(2197817169088645079, 312500000000000000)
    for k0, a_s, r, w_s, beta_s, estar_s, ceil_a in UNIFORM:
        a_const, w, beta, e_star = F(a_s), F(w_s), F(beta_s), F(estar_s)
        d = D_UNIFORM

        def affine(k: Any, w: F = w, beta: F = beta, e_star: F = e_star, r: int = r,
                   a_const: F = a_const, d: F = d) -> Any:  # fmt: skip
            lam_s = 1 - e_star * beta - e_star
            big_w = k - 24 - 2 * RHO - w
            big_t = big_w + beta * (k - 24 - 4 * d)
            big_m = big_w + beta * k
            eps_s = 3 * e_star / (16 * w * w * lam_s) + e_star * (1 + beta) / (4 * w * lam_s)
            big_g = k - 24 - 2 * RHO + F("1.05") + 2 * d
            e_up = (2 * F("0.467") / (lam_s - e_star)) * (big_w + 1 / (4 * w * lam_s) + big_g * eps_s)
            return big_t * (k - F("17.208")) - e_up - big_m / (4 * r) - big_m * (k - a_const)

        v0, v1, v2 = affine(F(k0)), affine(F(k0 + 1)), affine(F(k0 + 2))
        row: dict[str, Any] = {
            "k0": k0, "A": a_s, "r": r, "w": w_s, "beta": beta_s, "e_star": estar_s,
            "affine_value_at_k0": float(v0), "slope": float(v1 - v0),
            "second_difference_zero": v2 - 2 * v1 + v0 == 0,
            "affine_positive_from_k0": v0 > 0 and v1 - v0 > 0,
            "ceil_A": ceil_a, "ceil_A_is_ceiling": ceil_a == math.ceil(a_const),
            "(8 - sigma7) r > A - 13.864": (8 - sigma7) * r > a_const - F("13.864"),
            "(8 - sigma7) r - (A - 13.864)": float((8 - sigma7) * r - (a_const - F("13.864"))),
        }  # fmt: skip
        ok = ok and row["affine_positive_from_k0"] and row["second_difference_zero"]
        # the note's side conditions, at k0 (the worst case for each, checked for every pair below)
        pairs = fails = 0
        least_margin: F | None = None
        worst_e = F(0)
        worst_guard: F | None = None
        worst_dl: F | None = None
        for k in range(k0, 401):
            j = 1
            while r * j <= k - ceil_a:
                big_m = k - 24 - 2 * RHO - w + beta * k
                e = F(j) / (2 * (k - a_const) * big_m)
                c = criterion(k, j, w, d, beta, e)
                pairs += 1
                if not c["certified"] or c["side"] != k - F(j) / (2 * (k - a_const)):
                    fails += 1
                if least_margin is None or c["margin"] < least_margin:
                    least_margin = c["margin"]
                worst_e = max(worst_e, e)
                g = w * beta * c["lam"] - F("0.0108")
                worst_guard = g if worst_guard is None else min(worst_guard, g)
                dl = 2 * (d * c["lam"]) ** 2 - 1
                worst_dl = dl if worst_dl is None else min(worst_dl, dl)
                j += 1
        assert least_margin is not None
        assert worst_guard is not None
        assert worst_dl is not None
        row["direct"] = {"pairs_k_le_400": pairs, "failures": fails,
                         "least_margin_float": float(least_margin), "largest_e_float": float(worst_e),
                         "e_star_covers_it": worst_e <= e_star,
                         "least_slack_w_beta_lambda": float(worst_guard),
                         "least_slack_2_d_lambda_sq": float(worst_dl)}  # fmt: skip
        ok = ok and fails == 0 and worst_e <= e_star
        # N4: outside the stated range.
        n4 = {}
        km = k0 - 1
        big_m = km - 24 - 2 * RHO - w + beta * km
        c = criterion(km, 1, w, d, beta, F(1) / (2 * (km - a_const) * big_m))
        n4["k0_minus_1_j_1"] = {"certified": c["certified"], "failed": c["failed"], "margin_float": float(c["margin"])}
        jx = (k0 - ceil_a) // r + 1
        big_m = k0 - 24 - 2 * RHO - w + beta * k0
        c = criterion(k0, jx, w, d, beta, F(jx) / (2 * (k0 - a_const) * big_m))
        n4["k0_one_more_j"] = {"j": jx, "certified": c["certified"], "failed": c["failed"],
                               "margin_float": float(c["margin"])}  # fmt: skip
        a_low = a_const - F(1, 100)
        c = criterion(k0, 1, w, d, beta, F(1) / (2 * (k0 - a_low) * big_m))
        n4["A_lowered_by_0.01_at_k0_j_1"] = {"certified": c["certified"], "margin_float": float(c["margin"])}
        cnt = bad = 0
        for k in range(k0, 401):
            j = 1
            while r * j <= k - ceil_a:
                bm = k - 24 - 2 * RHO - w + beta * k
                cnt += 1
                if not criterion(k, j, w, d, beta, F(j) / (2 * (k - a_low) * bm))["certified"]:
                    bad += 1
                j += 1
        n4["A_lowered_by_0.01_all_pairs"] = {"pairs": cnt, "not_certified": bad}
        row["N4"] = n4
        out["rows"].append(row)
    out["pairs_total"] = sum(r["direct"]["pairs_k_le_400"] for r in out["rows"])
    out["all_passed"] = ok
    return out


def inv_sqrt_bounds(x: F) -> tuple[F, F]:
    """Rational lower and upper bounds of 1 / sqrt(x), x > 0, to about 1e-15."""
    scale = 10**30
    q = x.numerator * scale // x.denominator  # floor(x * scale)
    lo_root = math.isqrt(q)  # <= sqrt(x) * 1e15
    hi_root = math.isqrt(q + 1) + 1  # >= sqrt(x) * 1e15
    return F(10**15, hi_root), F(10**15, lo_root)


def run_guards(cells: int = 400) -> dict[str, Any]:
    """Upper bounds, over boxes, of the two expressions of the note's page 10.

    With t = tan(theta) in [0, 1]: s = t / sqrt(1 + t^2) increases, a = (1 - t) / sqrt(1 + t^2)
    and u = 1 - t decrease, D1 = (1 + t) / sqrt(1 + t^2) increases.  The denominator
    t + r - t r increases in t and in r, and is at least r.
    """
    bound = F("0.0108")
    worst1 = worst2 = F(0)
    where1 = where2 = (F(0), F(0))
    for ti in range(cells):
        t0, t1 = F(ti, cells), F(ti + 1, cells)
        lo0, hi0 = inv_sqrt_bounds(1 + t0 * t0)
        lo1, hi1 = inv_sqrt_bounds(1 + t1 * t1)
        s_up = t1 * hi1
        a_up = (1 - t0) * hi0
        u_up = 1 - t0
        d1_up = (1 + t1) * hi1
        del lo0, lo1
        inner = a_up + (d1_up + F("0.014")) / F("0.95") - F("1.64")
        v2 = s_up / 4 * max(inner, F(0)) ** 2
        if v2 > worst2:
            worst2, where2 = v2, (t0, t1)
        for ri in range(cells):
            r0, r1 = F(ri, cells), F(ri + 1, cells)
            den_lo = t0 + r0 - t0 * r0
            frac = r1 if den_lo == 0 else min(r1, r1 * r1 / den_lo)
            v1 = s_up * a_up * a_up * u_up * frac * (1 - r0) / 2
            if v1 > worst1:
                worst1, where1 = v1, (t0, r0)
    return {
        "cells_per_axis": cells, "bound": str(bound),
        "first_guard_upper_bound_float": float(worst1), "first_at_t_r": [float(x) for x in where1],
        "second_guard_upper_bound_float": float(worst2), "second_at_t": [float(x) for x in where2],
        "first_guard_holds": worst1 <= bound, "second_guard_holds": worst2 <= bound,
        "all_passed": worst1 <= bound and worst2 <= bound,
    }  # fmt: skip


# ---------------------------------------------------------------------------- prices


def k_fn(v: float, s: float, c: float) -> float:
    """The note's K_gamma(v): -s a d/dgamma of the area of a centred unit square above v."""
    a, t, d1 = c - s, s / c, c + s
    sign = 1.0 if v >= 0 else -1.0
    v = abs(v)
    if 2 * v <= a:
        return sign * a * t * t * v
    if 2 * v < d1:
        r = (d1 / 2 - v) / s
        return sign * a * a * t / 2 * r * ((1 + t) * r - 1)
    return 0.0


def l_fn(v: float, s: float, c: float) -> float:
    """The note's L_gamma(v), the larger one-sided value at a break."""
    a, t, d1 = c - s, s / c, c + s
    v = abs(v)
    mid = a * (1 - t) / 2 * (2 * (1 + t) * ((d1 / 2 - v) / s) - 1)
    if 2 * v < a:
        return -a * t * t
    if 2 * v == a:
        return max(-a * t * t, mid)
    if 2 * v < d1:
        return mid
    if 2 * v == d1:
        return max(mid, 0.0)
    return 0.0


def area_above(v: float, s: float, c: float) -> float:
    a, d1 = c - s, c + s
    if v < 0:
        return 1.0 - area_above(-v, s, c)
    if 2 * v <= a:
        return 0.5 - v / c
    if 2 * v < d1:
        return (d1 / 2 - v) ** 2 / (2 * s * c)
    return 0.0


def chord(v: float, s: float, c: float) -> float:
    a, d1 = c - s, c + s
    v = abs(v)
    if 2 * v <= a:
        return 1.0 / c
    if 2 * v < d1:
        return (d1 / 2 - v) / (s * c)
    return 0.0


def eta_data(sm: dict[str, Any]) -> tuple[list[float], dict[int, float]]:
    mrow = [v / SCALE for v in sm["mrow"]]
    jumps = [mrow[0]] + [mrow[i] - mrow[i - 1] for i in range(1, 144)] + [1.0 - mrow[143]]
    ell = {i: v / SCALE for i, v in sm["ell"].items()}
    return jumps, ell


def a_gamma(y: float, s: float, c: float, jumps: list[float], ell: dict[int, float]) -> float:
    """The eta-integral of the horizontal chords of the unit square at height y."""
    half = (c + s) / 2
    lo = max(0, math.floor((y - half) * 12))
    hi = min(144, math.ceil((y + half) * 12))
    total = sum(jumps[i] for i in range(lo)) * 1.0  # cuts wholly below the square: area 1
    total += sum(jumps[i] * area_above(i / 12 - y, s, c) for i in range(lo, hi + 1))
    total += sum(w * chord(i - y, s, c) for i, w in ell.items())
    return total


def turn_value(y: float, s: float, c: float, jumps: list[float], ell: dict[int, float]) -> float:
    half = (c + s) / 2
    lo = max(0, math.floor((y - half) * 12))
    hi = min(144, math.ceil((y + half) * 12))
    total = sum(jumps[i] * k_fn(i / 12 - y, s, c) for i in range(lo, hi + 1))
    total += sum(w * l_fn(i - y, s, c) for i, w in ell.items() if abs(i - y) <= half)
    return total


def run_prices(r1399: Any, table: Path, prices: list[int]) -> dict[str, Any]:
    sm = strip_measure(r1399.load(table, 28))
    jumps, ell = eta_data(sm)
    out: dict[str, Any] = {"entries": len(prices), "all_nonnegative": min(prices) >= 0,
                           "zero_outside_8_to_203": all(prices[j] == 0 for j in range(208)
                                                        if j < 8 or j > 203)}  # fmt: skip
    # The envelope g and its integral, exactly: on [i/16, (i+1)/16] it is the largest price of
    # a bin j in 8..203 with |i - j| <= 12, for i >= 0.
    total = 0
    for i in range(0, 203 + 13):
        total += max((prices[j] for j in range(max(8, i - 12), min(203, i + 12) + 1)), default=0)
    integral = F(total, 16 * 1000)
    out["integral_of_g"] = str(integral)
    out["integral_is_I"] = integral == I_NOTE
    out["plain_sum_of_prices_over_16000"] = str(F(sum(prices), 16000))
    # The formulas against a finite difference of the chord integral.
    rng = random.Random(14210)
    worst_fd = 0.0
    for _ in range(4000):
        gam = rng.uniform(0.02, math.pi / 4 - 0.02)
        s, c = math.sin(gam), math.cos(gam)
        y = rng.uniform((c + s) / 2 + 0.01, 12.75)
        h = 1e-6
        up = a_gamma(y, math.sin(gam + h), math.cos(gam + h), jumps, ell)
        dn = a_gamma(y, math.sin(gam - h), math.cos(gam - h), jumps, ell)
        fd = -s * (c - s) * (up - dn) / (2 * h)
        worst_fd = max(worst_fd, abs(fd - turn_value(y, s, c, jumps, ell)))
    out["formula_vs_finite_difference_worst_abs"] = worst_fd
    # The cost inequality, sampled: a grid in the bin and in the angle, plus the heights at
    # which a cut or a line meets a break of the chord function.
    worst_slack = None
    worst_at: tuple[int, float, float] | None = None
    violations = 0
    samples = 0
    per_bin = []
    for j in range(8, 204):
        price = prices[j] / 1000
        best = -1e9
        best_at = (0.0, 0.0)
        ys = [j / 16 + (i / 20) / 16 for i in range(21)]
        for y in ys:
            for gi in range(1, 240):
                gam = (math.pi / 4) * gi / 240
                s, c = math.sin(gam), math.cos(gam)
                if 2 * y < c + s:
                    continue
                samples += 1
                v = turn_value(y, s, c, jumps, ell)
                if v > best:
                    best, best_at = v, (y, gam)
        # local refinement around the best grid point
        y0, g0 = best_at
        step_y, step_g = 1 / 320, math.pi / 960
        for _ in range(30):
            moved = False
            for dy, dg in ((step_y, 0), (-step_y, 0), (0, step_g), (0, -step_g)):
                y, gam = y0 + dy, g0 + dg
                if not (j / 16 <= y <= (j + 1) / 16 and 0 < gam < math.pi / 4):
                    continue
                s, c = math.sin(gam), math.cos(gam)
                if 2 * y < c + s:
                    continue
                samples += 1
                v = turn_value(y, s, c, jumps, ell)
                if v > best + 1e-15:
                    best, y0, g0, moved = v, y, gam, True
            if not moved:
                step_y /= 2
                step_g /= 2
        slack = price - best
        if best > price + 1e-12:
            violations += 1
        if worst_slack is None or slack < worst_slack:
            worst_slack, worst_at = slack, (j, y0, g0)
        per_bin.append({"j": j, "price": price, "largest_sampled": best, "at_Y": y0, "at_angle": g0})
    out["samples"] = samples
    out["bins_with_a_sample_above_the_price"] = violations
    out["least_slack"] = worst_slack
    out["least_slack_at_bin_Y_angle"] = worst_at
    out["bins"] = per_bin
    # Control: the same sample against the prices lowered by a quarter must fail somewhere.
    out["control_prices_times_0.75_bins_violated"] = sum(
        1 for b in per_bin if b["largest_sampled"] > 0.75 * b["price"] + 1e-12)  # fmt: skip
    out["all_passed"] = (out["integral_is_I"] and violations == 0 and out["all_nonnegative"]
                         and worst_fd < 1e-6 and out["control_prices_times_0.75_bins_violated"] > 0)  # fmt: skip
    return out


def main(argv: list[str]) -> int:
    mode, prog_dir, table, prices_path, out_path = argv[1], Path(argv[2]), Path(argv[3]), Path(argv[4]), Path(argv[5])
    if mode == "table":
        result = run_table(load_r1399(prog_dir), table)
    elif mode == "bounds":
        result = run_bounds()
    elif mode == "reach":
        result = run_reach()
    elif mode == "general":
        result = run_general()
    elif mode == "guards":
        result = run_guards()
    elif mode == "prices":
        result = run_prices(load_r1399(prog_dir), table, json.loads(prices_path.read_text()))
    else:
        raise SystemExit("unknown mode")
    out_path.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    brief = {k: v for k, v in result.items() if not isinstance(v, (list, dict))}
    sys.stdout.write(json.dumps(brief, indent=1) + "\n")
    if "all_passed" in result:
        return 0 if result["all_passed"] else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
