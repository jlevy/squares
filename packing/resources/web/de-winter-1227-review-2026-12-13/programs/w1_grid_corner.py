#!/usr/bin/env python3
"""Clean-room exact-rational Grid (W2) and Corner (W4) verifier for #1227.

Run with CPython 3.14.7 (`-I`, standard library only). Written solely from
`rows/Grid-rows.md`, `11-cases/grid/Proof.md`, and `11-cases/grid/Corner.md`.
Verifies the 4 regenerated grid enclosures (1608, 2079, 3353, 6420), all 1,024
tridiagonal matrices, all 76,606 regenerated inequalities and 289 Farkas integer
contradiction certificates, plus corner row 6431 in BOTH coordinate frames
(untransposed and transposed) along with all analytic inequalities and tamper controls.
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import pathlib
import sys
from fractions import Fraction


def ceil_m(x: Fraction, m: int) -> Fraction:
    """Return ceil(m * x) / m exactly."""
    v = x * m
    n = v.numerator
    d = v.denominator
    q = (n + d - 1) // d if n >= 0 else -((-n) // d)
    return Fraction(q, m)


def floor_m(x: Fraction, m: int) -> Fraction:
    """Return floor(m * x) / m exactly."""
    v = x * m
    n = v.numerator
    d = v.denominator
    q = n // d if n >= 0 else -((-n + d - 1) // d)
    return Fraction(q, m)


def ceil_int(x: Fraction) -> int:
    n, d = x.numerator, x.denominator
    return (n + d - 1) // d if n >= 0 else -((-n) // d)


def nonuniform_t(j: int, g: int) -> Fraction:
    """Exact nonuniform grid map f(j/g) from Grid-rows.md §1."""
    x = Fraction(min(j, g - j), g)
    t = x / 4
    if x > Fraction(1, 6):
        t += (x - Fraction(1, 6)) / 4
    if x > Fraction(1, 3):
        t += 7 * (x - Fraction(1, 3)) / 4
    if 2 * j > g:
        t = 1 - t
    return t


def grid_bin_params(g: int) -> tuple[list[Fraction], list[Fraction], list[tuple[Fraction, Fraction]]]:
    """Return (e_w, f_w, (c_j, s_j)) for nonuniform grid g."""
    cs: list[tuple[Fraction, Fraction]] = []
    for j in range(g + 1):
        t = nonuniform_t(j, g)
        den = 1 + t * t
        cs.append(((1 - t * t) / den, (2 * t) / den))
    ew: list[Fraction] = []
    fw: list[Fraction] = []
    for w in range(g):
        c0, s0 = cs[w]
        c1, s1 = cs[w + 1]
        if s1 <= c1:
            e = s1 / c1
        elif s0 >= c0:
            e = c0 / s0
        else:
            e = Fraction(1)
        f = min((c0 + s0 - 1) / 2, (c1 + s1 - 1) / 2)
        ew.append(e)
        fw.append(f)
    return ew, fw, cs


def read_q_enclosure(path: pathlib.Path) -> tuple[int, int, list[list[tuple[Fraction, Fraction, Fraction, Fraction] | None]]]:
    """Read Q-exported extrema file: header 'g 20 scale', then 20*g lines."""
    lines = [ln.strip() for ln in path.read_text().splitlines() if ln.strip()]
    g, nt, scale = (int(x) for x in lines[0].split())
    if nt != 20 or len(lines) != 1 + nt * g:
        raise ValueError(f"Malformed Q file {path}: g={g}, nt={nt}, lines={len(lines)}")
    boxes: list[list[tuple[Fraction, Fraction, Fraction, Fraction] | None]] = []
    idx = 1
    for _ in range(nt):
        tile_bins: list[tuple[Fraction, Fraction, Fraction, Fraction] | None] = []
        for _ in range(g):
            parts = lines[idx].split()
            idx += 1
            if parts[0] == "0":
                tile_bins.append(None)
            else:
                x0 = Fraction(int(parts[1]), scale)
                x1 = Fraction(-int(parts[2]), scale)
                y0 = Fraction(int(parts[3]), scale)
                y1 = Fraction(-int(parts[4]), scale)
                tile_bins.append((x0, x1, y0, y1))
        boxes.append(tile_bins)
    return g, scale, boxes


# ==================== PART 1: CLEAN-ROOM GRID (W2) ====================


def verify_grid_case(
    label: str,
    q_path: pathlib.Path,
    cert_path: pathlib.Path,
    tamper: str | None = None,
) -> dict[str, object]:
    g, _scale, raw_boxes = read_q_enclosure(q_path)
    if tamper == "enlarge_box":
        # Tamper control: enlarge tile 0's first live bin x1 by +0.5
        for w, b in enumerate(raw_boxes[0]):
            if b is not None:
                raw_boxes[0][w] = (b[0], b[1] + Fraction(1, 2), b[2], b[3])
                break

    ew, fw, _cs = grid_bin_params(g)

    # Assign each tile to its unique cell p = (x, y) in {0..4}^2
    cell_to_tile: dict[tuple[int, int], int] = {}
    tile_box: dict[tuple[int, int], tuple[Fraction, Fraction, Fraction, Fraction]] = {}
    cell_bins: dict[tuple[int, int], list[tuple[int, tuple[Fraction, Fraction, Fraction, Fraction]]]] = {}
    for t in range(20):
        live = [(w, b) for w, b in enumerate(raw_boxes[t]) if b is not None]
        if not live:
            raise AssertionError(f"{label}: tile {t} has no live bin")
        x0 = min(b[0] for _, b in live)
        x1 = max(b[1] for _, b in live)
        y0 = min(b[2] for _, b in live)
        y1 = max(b[3] for _, b in live)
        px = math.floor(x0)
        py = math.floor(y0)
        if not (0 <= px <= 4 and 0 <= py <= 4):
            raise AssertionError(f"{label}: tile {t} cell out of range ({px},{py})")
        if not (px < x0 <= x1 < px + 1 and py < y0 <= y1 < py + 1):
            raise AssertionError(f"{label}: tile {t} box crosses cell ({px},{py}) boundary")
        p = (px, py)
        if p in cell_to_tile:
            raise AssertionError(f"{label}: duplicate cell {p}")
        cell_to_tile[p] = t
        tile_box[p] = (x0, x1, y0, y1)
        cell_bins[p] = live

    # Vacancy permutation v[x] = vacant row in column x
    vac: list[int] = []
    for x in range(5):
        missing = [y for y in range(5) if (x, y) not in cell_to_tile]
        if len(missing) != 1:
            raise AssertionError(f"{label}: column {x} missing {missing}")
        vac.append(missing[0])
    if sorted(vac) != [0, 1, 2, 3, 4]:
        raise AssertionError(f"{label}: vacancies {vac} not a permutation")
    vac_inv = [0] * 5
    for x, y in enumerate(vac):
        vac_inv[y] = x

    sites = sorted(cell_to_tile.keys())  # lexicographic (x, y)
    sigma: dict[tuple[tuple[int, int], int], int] = {}
    for p in sites:
        x, y = p
        sigma[(p, 0)] = 1 if vac_inv[y] > x else -1
        sigma[(p, 1)] = 1 if vac[x] > y else -1

    # Compute D_{p,k}, C_{p,k}, e_p, E
    D: dict[tuple[tuple[int, int], int], Fraction] = {}
    C: dict[tuple[tuple[int, int], int], Fraction] = {}
    ep: dict[tuple[int, int], Fraction] = {}
    for p in sites:
        ep[p] = max(ew[w] for w, _ in cell_bins[p])
        for k in (0, 1):
            sg = sigma[(p, k)]
            pk = p[k]
            d_vals: list[Fraction] = []
            c_vals: list[Fraction] = []
            for w, b in cell_bins[p]:
                lo, hi = (b[0], b[1]) if k == 0 else (b[2], b[3])
                dkw = max(sg * (lo - pk - Fraction(1, 2)), sg * (hi - pk - Fraction(1, 2)))
                d_vals.append(dkw)
                c_vals.append(dkw - fw[w])
            D[(p, k)] = max(Fraction(0), max(d_vals))
            C[(p, k)] = ceil_m(max(Fraction(0), max(c_vals)), 1000)

    E = ceil_m(max(ep.values()), 1000)
    m = 1 + E * E / 4
    M = 1 + E * E / 2
    c0 = 1 - E * E / 2
    gamma = (1 - Fraction(3, 2) * E - E * E / 2) / (2 * (1 + E * E) ** 2)

    if not (0 < E <= Fraction(19, 100)):
        raise AssertionError(f"{label}: E={E} out of (0, 0.19]")

    def earlier_perp(p: tuple[int, int], k: int) -> list[tuple[int, int]]:
        t = 1 - k
        sgt = sigma[(p, t)]
        return [r for r in sites if r[k] == p[k] and (p[t] - r[t]) * sgt > 0]

    U_cap: dict[tuple[tuple[int, int], int], Fraction] = {}
    beta: dict[tuple[tuple[int, int], int], Fraction] = {}
    for p in sites:
        for k in (0, 1):
            ear = earlier_perp(p, k)
            u = max([Fraction(0)] + [D[(r, k)] for r in ear if sigma[(r, k)] == sigma[(p, k)]])
            U_cap[(p, k)] = u
            bt = ceil_m(M * (u + E / 2), 1000)
            beta[(p, k)] = bt
            if not (D[(p, k)] < Fraction(2, 5)):
                raise AssertionError(f"{label}: D[{p},{k}]={D[(p,k)]} >= 0.4")
            if not (bt < Fraction(1, 2)):
                raise AssertionError(f"{label}: beta[{p},{k}]={bt} >= 0.5")
            if not (4 * u * u * (1 + E * E) ** 3 < (1 - E) ** 2):
                raise AssertionError(f"{label}: U_cap monotonicity failed at {p},{k}")

    # Straight lines of cells: raw transverse spread < 0.4 and < 2*gamma, consecutive separation
    for k in (0, 1):
        t = 1 - k
        for line_idx in range(5):
            line_sites = sorted([p for p in sites if p[t] == line_idx], key=lambda q: q[k])
            t_lo = min(tile_box[p][2 * t] for p in line_sites)
            t_hi = max(tile_box[p][2 * t + 1] for p in line_sites)
            spread = t_hi - t_lo
            if not (spread < Fraction(2, 5) and spread < 2 * gamma):
                raise AssertionError(f"{label}: line spread {spread} failed on axis {k} line {line_idx}")
            for p1, p2 in zip(line_sites, line_sites[1:]):
                if p2[k] - p1[k] != 1:
                    continue
                min_adv = tile_box[p2][2 * k] - tile_box[p1][2 * k + 1]
                max_adv = tile_box[p2][2 * k + 1] - tile_box[p1][2 * k]
                if not (min_adv > E * spread and spread + E * max_adv < 1):
                    raise AssertionError(f"{label}: consecutive step failed {p1}->{p2}")

    # Section 2: Inward paths (8 paths * 32 sign choices = 256 tridiagonal matrices)
    matrices_checked = 0
    for t in (0, 1):
        k = 1 - t
        for cut_b in range(4):
            path = sorted([p for p in sites if 2 * p[t] + sigma[(p, t)] == 2 * cut_b + 1], key=lambda q: q[k])
            if len(path) != 5 or [p[k] for p in path] != [0, 1, 2, 3, 4]:
                raise AssertionError(f"{label}: inward path malformed at t={t}, b={cut_b}")
            ej = [ep[p] for p in path]
            R_val: dict[tuple[int, int], Fraction] = {}
            K_val: dict[tuple[int, int], Fraction] = {}
            for j, p in enumerate(path):
                ear = earlier_perp(p, k)
                for d in (-1, 1):
                    R_val[(j, d)] = max([Fraction(0)] + [D[(r, k)] for r in ear if sigma[(r, k)] == d])
                    extra = [
                        (D[(r, k)] if sigma[(r, k)] == d else Fraction(0))
                        + (D[(p, k)] if sigma[(p, k)] != d else Fraction(0))
                        for r in ear
                    ]
                    K_val[(j, d)] = ej[j] / 2 + max([Fraction(0)] + extra)

            for _round in range(6):
                delta = [Fraction(0)] * 5
                for j in range(5):
                    best_d = Fraction(0)
                    for d in (-1, 1):
                        kjd = K_val[(j, d)]
                        quad = Fraction(1, 2) / m - kjd
                        if quad <= 0:
                            raise AssertionError(f"{label}: 1/(2m) <= K at j={j}, d={d}")
                        en = ej[j - d] if 0 <= j - d < 5 else Fraction(0)
                        lin = kjd * en
                        # max of lin*z - quad*z^2 on [0, ej[j]]
                        for z in (Fraction(0), ej[j]):
                            val = lin * z - quad * z * z
                            if val > best_d:
                                best_d = val
                        zstar = lin / (2 * quad)
                        if 0 < zstar < ej[j]:
                            val = lin * zstar - quad * zstar * zstar
                            if val > best_d:
                                best_d = val
                    delta[j] = best_d

                new_K: dict[tuple[int, int], Fraction] = {}
                for j in range(5):
                    for d in (-1, 1):
                        kjd = K_val[(j, d)]
                        en = ej[j - d] if 0 <= j - d < 5 else Fraction(0)
                        s_del = sum((delta[r] for r in range(5) if d * (j - r) > 0), Fraction(0))
                        cand = ceil_m(
                            max(ej[j] / 2, R_val[(j, d)] + s_del + kjd * ej[j] * en + ej[j] * ej[j] * (1 + ej[j]) / 4),
                            1000,
                        )
                        new_K[(j, d)] = min(kjd, cand)
                K_val = new_K

            for signs in itertools.product((-1, 1), repeat=5):
                a_diag = [Fraction(1, 2) / m - K_val[(j, signs[j])] for j in range(5)]
                b_off = [
                    -max(
                        Fraction(0),
                        K_val[(j, 1)] if signs[j] == 1 else Fraction(0),
                        K_val[(j - 1, -1)] if signs[j - 1] == -1 else Fraction(0),
                    )
                    / 2
                    for j in range(1, 5)
                ]
                piv = a_diag[0]
                if piv <= 0:
                    raise AssertionError(f"{label}: nonpositive pivot 0")
                for j in range(1, 5):
                    piv = a_diag[j] - (b_off[j - 1] * b_off[j - 1]) / piv
                    if piv <= 0:
                        raise AssertionError(f"{label}: nonpositive pivot {j}")
                matrices_checked += 1

    # Section 3: Selection order
    site_set = set(sites)
    double_factors: list[list[dict[str, object]]] = []
    single_by_cut: dict[tuple[int, int], list[dict[str, object]]] = {}

    def make_chain(p1: tuple[int, int], p2: tuple[int, int], k: int) -> dict[str, object] | None:
        a, b = (p1, p2) if p1[k] < p2[k] else (p2, p1)
        if not (sigma[(a, k)] == 1 and sigma[(b, k)] == -1):
            return None
        t = 1 - k
        cut_i = a[k]
        rise_s = b[t] - a[t]
        d_c = (1 - 2 * k) * rise_s
        chain_sites: list[tuple[int, int]] = []
        for j in range(5):
            coord = [0, 0]
            coord[k] = j
            coord[t] = a[t] if j <= cut_i else b[t]
            pt = (coord[0], coord[1])
            if pt not in site_set:
                return None
            chain_sites.append(pt)
        outward: list[int] = []
        for j in range(5):
            expected_s = rise_s if j <= cut_i else -rise_s
            if sigma[(chain_sites[j], t)] != expected_s:
                outward.append(j)
        return {
            "k": k,
            "t": t,
            "cut": cut_i,
            "rise": rise_s,
            "frame_sign": d_c,
            "sites": chain_sites,
            "outward": outward,
            "outward_set": set(outward),
        }

    for p in sites:
        x, y = p
        for q in ((x + 1, y - 1), (x + 1, y + 1)):
            if q not in site_set:
                continue
            opts = [ch for k in (0, 1) if (ch := make_chain(p, q, k)) is not None]
            if len(opts) == 2:
                double_factors.append(opts)
            elif len(opts) == 1:
                ch = opts[0]
                key = (int(ch["k"]), int(ch["cut"]))  # type: ignore[arg-type]
                single_by_cut.setdefault(key, []).append(ch)

    selections: list[list[dict[str, object]]] = []
    all_cuts = [(k, i) for k in (0, 1) for i in range(4)]
    for dbl_choice in itertools.product(*double_factors):
        covered = {(int(ch["k"]), int(ch["cut"])) for ch in dbl_choice}  # type: ignore[arg-type]
        rem_cuts = [ck for ck in all_cuts if ck not in covered]
        rem_factors = [single_by_cut.get(ck, []) for ck in rem_cuts]
        for sgl_choice in itertools.product(*rem_factors):
            selections.append(list(dbl_choice) + list(sgl_choice))

    certs = json.loads(cert_path.read_text())
    if len(certs) != len(selections):
        raise AssertionError(f"{label}: selection count {len(selections)} != certs {len(certs)}")

    # Sections 4 & 5: Build rows, check Farkas certificates, and hash serialized rows
    total_rows = 0
    total_mult_entries = 0
    serialized_chunks: list[bytes] = []

    for sel_idx, chains in enumerate(selections):
        rows: list[tuple[bool, dict[int, Fraction]]] = []
        free_arcs: list[tuple[tuple[int, int], tuple[int, int]]] = []
        site_occs: dict[tuple[int, int], list[tuple[int, int]]] = {}
        site_order: list[tuple[int, int]] = []
        pins: dict[tuple[tuple[int, int], int], list[tuple[int, int]]] = {}
        zero_keys: set[tuple[tuple[int, int], int]] = set()

        def add_row(strict: bool, terms: list[tuple[int, Fraction]]) -> None:
            mp: dict[int, Fraction] = {}
            for col, val in terms:
                if val == 0:
                    continue
                mp[col] = mp.get(col, Fraction(0)) + val
            # Remove exact zeros
            mp = {col: val for col, val in mp.items() if val != 0}
            rows.append((strict, mp))

        # First group
        for a, ch in enumerate(chains):
            cut_i = int(ch["cut"])  # type: ignore[arg-type]
            k = int(ch["k"])  # type: ignore[arg-type]
            ch_sites: list[tuple[int, int]] = ch["sites"]  # type: ignore[assignment]
            out_set: set[int] = ch["outward_set"]  # type: ignore[assignment]
            for j in range(5):
                p = ch_sites[j]
                if p not in site_occs:
                    site_occs[p] = []
                    site_order.append(p)
                site_occs[p].append((a, j))
                pins.setdefault((p, k), []).append((a, j))
                if j == cut_i or j == cut_i + 1:
                    add_row(False, [(7 * a + 5, Fraction(1)), (7 * a + j, Fraction(-1))])
                else:
                    r = j + 1 if j < cut_i else j - 1
                    add_row(False, [(7 * a + r, Fraction(1)), (7 * a + j, Fraction(-1))])
                    free_arcs.append(((a, j), (a, r)))
            add_row(
                False,
                [
                    (7 * a + cut_i, Fraction(1)),
                    (7 * a + cut_i + 1, Fraction(1)),
                    (7 * a + 5, Fraction(-1)),
                ],
            )
            # Two-terminal shortening (marked zero key)
            if cut_i not in out_set and (cut_i + 1) not in out_set:
                if cut_i == 0:
                    zero_keys.add((ch_sites[1], k))
                elif cut_i == 3:
                    zero_keys.add((ch_sites[3], k))

        # Arm ranges, lambda_a, c(p, t), R_a(j), h_a
        lam: list[Fraction] = []
        for a, ch in enumerate(chains):
            cut_i = int(ch["cut"])  # type: ignore[arg-type]
            t = int(ch["t"])  # type: ignore[arg-type]
            ch_sites = ch["sites"]  # type: ignore[assignment]
            out_set = ch["outward_set"]  # type: ignore[assignment]
            arm_ranges: list[Fraction] = []
            for ranks in (range(0, cut_i + 1), range(cut_i + 1, 5)):
                vals = [Fraction(0)] + [
                    (-D[(ch_sites[j], t)] if j in out_set else D[(ch_sites[j], t)])
                    for j in ranks
                ]
                arm_ranges.append(max(vals) - min(vals))
            wa = max(arm_ranges)
            la = floor_m(gamma - wa / 2 - E / 4, 1000)
            if la <= 0:
                raise AssertionError(f"{label} sel {sel_idx} chain {a}: lambda_a={la} <= 0")
            lam.append(la)

        c_key: dict[tuple[tuple[int, int], int], Fraction] = {}
        for ch in chains:
            t = int(ch["t"])  # type: ignore[arg-type]
            ch_sites = ch["sites"]  # type: ignore[assignment]
            for j in ch["outward"]:  # type: ignore[attr-defined]
                key = (ch_sites[j], t)
                if key not in c_key:
                    c_key[key] = C[key]

        def compute_R(a: int, j: int, ck_map: dict[tuple[tuple[int, int], int], Fraction]) -> Fraction:
            ch = chains[a]
            cut_i = int(ch["cut"])  # type: ignore[arg-type]
            t = int(ch["t"])  # type: ignore[arg-type]
            ch_sites: list[tuple[int, int]] = ch["sites"]  # type: ignore[assignment]
            out_set: set[int] = ch["outward_set"]  # type: ignore[assignment]
            retained = set(range(j, 5)) if j <= cut_i else set(range(0, j + 1))
            left_max = max(
                [Fraction(0)] + [ck_map[(ch_sites[r], t)] for r in retained if r <= cut_i and r in out_set]
            )
            right_max = max(
                [Fraction(0)] + [ck_map[(ch_sites[r], t)] for r in retained if r > cut_i and r in out_set]
            )
            na = (1 if cut_i in out_set else 0) + (1 if (cut_i + 1) in out_set else 0)
            return max(Fraction(1, 100), left_max + right_max + na * E / 2)

        for _ in range(4):
            new_c: dict[tuple[tuple[int, int], int], Fraction] = {}
            for key, old_val in c_key.items():
                cands = [old_val]
                for a_pin, j_pin in pins.get(key, []):
                    cands.append(E * compute_R(a_pin, j_pin, c_key))
                new_c[key] = min(cands)
            c_key = new_c

        R_final = [[compute_R(a, j, c_key) for j in range(5)] for a in range(len(chains))]
        h_rate = [R_final[a][0] / lam[a] for a in range(len(chains))]

        # Second group & walk data
        fee_arcs: list[tuple[tuple[int, int], tuple[int, int], int]] = []
        labels: dict[tuple[int, int], list[tuple[int, ...]]] = {}
        for p in site_order:
            occs = site_occs[p]
            for u in occs:
                for v in occs:
                    if u == v:
                        continue
                    a, j = u
                    b, r = v
                    col_u = 7 * a + j
                    col_v = 7 * b + r
                    col_Tb = 7 * b + 6
                    col_Bb = 7 * b + 5
                    hb = h_rate[b]
                    if chains[a]["frame_sign"] == chains[b]["frame_sign"]:
                        add_row(False, [(col_v, Fraction(1)), (col_Tb, E), (col_u, Fraction(-1))])
                        add_row(
                            False,
                            [
                                (col_v, Fraction(1)),
                                (col_Bb, m * (hb + hb * hb / 4)),
                                (col_u, Fraction(-1)),
                            ],
                        )
                        fee_arcs.append((u, v, b))
                    else:
                        add_row(False, [(col_Tb, E / 2), (col_u, Fraction(-1))])
                        add_row(False, [(col_Bb, m * hb * hb / 4), (col_u, Fraction(-1))])
                        labels.setdefault(u, []).append((b,))

        # Walk order (up to 20 in-place sweeps)
        all_arcs: list[tuple[tuple[int, int], tuple[int, int], int | None]] = [
            (u, v, None) for u, v in free_arcs
        ] + [(u, v, fee) for u, v, fee in fee_arcs]
        for _sweep in range(20):
            inserted = False
            for u, v, fee in all_arcs:
                v_list = labels.get(v)
                if not v_list:
                    continue
                u_list = labels.setdefault(u, [])
                for lab in list(v_list):
                    cand = tuple(sorted(lab + ((fee,) if fee is not None else ())))
                    cand_sup = set(cand)
                    if any(set(old).issubset(cand_sup) for old in u_list):
                        continue
                    u_list[:] = [old for old in u_list if not cand_sup.issubset(set(old))]
                    u_list.append(cand)
                    inserted = True
            if not inserted:
                break

        # Third group (strict rows)
        for a, ch in enumerate(chains):
            cut_i = int(ch["cut"])  # type: ignore[arg-type]
            k = int(ch["k"])  # type: ignore[arg-type]
            t = int(ch["t"])  # type: ignore[arg-type]
            ch_sites = ch["sites"]  # type: ignore[assignment]
            out_list: list[int] = ch["outward"]  # type: ignore[assignment]
            out_set = ch["outward_set"]  # type: ignore[assignment]

            base_terms: list[tuple[int, Fraction]] = [(7 * a + 6, -lam[a])]
            for j in range(5):
                # rank r one step toward wall on that arm
                if j <= cut_i:
                    r = j - 1 if j > 0 else -1
                else:
                    r = j + 1 if j < 4 else -1
                if j in out_set:
                    # -P_j = +X_{aj}/2 - c0 * X_{ar}
                    base_terms.append((7 * a + j, Fraction(1, 2)))
                    if r >= 0:
                        base_terms.append((7 * a + r, -c0))
                else:
                    bt = beta[(ch_sites[j], k)]
                    base_terms.append((7 * a + j, -(Fraction(1, 2) - bt)))
                    if r >= 0:
                        base_terms.append((7 * a + r, -bt))

            alt_lists: list[list[list[tuple[int, Fraction]]]] = []
            for j in out_list:
                key = (ch_sites[j], t)
                alts: list[list[tuple[int, Fraction]]] = []
                if key in zero_keys:
                    alts.append([])
                else:
                    for b_pin, r_pin in pins.get(key, []):
                        coeff = m * R_final[b_pin][r_pin] / 2
                        alts.append([(7 * a + 5, coeff), (7 * b_pin + 5, coeff)])
                    if j == cut_i or j == cut_i + 1:
                        l1 = labels.get((a, cut_i), [])
                        l2 = labels.get((a, cut_i + 1), [])
                        for w1 in l1:
                            for w2 in l2:
                                comb = w1 + w2
                                alts.append([(7 * b_id + 6, c_key[key] / 2) for b_id in comb])
                    else:
                        succ = j + 1 if j < cut_i else j - 1
                        for w1 in labels.get((a, succ), []):
                            alts.append([(7 * b_id + 6, c_key[key] / 2) for b_id in w1])
                alt_lists.append(alts)

            if not out_list:
                add_row(True, base_terms)
            else:
                for prod_choice in itertools.product(*alt_lists):
                    terms = list(base_terms)
                    for piece in prod_choice:
                        terms.extend(piece)
                    add_row(True, terms)

        # Round rows (ceil(10000 * v), retaining rounded zeros if unrounded nonzero)
        rounded_rows: list[tuple[bool, dict[int, int]]] = []
        json_rows: list[list[object]] = []
        for strict, mp in rows:
            rmp = {col: ceil_int(val * 10000) for col, val in sorted(mp.items())}
            rounded_rows.append((strict, rmp))
            json_rows.append([strict, {str(col): val for col, val in rmp.items()}])

        total_rows += len(rounded_rows)
        serialized_chunks.append(
            json.dumps([label, sel_idx, json_rows], separators=(",", ":")).encode("utf-8")
        )

        # Verify Farkas certificate for this selection
        cert: list[list[int]] = certs[sel_idx]
        if tamper == "drop_strict" and sel_idx == 0:
            cert = [[ri, wt] for ri, wt in cert if not rounded_rows[ri][0]]
        elif tamper == "zero_weight" and sel_idx == 0:
            cert = [[ri, 0 if k == 0 else wt] for k, (ri, wt) in enumerate(cert)]

        prev_ri = -1
        has_strict = False
        col_sums: dict[int, int] = {}
        for ri, wt in cert:
            if ri <= prev_ri or ri < 0 or ri >= len(rounded_rows):
                raise AssertionError(f"{label} sel {sel_idx}: invalid row index {ri}")
            if wt <= 0:
                raise AssertionError(f"{label} sel {sel_idx}: nonpositive weight {wt}")
            prev_ri = ri
            total_mult_entries += 1
            strict, rmp = rounded_rows[ri]
            if strict:
                has_strict = True
            for col, coeff in rmp.items():
                col_sums[col] = col_sums.get(col, 0) + wt * coeff
        if not has_strict:
            raise AssertionError(f"{label} sel {sel_idx}: certificate has no strict row")
        for col, sm in col_sums.items():
            if sm > 0:
                raise AssertionError(f"{label} sel {sel_idx}: positive weighted sum {sm} in col {col}")

    return {
        "label": label,
        "vacancies": vac,
        "E": str(E),
        "matrices": matrices_checked,
        "selections": len(selections),
        "rows": total_rows,
        "mult_entries": total_mult_entries,
        "chunks": serialized_chunks,
    }


# ==================== PART 2: CLEAN-ROOM CORNER (W4) ====================


def sqrt_bounds(x: Fraction, bits: int = 120) -> tuple[Fraction, Fraction]:
    """Rigorous rational enclosure [lo, hi] of sqrt(x) for x >= 0."""
    if x == 0:
        return Fraction(0), Fraction(0)
    scale = 1 << bits
    num = x.numerator * x.denominator * (scale * scale)
    r = math.isqrt(num)
    den = x.denominator * scale
    lo = Fraction(r, den)
    hi = Fraction(r + 1, den) if r * r < num else lo
    assert lo * lo <= x <= hi * hi
    return lo, hi


def sin_cos_bounds(x: Fraction, terms: int = 10) -> tuple[tuple[Fraction, Fraction], tuple[Fraction, Fraction]]:
    """Alternating Taylor bounds for sin(x), cos(x) for 0 <= x <= 1."""
    assert 0 <= x <= 1
    s_lo = Fraction(0)
    s_hi = Fraction(0)
    p = x
    fact = 1
    for k in range(terms):
        term = p / fact
        if k % 2 == 0:
            s_hi = s_lo + term
            s_lo = s_lo + term
        else:
            s_lo = s_hi - term
            s_hi = s_hi - term
        p *= x * x
        fact *= (2 * k + 2) * (2 * k + 3)
    # Recompute cleanly: even partial sums are upper bounds, odd are lower bounds
    partial = Fraction(0)
    p = x
    fact = 1
    vals = []
    for k in range(terms):
        partial += (p / fact) if (k % 2 == 0) else -(p / fact)
        vals.append(partial)
        p *= x * x
        fact *= (2 * k + 2) * (2 * k + 3)
    sin_lo, sin_hi = min(vals[-2], vals[-1]), max(vals[-2], vals[-1])

    partial = Fraction(0)
    p = Fraction(1)
    fact = 1
    vals = []
    for k in range(terms):
        partial += (p / fact) if (k % 2 == 0) else -(p / fact)
        vals.append(partial)
        p *= x * x
        fact *= (2 * k + 1) * (2 * k + 2)
    cos_lo, cos_hi = min(vals[-2], vals[-1]), max(vals[-2], vals[-1])
    return (sin_lo, sin_hi), (cos_lo, cos_hi)


def atan_bounds(x: Fraction, terms: int = 24) -> tuple[Fraction, Fraction]:
    """Alternating Taylor bounds for arctan(x) for 0 <= x <= 1/2."""
    assert 0 <= x <= Fraction(1, 2)
    partial = Fraction(0)
    p = x
    vals = []
    for k in range(terms):
        partial += (p / (2 * k + 1)) if (k % 2 == 0) else -(p / (2 * k + 1))
        vals.append(partial)
        p *= x * x
    return min(vals[-2], vals[-1]), max(vals[-2], vals[-1])


def K_upper(a: Fraction) -> Fraction:
    """Upper bound on K(a) = (1 - c)(1 + a - 1/c)/a = (sqrt(1+a^2)-1)(1+a-sqrt(1+a^2)) / (a*sqrt(1+a^2))."""
    if a == 0:
        return Fraction(0)
    r_lo, r_hi = sqrt_bounds(1 + a * a)
    # 1 - c = (r - 1)/r <= (r_hi - 1)/r_lo
    # 1 + a - 1/c = 1 + a - r <= 1 + a - r_lo
    return (r_hi - 1) * (1 + a - r_lo) / (a * r_lo)


def derive_transpose_perm(
    boxes: list[list[tuple[Fraction, Fraction, Fraction, Fraction] | None]],
) -> list[int]:
    """Derive exact tile permutation under coordinate transposition (x, y) -> (y, x) from boxes."""
    centers: list[tuple[Fraction, Fraction]] = []
    for t in range(20):
        live = [b for b in boxes[t] if b is not None]
        cx = (min(b[0] for b in live) + max(b[1] for b in live)) / 2
        cy = (min(b[2] for b in live) + max(b[3] for b in live)) / 2
        centers.append((cx, cy))
    perm: list[int] = []
    for t in range(20):
        tx, ty = centers[t][1], centers[t][0]
        best_j = min(range(20), key=lambda j: (centers[j][0] - tx) ** 2 + (centers[j][1] - ty) ** 2)
        dist2 = (centers[best_j][0] - tx) ** 2 + (centers[best_j][1] - ty) ** 2
        if dist2 > Fraction(1, 25):
            raise AssertionError(f"Transpose match for tile {t} too far: dist2={float(dist2)}")
        perm.append(best_j)
    if sorted(perm) != list(range(20)):
        raise AssertionError(f"Derived transpose relabelling is not a bijection: {perm}")
    if not (perm[7] == 9 and perm[9] == 7):
        raise AssertionError(f"Transpose relabelling does not swap tiles 7 and 9: {perm[7]}, {perm[9]}")
    return perm


def verify_corner_analytic() -> dict[str, bool]:
    """Independently certify the key analytic inequalities in Corner.md."""
    checks: dict[str, bool] = {}
    sq2_lo, sq2_hi = sqrt_bounds(Fraction(2))

    # 1. Virtual wall term for p = 1: sqrt(2) - 3/2 - 0.016 > -0.102
    checks["virtual_wall_p1"] = (sq2_lo - Fraction(3, 2) - Fraction(16, 1000)) > Fraction(-102, 1000)

    # 2. Secant slope of phi(u) = sin u + cos u - 1 on [0.063, 0.454] > 0.705
    u1, u2 = Fraction(63, 1000), Fraction(454, 1000)
    (s1_lo, s1_hi), (c1_lo, c1_hi) = sin_cos_bounds(u1)
    (s2_lo, s2_hi), (c2_lo, c2_hi) = sin_cos_bounds(u2)
    phi1_hi = s1_hi + c1_hi - 1
    phi2_lo = s2_lo + c2_lo - 1
    checks["secant_slope_0705"] = (phi2_lo - phi1_hi) / (u2 - u1) > Fraction(705, 1000)

    # 3. Angle cap arctan(0.23) < 0.227
    _, at23_hi = atan_bounds(Fraction(23, 100))
    checks["atan_023_lt_0227"] = at23_hi < Fraction(227, 1000)

    # 4. B'(t) > 0 for |t| >= 0.23 (both regular and path (6,9), below and above 1)
    # Regular: |D| <= 0.433, |z_next| <= 0.23; (6,9): |D| <= 0.522, |z_next| <= 0.063
    r23_lo, r23_hi = sqrt_bounds(1 + Fraction(23, 100) ** 2)
    r063_lo, r063_hi = sqrt_bounds(1 + Fraction(63, 1000) ** 2)
    df_23_lo = Fraction(23, 100) / (2 * r23_hi)  # F'(0.23)/2 = t/(2*sqrt(1+t^2)) > 0.11
    checks["F_prime_half_at_023"] = df_23_lo > Fraction(11, 100)
    dh_reg_lo = (1 - Fraction(23, 100)) / (2 * r23_hi)
    dh_69_lo = (1 - Fraction(63, 1000)) / (2 * r063_hi)
    checks["B_prime_reg_below1"] = df_23_lo + dh_reg_lo > Fraction(433, 1000)
    checks["B_prime_69_below1"] = df_23_lo + dh_69_lo > Fraction(522, 1000)
    df_1_lo = Fraction(1, 2) / sq2_hi  # F'(1)/2 = 1/(2*sqrt(2)) > 0.35
    checks["F_prime_half_at_1"] = df_1_lo > Fraction(35, 100)
    # For t > 1: d/dt f(1/t) = -(1/t^2) * (1 - 1/t) / (2*(1 + 1/t^2)^(3/2)) >= -max_{[0,1]} u^2(1-u)/2 = -2/27 > -0.075
    checks["f_inv_deriv_ge_neg0075"] = Fraction(-2, 27) > Fraction(-75, 1000)
    checks["B_prime_reg_above1"] = df_1_lo - Fraction(75, 1000) + dh_reg_lo > Fraction(433, 1000)
    checks["B_prime_69_above1"] = df_1_lo - Fraction(75, 1000) + dh_69_lo > Fraction(522, 1000)

    # 5. Exception x6 < 2.070: f(0.23) > 0.09, F(0.23)/2 > 0.012, B(+-0.23) > 0.04
    f23_lo = ((1 + Fraction(23, 100)) / r23_hi - 1) / 2
    F23_half_lo = (r23_lo - 1) / 2
    h_min_69 = (1 - Fraction(63, 1000) * Fraction(23, 100) + Fraction(23, 100) - Fraction(63, 1000)) / r063_hi
    B_exc_lo = f23_lo + F23_half_lo + (h_min_69 - 1) / 2 - Fraction(23, 100) * Fraction(522, 1000)
    checks["exc_f23_gt_009"] = f23_lo > Fraction(9, 100)
    checks["exc_F23_half_gt_0012"] = F23_half_lo > Fraction(12, 1000)
    checks["exc_B23_gt_004"] = B_exc_lo > Fraction(4, 100)
    checks["exc_normal9_margin"] = Fraction(9, 100) - Fraction(522, 1000) * Fraction(63, 1000) > Fraction(5, 100)

    # 6. Small-tilt final bound: f(a) - U*sin(b) >= (0.482 - U)*a for a <= 0.063
    # f(a)/a >= (1 - a/2 - a^2/2)/2 at a=0.063 -> check (c + s - 1)/(2a) >= 0.482
    fa_over_a_lo = (1 - Fraction(63, 1000) / 2 - Fraction(63, 1000) ** 2 / 2) / 2  # conservative since c >= 1 - a^2/2
    checks["small_tilt_0482"] = (1 - Fraction(63, 1000) ** 2 / 2) * (1 + Fraction(63, 1000)) - 1 >= 2 * Fraction(482, 1000) * Fraction(63, 1000)
    checks["small_tilt_pos"] = Fraction(482, 1000) - Fraction(433, 1000) > Fraction(63, 1000) / 2
    checks["small_tilt_neg"] = Fraction(482, 1000) - Fraction(702, 1000) > Fraction(-25, 100)

    # 7. Arm potential inner tiles (7, 9, 14): delta=0.19, a<=0.16, Y<=0.701
    r16_lo, r16_hi = sqrt_bounds(1 + Fraction(16, 100) ** 2)
    c16_lo = 1 / r16_hi
    f16_hi = ((1 + Fraction(16, 100)) / r16_lo - 1) / 2
    H16_hi = (Fraction(16, 100) / r16_lo + 1 - c16_lo) / 2
    checks["inner_q_bound"] = Fraction(701, 1000) + f16_hi + Fraction(19, 100) < c16_lo
    checks["inner_H_le_054a"] = H16_hi <= Fraction(54, 100) * Fraction(16, 100)
    checks["inner_neg_quad"] = (
        Fraction(496, 1000) * Fraction(16, 100) ** 2
        - Fraction(79, 100) * Fraction(16, 100) * (Fraction(16, 100) + Fraction(16, 100))
        + Fraction(19, 100) * Fraction(16, 100)
        >= 0
    )
    # Check quadratic 0.496 a^2 - 0.79 a (0.16 + a) + 0.19 a = a * (0.0636 - 0.294 a) >= 0 on [0, 0.16]
    checks["inner_neg_all_a"] = (Fraction(19, 100) - Fraction(79, 100) * Fraction(16, 100) - (Fraction(79, 100) - Fraction(496, 1000)) * Fraction(16, 100)) > 0

    # 8. End tile and steep (2,7) slope > 1
    checks["steep_27_deriv"] = (
        Fraction(35, 100) - Fraction(75, 1000) + (1 - Fraction(16, 100)) / (2 * r16_hi) - Fraction(522, 1000) > 0
    )
    checks["steep_27_surplus"] = Fraction(8, 10) * (1 - Fraction(16, 100)) > Fraction(102, 1000)
    checks["steep_27_deriv_J"] = 1 - H16_hi - Fraction(92, 1000) > Fraction(8, 10)
    checks["end_tile_035"] = Fraction(1, 2) / sq2_hi > Fraction(35, 100)

    if not all(checks.values()):
        bad = [k for k, v in checks.items() if not v]
        raise AssertionError(f"Corner analytic checks failed: {bad}")
    return checks


def verify_corner_frame(
    boxes_in: list[list[tuple[Fraction, Fraction, Fraction, Fraction] | None]],
    g: int,
    transposed: bool,
    perm: list[int] | None = None,
    tamper: str | None = None,
) -> dict[str, object]:
    """Verify every enclosure-derived premise of Corner.md in one coordinate frame."""
    # Apply transposition and relabelling if requested
    if transposed:
        assert perm is not None
        boxes: list[list[tuple[Fraction, Fraction, Fraction, Fraction] | None]] = [
            [None] * g for _ in range(20)
        ]
        # Under (x, y) -> (y, x), old tile i becomes new tile perm[i], with box (y0, y1, x0, x1)
        for old_t in range(20):
            new_t = perm[old_t]
            for w in range(g):
                b = boxes_in[old_t][w]
                if b is not None:
                    boxes[new_t][w] = (b[2], b[3], b[0], b[1])
    else:
        boxes = [list(row) for row in boxes_in]

    if tamper == "Y9_too_big":
        for w, b in enumerate(boxes[9]):
            if b is not None:
                boxes[9][w] = (b[0], b[1], b[2], Fraction(221, 100))  # Y9 = 0.71 > 0.701
                break
    elif tamper == "Y2_too_low":
        for w, b in enumerate(boxes[2]):
            if b is not None:
                boxes[2][w] = (b[0], b[1], b[2], Fraction(252, 100))  # Y2 = 2.5 - 2.52 = -0.02 < -0.016
                break
    elif tamper == "a7_too_big":
        # Make bin 110 (a > 0.9) live for tile 7 with Y inside [0, 0.05] so specifically a_max fails
        boxes[7][110] = (Fraction(15, 10), Fraction(16, 10), Fraction(246, 100), Fraction(248, 100))

    # Bin slope intervals [z_lo, z_hi] for signed slope z (Corner.md §1)
    # In original coords, side slope = 2u/(1-u^2) (if u <= sqrt(2)-1) or (u^2-1)/(2u) (if u >= sqrt(2)-1);
    # Corner.md defines tile's nearly horizontal side slope as -z, so z = -side_slope.
    # Under transposition (x, y) -> (y, x), side slope is negated, so z is negated.
    bin_info: list[tuple[bool, Fraction, Fraction, Fraction, Fraction]] = []
    # (straddles_45, z_lo, z_hi, a_min, a_max)
    for w in range(g):
        u0 = nonuniform_t(w, g)
        u1 = nonuniform_t(w + 1, g)
        # Check whether u^2 + 2u - 1 changes sign (u = sqrt(2) - 1)
        p0 = u0 * u0 + 2 * u0 - 1
        p1 = u1 * u1 + 2 * u1 - 1
        if p0 < 0 < p1:
            # Bin 110 straddles 45 deg
            a0 = 2 * u0 / (1 - u0 * u0)
            a1 = (1 - u1 * u1) / (2 * u1)
            a_min = min(a0, a1)
            assert a_min > Fraction(9, 10), f"Straddling bin {w} has a_min={float(a_min)} <= 0.9"
            bin_info.append((True, Fraction(-1), Fraction(1), a_min, Fraction(1)))
        elif p1 <= 0:
            # Below 45 deg: side slope = 2u/(1-u^2) >= 0 -> z = -2u/(1-u^2) <= 0
            s0 = 2 * u0 / (1 - u0 * u0)
            s1 = 2 * u1 / (1 - u1 * u1)
            z_lo, z_hi = (-s1, -s0) if not transposed else (s0, s1)
            bin_info.append((False, z_lo, z_hi, s0, s1))
        else:
            # Above 45 deg: side slope = (u^2-1)/(2u) <= 0 -> z = (1-u^2)/(2u) >= 0
            s0 = (1 - u0 * u0) / (2 * u0)
            s1 = (1 - u1 * u1) / (2 * u1)
            z_lo, z_hi = (s1, s0) if not transposed else (-s0, -s1)
            bin_info.append((False, z_lo, z_hi, s1, s0))

    # Global tile boxes and max slopes
    tbox: list[tuple[Fraction, Fraction, Fraction, Fraction]] = []
    tamax: list[Fraction] = []
    for t in range(20):
        live = [(w, b) for w, b in enumerate(boxes[t]) if b is not None]
        if not live:
            raise AssertionError(f"corner frame transposed={transposed}: tile {t} empty")
        tbox.append((
            min(b[0] for _, b in live),
            max(b[1] for _, b in live),
            min(b[2] for _, b in live),
            max(b[3] for _, b in live),
        ))
        tamax.append(max(bin_info[w][4] for w, _ in live))

    # 1. Table bounds for tiles 2, 7, 9, 14, 19
    table_Y = {2: Fraction(520, 1000), 7: Fraction(92, 1000), 9: Fraction(701, 1000), 14: Fraction(92, 1000), 19: Fraction(432, 1000)}
    table_a = {2: Fraction(1), 7: Fraction(160, 1000), 9: Fraction(160, 1000), 14: Fraction(130, 1000), 19: Fraction(230, 1000)}
    measured_Y: dict[int, float] = {}
    measured_a: dict[int, float] = {}

    def Y_range(t: int, b: tuple[Fraction, Fraction, Fraction, Fraction]) -> tuple[Fraction, Fraction]:
        if t in (2, 7):
            return Fraction(5, 2) - b[3], Fraction(5, 2) - b[2]
        return b[2] - Fraction(3, 2), b[3] - Fraction(3, 2)

    for t in (2, 7, 9, 14, 19):
        ylo, yhi = Y_range(t, tbox[t])
        measured_Y[t] = float(yhi)
        measured_a[t] = float(tamax[t])
        if yhi > table_Y[t]:
            raise AssertionError(f"transposed={transposed}: tile {t} Y_max={float(yhi)} > {float(table_Y[t])}")
        if tamax[t] > table_a[t]:
            raise AssertionError(f"transposed={transposed}: tile {t} a_max={float(tamax[t])} > {float(table_a[t])}")

    # Check A3: Y9 <= 0.433 in BOTH frames
    y9_max = Y_range(9, tbox[9])[1]
    assert y9_max <= Fraction(433, 1000), f"A3 check: Y9_max={float(y9_max)} > 0.433"

    # Y2 > -0.016
    y2_min = Y_range(2, tbox[2])[0]
    if not (y2_min > Fraction(-16, 1000)):
        raise AssertionError(f"transposed={transposed}: Y2_min={float(y2_min)} <= -0.016")

    # 2. Direct pose inequalities for bins outside a_max <= 0.063 (and tile 2 a <= 0.75 when Y < 0.15)
    for t in (2, 7, 9, 14, 19):
        for w, b in enumerate(boxes[t]):
            if b is None:
                continue
            strad, z_lo, z_hi, a_min, a_max = bin_info[w]
            ylo, _yhi = Y_range(t, b)
            if t == 2 and ylo >= Fraction(15, 100):
                continue
            if t == 2 and a_max > Fraction(75, 100):
                raise AssertionError(f"transposed={transposed}: tile 2 bin {w} has Y_min={float(ylo)} < 0.15 and a_max={float(a_max)} > 0.75")
            if a_max <= Fraction(63, 1000):
                continue  # handled by the 5 perpendicular strip paths below
            if strad:
                # Could be either sign -> must satisfy both Y >= K(a_max) and Y >= 0
                if ylo < K_upper(a_max) or ylo < 0:
                    raise AssertionError(f"transposed={transposed}: tile {t} straddling bin {w} fails pose bound")
            elif z_lo >= 0:
                if ylo < K_upper(a_max):
                    raise AssertionError(f"transposed={transposed}: tile {t} bin {w} (z>=0) fails Y >= K(a)")
            elif z_hi <= 0:
                if ylo < 0:
                    raise AssertionError(f"transposed={transposed}: tile {t} bin {w} (z<0, a_max>0.063) fails Y >= 0")
            else:
                # Crosses z=0 (cannot happen for a_max > 0.063 unless straddling)
                raise AssertionError(f"Unexpected sign-crossing bin {w}")

    # 3. Five perpendicular strips: (3,0,2), (8,5,7), (6,9), (11,14), (16,19)
    # Path (3,0,2) and (8,5,7): from upper wall (-y direction), X = +x.
    # Path (6,9), (11,14), (16,19): from lower wall (+y direction), X = -x.
    strips = [
        ([3, 0, 2], -1, +1),
        ([8, 5, 7], -1, +1),
        ([6, 9], +1, -1),
        ([11, 14], +1, -1),
        ([16, 19], +1, -1),
    ]
    x6_exception_possible = False
    for path, y_dir, x_sign in strips:
        # Restrict final tile to bins with a_max <= 0.063 (where strips are invoked)
        fin = path[-1]
        fin_small_bins = [
            (w, b) for w, b in enumerate(boxes[fin]) if b is not None and bin_info[w][4] <= Fraction(63, 1000)
        ]
        if not fin_small_bins:
            continue
        fin_box_small = (
            min(b[0] for _, b in fin_small_bins),
            max(b[1] for _, b in fin_small_bins),
            min(b[2] for _, b in fin_small_bins),
            max(b[3] for _, b in fin_small_bins),
        )
        # Check each step along the strip
        for idx in range(len(path) - 1):
            u, v = path[idx], path[idx + 1]
            bu = tbox[u]
            bv = fin_box_small if (idx + 1 == len(path) - 1) else tbox[v]
            # Longitudinal advance in direction y_dir
            if y_dir == +1:
                d_min = bv[2] - bu[3]
                d_max = bv[3] - bu[2]
            else:
                d_min = bu[2] - bv[3]
                d_max = bu[3] - bv[2]
            if d_min <= 0:
                raise AssertionError(f"transposed={transposed}: strip {path} step {u}->{v} d_min={float(d_min)} <= 0")
            dx_max = max(abs(bv[1] - bu[0]), abs(bu[1] - bv[0]))
            if dx_max >= 1:
                raise AssertionError(f"transposed={transposed}: strip {path} step {u}->{v} dx_max >= 1")
            if idx == 1:
                # Second step: |Delta X| + a_max * d < 1 for every bin pair (u bin, v small bin)
                for wu, b_u in enumerate(boxes[u]):
                    if b_u is None:
                        continue
                    au = bin_info[wu][4]
                    for wv, b_v in fin_small_bins:
                        av = bin_info[wv][4]
                        a_pair = max(au, av)
                        if y_dir == +1:
                            dm = b_v[3] - b_u[2]
                        else:
                            dm = b_u[3] - b_v[2]
                        dxm = max(abs(b_v[1] - b_u[0]), abs(b_u[1] - b_v[0]))
                        if dxm + a_pair * dm >= 1:
                            raise AssertionError(f"transposed={transposed}: second step {u}->{v} failed at bins ({wu},{wv})")

        # Transverse bounds X = x_sign * x (handling x6 < 2.070 exception on strip (6, 9))
        def x_interval(b: tuple[Fraction, Fraction, Fraction, Fraction]) -> tuple[Fraction, Fraction]:
            return (b[0], b[1]) if x_sign == +1 else (-b[1], -b[0])

        # First-step |D| = |X_prev - X_next| bound and |z_next| bound
        if path == [6, 9]:
            # Check bins of tile 6 where x_6 < 2.070: must have a_6 > 0.23
            non_exc_x6: list[tuple[Fraction, Fraction]] = []
            for w6, b6 in enumerate(boxes[6]):
                if b6 is None:
                    continue
                if b6[0] < Fraction(2070, 1000):
                    x6_exception_possible = True
                    if bin_info[w6][3] <= Fraction(23, 100):
                        raise AssertionError(f"transposed={transposed}: tile 6 bin {w6} has x0<2.070 and a_min<=0.23")
                if b6[1] >= Fraction(2070, 1000):
                    x0_eff = max(b6[0], Fraction(2070, 1000))
                    non_exc_x6.append((-b6[1], -x0_eff))
            # For ALL bins of tile 6 (including exception): |D| <= 0.522
            x6_all = x_interval(tbox[6])
            x9_small = x_interval(fin_box_small)
            d69 = max(abs(x6_all[1] - x9_small[0]), abs(x9_small[1] - x6_all[0]))
            if d69 > Fraction(522, 1000):
                raise AssertionError(f"transposed={transposed}: (6,9) |D|={float(d69)} > 0.522")
            # For non-exception (x6 >= 2.070): spread <= 0.702 and X_6 - X_9 <= 0.433
            if non_exc_x6:
                x6_lo = min(p[0] for p in non_exc_x6)
                x6_hi = max(p[1] for p in non_exc_x6)
                spread = max(x6_hi, x9_small[1]) - min(x6_lo, x9_small[0])
                if spread > Fraction(702, 1000):
                    raise AssertionError(f"transposed={transposed}: (6,9) spread={float(spread)} > 0.702")
                if x6_hi - x9_small[0] > Fraction(433, 1000):
                    raise AssertionError(f"transposed={transposed}: (6,9) X6-X9 > 0.433")
        else:
            u0, u1 = path[0], path[1]
            b1 = fin_box_small if len(path) == 2 else tbox[u1]
            xu0 = x_interval(tbox[u0])
            xu1 = x_interval(b1)
            d01 = max(abs(xu0[1] - xu1[0]), abs(xu1[1] - xu0[0]))
            if d01 > Fraction(433, 1000):
                raise AssertionError(f"transposed={transposed}: strip {path} first-step |D|={float(d01)} > 0.433")
            a_next = Fraction(63, 1000) if len(path) == 2 else tamax[u1]
            if a_next > Fraction(23, 100):
                raise AssertionError(f"transposed={transposed}: strip {path} |z_next|={float(a_next)} > 0.23")
            # Spread of X across whole strip <= 0.702, every earlier X <= 0.433 above final X
            x_fin = x_interval(fin_box_small)
            all_x = [x_interval(tbox[u]) for u in path[:-1]] + [x_fin]
            spread = max(p[1] for p in all_x) - min(p[0] for p in all_x)
            if spread > Fraction(702, 1000):
                raise AssertionError(f"transposed={transposed}: strip {path} spread={float(spread)} > 0.702")
            for u in path[:-1]:
                xu = x_interval(tbox[u])
                if xu[1] - x_fin[0] > Fraction(433, 1000):
                    raise AssertionError(f"transposed={transposed}: strip {path} tile {u} X-X_fin > 0.433")

    # 4. Horizontal chain (2, 7, 9, 14, 19)
    # Central step (7, 9): |Delta y| < 1.01 and Delta x > 0
    if not (tbox[9][0] - tbox[7][1] > 0):
        raise AssertionError(f"transposed={transposed}: (7,9) dx <= 0")
    dy79 = max(abs(tbox[9][3] - tbox[7][2]), abs(tbox[7][3] - tbox[9][2]))
    if not (dy79 < Fraction(101, 100)):
        raise AssertionError(f"transposed={transposed}: (7,9) |dy|={float(dy79)} >= 1.01")

    # Steps (9, 14) and (14, 19): dx > 0 and |dy| + a_max * dx < 1
    for u, v in ((9, 14), (14, 19)):
        if not (tbox[v][0] - tbox[u][1] > 0):
            raise AssertionError(f"transposed={transposed}: ({u},{v}) dx <= 0")
        dx_max = tbox[v][1] - tbox[u][0]
        dy_max = max(abs(tbox[v][3] - tbox[u][2]), abs(tbox[u][3] - tbox[v][2]))
        a_max = max(tamax[u], tamax[v])
        if not (dy_max + a_max * dx_max < 1):
            raise AssertionError(f"transposed={transposed}: ({u},{v}) |dy|+a*dx >= 1")

    # Step (2, 7): dx > 0 and |dy| <= 0.522
    if not (tbox[7][0] - tbox[2][1] > 0):
        raise AssertionError(f"transposed={transposed}: (2,7) dx <= 0")
    dy27 = max(abs(tbox[7][3] - tbox[2][2]), abs(tbox[2][3] - tbox[7][2]))
    if not (dy27 <= Fraction(522, 1000)):
        raise AssertionError(f"transposed={transposed}: (2,7) |dy|={float(dy27)} > 0.522")

    return {
        "transposed": transposed,
        "measured_Y": {str(k): round(v, 6) for k, v in measured_Y.items()},
        "measured_a": {str(k): round(v, 6) for k, v in measured_a.items()},
        "Y9_max": round(float(y9_max), 6),
        "Y2_min": round(float(y2_min), 6),
        "x6_exception_possible": x6_exception_possible,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--q-dir", required=True, help="Directory with clean-room Q exports (1608,2079,3353,6420,6431.txt)")
    ap.add_argument("--grid-cert-dir", required=True, help="Directory with 1608,2079,3353,6420.json")
    ap.add_argument("--out", required=True, help="Output receipt JSON")
    args = ap.parse_args()

    q_dir = pathlib.Path(args.q_dir)
    cert_dir = pathlib.Path(args.grid_cert_dir)

    # 1. Verify all 4 grid cases on our regenerated Q enclosures
    grid_labels = ["1608", "2079", "3353", "6420"]
    grid_results: list[dict[str, object]] = []
    hasher = hashlib.sha256()
    total_rows = 0
    total_certs = 0
    total_matrices = 0
    total_entries = 0
    for lbl in grid_labels:
        res = verify_grid_case(lbl, q_dir / f"{lbl}.txt", cert_dir / f"{lbl}.json")
        for chunk in res.pop("chunks"):  # type: ignore[union-attr]
            hasher.update(chunk)
        total_rows += int(res["rows"])  # type: ignore[arg-type]
        total_certs += int(res["selections"])  # type: ignore[arg-type]
        total_matrices += int(res["matrices"])  # type: ignore[arg-type]
        total_entries += int(res["mult_entries"])  # type: ignore[arg-type]
        grid_results.append(res)
        print(
            f"PASS grid {lbl}: vacancies={res['vacancies']} E={res['E']} "
            f"matrices={res['matrices']} certs={res['selections']} rows={res['rows']}"
        )
    row_digest = hasher.hexdigest()
    expected_digest = "0877c690033850e8f25dfd6d1f6015f777b64575cdfc368809ae84d59cc50037"
    print(f"GRID TOTAL: certs={total_certs} matrices={total_matrices} rows={total_rows} entries={total_entries}")
    print(f"GRID ROW SHA-256: {row_digest} (matches_Grid_rows_md={row_digest == expected_digest})")

    # 2. Verify corner row 6431 in both coordinate frames
    analytic = verify_corner_analytic()
    g6431, _sc, boxes6431 = read_q_enclosure(q_dir / "6431.txt")
    perm = derive_transpose_perm(boxes6431)
    c_untrans = verify_corner_frame(boxes6431, g6431, transposed=False)
    c_trans = verify_corner_frame(boxes6431, g6431, transposed=True, perm=perm)
    print(f"PASS corner 6431 untransposed: Y9_max={c_untrans['Y9_max']} Y2_min={c_untrans['Y2_min']} x6_exc={c_untrans['x6_exception_possible']}")
    print(f"PASS corner 6431 transposed:   Y9_max={c_trans['Y9_max']} Y2_min={c_trans['Y2_min']} x6_exc={c_trans['x6_exception_possible']}")
    print(f"PASS corner analytic inequalities: {len(analytic)}/{len(analytic)}")

    # 3. Negative / tamper controls (6 controls: 3 grid + 3 corner)
    ctrl_results: list[dict[str, object]] = []
    for cid, fn in [
        ("GC1_drop_strict", lambda: verify_grid_case("6420", q_dir / "6420.txt", cert_dir / "6420.json", tamper="drop_strict")),
        ("GC2_zero_weight", lambda: verify_grid_case("6420", q_dir / "6420.txt", cert_dir / "6420.json", tamper="zero_weight")),
        ("GC3_enlarge_box", lambda: verify_grid_case("6420", q_dir / "6420.txt", cert_dir / "6420.json", tamper="enlarge_box")),
        ("CC1_Y9_too_big", lambda: verify_corner_frame(boxes6431, g6431, False, tamper="Y9_too_big")),
        ("CC2_Y2_too_low", lambda: verify_corner_frame(boxes6431, g6431, False, tamper="Y2_too_low")),
        ("CC3_a7_too_big", lambda: verify_corner_frame(boxes6431, g6431, True, perm=perm, tamper="a7_too_big")),
    ]:
        refused = False
        err = ""
        try:
            fn()
        except AssertionError as exc:
            refused = True
            err = str(exc)
        ctrl_results.append({"id": cid, "refused": refused, "error": err})
        print(f"CONTROL {cid}: refused={refused} ({err})")

    all_ctrl_ok = all(bool(c["refused"]) for c in ctrl_results)
    receipt = {
        "all_ok": all_ctrl_ok and (row_digest == expected_digest),
        "grid": {
            "cases": grid_results,
            "total_selections": total_certs,
            "total_matrices": total_matrices,
            "total_rows": total_rows,
            "total_mult_entries": total_entries,
            "row_sha256": row_digest,
            "expected_row_sha256": expected_digest,
            "row_sha256_matches": row_digest == expected_digest,
        },
        "corner": {
            "analytic_checks_passed": len(analytic),
            "analytic_checks": analytic,
            "derived_transpose_perm": perm,
            "untransposed": c_untrans,
            "transposed": c_trans,
        },
        "controls": ctrl_results,
    }
    pathlib.Path(args.out).write_text(json.dumps(receipt, indent=2) + "\n")
    return 0 if receipt["all_ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
