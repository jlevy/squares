"""Exact arithmetic of the three line certificates of issues 1523 and 1524, by lane-r1523.

The certificates are 53.txt (issue 1523), 54.txt (the body of issue 1524) and 54b.txt
(the 54.txt of the comment of 31 December on issue 1524), as r1523_fetch.sh names them.

It imports nothing of the certificates' producer and nothing of Joost de Winter's
programs; it uses the Python standard library only, with integers and fractions. The
certificate files are read as data.

What it decides for each certificate:

A. format: the file is ASCII digits, spaces and newlines; line 1 is n G N T h k; line 2
   holds h heights, line 3 holds k + 1 knots, and the rest is the folded table of
   ceil(h/2) rows by ceil(k/2) densities; the heights and knots are strictly increasing
   and symmetric about N/2; the densities are non-negative and at most 100 G.
B. the counting inequality: C = 2 sum_ij ceil(w_ij (K_j - K_{j-1}) / G) over the unfolded
   table, the margin n T - C, the true mass 2 sum_ij w_ij (K_j - K_{j-1}) / G as a
   fraction, and the true slack n T minus it.
C. the side N / G as a fraction, against the bound the issue states and against the
   verified lower bound of the case record on main.
D. the largest weight any closed 1.415 by 1.415 window holds, both directions counted,
   exactly, in units of 1/G^2, against 2^62 and 2^63; twice the largest weight the
   horizontal lines alone put in such a window, which bounds it from above and is the
   figure the review of 27 December tabulates; and the figure the checker itself
   computes (twice the sum over a 1.415 strip of each line's heaviest 1.415 stretch).
E. upright squares: the exact infimum over every closed axis-parallel unit square inside
   the board of the weight it holds, against T. This is the slope-zero slice of what the
   checker covers, decided here without the checker.
F. lineage: the same quantities for de Winter's witness at the same count on main, and
   how the two files differ (heights, knots, support of the table, ratio of densities,
   where the mass lies); for 54b.txt also against 54.txt.

Usage: r1523_arith.py DATA_DIR REPO OUT_JSON
"""

from __future__ import annotations

import bisect
import hashlib
import json
import re
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

