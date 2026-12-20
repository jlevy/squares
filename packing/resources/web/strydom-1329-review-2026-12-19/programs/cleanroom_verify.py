#!/usr/bin/env python3
"""Independent clean-room mathematical verification for issue #1329
(migaelstrydom/s19-square-packing, v1.1, commit 88d92ec9133c3b3f88bc5e5b2d83cf868d918fc1).

Imports NOTHING from the subject repository. Independently verifies:
  1. Exact upper bound s(19) <= 3 + 4*sqrt(2)/3 for wainwright19.json and
     class_A_example.json in Q(sqrt(2)), plus negative controls.
  2. Exact 25-cell tiling of [1/2, Lc - 1/2]^2, Lc > L*, interior cell diameter < 1,
     D_4 symmetry group action, Burnside orbit count and full C(25,6) = 177,100
     orbit census (22,475 orbits), and 100% accounting of census/hard/capture records.
  3. Exact angle-partition coverage of [0, 2^23] x [0, 2^23] for classes W, A, B.
  4. Independent 150-bit interval-arithmetic clean-room implementation of the
     three-chain local endgame theorem (Theorem E), symbolic zero-face & vector
     combination identities, verification of all 39 captured leaves from raw
     .leaf files, sharpness check at Wainwright's packing, and endgame mutant controls.
"""

from __future__ import annotations

import itertools
import json
import math
import pathlib
import sys
from fractions import Fraction

import mpmath
from mpmath import iv
import sympy as sp

SRC = pathlib.Path("/Users/levy/wrk/github/squares-tmp/review-1329-s19/src")
OUT = pathlib.Path("/Users/levy/wrk/github/squares-tmp/review-1329-s19/cleanroom_receipt.json")

# High-precision interval arithmetic (150 bits vs producer's 90 bits)
iv.prec = 150


# =============================================================================
# 1. Exact Q(sqrt(2)) Upper-Bound Verifier
# =============================================================================

class QSqrt2:
    """Exact element a + b*sqrt(2) with a, b in Q."""
    __slots__ = ("a", "b")

    def __init__(self, a: Fraction | int | str, b: Fraction | int | str = 0):
        self.a = Fraction(a)
        self.b = Fraction(b)

    def __add__(self, o: QSqrt2 | Fraction | int) -> QSqrt2:
        o = o if isinstance(o, QSqrt2) else QSqrt2(o)
        return QSqrt2(self.a + o.a, self.b + o.b)

    def __sub__(self, o: QSqrt2 | Fraction | int) -> QSqrt2:
        o = o if isinstance(o, QSqrt2) else QSqrt2(o)
        return QSqrt2(self.a - o.a, self.b - o.b)

    def __mul__(self, o: QSqrt2 | Fraction | int) -> QSqrt2:
        o = o if isinstance(o, QSqrt2) else QSqrt2(o)
        return QSqrt2(self.a * o.a + 2 * self.b * o.b, self.a * o.b + self.b * o.a)

    def __neg__(self) -> QSqrt2:
        return QSqrt2(-self.a, -self.b)

    def cmp_zero(self) -> int:
        a, b = self.a, self.b
        if a == 0 and b == 0:
            return 0
        if a >= 0 and b >= 0:
            return 1
        if a <= 0 and b <= 0:
            return -1
        # Opposite signs: compare a^2 vs 2*b^2
        diff = a * a - 2 * b * b
        assert diff != 0  # sqrt(2) is irrational
        if a > 0:
            return 1 if diff > 0 else -1
        return -1 if diff > 0 else 1

    def __le__(self, o: QSqrt2 | Fraction | int) -> bool:
        return (self - o).cmp_zero() <= 0

    def __ge__(self, o: QSqrt2 | Fraction | int) -> bool:
        return (self - o).cmp_zero() >= 0

    def __eq__(self, o: object) -> bool:
        if isinstance(o, (int, Fraction)):
            o = QSqrt2(o)
        if not isinstance(o, QSqrt2):
            return NotImplemented
        return self.a == o.a and self.b == o.b


def verify_upper_packing(path: pathlib.Path, side_delta: Fraction = Fraction(0)) -> dict:
    data = json.loads(path.read_text())
    L = QSqrt2(data["side"][0], data["side"][1]) + QSqrt2(side_delta)
    L_star = QSqrt2(3, Fraction(4, 3))
    if side_delta == 0:
        assert L == L_star, f"Expected L*, got {L.a} + {L.b} sqrt(2)"

    squares = data["squares"]
    assert len(squares) == 19
    ids = [s["id"] for s in squares]
    assert sorted(ids) == list(range(1, 20))

    half = QSqrt2(Fraction(1, 2))
    hdiag = QSqrt2(0, Fraction(1, 2))  # sqrt(2)/2
    zero = QSqrt2(0)

    verts_by_id: dict[int, list[tuple[QSqrt2, QSqrt2]]] = {}
    wall_contacts = 0
    for s in squares:
        cx = QSqrt2(s["x"][0], s["x"][1])
        cy = QSqrt2(s["y"][0], s["y"][1])
        deg = s["deg"]
        if deg == 0:
            vs = [
                (cx - half, cy - half),
                (cx + half, cy - half),
                (cx + half, cy + half),
                (cx - half, cy + half),
            ]
        elif deg == 45:
            vs = [
                (cx + hdiag, cy),
                (cx, cy + hdiag),
                (cx - hdiag, cy),
                (cx, cy - hdiag),
            ]
        else:
            raise ValueError(f"Unexpected angle {deg}")

        # Verify exact unit edge lengths and right angles
        for i in range(4):
            x0, y0 = vs[i]
            x1, y1 = vs[(i + 1) % 4]
            x2, y2 = vs[(i + 2) % 4]
            dx1, dy1 = x1 - x0, y1 - y0
            dx2, dy2 = x2 - x1, y2 - y1
            assert dx1 * dx1 + dy1 * dy1 == QSqrt2(1), "Edge length != 1"
            assert dx1 * dx2 + dy1 * dy2 == QSqrt2(0), "Not a right angle"

        # Containment in [0, L]^2
        for x, y in vs:
            if not (zero <= x and x <= L and zero <= y and y <= L):
                return {"valid": False, "reason": f"square {s['id']} outside [0, L]^2"}
        # Count touching walls
        if any(x == zero for x, _ in vs): wall_contacts += 1
        if any(x == L for x, _ in vs): wall_contacts += 1
        if any(y == zero for _, y in vs): wall_contacts += 1
        if any(y == L for _, y in vs): wall_contacts += 1
        verts_by_id[s["id"]] = vs

    # Pairwise separation via exact SAT over all edge normals of 0° and 45° squares
    normals = [(1, 0), (0, 1), (1, 1), (1, -1)]
    pair_contacts = 0
    for i in range(1, 20):
        for j in range(i + 1, 20):
            vi, vj = verts_by_id[i], verts_by_id[j]
            separated = False
            strictly_separated = False
            for nx, ny in normals:
                pi = [x * nx + y * ny for x, y in vi]
                pj = [x * nx + y * ny for x, y in vj]
                # max(pi) <= min(pj) or max(pj) <= min(pi)
                if all(a <= b for a in pi for b in pj):
                    separated = True
                    if all((b - a).cmp_zero() > 0 for a in pi for b in pj):
                        strictly_separated = True
                elif all(b <= a for a in pi for b in pj):
                    separated = True
                    if all((a - b).cmp_zero() > 0 for a in pi for b in pj):
                        strictly_separated = True
            if not separated:
                return {"valid": False, "reason": f"squares {i} and {j} overlap"}
            if not strictly_separated:
                pair_contacts += 1

    return {
        "valid": True,
        "squares": 19,
        "wall_contacts": wall_contacts,
        "pair_contacts": pair_contacts,
    }


