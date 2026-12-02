"""Lane r1112: the exact premises of the certificate, the dilation, and their controls.

`premises` recomputes every premise of the format M theorem but the coverage, the
identities the issue states, and the comparison with the copy of Hosono's file that
`main` retains. `compare` decides whether the candidate is that file with every
coordinate times one factor and every mass unchanged. Controls P0 to P8 and M0 to M4 of
controls-plan.json are in-memory mutations.

    python3 r1112_premises.py CAND.json.gz HOSONO.json.gz --out ../out/premises.json
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import r1112_common as rc  # noqa: E402


def tok(v: F) -> str:
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


def verdict(cert: rc.Cert) -> str:
    return "PREMISES_HOLD" if rc.premises(cert)["ok"] is True else "PREMISES_FAIL"


def compare(cand: rc.Cert, base: rc.Cert, factor: F) -> dict[str, object]:
    """Is `cand` the measure of `base` pushed forward by x -> factor x, row for row?"""
    out: dict[str, object] = {"rows": [len(cand.rows), len(base.rows)], "factor": tok(factor)}
    same_count = len(cand.rows) == len(base.rows)
    coords = masses = 0
    first_bad = None
    if same_count:
        for i, (a, b) in enumerate(zip(cand.rows, base.rows, strict=True)):
            ok_c = all(a[k] == b[k] * factor for k in range(4))
            ok_m = a[4] == b[4]
            coords += ok_c
            masses += ok_m
            if first_bad is None and not (ok_c and ok_m):
                first_bad = i
    out["rows_with_scaled_coordinates"] = coords
    out["rows_with_equal_mass"] = masses
    out["first_row_that_differs"] = first_bad
    out["side_scaled"] = cand.side == base.side * factor
    out["n_equal"] = cand.n == base.n
    out["total_mass_equal"] = cand.total_mass == base.total_mass
    ok = (
        same_count and coords == len(base.rows) and masses == len(base.rows)
        and out["side_scaled"] and out["n_equal"] and out["total_mass_equal"]
    )  # fmt: skip
    if ok:
        ea, eb = rc.expand(cand), rc.expand(base)
        scaled = {
            (x0 * factor, y0 * factor, x1 * factor, y1 * factor): d / (factor * factor)
            for x0, y0, x1, y1, d in eb
        }
        out["expanded_rectangles"] = [len(ea), len(eb)]
        out["expansion_is_scaled_expansion"] = {r[:4]: r[4] for r in ea} == scaled
        ok = ok and bool(out["expansion_is_scaled_expansion"])
    out["verdict"] = "SCALED_COPY" if ok else "NOT_A_SCALED_COPY"
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cand")
    ap.add_argument("hosono")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    cand, base = rc.load(args.cand), rc.load(args.hosono)
    assert cand.step is not None and cand.last is not None and base.step is not None
    lam = cand.side / base.side
    plain = base.core * lam
    d = cand.step
    z = d / 2
    w = (1 + 2 * z - z * z) / (2 * (1 + z * z))
    u = 2 * cand.core * w
    facts: dict[str, object] = {
        "candidate": {"sha256": cand.raw_sha256, "json_sha256": cand.json_sha256, "rows": len(cand.rows)},
        "hosono": {"sha256": base.raw_sha256, "json_sha256": base.json_sha256, "rows": len(base.rows)},
        "n": cand.n,
        "L": tok(cand.side),
        "L_old": tok(base.side),
        "lambda": tok(lam),
        "L_minus_L_old": tok(cand.side - base.side),
        "B": tok(cand.core),
        "B_old": tok(base.core),
        "B_plain = B_old * lambda": tok(plain),
        "B / B_plain - 1": float(cand.core / plain - 1),
        "B - B_plain": float(cand.core - plain),
        "B in old units = B / lambda": tok(cand.core / lam),
        "D": tok(d),
        "directions": cand.last + 1,
        "last_tangent": tok(cand.last * d),
        "old_net": {"D": tok(base.step), "directions": (base.last or 0) + 1},
        "nodes_shared_with_old_net": sum(
            1 for r in range(cand.last + 1) if (r * d / base.step).denominator == 1 and r * d / base.step <= (base.last or 0)
        ),
        "premises": rc.premises(cand),
        "premises_of_hosono": rc.premises(base),
        "B_old * lambda * (1 + D) on this net": tok(plain * (1 + d)),
        "B_plain * (1 + 1/8600)": tok(plain * (1 + F(1, 8600))),
        "B_old_scaled_fits_old_net": plain * (1 + base.step) < 1,
        "largest five-decimal core this net admits": tok(
            max(F(k, 100000) for k in range(99980, 100000) if F(k, 100000) * (1 + d) < 1)
        ),
        "coarsest unit-fraction step admitting B_plain": next(
            q for q in range(1, 100000) if plain * (1 + F(1, q)) < 1
        ),
        "coarsest unit-fraction step admitting B": next(
            q for q in range(1, 1000000) if cand.core * (1 + F(1, q)) < 1
        ),
        "ceiling of the route L_old / B_old": tok(base.side / base.core),
        "expanded_rectangles": len(rc.expand(cand)),
        "domain_upper_r0": tok(rc.domain_upper(cand, 0)),
        "domain_upper_last": tok(rc.domain_upper(cand, cand.last)),
        "enlargement (the lemma of the 1018 review, not claimed by the source)": {
            "u = 2 B w(D/2)": tok(u),
            "1 - u": float(1 - u),
            "h": "707107/1000000",
            "S = 2h + (L - 2h)/u": tok(2 * F(707107, 10**6) + (cand.side - 2 * F(707107, 10**6)) / u),
            "S - L": float((cand.side - 2 * F(707107, 10**6)) * (1 / u - 1)),
        },
    }
    row0 = cand.rows[0]
    heavier = replace(cand, rows=((*row0[:4], row0[4] + F(1, 100000)), *cand.rows[1:]), total_mass=F(31))
    past = replace(cand, rows=((row0[0], row0[1], cand.side + F(1, 1000), row0[3], row0[4]), *cand.rows[1:]))
    plain_cert = rc.dilated(base, lam, plain, F(1, 8600), 3563)
    controls = [
        ("P0", verdict(cand), "PREMISES_HOLD"),
        ("P1", verdict(heavier), "PREMISES_FAIL"),
        ("P2", verdict(replace(cand, core=F(99994, 100000))), "PREMISES_FAIL"),
        ("P3", verdict(replace(cand, last=5923)), "PREMISES_FAIL"),
        ("P4", verdict(replace(cand, step=F(1, 14200))), "PREMISES_FAIL"),
        ("P5", verdict(replace(cand, step=F(1, 8600), last=3563)), "PREMISES_FAIL"),
        ("P6", verdict(replace(cand, total_mass=F(3099998, 100000))), "PREMISES_FAIL"),
        ("P7", verdict(past), "PREMISES_FAIL"),
        ("P8", verdict(plain_cert), "PREMISES_HOLD"),
    ]
    facts["plain_dilation_premises"] = rc.premises(plain_cert)
    r300 = cand.rows[300]
    moved = replace(cand, rows=(*cand.rows[:300], (r300[0] + F(1, 10**30), *r300[1:]), *cand.rows[301:]))
    weighed = replace(cand, rows=((*row0[:4], row0[4] * (1 + F(1, 10**30))), *cand.rows[1:]))
    weighed = replace(weighed, total_mass=sum((r[4] for r in weighed.rows), F(0)))
    measure = compare(cand, base, lam)
    controls += [
        ("M0", measure["verdict"], "SCALED_COPY"),
        ("M1", compare(moved, base, lam)["verdict"], "NOT_A_SCALED_COPY"),
        ("M2", compare(weighed, base, lam)["verdict"], "NOT_A_SCALED_COPY"),
        ("M3", compare(cand, base, F(11957, 11955))["verdict"], "NOT_A_SCALED_COPY"),
        ("M4", compare(replace(cand, rows=cand.rows[::-1]), base, lam)["verdict"], "NOT_A_SCALED_COPY"),
    ]
    facts["measure_against_hosono"] = measure
    facts["controls"] = [
        {"id": i, "verdict": got, "expected": want, "as_planned": got == want} for i, got, want in controls
    ]
    ok = all(c["as_planned"] for c in facts["controls"])  # type: ignore[union-attr]
    facts["status"] = "AS_PLANNED" if ok else "NOT_AS_PLANNED"
    Path(args.out).write_text(json.dumps(facts, indent=1) + "\n")
    print(facts["status"], [(c["id"], c["verdict"]) for c in facts["controls"]])  # type: ignore[union-attr]
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
