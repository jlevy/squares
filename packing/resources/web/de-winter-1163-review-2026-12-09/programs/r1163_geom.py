"""Clean-room checks M4 and the equality part of M6 for issue 1163 (lane r1163).

Reads the source's contact model (system.json) as data: variables (side, slides, half-angle
tangents) with stored decimal values, and one pose per tile.  A pose ["c", k, sign, U, V]
puts the tile's centre at (S/2, S/2) + u e + v e_perp, where e = (cos t, sin t) has
tan(t/2) = sign * t_k (k = 0: upright), and a row [r, h, m, j] means (r S + m)/2 + h p_j.
A pose ["free", x, y, tau] is a rational centre and half-angle tangent.

Every stored value of an unknown is widened to an interval of radius 1e-110; every wall and
every unordered pair is then decided by interval arithmetic on the four separating axes.
Items whose margin straddles zero are matched symbolically: the cleared gap polynomial must
vanish identically, or be a unit multiple of one polynomial of system.json, or lie in the
Q-linear span of the system polynomials multiplied by products of at most two factors
(1 + t_k^2); each case makes the gap vanish wherever the system polynomials vanish.

Usage:
  r1163_geom.py --system system.json --out OUT.json [--contacts contact-set.json ...]
                [--control shrink|copy|perturb] [--flip-record IDX] [--replace-record IDX,I,J]
"""

from __future__ import annotations

import argparse
import json
import time
from fractions import Fraction
from itertools import combinations
from pathlib import Path

import mpmath
from sympy import QQ
from sympy.polys.rings import ring

iv = mpmath.iv
iv.prec = 700
RADIUS = Fraction(1, 10**110)
TOUCH = iv.mpf(10) ** -100


def ivq(q: Fraction):
    return iv.mpf(q.numerator) / iv.mpf(q.denominator)


class Model:
    def __init__(self, path: str, control: str | None = None) -> None:
        s = json.loads(Path(path).read_text())
        self.raw = s
        self.n = s["n"]
        self.names = s["names"]
        self.unknown = set(s["unknowns"])
        self.poses = [list(p) for p in s["poses"]]
        vals = [Fraction(v) for v in s["values"]]
        if control == "shrink":
            vals[0] -= Fraction(1, 10**30)
        if control == "perturb":
            vals[self.names.index("t1")] += Fraction(1, 10**50)
        if control == "copy":
            self.poses[1] = list(self.poses[0])
        self.vals = vals
        self.box = [
            ivq(v) + iv.mpf([-1, 1]) * ivq(RADIUS) if i in self.unknown else ivq(v)
            for i, v in enumerate(vals)
        ]
        self.ring, *gens = ring(self.names, QQ)
        self.gens = list(gens)
        self.tindex = {k: self.names.index(f"t{k}") for k in range(1, 9) if f"t{k}" in self.names}
        self.free_centred = False
        self.syspolys = [self.to_ring(p) for p in s["polynomials"]]

    def to_ring(self, terms: list) -> object:
        r = self.ring.zero
        for mono, coef in terms:
            t = self.ring(QQ(Fraction(coef).numerator, Fraction(coef).denominator))
            for var, exp in mono:
                t = t * self.gens[var] ** exp
            r = r + t
        return r

    # numeric (interval) and symbolic (ring) descriptions of one tile
    def tile(self, i: int, sym: bool):
        p = self.poses[i]
        one = self.ring.one if sym else iv.mpf(1)
        s_ = self.gens[0] if sym else self.box[0]
        if p[0] == "free":
            tau = Fraction(p[3])
            den = 1 + tau * tau
            c, s = (1 - tau * tau) / den, 2 * tau / den
            xq, yq = Fraction(p[1]), Fraction(p[2])
            # express the centre in the tile's own frame, relative to the container centre
            if sym:
                conv = lambda q: self.ring(QQ(q.numerator, q.denominator))  # noqa: E731
                half = s_ * conv(Fraction(1, 2))
                dx = (conv(xq) - half) if not self.free_centred else conv(xq)
                dy = (conv(yq) - half) if not self.free_centred else conv(yq)
                u = dx * conv(c) + dy * conv(s)
                v = -dx * conv(s) + dy * conv(c)
                return {"u": u, "v": v, "cn": conv(1 - tau * tau), "sn": conv(2 * tau), "den": conv(den), "cls": 0}
            dx = (ivq(xq) - s_ / 2) if not self.free_centred else ivq(xq)
            dy = (ivq(yq) - s_ / 2) if not self.free_centred else ivq(yq)
            ci, si = ivq(c), ivq(s)
            return {"u": dx * ci + dy * si, "v": -dx * si + dy * ci, "c": ci, "s": si}
        _, k, sign, urow, vrow = p

        def coord(row):
            r, h, m, j = row
            if sym:
                val = (s_ * r + m) * self.ring(QQ(1, 2))
                return val + h * self.gens[j] if j >= 0 and h else val + self.ring.zero
            val = (s_ * r + m) / 2
            return val + h * self.box[j] if j >= 0 and h else val

        if k == 0:
            tau = self.ring.zero if sym else iv.mpf(0)
        else:
            tau = (self.gens[self.tindex[k]] if sym else self.box[self.tindex[k]]) * sign
        if sym:
            return {"u": coord(urow), "v": coord(vrow), "cn": one - tau * tau, "sn": 2 * tau, "den": one + tau * tau, "cls": k}
        den = 1 + tau * tau
        return {"u": coord(urow), "v": coord(vrow), "c": (1 - tau * tau) / den, "s": 2 * tau / den}

    def numeric(self) -> list[dict]:
        out = []
        for i in range(self.n):
            t = self.tile(i, False)
            half = self.box[0] / 2
            t["x"] = half + t["u"] * t["c"] - t["v"] * t["s"]
            t["y"] = half + t["u"] * t["s"] + t["v"] * t["c"]
            out.append(t)
        return out