# =============================================================================
# 2. Independent 25-Cell Tiling, Symmetry & Orbit Census
# =============================================================================

ONE = 1 << 32
HALF = 1 << 31
S_FIX = (707 * ONE) // 1000
C_OFF = (849 * ONE) // 1000


def build_and_verify_25_cells() -> dict:
    # Verify exact Lc > L* = 3 + 4*sqrt(2)/3
    # Read LG from results/checks.json and independently verify it is > 2^32 * L*
    checks_json = json.loads((SRC / "results/checks.json").read_text())
    LG = checks_json["LG"]
    assert LG == 20983569888, f"Unexpected LG={LG}"

    # Exact integer proof that LG / 2^32 > 3 + 4*sqrt(2)/3:
    # Equivalent to (3*LG - 9*2^32) > 4*2^32*sqrt(2), both sides positive,
    # iff (3*LG - 9*2^32)^2 > 32 * (2^32)^2
    lhs = 3 * LG - 9 * ONE
    assert lhs > 0
    assert lhs * lhs > 32 * ONE * ONE, "LG / 2^32 is NOT strictly greater than L*"

    # Interior cell diameter < 1: sqrt(2) * S_FIX / ONE < 1 <=> 2 * S_FIX^2 < ONE^2
    assert 2 * S_FIX * S_FIX < ONE * ONE

    # Reconstruct 25 cells independently from parameters
    inner = LG - 2 * HALF - 3 * S_FIX
    assert inner % 2 == 0
    B0 = HALF + inner // 2
    B1 = B0 + 3 * S_FIX
    assert B1 == LG - B0
    C = HALF + C_OFF
    assert C < B0
    tot = LG - 2 * C
    w1 = tot // 3
    w2 = tot - 2 * w1

    def rect_hp(x0, x1, y0, y1):
        return [(0, -1, -y0), (1, 0, x1), (0, 1, y1), (-1, 0, -x0)]

    def rot_hp(hps):
        # (x', y') = (LG - y, x) => x = y', y = LG - x'
        # a*x + b*y <= q => a*y' + b*(LG - x') <= q => -b*x' + a*y' <= q - b*LG
        return [(-b, a, q - b * LG) for (a, b, q) in hps]

    def mir_hp(hps):
        # (x', y') = (LG - x, y) => x = LG - x', y = y'
        # a*(LG - x') + b*y' <= q => -a*x' + b*y' <= q - a*LG
        return [(-a, b, q - a * LG) for (a, b, q) in reversed(hps)]

    corner = rect_hp(HALF, C, HALF, C)
    band1 = [(0, -1, -HALF), (1, 0, C + w1), (0, 1, B0), (-1, 1, 0), (-1, 0, -C)]
    band2 = rect_hp(C + w1, C + w1 + w2, HALF, B0)
    band3 = mir_hp(band1)
    bottom = [corner, band1, band2, band3]
    ring = [
        (0, 0), (0, 1), (0, 2), (0, 3),
        (0, 4), (1, 4), (2, 4), (3, 4),
        (4, 4), (4, 3), (4, 2), (4, 1),
        (4, 0), (3, 0), (2, 0), (1, 0),
    ]
    cells: dict[int, list[tuple[int, int, int]]] = {}
    cur = bottom
    for side in range(4):
        for t in range(4):
            r, c = ring[side * 4 + t]
            cells[r * 5 + c] = cur[t]
        cur = [rot_hp(h) for h in cur]
    for r in range(3):
        for c in range(3):
            cells[(r + 1) * 5 + (c + 1)] = rect_hp(
                B0 + c * S_FIX, B0 + (c + 1) * S_FIX,
                B0 + r * S_FIX, B0 + (r + 1) * S_FIX,
            )

    # Compute exact Fraction vertices from half-plane intersections and verify
    # that H-rep == conv(V-rep) (outward normals strictly CCW wrapping around 2*pi,
    # each adjacent intersection satisfies all half-planes, strictly convex)
    verts: dict[int, list[tuple[Fraction, Fraction]]] = {}
    total_area = Fraction(0)
    for idx in range(25):
        hps = cells[idx]
        m = len(hps)
        vs = []
        # Check outward normals wrap positively once around origin
        cross_pos = 0
        for i in range(m):
            a1, b1, q1 = hps[i - 1]
            a2, b2, q2 = hps[i]
            det = a1 * b2 - a2 * b1
            assert det > 0, f"Cell {idx} non-CCW normals at {i}"
            cross_pos += 1
            vx = Fraction(q1 * b2 - q2 * b1, det)
            vy = Fraction(a1 * q2 - a2 * q1, det)
            vs.append((vx, vy))
        # Verify boundedness: origin strictly inside conv of normals?
        # Check positive linear combination of normals = (0, 0) via Farkas/angle check:
        # Since every adjacent pair has det > 0, check there is no open half-plane containing all normals
        # Equivalently: for each normal n_i, some other normal n_j has cross(n_i, n_j) < 0
        for a1, b1, _ in hps:
            assert any(a1 * b2 - b1 * a2 < 0 for a2, b2, _ in hps), f"Cell {idx} unbounded"

        # Every vertex satisfies all half-planes and lies in [HALF, LG-HALF]^2
        for vx, vy in vs:
            assert HALF <= vx <= LG - HALF and HALF <= vy <= LG - HALF
            for a, b, q in hps:
                assert a * vx + b * vy <= q
        # Strict CCW convexity and exact shoelace area
        area = Fraction(0)
        for i in range(m):
            x0, y0 = vs[i]
            x1, y1 = vs[(i + 1) % m]
            x2, y2 = vs[(i + 2) % m]
            assert (x1 - x0) * (y2 - y1) - (y1 - y0) * (x2 - x1) > 0
            area += (x0 * y1 - x1 * y0)
        area /= 2
        assert area > 0
        total_area += area
        verts[idx] = vs

    box_area = Fraction((LG - ONE) ** 2)
    assert total_area == box_area, f"Area mismatch: {total_area} != {box_area}"

    # Pairwise interior disjointness via exact edge separation
    for i in range(25):
        for j in range(i + 1, 25):
            sep = False
            for hps_a, vs_b in ((cells[i], verts[j]), (cells[j], verts[i])):
                for a, b, q in hps_a:
                    if all(a * x + b * y >= q for x, y in vs_b):
                        sep = True
                        break
                if sep:
                    break
            assert sep, f"Cells {i} and {j} not separated"

    # Compute D_4 symmetry permutations directly from vertex sets
    d4_perms: list[list[int]] = []
    vert_sets = {i: frozenset(verts[i]) for i in range(25)}
    vset_to_idx = {v: i for i, v in vert_sets.items()}
    assert len(vset_to_idx) == 25

    for rot in range(4):
        for fl in (0, 1):
            perm = []
            for i in range(25):
                img = set()
                for x, y in verts[i]:
                    nx, ny = (LG - x, y) if fl else (x, y)
                    for _ in range(rot):
                        nx, ny = LG - ny, nx
                    img.add((nx, ny))
                perm.append(vset_to_idx[frozenset(img)])
            assert sorted(perm) == list(range(25))
            d4_perms.append(perm)
    assert len(set(tuple(p) for p in d4_perms)) == 8

    # Verify capacity-1 orbit coverage: {0, 1, 2} under D_4 plus 3x3 interior = all 25 cells
    wall_orbit = {p[c] for p in d4_perms for c in (0, 1, 2)}
    interior = {r * 5 + c for r in (1, 2, 3) for c in (1, 2, 3)}
    assert wall_orbit | interior == set(range(25))
    assert not (wall_orbit & interior)

    # Burnside's lemma check for 19-subsets (equivalently 6-subsets of 25 cells)
    # Count fixed 6-subsets for each g in D_4 using cycle structure
    burnside_sum = 0
    cycle_types = []
    for perm in d4_perms:
        seen = [False] * 25
        cycles = []
        for i in range(25):
            if not seen[i]:
                L_cyc = 0
                cur_i = i
                while not seen[cur_i]:
                    seen[cur_i] = True
                    cur_i = perm[cur_i]
                    L_cyc += 1
                cycles.append(L_cyc)
        cycles.sort()
        cycle_types.append(tuple(cycles))
        # DP for number of subsets of cycles summing to 6
        dp = [0] * 7
        dp[0] = 1
        for L_cyc in cycles:
            for s in range(6, L_cyc - 1, -1):
                dp[s] += dp[s - L_cyc]
        burnside_sum += dp[6]
    assert burnside_sum % 8 == 0
    burnside_orbits = burnside_sum // 8
    assert burnside_orbits == 22475, f"Burnside gave {burnside_orbits}, expected 22475"

    # Full enumeration of all C(25, 6) = 177,100 subsets to verify exact orbit reps
    full_mask = (1 << 25) - 1
    canon_reps: set[int] = set()
    # Precompute bit images for speed
    for empty in itertools.combinations(range(25), 6):
        mask = full_mask
        for c in empty:
            mask ^= (1 << c)
        best = mask
        for perm in d4_perms:
            img = 0
            m = mask
            while m:
                lsb = m & -m
                idx = lsb.bit_length() - 1
                img |= 1 << perm[idx]
                m ^= lsb
            if img < best:
                best = img
        canon_reps.add(best)
    assert len(canon_reps) == 22475

    # Cross-check against results/census.json and results/hard.json
    census = json.loads((SRC / "results/census.json").read_text())
    hard = json.loads((SRC / "results/hard.json").read_text())
    census_masks = {int(k) for k in census.keys()}
    assert census_masks == canon_reps, "census.json masks do not match all 22,475 orbits!"

    verdict_counts: dict[str, int] = {}
    non_infeasible_masks = set()
    deferred_masks = {}
    for k, v in census.items():
        vd = v[0]
        verdict_counts[vd] = verdict_counts.get(vd, 0) + 1
        if vd == "DEFERRED":
            deferred_masks[int(k)] = v[2]
        elif vd != "INFEASIBLE":
            non_infeasible_masks.add(int(k))

    hard_masks = {int(k) for k in hard.keys()}
    assert hard_masks == non_infeasible_masks, "hard.json masks != non-infeasible non-deferred census masks!"
    assert all(v["verdict"] == "INFEASIBLE" for v in hard.values())
    assert set(deferred_masks.values()) == {"W", "A", "B"}

    # Verify instance files for capture W, A, B match our independently constructed cells
    WCELL = {
        1: 20, 2: 21, 3: 15, 4: 4, 5: 3, 6: 2, 7: 9, 8: 8, 9: 14, 10: 24,
        11: 19, 12: 23, 13: 13, 14: 17, 15: 0, 16: 1, 17: 5, 18: 7, 19: 11,
    }
    cls_mods = {"W": {}, "A": {12: 22}, "B": {16: 5, 17: 10}}
    for cls, mod in cls_mods.items():
        cmap = dict(WCELL)
        cmap.update(mod)
        cs = sorted(cmap.values())
        assert len(set(cs)) == 19
        raw_mask = sum(1 << c for c in cs)
        # Canonicalize raw_mask
        best = min(
            sum(1 << p[c] for c in cs) for p in d4_perms
        )
        assert deferred_masks[best] == cls, f"Deferred mask mismatch for {cls}"
        # Verify capinst_{cls}.txt byte-level semantics match cells
        inst_lines = (SRC / f"results/work/capinst_{cls}.txt").read_text().split()
        it = iter(inst_lines)
        assert int(next(it)) == LG and int(next(it)) == 19
        for c in cs:
            assert int(next(it)) == 1
            nh = int(next(it))
            assert nh == len(cells[c])
            for a, b, q in cells[c]:
                assert (int(next(it)), int(next(it)), int(next(it))) == (a, b, q)
        assert next(it, None) is None

    # Verify Wainwright and class_A_example centres lie in their claimed cells!
    for cls, fname in (("W", "data/wainwright19.json"), ("A", "data/class_A_example.json")):
        cmap = dict(WCELL)
        cmap.update(cls_mods[cls])
        pdata = json.loads((SRC / fname).read_text())
        for sq in pdata["squares"]:
            c_idx = cmap[sq["id"]]
            cx = QSqrt2(sq["x"][0], sq["x"][1]) * ONE
            cy = QSqrt2(sq["y"][0], sq["y"][1]) * ONE
            for a, b, q in cells[c_idx]:
                assert cx * a + cy * b <= QSqrt2(q), f"{cls} sq {sq['id']} not in cell {c_idx}"

    return {
        "LG": LG,
        "Lc_gt_Lstar_exact": True,
        "interior_diameter_lt_1_exact": True,
        "tiling_area_exact": True,
        "pairwise_separated_exact": True,
        "d4_order": 8,
        "capacity_orbit_complete": True,
        "burnside_orbits": burnside_orbits,
        "enumerated_orbits": len(canon_reps),
        "census_verdict_counts": verdict_counts,
        "hard_count": len(hard),
        "deferred_masks": {str(k): v for k, v in deferred_masks.items()},
        "capinst_verified": True,
        "witness_cell_membership_verified": True,
    }


