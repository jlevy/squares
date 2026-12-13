"""Lane r1198: controls K1 to K8 of ``controls-plan.json`` on one count.

usage: r1198_controls.py EXACT_JSON WITNESS_YAML EXPECTED_N ISSUE_DECIMAL OUT_JSON

Every variant is decided by ``r1198_exact.decide`` with both methods. A variant
that changes one square shares the unchanged squares, as objects, with the base
packing, and the pair cache is keyed by the identity of the two squares: a pair
is recomputed whenever either of its squares changed, and whole-packing variants
(K2 contraction, K6) recompute every pair.

``as_expected`` is true or false for a must-accept or must-refuse control and
null for a probe, whose outcome is only reported.

Written before any program of the source was read.
"""

from __future__ import annotations

import json
import os
import sys
import time
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r1198_exact as ex  # noqa: E402

E30 = Fr(1, 10**30)
E6 = Fr(1, 10**6)
E9 = Fr(1, 10**9)


def observed(r: dict) -> dict:
    return {
        "verdict": r["verdict"],
        "failures": r["failures"],
        "method_a": r["method_a"],
        "method_b": r["method_b"],
        "walls_negative": r["walls"]["negative"],
        "walls_zero": r["walls"]["zero"],
        "not_unit_count": r["not_unit_count"],
        "not_unit_first": r["not_unit"][:1],
        "overlaps_a_first": r["overlaps_a_first"][:4],
        "overlaps_b_first": r["overlaps_b_first"][:4],
        "walls_negative_first": r["walls"]["negative_first"][:4],
        "least_positive_margin": r["least_positive_margin"],
        "one_minus_lambda_star": r["one_minus_lambda_star"],
    }


def same_counts(r: dict, base: dict) -> bool:
    return (
        r["verdict"] == base["verdict"] == "VALID"
        and r["method_a"] == base["method_a"]
        and r["walls"]["zero"] == base["walls"]["zero"]
        and r["walls"]["negative"] == 0
        and (r["least_positive_margin"] or [None])[0] == (base["least_positive_margin"] or [None])[0]
    )


def overlap_names(r: dict, i: int, j: int) -> bool:
    a = [x[:2] for x in r["overlaps_a_all"]]
    b = [x[:2] for x in r["overlaps_b_all"]]
    return [i, j] in a and [i, j] in b


def closing_vector(a: ex.Square, b: ex.Square, axis: tuple[int, int]) -> tuple[Fr, Fr]:
    """The unit vector along the pair's best axis that moves ``b`` towards ``a``."""
    who, k = axis
    s, t = (a, b) if who == 0 else (b, a)
    nx, ny = s.axes[k]
    lo, hi = s.proj[k]
    vals = [nx * x + ny * y for x, y in t.corners]
    t_above = (min(vals) - hi) >= (lo - max(vals))
    # moving t down the normal (or s up it) closes the gap when t is above s
    sign = -1 if t_above else 1
    if who == 1:  # b is s: move s the other way
        sign = -sign
    return sign * nx, sign * ny


