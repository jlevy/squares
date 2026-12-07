"""C7: the eight statements of a containment leaf (issue 1114), verified with exact
outward-rounded interval arithmetic.

Written by review lane r1114 from the source's docs/LEAF_SPEC.md (Sections 1 to 4, 6)
and docs/LEMMA.md (Sections 1 and 3) only, before any program of the source was opened.
Standard library only; no floating point.

Usage:
  python -I r1114_leaf.py --selftest
  python -I r1114_leaf.py --chk FILE.chk --grid CERT_OR_GRID --pattern PATTERN.json
                          --sel K,G [--mu P/Q] [--json OUT.json]

--chk is a leaf-domain file in the layout of LEAF_SPEC Section 6 (blocks `HLEAF n` with
one line `HT i mark bins a0-a1 ... r q0 .. q7` per tile). --grid is a certificate (its
GRID block is read; .gz allowed) or a text file with one `p q` breakpoint per line.
--pattern is a JSON object with `h` = [sw, fx, fy] and `role_mark` = {role: mark} for the
15 roles 0, 1, 3, 4, 6, 7, 9, 10, 12, 14, 15, 16, 18, 22, 24. K is the corner (0 SW,
1 SE, 2 NW, 3 NE, in the frame after h) and G the group (1: H1; 2: H2, H3, G).

Arithmetic. A number is an interval [lo, hi] of integers in units of 2^-96; sums are
exact, products are rounded outward. sqrt 2 is enclosed by an integer square root. No
angle is ever computed: the cosine and sine of a bin end theta_j = 2 arctan(p/q) are the
rationals (q^2-p^2)/(q^2+p^2) and 2pq/(q^2+p^2), a deviation from the catalogue angle is
theta, theta - pi/2 or theta - pi/4, whose cosine and sine follow exactly (with sqrt 2),
and the functions of an interval of deviations inside (-pi/2, pi/2) follow from
monotonicity: sin is increasing, cos has its minimum at an end and is at most 1.

What a verdict means. `verified` for a leaf: for every choice of poses in the leaf's
product domain (each tile's centre in the given ranges of x, y, x + y, y - x, its angle
in the hull of its non-empty bins) the statement (K, G) of LEAF_SPEC Section 3 holds, in
group 2 with one of the two parameter pairs of LEAF_SPEC Section 4. The leaf domains
themselves are an input: this program does not check that they are what a tree derives.
"""

from __future__ import annotations

import argparse
import gzip
import json
import sys
from fractions import Fraction as F
from math import isqrt

SH = 96
ONE = 1 << SH