# =============================================================================
# 3. Independent Clean-Room Endgame Verifier (150-bit Interval Arithmetic)
# =============================================================================

VAR_NAMES = ("a", "b", "e", "g", "t", "al", "u", "v")
VAR_IDX = {name: i for i, name in enumerate(VAR_NAMES)}
K_MAX = 1 << 23
K_HALF = 1 << 22
PI_IV = iv.pi
SQRT2_IV = iv.sqrt(2)
L_STAR_IV = 3 + 4 * SQRT2_IV / 3


class IntervalJet2:
    """Clean-room 2nd-order directional jet: (f, D_r f, grad f, grad(D_r f))."""
    __slots__ = ("val", "df", "g", "gdf")

    def __init__(self, val, df=None, g=None, gdf=None):
        self.val = val if isinstance(val, iv.mpf) else iv.mpf(val)
        z = iv.mpf(0)
        self.df = z if df is None else (df if isinstance(df, iv.mpf) else iv.mpf(df))
        self.g = [z] * 8 if g is None else g
        self.gdf = [z] * 8 if gdf is None else gdf

    @classmethod
    def variable(cls, idx: int, interval: iv.mpf, ray_comp: int) -> IntervalJet2:
        z = iv.mpf(0)
        g = [z] * 8
        g[idx] = iv.mpf(1)
        return cls(interval, iv.mpf(ray_comp), g, [z] * 8)

    def __add__(self, o):
        if not isinstance(o, IntervalJet2):
            return IntervalJet2(self.val + o, self.df, self.g, self.gdf)
        return IntervalJet2(
            self.val + o.val,
            self.df + o.df,
            [x + y for x, y in zip(self.g, o.g)],
            [x + y for x, y in zip(self.gdf, o.gdf)],
        )

    __radd__ = __add__

    def __neg__(self):
        return IntervalJet2(
            -self.val, -self.df, [-x for x in self.g], [-x for x in self.gdf]
        )

    def __sub__(self, o):
        return self + (-o)

    def __rsub__(self, o):
        return (-self) + o

    def __mul__(self, o):
        if not isinstance(o, IntervalJet2):
            c = o if isinstance(o, iv.mpf) else iv.mpf(o)
            return IntervalJet2(
                self.val * c,
                self.df * c,
                [x * c for x in self.g],
                [x * c for x in self.gdf],
            )
        return IntervalJet2(
            self.val * o.val,
            self.df * o.val + self.val * o.df,
            [g1 * o.val + self.val * g2 for g1, g2 in zip(self.g, o.g)],
            [
                gd1 * o.val + self.df * g2 + g1 * o.df + self.val * gd2
                for gd1, g1, gd2, g2 in zip(self.gdf, self.g, o.gdf, o.g)
            ],
        )

    __rmul__ = __mul__

    def __truediv__(self, c):
        # Division by scalar interval only
        inv_c = iv.mpf(1) / (c if isinstance(c, iv.mpf) else iv.mpf(c))
        return self * inv_c


