#!/usr/bin/env python3
"""Lane r1385: the controls K1 to K5 of the frozen plan.

Usage: python -I r1385_controls.py WITNESS_DIR REGISTER.json --out CONTROLS.json [--n 132]

K1  synthetic: x^2 + y^2 = 1, y = x. A box about one root passes; a box holding both
    roots (and a singular point of the Jacobian) fails; a box holding no root fails.
    Interval arithmetic is checked against exact rationals on random operands.
K2  planted second solution, on a real count: one pin row z - a becomes
    (z - a)(z - a - 1e-9). The planted system passes at radius 1e-10 (one zero) and
    must fail at 1e-8, where the box holds both zeros and the singular point between
    them; the unplanted system passes at 1e-8.
K3  one contact removed: a contact with a strictly positive multiplier is taken out of
    the contact list. The run must refuse (the side is free), or, with the pins held,
    refuse a system that is not square.
K4  one false contact: the closest non-touching pair of unpinned squares is declared a
    contact. The run must not end feasible: either the row is left unproved and found
    apart, or the system has no zero near the witness.
K5  known exact sides of main: the rebuild of the house witnesses at 88, 126 and 267
    must enclose the side inside the 40-place interval of the exact-side register.

Exit status 0 when every control gives the expected outcome.
"""

from __future__ import annotations

import argparse
import json
import os
import random
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np

import r1385_fixed as fx
import r1385_krawczyk as K
import r1385_rebuild as R
import r1385_system as S
import r1385_witness as W


def k1():
    fx.set_precision(256)
    out = {}
    rng = random.Random(1385)
    bad = 0
    for _ in range(2000):
        a, b = (F(rng.randint(-10**6, 10**6), rng.randint(1, 10**6)) for _ in range(2))
        ia, ib = fx.from_fraction(a), fx.from_fraction(b)
        for got, want in ((fx.mul(ia, ib), a * b), (fx.add(ia, ib), a + b), (fx.sub(ia, ib), a - b),
                          (fx.scale(ia, b), a * b), (fx.absval(ia), abs(a))):
            lo, hi = fx.to_fractions(got)
            if not (lo <= want <= hi and hi - lo < F(1, 10**60)):
                bad += 1
    out["interval_failures"] = bad
    x, y = S.var(0), S.var(1)
    rows = [S.padd(S.padd(S.pmul(x, x), S.pmul(y, y)), S.const(-1)), S.padd(y, x, F(-1))]
    jac = K.jacobian(rows)

    def run(cx, cy, radius, refine=False):
        pt = [fx.from_fraction(F(cx))[0], fx.from_fraction(F(cy))[0]]
        jf = np.array([[2 * float(cx), 2 * float(cy)], [-1.0, 1.0]])
        try:
            cm = K.to_scaled(np.linalg.inv(jf))
        except np.linalg.LinAlgError:
            cm = K.to_scaled(np.eye(2))
        if refine:
            pt = K.refine(rows, pt, cm)
        return K.test(rows, jac, pt, cm, fx.from_fraction(F(radius))[1])["passed"]

    out["one_root_box_passes"] = run("0.7071", "0.7071", "0.1", refine=True)
    out["two_root_box_fails"] = not run("0.01", "0.02", "1")
    out["no_root_box_fails"] = not run("0.5", "0.5", "0.1")
    out["ok"] = bad == 0 and out["one_root_box_passes"] and out["two_root_box_fails"] and out["no_root_box_fails"]
    return out


def k2(wit):
    base, st = R.analyse(wit, radii=[F(1, 10**8)])
    if not st["pins"]:
        return {"ok": False, "reason": "the count has no pinned variable"}
    delta = F(1, 10**9)

    def plant(model, sys_rows, chosen, pins):
        rows = list(sys_rows)
        k = len(chosen)  # the first pin row
        pin = rows[k]
        rows[k] = S.pmul(pin, S.padd(pin, S.const(-delta)))
        return rows

    small, _ = R.analyse(wit, radii=[F(1, 10**10)], mutate={"rows": plant})
    large, _ = R.analyse(wit, radii=[F(1, 10**8)], mutate={"rows": plant})
    out = {"unplanted_at_1e-8": base["verdict"], "planted_at_1e-10": small["verdict"],
           "planted_at_1e-8": large["verdict"], "planted_variable": base["pins"][0]}
    out["ok"] = (base["verdict"].startswith("unique zero") and small["verdict"].startswith("unique zero")
                 and large["verdict"].startswith("failed"))
    return out