def sgn(x) -> int:
    if x > 0:
        return 1
    if x < 0:
        return -1
    return 0


def pair_axes(a: dict, b: dict):
    """The four signed projections n.(Ci - Cj) and the common half-width sum."""
    dot = a["c"] * b["c"] + a["s"] * b["s"]
    det = a["c"] * b["s"] - a["s"] * b["c"]
    proj = [
        a["u"] - (b["u"] * dot - b["v"] * det),
        a["v"] - (b["u"] * det + b["v"] * dot),
        a["u"] * dot + a["v"] * det - b["u"],
        -a["u"] * det + a["v"] * dot - b["v"],
    ]
    return proj, dot, det


def pair_gap_poly(m: Model, i: int, j: int, k: int, sg: int, sd: int, sc: int):
    a, b = m.tile(i, True), m.tile(j, True)
    dn = a["cn"] * b["cn"] + a["sn"] * b["sn"]
    tn = a["cn"] * b["sn"] - a["sn"] * b["cn"]
    dd = a["den"] * b["den"]
    proj = [
        a["u"] * dd - (b["u"] * dn - b["v"] * tn),
        a["v"] * dd - (b["u"] * tn + b["v"] * dn),
        a["u"] * dn + a["v"] * tn - b["u"] * dd,
        -a["u"] * tn + a["v"] * dn - b["v"] * dd,
    ][k]
    return 2 * sg * proj - (dd + sd * dn + sc * tn), {a["cls"], b["cls"]}


def wall_gap_poly(m: Model, i: int, w: int, sc_: int, ss_: int):
    a = m.tile(i, True)
    half = m.gens[0] * m.ring(QQ(1, 2))
    cx = a["u"] * a["cn"] - a["v"] * a["sn"]  # (x - S/2) * den
    cy = a["u"] * a["sn"] + a["v"] * a["cn"]
    ext = sc_ * a["cn"] + ss_ * a["sn"]  # 2 * extent * den
    centre = [cx, -cx, cy, -cy][w]  # distance to wall = S/2 +- (x - S/2)
    return 2 * (half * a["den"] + centre) - ext, {a["cls"]}


def proportional(g, f) -> bool:
    if len(g) != len(f):
        return False
    it = iter(g.terms())
    mono, coef = next(it)
    if mono not in f:
        return False
    ratio = f[mono] / coef
    return g * ratio == f