def jet_sin(x: IntervalJet2) -> IntervalJet2:
    s = iv.sin(x.val)
    c = iv.cos(x.val)
    return IntervalJet2(
        s,
        c * x.df,
        [c * gi for gi in x.g],
        [c * gdi - s * x.df * gi for gdi, gi in zip(x.gdf, x.g)],
    )


def jet_cos(x: IntervalJet2) -> IntervalJet2:
    s = iv.sin(x.val)
    c = iv.cos(x.val)
    return IntervalJet2(
        c,
        -s * x.df,
        [-s * gi for gi in x.g],
        [-s * gdi - c * x.df * gi for gdi, gi in zip(x.gdf, x.g)],
    )


def jet_recip(x: IntervalJet2) -> IntervalJet2:
    assert x.val.a > 0 or x.val.b < 0, "Division by interval containing 0"
    r = iv.mpf(1) / x.val
    r2 = r * r
    r3 = r2 * r
    return IntervalJet2(
        r,
        -x.df * r2,
        [-gi * r2 for gi in x.g],
        [-gdi * r2 + iv.mpf(2) * x.df * gi * r3 for gdi, gi in zip(x.gdf, x.g)],
    )


def eval_endgame_G(
    vars_map: dict,
    signs: dict[str, int],
    opt_12: int,
    opt_58: int,
    consts: dict,
    L_target,
    sin_fn=jet_sin,
    cos_fn=jet_cos,
    recip_fn=jet_recip,
    pi4=None,
    sqrt2=None,
    half=None,
):
    """Independently derived 3-chain combination G = N - L_target * M."""
    if pi4 is None:
        pi4 = PI_IV / 4
    if sqrt2 is None:
        sqrt2 = SQRT2_IV
    if half is None:
        half = iv.mpf(1) / 2

    a = vars_map["a"]
    b = vars_map["b"]
    e = vars_map["e"]
    g = vars_map["g"]
    t = vars_map["t"]
    al = vars_map["al"]
    u = vars_map["u"]
    v = vars_map["v"]

    def abs_sin(z, s):
        return sin_fn(z) * s

    def h_tilde(z, s):
        return (cos_fn(z) + abs_sin(z, s)) * half

    def max_sin_range(z, s, lo, hi):
        return sin_fn(z) * (hi if s > 0 else lo)

    # Angles of tilted squares 14 and 11
    psi = al + u + pi4
    om = al + v + pi4

    # Chain P: left wall -> 1 -> 2 -> 14 -> 13, top wall -> 2
    K12 = h_tilde(b - a, signs["ba"]) + half
    if opt_12 == 0:  # side 1:0
        S12 = cos_fn(a) * K12 - abs_sin(a, signs["a"]) * consts["T12"]
    else:            # side 2:2
        S12 = cos_fn(b) * K12 - abs_sin(b, signs["b"]) * consts["T12"]
    X2 = h_tilde(a, signs["a"]) + S12
    S5 = cos_fn(u) * (h_tilde(u, signs["u"]) + half) - abs_sin(u, signs["u"]) * consts["T5"]
    P0 = (
        sin_fn(psi) * X2
        + cos_fn(psi) * h_tilde(b, signs["b"])
        + half
        + cos_fn(al + u - b) / sqrt2
        + S5
    )

    # Chain Q: 13 -> 11 -> 10 -> right & top walls
    S1 = cos_fn(v) * (h_tilde(v, signs["v"]) + half) - abs_sin(v, signs["v"]) * consts["T1"]
    Ht = h_tilde(t, signs["t"])
    Q0 = cos_fn(al + v - t) / sqrt2 + half + S1
    cs_om = cos_fn(om) + sin_fn(om)

    # Chain F: bottom wall -> 5 -> 8 -> 13
    He = h_tilde(e, signs["e"])
    K58 = h_tilde(g - e, signs["ge"]) + half
    F3 = cos_fn(g - al) / sqrt2 + half
    if opt_58 == 0:  # side 8:3
        Fv = -max_sin_range(g, signs["g"], consts["X5_lo"], consts["X5_hi"]) + cos_fn(g) * He + K58 + F3
    else:            # side 5:1
        inv_ce = recip_fn(cos_fn(e))
        Fv = (
            cos_fn(g) * He
            + cos_fn(g) * inv_ce * (K58 - max_sin_range(e, signs["e"], consts["X5_lo"], consts["X5_hi"]))
            - max_sin_range(g - e, signs["ge"], consts["X8_lo"], consts["X8_hi"]) * inv_ce
            + F3
        )

    # Combining weights: cP*p + cF*n - cQ*q = 0
    # p = (sin psi, -cos psi), n = (-sin g, cos g), q = (cos om, sin om)
    cP = cos_fn(om - g)
    cF = cos_fn(v - u)
    cQ = sin_fn(psi - g)

    M = cP * cos_fn(psi) + cQ * cs_om
    N = cP * P0 + cF * Fv + cQ * (cs_om * Ht + Q0)
    G = N - M * L_target
    pos_checks = (cP, cF, cQ, sin_fn(psi), cos_fn(psi), cos_fn(om), sin_fn(om), cos_fn(g), cos_fn(e))
    return G, M, N, pos_checks