G = 10**9
H = G // 2
WINDOW = 1415 * (G // 1000)
DW = "packing/resources/web/de-winter-eight-lower-bounds-2026-12-25/source/lower_bounds_dec22_lines"
CLAIMS: dict[str, dict[str, Any]] = {
    "53": {"n": 53, "bound": Fraction(191903, 25000), "gain": Fraction("0.00012574"), "margin": 8,
           "total": 49858979584, "threshold": 940735464, "side_units": 7676120000},
    "54": {"n": 54, "bound": Fraction(193471283, 25000000), "gain": Fraction("0.00029"), "margin": 2,
           "total": 18124646560, "threshold": 335641603, "side_units": 7738851320},
    "54b": {"n": 54, "bound": Fraction(193471533, 25000000), "gain": Fraction("0.0003"), "margin": 18,
            "total": 19076486832, "threshold": 353268275, "side_units": 7738861320},
}


class Cert:
    """One certificate, parsed strictly."""

    def __init__(self, path: Path) -> None:
        raw = path.read_bytes()
        self.bytes = len(raw)
        self.sha256 = hashlib.sha256(raw).hexdigest()
        self.problems: list[str] = []
        if not re.fullmatch(rb"[0-9 \n]*", raw):
            self.problems.append("bytes other than digits, spaces and newlines")
        if not raw.endswith(b"\n"):
            self.problems.append("no final newline")
        lines = raw.decode("ascii").split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        self.lines = len(lines)
        rows = [[int(t) for t in ln.split()] for ln in lines]
        head = rows[0]
        if len(head) != 6:
            raise SystemExit(f"{path}: header has {len(head)} numbers")
        self.n, self.g, self.N, self.T, self.h, self.k = head
        self.Y = rows[1]
        self.K = rows[2]
        self.a, self.b = (self.h + 1) // 2, (self.k + 1) // 2
        table = rows[3:]
        self.folded = table
        ok = self.problems.append
        if self.g != G:
            ok("G is not 10^9")
        if len(self.Y) != self.h:
            ok(f"{len(self.Y)} heights for h = {self.h}")
        if len(self.K) != self.k + 1:
            ok(f"{len(self.K)} knots for k = {self.k}")
        if len(table) != self.a or any(len(r) != self.b for r in table):
            ok("the table is not ceil(h/2) rows of ceil(k/2) densities, one row a line")
        if any(p >= q for p, q in zip(self.Y, self.Y[1:])):
            ok("heights not strictly increasing")
        if any(p >= q for p, q in zip(self.K, self.K[1:])):
            ok("knots not strictly increasing")
        if self.Y[0] < 0 or self.Y[-1] > self.N:
            ok("a height outside the board")
        if self.K[0] != 0 or self.K[-1] != self.N:
            ok("knots do not run from 0 to N")
        if any(p + q != self.N for p, q in zip(self.Y, reversed(self.Y))):
            ok("heights not symmetric")
        if any(p + q != self.N for p, q in zip(self.K, reversed(self.K))):
            ok("knots not symmetric")
        flat = [x for r in table for x in r]
        if min(flat) < 0 or max(flat) > 100 * G:
            ok("a density outside [0, 100 G]")
        if self.N % 2:
            ok("N is odd")
        # The unfolded table: row i of h, column j of k.
        self.rho = [
            [table[min(i, self.h - 1 - i)][min(j, self.k - 1 - j)] for j in range(self.k)]
            for i in range(self.h)
        ]
        self.cum: list[list[int]] = []
        for r in self.rho:
            c = [0]
            for j, d in enumerate(r):
                c.append(c[-1] + d * (self.K[j + 1] - self.K[j]))
            self.cum.append(c)

    def left(self, i: int, x: int) -> int:
        """Weight of line i to the left of x, in units of 1/G^2; x is clipped to the board."""
        if x <= 0:
            return 0
        if x >= self.N:
            return self.cum[i][-1]
        j = bisect.bisect_right(self.K, x) - 1
        return self.cum[i][j] + self.rho[i][j] * (x - self.K[j])

    def counting(self) -> dict[str, Any]:
        cost = 0
        true2 = 0  # in units of 1/G^2, both directions
        terms = 0
        for i in range(self.h):
            for j in range(self.k):
                q = self.rho[i][j] * (self.K[j + 1] - self.K[j])
                if q:
                    terms += 1
                cost += 2 * (-(-q // G))
                true2 += 2 * q
        true = Fraction(true2, G)  # in units of 1/G
        nt = self.n * self.T
        return {
            "n_times_T": nt,
            "rounded_total_C": cost,
            "margin_nT_minus_C": nt - cost,
            "true_total_in_units_of_1_over_G": str(true),
            "true_total_decimal": f"{float(true / G):.12f}",
            "true_slack_nT_minus_true": str(nt - true),
            "true_slack_decimal_units": f"{float(nt - true):.3f}",
            "rounding_loss_C_minus_true_units": f"{float(cost - true):.3f}",
            "nonzero_terms_unfolded_one_direction": terms,
            "relative_margin": f"{(nt - cost) / nt:.3e}",
            "relative_true_slack": f"{float((nt - true) / nt):.3e}",
            "counting_inequality_holds": 0 < cost < nt,
        }

    def window(self) -> dict[str, Any]:
        """Largest weight of a closed WINDOW by WINDOW window, both directions, exact."""
        r = WINDOW
        pts = sorted({p for v in (self.K, self.Y) for x in v for p in (x, x - r) if -r <= p <= self.N})
        # pre[a][i] = sum over lines below i of the weight of line on [p_a, p_a + r].
        pre = []
        for p in pts:
            acc = [0]
            for i in range(self.h):
                acc.append(acc[-1] + self.left(i, p + r) - self.left(i, p))
            pre.append(acc)
        rng = [(bisect.bisect_left(self.Y, p), bisect.bisect_right(self.Y, p + r)) for p in pts]
        best, at, one = -1, (0, 0), 0
        for ia in range(len(pts)):
            lo_a, hi_a = rng[ia]
            pa = pre[ia]
            for ib in range(ia, len(pts)):
                lo_b, hi_b = rng[ib]
                across, along = pa[hi_b] - pa[lo_b], pre[ib][hi_a] - pre[ib][lo_a]
                one = max(one, across, along)
                if across + along > best:
                    best, at = across + along, (pts[ia], pts[ib])
        # The checker's own figure, check.cpp lines 262 to 264.
        heaviest = []
        for i in range(self.h):
            m = 0
            j = 0
            for kk in range(self.k):
                while self.K[kk] - self.K[j + 1] >= r:
                    j += 1
                m = max(m, self.cum[i][kk + 1] - self.cum[i][j])
            heaviest.append(m)
        run, worst, j = 0, 0, 0
        for i in range(self.h):
            run += heaviest[i]
            while self.Y[i] - self.Y[j] > r:
                run -= heaviest[j]
                j += 1
            worst = max(worst, 2 * run)
        return {
            "window_units": r,
            "grid_points": len(pts),
            "exact_max_weight_units_of_1_over_G2": best,
            "exact_max_decimal": f"{best:.4e}",
            "at_lower_left_corner_units": list(at),
            "two_to_62": 2**62,
            "below_2_62": best < 2**62,
            "ratio_to_2_62": f"{best / 2**62:.4f}",
            "twice_the_largest_weight_of_one_direction": 2 * one,
            "twice_one_direction_decimal": f"{2 * one:.4e}",
            "twice_one_direction_below_2_62": 2 * one < 2**62,
            "checker_figure_2_run": worst,
            "checker_figure_decimal": f"{worst:.4e}",
            "checker_figure_below_2_63": worst < 2**63 - 1,
            "checker_figure_below_2_62": worst < 2**62,
        }

    def upright(self) -> dict[str, Any]:
        """Exact infimum of the weight of a closed upright unit square inside the board."""
        lo, hi = H, self.N - H
        pts = sorted({p for v in (self.K, self.Y) for x in v for p in (x - H, x + H) if lo <= p <= hi} | {lo, hi})
        m = len(pts)
        pre = []
        for p in pts:
            acc = [0]
            for i in range(self.h):
                acc.append(acc[-1] + self.left(i, p + H) - self.left(i, p - H))
            pre.append(acc)
        # Lines that an open cell (pts[c], pts[c+1]) of one coordinate holds throughout:
        # Y_i - H <= pts[c] and Y_i + H >= pts[c+1].
        cell = [
            (bisect.bisect_left(self.Y, pts[c + 1] - H), bisect.bisect_right(self.Y, pts[c] + H))
            for c in range(m - 1)
        ]
        target = self.T * G
        best: int | None = None
        at: tuple[int, int, int, int] = (0, 0, 0, 0)
        below = 0
        cells = 0
        for cx in range(m - 1):
            lox, hix = cell[cx]
            for cy in range(cx, m - 1):  # the weight is symmetric in x and y
                loy, hiy = cell[cy]
                cells += 1
                for ex in (cx, cx + 1):
                    hx = pre[ex][hiy] - pre[ex][loy] if hiy > loy else 0
                    for ey in (cy, cy + 1):
                        vy = pre[ey][hix] - pre[ey][lox] if hix > lox else 0
                        v = hx + vy
                        if v < target:
                            below += 1
                        if best is None or v < best:
                            best, at = v, (pts[ex], pts[ey], cx, cy)
        assert best is not None
        return {
            "breakpoints": m,
            "cells_checked_x_le_y": cells,
            "target_T_times_G": target,
            "infimum_units_of_1_over_G2": best,
            "infimum_over_target": str(Fraction(best, target)),
            "infimum_over_target_decimal": f"{best / target:.12f}",
            "slack_units_of_1_over_G": f"{(best - target) / G:.3f}",
            "at_centre_limit_units": [at[0], at[1]],
            "corner_values_below_target": below,
            "every_upright_square_holds_T": below == 0,
        }

    def shape(self) -> dict[str, Any]:
        flat = [x for r in self.folded for x in r]
        rows_used = sum(1 for r in self.rho if any(r))
        return {
            "n": self.n, "G": self.g, "N": self.N, "T": self.T, "h": self.h, "k": self.k,
            "bytes": self.bytes, "lines": self.lines, "sha256": self.sha256,
            "folded_rows": self.a, "folded_columns": self.b,
            "folded_entries": len(flat), "folded_nonzero": sum(1 for x in flat if x),
            "largest_density": max(flat), "heights_carrying_weight": rows_used,
            "format_problems": self.problems,
        }


def record_bound(repo: Path, n: int) -> Fraction:
    """verified_lower_bound.exact_form of the case record, read as text."""
    text = (repo / f"packing/frontier/n-{n:03d}.md").read_text(encoding="utf-8")
    m = re.search(r"^  verified_lower_bound:\n    value: '([^']+)'\n    exact_form: (\S+)\n", text, re.M)
    if not m:
        raise SystemExit(f"no verified_lower_bound in the case record of {n}")
    f = Fraction(m.group(2))
    if f != Fraction(m.group(1)):
        raise SystemExit(f"case record of {n}: value and exact_form differ")
    return f


def lineage(new: Cert, old: Cert) -> dict[str, Any]:
    out: dict[str, Any] = {
        "same_h_and_k": (new.h, new.k) == (old.h, old.k),
        "side_difference_units": new.N - old.N,
        "threshold_ratio_new_over_old": f"{new.T / old.T:.9f}",
    }
    if not out["same_h_and_k"]:
        return out
    d = new.N - old.N
    # A height or knot in the lower half is compared as it stands; the upper half follows
    # by symmetry, so only the lower half is listed.
    dy = [p - q for p, q in zip(new.Y[: new.a], old.Y[: old.a])]
    dk = [p - q for p, q in zip(new.K[: new.b + 1], old.K[: old.b + 1])]
    out["lower_half_heights_identical"] = sum(1 for x in dy if x == 0)
    out["lower_half_heights_moved"] = sum(1 for x in dy if x != 0)
    out["lower_half_height_moves_least_and_most_units"] = [min(dy), max(dy)]
    out["lower_half_heights_moved_by_the_whole_side_difference"] = sum(1 for x in dy if x == d)
    out["order_of_heights_and_knots_merged_is_the_same"] = (
        sorted(range(new.a + new.b + 1), key=lambda i: (new.Y[: new.a] + new.K[: new.b + 1])[i])
        == sorted(range(old.a + old.b + 1), key=lambda i: (old.Y[: old.a] + old.K[: old.b + 1])[i])
    )
    out["lower_half_knots_identical"] = sum(1 for x in dk if x == 0)
    out["lower_half_knots_moved"] = sum(1 for x in dk if x != 0)
    out["lower_half_knot_moves_least_and_most_units"] = [min(dk), max(dk)]
    fn = [x for r in new.folded for x in r]
    fo = [x for r in old.folded for x in r]
    both = [(x, y) for x, y in zip(fn, fo) if x and y]
    out["folded_entries"] = len(fn)
    out["nonzero_new"] = sum(1 for x in fn if x)
    out["nonzero_old"] = sum(1 for x in fo if x)
    out["nonzero_in_both"] = len(both)
    out["nonzero_only_new"] = sum(1 for x, y in zip(fn, fo) if x and not y)
    out["nonzero_only_old"] = sum(1 for x, y in zip(fn, fo) if y and not x)
    out["entries_equal"] = sum(1 for x, y in zip(fn, fo) if x == y)
    out["entries_equal_and_nonzero"] = sum(1 for x, y in both if x == y)
    ratios = sorted(x / y for x, y in both)
    if ratios:
        out["density_ratio_min"] = f"{ratios[0]:.6f}"
        out["density_ratio_median"] = f"{ratios[len(ratios) // 2]:.6f}"
        out["density_ratio_max"] = f"{ratios[-1]:.6f}"
        t = new.T / old.T
        out["entries_within_1e-6_of_threshold_ratio"] = sum(1 for r in ratios if abs(r / t - 1) < 1e-6)
        out["entries_within_1e-2_of_threshold_ratio"] = sum(1 for r in ratios if abs(r / t - 1) < 1e-2)
    # Mass, segment by segment over the unfolded tables, each file in units of its own
    # threshold: where the new mass lies, and how far the two measures are apart.
    mn = [[Fraction(new.rho[i][j] * (new.K[j + 1] - new.K[j]), new.T) for j in range(new.k)] for i in range(new.h)]
    mo = [[Fraction(old.rho[i][j] * (old.K[j + 1] - old.K[j]), old.T) for j in range(old.k)] for i in range(old.h)]
    tot_n = sum(x for r in mn for x in r)
    tot_o = sum(x for r in mo for x in r)
    on_old = sum(x for rn, ro in zip(mn, mo) for x, y in zip(rn, ro) if y)
    dist = sum(abs(x - y) for rn, ro in zip(mn, mo) for x, y in zip(rn, ro))
    out["share_of_new_mass_on_segments_de_winter_also_weights"] = f"{float(on_old / tot_n):.6f}"
    out["share_of_new_mass_on_segments_only_the_new_file_weights"] = f"{float(1 - on_old / tot_n):.6f}"
    out["mass_moved_between_the_two_as_share_of_de_winter_mass"] = f"{float(dist / tot_o / 2):.6f}"
    out["total_over_threshold_new_and_old"] = [f"{float(2 * tot_n / G):.9f}", f"{float(2 * tot_o / G):.9f}"]
    return out


def main() -> None:
    data, repo, out_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    result: dict[str, Any] = {}
    certs: dict[str, Cert] = {}
    for label, claim in CLAIMS.items():
        n = claim["n"]
        cert = certs[label] = Cert(data / f"{label}.txt")
        count = cert.counting()
        side = Fraction(cert.N, G)
        held = record_bound(repo, n)
        above = record_bound(repo, n + 1)
        old = Cert(repo / DW / "witnesses" / f"{n}.txt")
        entry: dict[str, Any] = {
            "file": cert.shape(),
            "counting": count,
            "claim": {
                "n_in_file": cert.n,
                "n_equals_stated": cert.n == n,
                "side_as_fraction": str(side),
                "stated_bound": str(claim["bound"]),
                "side_equals_stated_bound": side == claim["bound"],
                "side_units_equal_stated": cert.N == claim["side_units"],
                "threshold_equals_stated": cert.T == claim["threshold"],
                "threshold_is_least_with_nT_above_C": cert.T == count["rounded_total_C"] // n + 1,
                "rounded_total_equals_stated": count["rounded_total_C"] == claim["total"],
                "margin_equals_stated": count["margin_nT_minus_C"] == claim["margin"],
                "verified_lower_bound_on_main": str(held),
                "gain_over_main": str(side - held),
                "gain_equals_stated": side - held == claim["gain"],
                "exceeds_main": side > held,
                "verified_lower_bound_on_main_at_n_plus_1": str(above),
                "below_main_at_n_plus_1": side < above,
            },
            "window": cert.window(),
            "upright": cert.upright(),
            "de_winter_witness_on_main": {
                "file": old.shape(),
                "counting": old.counting(),
                "side_equals_main_bound": Fraction(old.N, G) == held,
                "window": old.window(),
                "upright": old.upright(),
            },
            "lineage": lineage(cert, old),
        }
        result[label] = entry
    result["54b"]["against_54_of_the_issue_body"] = lineage(certs["54b"], certs["54"])
    result["54b"]["claim"]["gain_over_the_issue_body"] = str(Fraction(certs["54b"].N - certs["54"].N, G))
    out_path.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    for n in CLAIMS:
        e = result[n]
        f, c, q = e["file"], e["counting"], e["claim"]
        print(f"== {n}.txt  {f['bytes']} bytes, {f['lines']} lines, sha256 {f['sha256']}")
        print(f"   header n {f['n']} G {f['G']} N {f['N']} T {f['T']} h {f['h']} k {f['k']}; format problems: {f['format_problems'] or 'none'}")
        print(f"   table {f['folded_rows']} x {f['folded_columns']}, {f['folded_nonzero']} of {f['folded_entries']} nonzero, {f['heights_carrying_weight']} heights carry weight")
        print(f"   C = {c['rounded_total_C']}, n T = {c['n_times_T']}, margin {c['margin_nT_minus_C']} (relative {c['relative_margin']})")
        print(f"   true total {c['true_total_decimal']}, true slack {c['true_slack_decimal_units']} units (relative {c['relative_true_slack']}), rounding loss {c['rounding_loss_C_minus_true_units']} units over {c['nonzero_terms_unfolded_one_direction']} terms")
        print(f"   side {q['side_as_fraction']} == stated {q['stated_bound']}: {q['side_equals_stated_bound']}; main holds {q['verified_lower_bound_on_main']}; gain {q['gain_over_main']} (stated: {q['gain_equals_stated']}); main at n+1 {q['verified_lower_bound_on_main_at_n_plus_1']}")
        print(f"   stated threshold, total, margin reproduced: {q['threshold_equals_stated']}, {q['rounded_total_equals_stated']}, {q['margin_equals_stated']}; T = floor(C/n) + 1: {q['threshold_is_least_with_nT_above_C']}")
        w = e["window"]
        print(f"   1.415 window: exact max {w['exact_max_decimal']} = {w['ratio_to_2_62']} of 2^62 (below: {w['below_2_62']}); twice one direction {w['twice_one_direction_decimal']}; checker's 2*run {w['checker_figure_decimal']} (below 2^63: {w['checker_figure_below_2_63']}, below 2^62: {w['checker_figure_below_2_62']})")
        u = e["upright"]
        print(f"   upright squares: infimum / (T G) = {u['infimum_over_target_decimal']}, slack {u['slack_units_of_1_over_G']} units of 1/G, {u['cells_checked_x_le_y']} cells, below target: {u['corner_values_below_target']}")
        d = e["de_winter_witness_on_main"]
        print(f"   de Winter's witness on main: N {d['file']['N']} T {d['file']['T']} margin {d['counting']['margin_nT_minus_C']} nonzero {d['file']['folded_nonzero']}; upright infimum / (T G) = {d['upright']['infimum_over_target_decimal']}; window {d['window']['exact_max_decimal']}, twice one direction {d['window']['twice_one_direction_decimal']}")
        print(f"   lineage: {json.dumps(e['lineage'])}")
        if "against_54_of_the_issue_body" in e:
            print(f"   against 54.txt of the issue body: {json.dumps(e['against_54_of_the_issue_body'])}")


if __name__ == "__main__":
    main()
