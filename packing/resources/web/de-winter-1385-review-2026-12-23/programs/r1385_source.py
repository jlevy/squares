#!/usr/bin/env python3
"""Lane r1385: adapters from the source archive's data files to the frozen programs.

Written after the archive's data files and notes (README.md, PROOF.md, FORMULAS.md,
CREDITS.md, sides.csv, the `root*.json`, `n*.json`, `equations*.txt`, `root*.txt` and
`n*-full.txt` files) had been read, and before any program of the archive was opened.
It reads data only; it imports nothing of the archive.

Usage (project interpreter, -I), with ARCHIVE the unpacked `exact-sides-30` folder:

    python -I r1385_source.py coords ARCHIVE ROW HOUSE_WITNESS.yaml --out RECEIPT.json
    python -I r1385_source.py system ARCHIVE ROW --out RECEIPT.json
    python -I r1385_source.py pins WITNESS.yaml --out RECEIPT.json

ROW is a `packing` value of the archive's sides.csv (`68`, ..., `110listed`, `110`).

`coords` (plan steps S1 and S2). The archive's solution, at the stored centre of its
box, gives every square's centre and direction by the formulas of PROOF.md (three file
kinds). S1 compares them with the house witness under the eight symmetries of the
container. S2 dilates the configuration by 1 + 1e-120 about the corner, so that the
stored rounding cannot leave a touching pair overlapping, and gives it to the frozen
`r1385_rebuild.analyse` as a witness: the contact system is rebuilt by this lane from
the configuration alone and decided as for a house witness.

`system` (plan steps S3, S4, S5). The archive's equations and box are data. The frozen
Krawczyk test is run on them at 1100 fractional bits on a box that contains the stated
box; when it passes and K(X) lies in the stated box, the stated box holds exactly one
zero and the Jacobian is nonsingular on it. The printed formula is evaluated in
intervals on that box and compared with the enclosure of the side. The multipliers
lambda^T = e_L^T J^{-1} of the side system are enclosed and their signs counted,
circle rows apart.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import re
import sys
import time
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np

import r1385_fixed as fx
import r1385_krawczyk as K
import r1385_rebuild as R
import r1385_system as S
import r1385_witness as W

PIN_SCALE = 10**170
BAND_SCALE = 10**250
PIN_OFFSET = {"211": (-3, 3), "308": (-1, -1)}
PIN_SIDE_PLUS = {"211": 1, "308": 1}
NOTES = {}


def sides_table(archive):
    with open(os.path.join(archive, "sides.csv"), newline="", encoding="utf-8") as handle:
        return {row["packing"]: row for row in csv.DictReader(handle)}


def kind_of(path):
    if "bands" in path:
        return "band"
    if "pinwheels" in path or path.startswith("three/"):
        return "pinwheel"
    return "cosine"


def unit(t):
    return (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)


def term_value(terms, vals):
    total = F(0)
    for term in terms:
        v = F(term[0])
        for i in term[1:]:
            v *= vals[i]
        total += v
    return total


def configuration(archive, row):
    """(side, [(id, x, y, c, s)]) in undoubled lengths from the lower left corner."""
    path = sides_table(archive)[row]["data"]
    data = json.load(open(os.path.join(archive, path), encoding="utf-8"))
    kind = kind_of(path)
    squares = []
    if kind == "cosine":
        vals = [F(v, 10 ** data["digits"]) for v in data["center"]]
        side = vals[0]
        for k, (ce, se, ue, ve) in enumerate(data["tiles"]):
            c, s, u, v = (term_value(e, vals) for e in (ce, se, ue, ve))
            cx, cy = c * u - s * v, s * u + c * v
            if 1 + c == 0:
                dc, ds = F(1), F(0)
            else:
                dc, ds = unit(s / (1 + c))
            squares.append((k + 1, (side + cx) / 2, (side + cy) / 2, dc, ds))
    elif kind == "pinwheel":
        xs = [F(v, PIN_SCALE) for v in data["X"]]
        ts = [F(0)] + [F(v, PIN_SCALE) for v in data["T"]]  # T0 = 0 is not stored
        side = xs[0] + PIN_SIDE_PLUS.get(row, 0)
        ox, oy = data.get("offset") or PIN_OFFSET.get(row, (0, 0))
        for k, (p, q, ang) in enumerate(data["tiles"]):
            w0 = p[1] * xs[p[0]] + p[2]
            w1 = q[1] * xs[q[0]] + q[2]
            c, s = unit(ts[ang])
            cx, cy = ox + c * w0 - s * w1, oy + s * w0 + c * w1
            squares.append((k + 1, (side + cx) / 2, (side + cy) / 2, c, s))
    else:
        centre = {k: F(v, BAND_SCALE) for k, v in data["center"].items()}

        def val(v):
            if isinstance(v, list):
                return centre[v[0]] + F(v[1], 2)
            return F(int(v), BAND_SCALE)

        side = centre["L"]
        for k, (t, x, y) in enumerate(data["squares"]):
            c, s = unit(val(t))
            x, y = val(x), val(y)
            squares.append((k + 1, c * x - s * y, s * x + c * y, c, s))
    return side, squares, kind, path


SYMMETRIES = {
    "identity": (lambda x, y, L: (x, y), 1),
    "flip-x": (lambda x, y, L: (L - x, y), -1),
    "flip-y": (lambda x, y, L: (x, L - y), -1),
    "half-turn": (lambda x, y, L: (L - x, L - y), 1),
    "transpose": (lambda x, y, L: (y, x), -1),
    "quarter-turn": (lambda x, y, L: (L - y, x), 1),
    "three-quarter-turn": (lambda x, y, L: (y, L - x), 1),
    "anti-transpose": (lambda x, y, L: (L - y, L - x), -1),
}


def compare(side, squares, house):
    """S1: the best symmetry, one-to-one nearest matching, and the deviations."""
    hs = house["squares"]
    hpts = [(float(x), float(y)) for (_i, x, y, _c, _s) in hs]
    cells = {}
    for k, (x, y) in enumerate(hpts):
        cells.setdefault((math.floor(x), math.floor(y)), []).append(k)
    best = None
    for name, (fn, det) in SYMMETRIES.items():
        match = []
        for (_i, x, y, c, s) in squares:
            gx, gy = fn(x, y, side)
            fxy = (float(gx), float(gy))
            cand = [k for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                    for k in cells.get((math.floor(fxy[0]) + dx, math.floor(fxy[1]) + dy), ())]
            if not cand:
                match = None
                break
            k = min(cand, key=lambda j: (hpts[j][0] - fxy[0]) ** 2 + (hpts[j][1] - fxy[1]) ** 2)
            match.append((k, gx, gy, c, s))
        if match is None or len({m[0] for m in match}) != len(hs):
            continue
        devs = []
        for k, gx, gy, c, s in match:
            hx, hy, hc, hsn = hs[k][1], hs[k][2], hs[k][3], hs[k][4]
            d = max(abs(gx - hx), abs(gy - hy))
            if det < 0:
                s = -s
            ang = min(abs(c * hsn - s * hc), abs(c * hc + s * hsn))
            devs.append((d, ang, hs[k][0]))
        worst = max(d for d, _a, _k in devs)
        if best is None or worst < best[0]:
            best = (worst, name, devs)
    if best is None:
        return {"matched": False}
    worst, name, devs = best
    loose = sorted((d for d in devs if d[0] > F(1, 10**4)), reverse=True)
    tight = [d for d in devs if d[0] <= F(1, 10**4)]
    return {"matched": True, "symmetry": name, "squares": len(devs),
            "largest_centre_deviation": fx.sci(worst),
            "squares_moved_more_than_1e-4": [[k, fx.sci(d)] for d, _a, k in loose],
            "largest_centre_deviation_of_the_rest": fx.sci(max((d for d, _a, _k in tight), default=F(0))),
            "largest_direction_deviation_of_the_rest": fx.sci(max((a for _d, a, _k in tight), default=F(0))),
            "largest_direction_deviation": fx.sci(max(a for _d, a, _k in devs)),
            "side_house_minus_source": fx.sci(house["side"] - side)}


def pin_derivatives(state):
    """Bounds on dL/d(pinned value), the entries of row L of J^{-1} in the pin columns.

    The rebuilt system holds the coordinates its contacts leave free at the witness's
    values. By the implicit function theorem the side of the enclosed zero, as a
    function of those values, has these derivatives. They vanish for a square that
    rattles; where the contacts leave a motion that changes the side to second order
    only, they vanish exactly when the configuration is a stationary point of the side.
    """
    need = ("sys_rows", "jac", "x", "cmat", "tight_rad", "pins", "chosen", "model")
    if any(k not in state for k in need):
        return {"computed": False, "reason": "no enclosure"}
    rows, jac, x, cmat = state["sys_rows"], state["jac"], state["x"], state["cmat"]
    rad = state["tight_rad"] * 4
    out = K.test(rows, jac, x, cmat, rad)
    if not out["passed"]:
        return {"computed": False, "reason": "the Krawczyk test fails at four times the enclosure radius"}
    eps = F(K.row_abs_sum(rows, jac, x, cmat, rad, 0), fx.ONE) / (1 - out["q"])
    n = len(rows)
    first = n - len(state["pins"])
    model = state["model"]
    worst = (F(0), None)
    decided = []
    for j in range(first, n):
        centre = F(int(cmat[0, j]), fx.ONE)
        err = eps * F(max(abs(int(cmat[a, j])) for a in range(n)), fx.ONE)
        name = model.names[state["pins"][j - first]]
        if abs(centre) + err > worst[0]:
            worst = (abs(centre) + err, name)
        if abs(centre) > err:
            decided.append((abs(centre) - err, name))
    decided.sort(reverse=True)
    return {"computed": True, "pins": n - first, "largest_bound": fx.sci(worst[0]), "largest_bound_pin": worst[1],
            "decided_nonzero": len(decided),
            "largest_decided_nonzero": [[nm, fx.sci(v)] for v, nm in decided[:5]]}


def cmd_pins(args):
    t0 = time.process_time()
    wit = W.read_witness(args.witness)
    kw = {}
    if args.angle_tol:
        kw["angle_tol"] = F(args.angle_tol)
    if args.contact_tol:
        kw["contact_tol"] = F(args.contact_tol)
    out, state = R.analyse(wit, log=lambda *a: print(*a, file=sys.stderr, flush=True), **kw)
    rec = {"witness": wit["id"], "verdict": out["verdict"], "side_low": out.get("side_low"),
           "side_motion_in_free_directions": out.get("side_motion_in_free_directions"),
           "pin_derivatives": pin_derivatives(state), "cpu_seconds": round(time.process_time() - t0, 2)}
    with open(args.out, "w", encoding="utf-8") as handle:
        json.dump(rec, handle, indent=1)
        handle.write("\n")
    print(wit["id"], rec["verdict"], rec["pin_derivatives"])


def cmd_coords(args):
    t0 = time.process_time()
    side, squares, kind, path = configuration(args.archive, args.row)
    house = W.read_witness(args.house)
    rec = {"row": args.row, "data": path, "kind": kind, "house_witness": house["id"],
           "source_side_at_box_centre": str(float(side)), "S1": compare(side, squares, house)}
    pad = 1 + F(1, 10**120)
    wit = {"id": f"source-{args.row}", "n": len(squares), "side": side * pad,
           "squares": [(i, x * pad, y * pad, *W.normalize(c, s)) for (i, x, y, c, s) in squares]}
    out, state = R.analyse(wit, log=lambda *a: print(*a, file=sys.stderr, flush=True))
    rec["S2"] = out
    rec["S2_pin_derivatives"] = pin_derivatives(state)
    table = sides_table(args.archive)[args.row]
    if "side_low" in out:
        lo, hi = F(out["side_low"]), F(out["side_high"]) + F(1, 10**100)
        slo, shi = F(table["lower_end"]), F(table["upper_end"])
        rec["S2_side_against_sides_csv"] = {
            "source_interval_width": fx.sci(shi - slo),
            "rebuilt_minus_source_low": fx.sci(lo - shi), "rebuilt_minus_source_high": fx.sci(hi - slo),
            "intervals_meet": bool(lo <= shi and slo <= hi)}
    rec["cpu_seconds"] = round(time.process_time() - t0, 2)
    with open(args.out, "w", encoding="utf-8") as handle:
        json.dump(rec, handle, indent=1)
        handle.write("\n")
    if args.state and "box" in state:
        R.dump_state(state, args.state)
    s1 = rec["S1"]
    print(args.row, "S1", s1.get("symmetry"), s1.get("largest_centre_deviation_of_the_rest"),
          "moved", len(s1.get("squares_moved_more_than_1e-4", [])), "| S2", out["verdict"],
          out.get("side_low", "")[:30], rec.get("S2_side_against_sides_csv", {}).get("intervals_meet"),
          "pins", rec["S2_pin_derivatives"].get("largest_bound"), rec["S2_pin_derivatives"].get("decided_nonzero"),
          "cpu", rec["cpu_seconds"])


# ---- the archive's systems as data -------------------------------------------------
TERM = re.compile(r"([+-]?\d+)((?:\*[A-Za-z]+\d*)*)")


def parse_poly(text, index):
    poly = {}
    for tok in text.split():
        m = TERM.fullmatch(tok)
        if not m:
            raise SystemExit(f"cannot read the term {tok!r}")
        mono = tuple(sorted(index[v] for v in m.group(2).split("*") if v))
        nv = poly.get(mono, 0) + F(int(m.group(1)))
        if nv:
            poly[mono] = nv
        else:
            poly.pop(mono, None)
    return poly


def load_system(archive, row):
    """(rows, names, centre Fractions, radius Fraction, side variable, side shift, kind)."""
    path = sides_table(archive)[row]["data"]
    data = json.load(open(os.path.join(archive, path), encoding="utf-8"))
    kind = kind_of(path)
    if kind == "cosine":
        names = [f"x{i}" for i in range(len(data["center"]))]
        centre = [F(v, 10 ** data["digits"]) for v in data["center"]]
        rows = []
        for eq in data["equations"]:
            poly = {}
            for term in eq:
                mono = tuple(sorted(term[1:]))
                poly[mono] = poly.get(mono, 0) + F(term[0])
            rows.append({m: v for m, v in poly.items() if v})
        radius = F(data["radius_units"], 10 ** data["digits"])
        return rows, names, centre, radius, 0, 0, kind, data.get("side_block"), path
    if kind == "pinwheel":
        text_path = os.path.join(os.path.dirname(path), "equations" + re.sub(r"\D", "", os.path.basename(path)) + ".txt")
        lines = open(os.path.join(archive, text_path), encoding="utf-8").read().splitlines()
        eqs = [ln.split("=", 1)[1].rsplit("=", 1)[0] for ln in lines if re.match(r"F\d+ =", ln)]
        used = sorted({v for e in eqs for v in re.findall(r"[XTM]\d+", e)},
                      key=lambda v: ("XTM".index(v[0]), int(v[1:])))
        index = {v: k for k, v in enumerate(used)}
        values = {}
        for v in used:
            src = {"X": data["X"], "T": [0] + data["T"], "M": data.get("multipliers", [])}[v[0]]
            values[v] = src[int(v[1:])]  # T0 = 0 is not stored
        mscale = PIN_SCALE
        if any(v[0] == "M" for v in used):
            # the scale of the stored multipliers is not stated: take the power of ten
            # that makes the stored point a near zero of the equations
            best = None
            for e in range(150, 181):
                vals = [F(values[v], 10**e if v[0] == "M" else PIN_SCALE) for v in used]
                resid = max(abs(float(S.peval(parse_poly(q, index), vals))) for q in eqs)
                if best is None or resid < best[0]:
                    best = (resid, e)
            mscale = 10 ** best[1]
            NOTES["multiplier_scale"] = f"10^-{best[1]} (the power of ten with the least residual, {best[0]:.1e})"
        centre = [F(values[v], mscale if v[0] == "M" else PIN_SCALE) for v in used]
        rows = [parse_poly(e, index) for e in eqs]
        return (rows, used, centre, F(1, 10**160), index["X0"], PIN_SIDE_PLUS.get(row, 0), kind, None,
                text_path)
    text_path = path.replace(".json", "-full.txt")
    lines = open(os.path.join(archive, text_path), encoding="utf-8").read().splitlines()
    eqs = [re.sub(r"^\d+\s+", "", ln).rsplit("=", 1)[0] for ln in lines if re.match(r"\d+\s", ln) and ln.rstrip().endswith("= 0")]
    names = list(data["center"])
    index = {v: k for k, v in enumerate(names)}
    centre = [F(data["center"][v], BAND_SCALE) for v in names]
    rows = [parse_poly(e, index) for e in eqs]
    return (rows, names, centre, F(1, 10 ** data["box_radius_exponent"]), index["L"], 0, kind, None,
            text_path)


def float_jac(jac, n, z):
    out = np.zeros((len(jac), n))
    for a, d in enumerate(jac):
        for b, dp in d.items():
            out[a, b] = float(S.peval(dp, z))
    return out


# ---- interval expressions for the printed formulas ---------------------------------
def idiv(a, b):
    if not (b[0] > 0 or b[1] < 0):
        raise ZeroDivisionError("the denominator's enclosure contains zero")
    one2 = 1 << (2 * fx.P)
    rec = (one2 // b[1], -((-one2) // b[0])) if b[0] > 0 else (one2 // b[1], -((-one2) // b[0]))
    lo, hi = min(rec), max(rec)
    return fx.mul(a, (lo, hi))


class Expr:
    """A tiny evaluator: + - * / ^(integer), parentheses, names, integers."""

    def __init__(self, text, env):
        self.toks = re.findall(r"\d+|[A-Za-z_]\w*|[-+*/^()]", text)
        self.pos = 0
        self.env = env

    def peek(self):
        return self.toks[self.pos] if self.pos < len(self.toks) else None

    def take(self):
        tok = self.peek()
        self.pos += 1
        return tok

    def expr(self):
        v = self.term()
        while self.peek() in ("+", "-"):
            v = fx.add(v, self.term()) if self.take() == "+" else fx.sub(v, self.term())
        return v

    def term(self):
        v = self.factor()
        while self.peek() in ("*", "/"):
            v = fx.mul(v, self.factor()) if self.take() == "*" else idiv(v, self.factor())
        return v

    def factor(self):
        if self.peek() == "-":
            self.take()
            return fx.neg(self.factor())
        base = self.atom()
        if self.peek() == "^":
            self.take()
            k = int(self.take())
            out = fx.from_int(1)
            for _ in range(k):
                out = fx.mul(out, base)
            return out
        return base

    def atom(self):
        tok = self.take()
        if tok == "(":
            v = self.expr()
            if self.take() != ")":
                raise SystemExit("unbalanced formula")
            return v
        if tok.isdigit():
            return fx.from_int(int(tok))
        return self.env[tok]


def evaluate(text, env):
    e = Expr(text, env)
    v = e.expr()
    if e.peek() is not None:
        raise SystemExit(f"formula not read to its end: {text[:40]}")
    return v


# The five pinwheel formulas of FORMULAS.md, transcribed by hand from its LaTeX:
# (names -> stored tangent index, expression)
PINWHEEL_FORMULAS = {
    "155": ({"t": 5}, "(3*t^4-16*t^3-10*t^2-24*t-13)/((t^2+1)*(t^2-2*t-1))"),
    "211": ({"a": 10, "b": 7},
            "15-2*a*(a^2+a*b*(5*a^2+3)-(4*a^2+3)*b^2+4*a^2*b/(1-a^2))/((1+a^2)*(a-b)*(1+a*b))"),
    "271": ({"u": 21, "v": 23},
            "-((3*u^6+11*u^4-4*u^3+u^2-4*u+1)*v^2+(-28*u^6+4*u^5-80*u^4+24*u^3-84*u^2+4*u-32)*v"
            "+(-u^6-5*u^4+4*u^3+5*u^2+4*u+1))/(2*v*(1+u^2)^3)"),
    "306": ({"t": 8}, "2*(3*t^6-11*t^5-9*t^4-2*t^3-3*t^2+17*t+9)/((t^2-1)*(t^2+1)*(t^2-2*t-1))"),
    "308": ({"p": 11, "q": 21},
            "9+(1-p^2)/(1+p^2)+(1-q^2)/(1+q^2)+(7+2*p/(1+p^2))/((1-p^2)/(1+p^2))"
            "+(2*p/(1+p^2))*(2*q/(1-q^2))"),
}
SECTION = {"110listed": "## 110, the listed packing", "110": "## 110, the packing of issue 1372"}


def formula_value(archive, row, kind, names, box):
    """The printed formula's enclosure on the box, or (None, reason)."""
    if kind == "pinwheel":
        tangents, text = PINWHEEL_FORMULAS[row]
        env = {k: box[names.index(f"T{j}")] for k, j in tangents.items()}
        return evaluate(text, env), "transcribed from the LaTeX of FORMULAS.md"
    if kind == "band":
        return None, "left in determinant form by the source; not evaluated here"
    text = open(os.path.join(archive, "FORMULAS.md"), encoding="utf-8").read()
    head = SECTION.get(row, f"## {row}\n")
    start = text.index(head)
    nxt = text.find("\n## ", start + 4)
    block = text[start: nxt if nxt > 0 else len(text)]
    env = {n: box[k] for k, n in enumerate(names)}
    for name, num, den in re.findall(r"^([uvw]) = (x\d+)/\(1\+(x\d+)\)", block, flags=re.M):
        env[name] = idiv(env[num], fx.add(fx.from_int(1), env[den]))
    num = re.search(r"^N = (.+)$", block, flags=re.M).group(1)
    den = re.search(r"^D = (.+)$", block, flags=re.M).group(1)
    return idiv(evaluate(num, env), evaluate(den, env)), "N/D of FORMULAS.md"