def verify_symbolic_identities() -> dict:
    """Independently verify vector identity cP*p + cF*n - cQ*q = 0 and
    zero-face identity G(0, al) = (2*sqrt(2)/3)*(1 - cos al)*(2*cos al - 1)."""
    al, u, v, g = sp.symbols("al u v g", real=True)
    psi = sp.pi / 4 + al + u
    om = sp.pi / 4 + al + v
    cP = sp.cos(om - g)
    cF = sp.cos(v - u)
    cQ = sp.sin(psi - g)
    vec_x = sp.trigsimp(cP * sp.sin(psi) + cF * (-sp.sin(g)) - cQ * sp.cos(om))
    vec_y = sp.trigsimp(cP * (-sp.cos(psi)) + cF * sp.cos(g) - cQ * sp.sin(om))
    assert vec_x == 0 and vec_y == 0, f"Vector identity failed: {(vec_x, vec_y)}"

    # Zero face for all 4 option combinations and all 2^9? Wait: test uniform +1, -1 AND random mixed sign patterns
    consts = {k: sp.Symbol(k, real=True) for k in ("T12", "T5", "T1", "X5_lo", "X5_hi", "X8_lo", "X8_hi")}
    vmap = {k: sp.Integer(0) for k in VAR_NAMES}
    vmap["al"] = al
    L_sym = 3 + 4 * sp.sqrt(2) / 3
    c = sp.cos(al)
    expected_M = sp.Rational(1, 2) + c ** 2
    expected_N = 3 * c ** 2 + 2 * sp.sqrt(2) * c + sp.Rational(3, 2)
    expected_G = (2 * sp.sqrt(2) / 3) * (1 - c) * (2 * c - 1)

    for opt12 in (0, 1):
        for opt58 in (0, 1):
            for s_val in (1, -1):
                signs = {k: s_val for k in ("a", "b", "ba", "e", "g", "ge", "t", "u", "v")}
                Gs, Ms, Ns, _ = eval_endgame_G(
                    vmap, signs, opt12, opt58, consts, L_sym,
                    sin_fn=sp.sin, cos_fn=sp.cos, recip_fn=lambda x: 1 / x,
                    pi4=sp.pi / 4, sqrt2=sp.sqrt(2), half=sp.Rational(1, 2),
                )
                assert sp.simplify(Ms - expected_M) == 0
                assert sp.simplify(Ns - expected_N) == 0
                assert sp.simplify(Gs - expected_G) == 0

    # Check Wainwright point (all 8 variables = 0): M = 3/2, N = 3/2 * L*, G = 0
    assert expected_M.subs(al, 0) == sp.Rational(3, 2)
    assert sp.simplify(expected_N.subs(al, 0) - sp.Rational(3, 2) * L_sym) == 0
    assert expected_G.subs(al, 0) == 0

    return {
        "vector_combination_exact_zero": True,
        "zero_face_all_options_exact": True,
        "wainwright_sharp_G_zero": True,
    }


def iv_atan_ratio(num: int, den: int) -> iv.mpf:
    """Rigorous 150-bit enclosure of atan(num/den) for 0 < num < den via verified sin/cos."""
    with mpmath.workprec(180):
        approx = mpmath.atan(mpmath.mpf(num) / mpmath.mpf(den))
        eps = mpmath.mpf(2) ** (-130)
        lo_m = approx - eps
        hi_m = approx + eps
    lo_iv = iv.mpf(lo_m)
    hi_iv = iv.mpf(hi_m)
    assert lo_iv.a > 0 and hi_iv.b < (PI_IV / 2).a
    tan_lo = iv.sin(lo_iv) / iv.cos(lo_iv)
    tan_hi = iv.sin(hi_iv) / iv.cos(hi_iv)
    ratio = iv.mpf(num) / iv.mpf(den)
    assert tan_lo.b < ratio.a and tan_hi.a > ratio.b, "atan enclosure failed"
    return iv.mpf([lo_iv.a, hi_iv.b])


def iv_atan_k(k: int) -> iv.mpf:
    """Rigorous 150-bit interval enclosure of phi(k) = angle of dir(k)."""
    assert 0 <= k <= K_MAX
    if k == 0:
        return iv.mpf(0)
    if k == K_HALF:
        return PI_IV / 4
    if k == K_MAX:
        return PI_IV / 2
    if k < K_HALF:
        return iv_atan_ratio(k, K_HALF)
    return PI_IV / 2 - iv_atan_ratio(K_MAX - k, K_HALF)


def angle_deviation_window(k0: int, k1: int, g0: int, g1: int, is_tilted: bool) -> iv.mpf | None:
    if is_tilted:
        lo = (iv_atan_k(k0) - PI_IV / 4).a
        hi = (iv_atan_k(k1) - PI_IV / 4).b
        return iv.mpf([lo, hi])
    if g0 >= 0 and g0 <= K_HALF and g1 >= K_HALF:
        lo = (iv_atan_k(g1) - PI_IV / 2).a
        hi = iv_atan_k(g0).b
        return iv.mpf([lo, hi])
    if k1 <= K_HALF:
        return iv.mpf([iv_atan_k(k0).a, iv_atan_k(k1).b])
    if k0 >= K_HALF:
        return iv.mpf([(iv_atan_k(k0) - PI_IV / 2).a, (iv_atan_k(k1) - PI_IV / 2).b])
    return None


def iv_support(rel: iv.mpf) -> iv.mpf:
    return (abs(iv.cos(rel)) + abs(iv.sin(rel))) / 2


SECTORS_2D = [
    (((1, 0), (1, 1)), (1, 1, -1)),
    (((1, 1), (0, 1)), (1, 1, 1)),
    (((0, 1), (-1, 0)), (-1, 1, 1)),
    (((-1, 0), (-1, -1)), (-1, -1, 1)),
    (((-1, -1), (0, -1)), (-1, -1, -1)),
    (((0, -1), (1, 0)), (1, -1, -1)),
]
SECTORS_1D = [(((1,),), (1,)), (((-1,),), (-1,))]
BLOCK_ORDER = [
    (("e", "g"), ("e", "g", "ge")),
    (("a", "b"), ("a", "b", "ba")),
    (("t",), ("t",)),
    (("u",), ("u",)),
    (("v",), ("v",)),
]


