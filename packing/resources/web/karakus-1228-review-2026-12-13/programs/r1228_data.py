"""Lane r1228: exact facts of issue 1228's data and arithmetic, decided in rationals.

Clean-room: written from the paper (papers/how-little-can-half-a-unit-cost.tex at
f87a048), the verification README and PROVENANCE, before any program of the source was
read. It imports nothing from the source or from this repository's packages, and reads
the source's files as data.

What it decides, each in exact rational arithmetic:

- for each of the fifteen measures data/finite/<n>.txt: the strict parse (header
  `n F total`, rows `x0 y0 x1 y1 m` with 0 <= x0 < x1 <= F, 0 <= y0 < y1 <= F, m > 0),
  the row count against the paper's orbit count, the sum of the row masses against the
  header and the paper, n minus the total, and the frame F against the excluded side L
  of the paper's table and of inputs.txt;
- for field8.txt and field16.txt: the shapes, nonnegative integer entries, the
  symmetry of the corner array, the reversal invariance of every wall row, the corner
  sum against the paper, the mass of one wall period against T, the saving sigma
  against the paper and against 21/4 and 23/4, the wall rows whose every entry is at
  least 1, and E_i = h * sum_{j=i}^{i+K-1} rbar_j - 1 at every row (Section 5);
- for field16.txt: the envelope bound B of Section 6, recomputed from the paper's
  definition (the maximum over the first 23 normal cells, plus 2 beta, summed over runs
  of 23 cells along a wall with 2 to 6 periods), against 649050539567/32000000000;
- the arithmetic of the integrality step, of Theorem 6's inequality and shift count,
  and every bound of the issue's two tables from its rule.

Usage:
    python3 -I r1228_data.py DATA_DIR INPUTS_TXT OUT.json
where DATA_DIR holds finite/<n>.txt, field8.txt and field16.txt.
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
from fractions import Fraction as F
from pathlib import Path

# ---------------------------------------------------------------- the paper's tables

# Table "Local certificates": n -> (excluded side L, frame F, orbits, total mass).
PAPER_FINITE: dict[int, tuple[str, str, int, str]] = {
    37: ("6.5", "6.5", 613, "36.99998999997"),
    42: ("6.8729", "6.8725", 977, "41.99999"),
    50: ("7.4375", "7.4375", 553, "49.99998999989"),
    51: ("7.5", "7.5", 908, "50.99999"),
    65: ("8.366602", "8.364912948", 787, "64.9999999"),
    66: ("8.445", "8.445", 715, "65.99999000013"),
    67: ("8.5", "8.50008201", 536, "66.9999999"),
    74: ("8.8882", "8.8882", 505, "73.999999"),
    83: ("9.383", "9.380625", 728, "82.9999999"),
    84: ("9.45", "9.45", 817, "83.99998999982"),
    85: ("9.5", "9.5", 840, "84.9999989991"),
    93: ("9.9", "9.9", 501, "92.9999989996"),
    104: ("10.45", "10.45", 737, "103.99998999992"),
    105: ("10.5", "10.4997", 735, "104.999999"),
    127: ("11.5", "11.5", 1131, "126.9999900006"),
}

# Table of the arrays: K -> (m, T, beta, corner sum, saving).
PAPER_FIELDS: dict[int, tuple[int, F, F, int, F]] = {
    8: (42, F(21, 4), F("0.0007"), 16779288529296, F("5.2518716919")),
    16: (116, F(29, 4), F("0.00056"), 130770025879861, F("5.7503345627171875")),
}
DUNIT = 10**10
ENVELOPE_B = F(649050539567, 32000000000)

# The issue's first table: n -> new L (all strict).
ISSUE_SINGLE: dict[int, str] = {
    37: "6.5", 42: "6.8729", 50: "7.4375", 65: "8.366602", 66: "8.445", 67: "8.5",
    74: "8.8882", 83: "9.383", 84: "9.45", 85: "9.5", 93: "9.9", 104: "10.45", 127: "11.5",
}  # fmt: skip

# The issue's second table: count ranges -> strict lower endpoint.
ISSUE_FURTHER: list[tuple[int, int, F]] = [
    (128, 129, F(23, 2)),
    (151, 154, F(25, 2)),
    (177, 179, F(27, 2)),
    (180, 180, F(27, 2) + F(1, 1386)),
    (205, 206, F(29, 2)),
    (207, 208, F(29, 2) + F(1, 1386)),
    (235, 235, F(31, 2)),
    (236, 238, F(31, 2) + F(1, 1386)),
    (267, 270, F(33, 2) + F(1, 1386)),
    (301, 304, F(35, 2) + F(1, 1470)),
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tok(v: F) -> str:
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


def rational(text: str) -> F:
    """A strict rational token: an integer or p/q with q > 0, no signs other than '-', no spaces."""
    if not text or any(ch not in "0123456789/-" for ch in text):
        raise ValueError(f"not a rational token: {text!r}")
    if text.count("/") > 1:
        raise ValueError(f"not a rational token: {text!r}")
    if "/" in text:
        p, q = text.split("/")
        if not p or not q or int(q) <= 0:
            raise ValueError(f"not a rational token: {text!r}")
    return F(text)


# ---------------------------------------------------------------- measures


def read_measure(path: Path) -> dict[str, object]:
    lines = path.read_text(encoding="ascii").split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    head = lines[0].split(" ")
    if len(head) != 3:
        raise ValueError("header must be `n F total`")
    n = int(head[0])
    if str(n) != head[0]:
        raise ValueError("count must be a plain integer")
    frame, total = rational(head[1]), rational(head[2])
    rows: list[tuple[F, F, F, F, F]] = []
    for i, line in enumerate(lines[1:], start=2):
        parts = line.split(" ")
        if len(parts) != 5:
            raise ValueError(f"line {i}: five fields expected")
        x0, y0, x1, y1, m = (rational(p) for p in parts)
        rows.append((x0, y0, x1, y1, m))
    return {"n": n, "frame": frame, "total": total, "rows": rows}


def measure_facts(n: int, path: Path, inputs: dict[int, tuple[F, int]]) -> dict[str, object]:
    got = read_measure(path)
    rows = got["rows"]
    assert isinstance(rows, list)
    frame = got["frame"]
    total = got["total"]
    assert isinstance(frame, F) and isinstance(total, F)
    L_paper, F_paper, orbits, total_paper = PAPER_FINITE[n]
    L = F(L_paper)
    row_sum = sum((r[4] for r in rows), F(0))
    inside = all(0 <= x0 < x1 <= frame and 0 <= y0 < y1 <= frame and m > 0 for x0, y0, x1, y1, m in rows)
    degenerate = sum(1 for x0, y0, x1, y1, _ in rows if not (x0 < x1 and y0 < y1))
    nonpositive = sum(1 for r in rows if r[4] <= 0)
    in_low_triangle = sum(1 for x0, y0, x1, y1, _ in rows if x1 <= frame / 2 and y1 <= frame / 2)
    out: dict[str, object] = {
        "file": path.name,
        "sha256": sha256(path),
        "header_n": got["n"],
        "n_matches_file": got["n"] == n,
        "frame": tok(frame),
        "frame_is_paper": frame == F(F_paper),
        "excluded_side_paper": tok(L),
        "excluded_side_inputs_txt": tok(inputs[n][0]) if n in inputs else None,
        "inputs_flag": inputs[n][1] if n in inputs else None,
        "inputs_side_is_paper": n in inputs and inputs[n][0] == L and inputs[n][1] == 1,
        "frame_vs_side": "equal" if frame == L else ("frame smaller" if frame < L else "frame larger"),
        "half_difference": tok((L - frame) / 2),
        "rows": len(rows),
        "rows_is_paper_orbits": len(rows) == orbits,
        "row_mass_sum": tok(row_sum),
        "sum_is_header": row_sum == total,
        "header_is_paper": total == F(total_paper),
        "n_minus_total": tok(n - total),
        "n_minus_total_float": float(n - total),
        "total_below_n": total < n,
        "rows_inside_frame_positive": inside,
        "degenerate_rows": degenerate,
        "nonpositive_masses": nonpositive,
        "rows_in_lower_left_quadrant": in_low_triangle,
        "least_mass": tok(min(r[4] for r in rows)),
        "greatest_mass": tok(max(r[4] for r in rows)),
    }
    keys = [
        "n_matches_file", "frame_is_paper", "inputs_side_is_paper", "rows_is_paper_orbits",
        "sum_is_header", "header_is_paper", "total_below_n", "rows_inside_frame_positive",
    ]  # fmt: skip
    out["ok"] = all(out[k] is True for k in keys)
    return out


def read_inputs(path: Path) -> dict[int, tuple[F, int]]:
    out: dict[int, tuple[F, int]] = {}
    for line in path.read_text(encoding="ascii").splitlines():
        if not line.strip():
            continue
        a, b, c = line.split(" ")
        out[int(a)] = (F(int(b), 10**8), int(c))
    return out


# ---------------------------------------------------------------- fields


def read_field(path: Path, K: int, m: int) -> tuple[list[list[int]], list[list[int]]]:
    lines = path.read_text(encoding="ascii").split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    if len(lines) != 2 * m:
        raise ValueError(f"{path.name}: {len(lines)} lines, expected {2 * m}")
    table: list[list[int]] = []
    for line in lines:
        parts = line.split(" ")
        row = []
        for p in parts:
            if not p.isdigit():
                raise ValueError(f"{path.name}: entry {p!r} is not a nonnegative integer")
            row.append(int(p))
        table.append(row)
    corner, wall = table[:m], table[m:]
    if any(len(r) != m for r in corner) or any(len(r) != K for r in wall):
        raise ValueError(f"{path.name}: shapes")
    return corner, wall


def row_means(wall: list[list[int]], K: int) -> list[F]:
    """rbar_i = integral over one period of row i, as a density in units of 1."""
    return [F(sum(r), K * DUNIT) for r in wall]


def e_values(wall: list[list[int]], K: int, m: int) -> list[F]:
    """E_i = h * sum_{j=i}^{i+K-1} rbar_j - 1, with rbar_j = 1 beyond the array."""
    rbar = row_means(wall, K)
    h = F(1, K)
    out = []
    for i in range(m):
        s = sum((rbar[j] if j < m else F(1) for j in range(i, i + K)), F(0))
        out.append(h * s - 1)
    return out


def envelope_runs(corner: list[list[int]], wall: list[list[int]], K: int, m: int, beta: F, periods: int, depth_cells: int, run: int) -> dict[str, object]:
    """B for a wall of `periods` periods between two corners, by the paper's definition.

    Along one wall the tangential cells are: the corner's m cells, then `periods` copies
    of the wall's K columns, then the far corner's m cells in reverse. At tangential cell
    j the base envelope is the largest density over normal cells 0 .. depth_cells - 1.
    The corner array is symmetric, so either index may be the normal one. Two supplements
    add 2 beta everywhere. The integral over a run of `run` cells is (sum of the
    envelope cells) / K.
    """
    env: list[F] = []
    for j in range(m):
        env.append(F(max(corner[j][i] for i in range(depth_cells)), DUNIT))
    for _ in range(periods):
        for c in range(K):
            env.append(F(max(wall[i][c] for i in range(depth_cells)), DUNIT))
    for j in reversed(range(m)):
        env.append(F(max(corner[j][i] for i in range(depth_cells)), DUNIT))
    best = F(-1)
    where = -1
    for start in range(len(env) - run + 1):
        s = sum(env[start : start + run], F(0))
        if s > best:
            best, where = s, start
    base = best / K
    with_supp = base + 2 * beta * F(run, K)
    return {"periods": periods, "cells": len(env), "best_start": where, "base": tok(base), "with_two_supplements": tok(with_supp), "with_two_supplements_float": float(with_supp)}


def field_facts(K: int, path: Path) -> dict[str, object]:
    m, T, beta, corner_sum_paper, sigma_paper = PAPER_FIELDS[K]
    corner, wall = read_field(path, K, m)
    out: dict[str, object] = {"file": path.name, "sha256": sha256(path), "K": K, "m": m}
    out["m_is_KT"] = F(m) == K * T
    out["corner_symmetric"] = all(corner[i][j] == corner[j][i] for i in range(m) for j in range(m))
    out["corner_asymmetric_pairs"] = sum(1 for i in range(m) for j in range(i) if corner[i][j] != corner[j][i])
    out["wall_rows_reversal_invariant"] = all(r == r[::-1] for r in wall)
    cs = sum(sum(r) for r in corner)
    out["corner_sum"] = cs
    out["corner_sum_is_paper"] = cs == corner_sum_paper
    mC = F(cs, K * K * DUNIT)
    out["corner_mass"] = tok(mC)
    period = F(sum(sum(r) for r in wall), K * K * DUNIT)
    out["wall_period_mass"] = tok(period)
    out["wall_period_mass_is_T"] = period == T
    R = T + F(3, 2)
    sigma = 4 * (T * T - mC - R * R * beta)
    out["R"] = tok(R)
    out["sigma"] = tok(sigma)
    out["sigma_float"] = float(sigma)
    out["sigma_is_paper"] = sigma == sigma_paper
    out["sigma_minus_21_4"] = tok(sigma - F(21, 4))
    out["sigma_minus_23_4"] = tok(sigma - F(23, 4))
    out["sigma_above_21_4"] = sigma > F(21, 4)
    out["sigma_above_23_4"] = sigma > F(23, 4)
    full = [i for i, r in enumerate(wall) if all(v >= DUNIT for v in r)]
    out["wall_rows_all_at_least_one"] = full
    tail = 1 if K == 8 else 3
    out["last_rows_at_least_one"] = all(i in full for i in range(m - tail, m))
    out["y_star"] = tok(F(m - tail, K))
    E = e_values(wall, K, m)
    out["E_min"] = tok(min(E))
    out["E_all_nonnegative"] = all(e >= 0 for e in E)
    out["E_zero_rows"] = [i for i, e in enumerate(E) if e == 0]
    out["E_negative_rows"] = [i for i, e in enumerate(E) if e < 0]
    out["E"] = [tok(e) for e in E]
    out["largest_density"] = float(F(max(max(r) for r in corner + wall), DUNIT))
    out["wall_zero_rows_from_wall"] = next(i for i, r in enumerate(wall) if any(r))
    if K == 16:
        runs = [envelope_runs(corner, wall, K, m, beta, p, 23, 23) for p in (2, 3, 4, 5, 6)]
        out["envelope_runs"] = runs
        B3 = F(runs[1]["with_two_supplements"])
        out["envelope_B"] = tok(B3)
        out["envelope_B_is_paper"] = B3 == ENVELOPE_B
        out["envelope_same_for_3_to_6_periods"] = len({r["with_two_supplements"] for r in runs[1:]}) == 1
        out["envelope_2_periods_not_above"] = F(runs[0]["with_two_supplements"]) <= B3
        out["envelope_below_20_3"] = B3 < F(203, 10)
        out["depth_23_cells_cover_sqrt2"] = F(23, 16) ** 2 > 2
    keys = ["m_is_KT", "corner_symmetric", "wall_rows_reversal_invariant", "corner_sum_is_paper",
            "wall_period_mass_is_T", "sigma_is_paper", "last_rows_at_least_one", "E_all_nonnegative"]  # fmt: skip
    keys.append("sigma_above_21_4" if K == 8 else "sigma_above_23_4")
    if K == 16:
        keys += ["envelope_B_is_paper", "envelope_same_for_3_to_6_periods", "envelope_2_periods_not_above", "envelope_below_20_3"]
    out["ok"] = all(out[k] is True for k in keys)
    return out


# ---------------------------------------------------------------- arithmetic


def sqrt2_bounds() -> tuple[F, F]:
    lo, hi = F(14142135, 10**7), F(14142136, 10**7)
    assert lo * lo < 2 < hi * hi
    return lo, hi


def arithmetic(sigma8: F, sigma16: F) -> dict[str, object]:
    out: dict[str, object] = {}
    # integrality: N <= ab - sigma < ab - 21/4 for squares, all four parities for rectangles
    rows = []
    for k in range(12, 40):
        for ell in range(12, 40):
            ab = (k + F(1, 2)) * (ell + F(1, 2))
            bound8 = ab - sigma8  # N <= this
            n8 = math.floor(bound8)  # checked below to be no integer, so N <= n8 < bound8
            want8 = k * ell + (k + ell + 1) // 2 - 6
            ok = n8 == want8 and bound8 != n8
            if k >= 16 and ell >= 16:
                bound16 = ab - sigma16
                n16 = math.floor(bound16)
                want16 = k * ell + (k + ell) // 2 - 6
                ok = ok and n16 == want16 and bound16 != n16
            rows.append(ok)
    out["rectangle_counts_k_l_12_to_39"] = all(rows)
    sq = []
    for k in range(12, 400):
        L = k + F(1, 2)
        sq.append(math.floor(L * L - sigma8) == k * k + k - 6 and L * L - F(21, 4) == k * k + k - 5)
    out["square_counts_k_12_to_399"] = all(sq)
    out["grid_waste_below_25_4_for_k_below_6"] = all((k + F(1, 2)) ** 2 - k * k < F(25, 4) for k in range(6))
    out["grid_waste_at_k_6"] = tok(F(13, 2) ** 2 - 36)
    # Theorem 6 (gain), with d = 1/(84 L), L >= 33/2
    lo, hi = sqrt2_bounds()
    d_max = F(1, 84) / F(33, 2)
    out["d_at_k16"] = tok(d_max)
    out["normal_interval_below_0_21"] = (hi - 1 + d_max) / 2 < F(21, 100)
    out["tangential_separation_above_0_977"] = 1 - F(21, 100) ** 2 > F(977, 1000) ** 2
    # 1 + (L + d - 1)/0.977 < 1.025 L  <=>  0.977 + L + d - 1 < 1.025*0.977*L ; true for L > 0 when d < 0.023
    out["shift_count_below_1_025L_all_L"] = d_max < F(23, 1000) and F(1025, 1000) * F(977, 1000) > 1
    gain_203 = 4 * F(1025, 1000) * F(203, 10) / 2 / 84  # times L*d = 1/84
    gain_B = 4 * F(1025, 1000) * ENVELOPE_B / 2 / 84
    out["gain_with_20_3"] = tok(gain_203)
    out["gain_with_B"] = tok(gain_B)
    out["paper_final_inequality"] = sigma16 - gain_203 > F(21, 4)
    out["paper_final_margin"] = float(sigma16 - gain_203 - F(21, 4))
    out["lean_gain_below_half"] = gain_B < F(1, 2)
    out["lean_final_inequality"] = sigma16 - F(1, 2) > F(21, 4)
    out["lean_final_margin"] = float(sigma16 - F(1, 2) - F(21, 4))
    out["sqrt2_below_23_16"] = F(23, 16) ** 2 > 2
    out["centre_offset_below_3_4"] = hi / 2 < F(3, 4)
    out["projection_below_3_2"] = hi < F(3, 2)
    out["one_over_84L"] = {"k16": tok(1 / (84 * F(33, 2))), "k17": tok(1 / (84 * F(35, 2)))}
    out["one_over_84L_is_1386_1470"] = 1 / (84 * F(33, 2)) == F(1, 1386) and 1 / (84 * F(35, 2)) == F(1, 1470)
    # gaps: p = a - 2T >= 2 exactly from k = 12 (T = 21/4) and k = 16 (T = 29/4)
    out["gap_k12"] = tok(12 + F(1, 2) - 2 * F(21, 4))
    out["gap_k11"] = tok(11 + F(1, 2) - 2 * F(21, 4))
    out["gap_k16"] = tok(16 + F(1, 2) - 2 * F(29, 4))
    out["gap_k15"] = tok(15 + F(1, 2) - 2 * F(29, 4))
    return out


def theorem_cases() -> list[dict[str, object]]:
    return [{"k": k, "n": k * k + k - 5, "side": tok(k + F(1, 2))} for k in range(6, 18)]


def issue_entries(theorem_bound: dict[int, F]) -> dict[str, object]:
    """Every entry of the issue's two tables from its rule; theorem_bound[n] for the twelve cases."""
    rows = []
    for n, L in ISSUE_SINGLE.items():
        rows.append({"n": n, "bound": tok(F(L)), "rule": "measure", "from": n, "ok": F(L) == F(PAPER_FINITE[n][0])})
    for lo, hi, bound in ISSUE_FURTHER:
        for n in range(lo, hi + 1):
            rule, src, ok = None, None, False
            if n in theorem_bound and theorem_bound[n] == bound:
                rule, src, ok = "theorem", n, True
            else:
                # deletion from the largest theorem count at or below n with the same bound
                cands = [c for c, b in theorem_bound.items() if c <= n and b == bound]
                if cands:
                    rule, src, ok = "deletion", max(cands), True
                else:
                    # border: j^2 + 11 + (16 - j)(16 + j) = 267, plus deletion
                    for j in (13, 14, 15):
                        base = j * j + 11
                        if base <= n <= j * j + 13 and bound == j + F(1, 2) + F(1, 1386):
                            X = j + F(1, 2) + F(1, 1386)
                            t = 16 - j
                            fits = 16 <= X + t and j <= X
                            added = t * 16 + j * t
                            src_count = base + added
                            ok = fits and added == 256 - j * j and src_count == 267
                            rule = "border" if n == base else "border+deletion"
                            src = 267
                            break
            rows.append({"n": n, "bound": tok(bound), "rule": rule, "from": src, "ok": ok})
    return {"rows": rows, "count": len(rows), "all_ok": all(r["ok"] for r in rows)}


