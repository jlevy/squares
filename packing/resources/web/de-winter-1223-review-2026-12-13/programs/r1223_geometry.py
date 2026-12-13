"""Lane r1223: decide H2 (the configuration is a packing) and list its exact contacts.

Standard library only; run with `-I` from outside the source directory:

    python -I r1223_geometry.py INPUT.json [--stationary] [--radius-exp 60] [--out RECEIPT.json]

At the exact point that `r1223_root` encloses (a box of radius 1e-60 about the refined
centre, or 10^-E with `--radius-exp E`), every square's tangent, axes and centre are
enclosed in outward-rounded intervals; a frame whose tangent is a fixed rational is
exact. Then:

- **Containment.** For each square and each of the four walls the clearance
  `dist - (|cos| + |sin|)/2` is either strictly positive on the box, or exactly zero: its
  polynomial (twice the clearance times `1 + t^2`, with the absolute values resolved by
  signs certified on the box) lies in the Q-span of the rows, all of which vanish at the
  point. Anything else is refused.
- **Pairs.** Two squares whose centres are more than sqrt 2 apart are disjoint. For every
  other pair, the four separating-axis gaps (the axes of both squares) are enclosed; the
  pair is separated if one gap is strictly positive, or if one gap's polynomial (with
  certified signs, normalized as the rows are) lies in the span of the rows. Anything
  else is refused.
- **Contacts.** Each exact zero is classified for the first-order model: a non-parallel
  contact with exactly one zero axis and the other three strictly negative is a corner
  on an edge (the corner is unique); a parallel contact whose perpendicular gap is
  strictly negative is a face contact with an overlap of positive length; anything else
  (two zero axes, a perpendicular gap not certified negative) is recorded and not used.
  Wall contacts list the touching corners.

Exact zeros come only from the rows and from identities of the parametrization (the zero
polynomial lies in every span), never from a numerical tolerance.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import r1223_root as root  # noqa: E402
from r1223_model import Geometry, Iv, Model, Span, axis_dot, frame_dots, is_exact, sgn_exact_or_iv  # noqa: E402

HALF = Fraction(1, 2)


def _iv(x: object) -> Iv:
    return Iv.of(x)


def _abs(x: object) -> object:
    if is_exact(x):
        return abs(x)
    return x.abs()


def wall_axis_comps(geo: Geometry, i: int, ax: int) -> tuple[object, object]:
    """(u_ax, v_ax) of square i: exact or interval."""
    fr = geo.frames[i]
    return fr.u[ax], fr.v[ax]


class Decider:
    def __init__(self, model: Model, box: list[Iv]) -> None:
        self.model = model
        self.geo = Geometry(model, box)
        rows = model.row_polys()
        self.rows = rows
        self.span = Span([p for _, _, p in rows])
        self.refusals: list[str] = []
        self.walls: list[dict] = []
        self.corner_edge: list[dict] = []
        self.faces: list[dict] = []
        self.dropped: list[dict] = []
        self.strict_pairs = 0
        self.far_pairs = 0
        self.exact_by_identity = 0
        self.exact_by_rows = 0
        self.row_match: dict[int, str] = {}

    # -- containment ------------------------------------------------------------------
    def containment(self) -> None:
        geo = self.geo
        m = self.model
        L = geo.L
        for i in range(m.n):
            fr = geo.frames[i]
            t = fr.t
            if is_exact(t):
                one_minus = 1 - t * t
                sc = (one_minus > 0) - (one_minus < 0)
                ss = (t > 0) - (t < 0)
            else:
                one_minus = 1 - t.sq()
                sc = one_minus.sign()
                ss = t.sign()
            for ax in (0, 1):
                uax, vax = wall_axis_comps(geo, i, ax)
                hw = (_iv(_abs(uax)) + _iv(_abs(vax))) * _iv(HALF)
                c = geo.centre[i][ax]
                for side in (0, 1):
                    gap = (c - hw) if side == 0 else (L - c - hw)
                    if gap.pos():
                        continue
                    tag = f"square {i} wall axis {ax} side {side}"
                    if sc is None or ss is None:
                        self.refusals.append(f"{tag}: sign of cos or sin not certified")
                        continue
                    poly = m.wall_gap_poly(i, ax, side, sc, ss)
                    if poly.is_zero():
                        self.exact_by_identity += 1
                    elif self.span.contains(poly):
                        self.exact_by_rows += 1
                    else:
                        self.refusals.append(f"{tag}: clearance {gap!r} neither positive nor exactly zero")
                        continue
                    su = sgn_exact_or_iv(uax)
                    sv = sgn_exact_or_iv(vax)
                    if su is None or sv is None:
                        self.refusals.append(f"{tag}: corner signs not certified")
                        continue
                    pick = -1 if side == 0 else 1
                    k0 = [Fraction(pick * su, 2)] if su else [-HALF, HALF]
                    k1 = [Fraction(pick * sv, 2)] if sv else [-HALF, HALF]
                    corners = [(a, b) for a in k0 for b in k1]
                    self.walls.append({"square": i, "axis": ax, "side": side, "corners": corners})

    # -- pairs ------------------------------------------------------------------------
    def axis_gap(self, a: int, k: int, b: int) -> dict:
        geo = self.geo
        fa, fb = geo.frames[a], geo.frames[b]
        e = tuple(_iv(x) for x in (fa.u if k == 0 else fa.v))
        ca, cb = geo.centre[a], geo.centre[b]
        proj = e[0] * (cb[0] - ca[0]) + e[1] * (cb[1] - ca[1])
        eu = axis_dot(fa, k, fb, 0)
        ev = axis_dot(fa, k, fb, 1)
        hwb = (_iv(_abs(eu)) + _iv(_abs(ev))) * _iv(HALF)
        gap = proj.abs() - _iv(HALF) - hwb
        return {"owner": a, "axis": k, "other": b, "proj": proj, "eu": eu, "ev": ev, "gap": gap}

    def exact_zero(self, g: dict) -> bool | None:
        """True if the gap is exactly zero at the point; None if signs are not certified."""
        m = self.model
        w = g["proj"].sign()
        cos, sin = frame_dots(self.geo.frames[g["owner"]], self.geo.frames[g["other"]])
        sc = sgn_exact_or_iv(cos)
        ss = sgn_exact_or_iv(sin)
        if w is None or sc is None or ss is None:
            return None
        poly = m.pair_gap_poly(g["owner"], g["axis"], g["other"], w, sc, ss)
        if poly.is_zero():
            self.exact_by_identity += 1
            return True
        if self.span.contains(poly):
            self.exact_by_rows += 1
            return True
        return False

    def pairs(self) -> None:
        geo = self.geo
        m = self.model
        two = _iv(2)
        for i in range(m.n):
            ci = geo.centre[i]
            for j in range(i + 1, m.n):
                cj = geo.centre[j]
                dx = cj[0] - ci[0]
                dy = cj[1] - ci[1]
                d2 = dx.sq() + dy.sq()
                if d2.lo > two.hi:
                    self.far_pairs += 1
                    continue
                gaps = [self.axis_gap(i, 0, j), self.axis_gap(i, 1, j), self.axis_gap(j, 0, i), self.axis_gap(j, 1, i)]
                if any(g["gap"].pos() for g in gaps):
                    self.strict_pairs += 1
                    continue
                cos, sin = frame_dots(geo.frames[i], geo.frames[j])
                parallel = is_exact(cos) and is_exact(sin) and cos * sin == 0
                # in a parallel pair the axes of j repeat those of i
                cand = gaps[:2] if parallel else gaps
                zero = []
                neg = []
                undecided = []
                for g in cand:
                    if g["gap"].neg():
                        neg.append(g)
                        continue
                    z = self.exact_zero(g)
                    if z:
                        zero.append(g)
                    else:
                        undecided.append(g)
                if not zero:
                    self.refusals.append(f"pair {i} {j}: no axis strictly positive or exactly zero")
                    continue
                if parallel:
                    if len(zero) == 1 and len(neg) == 1:
                        self.face(i, j, zero[0])
                    else:
                        self.dropped.append({"pair": [i, j], "kind": "parallel", "zero_axes": len(zero), "undecided": len(undecided)})
                elif len(zero) == 1 and len(neg) == 3:
                    self.cornered(zero[0])
                else:
                    self.dropped.append({"pair": [i, j], "kind": "nonparallel", "zero_axes": len(zero), "undecided": len(undecided)})

    def face(self, i: int, j: int, g: dict) -> None:
        geo = self.geo
        a = g["owner"]
        assert a == i
        k = g["axis"]
        sigma = g["proj"].sign()
        fr = geo.frames[i]
        e = tuple(_iv(x) * sigma for x in (fr.u if k == 0 else fr.v))
        f = (-e[1], e[0])
        ci, cj = geo.centre[i], geo.centre[j]
        df = f[0] * (cj[0] - ci[0]) + f[1] * (cj[1] - ci[1])
        h = _iv(HALF)
        lo = Iv(max(-h.hi, (df - h).lo), max(-h.lo, (df - h).hi))
        hi = Iv(min(h.lo, (df + h).lo), min(h.hi, (df + h).hi))
        self.faces.append({"i": i, "j": j, "axis": k, "sigma": sigma, "df": df, "lo": lo, "hi": hi})

    def cornered(self, g: dict) -> None:
        a, k, b = g["owner"], g["axis"], g["other"]
        sigma = g["proj"].sign()
        su = sgn_exact_or_iv(g["eu"]) * sigma
        sv = sgn_exact_or_iv(g["ev"]) * sigma
        kap = (Fraction(-su, 2), Fraction(-sv, 2))
        self.corner_edge.append({"owner": a, "axis": k, "sigma": sigma, "other": b, "corner": kap})

    def match_rows(self) -> None:
        """Whether each listed row is the certified clearance of a contact (information)."""
        m = self.model
        nw = len(m.walls)
        for idx, (kind, meta, poly) in enumerate(self.rows):
            if kind == "wall":
                i, ax, side, sg = meta
                hit = any(w["square"] == i and w["axis"] == ax and w["side"] == side for w in self.walls)
                self.row_match[idx] = "wall contact" if hit else "NO wall contact"
            else:
                i, j, k, w, a_s, b_s = meta
                hit = None
                for c in self.corner_edge:
                    if c["owner"] == i and c["other"] == j and c["axis"] == k:
                        hit = "corner on edge"
                for f in self.faces:
                    if {f["i"], f["j"]} == {i, j}:
                        hit = "face"
                for dr in self.dropped:
                    if set(dr["pair"]) == {i, j}:
                        hit = "degenerate contact"
                g = self.axis_gap(i, k, j)
                w2 = g["proj"].sign()
                cos, sin = frame_dots(self.geo.frames[i], self.geo.frames[j])
                same = m.pair_gap_poly(i, k, j, w2 or 1, sgn_exact_or_iv(cos) or 1, sgn_exact_or_iv(sin) or 0)
                signs_ok = (same - poly).is_zero()
                self.row_match[idx - 0] = f"{hit or 'NO contact'}; signs {'agree' if signs_ok else 'DIFFER'}"
        _ = nw


def decide(model: Model, box: list[Iv]) -> Decider:
    dec = Decider(model, box)
    dec.containment()
    dec.pairs()
    dec.match_rows()
    return dec


def summary(dec: Decider) -> dict:
    return {
        "n": dec.model.n,
        "verdict": "packing" if not dec.refusals else "refused",
        "refusals": dec.refusals[:50],
        "refusal_count": len(dec.refusals),
        "far_pairs": dec.far_pairs,
        "strictly_separated_close_pairs": dec.strict_pairs,
        "exact_zero_by_identity": dec.exact_by_identity,
        "exact_zero_by_rows": dec.exact_by_rows,
        "wall_contacts": len(dec.walls),
        "wall_corner_contacts": sum(len(w["corners"]) for w in dec.walls),
        "corner_on_edge_contacts": len(dec.corner_edge),
        "face_contacts": len(dec.faces),
        "degenerate_contacts_not_used": dec.dropped,
        "rows": {str(k): v for k, v in sorted(dec.row_match.items())},
        "span_rank": dec.span.rank,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("--stationary", action="store_true")
    ap.add_argument("--radius-exp", type=int, default=60, help="root box radius 10^-E (amendment of 13 December: 100 at 130 and 306)")
    ap.add_argument("--out")
    ap.add_argument("--control", default=None, help="K3: a fixed coordinate moved 1e-3 into a neighbour")
    a = ap.parse_args()
    t0 = time.process_time()
    model = Model(a.input)
    r = root.decide(model, True if a.stationary else None, Fraction(1, 10**a.radius_exp))
    if not r["krawczyk_ok"]:
        print("root not certified")
        sys.exit(1)
    moved = None
    if a.control == "K3":
        # give one square of a face contact its own copy of a fixed coordinate, moved 1e-3
        # toward its neighbour along the contact normal
        first = decide(model, r["box"])
        for fc in first.faces:
            i, j, k, sigma = fc["i"], fc["j"], fc["axis"], fc["sigma"]
            key, d = model.terms[2 * j + k][0], model.terms[2 * j + k][1]
            if not model.centred and key in model.fixed and key != 0 and model.frames[i] == model.frames[j]:
                new = max(len(model.d["other"]), max(model.fixed) + 1)
                model.fixed[new] = model.fixed[key] - sigma * Fraction(1, 1000)
                model.terms[2 * j + k] = [new, d]
                moved = {"square": j, "towards": i, "axis": k, "from_slot": key, "by": "1/1000"}
                break
    dec = decide(model, r["box"])
    rec = summary(dec)
    rec["input"] = Path(a.input).name
    rec["control"] = a.control
    rec["moved"] = moved
    rec["radius_exp"] = a.radius_exp
    rec["cpu_seconds"] = round(time.process_time() - t0, 2)
    print(json.dumps(rec, indent=1))
    if a.out:
        Path(a.out).write_text(json.dumps(rec, indent=1) + "\n")
    sys.exit(0 if not dec.refusals else 1)


if __name__ == "__main__":
    main()