def k3(wit):
    base, st = R.analyse(wit)
    positive = sorted((t for t in st.get("lam", []) if t[1] == "+"), key=lambda t: -t[2])
    model = st["model"]
    labels = [R.label(model, c) for c in st["contacts"]]
    tried = []
    for name, _sign, value in positive[:40]:
        idx = labels.index(name)

        def drop(model, contacts, idx=idx):
            return [c for k, c in enumerate(contacts) if k != idx]

        rec, _ = R.analyse(wit, mutate={"contacts": drop})
        tried.append([name, value, rec["verdict"]])
        if rec["verdict"].startswith("refused: the chosen contacts leave the side free"):
            break
    held = None
    if positive:
        name = positive[0][0]
        idx = labels.index(name)

        def drop_row(model, contacts, chosen, left, idx=idx):
            return [k for k in chosen if k != idx], left

        rec, _ = R.analyse(wit, mutate={"chosen": drop_row, "pins": st["pins"]})
        held = [name, rec["verdict"]]
    ok = bool(tried and tried[-1][2].startswith("refused") and held and held[1].startswith("refused"))
    return {"removed_from_the_contact_list": tried, "removed_with_pins_held": held, "ok": ok}


def k4(wit):
    base, st = R.analyse(wit)
    model = st["model"]
    pinned = {model.names[v] for v in st["pins"]}
    _walls, pairs = S.measure(model)
    tol = F(base["contact_threshold"].split("e")[0]) * F(10) ** int(base["contact_threshold"].split("e")[1])
    cands = []
    for gap, a, b, m, sigma, tau, _second, degenerate in pairs:
        if gap <= tol * 10**6 or degenerate:
            continue
        ia, ib = model.sq[a][0], model.sq[b][0]
        if {f"x{ia}", f"y{ia}", f"x{ib}", f"y{ib}"} & pinned:
            continue
        cands.append((gap, a, b, m, sigma, tau))
    cands.sort()
    gap, a, b, m, sigma, tau = cands[0]

    def add(model, contacts):
        return contacts + [{"kind": "pair", "a": a, "b": b, "m": m, "sigma": sigma, "tau": tau, "gap": gap}]

    rec, _ = R.analyse(wit, mutate={"contacts": add})
    feas = rec.get("feasibility", {})
    out = {"false_pair": f"{model.sq[a][0]}-{model.sq[b][0]}", "witness_gap": fx.sci(gap),
           "verdict": rec["verdict"], "unproved_rows": rec.get("unproved_rows"),
           "found_apart": feas.get("unproved_found_apart"), "undecided": feas.get("undecided"),
           "violated": feas.get("violated")}
    false_label = f"pair:{model.sq[a][0]}>{model.sq[b][0]}:m{m}"
    rejected = (not rec["verdict"].endswith("; feasible")) or false_label in (rec.get("unproved_rows") or [])
    out["ok"] = bool(rejected)
    return out


def k5(witness_dir, register):
    reg = json.load(open(register, encoding="utf-8"))
    out = {"ok": True, "counts": {}}
    for n in (88, 126, 267):
        entry = next(e for e in reg["entries"] if e["n"] == n and e["subject"] != "configuration")
        wit = W.read_witness(os.path.join(witness_dir, f"n-{n:03d}.yaml"))
        rec, _ = R.analyse(wit)
        lo, hi = F(entry["interval"]["low"]), F(entry["interval"]["high"])
        inside = "side_low" in rec and lo <= F(rec["side_low"]) and F(rec["side_high"]) + F(1, 10**100) <= hi
        out["counts"][str(n)] = {"degree": entry["degree"], "register_low": entry["interval"]["low"],
                                 "register_high": entry["interval"]["high"], "rebuilt_low": rec.get("side_low"),
                                 "width": rec.get("enclosure_width"), "verdict": rec["verdict"],
                                 "inside_register_interval": bool(inside)}
        out["ok"] = out["ok"] and bool(inside)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("witness_dir")
    ap.add_argument("register")
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=132)
    args = ap.parse_args()
    wit = W.read_witness(os.path.join(args.witness_dir, f"n-{args.n:03d}.yaml"))
    res = {"count": args.n, "K1": k1()}
    fx.set_precision(512)
    res["K2"] = k2(wit)
    res["K3"] = k3(wit)
    res["K4"] = k4(wit)
    res["K5"] = k5(args.witness_dir, args.register)
    res["all_ok"] = all(res[k]["ok"] for k in ("K1", "K2", "K3", "K4", "K5"))
    with open(args.out, "w", encoding="utf-8") as handle:
        json.dump(res, handle, indent=1)
        handle.write("\n")
    for k in ("K1", "K2", "K3", "K4", "K5"):
        print(k, "ok" if res[k]["ok"] else "FAILED")
    return 0 if res["all_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