def border_control() -> dict[str, object]:
    """K7: s(181) from j = 13 with t = 2 should not reach 267 (refused by the count)."""
    j, t = 13, 2
    added = t * (j + t) + j * t
    return {"j": j, "t": t, "added": added, "reaches_267_from_181": 181 + added == 267, "refused": 181 + added != 267}


def main() -> int:
    data_dir, inputs_path, out_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    inputs = read_inputs(inputs_path)
    doc: dict[str, object] = {"program": "r1228_data.py", "inputs_txt_sha256": sha256(inputs_path)}
    measures = {n: measure_facts(n, data_dir / "finite" / f"{n}.txt", inputs) for n in sorted(PAPER_FINITE)}
    doc["measures"] = measures
    doc["measures_ok"] = all(m["ok"] for m in measures.values())
    doc["inputs_local_flags"] = sorted(n for n, (_, f) in inputs.items() if f == 1)
    doc["inputs_local_flags_are_the_fifteen"] = doc["inputs_local_flags"] == sorted(PAPER_FINITE)
    fields = {K: field_facts(K, data_dir / f"field{K}.txt") for K in (8, 16)}
    doc["fields"] = fields
    doc["fields_ok"] = all(f["ok"] for f in fields.values())
    s8, s16 = F(str(fields[8]["sigma"])), F(str(fields[16]["sigma"]))
    doc["arithmetic"] = arithmetic(s8, s16)
    cases = theorem_cases()
    doc["theorem_cases"] = cases
    tb: dict[int, F] = {}
    for c in cases:
        k = int(c["k"])
        L = k + F(1, 2)
        tb[int(c["n"])] = L + 1 / (84 * L) if k >= 16 else L
    doc["issue_entries"] = issue_entries(tb)
    doc["border_control_K7"] = border_control()
    a = doc["arithmetic"]
    assert isinstance(a, dict)
    doc["ok"] = bool(
        doc["measures_ok"] and doc["fields_ok"] and doc["inputs_local_flags_are_the_fifteen"]
        and all(v is True for k, v in a.items() if isinstance(v, bool))
        and doc["issue_entries"]["all_ok"] and doc["border_control_K7"]["refused"]
    )  # fmt: skip
    Path(out_path).write_text(json.dumps(doc, indent=1) + "\n")
    bad = [n for n, m in measures.items() if not m["ok"]]
    print(f"DATA ok={doc['ok']} measures_bad={bad} sigma8={float(s8)} sigma16={float(s16)} "
          f"E_min8={fields[8]['E_min']} E_min16={fields[16]['E_min']} B={fields[16].get('envelope_B')} "
          f"entries={doc['issue_entries']['count']}")  # fmt: skip
    return 0 if doc["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