class Run:
    def __init__(self, form: str, p: ex.Packing, n: int) -> None:
        self.form = form
        self.p = p
        self.n = n
        self.cache: dict = {}
        self.base = self.decide(p)
        self.records: list[dict] = []

    def decide(self, p: ex.Packing, n: int | None = None) -> dict:
        r = ex.decide(p, self.n if n is None else n, self.cache, detail=False)
        # full overlap lists, for naming a pair
        r["overlaps_a_all"], r["overlaps_b_all"] = [], []
        if "overlap" in r["failures"]:
            sq = p.squares
            for i in range(len(sq)):
                for j in range(i + 1, len(sq)):
                    ra, rb = self.cache[(sq[i].uid, sq[j].uid)]
                    if ra["status"] == "overlap":
                        r["overlaps_a_all"].append([i + 1, j + 1])
                    if rb["area2"] > 0:
                        r["overlaps_b_all"].append([i + 1, j + 1])
        return r

    def add(self, cid: str, kind: str, what: str, expected: str, r: dict | None, ok: bool | None, note: str = "") -> None:
        rec = {"id": cid, "form": self.form, "kind": kind, "what": what, "expected": expected, "as_expected": ok}
        if r is not None:
            rec["observed"] = observed(r)
        if note:
            rec["note"] = note
        self.records.append(rec)
        tag = {True: "ok", False: "UNEXPECTED", None: "probe"}[ok]
        print(f"  [{self.form}] {cid} {tag}: {what} -> {'' if r is None else r['verdict']} {'' if r is None else r['failures']} {note}", flush=True)

    # ---------------------------------------------------------------- K1

    def k1(self) -> None:
        priv = self.base["_private"]
        picks: list[tuple[str, int, int]] = []
        if priv["least_pos"] is not None:
            picks.append(("the pair of least positive margin", priv["least_pos"][1], priv["least_pos"][2]))
        if priv["touching"]:
            picks.append(("the first exactly touching pair", *priv["touching"][0]))
        if priv["near"]:
            mid = sorted(priv["near"])[len(priv["near"]) // 2]
            picks.append(("the middle pair of those with positive margin below 1e-9", mid[0], mid[1]))
        sq = self.p.squares
        for label, i, j in picks:
            a, b = sq[i - 1], sq[j - 1]
            ra = self.cache[(a.uid, b.uid)][0]
            g = ra["margin"]
            dx, dy = closing_vector(a, b, ra["axis"])
            what = f"{label}, squares {i} and {j}, margin {ex.sci(g)}"
            v = self.p.replaced(j - 1, b.translated((g + E30) * dx, (g + E30) * dy))
            r = self.decide(v)
            ok = r["verdict"] == "REFUSED" and overlap_names(r, i, j)
            self.add("K1", "must-refuse", what + f": square {j} moved to 1e-30 past contact", "refused by A and B, naming the pair", r, ok)
            if g > 0:
                v = self.p.replaced(j - 1, b.translated(g * dx, g * dy))
                r = self.decide(v)
                rb = self.cache[(a.uid, v.squares[j - 1].uid)]
                ok = r["verdict"] == "VALID" and rb[0]["status"] == "touching" and rb[1]["area2"] == 0
                self.add(
                    "K1",
                    "must-accept",
                    what + f": square {j} moved to contact",
                    "accepted, the pair touching",
                    r,
                    ok,
                    f"touching pairs {self.base['method_a']['touching']} -> {r['method_a']['touching']}",
                )

    def k1b(self) -> None:
        n = len(self.p.squares)
        for idx in (0, n // 2, n - 1):
            s = self.p.squares[idx]
            for name, dx, dy in (("+x", E6, 0), ("-x", -E6, 0), ("+y", 0, E6), ("-y", 0, -E6)):
                r = self.decide(self.p.replaced(idx, s.translated(Fr(dx), Fr(dy))))
                note = "free to move 1e-6 in this direction" if r["verdict"] == "VALID" else "blocked"
                self.add("K1b", "probe", f"square {idx + 1} moved 1e-6 along {name}", "reported", r, None, note)

    # ---------------------------------------------------------------- K2

    def k2(self, issue_decimal: str) -> None:
        p, base = self.p, self.base
        extent = base["_private"]["extent"]
        slack = p.side - extent
        r = self.decide(p.with_side(extent - E30))
        self.add("K2", "must-refuse", "side lowered to the extent minus 1e-30", "refused by a wall", r, r["verdict"] == "REFUSED" and "wall" in r["failures"])
        r = self.decide(p.with_side(extent))
        self.add("K2", "must-accept", f"side lowered to the extent (side minus {ex.sci(slack)})", "accepted", r, r["verdict"] == "VALID")
        unit = Fr(1, p.side.denominator)
        r = self.decide(p.with_side(p.side - unit))
        want = "VALID" if p.side - unit >= extent else "REFUSED"
        self.add("K2", "probe", f"side lowered by one unit of its denominator ({ex.sci(unit)})", f"{want}, since the slack to the extent is {ex.sci(slack)}", r, r["verdict"] == want)
        r = self.decide(p.with_side(p.side - E9))
        self.add("K2", "must-refuse", "side lowered by 1e-9", "refused by a wall", r, r["verdict"] == "REFUSED" and "wall" in r["failures"])
        d = Fr(issue_decimal)
        r = self.decide(p.with_side(d))
        self.add("K2", "must-accept", f"side raised to the issue's decimal {issue_decimal}", "accepted with the same pairs", r, r["verdict"] == "VALID" and r["method_a"] == base["method_a"])
        lam = base["_private"]["lam_star"]
        if lam is None:
            self.add("K2", "must-accept", "contraction to first contact", "defined", None, False, "lambda* undefined")
            return

        def contracted(f: Fr) -> ex.Packing:
            sq = [s.translated((f - 1) * s.centre[0], (f - 1) * s.centre[1]) for s in p.squares]
            return ex.Packing(p.n_declared, f * p.side, sq, p.form)

        if lam == 1:
            self.add("K2", "must-accept", "centres contracted about the origin by lambda*", "accepted", base, True, "lambda* = 1 exactly: the packing as given is already at first contact, so this is the base decision")
        else:
            r = ex.decide(contracted(lam), self.n, None, detail=False)
            self.add("K2", "must-accept", f"centres and side contracted by lambda* = 1 - {ex.sci(1 - lam)}", "accepted", r, r["verdict"] == "VALID")
        r = ex.decide(contracted(lam - E30), self.n, None, detail=False)
        self.add("K2", "must-refuse", "centres and side contracted by lambda* - 1e-30", "refused", r, r["verdict"] == "REFUSED" and bool({"overlap", "wall"} & set(r["failures"])))

    # ---------------------------------------------------------------- K3

    def k3(self) -> None:
        p = self.p
        n = len(p.squares)
        dup = p.replaced(n - 1, ex.Square(list(p.squares[0].corners)))
        r = self.decide(dup)
        ok = r["verdict"] == "REFUSED" and overlap_names(r, 1, n) and [1, n, "-1.00000000e+0"] in [x[:3] for x in r["overlaps_a_first"]]
        self.add("K3", "must-refuse", f"square {n} replaced by a copy of square 1", "refused by overlap, margin -1", r, ok)
        short = ex.Packing(p.n_declared, p.side, p.squares[:-1], p.form)
        r = self.decide(short)
        self.add("K3", "must-refuse", "last square removed, declared count kept", "refused by the count", r, r["failures"] == ["count"])
        short2 = ex.Packing(p.n_declared - 1, p.side, p.squares[:-1], p.form)
        r = self.decide(short2)
        self.add("K3", "must-refuse", "last square removed, declared count lowered", "refused by the count against the expected n", r, r["failures"] == ["count"])
        longer = ex.Packing(p.n_declared, p.side, [*p.squares, ex.Square(list(p.squares[0].corners))], p.form)
        r = self.decide(longer)
        self.add("K3", "must-refuse", "square 1 appended again", "refused by the count and by overlap", r, "count" in r["failures"] and "overlap" in r["failures"])

    # ---------------------------------------------------------------- K4, K5

    def turned(self) -> list[int]:
        return [i for i, s in enumerate(self.p.squares) if not s.is_axis_parallel()]

    def rebuild(self, s: ex.Square, f: Fr, quarter: bool = False) -> ex.Square:
        """In centre-direction form: the same centre with the direction scaled by f
        (or turned by a quarter turn); in corner form the corners scaled about the centre."""
        if self.form == "exact-json":
            ux, uy = s.corners[0][0] - s.corners[1][0], s.corners[0][1] - s.corners[1][1]
            if quarter:
                ux, uy = -uy, ux
            return ex.Square.from_centre_direction(s.centre[0], s.centre[1], f * ux, f * uy)
        if quarter:
            return s.quarter_turned_listing()
        return s.scaled_about_centre(f)

    def k4(self) -> None:
        n = len(self.p.squares)
        t = self.turned()
        targets = [(0, "the first square")]
        if t:
            targets.append((t[0], "the first turned square"))
        targets.append((n - 1, "the last square"))
        for idx, label in targets:
            s = self.p.squares[idx]
            for f, word in ((1 + E30, "enlarged"), (1 - E30, "reduced")):
                r = self.decide(self.p.replaced(idx, self.rebuild(s, f)))
                nu = r["not_unit"][0] if r["not_unit"] else {}
                ok = r["verdict"] == "REFUSED" and "shape" in r["failures"] and nu.get("square") == idx + 1
                ok = ok and nu.get("larger_than_unit") == (word == "enlarged")
                geo = [x for x in r["failures"] if x != "shape"]
                self.add("K4", "must-refuse", f"{label} ({idx + 1}) {word} by a factor 1e-30 about its centre", "NOT_UNIT", r, ok, f"geometry as given: {'feasible' if not geo else 'refused by ' + ', '.join(geo)}")
            if self.form == "witness-yaml":
                r = self.decide(self.p.replaced(idx, s.with_corner_moved(0, E30, Fr(0))))
                nu = r["not_unit"][0] if r["not_unit"] else {}
                ok = r["verdict"] == "REFUSED" and "shape" in r["failures"] and nu.get("parallelogram") is False
                self.add("K4", "must-refuse", f"one corner of {label} ({idx + 1}) moved by 1e-30", "NOT_UNIT, not a parallelogram", r, ok)

    def k5(self) -> None:
        t = self.turned()
        if not t:
            self.add("K5", "probe", "no turned square", "reported", None, None)
            return
        for idx in sorted({t[0], t[len(t) // 2], t[-1]}):
            s = self.p.squares[idx]
            r = self.decide(self.p.replaced(idx, s.mirrored_in_place()))
            ok = True if r["verdict"] == "REFUSED" else None
            note = "" if ok else "the mirrored square fits: reported"
            self.add("K5", "must-refuse / probe", f"turned square {idx + 1} mirrored about the vertical line through its centre", "refused where the square is in contact", r, ok, note)
        s = self.p.squares[t[0]]
        r = self.decide(self.p.replaced(t[0], self.rebuild(s, Fr(1), quarter=True)))
        self.add("K5", "must-accept", f"turned square {t[0] + 1} given by its quarter-turned direction or listing", "accepted with identical counts", r, same_counts(r, self.base))

    # ---------------------------------------------------------------- K6

    def k6(self) -> None:
        p = self.p
        side = p.side
        variants = [
            ("reflected, x -> S - x", p.mapped(lambda x, y: (side - x, y))),
            ("half turn", p.mapped(lambda x, y: (side - x, side - y))),
            ("transposed", p.mapped(lambda x, y: (y, x))),
            ("squares in reversed order", ex.Packing(p.n_declared, side, list(reversed(p.squares)), p.form)),
        ]
        for name, v in variants:
            r = ex.decide(v, self.n, None, detail=False)
            self.add("K6", "must-accept", name, "accepted with the same counts and least margin", r, same_counts(r, self.base))


def k7(pj: ex.Packing, py: ex.Packing) -> list[dict]:
    out = []
    moved = pj.replaced(0, pj.squares[0].translated(E30, Fr(0)))
    c = ex.compare_forms(moved, py)
    out.append({"id": "K7", "what": "square 1 of the JSON form moved by 1e-30, against the YAML form", "expected": "one square differs; not the same packing", "observed": c, "as_expected": c["squares_differing_by_index"] == 1 and not c["same_packing_exactly"]})
    sq = list(pj.squares)
    sq[0], sq[-1] = sq[-1], sq[0]
    c = ex.compare_forms(ex.Packing(pj.n_declared, pj.side, sq, pj.form), py)
    base = ex.compare_forms(pj, py)
    out.append({"id": "K7", "what": "first and last square of the JSON form exchanged, against the YAML form", "expected": "the same multiset as the unexchanged comparison, in another order", "observed": c, "as_expected": c["same_multiset_of_squares"] == base["same_multiset_of_squares"] and not c["same_order"]})
    c = ex.compare_forms(pj.with_side(pj.side - Fr(1, pj.side.denominator)), py)
    out.append({"id": "K7", "what": "the side of the JSON form lowered by one unit of its denominator, against the YAML form", "expected": "the sides differ; not the same packing", "observed": c, "as_expected": not c["same_side"] and not c["same_packing_exactly"]})
    return out


def k8(side: Fr, issue_decimal: str, form: str) -> dict:
    d = Fr(issue_decimal)
    places = len(issue_decimal.split(".")[1])
    unit = Fr(1, 10**places)
    obs = {
        "decimal_minus_side": ex.sci(d - side),
        "ceiling": ex.dec_ceil(side, places),
        "decimal_less_one_unit_minus_side": ex.sci(d - unit - side),
    }
    ok = 0 <= d - side < unit and ex.dec_ceil(side, places) == issue_decimal and d - unit < side
    return {"id": "K8", "form": form, "what": f"the issue's decimal {issue_decimal} against the exact side", "expected": "0 <= D - S < 1e-12, D the ceiling, D - 1e-12 below S", "observed": obs, "as_expected": ok}


def main(argv: list[str]) -> int:
    json_path, yaml_path, n_text, issue_decimal, out_path = argv[1:6]
    n = int(n_text)
    t0 = time.process_time()
    packs = {"exact-json": ex.read_exact_json(json_path), "witness-yaml": ex.read_witness_yaml(yaml_path)}
    records: list[dict] = []
    for form, p in packs.items():
        run = Run(form, p, n)
        print(f"[{form}] base {run.base['verdict']}", flush=True)
        run.k1()
        run.k1b()
        run.k2(issue_decimal)
        run.k3()
        run.k4()
        run.k5()
        run.k6()
        records.extend(run.records)
        records.append(k8(p.side, issue_decimal, form))
    records.extend(k7(packs["exact-json"], packs["witness-yaml"]))
    unexpected = [r for r in records if r["as_expected"] is False]
    probes = [r for r in records if r["as_expected"] is None]
    out = {
        "lane": "r1198",
        "expected_n": n,
        "records": len(records),
        "as_expected": sum(1 for r in records if r["as_expected"] is True),
        "probes": len(probes),
        "unexpected": len(unexpected),
        "cpu_seconds": round(time.process_time() - t0, 1),
        "controls": records,
    }
    with open(out_path, "w", encoding="ascii") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    print(f"CONTROLS n={n} records={len(records)} as_expected={out['as_expected']} probes={len(probes)} unexpected={len(unexpected)} cpu={out['cpu_seconds']}s")
    return 0 if not unexpected else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