class Matcher:
    def __init__(self, m: Model) -> None:
        self.m = m
        self.units: dict[int, object] = {}
        for k, idx in m.tindex.items():
            self.units[k] = m.ring.one + m.gens[idx] ** 2
        self.cache: dict[tuple, object] = {}
        self.basis: list[tuple] | None = None

    def span_basis(self) -> list[tuple]:
        if self.basis is None:
            one = self.m.ring.one
            us = list(self.units.values())
            mults = [one] + us + [a * b for x, a in enumerate(us) for b in us[x:]]
            basis: list[tuple] = []
            for f in self.m.syspolys:
                for u in mults:
                    g = self.reduce(f * u, basis)
                    if g != 0:
                        lm = g.LM
                        basis.append((lm, g * (1 / g[lm])))
            self.basis = basis
        return self.basis

    @staticmethod
    def reduce(g, basis: list[tuple]):
        for lm, b in basis:
            c = g.get(lm)
            if c:
                g = g - b * c
        return g

    def match(self, g, classes: set[int]):
        if g == 0:
            return "identity"
        ks = sorted(k for k in classes if k)
        us = [self.m.ring.one]
        for k in ks:
            us += [u * self.units[k] ** e for u in list(us) for e in (1, 2)]
        for r, f in enumerate(self.m.syspolys):
            for ui, u in enumerate(us):
                key = (r, tuple(ks), ui)
                if key not in self.cache:
                    self.cache[key] = f * u
                if proportional(g, self.cache[key]) or proportional(g * u, f):
                    return r
        if self.reduce(g, self.span_basis()) == 0:
            return "span"
        return None


