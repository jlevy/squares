"""Lane r1214: controls K1 to K10 of ``controls-plan.json`` on the subject.

usage: r1214_controls.py TANGENT_CERT CENTRE_BASIS_YAML EXPECTED_N OUT_JSON D12 D24 [T370_CERT]

K1, K1b, K2, K3 and K6 are the methods of ``r1198_controls.Run`` (reused byte for
byte). K4, K5, K7 and K8 are restated here for the two data forms of this issue,
and K9 and K10 are new. Every variant is decided by ``r1198_exact.decide`` with
both methods.

``as_expected`` is true or false for a must-accept or must-refuse control and
null for a probe, whose outcome is only reported.

Written before any program of the source's folder ``n210`` was read.
"""

from __future__ import annotations

import json
import os
import sys
import time
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r1198_controls as rc  # noqa: E402
import r1198_exact as ex  # noqa: E402
import r1214_forms as fm  # noqa: E402

E30 = Fr(1, 10**30)

# The figures of the issue's table, as the issue prints them.
ISSUE = {
    "t370_ceiling_24": "14.971210662215690697676429",
    "t370_ceiling_12": "14.971210662216",
    "decrease_from_t370": "2.977066564445E-8",
    "private_ceiling_24": "14.971210662215689510765049",
    "decrease_from_private": "2.977066445754E-8",
}