def restrict_sign(interval: iv.mpf, s: int, include_zero_hull: bool) -> iv.mpf | None:
    lo = min(interval.a, iv.mpf(0).a) if include_zero_hull else interval.a
    hi = max(interval.b, iv.mpf(0).b) if include_zero_hull else interval.b
    if s > 0:
        lo = max(lo, iv.mpf(0).a)
    else:
        hi = min(hi, iv.mpf(0).b)
    return iv.mpf([lo, hi]) if lo <= hi else None


def active_sectors(block, box: dict[str, iv.mpf], include_zero_hull: bool):
    names, kinks = block
    res = []
    if len(names) == 1:
        x = names[0]
        for rays, (sx,) in SECTORS_1D:
            if restrict_sign(box[x], sx, False) is None:
                continue
            res.append((rays, {kinks[0]: sx}, {x: restrict_sign(box[x], sx, include_zero_hull)}))
    else:
        x, y = names
        for rays, (sx, sy, sd) in SECTORS_2D:
            xp = restrict_sign(box[x], sx, False)
            yp = restrict_sign(box[y], sy, False)
            if xp is None or yp is None:
                continue
            diff = yp - xp
            if sd > 0 and diff.b < 0:
                continue
            if sd < 0 and diff.a > 0:
                continue
            res.append((
                rays,
                {kinks[0]: sx, kinks[1]: sy, kinks[2]: sd},
                {
                    x: restrict_sign(box[x], sx, include_zero_hull),
                    y: restrict_sign(box[y], sy, include_zero_hull),
                },
            ))
    return res


def bound_dir_deriv(region, block_vars, ray, signs, opt12, opt58, consts, L_target):
    ray_map = {k: 0 for k in VAR_NAMES}
    for name, r in zip(block_vars, ray):
        ray_map[name] = r
    v_box = {k: IntervalJet2.variable(VAR_IDX[k], region[k], ray_map[k]) for k in VAR_NAMES}
    Gb, Mb, _, pos = eval_endgame_G(v_box, signs, opt12, opt58, consts, L_target)
    if not (Mb.val.a > 0 and all(p.val.a > 0 for p in pos)):
        return None
    # Midpoint strictly inside region
    mid = {}
    for k in VAR_NAMES:
        m = region[k].mid
        assert region[k].a <= m <= region[k].b
        mid[k] = iv.mpf(m)
    v_mid = {k: IntervalJet2.variable(VAR_IDX[k], mid[k], ray_map[k]) for k in VAR_NAMES}
    Gm, _, _, _ = eval_endgame_G(v_mid, signs, opt12, opt58, consts, L_target)
    mv = Gm.df
    for k in VAR_NAMES:
        mv = mv + Gb.gdf[VAR_IDX[k]] * (region[k] - mid[k])
    return max(mv.a, Gb.df.a)


CONTACTS_SPEC = [
    (2, 1, {(1, 0), (2, 2)}),
    (2, 14, {(14, 1)}),
    (13, 14, {(14, 3), (13, 1)}),
    (11, 13, {(13, 0), (11, 2)}),
    (10, 11, {(11, 0)}),
    (13, 8, {(8, 1)}),
    (8, 5, {(5, 1), (8, 3)}),
]
EIGHT_ROLES = (1, 2, 5, 8, 10, 11, 13, 14)
TILTED_ROLES = {11, 13, 14}
RHO_MAP = {
    1: 1, 2: 3, 3: 2, 4: 4, 5: 7, 7: 5, 6: 9, 9: 6, 8: 8,
    10: 15, 15: 10, 11: 16, 16: 11, 12: 17, 17: 12, 13: 18, 18: 13, 14: 19, 19: 14,
}


def cleanroom_leaf_test(sq: dict, LG: int, L_target=L_STAR_IV) -> tuple[bool, float | None, str]:
    Lc_iv = iv.mpf(LG) / iv.mpf(ONE)
    assert (Lc_iv - L_STAR_IV).a > 0
    x0_max = iv.mpf((Lc_iv - iv.sqrt(19)).b)

    # 1. Contact exclusion check
    for A, B, allowed in CONTACTS_SPEC:
        dx = sq[A]["x"] - sq[B]["x"]
        dy = sq[A]["y"] - sq[B]["y"]
        for owner, other, sgn in ((B, A, 1), (A, B, -1)):
            for side_k in range(4):
                phi = sq[owner]["th"] + side_k * (PI_IV / 2)
                proj = sgn * (iv.cos(phi) * dx + iv.sin(phi) * dy)
                req = iv.mpf(1) / 2 + iv_support(phi - sq[other]["th"])
                if not (proj.b < req.a):
                    if (owner, side_k) not in allowed:
                        return False, None, f"unexcluded contact {A}-{B} owner {owner} side {side_k}"

    # 2. Angle deviation box
    box = {
        "a": sq[1]["th"],
        "b": sq[2]["th"],
        "e": sq[5]["th"],
        "g": sq[8]["th"],
        "t": sq[10]["th"],
        "al": sq[13]["th"] - PI_IV / 4,
        "u": sq[14]["th"] - sq[13]["th"],
        "v": sq[11]["th"] - sq[13]["th"],
    }
    if not all(abs(val).b < 0.35 for val in box.values()):
        return False, None, "angle deviation >= 0.35"

    # 3. Transverse and lever constants
    dx12 = sq[2]["x"] - sq[1]["x"]
    dy12 = sq[2]["y"] - sq[1]["y"]
    T12 = max(
        abs(-iv.sin(box["a"]) * dx12 + iv.cos(box["a"]) * dy12).b,
        abs(-iv.sin(box["b"]) * dx12 + iv.cos(box["b"]) * dy12).b,
    )
    ds5 = sq[13]["s"] - sq[14]["s"]
    dd5 = sq[13]["d"] - sq[14]["d"]
    T5 = abs((ds5 * iv.cos(box["al"]) - dd5 * iv.sin(box["al"])) / SQRT2_IV).b

    ds1 = sq[11]["s"] - sq[13]["s"]
    dd1 = sq[11]["d"] - sq[13]["d"]
    T1 = abs((-dd1 * iv.cos(box["al"]) - ds1 * iv.sin(box["al"])) / SQRT2_IV).b

    consts = {
        "T12": iv.mpf(T12),
        "T5": iv.mpf(T5),
        "T1": iv.mpf(T1),
        "X5_lo": iv.mpf(sq[5]["x"].a) - x0_max,
        "X5_hi": iv.mpf(sq[5]["x"].b),
        "X8_lo": iv.mpf(sq[8]["x"].a) - x0_max,
        "X8_hi": iv.mpf(sq[8]["x"].b),
    }

    # 4. Zero-face check: cos(al) > 1/2 AND G(0, al) >= 0 for L_target!
    # Notice: for L_target == L_STAR_IV, G(0, al) = (2*sqrt(2)/3)*(1-c)*(2c-1) >= 0.
    # For mutant control L_target > L_STAR_IV, check exact zero face at al in box['al']:
    c_al = iv.cos(box["al"])
    if not (c_al.a > 0.5):
        return False, None, "cos(al) <= 0.5"
    if L_target is not L_STAR_IV:
        # Check G(0, al) >= 0 directly at al = 0 if 0 in box['al'], else over box['al']
        test_al = iv.mpf(0) if (box["al"].a <= 0 <= box["al"].b) else box["al"]
        vz = {k: IntervalJet2(0) for k in VAR_NAMES}
        vz["al"] = IntervalJet2(test_al)
        Gz, Mz, _, _ = eval_endgame_G(
            vz, {k: 1 for k in ("a", "b", "ba", "e", "g", "ge", "t", "u", "v")},
            0, 0, consts, L_target
        )
        if not (Mz.val.a > 0 and Gz.val.a >= 0):
            return False, float(Gz.val.a), f"zero-face G < 0 for modified L_target ({float(Gz.val.a):.3e})"

    # 5. Monotone path directional derivative checks
    worst = None
    for opt12 in (0, 1):
        for opt58 in (0, 1):
            for bi, block in enumerate(BLOCK_ORDER):
                prev_secs = [active_sectors(bk, box, False) for bk in BLOCK_ORDER[:bi]]
                cur_secs = active_sectors(block, box, True)
                assert cur_secs, "empty current sector"
                for rays, cur_sg, cur_iv in cur_secs:
                    for combo in itertools.product(*prev_secs):
                        region = {k: iv.mpf(0) for k in VAR_NAMES}
                        region["al"] = box["al"]
                        signs = {k: 1 for k in ("a", "b", "ba", "e", "g", "ge", "t", "u", "v")}
                        for _, sg, iv_d in combo:
                            signs.update(sg)
                            region.update(iv_d)
                        signs.update(cur_sg)
                        region.update(cur_iv)
                        for ray in rays:
                            lb = bound_dir_deriv(region, block[0], ray, signs, opt12, opt58, consts, L_target)
                            if lb is None:
                                return False, None, f"positivity failed at {block[0]}"
                            if worst is None or lb < worst:
                                worst = lb
                            if lb < 0:
                                return False, float(lb), f"slope < 0 at {block[0]} ray {ray}: {float(lb):.3e}"

    return True, float(worst), "ok"


