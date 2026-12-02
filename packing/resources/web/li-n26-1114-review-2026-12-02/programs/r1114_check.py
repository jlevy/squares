"""C4: a clean-room checker for the exclusion certificates of issue 1114.

Written by review lane r1114 from the source's docs/SPEC.md (Sections 1 to 4, 9, 11) and
docs/LEAF_SPEC.md (Section 5) only, before any program of the source was opened. It
imports nothing but the standard library and uses exact integer arithmetic throughout.

Usage:
  python -I r1114_check.py CERT [--boards boards.json --board KEY] [--unowned a,b,c,d]
                                [--ext] [--leaves OUT.chk] [--json OUT.json]

CERT may be gzip-compressed (.gz). The last line printed is
  ACCEPT {...json...}   or   REJECT {...json...}

What ACCEPT means (SPEC Section 1): no family of unit squares {S_m : m in TILES} in the
board [0, L]^2 satisfies (W), (C), (N) for all marks, (A) for the marks of USED and (D)
among the tiles. With --boards/--board the header's L, RHO and MARKS must equal the
board's; with --unowned the TILES and ASSIGNED lists must both be the complement of the
unowned set and USED must be disjoint from it. A failed comparison is a REJECT.

Supported steps: cuts `C i a A B C r x y` with reasons 0, 1, 2, 4; splits `S i kind v`
with kinds 0, 1, 2; leaves `E i`. Forced points (`G`), reason 3 and leaf `M` are refused
as unsupported (the source says production does not use them). With --ext the header
lines RHALF and RBINS and the containment leaf `H` of LEAF_SPEC Section 5 are accepted;
a leaf `H` is NOT verified here: its domain is written to --leaves in the layout of
LEAF_SPEC Section 6 and the result says how many such leaves the tree has. A certificate
with H leaves therefore proves nothing until each leaf domain is verified separately.

Representation. A point is (X, Y, W) with integers and W > 0, reduced, meaning
(X/W, Y/W). A polygon is a tuple of points in counter-clockwise order (possibly one or
two points, or empty). Polygons are immutable; the support values cached on a polygon are
functions of its vertices alone, so no cache can outlive the geometry it describes.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import re
import sys
import time
from fractions import Fraction as F
from math import gcd

NUM = re.compile(r"^-?\d+$")
RAT = re.compile(r"^-?\d+(/\d+)?$")


class Reject(Exception):
    pass


def need(cond: bool, why: str) -> None:
    if not cond:
        raise Reject(why)


def to_int(s: str) -> int:
    need(bool(NUM.match(s)), f"not an integer: {s!r}")
    return int(s)


def to_rat(s: str) -> F:
    need(bool(RAT.match(s)), f"not a rational: {s!r}")
    if "/" in s:
        p, q = s.split("/")
        need(int(q) > 0, f"zero denominator: {s!r}")
        return F(int(p), int(q))
    return F(int(s))


def pt(x: F, y: F) -> tuple[int, int, int]:
    """The reduced homogeneous point of the rational pair (x, y)."""
    w = x.denominator * y.denominator // gcd(x.denominator, y.denominator)
    return (int(x * w), int(y * w), w)


def rot(v: tuple, e: int) -> tuple:
    """J^e v with J(x, y) = (-y, x)."""
    x, y = v
    for _ in range(e % 4):
        x, y = -y, x
    return (x, y)


class Poly:
    __slots__ = ("v", "sup")

    def __init__(self, v: tuple) -> None:
        self.v = v
        self.sup: dict[int, tuple] = {}


EMPTY = Poly(())


def dedupe(out: list) -> tuple:
    res: list = []
    for p in out:
        if not res or res[-1] != p:
            res.append(p)
    while len(res) > 1 and res[0] == res[-1]:
        res.pop()
    return tuple(res)


def clip(v: tuple, s: list) -> tuple:
    """The part of the polygon v where s <= 0; s[k] has the sign of the form at v[k]."""
    n = len(v)
    if n == 0:
        return ()
    if n == 1:
        return v if s[0] <= 0 else ()
    out = []
    for k in range(n):
        p = v[k]
        sp = s[k]
        k2 = k + 1 if k + 1 < n else 0
        sq = s[k2]
        if sp <= 0:
            out.append(p)
        if (sp < 0 < sq) or (sq < 0 < sp):
            q = v[k2]
            w = sq * p[2] - sp * q[2]
            x = sq * p[0] - sp * q[0]
            y = sq * p[1] - sp * q[1]
            if w < 0:
                w, x, y = -w, -x, -y
            g = gcd(gcd(abs(x), abs(y)), w)
            out.append((x // g, y // g, w // g))
    return dedupe(out)


def max_dot(v: tuple, n: tuple) -> tuple[int, int]:
    """max over the points of v of n.p, as (numerator, denominator > 0)."""
    nx, ny = n
    bn, bd = None, 1
    for X, Y, W in v:
        a = nx * X + ny * Y
        if bn is None or a * bd > bn * W:
            bn, bd = a, W
    return (bn, bd)


def min_dot(v: tuple, n: tuple) -> tuple[int, int]:
    nx, ny = n
    bn, bd = None, 1
    for X, Y, W in v:
        a = nx * X + ny * Y
        if bn is None or a * bd < bn * W:
            bn, bd = a, W
    return (bn, bd)


class Cert:
    def __init__(self, text: str, ext: bool) -> None:
        self.ext = ext
        lines = text.split("\n")
        while lines and lines[-1].strip() == "":
            lines.pop()
        self.lines = [ln.rstrip("\r") for ln in lines]
        self.pos = 0
        self.parse_header()
        self.setup_grid()

    # ---- header -----------------------------------------------------------------
    def take(self) -> list[str]:
        need(self.pos < len(self.lines), "unexpected end of file")
        tok = self.lines[self.pos].split()
        self.pos += 1
        need(len(tok) > 0, f"empty line {self.pos}")
        return tok

    def parse_header(self) -> None:
        tok = self.take()
        need(tok[0] == "L" and len(tok) == 2, "expected L")
        self.L = to_rat(tok[1])
        need(self.L > 0, "L must be positive")
        tok = self.take()
        need(tok[0] == "RHO" and len(tok) == 2, "expected RHO")
        self.rho = to_rat(tok[1])
        need(0 < self.rho < F(1, 2), "RHO must lie strictly between 0 and 1/2")
        tok = self.take()
        need(tok[0] == "MARKS" and len(tok) == 2, "expected MARKS")
        k = to_int(tok[1])
        need(k >= 1, "no marks")
        self.marks: list[tuple[F, F]] = []
        for _ in range(k):
            tok = self.take()
            need(len(tok) == 2, "bad mark line")
            self.marks.append((to_rat(tok[0]), to_rat(tok[1])))
        need(len(set(self.marks)) == k, "marks are not pairwise distinct")
        tok = self.take()
        need(tok[0] == "GRID" and len(tok) == 2, "expected GRID")
        g = to_int(tok[1])
        need(g >= 2, "grid needs two breakpoints")
        self.grid: list[tuple[int, int]] = []
        for _ in range(g):
            tok = self.take()
            need(len(tok) == 2, "bad grid line")
            self.grid.append((to_int(tok[0]), to_int(tok[1])))
        tok = self.take()
        need(tok[0] == "TILES" and len(tok) >= 2, "expected TILES")
        r = to_int(tok[1])
        need(r >= 1 and len(tok) == 2 + r, "bad TILES line")
        self.tiles = [to_int(t) for t in tok[2:]]
        need(all(0 <= t < k for t in self.tiles), "tile mark out of range")
        need(len(set(self.tiles)) == r, "tiles are not pairwise distinct")
        tok = self.take()
        need(tok[0] == "ASSIGNED" and len(tok) >= 2, "expected ASSIGNED")
        s = to_int(tok[1])
        need(len(tok) == 2 + s, "bad ASSIGNED line")
        assigned = [to_int(t) for t in tok[2:]]
        need(all(0 <= t < k for t in assigned), "assigned mark out of range")
        need(len(set(assigned)) == s, "assigned marks repeat")
        self.assigned_list = assigned
        self.assigned = set(assigned)
        need(set(self.tiles) <= self.assigned, "ASSIGNED does not contain the tiles")
        self.rhalf: list[tuple[int, int, int, int]] = []
        self.rbins: list[tuple[int, int, int]] = []
        while True:
            tok = self.take()
            if tok[0] == "PROOF":
                need(len(tok) == 1, "bad PROOF line")
                break
            need(self.ext, f"header line {tok[0]!r} needs --ext")
            if tok[0] == "RHALF":
                need(len(tok) == 5, "bad RHALF line")
                i, a, b, c = (to_int(t) for t in tok[1:])
                need(0 <= i < r, "RHALF tile out of range")
                need((a, b) != (0, 0), "RHALF with A = B = 0")
                self.rhalf.append((i, a, b, c))
            elif tok[0] == "RBINS":
                need(len(tok) == 4, "bad RBINS line")
                i, lo, hi = (to_int(t) for t in tok[1:])
                need(0 <= i < r, "RBINS tile out of range")
                need(0 <= lo <= hi < len(self.grid) - 1, "RBINS range out of order or range")
                self.rbins.append((i, lo, hi))
            else:
                raise Reject(f"unknown header line {tok[0]!r}")
        self.proof_start = self.pos

    # ---- angle grid, wall boxes, inner shapes ---------------------------------
    def setup_grid(self) -> None:
        grid = self.grid
        K = len(grid) - 1
        self.K = K
        for p, q in grid:
            need(q > 0 and p >= 0, "grid breakpoint must be p/q with q > 0, p >= 0")
        need(grid[0][0] == 0, "t_0 must be 0")
        need(grid[K][0] == grid[K][1], "t_K must be 1")
        for j in range(K):
            need(grid[j][0] * grid[j + 1][1] < grid[j + 1][0] * grid[j][1],
                 "breakpoints must increase strictly")
        self.U = [(q * q - p * p, 2 * p * q) for p, q in grid]
        self.R = [q * q + p * p for p, q in grid]
        L = self.L
        self.box: list[Poly] = []
        self.normals: list[tuple] = []     # per bin: 12 primitive integer normals
        self.hs: list[tuple] = []          # per bin: 12 facet offsets (num, den)
        self.verts: list[tuple] = []       # per bin: 12 vertices as points
        half = F(1, 2)
        quarter = F(1, 4)
        for a in range(K):
            Ua, Ra, Ub, Rb = self.U[a], self.R[a], self.U[a + 1], self.R[a + 1]
            cross = Ua[0] * Ub[1] - Ua[1] * Ub[0]
            dot = Ua[0] * Ub[0] + Ua[1] * Ub[1]
            need(cross > 0, "bin of non-positive width")
            need(dot > 0, "bin not narrower than a quarter turn")
            ha = min(F(Ua[0] + Ua[1], 2 * Ra), F(Ub[0] + Ub[1], 2 * Rb))
            lo, hi = ha, L - ha
            if hi < lo:
                self.box.append(EMPTY)
            else:
                self.box.append(Poly(dedupe([pt(lo, lo), pt(hi, lo), pt(hi, hi), pt(lo, hi)])))
            ua = (F(Ua[0], Ra), F(Ua[1], Ra))
            ub = (F(Ub[0], Rb), F(Ub[1], Rb))
            s = F(cross, Ra * Rb)
            c = F(dot, Ra * Rb)
            lam = (1 - s) / (2 * c)
            A = (ua[0] / 2, ua[1] / 2)
            B = (ub[0] / 2, ub[1] / 2)
            jub = rot(ub, 1)
            Kv = (ub[0] / 2 + lam * jub[0], ub[1] / 2 + lam * jub[1])
            vs = []
            for e in range(4):
                vs += [rot(A, e), rot(B, e), rot(Kv, e)]
            # (i) every vertex lies in the unit square at every angle of the bin
            for p in vs:
                for e in range(4):
                    ea, eb = rot(ua, e), rot(ub, e)
                    in_cone = (ea[0] * p[1] - ea[1] * p[0] >= 0) and (p[0] * eb[1] - p[1] * eb[0] >= 0)
                    if in_cone:
                        need(p[0] * p[0] + p[1] * p[1] <= quarter, f"inner shape of bin {a}: vertex too far")
                    else:
                        need(ea[0] * p[0] + ea[1] * p[1] <= half and eb[0] * p[0] + eb[1] * p[1] <= half,
                             f"inner shape of bin {a}: vertex outside an end square")
            # central symmetry
            vset = set(vs)
            need(all((-p[0], -p[1]) in vset for p in vs), f"inner shape of bin {a} is not symmetric")
            # (ii) convex, counter-clockwise; facets
            normals = []
            hs = []
            for k in range(12):
                p, q = vs[k], vs[(k + 1) % 12]
                nu = (q[1] - p[1], p[0] - q[0])
                need(nu != (0, 0), f"inner shape of bin {a}: repeated vertex")
                h = nu[0] * p[0] + nu[1] * p[1]
                for w in vs:
                    need(nu[0] * w[0] + nu[1] * w[1] <= h, f"inner shape of bin {a} is not convex")
                need(h > 0, f"inner shape of bin {a}: origin not interior")
                m = nu[0].denominator * nu[1].denominator // gcd(nu[0].denominator, nu[1].denominator)
                nx, ny = int(nu[0] * m), int(nu[1] * m)
                g = gcd(abs(nx), abs(ny))
                nx, ny = nx // g, ny // g
                hh = F(nx) * p[0] + F(ny) * p[1]
                normals.append((nx, ny))
                hs.append((hh.numerator, hh.denominator))
            self.normals.append(tuple(normals))
            self.hs.append(tuple(hs))
            self.verts.append(tuple(pt(p[0], p[1]) for p in vs))
        self.thr_cache: dict[tuple[int, int], tuple] = {}
        self.markpt = [pt(x, y) for x, y in self.marks]

    def thr(self, a: int, b: int) -> tuple:
        """For each facet normal nu of I_a: support of I_a in nu plus support of I_b in nu."""
        key = (a, b)
        t = self.thr_cache.get(key)
        if t is None:
            vb = self.verts[b]
            out = []
            for k in range(12):
                sn, sd = max_dot(vb, self.normals[a][k])
                hn, hd = self.hs[a][k]
                out.append((hn * sd + sn * hd, hd * sd))
            t = tuple(out)
            self.thr_cache[key] = t
        return t

    def poly_sup(self, P: Poly, b: int) -> tuple:
        t = P.sup.get(b)
        if t is None:
            t = tuple(max_dot(P.v, n) for n in self.normals[b])
            P.sup[b] = t
        return t

    # ---- the proof ----------------------------------------------------------------
    def initial_state(self) -> list[list[Poly]]:
        r = len(self.tiles)
        K = self.K
        state = []
        keep: dict[int, set[int]] = {}
        for i, lo, hi in self.rbins:
            keep.setdefault(i, set()).update(range(lo, hi + 1))
        for i in range(r):
            row = list(self.box)
            if i in keep:
                row = [row[a] if a in keep[i] else EMPTY for a in range(K)]
            for j, A, B, C in self.rhalf:
                if j == i:
                    new = []
                    for P in row:
                        if not P.v:
                            new.append(EMPTY)
                            continue
                        s = [1024 * (A * X + B * Y) - C * W for X, Y, W in P.v]
                        v = clip(P.v, s)
                        new.append(Poly(v) if v else EMPTY)
                    row = new
            state.append(row)
        return state

    def run(self, leaf_out=None) -> dict:
        r = len(self.tiles)
        K = self.K
        rho_n, rho_d = self.rho.numerator, self.rho.denominator
        used = set(self.tiles)
        counts = {"cut0": 0, "cut1": 0, "cut2": 0, "cut4": 0, "cut_empty": 0, "splits": 0,
                  "leaves": 0, "hleaves": 0, "steps": 0}
        state = self.initial_state()
        owned: set[int] = set(range(r))
        stack: list[list[list[Poly]]] = []
        lines = self.lines
        pos = self.proof_start
        nlines = len(lines)
        done = False
        normals, hs, U, R, markpt, tiles = self.normals, self.hs, self.U, self.R, self.markpt, self.tiles
        while not done:
            need(pos < nlines, "the proof ends before the tree is closed")
            tok = lines[pos].split()
            pos += 1
            need(len(tok) > 0, f"empty proof line {pos}")
            counts["steps"] += 1
            step = counts["steps"]
            op = tok[0]
            if op == "C":
                need(len(tok) == 9, f"step {step}: a cut has eight integers")
                i, a, A, B, C, rr, x, y = (to_int(t) for t in tok[1:])
                need(0 <= i < r and 0 <= a < K, f"step {step}: tile or bin out of range")
                need(rr in (0, 1, 2, 4), f"step {step}: reason {rr} is not supported")
                mi = tiles[i]
                if rr == 0:
                    need(0 <= x <= 3, f"step {step}: reason 0 needs e in 0..3")
                elif rr == 1:
                    need(0 <= x < len(markpt) and x != mi, f"step {step}: reason 1 needs another mark")
                    need(0 <= y <= 3, f"step {step}: reason 1 needs e in 0..3")
                elif rr == 2:
                    need(x in self.assigned and x != mi, f"step {step}: reason 2 needs another assigned mark")
                    used.add(x)
                else:
                    need(0 <= x < r and x != i, f"step {step}: reason 4 needs another tile")
                P = state[i][a]
                v = P.v
                if A == 0 and B == 0:
                    need(C < 0, f"step {step}: A = B = 0 needs C < 0")
                s = [1024 * (A * X + B * Y) - C * W for X, Y, W in v]
                Xv = clip(v, [-t for t in s])
                if not Xv:
                    counts["cut_empty"] += 1
                    continue
                if rr == 0:
                    MX, MY, MW = markpt[mi]
                    for kk in (a, a + 1):
                        Ex, Ey = rot(U[kk], x)
                        rhs = rho_n * R[kk] * MW
                        for X, Y, W in Xv:
                            lhs = rho_d * (Ex * (MX * W - X * MW) + Ey * (MY * W - Y * MW))
                            need(lhs > rhs * W, f"step {step}: reason 0 fails")
                    counts["cut0"] += 1
                elif rr == 1:
                    MX, MY, MW = markpt[mi]
                    NX, NY, NW = markpt[x]
                    for kk in (a, a + 1):
                        Ex, Ey = rot(U[kk], y)
                        gs = [rot((Ex, Ey), e) for e in range(4)]
                        for X, Y, W in Xv:
                            lhs = (Ex * (MX * W - X * MW) + Ey * (MY * W - Y * MW)) * NW
                            dx, dy = NX * W - X * NW, NY * W - Y * NW
                            for gx, gy in gs:
                                need(lhs > (gx * dx + gy * dy) * MW, f"step {step}: reason 1 fails")
                    counts["cut1"] += 1
                elif rr == 2:
                    NX, NY, NW = markpt[x]
                    na, ha = normals[a], hs[a]
                    for X, Y, W in Xv:
                        dx, dy = NX * W - X * NW, NY * W - Y * NW
                        nww = NW * W
                        for kk in range(12):
                            hn, hd = ha[kk]
                            need(hd * (na[kk][0] * dx + na[kk][1] * dy) < hn * nww,
                                 f"step {step}: reason 2 fails")
                    counts["cut2"] += 1
                else:
                    na = normals[a]
                    minw_a = [min_dot(Xv, n) for n in na]
                    row = state[x]
                    for b in range(K):
                        Pb = row[b]
                        if not Pb.v:
                            continue
                        sup_a = self.poly_sup(Pb, a)
                        tab = self.thr(a, b)
                        for kk in range(12):
                            pn, pd = sup_a[kk]
                            wn, wd = minw_a[kk]
                            tn, td = tab[kk]
                            need((pn * wd - wn * pd) * td < tn * pd * wd, f"step {step}: reason 4 fails")
                        nb = normals[b]
                        sup_b = self.poly_sup(Pb, b)
                        tba = self.thr(b, a)
                        for kk in range(12):
                            pn, pd = sup_b[kk]
                            wn, wd = min_dot(Xv, nb[kk])
                            tn, td = tba[kk]
                            need((pn * wd - wn * pd) * td < tn * pd * wd, f"step {step}: reason 4 fails")
                    counts["cut4"] += 1
                nv = clip(v, s)
                if i not in owned:
                    state[i] = list(state[i])
                    owned.add(i)
                state[i][a] = Poly(nv) if nv else EMPTY
            elif op == "S":
                need(len(tok) == 4, f"step {step}: a split has three integers")
                i, kind, val = (to_int(t) for t in tok[1:])
                need(0 <= i < r, f"step {step}: tile out of range")
                need(kind in (0, 1, 2), f"step {step}: unknown split kind")
                row = state[i]
                if kind == 2:
                    first = [row[a] if a < val else EMPTY for a in range(K)]
                    second = [row[a] if a >= val else EMPTY for a in range(K)]
                else:
                    first, second = [], []
                    for P in row:
                        if not P.v:
                            first.append(EMPTY)
                            second.append(EMPTY)
                            continue
                        if kind == 0:
                            s = [1024 * X - val * W for X, Y, W in P.v]
                        else:
                            s = [1024 * Y - val * W for X, Y, W in P.v]
                        v1 = clip(P.v, s)
                        v2 = clip(P.v, [-t for t in s])
                        first.append(P if v1 == P.v else (Poly(v1) if v1 else EMPTY))
                        second.append(P if v2 == P.v else (Poly(v2) if v2 else EMPTY))
                other = list(state)
                other[i] = second
                stack.append(other)
                state = list(state)
                state[i] = first
                owned = {i}
                counts["splits"] += 1
            elif op == "E" or op == "H":
                if op == "E":
                    need(len(tok) == 2, f"step {step}: leaf E has one integer")
                    i = to_int(tok[1])
                    need(0 <= i < r, f"step {step}: tile out of range")
                    need(all(not P.v for P in state[i]), f"step {step}: leaf E on a tile that still has poses")
                    counts["leaves"] += 1
                else:
                    need(self.ext, f"step {step}: leaf H needs --ext")
                    need(len(tok) == 1, f"step {step}: bad leaf H")
                    if leaf_out is not None:
                        self.write_leaf(leaf_out, counts["hleaves"], state)
                    counts["hleaves"] += 1
                if stack:
                    state = stack.pop()
                    owned = set()
                else:
                    done = True
            elif op in ("G", "M"):
                raise Reject(f"step {step}: step type {op} is not supported by this checker")
            else:
                raise Reject(f"step {step}: unknown step {op!r}")
        need(pos == nlines, "lines remain after the tree is closed")
        counts["used"] = sorted(used)
        return counts

    def write_leaf(self, out, n: int, state: list[list[Poly]]) -> None:
        out.write(f"HLEAF {n}\n")
        dirs = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (-1, 1), (1, -1))
        for i, row in enumerate(state):
            runs = []
            a = 0
            K = self.K
            pts: list = []
            while a < K:
                if row[a].v:
                    b = a
                    while b + 1 < K and row[b + 1].v:
                        b += 1
                    runs.append(f"{a}-{b}")
                    for c in range(a, b + 1):
                        pts.extend(row[c].v)
                    a = b + 1
                else:
                    a += 1
            line = f"HT {i} {self.tiles[i]} bins " + " ".join(runs)
            if pts:
                vals = []
                for d in dirs:
                    n_, d_ = max_dot(tuple(pts), d)
                    q = F(n_, d_)
                    vals.append(f"{q.numerator}/{q.denominator}")
                line += " r " + " ".join(vals)
            out.write(line + "\n")


def load_board(path: str, key: str) -> dict:
    with open(path, encoding="utf-8") as fh:
        raw = json.load(fh)
    b = raw[key]
    return {"L": to_rat(b["side"]), "rho": to_rat(b["rho"]),
            "marks": [(to_rat(x), to_rat(y)) for x, y in b["marks"]]}


def check_file(path: str, boards: str | None, board: str | None, unowned: str | None,
               ext: bool, leaves: str | None) -> tuple[str, dict]:
    t0 = time.process_time()
    with open(path, "rb") as fh:
        raw = fh.read()
    if path.endswith(".gz"):
        raw = gzip.decompress(raw)
    info: dict = {"file": path, "bytes": len(raw),
                  "sha256": hashlib.sha256(raw).hexdigest(),
                  "sha256_lf": hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()}
    leaf_fh = open(leaves, "w", encoding="ascii") if leaves else None
    try:
        text = raw.decode("ascii")
        cert = Cert(text, ext)
        info.update({"L": str(cert.L), "rho": str(cert.rho), "marks": len(cert.marks), "bins": cert.K,
                     "tiles": cert.tiles, "rhalf": len(cert.rhalf), "rbins": len(cert.rbins)})
        if boards is not None:
            b = load_board(boards, board or "")
            need(cert.L == b["L"], "header L differs from the board")
            need(cert.rho == b["rho"], "header RHO differs from the board")
            need(cert.marks == b["marks"], "header MARKS differ from the board")
            info["board"] = board
        uset = None
        if unowned is not None:
            uset = sorted(to_int(t) for t in unowned.split(","))
            comp = [m for m in range(len(cert.marks)) if m not in uset]
            need(sorted(cert.tiles) == comp, "TILES is not the complement of the unowned set")
            need(sorted(cert.assigned_list) == comp, "ASSIGNED is not the complement of the unowned set")
            info["tiles_increasing"] = cert.tiles == comp
            info["unowned"] = uset
        counts = cert.run(leaf_fh)
        info.update(counts)
        if uset is not None:
            need(not (set(counts["used"]) & set(uset)), "USED meets the unowned set")
        verdict = "ACCEPT"
    except Reject as e:
        info["why"] = str(e)
        verdict = "REJECT"
    except (UnicodeDecodeError, ValueError, KeyError, IndexError, OSError) as e:
        info["why"] = f"malformed input: {type(e).__name__}: {e}"
        verdict = "REJECT"
    finally:
        if leaf_fh:
            leaf_fh.close()
    info["cpu_s"] = round(time.process_time() - t0, 3)
    return verdict, info


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cert")
    ap.add_argument("--boards")
    ap.add_argument("--board")
    ap.add_argument("--unowned")
    ap.add_argument("--ext", action="store_true")
    ap.add_argument("--leaves")
    ap.add_argument("--json")
    args = ap.parse_args()
    verdict, info = check_file(args.cert, args.boards, args.board, args.unowned, args.ext, args.leaves)
    info["verdict"] = verdict
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(info, fh, sort_keys=True)
            fh.write("\n")
    sys.stdout.write(f"{verdict} {json.dumps(info, sort_keys=True)}\n")
    return 0 if verdict == "ACCEPT" else 1


if __name__ == "__main__":
    sys.exit(main())