def is_circle(poly):
    monos = sorted(poly)
    return (len(monos) == 3 and monos[0] == () and poly[()] == -1
            and all(len(m) == 2 and m[0] == m[1] and poly[m] == 1 for m in monos[1:]))


def cmd_system(args):
    t0 = time.process_time()
    rows, names, centre, radius, side_var, side_plus, kind, side_block, path = load_system(args.archive, args.row)
    digits = len(str(radius.denominator // radius.numerator)) + 10  # the centre has ten more places than the radius
    fx.set_precision(max(1100, math.ceil(digits * 3.33) + 100))
    rec = {"row": args.row, "data": path, "kind": kind, "equations": len(rows), "variables": len(names),
           "stated_radius": fx.sci(radius), "side_block": side_block}
    if len(rows) != len(names):
        rec["S3"] = {"verdict": f"not square as read: {len(rows)} equations, {len(names)} variables"}
    else:
        jac = K.jacobian(rows)
        jf = float_jac(jac, len(names), centre)
        rec["condition_binary64"] = float(np.linalg.cond(jf))
        cmat = K.to_scaled(np.linalg.inv(jf))
        x = [fx.from_fraction(v)[0] for v in centre]
        rad = fx.from_fraction(radius)[1] + 2  # a box that contains the stated box
        out = K.test(rows, jac, x, cmat, rad)
        inside = out["krad"] + 2 < fx.from_fraction(radius)[0]
        rec["S3"] = {"passed": out["passed"], "q": fx.sci(out["q"]), "kx_radius": fx.sci(F(out["krad"], fx.ONE)),
                     "zero_in_stated_box": bool(out["passed"] and inside),
                     "verdict": "exactly one zero in the stated box; Jacobian nonsingular on it"
                     if out["passed"] and inside else "NOT decided on the stated box"}
        if out["passed"]:
            kr = out["krad"] + 1
            box = [(v - kr, v + kr) for v in x]
            lo = box[side_var][0] + (side_plus << fx.P)
            hi = box[side_var][1] + (side_plus << fx.P)
            rec["side_low"], rec["side_high"] = fx.decimal(lo, 200), fx.decimal(hi + 1, 200)
            table = sides_table(args.archive)[args.row]
            slo, shi = F(table["lower_end"]), F(table["upper_end"])
            rec["side_inside_sides_csv_interval"] = bool(slo <= F(lo, fx.ONE) and F(hi, fx.ONE) <= shi)
            rec["sides_csv_width"] = fx.sci(shi - slo)
            mvars = [k for k, nm in enumerate(names) if nm.startswith("M")]
            if mvars:
                rec["multiplier_variables"] = {"count": len(mvars), "scale": NOTES.get("multiplier_scale"),
                                               "strictly_positive": sum(1 for k in mvars if box[k][0] > 0),
                                               "smallest_lower_bound": fx.sci(F(min(box[k][0] for k in mvars), fx.ONE))}
            # S4
            try:
                val, how = formula_value(args.archive, args.row, kind, names, box)
            except (ZeroDivisionError, KeyError, ValueError, AttributeError) as exc:
                val, how = None, f"not evaluated: {exc}"
            if val is None:
                rec["S4"] = {"evaluated": False, "note": how}
            else:
                meets = val[0] <= hi and lo <= val[1]
                rec["S4"] = {"evaluated": True, "how": how, "formula_width": fx.sci(F(val[1] - val[0], fx.ONE)),
                             "side_width": fx.sci(F(hi - lo, fx.ONE)), "enclosures_meet": bool(meets),
                             "midpoint_difference": fx.sci(abs(F(val[0] + val[1] - lo - hi, 2 * fx.ONE)))}
            # S5: multipliers of the side system
            nb = side_block or len(rows)
            sub = rows[:nb]
            if any(v >= nb for r in sub for m in r for v in m):
                rec["S5"] = {"computed": False, "reason": "the side block uses later variables"}
            else:
                sjac = K.jacobian(sub)
                sc = K.to_scaled(np.linalg.inv(float_jac(sjac, nb, centre[:nb])))
                st = K.test(sub, sjac, x[:nb], sc, rad)
                if not st["passed"]:
                    rec["S5"] = {"computed": False, "reason": "the side block fails the Krawczyk test"}
                else:
                    q0 = F(K.row_abs_sum(sub, sjac, x[:nb], sc, rad, side_var), fx.ONE)
                    eps = q0 / (1 - st["q"])
                    counts = {"positive": 0, "negative": 0, "zero_or_undecided": 0}
                    circles = 0
                    smallest = None
                    for j in range(nb):
                        if is_circle(sub[j]):
                            circles += 1
                            continue
                        centre_j = F(int(sc[side_var, j]), fx.ONE)
                        err = eps * F(max(abs(int(sc[a, j])) for a in range(nb)), fx.ONE)
                        if centre_j - err > 0:
                            counts["positive"] += 1
                            smallest = centre_j - err if smallest is None else min(smallest, centre_j - err)
                        elif centre_j + err < 0:
                            counts["negative"] += 1
                        else:
                            counts["zero_or_undecided"] += 1
                    rec["S5"] = {"computed": True, "side_block_rows": nb, "circle_rows": circles, **counts,
                                 "smallest_positive_lower_bound": None if smallest is None else fx.sci(smallest),
                                 "error_bound_factor": fx.sci(eps)}
    rec["cpu_seconds"] = round(time.process_time() - t0, 2)
    with open(args.out, "w", encoding="utf-8") as handle:
        json.dump(rec, handle, indent=1)
        handle.write("\n")
    print(args.row, kind, rec["equations"], "S3", rec["S3"]["verdict"], rec["S3"].get("q"),
          "| S4", rec.get("S4", {}).get("enclosures_meet"), rec.get("S4", {}).get("midpoint_difference"),
          "| S5", {k: v for k, v in rec.get("S5", {}).items() if k in ("positive", "negative", "zero_or_undecided", "circle_rows", "reason")},
          "cpu", rec["cpu_seconds"])


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("coords")
    a.add_argument("archive")
    a.add_argument("row")
    a.add_argument("house")
    a.add_argument("--out", required=True)
    a.add_argument("--state")
    a.set_defaults(fn=cmd_coords)
    b = sub.add_parser("system")
    b.add_argument("archive")
    b.add_argument("row")
    b.add_argument("--out", required=True)
    b.set_defaults(fn=cmd_system)
    c = sub.add_parser("pins")
    c.add_argument("witness")
    c.add_argument("--out", required=True)
    c.add_argument("--angle-tol")
    c.add_argument("--contact-tol")
    c.set_defaults(fn=cmd_pins)
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