def parse_leaf_file(path: pathlib.Path) -> list[dict]:
    leaves = []
    cur = None
    for line in path.read_text().splitlines():
        parts = line.split()
        if not parts:
            continue
        if parts[0] == "LEAF":
            cur = {"LG": int(parts[2]), "NO": int(parts[3]), "owners": {}}
            leaves.append(cur)
        elif parts[0] == "O":
            assert cur is not None
            cur["owners"][int(parts[1])] = {
                "n": int(parts[2]),
                "box": [int(x) for x in parts[3:11]],
                "k": [int(x) for x in parts[11:15]],
            }
    return leaves


def extract_eight_squares(leaf: dict, owner_of: dict[int, int], sym: str) -> dict | None:
    LG = leaf["LG"]
    sq = {}

    def scaled_iv(lo: int, hi: int) -> iv.mpf:
        return iv.mpf([(iv.mpf(lo) / ONE).a, (iv.mpf(hi) / ONE).b])

    for role in EIGHT_ROLES:
        src_role = role if sym == "id" else RHO_MAP[role]
        o = leaf["owners"][owner_of[src_role]]
        b = o["box"]
        k0, k1, g0, g1 = o["k"]
        dev = angle_deviation_window(k0, k1, g0, g1, role in TILTED_ROLES)
        if dev is None:
            return None
        if sym == "id":
            sq[role] = {
                "x": scaled_iv(b[0], b[1]),
                "y": scaled_iv(b[2], b[3]),
                "s": scaled_iv(b[4], b[5]),
                "d": scaled_iv(b[6], b[7]),
                "th": dev + (PI_IV / 4 if role in TILTED_ROLES else 0),
            }
        else:
            dev = -dev
            sq[role] = {
                "x": scaled_iv(LG - b[3], LG - b[2]),
                "y": scaled_iv(LG - b[1], LG - b[0]),
                "s": scaled_iv(2 * LG - b[5], 2 * LG - b[4]),
                "d": scaled_iv(b[6], b[7]),
                "th": dev + (PI_IV / 4 if role in TILTED_ROLES else 0),
            }
    return sq