def run(m: Model, contacts: list[str], flip: int | None = None, replace: list[int] | None = None) -> dict:
    t0 = time.time()
    tiles = m.numeric()
    side = m.box[0]
    matcher = Matcher(m)
    walls = {"clear": 0, "touching": 0, "overlap": 0, "matched_identity": 0, "matched_row": 0, "matched_span": 0, "unmatched": 0}
    wall_rows: set[int] = set()
    min_wall = None
    for i, t in enumerate(tiles):
        ext = (abs(t["c"]) + abs(t["s"])) / 2
        for w, marg in enumerate((t["x"] - ext, side - t["x"] - ext, t["y"] - ext, side - t["y"] - ext)):
            if marg > 0:
                walls["clear"] += 1
                if marg < TOUCH * 0 + 1 and (min_wall is None or marg.a < min_wall):
                    min_wall = marg.a
            elif marg < -TOUCH:
                walls["overlap"] += 1
            else:
                walls["touching"] += 1
                g, cls = wall_gap_poly(m, i, w, sgn(t["c"]) or 1, sgn(t["s"]) or 1)
                r = matcher.match(g, cls)
                if r is None and not (t["s"] > 0 or t["s"] < 0):
                    g, cls = wall_gap_poly(m, i, w, sgn(t["c"]) or 1, -1)
                    r = matcher.match(g, cls)
                if r == "identity":
                    walls["matched_identity"] += 1
                elif r == "span":
                    walls["matched_span"] += 1
                elif r is None:
                    walls["unmatched"] += 1
                else:
                    walls["matched_row"] += 1
                    wall_rows.add(r)
    pairs = {"clear": 0, "touching": 0, "overlap": 0, "matched_identity": 0, "matched_row": 0, "matched_span": 0, "unmatched": 0}
    pair_rows: set[int] = set()
    unmatched: list = []
    span_pairs: list = []
    overlaps: list = []
    min_pair = None
    for i, j in combinations(range(m.n), 2):
        a, b = tiles[i], tiles[j]
        dx, dy = a["x"] - b["x"], a["y"] - b["y"]
        if dx > 2 or dx < -2 or dy > 2 or dy < -2:
            pairs["clear"] += 1  # centres more than sqrt(2) apart on an axis
            continue
        proj, dot, det = pair_axes(a, b)
        width = (1 + abs(dot) + abs(det)) / 2
        gaps = [abs(p) - width for p in proj]
        if any(g > 0 for g in gaps):
            pairs["clear"] += 1
            best = max(g.a for g in gaps if g > 0)
            if min_pair is None or best < min_pair:
                min_pair = best
            continue
        if all(g < -TOUCH for g in gaps):
            pairs["overlap"] += 1
            overlaps.append([i, j])
            continue
        pairs["touching"] += 1
        found = None
        for k, g in enumerate(gaps):
            if g < -TOUCH:
                continue
            sg = sgn(proj[k])
            for sd in ([sgn(dot)] if sgn(dot) else [1, -1]):
                for sc in ([sgn(det)] if sgn(det) else [1, -1]):
                    gp, cls = pair_gap_poly(m, i, j, k, sg, sd, sc)
                    r = matcher.match(gp, cls)
                    if r is not None:
                        found = r
                        break
                if found is not None:
                    break
            if found is not None:
                break
        if found == "identity":
            pairs["matched_identity"] += 1
        elif found == "span":
            pairs["matched_span"] += 1
            span_pairs.append([i, j])
        elif found is None:
            pairs["unmatched"] += 1
            unmatched.append([i, j])
        else:
            pairs["matched_row"] += 1
            pair_rows.add(found)
    sysres = [p.evaluate(list(zip(m.gens, [QQ(v.numerator, v.denominator) for v in m.vals]))) for p in m.syspolys]
    rec = {
        "n": m.n,
        "variables": len(m.names),
        "unknowns": len(m.unknown),
        "system_polynomials": len(m.syspolys),
        "free_tiles": sum(1 for p in m.poses if p[0] == "free"),
        "free_tiles_read_as_centred": m.free_centred,
        "walls": walls,
        "walls_total": 4 * m.n,
        "pairs": pairs,
        "pairs_total": m.n * (m.n - 1) // 2,
        "min_clear_wall_margin": mpmath.nstr(mpmath.mpf(min_wall), 6) if min_wall is not None else None,
        "min_clear_pair_margin": mpmath.nstr(mpmath.mpf(min_pair), 6) if min_pair is not None else None,
        "system_rows_met_by_walls": sorted(wall_rows),
        "system_rows_met_by_pairs": sorted(pair_rows),
        "system_rows_never_met": sorted(set(range(len(m.syspolys))) - wall_rows - pair_rows),
        "span_matched_pairs": span_pairs[:40],
        "unmatched_pairs": unmatched[:40],
        "overlapping_pairs": overlaps[:40],
        "max_abs_system_polynomial_at_stored_values": f"{max(abs(float(Fraction(int(v.numerator), int(v.denominator)))) for v in sysres):.3e}",
    }
    for path in contacts:
        cs = json.loads(Path(path).read_text())
        out = {"records": len(cs["records"]), "tile_indices": len(cs["tile_indices"])}
        used = sorted({t for r in cs["records"] for t in r[1:3]})
        out["tiles_in_records_equal_tile_indices"] = used == sorted(cs["tile_indices"])
        rows = cs.get("algebraic_rows", cs["rows"])
        ok_zero = ok_sign = ok_row = ok_span = 0
        bad: list = []
        for idx, (_, i, j, k, sg, sd, sc) in enumerate(cs["records"]):
            if flip == idx:
                sg = -sg
            if replace and replace[0] == idx:
                i, j = replace[1], replace[2]
            proj, dot, det = pair_axes(tiles[i], tiles[j])
            resid = 2 * sg * proj[k] - (1 + sd * dot + sc * det)
            zero = abs(resid) < TOUCH
            signs = (sg * proj[k] > 0) and not (sd * dot < 0) and not (sc * det < 0)
            gp, cls = pair_gap_poly(m, i, j, k, sg, sd, sc)
            r = matcher.match(gp, cls)
            ok_zero += bool(zero)
            ok_sign += bool(signs)
            ok_row += r == rows[idx]
            ok_span += r == "span"
            if not (zero and signs and (r == rows[idx] or r == "span")):
                bad.append({"record": idx, "zero": bool(zero), "supporting_signs": bool(signs), "matched_row": r, "listed_row": rows[idx]})
        out.update({"residual_zero": ok_zero, "supporting_signs": ok_sign, "matches_listed_system_row": ok_row, "in_span_of_system_rows": ok_span, "failures": bad[:10]})
        out["tiles"] = sorted(cs["tile_indices"])
        rec.setdefault("contact_sets", {})[Path(path).name] = out
    rec["seconds"] = round(time.time() - t0, 1)
    return rec


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--system", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--contacts", nargs="*", default=[])
    ap.add_argument("--control")
    ap.add_argument("--flip-record", type=int)
    ap.add_argument("--replace-record", help="IDX,I,J: use tiles I,J in record IDX")
    a = ap.parse_args()
    m = Model(a.system, a.control)
    replace = [int(v) for v in a.replace_record.split(",")] if a.replace_record else None
    rec = run(m, a.contacts, a.flip_record, replace)
    if rec["pairs"]["overlap"] or rec["walls"]["overlap"]:
        if a.control is None and rec["free_tiles"]:
            m2 = Model(a.system, a.control)
            m2.free_centred = True
            rec2 = run(m2, a.contacts)
            rec = {"absolute_reading_overlaps": [rec["walls"]["overlap"], rec["pairs"]["overlap"]], **rec2}
    rec["control"] = a.control or ("flip-record" if a.flip_record is not None else "replace-record" if replace else None)
    sets = rec.get("contact_sets", {})
    if len(sets) == 2:
        x, y = (set(v["tiles"]) for v in sets.values())
        rec["contact_sets_disjoint"] = not (x & y)
    Path(a.out).write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps(rec, indent=1))


if __name__ == "__main__":
    main()