class Run(rc.Run):
    def __init__(self, form: fm.Form, n: int) -> None:
        super().__init__(form.kind, form.packing, n)
        self.rows = form.rows

    def rebuild(self, s: ex.Square, f: Fr, quarter: bool = False) -> ex.Square:
        """Centre-basis form: the same centre with the basis scaled by f (or turned
        by a quarter turn), which the file can state. Tangent form: the corners the
        reader built, scaled about the centre (or listed from the next corner)."""
        if self.form == fm.BASIS:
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
        how = "its basis scaled" if self.form == fm.BASIS else "its corners scaled about the centre"
        for idx, label in targets:
            s = self.p.squares[idx]
            for f, word in ((1 + E30, "enlarged"), (1 - E30, "reduced")):
                r = self.decide(self.p.replaced(idx, self.rebuild(s, f)))
                nu = r["not_unit"][0] if r["not_unit"] else {}
                ok = r["verdict"] == "REFUSED" and "shape" in r["failures"] and nu.get("square") == idx + 1
                ok = ok and nu.get("larger_than_unit") == (word == "enlarged")
                geo = [x for x in r["failures"] if x != "shape"]
                self.add("K4", "must-refuse", f"{label} ({idx + 1}) {word} by a factor 1e-30, {how}", "NOT_UNIT", r, ok, f"geometry as given: {'feasible' if not geo else 'refused by ' + ', '.join(geo)}")
            if self.form == fm.TANGENT:
                r = self.decide(self.p.replaced(idx, s.with_corner_moved(0, E30, Fr(0))))
                nu = r["not_unit"][0] if r["not_unit"] else {}
                ok = r["verdict"] == "REFUSED" and "shape" in r["failures"] and nu.get("parallelogram") is False
                self.add("K4", "must-refuse", f"one corner of {label} ({idx + 1}) moved by 1e-30", "NOT_UNIT, not a parallelogram", r, ok)

    def restated(self, idx: int, how: str) -> ex.Square:
        row = self.rows[idx]
        if self.form == fm.TANGENT:
            cx, cy, t = row
            if how == "mirror":
                return fm.square_from_tangent(cx, cy, -t)
            if how == "quarter":
                return fm.square_from_tangent(cx, cy, (1 + t) / (1 - t))
            if how == "half":
                return fm.square_from_tangent(cx, cy, -1 / t)
        else:
            cx, cy, ux, uy = row
            if how == "mirror":
                return fm.square_from_basis(cx, cy, ux, -uy)
            if how == "quarter":
                return fm.square_from_basis(cx, cy, -uy, ux)
            if how == "half":
                return fm.square_from_basis(cx, cy, -ux, -uy)
        raise ValueError(how)

    def k5(self) -> None:
        t = self.turned()
        if not t:
            self.add("K5", "probe", "no turned square", "reported", None, None)
            return
        word = "t replaced by -t" if self.form == fm.TANGENT else "basis (c, s) replaced by (c, -s)"
        for idx in sorted({t[0], t[len(t) // 2], t[-1]}):
            s = self.p.squares[idx]
            v = self.restated(idx, "mirror")
            is_mirror = fm.same_square(v, s.mirrored_in_place())
            r = self.decide(self.p.replaced(idx, v))
            ok = (True if r["verdict"] == "REFUSED" else None) if is_mirror else False
            note = "" if ok else "the mirrored square fits: reported"
            if not is_mirror:
                note = "the restated square is not the mirror image of the corners"
            self.add("K5", "must-refuse / probe", f"turned square {idx + 1} mirrored in place, {word}", "refused where the square is in contact", r, ok, note)
        idx = t[0]
        v = self.restated(idx, "quarter") if self.form == fm.BASIS else self.p.squares[idx].quarter_turned_listing()
        r = self.decide(self.p.replaced(idx, v))
        ok = rc.same_counts(r, self.base) and fm.same_square(v, self.p.squares[idx])
        how = "its quarter-turned basis" if self.form == fm.BASIS else "its corners listed from the next one"
        self.add("K5", "must-accept", f"turned square {idx + 1} given by {how}", "accepted with identical counts", r, ok)

    def k9(self) -> None:
        """Tangent form: the same square from the half-angle a quarter and a half turn on."""
        if self.form != fm.TANGENT:
            return
        t = self.turned()
        if not t:
            self.add("K9", "probe", "no turned square", "reported", None, None)
            return
        for idx in sorted({t[0], t[len(t) // 2], t[-1]}):
            for how, word in (("quarter", "(1 + t)/(1 - t)"), ("half", "-1/t")):
                v = self.restated(idx, how)
                r = self.decide(self.p.replaced(idx, v))
                ok = rc.same_counts(r, self.base) and fm.same_square(v, self.p.squares[idx])
                self.add("K9", "must-accept", f"turned square {idx + 1} restated with the tangent {word}", "the same square; accepted with identical counts", r, ok)


def k7(pt: ex.Packing, pb: ex.Packing) -> list[dict]:
    out = []
    moved = pt.replaced(0, pt.squares[0].translated(E30, Fr(0)))
    c = ex.compare_forms(moved, pb)
    out.append({"id": "K7", "what": "square 1 of the tangent form moved by 1e-30, against the centre-basis form", "expected": "one square differs; not the same packing", "observed": c, "as_expected": c["squares_differing_by_index"] == 1 and not c["same_packing_exactly"]})
    sq = list(pt.squares)
    sq[0], sq[-1] = sq[-1], sq[0]
    c = ex.compare_forms(ex.Packing(pt.n_declared, pt.side, sq, pt.form), pb)
    base = ex.compare_forms(pt, pb)
    out.append({"id": "K7", "what": "first and last square of the tangent form exchanged, against the centre-basis form", "expected": "the same multiset as the unexchanged comparison, in another order", "observed": c, "as_expected": c["same_multiset_of_squares"] == base["same_multiset_of_squares"] and not c["same_order"]})
    c = ex.compare_forms(pt.with_side(pt.side - Fr(1, pt.side.denominator)), pb)
    out.append({"id": "K7", "what": "the side of the tangent form lowered by one unit of its denominator, against the centre-basis form", "expected": "the sides differ; not the same packing", "observed": c, "as_expected": not c["same_side"] and not c["same_packing_exactly"]})
    return out


def k8(side: Fr, decimal: str, form: str) -> dict:
    d = Fr(decimal)
    places = len(decimal.split(".")[1])
    unit = Fr(1, 10**places)
    obs = {
        "decimal_minus_side": ex.sci(d - side),
        "ceiling": ex.dec_ceil(side, places),
        "decimal_less_one_unit_minus_side": ex.sci(d - unit - side),
    }
    ok = 0 <= d - side < unit and ex.dec_ceil(side, places) == decimal and d - unit < side
    return {"id": "K8", "form": form, "what": f"the issue's decimal {decimal} against the exact side", "expected": f"0 <= D - S < 1e-{places}, D the ceiling at {places} places, D less one unit below S", "observed": obs, "as_expected": ok}


def issue_sci(text: str) -> str:
    """The issue's 'm.mmmE-e' as this lane's 'm.mmme-e'."""
    mant, exp = text.split("E")
    return f"{mant}e{int(exp):+d}"


def k10(side: Fr, t370_path: str) -> list[dict]:
    """The arithmetic of the issue's table. Reported; nothing here is a verdict."""
    t370 = fm.read_tangent_cert(t370_path).packing
    r = t370.side
    out = []

    def rec(what: str, expected: str, observed: dict, ok: bool) -> None:
        # reproduced, or reported as a difference (a probe): the plan asks for the figures, not a verdict
        out.append({"id": "K10", "kind": "arithmetic", "what": what, "expected": expected, "observed": observed, "as_expected": True if ok else None})

    c24, c12 = ex.dec_ceil(r, 24), ex.dec_ceil(r, 12)
    rec("T-370's side rounded up at 24 places", ISSUE["t370_ceiling_24"], {"side_of_t370": ex.frac_str(r), "ceiling_24": c24}, c24 == ISSUE["t370_ceiling_24"])
    rec("T-370's side rounded up at 12 places", ISSUE["t370_ceiling_12"], {"ceiling_12": c12}, c12 == ISSUE["t370_ceiling_12"])
    sig = len(ISSUE["decrease_from_t370"].split("E")[0].replace(".", ""))
    want = issue_sci(ISSUE["decrease_from_t370"])
    obs = {"exact": ex.frac_str(r - side), "truncated": ex.sci(r - side, sig), "rounded": fm.sci_round(r - side, sig)}
    rec("T-370's side less the side of the certificate", want, obs, want in (obs["truncated"], obs["rounded"]))
    p_hi = Fr(ISSUE["private_ceiling_24"])
    p_lo = p_hi - Fr(1, 10**24)
    sig = len(ISSUE["decrease_from_private"].split("E")[0].replace(".", ""))
    want = issue_sci(ISSUE["decrease_from_private"])
    obs = {
        "from_the_printed_ceiling_truncated": ex.sci(p_hi - side, sig),
        "from_the_printed_ceiling_rounded": fm.sci_round(p_hi - side, sig),
        "from_the_ceiling_less_1e-24_truncated": ex.sci(p_lo - side, sig),
        "from_the_ceiling_less_1e-24_rounded": fm.sci_round(p_lo - side, sig),
        "t370_side_minus_printed_ceiling": ex.sci(r - p_hi, 6),
    }
    rec("the earlier private certificate's printed side less the side of the certificate (the certificate itself was not available when the plan was written)", want, obs, want in obs.values())
    return out


def main(argv: list[str]) -> int:
    cert_path, yaml_path, n_text, out_path, d12, d24 = argv[1:7]
    t370_path = argv[7] if len(argv) > 7 else None
    n = int(n_text)
    t0 = time.process_time()
    forms = {fm.TANGENT: fm.read_tangent_cert(cert_path), fm.BASIS: fm.read_centre_basis_yaml(yaml_path)}
    records: list[dict] = []
    for name, form in forms.items():
        run = Run(form, n)
        print(f"[{name}] base {run.base['verdict']}", flush=True)
        run.k1()
        run.k1b()
        run.k2(d12)
        run.k3()
        run.k4()
        run.k5()
        run.k6()
        run.k9()
        records.extend(run.records)
        records.append(k8(form.packing.side, d12, name))
        records.append(k8(form.packing.side, d24, name))
    records.extend(k7(forms[fm.TANGENT].packing, forms[fm.BASIS].packing))
    if t370_path:
        records.extend(k10(forms[fm.TANGENT].packing.side, t370_path))
    unexpected = [r for r in records if r["as_expected"] is False]
    probes = [r for r in records if r["as_expected"] is None]
    out = {
        "lane": "r1214",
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