def verify_all_capture_leaves_and_coverage() -> dict:
    WCELL = {
        1: 20, 2: 21, 3: 15, 4: 4, 5: 3, 6: 2, 7: 9, 8: 8, 9: 14, 10: 24,
        11: 19, 12: 23, 13: 13, 14: 17, 15: 0, 16: 1, 17: 5, 18: 7, 19: 11,
    }
    cls_mods = {"W": {}, "A": {12: 22}, "B": {16: 5, 17: 10}}

    summary = {}
    sample_leaf_for_mutant = None

    for cls in ("W", "A", "B"):
        cmap = dict(WCELL)
        cmap.update(cls_mods[cls])
        cs = sorted(cmap.values())
        owner_of = {s: cs.index(c) for s, c in cmap.items()}

        cap = json.loads((SRC / f"results/capture_{cls}.json").read_text())
        nodes = cap["nodes"]

        # Check Level-1 partition covers [0, 2^23] exactly with no gaps
        l1_nodes = [n for n in nodes if "19" not in n["windows"]]
        l2_nodes = [n for n in nodes if "19" in n["windows"]]
        l1_intervals = sorted(tuple(n["windows"]["14"]) for n in l1_nodes)
        assert l1_intervals[0][0] == 0 and l1_intervals[-1][1] == K_MAX
        for (a1, b1), (a2, b2) in zip(l1_intervals, l1_intervals[1:]):
            assert b1 == a2, f"Gap/overlap in L1 for {cls}: {(a1, b1)} vs {(a2, b2)}"

        # Check every SPLIT L1 node has L2 children covering [0, 2^23] for sq 19
        split_l1 = [tuple(n["windows"]["14"]) for n in l1_nodes if n["result"] == "SPLIT"]
        l2_by_w14: dict[tuple[int, int], list[tuple[int, int]]] = {}
        for n in l2_nodes:
            w14 = tuple(n["windows"]["14"])
            w19 = tuple(n["windows"]["19"])
            l2_by_w14.setdefault(w14, []).append(w19)
            assert n["result"] in ("INFEASIBLE", "CAPTURED"), f"L2 unresolved: {cls} {n['windows']}"
        assert set(split_l1) == set(l2_by_w14.keys())
        for w14, w19s in l2_by_w14.items():
            w19s.sort()
            assert w19s[0][0] == 0 and w19s[-1][1] == K_MAX
            for (a1, b1), (a2, b2) in zip(w19s, w19s[1:]):
                assert b1 == a2, f"Gap/overlap in L2 for {cls} {w14}"

        # Independently verify every CAPTURED leaf using our clean-room 150-bit verifier
        captured_count = 0
        min_slope = None
        max_slope_diff = 0.0
        for n in nodes:
            if n["result"] != "CAPTURED":
                continue
            win = n["windows"]
            fname = f"cap_{cls}" + "".join(
                f"_s{s}_{a}_{b}" for s, (a, b) in sorted((int(k), v) for k, v in win.items())
            )
            leaf_path = SRC / "results/work" / (fname + ".leaf")
            leaves = parse_leaf_file(leaf_path)
            assert len(leaves) == 1
            lf = leaves[0]
            sym = n["sym"]
            sq = extract_eight_squares(lf, owner_of, sym)
            assert sq is not None, f"Could not extract window for {fname}"
            ok, slope, msg = cleanroom_leaf_test(sq, lf["LG"])
            assert ok, f"Clean-room endgame FAILED on {fname} ({sym}): {msg}"
            assert slope is not None and slope > 0
            if min_slope is None or slope < min_slope:
                min_slope = slope
            diff = abs(slope - n["min_slope"])
            if diff > max_slope_diff:
                max_slope_diff = diff
            captured_count += 1
            if sample_leaf_for_mutant is None and cls == "W" and sym == "id":
                sample_leaf_for_mutant = (fname, sq, lf["LG"])

        summary[cls] = {
            "total_nodes": len(nodes),
            "l1_count": len(l1_nodes),
            "l2_count": len(l2_nodes),
            "split_count": len(split_l1),
            "captured_verified": captured_count,
            "infeasible_recorded": sum(1 for n in nodes if n["result"] == "INFEASIBLE"),
            "cleanroom_min_slope": round(min_slope, 6) if min_slope is not None else None,
            "max_abs_diff_vs_producer_slope": float(f"{max_slope_diff:.3e}"),
            "angle_partition_exact_cover": True,
        }

    # Endgame negative / mutant controls!
    assert sample_leaf_for_mutant is not None
    m_name, m_sq, m_LG = sample_leaf_for_mutant

    # Control E1: Raise L_target by +1e-6 above L* -> MUST FAIL (impossible lower bound)
    ok_e1, val_e1, msg_e1 = cleanroom_leaf_test(m_sq, m_LG, L_target=L_STAR_IV + iv.mpf("1e-6"))
    assert not ok_e1, "Mutant control E1 (L_target = L* + 1e-6) unexpectedly passed!"

    # Control E2: Widen square 14's x-box by +1.0 to break contact separation -> MUST FAIL
    m_sq2 = {k: dict(v) for k, v in m_sq.items()}
    m_sq2[14]["x"] = iv.mpf([m_sq2[14]["x"].a - 1.0, m_sq2[14]["x"].b + 1.0])
    ok_e2, _, msg_e2 = cleanroom_leaf_test(m_sq2, m_LG)
    assert not ok_e2, "Mutant control E2 (widened box breaking contact exclusion) unexpectedly passed!"

    # Control E3: Widen square 13's angle window to +/- 0.40 rad (> 0.35) -> MUST FAIL
    m_sq3 = {k: dict(v) for k, v in m_sq.items()}
    m_sq3[13]["th"] = iv.mpf([PI_IV.a / 4 - 0.40, PI_IV.b / 4 + 0.40])
    ok_e3, _, msg_e3 = cleanroom_leaf_test(m_sq3, m_LG)
    assert not ok_e3, "Mutant control E3 (angle window >= 0.35) unexpectedly passed!"

    return {
        "classes": summary,
        "total_captured_verified": sum(v["captured_verified"] for v in summary.values()),
        "mutant_controls": {
            "E1_impossible_Lstar_plus_1e-6": {"rejected": not ok_e1, "message": msg_e1},
            "E2_widened_box_breaks_contact": {"rejected": not ok_e2, "message": msg_e2},
            "E3_angle_window_exceeds_0_35": {"rejected": not ok_e3, "message": msg_e3},
        },
    }


def main() -> None:
    print("[1/4] Verifying upper bound in Q(sqrt(2)) + negative controls...")
    w19 = verify_upper_packing(SRC / "data/wainwright19.json")
    assert w19["valid"], w19
    clsA = verify_upper_packing(SRC / "data/class_A_example.json")
    assert clsA["valid"], clsA
    # Negative control: shrink side by 10^-9
    w19_shrunk = verify_upper_packing(SRC / "data/wainwright19.json", side_delta=Fraction(-1, 10**9))
    assert not w19_shrunk["valid"], "Shrunk Wainwright packing should fail!"
    print(f"  wainwright19.json: PASS (wall_contacts={w19['wall_contacts']}, pair_contacts={w19['pair_contacts']})")
    print(f"  class_A_example.json: PASS (wall_contacts={clsA['wall_contacts']}, pair_contacts={clsA['pair_contacts']})")
    print(f"  shrunk L*-1e-9 control: REJECTED ({w19_shrunk['reason']})")

    print("[2/4] Verifying 25-cell tiling, D_4 symmetry, Burnside & full 177,100-subset orbit census...")
    cell_res = build_and_verify_25_cells()
    print(f"  25-cell tiling & symmetry: PASS (Burnside={cell_res['burnside_orbits']}, enumerated={cell_res['enumerated_orbits']})")
    print(f"  census accounting: {cell_res['census_verdict_counts']}, hard={cell_res['hard_count']}, deferred={cell_res['deferred_masks']}")

    print("[3/4] Verifying symbolic vector & zero-face identities...")
    sym_res = verify_symbolic_identities()
    print(f"  symbolic identities: PASS ({sym_res})")

    print("[4/4] Running 150-bit clean-room endgame verifier on all 39 captured leaves + angle cover + mutants...")
    eg_res = verify_all_capture_leaves_and_coverage()
    for cls, info in eg_res["classes"].items():
        print(
            f"  class {cls}: {info['captured_verified']} captured verified, "
            f"{info['infeasible_recorded']} infeasible, {info['split_count']} split, "
            f"min_slope={info['cleanroom_min_slope']} (max diff vs producer: {info['max_abs_diff_vs_producer_slope']:.2e})"
        )
    print(f"  endgame mutant controls: {eg_res['mutant_controls']}")

    receipt = {
        "upper_bound": {
            "wainwright19": w19,
            "class_A_example": clsA,
            "negative_control_Lstar_minus_1e-9": w19_shrunk,
        },
        "cells_and_census": cell_res,
        "symbolic_identities": sym_res,
        "endgame_cleanroom_150bit": eg_res,
    }
    OUT.write_text(json.dumps(receipt, indent=2) + "\n")
    print(f"ALL CLEAN-ROOM CHECKS PASSED -> {OUT}")


if __name__ == "__main__":
    main()