class Iv:
    __slots__ = ("lo", "hi")

    def __init__(self, lo: int, hi: int) -> None:
        self.lo = lo
        self.hi = hi

    @staticmethod
    def of(x) -> "Iv":
        x = F(x)
        n, d = x.numerator * ONE, x.denominator
        return Iv(n // d, -((-n) // d))

    def __add__(self, o):
        o = o if isinstance(o, Iv) else Iv.of(o)
        return Iv(self.lo + o.lo, self.hi + o.hi)

    __radd__ = __add__

    def __neg__(self):
        return Iv(-self.hi, -self.lo)

    def __sub__(self, o):
        o = o if isinstance(o, Iv) else Iv.of(o)
        return Iv(self.lo - o.hi, self.hi - o.lo)

    def __rsub__(self, o):
        return Iv.of(o) - self

    def __mul__(self, o):
        o = o if isinstance(o, Iv) else Iv.of(o)
        ps = (self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi)
        return Iv(min(ps) >> SH, -((-max(ps)) >> SH))

    __rmul__ = __mul__

    def abs(self) -> "Iv":
        if self.lo >= 0:
            return self
        if self.hi <= 0:
            return -self
        return Iv(0, max(-self.lo, self.hi))

    def half(self) -> "Iv":
        return Iv(self.lo >> 1, -((-self.hi) >> 1))

    def pos(self) -> bool:
        return self.lo > 0

    def lo_q(self) -> F:
        return F(self.lo, ONE)

    def hi_q(self) -> F:
        return F(self.hi, ONE)

    def __repr__(self) -> str:
        return f"[{float(self.lo_q()):.12g}, {float(self.hi_q()):.12g}]"


def div_up(num_hi: int, den_lo: int) -> int:
    """An upper bound, in units of 2^-96, of num/den for num <= num_hi (>= 0), den >= den_lo > 0."""
    return -((-(num_hi << SH)) // den_lo)


_S = isqrt(2 << (2 * SH))
SQRT2 = Iv(_S, _S + 1)
assert _S * _S <= (2 << (2 * SH)) < (_S + 1) * (_S + 1)
INV_SQRT2 = SQRT2.half()
HALF = F(1, 2)


class Ang:
    """An interval of deviations inside (-pi/2, pi/2), given by the (cos, sin) of its ends."""

    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi) -> None:
        self.lo = lo
        self.hi = hi

    def flip(self) -> "Ang":
        return Ang((self.hi[0], -self.hi[1]), (self.lo[0], -self.lo[1]))

    def within_quarter(self) -> bool:
        """|deviation| < pi/4 at both ends, certified."""
        return all((c - s.abs()).pos() for c, s in (self.lo, self.hi))

    def ordered(self) -> bool:
        s = self.hi[1] * self.lo[0] - self.hi[0] * self.lo[1]
        return s.hi >= 0

    def cos(self) -> Iv:
        lo = min(self.lo[0].lo, self.hi[0].lo)
        if self.lo[1].lo <= 0 <= self.hi[1].hi:
            hi = ONE
        else:
            hi = min(ONE, max(self.lo[0].hi, self.hi[0].hi))
        return Iv(lo, hi)

    def sin(self) -> Iv:
        return Iv(self.lo[1].lo, self.hi[1].hi)

    def minus(self, o: "Ang") -> "Ang":
        def rot(a, b):
            return (a[0] * b[0] + a[1] * b[1], a[1] * b[0] - a[0] * b[1])
        return Ang(rot(self.lo, o.hi), rot(self.hi, o.lo))

    def hi_maybe_pos(self) -> bool:
        return self.hi[1].hi > 0

    def lo_surely_nonneg(self) -> bool:
        return self.lo[1].lo >= 0

    def lo_maybe_neg(self) -> bool:
        return self.lo[1].lo < 0

    def tan_half_hi_up(self) -> F:
        """Upper bound of tan(hi/2) = sin/(1 + cos) when sin(hi) may be positive."""
        return F(div_up(max(self.hi[1].hi, 0), ONE + self.hi[0].lo), ONE)

    def tan_half_neg_lo_up(self) -> F:
        """Upper bound of tan(-lo/2)."""
        return F(div_up(max(-self.lo[1].lo, 0), ONE + self.lo[0].lo), ONE)


ZERO_ANG = Ang((Iv.of(1), Iv.of(0)), (Iv.of(1), Iv.of(0)))

CORNER_SIGN = ((1, 1), (-1, 1), (1, -1), (-1, -1))
ROLE_A = (0, 3, 6, 9)
ROLE_B = (1, 4, 7, 10)
ROLE_T = (12, 16, 14, 18)
ROLE_C = {1: 22, 3: 24}
ROLE_Z = 15
TILTED = {12, 14, 15, 16, 18}
ROLES = (0, 1, 3, 4, 6, 7, 9, 10, 12, 14, 15, 16, 18, 22, 24)


def frame(dom: dict, k: int, h: tuple) -> dict:
    """Frame coordinates of a tile domain. dom: x, y, s (= x + y), d (= y - x) as Iv, ang
    (board deviation as Ang)."""
    sw, fx, fy = h
    sx, sy = CORNER_SIGN[k]
    sgx = sx * (-1) ** fx
    sgy = sy * (-1) ** fy
    eps = sx * sy * (-1) ** (sw + fx + fy)
    a, b = (dom["y"], dom["x"]) if sw else (dom["x"], dom["y"])
    X = a if sgx > 0 else -a
    Y = b if sgy > 0 else -b
    s, d = dom["s"], dom["d"]
    diff_ba = -d if sw else d          # b - a
    if sgx > 0 and sgy > 0:
        xy, yx = s, diff_ba
    elif sgx < 0 and sgy < 0:
        xy, yx = -s, -diff_ba
    elif sgx > 0 and sgy < 0:
        xy, yx = -diff_ba, -s          # a - b, -(a + b)
    else:
        xy, yx = diff_ba, s            # b - a, a + b
    ang = dom["ang"] if eps > 0 else dom["ang"].flip()
    return {"X": X, "Y": Y, "U": xy * INV_SQRT2, "V": yx * INV_SQRT2, "ang": ang}


def stmt1(B: dict, T: dict, Z: dict) -> dict:
    cb, sb = B["ang"].cos(), B["ang"].sin()
    pU = B["U"] + cb * INV_SQRT2
    pV = B["V"] + sb * INV_SQRT2
    cph, sph = Z["ang"].cos(), Z["ang"].sin()
    cps, sps = T["ang"].cos(), T["ang"].sin()
    m = {}
    m["H1a_lower"] = pV - Z["V"]
    m["H1a_upper"] = (cph - sph.abs()).half() - (pV - Z["V"])
    m["H1b"] = (cps - sps.abs()).half() - (pV - T["V"]).abs()
    qT = (T["U"] - pU) * cps + (T["V"] - pV) * sps
    qZ = (Z["U"] - pU) * cph + (Z["V"] - pV) * sph
    m["H1c_qT"] = qT
    m["H1c_order"] = qZ * cps - qT * cph
    ok = all(v.pos() for v in m.values()) and all(r["ang"].within_quarter() for r in (B, T, Z))
    return {"ok": ok, "margins": {k: float(v.lo_q()) for k, v in m.items()}}


def stmt2(A: dict, B: dict, C: dict | None, m: int, mu: F) -> dict:
    roles = [A, B] + ([C] if C is not None else [])
    if not all(r["ang"].within_quarter() for r in roles):
        return {"ok": False, "margins": {}, "why": "a deviation is not certified below pi/4"}
    cb, sb = B["ang"].cos(), B["ang"].sin()
    gam = B["ang"].minus(A["ang"])
    cg, sg = gam.cos(), gam.sin()
    bax, bay = B["X"] - A["X"], B["Y"] - A["Y"]
    d = bax * cb + bay * sb
    w = (cg - sg.abs()).half()
    ca, sa = A["ang"].cos(), A["ang"].sin()
    h2b_base = bay * ca - bax * sa
    east = C is not None
    if east:
        gam2 = B["ang"].minus(C["ang"])
        cg2, sg2 = gam2.cos(), gam2.sin()
        bcx, bcy = B["X"] - C["X"], B["Y"] - C["Y"]
        d2 = bcy * cb - bcx * sb
        w2 = (cg2 - sg2.abs()).half()
        cc, sc = C["ang"].cos(), C["ang"].sin()
        h3b_base = bcx * cc + bcy * sc
    margins: dict = {}

    def pair(tag: str, s: F, s2: F) -> bool:
        ok = 0 < s < 1
        v = w - (d + HALF - s).abs()
        margins[f"H2a{tag}"] = float(v.lo_q())
        ok = ok and v.pos()
        v = h2b_base + sg * (HALF - s)
        margins[f"H2b{tag}"] = float(v.lo_q())
        ok = ok and v.pos()
        if east:
            ok = ok and 0 < s2 < 1
            v = w2 - (d2 + HALF - s2).abs()
            margins[f"H3a{tag}"] = float(v.lo_q())
            ok = ok and v.pos()
            v = h3b_base - sg2 * (HALF - s2)
            margins[f"H3b{tag}"] = float(v.lo_q())
            ok = ok and v.pos()
        else:
            ok = ok and 0 <= s2 <= 1
        return ok

    s_plus = min(F(1), d.lo_q() + HALF + w.lo_q()) - mu
    s_minus = max(F(0), d.hi_q() + HALF - w.lo_q()) + mu
    if east:
        s2_plus = max(F(0), d2.hi_q() + HALF - w2.lo_q()) + mu
        s2_minus = min(F(1), d2.lo_q() + HALF + w2.lo_q()) - mu
    else:
        s2_plus, s2_minus = F(0), F(1)
    ok = True
    beta = B["ang"]
    if beta.hi_maybe_pos() or beta.lo_surely_nonneg():
        ok = pair("+", s_plus, s2_plus) and ok
        if beta.hi_maybe_pos():
            g = s_plus - s2_plus - (m + 2) * beta.tan_half_hi_up()
            margins["G+"] = float(g)
            ok = ok and g > 0
    if beta.lo_maybe_neg():
        ok = pair("-", s_minus, s2_minus) and ok
        g = s2_minus - s_minus - (m + 2) * beta.tan_half_neg_lo_up()
        margins["G-"] = float(g)
        ok = ok and g > 0
    return {"ok": bool(ok), "margins": margins}


def statement(doms: dict, k: int, g: int, h: tuple, mu: F) -> dict:
    """doms: role -> domain (x, y, s, d as Iv; ang as Ang or None if not admitted)."""
    need = [ROLE_B[k], ROLE_T[k], ROLE_Z] if g == 1 else \
        [ROLE_A[k], ROLE_B[k]] + ([ROLE_C[k]] if k in ROLE_C else [])
    fr = {}
    for r in need:
        dm = doms.get(r)
        if dm is None or dm.get("ang") is None:
            return {"ok": False, "margins": {}, "why": f"role {r} has no admitted domain"}
        if not dm["ang"].ordered():
            return {"ok": False, "margins": {}, "why": f"role {r}: angle interval out of order"}
        fr[r] = frame(dm, k, h)
    if g == 1:
        return stmt1(fr[ROLE_B[k]], fr[ROLE_T[k]], fr[ROLE_Z])
    C = fr[ROLE_C[k]] if k in ROLE_C else None
    return stmt2(fr[ROLE_A[k]], fr[ROLE_B[k]], C, 2 if k in ROLE_C else 1, mu)


# ---- from a grid and bin runs to a deviation interval -------------------------------

def cs_of(pq) -> tuple[F, F]:
    p, q = pq
    return (F(q * q - p * p, q * q + p * p), F(2 * p * q, q * q + p * p))


def below_quarter(pq) -> bool:
    """theta_j < pi/4, i.e. t_j < sqrt2 - 1, i.e. (p + q)^2 < 2 q^2 (never equal)."""
    p, q = pq
    return (p + q) ** 2 < 2 * q * q


def deviation(grid: list, runs: list, role: int):
    """The hull of the board deviations of the non-empty bins, or None if not admitted."""
    bins = [a for lo, hi in runs for a in range(lo, hi + 1)]
    if not bins:
        return None
    if role in TILTED:
        c0, s0 = cs_of(grid[bins[0]])
        c1, s1 = cs_of(grid[bins[-1] + 1])
        lo = (Iv.of(c0 + s0) * INV_SQRT2, Iv.of(s0 - c0) * INV_SQRT2)
        hi = (Iv.of(c1 + s1) * INV_SQRT2, Iv.of(s1 - c1) * INV_SQRT2)
        return Ang(lo, hi)
    low = [a for a in bins if below_quarter(grid[a + 1])]
    high = [a for a in bins if not below_quarter(grid[a])]
    if len(low) + len(high) != len(bins):
        return None                      # a bin contains pi/4
    if high:
        c, s = cs_of(grid[high[0]])
        lo = (Iv.of(s), Iv.of(-c))       # theta - pi/2
    else:
        c, s = cs_of(grid[low[0]])
        lo = (Iv.of(c), Iv.of(s))
    if low:
        c, s = cs_of(grid[low[-1] + 1])
        hi = (Iv.of(c), Iv.of(s))
    else:
        c, s = cs_of(grid[high[-1] + 1])
        hi = (Iv.of(s), Iv.of(-c))
    return Ang(lo, hi)


def read_grid(path: str) -> list:
    opener = gzip.open if path.endswith(".gz") else open
    grid = []
    with opener(path, "rt", encoding="ascii") as fh:
        lines = iter(fh)
        first = None
        for ln in lines:
            tok = ln.split()
            if tok and tok[0] == "GRID":
                first = int(tok[1])
                break
            if len(tok) == 2 and tok[0].lstrip("-").isdigit() and first is None and not grid:
                # a bare grid file
                grid.append((int(tok[0]), int(tok[1])))
                for ln2 in lines:
                    t2 = ln2.split()
                    if len(t2) == 2:
                        grid.append((int(t2[0]), int(t2[1])))
                return grid
        if first is None:
            raise ValueError("no GRID block")
        for _ in range(first):
            p, q = next(lines).split()
            grid.append((int(p), int(q)))
    return grid


def read_chk(path: str):
    """Yield (leaf index, {mark: (runs, q-values or None)})."""
    cur = None
    idx = None
    with open(path, encoding="ascii") as fh:
        for ln in fh:
            tok = ln.split()
            if not tok:
                continue
            if tok[0] == "HLEAF":
                if cur is not None:
                    yield idx, cur
                idx = int(tok[1])
                cur = {}
            elif tok[0] == "HT":
                mark = int(tok[2])
                assert tok[3] == "bins"
                rest = tok[4:]
                runs = []
                qs = None
                j = 0
                while j < len(rest) and rest[j] != "r":
                    a, b = rest[j].split("-")
                    runs.append((int(a), int(b)))
                    j += 1
                if j < len(rest):
                    qs = [F(t) for t in rest[j + 1:j + 9]]
                    assert len(qs) == 8
                cur[mark] = (runs, qs)
        if cur is not None:
            yield idx, cur


def domain_from(runs, qs, grid, role):
    if qs is None:
        return None
    return {"x": Iv(Iv.of(-qs[1]).lo, Iv.of(qs[0]).hi), "y": Iv(Iv.of(-qs[3]).lo, Iv.of(qs[2]).hi),
            "s": Iv(Iv.of(-qs[5]).lo, Iv.of(qs[4]).hi), "d": Iv(Iv.of(-qs[7]).lo, Iv.of(qs[6]).hi),
            "ang": deviation(grid, runs, role)}


def verify_chk(chk: str, grid: list, pattern: dict, k: int, g: int, mu: F) -> dict:
    h = tuple(int(v) for v in pattern["h"])
    role_mark = {int(r): int(m) for r, m in pattern["role_mark"].items()}
    assert sorted(role_mark) == sorted(ROLES) and len(set(role_mark.values())) == 15
    out = {"leaves": 0, "verified": 0, "failed": [], "min_margin": None}
    for idx, tiles in read_chk(chk):
        doms = {}
        for r, mk in role_mark.items():
            if mk in tiles:
                runs, qs = tiles[mk]
                doms[r] = domain_from(runs, qs, grid, r)
        res = statement(doms, k, g, h, mu)
        out["leaves"] += 1
        if res["ok"]:
            out["verified"] += 1
            mm = min(res["margins"].values())
            out["min_margin"] = mm if out["min_margin"] is None else min(out["min_margin"], mm)
        else:
            out["failed"].append({"leaf": idx, "why": res.get("why"), "margins": res["margins"]})
    return out


# ---- self-test: the catalogue position and the controls K8, K9 ---------------------

def catalogue() -> dict:
    """Role -> (x, y) as Iv at side U = (7 + 3 sqrt 2)/2, from LEMMA Section 1."""
    U = Iv.of(F(7, 2)) + SQRT2 * F(3, 2)
    zx = Iv.of(F(5, 4)) + SQRT2 * F(3, 4)
    zy = Iv.of(F(7, 4)) + SQRT2 * F(3, 4)
    r = INV_SQRT2
    c = {
        0: (Iv.of(HALF), Iv.of(HALF)), 3: (U - F(3, 2), Iv.of(HALF)),
        6: (Iv.of(HALF), U - HALF), 9: (U - F(3, 2), U - HALF),
        1: (Iv.of(HALF), Iv.of(F(3, 2))), 4: (U - F(3, 2), Iv.of(F(3, 2))),
        7: (Iv.of(HALF), U - F(3, 2)), 10: (U - F(3, 2), U - F(3, 2)),
        22: (U - HALF, Iv.of(F(3, 2))), 24: (U - HALF, U - F(3, 2)),
        15: (zx, zy), 12: (zx - r, zy - r), 18: (zx + r, zy + r),
        14: (zx - r, zy + r), 16: (zx + r, zy - r),
    }
    return c


def cat_doms(widen: F = F(0), swap: tuple | None = None) -> dict:
    c = catalogue()
    doms = {}
    for role, (x, y) in c.items():
        wx = Iv(x.lo - Iv.of(widen).hi, x.hi + Iv.of(widen).hi)
        wy = Iv(y.lo - Iv.of(widen).hi, y.hi + Iv.of(widen).hi)
        doms[role] = {"x": wx, "y": wy, "s": wx + wy, "d": wy - wx, "ang": ZERO_ANG}
    if swap:
        doms[swap[0]], doms[swap[1]] = doms[swap[1]], doms[swap[0]]
    return doms


def selftest() -> int:
    mu = F(1, 10000)
    h = (0, 0, 0)
    res = {}
    doms = cat_doms()
    res["K8_catalogue_all_eight"] = all(statement(doms, k, g, h, mu)["ok"]
                                         for k in range(4) for g in (1, 2))
    res["K8_margins"] = {f"{k},{g}": min(statement(doms, k, g, h, mu)["margins"].values())
                         for k in range(4) for g in (1, 2)}
    wide = cat_doms(F(1, 10))
    res["K9_widened_tenth_statements_verified"] = sum(
        statement(wide, k, g, h, mu)["ok"] for k in range(4) for g in (1, 2))
    small = cat_doms(F(1, 100))
    res["info_widened_hundredth_statements_verified"] = sum(
        statement(small, k, g, h, mu)["ok"] for k in range(4) for g in (1, 2))
    sw = cat_doms(swap=(0, 1))
    res["K9_roles_exchanged_sw_group2"] = statement(sw, 0, 2, h, mu)["ok"]
    sw2 = cat_doms(swap=(12, 16))
    res["K9_arms_exchanged_sw_group1"] = statement(sw2, 0, 1, h, mu)["ok"]
    # a corner evaluated with the frame of another corner: roles of SW, signs of SE
    fr = {r: frame(doms[r], 1, h) for r in (0, 1, 12, 15)}
    res["K9_wrong_frame_group1"] = stmt1(fr[1], fr[12], fr[15])["ok"]
    res["K9_wrong_frame_group2"] = stmt2(fr[0], fr[1], None, 1, mu)["ok"]
    # the pattern symmetries: the catalogue mirrored in x, y and the diagonal, with the
    # matching h, must verify again
    U = Iv.of(F(7, 2)) + SQRT2 * F(3, 2)
    sym_ok = True
    for hh in ((0, 1, 0), (0, 0, 1), (0, 1, 1), (1, 0, 0), (1, 1, 0), (1, 0, 1), (1, 1, 1)):
        d2 = {}
        for role, dm in doms.items():
            # h maps a board square to the catalogue; build the board square as the
            # preimage: undo fy, fx, then the swap (each step is an involution)
            x, y = dm["x"], dm["y"]
            if hh[2]:
                y = U - y
            if hh[1]:
                x = U - x
            if hh[0]:
                x, y = y, x
            d2[role] = {"x": x, "y": y, "s": x + y, "d": y - x, "ang": ZERO_ANG}
        # the frames of LEAF_SPEC use the board side only through an additive constant
        sym_ok = sym_ok and all(statement(d2, k, g, hh, mu)["ok"] for k in range(4) for g in (1, 2))
    res["all_eight_symmetries_verify"] = sym_ok
    good = (res["K8_catalogue_all_eight"] and res["K9_widened_tenth_statements_verified"] < 8
            and not res["K9_roles_exchanged_sw_group2"] and not res["K9_arms_exchanged_sw_group1"]
            and not (res["K9_wrong_frame_group1"] and res["K9_wrong_frame_group2"]) and sym_ok)
    res["verdict"] = "SELFTEST_PASS" if good else "SELFTEST_FAIL"
    sys.stdout.write(json.dumps(res, sort_keys=True) + "\n")
    return 0 if good else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--chk")
    ap.add_argument("--grid")
    ap.add_argument("--pattern")
    ap.add_argument("--sel")
    ap.add_argument("--mu", default="1/10000")
    ap.add_argument("--json")
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    grid = read_grid(args.grid)
    with open(args.pattern, encoding="utf-8") as fh:
        pattern = json.load(fh)
    k, g = (int(t) for t in args.sel.split(","))
    out = verify_chk(args.chk, grid, pattern, k, g, F(args.mu))
    out["chk"] = args.chk
    out["sel"] = [k, g]
    out["verdict"] = "ALL_LEAVES_VERIFIED" if out["leaves"] and out["verified"] == out["leaves"] \
        else "LEAVES_NOT_VERIFIED"
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(out, fh, sort_keys=True)
            fh.write("\n")
    sys.stdout.write(f"{out['verdict']} leaves={out['leaves']} verified={out['verified']} "
                     f"min_margin={out['min_margin']}\n")
    return 0 if out["verdict"] == "ALL_LEAVES_VERIFIED" else 1


if __name__ == "__main__":
    sys.exit(main())
